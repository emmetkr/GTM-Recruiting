---
name: linkedin-inbox
description: >
  Read my LinkedIn from my own logged-in Chrome: regular messages, the Sales Navigator inbox (where
  InMail replies land), the job tracker (applied, viewed, closed), and notifications, plus what the
  Jack & Jill job agent has sent or tracked. Then update Notion the same way crm-sync does for
  email. Runs in the daily sweep, right after crm-sync, at the start of each local session; also
  for "check LinkedIn", "any LinkedIn replies", "what did I apply to on LinkedIn", "Jack and Jill".
  Read-only: never sends, replies, connects, accepts or clicks Apply.
metadata:
  needs: chrome notion-api
  uses-skills: notion-crm crm-sync
  runs-in: local
  reads: Jack & Jill emails and site, LinkedIn messages, Sales Navigator inbox, LinkedIn job tracker, LinkedIn notifications, Notion Applications and Contacts
  writes: Notion Applications and Contacts rows (replies, new applications, closed postings)
---

# LinkedIn inbox

Why it exists: on 2026-12-08 Stuart Vanden Heuvel (Distyl) answered an InMail in the Sales Navigator
inbox and Emmet applied to a stealth-startup role on LinkedIn. Neither was in Gmail, so crm-sync
missed both. LinkedIn is the second inbox; read it the same way.

Local only: it uses Claude in Chrome, Emmet's real browser and sign-in. A cloud task cannot run it.
Read the chrome-browser skill first. Open one new tab, close it at the end.

## Read, in this order
1. **Sales Navigator inbox**: https://www.linkedin.com/sales/inbox. `get_page_text` gives each
   thread's name, last line and date. Open any thread newer than the last run (or 7 days) whose
   person or company is in Notion Applications or Contacts, and read it with `read_page` on the
   conversation region. Long messages are cut in the accessibility tree; zoom the screenshot to read
   the rest.
2. **Messages**: https://www.linkedin.com/messaging/. The page renders no plain text; use `find`
   for the conversation list, or the search box with a name or company. Same rule for which threads
   to open.
3. **Job tracker**: https://www.linkedin.com/jobs-tracker/?stage=applied (click the "Applied" tab
   if the URL lands on Saved). Each card: title, company, location, "Applied Xh/d ago", "Posted",
   "Application viewed", "No longer accepting applications".
4. **Jack & Jill** (AI job agent, emails from jack@jackandjill.ai with role picks such as "Four new
   GTM and growth roles worth opening"). Gmail: `from:jack@jackandjill.ai newer_than:7d`; list each
   role it recommends and any role it says you applied to or were introduced for. If Emmet is signed
   in to the Jack & Jill site in Chrome, read his dashboard there too (URL: to find out on first run,
   then write it here). A recommended role that is not in Job Leads goes in the summary as a
   candidate lead with its posting date; the scout's 30-day rule applies.
5. **Notifications**: https://www.linkedin.com/notifications/. Keep only job-search items: profile
   views from people at target companies, replies, recruiter messages, "your application was
   viewed". Ignore the feed.

Opening a thread marks it read. Never type in a message box, never press Send, Connect, Accept or
Apply.

## When it runs
Not on a cron: cloud tasks can't reach Emmet's browser, so this skill only runs in a local session.
The daily sweep is the session-start pipeline check (sessions/START-HERE.md): crm-sync first
(email and calendar), then this skill (LinkedIn and Jack & Jill), then one combined "where things
stand" summary. Run it alone any time Emmet asks.

## Update Notion (through notion-crm, same rules as crm-sync)
- A reply from someone in Contacts: Status = Replied, Last touch = the reply date, Relationship
  appended with the date, the gist and "Sales Navigator inbox" or "LinkedIn messages" as source.
  The Application: Next step and Notes appended, Last activity = reply date. Quote, don't
  paraphrase into a new claim.
- An application in the tracker with no Applications row: create one (Role = the card title,
  Company = the card company, Stage = Applied, Applied = today minus "Applied Xd ago", Source =
  Outbound unless a thread shows an intro). A matching Drafting or Reached out row moves to Applied.
- "No longer accepting applications" on a tracked role: append a dated note to that Application.
- Never move a Stage backwards, never delete, never invent a fact.

## Summary (short)
Where things stand on LinkedIn and Jack & Jill. New replies (who, when, the gist), new applications logged, postings closed, anything ambiguous.
