---
name: crm-sync
description: >
  Keep the Notion pipeline true to what actually happened: reads Gmail (and the calendar where it
  is connected) for replies, invites, confirmations and rejections, updates Applications, Contacts
  and Calls, moves quiet deals to Stalled, turns leads marked Applied into deals, and lists what
  needs a reply. Use at the start of every session before any pipeline work, for "sync", "what
  needs a reply", "update the pipeline", and in the weekday CRM Sync cloud routine. Reads email
  only; never sends, drafts, labels or deletes.
metadata:
  needs: notion-api gmail
  optional: google-calendar notion-mcp messages
  uses-skills: notion-crm job-recommender
  runs-in: local cloud
  reads: Gmail, the calendar, texts from Notion contacts (local only), every open Notion deal
  writes: Notion Applications, Contacts and Calls rows; job-recommender outcomes
---

# CRM sync

Read `notion-crm` first: every Notion read and write goes through its script and its rules. Gmail
must be signed in as e@emmetreilly.com; the Calendar connector is emmet@kartel.ai (see step 2).
Integrations are declared in the frontmatter. Two modes:
- **full** (the cloud routine, or "sync"): Gmail for the last 4 days, then everything below.
- **quick** (session start): the open deals only, Gmail since each deal's Last activity. Same steps.

Why this skill exists: on 2026-12-04 a session check read only Notion and told Emmet to nudge James
at Profound on 2026-12-07. James had sent a calendar invite for 2026-12-08 the day before. A deal is
never called stalled or due a nudge until its mail and calendar have been checked.

## Steps
1. **Load the pipeline.** `notion.py pipeline --json`. Each open deal comes with its contacts,
   their emails and a `gmail_query`. Also read Contacts for anyone at a company with no deal.
2. **Collect evidence, deal by deal.** Run each deal's `gmail_query` (add `newer_than:4d` in full
   mode for the inbox sweep, see step 3). Look for:
   - Invites: subject "Invitation:" or "Updated invitation", Calendly, GoodTime, Zoom or Meet links,
     "does Tuesday work" with a confirmed time. Record `{"kind": "invite", "date": <sent>, "when": <call day>}`.
   - Replies from anyone at the company: `{"kind": "reply", "date": ..., "who": ...}`.
   - Calendar (if connected): events naming the contact or the company, past 14 days and next 30:
     `{"kind": "meeting", "date": <day>, "when": <day>}`. Check which account the calendar
     connector is signed into; on 2026-12-04 it was emmet@kartel.ai, which does not see calls
     booked on the personal calendar. Invites to e@emmetreilly.com still arrive in Gmail, so the
     Gmail check is the one that must never be skipped.
   Write all of it to `/tmp/evidence.json` keyed by deal id.
   - Texts (local sessions only; a cloud task skips this and says so):
     `python3 .claude/skills/crm-sync/scripts/texts.py sweep`. It reads only threads with Notion
     contacts (matched by name to Mac Contacts and the contacts index, never by content), from each
     contact's Last touch, and skips personal people and ambiguous names. A reply from the contact
     counts as `{"kind": "reply", "date": ..., "who": ..., "via": "text"}`. If `check` fails, say
     "texts not read: Full Disk Access" in the summary and go on.
3. **Full mode only: sweep the inbox.** `newer_than:4d`, received and `in:sent`. ATS confirmations
   (Ashby, Greenhouse, Lever, Workday, "application received", LinkedIn "your application was
   sent"), recruiter and hiring-manager mail, take-homes, rejections, offers, and Emmet's own
   outreach to people at companies in Applications or Contacts. Ignore newsletters, job alerts,
   receipts, anything personal. `get_thread` only for threads that look relevant.
4. **Judge.** `notion.py assess --evidence /tmp/evidence.json`. Act on each verdict:
   - **booked**: Stage = the verdict's detail; Next step = "Call with <who>, <day> <time> PT
     (<source>)", keeping any still-useful part of the old next step; Next step date = the call
     day; Last activity = the invite date; append a dated Notes line saying any planned nudge is
     cancelled. Contact: Status = Meeting set, Last touch = invite date, Next touch = call day.
     Calls: create an Upcoming row if none exists for that company and day (Call = "<Company> -
     <who>, <round>", Date = start..end, Interviewer, Application, Takeaway = where it is held).
   - **replied**: Next step = "Reply to <who> re <topic>", Next step date = today, Last activity =
     the reply date. Contact: Status = Replied, Last touch = reply date.
   - **revive**: back to the real stage (Reached out, or Applied if a real application exists),
     clear Stalled reason, then treat it as booked or replied.
   - **stalled**: Stage = Stalled, Stalled reason in one sentence (who went quiet, since when,
     whether a follow-up was ever sent), dated Notes line.
   - **nudge-due**: leave Notion alone; list it for Emmet with a one-line nudge. Never draft or
     send it here.
5. **Apply the inbox sweep** (full mode). For each relevant thread not already reflected (Last
   touch or Last activity on or after the email date means it is):
   - Confirmation for an untracked role: Applications row, Stage Applied, Applied = email date,
     Source Outbound unless the thread shows an intro. An existing Drafting or Reached out row for
     that company and role moves to Applied instead. Link the Job Lead if one matches (same URL,
     or company + title) and set the lead's Status to Applied.
   - Emmet's outreach to a company with no application: Drafting → Reached out. No Applied date.
   - Emmet emailed a person: Contact Status Reached out (only from Suggested or To contact), Last
     touch = date, Next touch = date + 5 business days.
   - A new recruiter or interviewer not in Contacts: create the row (Added by Agent, Warmth Warm
     if they wrote first, Email only from a header), link the Application.
   - Rejection: Stage Rejected with a dated note. Offer: Stage Offer.
   - Then record outcomes for the recommender: `python3 .claude/skills/job-recommender/scripts/picks.py outcome "<Company>" <screen|interview|offer|rejected> "<what happened>" --role "<words>"`.
6. **Leads marked Applied.** `notion.py leads-applied`. For each: Applications row (Role = the
   posting title, Company, Stage = Applied or Drafting for Applying, Applied = the day it was
   marked, Posting URL, Last activity, Lead relation), and record it with
   `picks.py mark <url> applied`.
7. **Never:** move a Stage backwards (the script refuses), change Rejected / Withdrawn / Accepted
   rows, delete rows, overwrite Notes, invent a fact. An ambiguous thread leaves Notion unchanged
   and goes in the summary.

## Summary (short, plain, dates as YYYY-MM-DD)
(a) needs a reply from Emmet, most urgent first, one line each; (b) calls booked and what changed
for each; (c) deals moved to Stalled and why; (d) nudges due, one line each; (e) leads turned into
deals; (f) anything ambiguous that was skipped. In quick mode, say "nothing changed" when nothing
did, in one line.

## Local session without NOTION_TOKEN
Use the Notion connector instead (`notion-search` on the Job Search page, `notion-fetch`,
`notion-update-page`, collection ids in `notion-crm/references/schema.md`), apply the same verdict
rules by hand, and say in the summary that search returns a sample, not every row.
