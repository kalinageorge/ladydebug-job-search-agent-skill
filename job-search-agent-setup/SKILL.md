---
name: job-search-agent-setup
description: Set up a personalised daily job search agent for someone. Interviews them to work out what they actually want and what rules out a role, builds two Notion databases (a job tracker and a dream-companies watchlist), then writes the standing prompt for a scheduled task that fills those databases every day. Use when someone wants an automated job hunt that runs while they are away, or when adapting an existing one for a new person.
---

# Job search agent: setup

## What this builds

Three things, in order:

1. **A profile** of the person: where they want to go, what their background actually buys them, and what rules a role out.
2. **Two Notion databases**: a job tracker that holds one row per role, and a watchlist that holds one row per company they would be excited to work for.
3. **A standing prompt** for a scheduled task. Each run searches, logs new roles into the tracker, iterates the watchlist, drafts outreach messages, and sends one notification.

The person is not watching while it runs. That shapes every decision below: the agent has to judge for itself, log its uncertainty in writing, and never invent a figure to fill a field.

## The one principle that makes this work

Most job search automation fails by filtering too hard. It matches job requirements against a CV, finds a gap, and drops the role. The person ends up with a list of things they are already qualified for, which is the opposite of useful when they are trying to change direction.

This agent does the reverse. It includes a role when **some** of the background plausibly transfers, logs the gap honestly in a `Bridge:` note, and lets the person decide. It excludes only on hard blockers: work rights, a language they lack, an excluded sector, or a role shape they have refused.

Two separate scores carry the nuance:

- **Fit** is how well the CV matches. It can be low.
- **Passion** is how much they would enjoy the work. It can be high.

A Stretch role with the top passion score is often the best row on the list. Keep these two columns apart and say so in the notes when they diverge. Collapsing them into one "match score" destroys the whole point.

---

## Stage 1: Interview

Ask in the blocks below. Do not fire all of it at once. Use a question tool where one is available, four questions at a time at most, and follow up in prose where an answer is thin.

The answers in **Block B** matter more than everything else combined. If someone gives a vague answer there, keep going until it is concrete. Everything downstream is derived from it.

### Block A: Who they are now

- Current and most recent roles, employer size, how long, and what they owned.
- The skills they would call theirs, grouped by kind. Press for specifics: tool names, the scale they worked at, the thing they built.
- Certifications and formal qualifications.
- Languages, with a level for each, and whether each is good enough to work in.
- Why they are leaving or why they left.

Then ask the question people usually skip: **what are the gaps they want named honestly when a posting demands them?** Someone who says "no hands-on CRM ownership, Python is at coursework level, no formal product title" has given the agent what it needs to write an outreach message that does not oversell. Without this, the messages read as inflated and get ignored.

### Block B: Where they want to go

This is the part to get right.

- What do they want to be doing in two years? Push past job titles to the verb. "I want to build the product" is usable. "Something in tech" is not.
- What are they deliberately moving **away** from? Name it. The agent needs to know which of their strengths is leverage and which is a box.
- Their categories of joy. Four to eight words or short phrases. Ask what work they have lost an afternoon to.
- Company size and culture they want. Seed startup, scale-up, large company, agency, consultancy, solo contracting.
- A one-line positioning statement, in their words: who they are at the intersection of, and where they are heading.

Then build the **role tiers** with them. Three tiers, each a list of job titles:

- **Tier 1**: the roles that are the destination. Include titles they have never held. This is the whole point.
- **Tier 2**: strong technical or professional adjacency. A sideways move that keeps the door open.
- **Tier 3**: roles close to what they do now. Log these, rank them low.

Write the tiers out and read them back. People correct them, which is where the useful detail arrives.

### Block C: Hard blockers

Everything here is a reason to exclude a role. Keep the list short, because a long one starves the search.

- **Work rights.** Which countries can they work in without sponsorship? Which regions count as eligible? Treat phrases like "Remote EMEA" or "Europe - Remote" as eligible unless a posting enumerates a country list that excludes everywhere they can work from.
- **Visa sponsorship.** Will they take a role that sponsors? If yes, which destinations are worth searching?
- **Relocation.** Which cities would they actually move to? Surface those first when quality is equal.
- **Language.** Which languages would rule a posting out if it demanded native or fluent command?
- **Role shape.** Do they want to manage people? If they refuse, exclude Head of, Director with reports, and anything that says "lead a team". Many strong candidates want to stay individual contributors and get buried in management postings.
- **Contract types.** Permanent only, or are contract, fixed-term and freelance acceptable?
- **Excluded sectors.** Ask directly: which industries would they turn down whatever the role or the pay?

