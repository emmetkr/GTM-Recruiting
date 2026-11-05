---
name: pipeline-review
description: >
  Every open Application in Notion: healthy, needs a nudge (drafted), stalled, or dead, with one
  move each. Use for "pipeline review", "how's my search going", "what needs attention", "who
  should I follow up with". Reads Notion and calls/; writes drafts/ and digests/; never sends.
---

# Pipeline review

Reads: Notion Applications (every row not Accepted / Rejected / Withdrawn; find them with
`notion-search` per company on the Job Search page, then fetch), their Contacts and Calls, the
latest scorecard in `calls/<Company>/`, Gmail for the last real touch if Notion is stale.
Writes: `drafts/`, `digests/YYYY-MM-DD-pipeline.md`.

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
