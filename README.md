# Job search agent: a Claude skill

A Claude skill that sets up a personalised daily job search agent. It interviews you about where you want to go and what rules a role out, builds two Notion databases (a job tracker and a dream-companies watchlist), then writes the standing prompt for a scheduled task that fills them every day.

The core idea: it does **not** filter on a 1:1 CV match. It logs stretch roles with the gap named honestly, and scores **Fit** (how well your CV matches) separately from **Passion** (how much you'd enjoy the work).

## Install

**Claude Code:** copy the `job-search-agent-setup` folder into `~/.claude/skills/`:

```bash
git clone https://github.com/kalinageorge/ladydebug-job-search-agent-skill.git
cp -r ladydebug-job-search-agent-skill/job-search-agent-setup ~/.claude/skills/
```

**Claude.ai / Claude Desktop:** zip the `job-search-agent-setup` folder and upload it under Settings → Capabilities → Skills.

Then ask Claude: *"Set up my daily job search agent."*

## What you need

- A Notion workspace connected to Claude
- Scheduled tasks available in your Claude app
- For the sweep: Python 3 in the task's sandbox, and network access to `api.ashbyhq.com`, `jobs.ashbyhq.com`, `boards-api.greenhouse.io`, `api.lever.co` and `www.arbeitnow.com` (cloud sandboxes often block these until you allow them)

## What it builds

1. **A profile**: your direction, what your background buys you, and your hard blockers.
2. **Two Notion databases**: a job tracker (one row per role) and a watchlist (one row per company).
3. **A free board sweep** (`job-search-agent-setup/scripts/job_sweep.py`): reads company boards on Ashby, Greenhouse and Lever directly, finds roles that closed or were re-posted, and ranks new roles with pay and country eligibility. No key, no cost, standard-library Python.
4. **A standing prompt** for a daily scheduled task that searches, logs roles, rechecks the watchlist, drafts outreach messages (you send them, never the agent), and notifies you.

See [`job-search-agent-setup/SKILL.md`](job-search-agent-setup/SKILL.md) for the full skill.

Made by [@ladydebug_](https://www.instagram.com/ladydebug_/).