On excluded sectors, write a clear instruction for each one, including the B2B suppliers that serve it. Gambling, adult content and games all hire heavily for analytics, growth and product skills, so an excluded sector will keep producing tempting roles. The agent needs an explicit line telling it to read what the company sells and to treat a measurement-heavy role in an excluded sector as the trap it is. Also list the **adjacent sectors they have not excluded**, so borderline cases get logged with a flag and not silently dropped.

### Block D: Money

- Target salary, with currency and period.
- Walk-away figure.
- Contract rate target and floor, if contracting is in scope.
- Whether equity matters.

The rule to carry into the prompt: **never exclude on pay, always flag it.** Record the pay exactly as the posting states it, in the currency and period the posting uses, with gross or net if stated. Write `Not stated` when there is none. Never estimate, never convert, never copy a figure from a different posting. If a figure comes from a salary-estimate site, say so in the field.

### Block E: Culture

- What has made a job bad for them before?
- Which phrases in a posting would be a warning sign?
- What is a genuine plus worth noting?

Turn the answers into a `CULTURE FLAG:` instruction that quotes the exact wording the agent saw.

### Block F: Outreach

- Will they message people directly, or only apply through forms? Direct outreach is where this agent earns most of its keep.
- Which channel? LinkedIn connection notes cap at 200 characters on a free account, which is why the drafts come in two parts.
- Tone. Ask for examples of messages they would and would not send.
- Who to aim at: founder, hiring manager, recruiter, or a team member, by company stage.
- Do they want the agent to send anything? **Default to no.** The agent drafts, the person sends.

### Block G: Sources

Which boards and sites fit their field and geography? Ask what they already check. Their answer is usually better than a generic list.

### Block H: Operations

- Timezone, and when they want the run to happen.
- Notification channel and how much detail they want.
- Any connectors they want used, and whether paid tools are in scope with a cost ceiling.

---

## Stage 2: Write the config

Collapse the interview into a short config block. Keep it tight, because it gets pasted into the standing prompt and read on every run.

```
PROFILE
  Name, base city, country
  Work rights:
  Languages: (and which are not workable)
  Background, grouped: (3-5 groups, specifics inside)
  Certifications:
  Gaps to name honestly:

DIRECTION
  Destination, as a verb:
  Moving away from:
  Categories of joy:
  Positioning line:
  Company size and culture:

TIERS
  Tier 1 (the destination):
  Tier 2 (adjacency):
  Tier 3 (log, rank low):

HARD BLOCKERS
  Eligibility:
  Sponsorship in scope:
  Relocation cities:
  Excluded languages:
  Role shape:
  Contract types:
  Excluded sectors, with the suppliers that serve them:
  Adjacent sectors NOT excluded:

MONEY
  Target / walk-away / contract target / contract floor:

CULTURE
  Red flag phrases:
  Plus signals:

OUTREACH
  Channel, tone, who to aim at by stage:
  Agent sends nothing.

SOURCES
  Ranked list:

OPS
  Timezone, run time, notification channel, connectors, cost ceiling:
```

---

## Stage 3: Build the Notion databases

Create both, fetch each data source to get its `collection://` URL, and put those URLs in the standing prompt. The agent needs the collection URL to write rows.

### Database 1: job tracker

One row per role.

