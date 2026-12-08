---
name: weekly-prep
description: >
  Sunday-evening plan for the week ahead: every interview Monday to Friday with its prep status,
  follow-ups and nudges due, referral asks to send, drafts waiting for my OK, decisions only I can
  make, and the top three outcomes for the week, laid out day by day. Runs prep for the early-week
  calls and drafts the nudges. Use for "weekly prep", "plan my week", "what's on this week",
  "Sunday prep", and in the Sunday Weekly Prep cloud task. Reads Notion, Gmail, the calendar,
  calls/, drafts/, recommendations/ and Friday's recap; writes digests/, calls/ and drafts/.
  Sends nothing.
metadata:
  needs: notion-api gmail
  optional: google-calendar
  uses-skills: notion-crm crm-sync prep pipeline-review job-recommender humanizer my-context
  runs-in: local cloud
  reads: Notion, Gmail, the calendar, calls/, drafts/, recommendations/, Friday's recap
  writes: digests/ weekly prep, calls/ prep files, drafts/ nudges
---

# Weekly prep (Sunday evening)

The other half of `weekly-recap`. Friday's recap says what got done and what carries over; this
sets the week's plan, and next Friday's recap grades it.

Reads: Notion (through `notion-crm`, read it first), Gmail and Google Calendar (check which
account each connector is signed into; the calendar has been emmet@kartel.ai, which misses calls
on the personal calendar, so Gmail invites are the check that is never skipped), `calls/`,
`drafts/`, `recommendations/`, the newest `digests/*-recap.md`, `my-context`. Writes:
`digests/YYYY-MM-DD-prep.md` (the Sunday's date), prep files in `calls/`, nudges and asks in
`drafts/`.

## The window
Monday to Friday of the coming week. Anything overdue from before Monday counts too.

## Steps
1. **Sync.** `crm-sync` full mode: nothing syncs on weekends, so Friday's mail and Saturday's
   invites would otherwise be missed. Keep its verdicts (booked, replied, stalled, nudge-due).
2. **Read Friday's recap.** "Carry into next week" and "Still open from this week" come first in
   the plan. No recap: say so in one line and go on.
3. **Find every call this week.** Calls rows with Status Upcoming, Gmail invites, calendar events.
   For each: company, who, round, day and time PT, and whether a prep file exists in
   `calls/<Company>/` (name ends in `prep`).
4. **Run `prep`** for each call Monday to Wednesday that has no prep file. Thursday and Friday
   calls are listed with "prep Wednesday night" because intel changes during the week; run them
   too if I ask.
5. **Find what is due.**
   - Applications: Next step date in the window or overdue; open deals with no next step.
   - Follow-ups: `crm-sync` nudge-due and stalled verdicts. Draft each nudge to `drafts/` with the
     `pipeline-review` nudge rules (specific, references the last conversation, never "checking
     in"). A deal with a booked call never gets a nudge.
   - Referrals: Referral = Person found means the ask is not sent: draft it with the
     `job-recommender` ask rules. Referral = Asked with no answer for 5+ business days: one nudge.
   - Contacts: Next touch in the window or overdue; Suggested contacts from Outbound that I have
     not acted on (list the best three by Warmth, not all of them).
   - Leads: Shortlisted with no person found (find the person before anything else: job,
     person, referral, then apply); New leads at Fit 4-5 not yet triaged.
   - Drafts waiting for my OK: files in `drafts/` whose message is not in Gmail Sent. Each one is
     send, edit or kill.
   - Last week's `recommendations/` moves not acted on.
   - Hard dates: take-homes, application deadlines, offer deadlines (from Notes and Gmail).
6. **Pick the top three outcomes** for the week, by stage: Offer, then Interviewing, then Screen,
   then referral asks, then new applications. Outcomes, not tasks ("Profound screen moves to a
   next round", not "prep Profound").
7. **Write the file**, run the prose and every draft through `humanizer` (CLAUDE.md
   non-negotiable 8), save it. Update Notion for anything the steps changed (new Calls rows,
   Contacts Next touch for drafted nudges) in the same run. In the cloud task: commit and push
   `digests/`, `calls/` and `drafts/`; if a push to main is refused, push a branch and say so.

## Output (one screen first, detail below a rule)
1. **Top three outcomes** for the week, one line each.
2. **Day by day**, Monday to Friday: calls with time PT, who, round and prep status (ready, path,
   or "prep Wednesday night"); the thank-you due the same day; the follow-ups and asks dated that
   day. Empty days say "open: pipeline work" with the one best use of it.
3. **To send this week**: every draft waiting for my OK, with the path, the recipient and the
   reason to send it now.
4. **Decisions only I can make**, one line each (a stage to close, an offer date, which lead to
   chase).
5. ---
6. **Carried over** from Friday's recap, with where each item landed in the plan.
7. **Pipeline top-up**: open deals by stage; if the top is thin, how many applications or
   referral asks this week keep it healthy, and which leads to start with.
8. **Prep files and drafts made** in this run, with paths.

## Rules
- No fact without a source (non-negotiable 1). A call is on the plan only if a Calls row, an
  invite or an event shows it.
- Never sends anything and never creates Gmail drafts. Drafts go to `drafts/` (non-negotiable 2).
- A booked call is never a nudge.
- Plain text, no emojis, dates as YYYY-MM-DD, short. I scroll past long plans: the top section
  must fit on one screen.
