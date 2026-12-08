---
name: weekly-recap
description: >
  Friday-morning recap of what I got done this week: applications sent, calls held and their
  scores, outreach and referral asks sent, replies in, stage moves, what I built or published,
  checked against the plan Sunday's weekly-prep set. Use for "weekly recap", "what did I get done
  this week", "Friday digest", "weekly update", and in the Friday Weekly Recap cloud task. Reads
  Notion, Gmail sent, calls/, companies/, drafts/, recommendations/, git log and sessions/chats;
  writes digests/. Sends nothing.
metadata:
  needs: notion-api gmail
  uses-skills: notion-crm crm-sync humanizer
  runs-in: local cloud
  reads: Notion, Gmail sent, calls/, companies/, drafts/, recommendations/, git log, sessions/chats
  writes: digests/ weekly recap
---

# Weekly recap (Friday morning)

Replaced `weekly-update` on 2026-12-04; the "next week" part moved to `weekly-prep` (Sunday).
The two skills are a loop: Sunday's prep sets the plan, Friday's recap grades it, the recap's
"carry into next week" feeds the next prep.

Reads: Notion (through `notion-crm`, read it first), Gmail sent on e@emmetreilly.com (check the
account, CLAUDE.md non-negotiable 6), `calls/`, `companies/`, `drafts/`, `recommendations/`,
`resume/`, `git log`, `sessions/chats/`, this week's `digests/*-prep.md` and last week's
`digests/*-recap.md`. Writes: `digests/YYYY-MM-DD-recap.md` (the Friday's date).

## The window
From the last recap's date (newest `digests/*-recap.md`) to now. No earlier recap: the 7 days
before today. Every item below needs a date inside the window and a source.

## Steps
1. **Sync first.** Locally: `crm-sync` quick mode, unless it already ran this session. In the cloud
   task: the weekday CRM Sync ran an hour earlier; skip it.
2. **Collect what happened.** `notion.py query <db> --json`, then filter dates in Python (the
   script has no date filter). Keep the source for each item.
   - Applications: `Applied` in window = applications sent. Rows created in window = new deals.
     Dated Notes lines in window = stage moves. Referral now Asked or Referred = asks made.
   - Calls: `Date` in window and Status Completed, with Score, Grade and Writeup path.
   - Contacts: `Last touch` in window. Status Reached out = outreach I sent; Replied or Meeting set
     = they answered.
   - Job Leads: `Found` in window = what Scout added; leads I moved to Shortlisted, Pass or
     Applying.
   - Gmail: `in:sent after:<window start>`. The only proof that a message went out. A file in
     `drafts/` counts as sent only if its message is in Sent or I said I sent it.
   - Repo: `git log --since=<window start> --name-status` for files added under `companies/`
     (tailored resumes and cover letters), `calls/` (preps and scorecards), `drafts/`,
     `recommendations/`, `resume/`, `docs/`. Skim `sessions/chats/` for the window, my prompts
     only, for work that left no file (practice, research, things built).
   - Published: a LinkedIn post counts as posted only if a chat, an email or I confirm it.
     Otherwise "drafted, not confirmed posted".
3. **Grade the plan.** Read this week's `digests/*-prep.md`. For each top outcome and each planned
   item: Done, Partly or Not done, with the evidence or the reason if one is on file. No prep file
   for the week: skip this section and say so in one line.
4. **Fix Notion gaps.** If Gmail or a file shows something Notion does not have (an outreach sent,
   an application submitted, a reply), update the row now through `notion-crm` with the
   `crm-sync` rules, and list the change at the bottom.
5. **Write the file**, run the prose through `humanizer` (CLAUDE.md non-negotiable 8), save it.
   In the cloud task: commit and push the file; if a push to main is refused, push a branch and
   say so in the run summary.

## Output (one screen first, detail below a rule)
1. **The week in three lines.** Headline counts: applications sent, outreach sent, referral asks,
   calls held with the average score, replies in. Then the one thing that moved most.
2. **Plan vs done.** Each top outcome from Sunday: Done / Partly / Not done, one line each.
3. **Done**, grouped: Applications, Calls (score, grade, link to the scorecard), Outreach and
   referrals, Pipeline moves, Built or published, Other. One line each: date, what, source.
4. **Still open from this week.** Drafts written but not in Gmail Sent; replies I owe; follow-ups
   promised on calls (the scorecards' next steps); thank-yous not sent within 24 hours.
5. ---
6. **Live deals**, latest stage first, one line each: company, role, stage, last contact, next
   action with date, last score. No next action: say so plainly.
7. **Funnel.** Counts by stage and the change since the last recap; reply rate on outreach sent
   this week; screen-to-next-round rate so far. If the top is thin, how many new applications or
   referral asks keep it healthy.
8. **Score trend.** Last three scorecards: the dimension that moved, the one still dragging.
9. **Carry into next week.** Three lines at most. `weekly-prep` reads this section first.
10. **Notion changes made** in step 4, if any.

## Rules
- Only facts from Notion, Gmail, the repo and my chats, each with a date (non-negotiable 1).
- Drafted is not sent. Scheduled is not held. Say which.
- Counts are honest: a week with no applications says 0 and why, if the reason is on file.
- Plain text, no emojis, dates as YYYY-MM-DD, short.
- Never sends or drafts in Gmail. Never moves a Stage except through `crm-sync` rules in step 4.