| Property | Type | Notes |
|---|---|---|
| Role | Title | |
| Company | Text | Feeds the two search-link formulas |
| Location | Select | Their eligible regions plus relocation cities, plus the ineligible values so a rejected row can still be recorded: `US only`, `Germany only` and similar |
| Fit | Select | `Top match`, `Strong`, `Possible`, `Stretch`, `Ruled out`, `Watch` |
| Passion points | Select | `♥♥♥`, `♥♥`, `♥`, `♡`. Exactly four values |
| Best fit | Formula | The sort key. See below |
| Salary | Text | Text, never number, because it has to hold currency, period and caveats |
| Live | Select | `Open`, `Closed`, `Unverified`, `Watch - no posting` |
| Status | Select | `To apply`, `Applied`, `Interviewing`, `Rejected`, `Offer`, `Not pursuing` |
| Apply URL | URL | The dedup key |
| Date found | Date | |
| Date applied | Date | |
| Notes | Text | Why it fits, source, caveats, flags, the `Bridge:` line |
| Outreach message | Text | Connection note plus follow-up |
| Contact named in posting | Text | Only a person the posting itself names |
| Outreach status | Select | `Not started`, `Connection sent`, `Messaged`, `Replied`, `Follow up due`, `Done` |
| Find recruiters | Formula | Search link built from Company |
| Find decision makers | Formula | Search link built from Company |
| Interview 1 / Interview 2 / Offer | Checkbox | The person's own tracking |

**Default view:** sort by `Best fit` descending, then `Date found` descending.

### The formulas

Written for this purpose. Check them against the Notion formula editor after pasting, and adjust the property names if yours differ.

`Best fit`. Fit sets the tens digit, passion breaks the tie, and dead rows sink.

```
if(
  or(
    prop("Status") == "Rejected",
    prop("Status") == "Not pursuing",
    prop("Fit") == "Ruled out",
    prop("Live") == "Closed"
  ),
  0,
  (if(prop("Fit") == "Top match", 50,
   if(prop("Fit") == "Strong", 40,
   if(prop("Fit") == "Possible", 30,
   if(prop("Fit") == "Stretch", 20,
   if(prop("Fit") == "Watch", 10, 0))))))
  +
  (if(prop("Passion points") == "♥♥♥", 3,
   if(prop("Passion points") == "♥♥", 2,
   if(prop("Passion points") == "♥", 1, 0))))
)
```

`Find recruiters`:

```
if(empty(prop("Company")), "",
  link("Find recruiters",
    "https://www.linkedin.com/search/results/people/?keywords="
    + replaceAll(prop("Company"), " ", "%20")
    + "%20recruiter%20OR%20talent%20OR%20people"
  )
)
```

`Find decision makers`. Change the titles to suit their Tier 1.

```
if(empty(prop("Company")), "",
  link("Find decision makers",
    "https://www.linkedin.com/search/results/people/?keywords="
    + replaceAll(prop("Company"), " ", "%20")
    + "%20head%20of%20product%20OR%20founder%20OR%20VP%20product"
  )
)
```

Tell the agent in the standing prompt never to write to any of these three columns.

### Database 2: dream companies watchlist

One row per company, so outreach can start before a role is posted.

| Property | Type | Notes |
|---|---|---|
| Company | Title | |
| Passion points | Select | Same four values. Here it scores the company |
| What they do | Text | Written from what was actually read, with the source |
| Why she or he would love it | Text | Honest, including the caveat that lowers the score |
| Category | Multi-select | Their own domains |
| Hiring in | Multi-select | Same geography values as the tracker |
| Stage | Select | `Seed`, `Series A`, `Series B`, `Series C+`, `Scale-up`, `Public` |
| Status | Select | `Roles open now`, `Watch - no roles`, `Applied`, `Ruled out` |
| Open roles for her or him | Number | Count of Tier 1 and Tier 2 matches at last check |
| Careers URL | URL | |
| Last checked | Date | Drives which rows get rechecked |
| Roles to target | Text | Titles worth searching or asking about |
| Who to contact | Text | Titles, for approaching before a posting exists |
| How her or his experience adapts | Text | The mapping and the gap |
| Outreach message | Text | Written for a cold approach with no open role |
| Outreach status | Select | Same six values |
| Find recruiters / Find decision makers | Formula | Same two formulas |

**Default view:** filter `Open roles > 0`, sort by `Last checked` descending. Build a second unfiltered view sorted by `Last checked` ascending, because the agent needs to see the stalest rows and the filtered view hides them.

---

## Stage 4: Write the standing prompt

The prompt is the agent. Write it as a complete standalone instruction, because every run starts in a fresh session with no memory.

Sections, in this order:

