---
name: prep
description: >
  Interview battle plan. Use for "prep me for [company]", "I have an interview with [name]", "next
  round at [company]", "build a plan for my onsite". Finds the round in Gmail/Calendar and Notion,
  reads the prior scorecards for that company, researches the role and product from citable
  sources, and writes a plan to calls/. Reads my-context, interview-playbook, scoring-rubric.
metadata:
  needs: notion-api gmail web
  optional: google-calendar agent-reach notion-mcp
  uses-skills: notion-crm my-context interview-playbook scoring-rubric humanizer
  runs-in: local cloud
  reads: Gmail, the calendar, Notion, prior calls/ scorecards, the posting, public web and podcasts
  writes: calls/<Company>/ prep file, Notion Calls row, Contact and Application next step
---

# Prep

## Find the round (do this first, in parallel)
- Gmail: search the company name since the last writeup; read the invite/confirmation for the
  exact time, interviewer full name, title, link, format, recording notice. Check authuser.
- Notion, through `notion-crm`: `notion.py query applications --where "Company=<Company>"`
  (Next step, Notes), `query contacts --where "Company=<Company>"` (hiring manager), `query calls`
  for prior rows. No NOTION_TOKEN (a local session): `notion-search` on the Job Search page, then fetch.
- `calls/<Company>/`: read every prior scorecard. Their flags and "next steps before the next
  call" are the spine of this plan.
- Posting: Ashby API first (`docs/notion.md`), then the careers page, then a mirror. Quote lines.
- Product: official changelog, pricing page, launch posts. Numbers verbatim with the source.
- Interviewer: only public professional info (LinkedIn title, location, talks). Pronouns
  they/them unless confirmed.
- Signal beyond the company's own pages: the `agent-reach` CLI (public access, no logins; on this
  Mac only, so a cloud run skips it and says so).
  `agent-reach reddit search "<Company> <role> interview" --backend public-web` for
  interview reports and culture; `agent-reach youtube search "<interviewer full name>"` for
  talks and podcasts (then `agent-reach read <url>` for the transcript); `agent-reach twitter
  search` for recent posts. Treat Reddit and X as anecdote: label them so in the plan, never
  as fact about the company. Cite every item with its URL and date.

## Output: `calls/<Company>/<YYYY-MM-DD> <Interviewer> - <round> prep.md`
1. When / where / who / role / prior calls, and anything I promised in writing (emails).
2. Win condition for the round (one outcome) and the hard bar in the interviewer's own words.
3. Minute-by-minute plan for the slot.
4. Scripts, each under 45 seconds, written out: tell me about yourself, why them, each flag from
   the last scorecard, the exit story, the one-thing answer.
5. The build / homework if the role implies one: a 90-second verbal version plus one shareable
   page.
6. Product and company facts to have cold, with sources and dates checked.
7. Discovery questions (pick four, first one early). 8. Close line.
9. Landmines from interview-playbook "Things I don't do", each tied to where it cost points.
10. Accuracy guardrails from my-context. 11. Logistics checklist until the call.

Then update Notion: the Contact row (full name, LinkedIn, Status = Meeting set, Next touch) and
the Application "Next step" with the prep path. Show me the file path and the three things to
rehearse. If the interview is within a few hours, keep the chat summary to those three things.

## Put the prep on the call's Notion row (added 2026-12-02)
After saving the prep file to `calls/`, find or create the call's row in Notion Calls with
Status = Upcoming (Date with the start time, Interviewer, Application relation), set Writeup to the
prep file's path, and put the three things to do on this call in Lesson, drawn from "Lessons from
past calls" on the Job Search page. After the call, `intake` sets Status = Completed and fills the
score, grade and lesson.
