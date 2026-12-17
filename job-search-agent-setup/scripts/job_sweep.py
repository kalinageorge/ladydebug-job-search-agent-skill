#!/usr/bin/env python3
"""job_sweep.py - free, read-only sweep of public job-board APIs for a daily job-search agent.

Reads Ashby, Greenhouse and Lever board feeds (plus Arbeitnow) directly, compares them with the
tracker, and prints ONE compact report: tracker rows to close / relink / upgrade, and the best new
roles with pay, applicant-country eligibility and risk flags. No keys, no cost, nothing is written
to any service. Standard library only.

usage: python3 job_sweep.py --config cfg.json --tracker page1.json [page2.json ...]
                            [--watchlist wl.json ...] [--out DIR]
       python3 job_sweep.py --probe slugs.txt        (which of these companies use Ashby/Greenhouse/Lever?)
Exit code 2 means the network is blocked: fall back to searching.
"""
import argparse, concurrent.futures as cf, datetime, difflib, html, json, os, re, sys, time
import urllib.error, urllib.parse, urllib.request

UA = "Mozilla/5.0 (personal job search; read-only)"
T0 = time.time()

DEFAULT = {
    "extra_boards": [],
    "exclude_slugs": [],
    "tier1": r"\bproduct (manager|owner|designer|design|operations|ops|analyst|analytics|specialist|researcher|strategist|lead)\b|\b(ai|automation|agentic|llm) (product|specialist|consultant|strategist|solutions)\b|founding (product|generalist|designer)|\bux\b|ui designer|\bsolutions? (consultant|architect)\b",
    "tier2": r"\b(product|design|growth|martech|analytics) engineer\b|forward[- ]deployed|\bsolutions? engineer\b|\bdata analyst\b|growth (product|analyst)|marketing (data|analytics|operations|ops)|\btracking\b|\bmeasurement\b|\bimplementation\b|technical account|customer engineer|business analyst",
    "tier3": r"performance marketing|paid (media|social|search)|\bppc\b|campaign|growth marketer|demand gen",
    "exclude_title": r"sales|account executive|recruit|talent|legal|counsel|finance|accounting|payroll|\bpeople\b|\bhr\b|security|\bsre\b|site reliability|backend|frontend|front-end|back-end|devops|machine learning|research scientist|data scientist|data engineer|software engineer|business development|\bsdr\b|\bbdr\b|customer success|support|partnership|marketing manager|content|\bseo\b|brand|communications|compliance|risk|underwriter|executive assistant|head of|director|vice president|\bvp\b|chief|intern\b|procurement|facilities|cpu|asic|silicon|\brtl\b|verification|hardware|mechanical|electrical|firmware|embedded|semiconductor|fpga",
    "region": r"europe|emea|\beu\b|portugal|lisbon|france|paris|netherlands|amsterdam|bulgaria|sofia|poland|warsaw|germany|berlin|munich|spain|madrid|barcelona|italy|milan|ireland|dublin|sweden|stockholm|denmark|copenhagen|finland|helsinki|belgium|brussels|czech|prague|romania|bucharest|cyprus|austria|vienna|switzerland|zurich|norway|oslo|estonia|tallinn|lithuania|vilnius|latvia|riga|greece|athens|hungary|budapest|croatia|serbia|slovakia|slovenia|dubai|uae|united arab|worldwide|anywhere|global",
    "non_eu": r"united states|\busa\b|\bus\b|canada|brazil|india|singapore|australia|japan|china|mexico|argentina|colombia|israel|new york|san francisco|boston|seattle|austin|toronto|london|united kingdom|\buk\b|england|scotland|bay area|chicago|denver|atlanta|los angeles|philippines|vietnam|nigeria|kenya|egypt|ukraine",
    "priority": r"lisbon|paris|amsterdam",
    "home_country": "",
    "home_iso": "",
    "max_report": 40,
    "max_page_checks": 25,
    "report_max_age_days": 60,
}