1. **One opening line** saying what the run does and that nobody is watching.
2. **The profile**, from Stage 2.
3. **Where they want to go**, with a heading that says it drives everything below.
4. **The most important rule**: do not filter on a 1:1 match. Spell out that missing experience is logged as `Stretch` with the gap named, and that only hard blockers exclude.
5. **Excluded sectors**, with the instruction to read what the company sells, the named examples already ruled out, the adjacent sectors that stay in, and the `SECTOR CHECK:` flag for anything unclear after one look.
6. **Eligibility**, hard blockers only.
7. **Target role shapes** in the three tiers.
8. **Passion scoring**, with a plain description of each of the four values. Add: score the role, not the company.
9. **The sort column**, with a note never to write to it.
10. **Salary rules**: record exactly, `Not stated` when absent, never estimate or convert.
11. **Pay floor and culture**: flag, never exclude. Give the exact `PAY FLAG:` and `CULTURE FLAG:` prefixes.
12. **Outreach**: the two-part format, the 200-character cap, the one-true-detail rule, the only-true-facts-about-them rule, the honest-gap rule for stretch roles, tone, and who to aim at by stage.
13. **The source list**, numbered, with the instruction to use all of them every run and to rotate which get depth. Put the free board sweep (see "The free board sweep" below) first, ahead of any search.
14. **Database 1 instructions**: the collection URL, query existing rows for dedup first, the full field list for a new row, how many rows to recheck, how many to backfill, and which statuses never to touch.
15. **Database 2 instructions**: the collection URL, how many companies to add, how many to recheck oldest first, and the backfill rules.
16. **The report**: what the summary must contain, a word limit, and the closing instruction to name the single best row to act on today, led by passion and not by CV match.

### The free board sweep (add this, it is the cheapest source there is)

`scripts/job_sweep.py` is a standard-library Python script that reads company boards straight from the public Ashby, Greenhouse and Lever feeds (plus Arbeitnow) and prints one compact report. It costs nothing, needs no key and writes nothing. The agent runs it in Bash at the start of every run and acts on the report.

What the report contains:

- **CLOSE**: tracker rows whose posting id is no longer on the company's board. This is the only reliable closed-detection; re-fetching a posting page is not.
- **RELINK**: the same title is live under a new id (companies re-post). Point the row at the new URL instead of closing it.
- **UPGRADE**: rows marked `Unverified` that are confirmed on the board, so they can become `Open`.
- **Duplicates**: several rows pointing at the same posting.
- **NEW ROLES** not in the tracker, ranked by tier, recency, pay and region, capped per company, each with pay (from the feed, or pulled from the description and marked as such), location, publish date, applicant-country eligibility, and risk flags (`MGMT?`, `LANG:<language>`, `SECTOR?:<word>`, `visa/relocation`).

How the agent uses it:

1. Fetch the script from this repo's raw URL (`https://raw.githubusercontent.com/<you>/<repo>/main/job-search-agent-setup/scripts/job_sweep.py`) into the sandbox. If you would rather not depend on a URL, paste it into the prompt.
2. Query the tracker once for `url`, `Apply URL`, `Status`, `Live`, `Role`, `Company`. Make the query result large on purpose (add `Notes||Notes||Notes||Notes AS pad`) so the Notion tool saves it to a file instead of returning it inline, then pass that file's path with `--tracker`. Query the watchlist the same way for `Careers URL` and pass it with `--watchlist`.
3. Write a small config (`exclude_slugs`, `extra_boards` as `[["ashby","slug"], ...]`, optionally your own `tier1`/`tier2`/`tier3` title regexes, `region`, `home_country`/`home_iso`) and run `python3 job_sweep.py --config cfg.json --tracker ... --watchlist ...`.
4. Apply the CLOSE/RELINK/UPGRADE lists with a hard cap (for example 30 closures per run), only to rows whose Status is still the untouched one (`To apply`). Never touch Applied, Interviewing, Rejected or Offer rows.
5. Take the top new roles, read the posting, apply the person's own exclusions and judgement (the script's regexes are a crude first pass, not a decision), and log up to a daily cap.
6. If the script prints `NETWORK BLOCKED` and exits with code 2, the sandbox cannot reach the boards. Fall back to search, and say so in the summary.

`python3 job_sweep.py --probe slugs.txt` takes a list of company slugs and prints which ones have a readable board on Ashby, Greenhouse or Lever. Use it to widen coverage for free.

