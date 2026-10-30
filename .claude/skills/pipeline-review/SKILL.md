---
name: pipeline-review
description: >
  Review every open application in my job-search tracker and say what to DO: what's stalled,
  what needs a follow-up nudge (with the nudge drafted), what's dead, and what's healthy. Use for
  "pipeline review", "how's my search going", "what needs attention", "who should I follow up
  with". Reads tracker.md and notes/; drafts nudges into drafts/; never sends.
---

# Pipeline review

Reads: `tracker.md`, every `notes/` file for open rows, `my-context`, `interview-playbook`.
Writes: `drafts/`, `digests/YYYY-MM-DD-pipeline.md`.

## Rules for each open row
- **Healthy:** next step has a date in the future and last contact is under 7 days old.
- **Needs a nudge:** waiting on them for more than 5 business days past what they said, or no
  date on the next step. Draft a short, specific nudge to `drafts/` (reference the last
  conversation from notes; one line of value, never just "checking in").
- **Stalled:** no contact for 14+ days, or two nudges unanswered. Suggest one last move (a
  different contact, a referral from my network if I've noted one) or let it go.
- **Dead:** they said no, or 30+ days of silence after two nudges. Propose moving it to Closed.
  Never move a stage yourself; propose it.

## Output
Per row: company, role, stage, status (HEALTHY / NUDGE / STALLED / DEAD), the reason with dates,
the one next move, and the draft path if any. Then: totals by stage, and the three moves that
matter most this week. Every date comes from the tracker or notes.