EU27 = {"austria", "belgium", "bulgaria", "croatia", "cyprus", "czech republic", "czechia", "denmark", "estonia", "finland", "france", "germany",
        "greece", "hungary", "ireland", "italy", "latvia", "lithuania", "luxembourg", "malta", "netherlands", "poland", "portugal", "romania",
        "slovakia", "slovenia", "spain", "sweden"}
ISO_EU = {"AT", "BE", "BG", "HR", "CY", "CZ", "DK", "EE", "FI", "FR", "DE", "GR", "HU", "IE", "IT", "LV", "LT", "LU", "MT", "NL", "PL", "PT", "RO", "SK", "SI", "ES", "SE"}

RX_MGMT = re.compile(r"direct reports?|line[- ]manag|manage (a|the|our) team|lead(ing)? a team|people manager|managing (a )?team", re.I)
LANGS = r"French|Dutch|German|Polish|Russian|Turkish|Italian|Spanish|Portuguese|Swedish|Czech|Romanian|Arabic"
RX_LANG = re.compile(r"(?:fluent|native|proficien\w+|business[- ]level|\bC1\b|\bC2\b|mother tongue)[^.\n]{0,40}\b(" + LANGS + r")\b|\b(" + LANGS + r")\b[^.\n]{0,25}(?:fluent|native|required|mandatory|\bC1\b|\bC2\b)", re.I)
RX_SECTOR = re.compile(r"\b(casino|gambl\w*|betting|sportsbook|igaming|lottery|adult content|nsfw|porn\w*|onlyfans|esports|video ?games?|game studio|mobile games?)\b", re.I)
RX_VISA = re.compile(r"visa sponsorship|sponsor(s|ship)? (a )?visa|relocation (support|package|assistance)", re.I)
RX_PAY = re.compile(r"(?:salary|compensation|pay|base)[^.\n]{0,120}?((?:€|\$|£|EUR|USD|GBP)\s?\d{2,3}(?:[.,]\d{3})?\s?[kK]?\s?(?:-|–|—|to)\s?(?:€|\$|£|EUR|USD|GBP)?\s?\d{2,3}(?:[.,]\d{3})?\s?[kK]?)", re.I)

URL_PATS = [
    ("ashby", re.compile(r"jobs\.ashbyhq\.com/([^/?#\s]+)/([0-9a-fA-F-]{36})")),
    ("lever", re.compile(r"jobs(?:\.eu)?\.lever\.co/([^/?#\s]+)/([0-9a-fA-F-]{36})")),
    ("greenhouse", re.compile(r"(?:job-boards|boards)\.greenhouse\.io/([^/?#\s]+)/jobs/(\d+)")),
]
BOARD_PATS = [
    ("ashby", re.compile(r"jobs\.ashbyhq\.com/([^/?#\s]+)")),
    ("lever", re.compile(r"jobs\.lever\.co/([^/?#\s]+)")),
    ("greenhouse", re.compile(r"(?:job-boards|boards)\.greenhouse\.io/([^/?#\s]+)")),
]


def get(url, accept="application/json", timeout=25, tries=2):
    last = 0
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": accept})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.status, r.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            last = e.code
            if e.code in (429, 500, 502, 503, 504) and i + 1 < tries:
                time.sleep(1.5 * (i + 1))
                continue
            return e.code, ""
        except Exception:
            last = 0
            if i + 1 < tries:
                time.sleep(1.0)
    return last, ""