**Check the sandbox's network settings first.** Scheduled cloud runs often start with an allow-list of hosts. If `api.ashbyhq.com`, `jobs.ashbyhq.com`, `boards-api.greenhouse.io`, `api.lever.co` and `www.arbeitnow.com` are not allowed, every call fails with a 403 from the proxy. Allow those hosts in the environment's network settings, or the sweep cannot run. Test with a one-off read-only task before you rely on it.

### Rules worth copying verbatim

These are the ones that keep the output trustworthy:

- `Never invent a role, company, salary, person or URL you did not verify.`
- `Use the placeholder [Name] for the person, never invent one.`
- `Fill "Contact named in posting" ONLY when the posting text itself names a contact. Never guess a name, never infer or construct an email address, never record a personal email or phone number.`
- `Include exactly one specific, true detail about the company or the role that you actually saw in the posting or on the company site. Never invent a product launch, funding round or news item.`
- `Do NOT change rows where Status is Applied, Interviewing, Rejected or Offer. Do NOT change an Outreach status the person has already moved off "Not started".`
- `When a page is JavaScript-gated, still log the role with Live = "Unverified" and a note saying what could not be read.`
- `Never delete a row. A company that turns out to be a poor fit gets Status = Ruled out and a reason.`

### Numbers that worked

Tune these, and keep them explicit in the prompt so each run is bounded.

- About 60 tool calls per run once the sweep does the heavy lifting (75 without it).
- New rows per run: 20 to 40 from the sweep plus a few from search. Closures per run: up to 30.
- Recheck 5 open rows, oldest first.
- Backfill up to 10 passion scores, 8 salaries, 6 outreach messages.
- Add 1 to 3 watchlist companies, recheck 3 to 5, backfill up to 5.
- Summary under 200 words.

---

## Stage 5: Schedule it

Create a scheduled task with the standing prompt. Daily is the right cadence for an active search.

- Use their local timezone.
- Avoid the top of the hour and the half hour, because that is when most scheduled work queues up. Pick a minute like :37.
- Avoid 6am to 9am Pacific, which is a congested window.
- Tell them in one sentence which approval setting the task got, and that they can change it in the task's settings.

---

## Field notes

Things learned the hard way. Put the relevant ones into the standing prompt so each run does not rediscover them.

**Pages that resist automated reading.** Company board listing pages are usually rendered in the browser, so a fetch returns an empty shell. Individual posting pages usually work. Some sites block automated fetches of posting pages entirely, dev.bg and Upwork among them, which means the role still gets logged with `Live = Unverified` and a note. Welcome to the Jungle is gated past the intro, so log from the search snippet and expect no salary.

**Applicant tracking system APIs are the best source of truth.** They are free and need no key.

- Ashby: `https://api.ashbyhq.com/posting-api/job-board/<org>?includeCompensation=true`. One call returns every posting with id, title, locations, `isRemote`, `publishedAt`, `jobUrl` and structured compensation (`compensationTierSummary`). In a real tracker, about a third of the roles that were still not in it published a pay range, while the agent had been logging `Not stated` for all of them because it was reading through a summarising fetch.
- Greenhouse: `https://boards-api.greenhouse.io/v1/boards/<token>/jobs?content=true` (title, location, `first_published`, content). Pay is in the description text, if anywhere. The `pay_input_ranges` field is empty on many boards.
- Lever: `https://api.lever.co/v0/postings/<slug>?mode=json` (title, categories, `workplaceType`, `createdAt`, `hostedUrl`, and `salaryRange` when published). A wrong slug returns an empty list, not an error.
- Arbeitnow: `https://www.arbeitnow.com/api/job-board-api`, remote-friendly European roles.

**Do not read big boards through a summarising fetch.** The fetch tool summarises and truncates. Across 105 Ashby boards the median response was 185 KB and 60 of them were over 150 KB (one was 3.8 MB), so most boards were read partially. A role missing from a truncated read is not proof it is gone. Read the JSON in Bash with a script instead; that is what the sweep does.

**Applicant-country eligibility is not in the feed.** For Ashby it is in the posting page's `application/ld+json` block (`applicantLocationRequirements`). The country names are inconsistent (`ES`, `USA`, `US`, `Bosnia`), so normalise to ISO codes before comparing. A role that lists only countries you cannot work in is a wasted application; a role that lists your country is worth a note. No list at all means unknown, not allowed.

