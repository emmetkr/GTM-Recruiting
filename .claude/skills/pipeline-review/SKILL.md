---
name: pipeline-review
description: >
  Every open Application in Notion: healthy, needs a nudge (drafted), stalled, or dead, with one
  move each. Use for "pipeline review", "how's my search going", "what needs attention", "who
  should I follow up with". Reads Notion and calls/; writes drafts/ and digests/; never sends.
metadata:
  needs: notion-api gmail
  uses-skills: crm-sync notion-crm humanizer job-recommender
  runs-in: local cloud
  reads: every open Notion Application, calls/, Gmail
  writes: drafts/ nudges, digests/ pipeline review
---

# Pipeline review

Reads: Notion Applications (every row not Accepted / Rejected / Withdrawn), their Contacts and
Calls, the latest scorecard in `calls/<Company>/`, Gmail. Writes: `drafts/`,
`digests/YYYY-MM-DD-pipeline.md`.

## First: sync (added 2026-12-04)
Run `crm-sync` in quick mode before judging anything. It loads every open deal with
`notion.py pipeline` (every row, not a search sample), checks each deal's Gmail for invites and
replies, and returns a verdict per deal (booked, replied, stalled, nudge-due, ok). Build the review
on those verdicts. A deal with a booked call is HEALTHY; never draft a nudge for it. (2026-12-04:
a nudge to James at Profound was proposed while his invite for 2026-12-08 sat in Gmail.)

## Status rules
- HEALTHY: next step has a future date and last contact under 7 days.
- NUDGE: waiting on them 5+ business days past what they said, or no dated next step. Draft a
  short specific nudge referencing the last conversation, with one line of value. Never "checking
  in".
- STALLED: 14+ days silent or two nudges unanswered. One last move: a different contact (check
  Contacts for a warm path), or let it go.
- DEAD: they said no, or 30+ days after two nudges. Propose Rejected/Withdrawn; never move a
  stage myself.

## Output
Per row: company, role, stage, status, reason with dates, the one move, draft path. Then totals
by stage, the three moves that matter this week, and the score trend across my last calls (which
rubric dimension to fix next).

## Feed outcomes back (added 2026-12-02)
For every Application whose Stage changed since the last review (Screen, Interviewing, Offer,
Rejected), record it with `picks.py outcome`. The Scout reads `state/` from the repo, so nothing
else needs refreshing. See `.claude/skills/job-recommender/SKILL.md`, section D, step 4.
A rejection found in email counts the same as one heard on a call.

## Stalled (added 2026-12-02)
The rule lives in `notion-crm` (`rules.py`) and `crm-sync` applies it. For each stalled deal, draft the one follow-up or recommend closing it.