def strip_html(s):
    s = html.unescape(s or "")
    s = re.sub(r"<[^>]+>", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def norm_words(t):
    t = re.sub(r"\(.*?\)", " ", t or "")
    return " ".join(re.sub(r"[^a-z0-9 ]+", " ", t.lower()).split())


def alnum(s):
    return re.sub(r"[^a-z0-9]", "", (s or "").lower())


def load_rows(paths):
    rows = []
    for p in paths:
        t = open(p, encoding="utf-8").read()
        rows += json.loads(t[t.index("{"):]).get("results", [])
    return rows


def parse_ref(url):
    for ats, rx in URL_PATS:
        m = rx.search(url or "")
        if m:
            return ats, m.group(1).lower(), m.group(2).lower()
    return None


def parse_board(url):
    for ats, rx in BOARD_PATS:
        m = rx.search(url or "")
        if m:
            return ats, m.group(1)
    return None


def pay_from_text(desc):
    m = RX_PAY.search(desc or "")
    return ("~" + m.group(1).strip() + " (from description)") if m else ""


def fetch_board(ats, slug):
    """returns (http_code, [job dicts] or None)"""
    if ats == "ashby":
        code, body = get("https://api.ashbyhq.com/posting-api/job-board/%s?includeCompensation=true" % urllib.parse.quote(slug))
        if code != 200:
            return code, None
        jobs = []
        for j in json.loads(body).get("jobs", []):
            if j.get("isListed") is False:
                continue
            sec = [x.get("location") for x in (j.get("secondaryLocations") or []) if x.get("location")]
            addr = ((j.get("address") or {}).get("postalAddress") or {}).get("addressCountry") or ""
            comp = j.get("compensation") or {}
            pay = comp.get("compensationTierSummary") or comp.get("scrapeableCompensationSalarySummary") or ""
            desc = j.get("descriptionPlain") or strip_html(j.get("descriptionHtml"))
            jobs.append(dict(ats=ats, slug=slug, id=j["id"].lower(), title=j.get("title") or "",
                             locs=[x for x in [j.get("location")] + sec + [addr] if x],
                             remote=bool(j.get("isRemote")) or j.get("workplaceType") == "Remote",
                             pub=(j.get("publishedAt") or "")[:10], pay=pay or pay_from_text(desc),
                             url=j.get("jobUrl") or "https://jobs.ashbyhq.com/%s/%s" % (slug, j["id"]), desc=desc))
        return 200, jobs
    if ats == "greenhouse":
        code, body = get("https://boards-api.greenhouse.io/v1/boards/%s/jobs?content=true" % urllib.parse.quote(slug), timeout=40)
        if code != 200:
            return code, None
        jobs = []
        for j in json.loads(body).get("jobs", []):
            desc = strip_html(j.get("content"))
            loc = (j.get("location") or {}).get("name") or ""
            jobs.append(dict(ats=ats, slug=slug, id=str(j["id"]), title=j.get("title") or "", locs=[loc] if loc else [],
                             remote=bool(re.search(r"remote", loc, re.I)), pub=(j.get("first_published") or j.get("updated_at") or "")[:10],
                             pay=pay_from_text(desc), url=j.get("absolute_url") or "", desc=desc))
        return 200, jobs
    if ats == "lever":
        code, body = get("https://api.lever.co/v0/postings/%s?mode=json" % urllib.parse.quote(slug), timeout=40)
        if code != 200:
            return code, None
        jobs = []
        for j in json.loads(body):
            cat = j.get("categories") or {}
            locs = cat.get("allLocations") or ([cat["location"]] if cat.get("location") else [])
            sr = j.get("salaryRange") or {}
            pay = ("%s %s-%s per %s" % (sr.get("currency", ""), sr.get("min", ""), sr.get("max", ""), sr.get("interval", ""))) if sr.get("min") else ""
            desc = (j.get("descriptionPlain") or "") + " " + (j.get("additionalPlain") or "")
            ms = int(j.get("createdAt") or 0)
            jobs.append(dict(ats=ats, slug=slug, id=j["id"].lower(), title=j.get("text") or "", locs=locs,
                             remote=(j.get("workplaceType") == "remote"),
                             pub=datetime.datetime.utcfromtimestamp(ms / 1000).strftime("%Y-%m-%d") if ms else "",
                             pay=pay or pay_from_text(desc), url=j.get("hostedUrl") or "", desc=desc))
        return 200, jobs
    return 0, None


def fetch_arbeitnow():
    code, body = get("https://www.arbeitnow.com/api/job-board-api", timeout=40)
    if code != 200:
        return code, None
    jobs = []
    for j in json.loads(body).get("data", []):
        ts = j.get("created_at") or 0
        jobs.append(dict(ats="arbeitnow", slug=alnum(j.get("company_name")) or "arbeitnow", id=(j.get("slug") or "").lower(),
                         title=j.get("title") or "", locs=[j.get("location") or ""], remote=bool(j.get("remote")),
                         pub=datetime.datetime.utcfromtimestamp(ts).strftime("%Y-%m-%d") if ts else "", pay="",
                         url=j.get("url") or "", desc=strip_html(j.get("description")), company=j.get("company_name") or ""))
    return 200, jobs


def countries_from_page(page):
    for m in re.finditer(r'<script[^>]*type=["\']application/ld\+json["\'][^>]*>([\s\S]*?)</script>', page, re.I):
        try:
            data = json.loads(m.group(1))
        except Exception:
            continue
        nodes = data if isinstance(data, list) else (data.get("@graph") if isinstance(data.get("@graph"), list) else [data])
        for n in nodes:
            if isinstance(n, dict) and n.get("@type") == "JobPosting":
                r = n.get("applicantLocationRequirements")
                if not r:
                    return []
                r = r if isinstance(r, list) else [r]
                return [x.get("name") for x in r if isinstance(x, dict) and x.get("name")]
    return None


def classify(lst, home="", iso=""):
    """-> (label, score adjustment). HOME COUNTRY LISTED = the candidate's own country is named."""
    if lst is None:
        return "no structured data", 0
    if not lst:
        return "no country list", 0
    low = {c.lower() for c in lst}
    up = {c.upper() for c in lst}
    if (home and home.lower() in low) or (iso and iso.upper() in up):
        return "HOME COUNTRY LISTED", 12
    n = len(low & EU27) + len(up & ISO_EU)
    if n >= 8:
        return "Europe-wide (%d EU countries)" % n, 8
    if n >= 1:
        return "only: " + ", ".join(sorted(lst))[:50], -8
    return "NOT EU: " + ", ".join(sorted(lst))[:40], -100


def flags_for(desc):
    out = []
    if RX_MGMT.search(desc):
        out.append("MGMT?")
    seen = set()
    for m in RX_LANG.finditer(desc):
        lg = (m.group(1) or m.group(2) or "").title()
        if lg and lg not in seen:
            seen.add(lg)
            out.append("LANG:" + lg)
    m = RX_SECTOR.search(desc)
    if m:
        out.append("SECTOR?:" + m.group(1).lower())
    if RX_VISA.search(desc):
        out.append("visa/relocation")
    return out


def age_days(pub, today):
    try:
        return (today - datetime.date.fromisoformat(pub)).days
    except Exception:
        return 999


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config")
    ap.add_argument("--tracker", nargs="*", default=[])
    ap.add_argument("--watchlist", nargs="*", default=[])
    ap.add_argument("--out", default="/tmp/sweep")
    ap.add_argument("--probe")
    a = ap.parse_args()

    if a.probe:
        slugs = [s.strip() for s in open(a.probe) if s.strip() and not s.startswith("#")]
        def probe(s):
            hits = []
            for ats in ("ashby", "greenhouse", "lever"):
                try:
                    code, jobs = fetch_board(ats, s)
                except Exception:
                    continue
                if code == 200 and jobs:
                    hits.append((ats, s, len(jobs)))
            return hits
        with cf.ThreadPoolExecutor(6) as ex:
            res = [h for r in ex.map(probe, slugs) for h in r]
        print(json.dumps(res))
        return 0

    cfg = dict(DEFAULT)
    if a.config:
        cfg.update(json.load(open(a.config)))
    os.makedirs(a.out, exist_ok=True)
    today = datetime.datetime.utcnow().date()
    rx1, rx2, rx3 = (re.compile(cfg[k], re.I) for k in ("tier1", "tier2", "tier3"))
    rx_exc, rx_reg, rx_non, rx_pri = (re.compile(cfg[k], re.I) for k in ("exclude_title", "region", "non_eu", "priority"))
    excl = {s.lower() for s in cfg["exclude_slugs"]}

    rows = load_rows(a.tracker)
    wl = load_rows(a.watchlist)

    # ---- which boards to read
    boards = set()
    for r in rows:
        b = parse_board(r.get("Apply URL"))
        if b:
            boards.add((b[0], b[1].lower()))
    for r in wl:
        b = parse_board(r.get("Careers URL"))
        if b:
            boards.add((b[0], b[1].lower()))
    for ats, slug in cfg["extra_boards"]:
        boards.add((ats, slug.lower()))
    boards = sorted(b for b in boards if b[1] not in excl)

    # ---- read them
    jobs_by_board, bad = {}, []
    def one(b):
        try:
            return b, fetch_board(*b)
        except Exception as e:
            return b, (0, None)
    with cf.ThreadPoolExecutor(6) as ex:
        for b, (code, jobs) in ex.map(one, boards):
            if jobs is None:
                bad.append("%s/%s:%s" % (b[0], b[1], code))
            else:
                jobs_by_board[b] = jobs
    arb = None
    if cfg.get("arbeitnow", True):
        code, arb = fetch_arbeitnow()
    if not jobs_by_board and not arb:
        print("NETWORK BLOCKED OR ALL BOARDS FAILED (%d tried). Fall back to searching." % len(boards))
        return 2
    total = sum(len(v) for v in jobs_by_board.values()) + len(arb or [])

    # ---- tracker rows -> actions
    tracked_ids, tracked_titles, by_ref = set(), set(), {}
    for r in rows:
        ref = parse_ref(r.get("Apply URL"))
        if ref:
            tracked_ids.add(ref[0] + ":" + ref[2])
            by_ref.setdefault(ref, []).append(r)
        if r.get("Apply URL"):
            tracked_ids.add(r["Apply URL"].strip().lower())
        tracked_titles.add((alnum(r.get("Company")), norm_words(r.get("Role"))))
    close, relink, upgrade, reopen, unknown = [], [], [], [], 0
    for ref, rs in by_ref.items():
        ats, slug, jid = ref
        board = jobs_by_board.get((ats, slug))
        for r in rs:
            if r.get("Status") != "To apply":
                continue
            live = r.get("Live")
            page = r.get("url") or r.get("Apply URL")
            if not board:
                unknown += 1
                continue
            ids = {j["id"] for j in board}
            if jid in ids:
                if live == "Unverified":
                    upgrade.append(page)
                elif live == "Closed":
                    reopen.append(page)
                continue
            if live not in ("Open", "Unverified"):
                continue
            if not board:
                continue
            rt = norm_words(r.get("Role"))
            same = [j for j in board if difflib.SequenceMatcher(None, rt, norm_words(j["title"])).ratio() >= 0.9]
            if len(same) == 1:
                relink.append((page, same[0]["url"], r.get("Role")))
            else:
                close.append((page, r.get("Role"), r.get("Company")))
    dups = [(k, v) for k, v in by_ref.items() if len(v) > 1]

    # ---- candidates
    cands = []
    pool = [j for v in jobs_by_board.values() for j in v] + (arb or [])
    for j in pool:
        t = j["title"]
        tier = 1 if rx1.search(t) else 2 if rx2.search(t) else 3 if rx3.search(t) else 0
        if not tier or rx_exc.search(t):
            continue
        locs = " | ".join(j["locs"])
        if j["ats"] == "arbeitnow" and not j["remote"]:
            continue
        if not (rx_reg.search(locs) or j["remote"]):
            continue
        locs_list = j["locs"] or [""]
        if all(rx_non.search(x) and not rx_reg.search(x) for x in locs_list if x) and any(locs_list):
            continue
        if j["ats"] + ":" + j["id"] in tracked_ids or j["url"].strip().lower() in tracked_ids:
            continue
        ck = alnum(j.get("company") or j["slug"])
        if any((ck == c or (len(c) >= 4 and (c in ck or ck in c))) and norm_words(t) == nt for c, nt in tracked_titles):
            continue
        age = age_days(j["pub"], today)
        if age > cfg["report_max_age_days"]:
            continue
        score = {1: 60, 2: 40, 3: 15}[tier] + max(0, 14 - age) + (5 if j["pay"] else 0) + (6 if rx_pri.search(locs) else 4 if re.search(r"europe|emea|\beu\b", locs, re.I) else 0)
        flags = flags_for(j["desc"])
        if any(f.startswith("SECTOR?") for f in flags):
            score -= 15
        if "MGMT?" in flags:
            score -= 10
        j.update(tier=tier, score=score, flags=flags, age=age)
        cands.append(j)
    cands.sort(key=lambda j: -j["score"])

    # ---- eligibility from the posting page's structured data (Ashby only), best candidates first
    checks = 0
    for j in cands[: cfg["max_page_checks"] * 2]:
        if j["ats"] != "ashby" or checks >= cfg["max_page_checks"] or time.time() - T0 > 200:
            j["elig"] = "from location text" if j["ats"] != "ashby" else "not checked"
            continue
        code, page = get(j["url"], accept="text/html", timeout=20, tries=1)
        checks += 1
        label, adj = classify(countries_from_page(page), cfg["home_country"], cfg["home_iso"]) if code == 200 else ("page fetch failed", 0)
        j["elig"] = label
        j["score"] += adj
        time.sleep(0.15)
    for j in cands:
        j.setdefault("elig", "from location text" if j["ats"] != "ashby" else "not checked")
    cands = [j for j in cands if not j["elig"].startswith("NOT EU")]
    cands.sort(key=lambda j: -j["score"])

    # ---- report
    L = []
    L.append("SWEEP %s | boards read %d/%d | postings read %d | tracker rows %d | seconds %d" % (today, len(jobs_by_board), len(boards), total, len(rows), time.time() - T0))
    if bad:
        L.append("boards that failed (%d): %s" % (len(bad), ", ".join(bad[:10])))
    L.append("tracker: to CLOSE %d | to RELINK %d | to upgrade Unverified->Open %d | to REOPEN %d | rows on unreadable boards %d | duplicate postings %d" % (len(close), len(relink), len(upgrade), len(reopen), unknown, len(dups)))
    L.append("== CLOSE (no longer on the company's board): page | role | company")
    for p, role, co in close[:60]:
        L.append("C|%s|%s|%s" % (p, (role or "")[:50], co))
    L.append("== RELINK (same title is live under a new id): page | new url | role")
    for p, new, role in relink[:30]:
        L.append("R|%s|%s|%s" % (p, new, (role or "")[:40]))
    L.append("== UPGRADE Unverified->Open (confirmed on board): " + " ".join(upgrade[:60]))
    if reopen:
        L.append("== REOPEN (marked Closed but live): " + " ".join(reopen[:20]))
    for k, v in dups[:8]:
        L.append("DUP|%s/%s/%s|rows:%s" % (k[0], k[1], k[2][:8], " ".join(("%s@%s" % ((x.get("Role") or "?")[:26], (x.get("url") or "?")[-32:])) for x in v)))
    L.append("== NEW ROLES not in the tracker, best first (%d found, showing %d). T=tier" % (len(cands), min(len(cands), cfg["max_report"])))
    per, shown = {}, []
    for j in cands:
        k = j.get("company") or j["slug"]
        per[k] = per.get(k, 0) + 1
        if per[k] <= 3:
            shown.append(j)
    for i, j in enumerate(shown[: cfg["max_report"]], 1):
        L.append("%d|T%d|s%d|%s|%s|%s|pub %s|%s|%s|%s|%s|%s" % (
            i, j["tier"], j["score"], j.get("company") or j["slug"], j["title"][:70], " ; ".join(j["locs"])[:70], j["pub"] or "?",
            j["pay"] or "pay n/a", j["elig"], ",".join(j["flags"]) or "-", j["url"], re.sub(r"\s+", " ", j["desc"])[:170].replace("|", "/")))
    rep = "\n".join(L)
    open(os.path.join(a.out, "report.txt"), "w").write(rep)
    json.dump(dict(close=close, relink=relink, upgrade=upgrade, reopen=reopen, cands=cands[:200]), open(os.path.join(a.out, "actions.json"), "w"))
    print(rep)
    return 0


if __name__ == "__main__":
    sys.exit(main())