**Closed-detection is an id diff.** If a tracked posting id is not on a board you read in full (non-empty, HTTP 200), it is closed. If the same title is live under a different id, the company re-posted it: relink. Never close on a board that errored or returned zero jobs. In a real tracker, 55% of the open-looking Ashby rows were already gone from their boards, and about one in ten of those was a re-post.

**Cached copies lie about freshness.** A fetch may return a page captured weeks earlier. Check the retrieval date before concluding a role is still open, and record what the date was.

**A fetched or searched page is not proof a role is open.** In one real run, five of seven roles logged as `Open` from a page fetch and search snippets turned out to be gone: two redirected to the board with `?error=true`, one returned 404, one redirected to the careers home page. The fetch tool had returned stored copies. Tell the agent: when the board sweep cannot run, log every new role as `Unverified` with a note that it was not confirmed live, use `Open` only when the fetch shows today's retrieval date and an active apply form, and never name a role "best to act on today" unless it was confirmed live. You can check a link yourself with `curl -sL -o /dev/null -w "%{url_effective}"`; a redirect to the board root or an `error=true` query means the posting is gone.

**Board indexes are better than single postings for live checks.** To find out whether a role closed, read the company's board and look for the title. A single posting page often still renders an apply form after the role is gone.

**Founder hiring posts are low yield.** Searches for recent public hiring posts return results years old. Run the search, expect nothing, and say "none found" in the summary when that is the truth.

**Notion's query allowance is shared and finite.** SQL and rows-mode queries draw on a workspace allowance that everyone and every connected app shares, and it runs out. Do all duplicate checking early in the run, in as few queries as possible, and pull a compact list of company names and apply URLs in one go. A saved database view keeps working after the allowance is gone, so build the unfiltered view described above as a fallback.

**Keep page-creation payloads small.** Creating Notion pages fails to parse when the payload gets large. Two rows per call is reliable when the notes and outreach fields are long.

**Duplicates accumulate.** Normalise the key before comparing. The canonical key for an ATS posting is board slug plus posting id, lower-cased, so `jobs.ashbyhq.com/Clera/<id>`, `.../clera/<id>`, and `.../<id>/application` are one role. Dedup on that key first, then on `Apply URL`, then on company plus role. In a real tracker, 16% of rows were surplus duplicates caused by URL-text matching alone. A board-only link (no posting id) cannot be checked; replace it with the real posting URL when one is found. The same role shows up on several boards with different URLs, so the second check matters. Expect to find duplicate rows from earlier runs and leave them for the person to clear. When the same posting appears with conflicting `Live` values, trust the sweep.

**Free direct APIs come before paid scrapers.** A pay-per-result Actor that does what the Ashby feed already does costs real money for no extra coverage: at about $0.002 a result, reading 105 boards unfiltered is around $6.50 a run, and even a one-day filter is roughly $0.19. The direct API gives the same postings for nothing and also includes the pay range. Keep paid tools for what has no free route (LinkedIn search, for example).

**Paid scraping tools are optional.** If the prompt names one, give it a hard ceiling: one run per session, a named actor, an expected cost, and a stop instruction if the cost comes back higher. Prefer Actors with limited permissions, and refuse any that ask for full account access. Tell the agent what to write in the summary when the tool is not connected, so a missing tool reads as a clear line in the report and not as silence.

**A connector that is not attached does not run.** An instruction to use a connector the scheduled task was never given fails silently every day. Check the task's connector list when you write the prompt.

**Replacing a scheduled task's prompt replaces the whole config.** A partial update can wipe the model and session settings. Re-send the full config, and read the live prompt before editing because the person may have changed it.

---

## Guardrails

- The agent drafts outreach. The person sends it. Never wire up automated sending.
- Never record a personal email address or phone number, and never construct one from a name and a domain.
- Do not log into sites or scrape behind a login. Use what public search results show.
- Every claim in an outreach message has to be true about the person and traceable to something actually read about the company.
- `Not stated` is a correct answer. An estimate dressed up as a figure is not.
- When the agent cannot tell whether something is true, the uncertainty goes in writing into the row, where the person will see it at the moment they act on it.
