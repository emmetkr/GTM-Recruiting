Generated 2026-12-08 by `scripts/skills_catalog.py` from each skill's frontmatter. Do not edit this page by hand: change the skill in the repo and rerun the script.

Every skill lives in the git repo under .claude/skills/. Run one from Claude Code in the job-search folder, or file a row in the Requests database and the hourly task runs it. Nothing here sends an email or a message; drafts wait for Emmet.

## Knowledge layer
Read by every workflow, edited rarely.

### my-context
The single source of truth for me as a candidate: target roles, comp, non-negotiables, my story, how I write and my form answers. Career facts, resume bullets by id, canonical numbers and the claims to keep tight are in `docs/career-record.md`; read that file with this one. Every other job-search skill READS this and never restates it. Invoke to check a fact before it goes in a draft or script, or when I say "update my context" / "my comp floor is now..." / "add this bullet".

- How to run it: In Claude Code in the job-search folder, type /my-context, or say "update my context"; "my comp floor is now..."; "add this bullet".
- Reads: `docs/career-record.md`.
- Writes: nothing; reference read by every workflow.
- Integrations: none.
- Runs in: local, cloud.
- Source: `.claude/skills/my-context/SKILL.md`

### interview-playbook
How I interview: answer structure, plays per stage, rehearsed scripts, objection handling, the questions I ask, and the coaching themes my scorecards keep surfacing. Read by prep (to build the plan) and intake (to check whether I ran the plays). Invoke to see it or when I say "add a play" / "change how I answer X". My facts come from my-context; this file only says how to use them.

- How to run it: In Claude Code in the job-search folder, type /interview-playbook, or say "add a play"; "change how I answer X".
- Reads: my-context.
- Writes: nothing; reference read by prep and intake.
- Integrations: none.
- Runs in: local, cloud.
- Source: `.claude/skills/interview-playbook/SKILL.md`

### scoring-rubric
The 0–100 scorecard applied to every interview, in the format my calls/ files already use: eight weighted dimensions with evidence quotes, what landed, what hurt, an accuracy check of my claims, the interviewer's read in their words, company intel, next steps, thank-you draft. Read by intake. Invoke to see it or when I say "change the rubric".

- How to run it: In Claude Code in the job-search folder, type /scoring-rubric, or say "change the rubric".
- Reads: nothing.
- Writes: nothing; reference read by intake.
- Integrations: none.
- Runs in: local, cloud.
- Source: `.claude/skills/scoring-rubric/SKILL.md`

### notion-crm
How to read and write the job-search CRM in Notion (Applications, Contacts, Job Leads, Calls, Requests) with one script, and the stage rules that every write must follow. Use whenever a skill or a cloud routine needs to query, create or update a Notion row, check what is open, or decide whether a deal is booked, stalled or due a nudge. The other skills call this one.

- How to run it: In Claude Code in the job-search folder, type /notion-crm.
- Reads: Notion Applications, Contacts, Job Leads, Calls and Requests.
- Writes: the same five databases, through `notion.py` and the stage rules in `rules.py`.
- Integrations: notion-api; optional: notion-mcp, gmail, google-calendar.
- Runs in: local, cloud.
- Source: `.claude/skills/notion-crm/SKILL.md`

### humanizer
Rewrite AI-sounding text so it reads like the writer without changing what it says. Use when editing or reviewing prose for AI tells: not-X-but-Y contrasts, one-line closers, staged openers, forced triads, dashes everywhere, inflated claims, sales language, stock AI words, bold labels, or filler.

- How to run it: In Claude Code in the job-search folder, type /humanizer.
- Reads: the text it is given, a writing sample when one is at hand, the voice in my-context.
- Writes: nothing; returns the rewritten text.
- Integrations: none.
- Runs in: local, cloud.
- Source: `.claude/skills/humanizer/SKILL.md`

## Workflows
Run these from Claude Code in the job-search folder.

### job-recommender
The front of my job-search chain. Use when I paste a role or a link and ask "is this a fit", "should I apply to this", "what about this one"; when I say "scan [company]'s board" or "what's open at [company] for me"; and for "who do I know at [company]". It reads the real posting against my-context, says yes, close or no with the reasons quoted, finds who I know there, and drafts the ask. A yes hands off to `apply`. Also holds optional sources ("what's new", "find me roles"). Reads my-context, `BRIEF.md` and `SCORING.md`. Sends nothing.

- How to run it: In Claude Code in the job-search folder, type /job-recommender, or say "is this a fit"; "should I apply to this"; "what about this one"; "scan [company]'s board".
- Reads: the posting from the ATS boards, my-context, `BRIEF.md`, `SCORING.md`, the LinkedIn export.
- Writes: recommendations/ dated files, the drafted ask, picks log in its git-ignored data/ folder.
- Uses skills: my-context.
- Integrations: ats-boards, notion-api; optional: linkedin-export, gmail, clay, fantastic-jobs, chrome, notion-mcp, google-calendar, tactiq.
- Runs in: local, cloud.
- Source: `.claude/skills/job-recommender/SKILL.md`

### warm-connections
Find everyone I could reach at a company, ranked by warmth, and record them in Notion. Use for "who do I know at [company]", "find warm connections at [company]", "find me a referral at [company]", "any secondaries at [company]", "my contact at [company] is [name]", and before any `apply` (the deal model asks for a person, then a referral, then the application). Searches the LinkedIn export, Notion Contacts, Gmail, the calendar, Tactiq and Clay (shared school or employer). Finds and records people only: never drafts in Gmail, never sends.

- How to run it: In Claude Code in the job-search folder, type /warm-connections, or say "who do I know at [company]"; "find warm connections at [company]"; "find me a referral at [company]"; "any secondaries at [company]".
- Reads: LinkedIn export, contacts index, Notion Contacts, Gmail, the calendar, Tactiq, Clay.
- Writes: Notion Contacts rows and the lead.
- Uses skills: notion-crm, job-recommender.
- Integrations: linkedin-export, contacts-index, notion-api, gmail; optional: google-calendar, tactiq, clay, notion-mcp.
- Runs in: local.
- Source: `.claude/skills/warm-connections/SKILL.md`

### apply
Apply to a role: tailored resume and cover letter in my voice, the application form filled in Chrome up to (not including) Submit, the Application row in Notion, and a drafted note to the hiring manager in Gmail. Use for "apply to [role]", "apply to my shortlist", "send in an application at [company]". Reads my-context and interview-playbook. Never submits or sends.

- How to run it: In Claude Code in the job-search folder, type /apply, or say "apply to [role]"; "apply to my shortlist"; "send in an application at [company]".
- Reads: my-context, `docs/career-record.md`, interview-playbook, the posting, warm-connections results.
- Writes: companies/<Company>/ resume and cover letter, the application form in Chrome up to Submit, Notion Applications row, Gmail draft to the hiring manager.
- Uses skills: my-context, interview-playbook, humanizer, job-recommender, warm-connections, notion-crm.
- Integrations: chrome, gmail, notion-mcp, docx-tools, ats-boards; optional: clay.
- Runs in: local.
- Source: `.claude/skills/apply/SKILL.md`

### prep
Interview battle plan. Use for "prep me for [company]", "I have an interview with [name]", "next round at [company]", "build a plan for my onsite". Finds the round in Gmail/Calendar and Notion, reads the prior scorecards for that company, researches the role and product from citable sources, and writes a plan to calls/. Reads my-context, interview-playbook, scoring-rubric.

- How to run it: In Claude Code in the job-search folder, type /prep, or say "prep me for [company]"; "I have an interview with [name]"; "next round at [company]"; "build a plan for my onsite".
- Reads: Gmail, the calendar, Notion, prior calls/ scorecards, the posting, public web and podcasts.
- Writes: calls/<Company>/ prep file, Notion Calls row, Contact and Application next step.
- Uses skills: notion-crm, my-context, interview-playbook, scoring-rubric, humanizer.
- Integrations: notion-api, gmail, web; optional: google-calendar, agent-reach, notion-mcp.
- Runs in: local, cloud.
- Source: `.claude/skills/prep/SKILL.md`

### intake
The "drop it here after an interview" entry point. Use whenever I paste a transcript or a Tactiq link, or say "I just got off a call with [company]", "score this", "log this interview". Scores against scoring-rubric, writes the scorecard to calls/, adds the Notion Calls row and updates the Application and Contacts, drafts the thank-you, lists follow-ups. Never sends anything.

- How to run it: In Claude Code in the job-search folder, type /intake, or say "drop it here after an interview"; "I just got off a call with [company]"; "score this"; "log this interview".
- Reads: the transcript or Tactiq link, scoring-rubric, interview-playbook, my-context, prior calls/ files.
- Writes: calls/<Company>/ scorecard, Notion Calls row, Application and Contacts updates, drafts/ thank-you.
- Uses skills: scoring-rubric, interview-playbook, my-context, humanizer, notion-crm, job-recommender.
- Integrations: notion-api; optional: notion-mcp, tactiq.
- Runs in: local.
- Source: `.claude/skills/intake/SKILL.md`

### pipeline-review
Every open Application in Notion: healthy, needs a nudge (drafted), stalled, or dead, with one move each. Use for "pipeline review", "how's my search going", "what needs attention", "who should I follow up with". Reads Notion and calls/; writes drafts/ and digests/; never sends.

- How to run it: In Claude Code in the job-search folder, type /pipeline-review, or say "pipeline review"; "how's my search going"; "what needs attention"; "who should I follow up with".
- Reads: every open Notion Application, calls/, Gmail.
- Writes: drafts/ nudges, digests/ pipeline review.
- Uses skills: crm-sync, notion-crm, humanizer, job-recommender.
- Integrations: notion-api, gmail.
- Runs in: local, cloud.
- Source: `.claude/skills/pipeline-review/SKILL.md`

### crm-sync
Keep the Notion pipeline true to what actually happened: reads Gmail (and the calendar where it is connected) for replies, invites, confirmations and rejections, updates Applications, Contacts and Calls, moves quiet deals to Stalled, turns leads marked Applied into deals, and lists what needs a reply. Use at the start of every session before any pipeline work, for "sync", "what needs a reply", "update the pipeline", and in the weekday CRM Sync cloud routine. Reads email only; never sends, drafts, labels or deletes.

- How to run it: In Claude Code in the job-search folder, type /crm-sync, or say "sync"; "what needs a reply"; "update the pipeline".
- Reads: Gmail, the calendar, texts from Notion contacts (local only), every open Notion deal.
- Writes: Notion Applications, Contacts and Calls rows; job-recommender outcomes.
- Uses skills: notion-crm, job-recommender.
- Integrations: notion-api, gmail; optional: google-calendar, notion-mcp, messages.
- Runs in: local, cloud.
- Source: `.claude/skills/crm-sync/SKILL.md`

### linkedin-inbox
Read my LinkedIn from my own logged-in Chrome: regular messages, the Sales Navigator inbox (where InMail replies land), the job tracker (applied, viewed, closed), and notifications, plus what the Jack & Jill job agent has sent or tracked. Then update Notion the same way crm-sync does for email. Runs in the daily sweep, right after crm-sync, at the start of each local session; also for "check LinkedIn", "any LinkedIn replies", "what did I apply to on LinkedIn", "Jack and Jill". Read-only: never sends, replies, connects, accepts or clicks Apply.

- How to run it: In Claude Code in the job-search folder, type /linkedin-inbox, or say "check LinkedIn"; "any LinkedIn replies"; "what did I apply to on LinkedIn"; "Jack and Jill".
- Reads: Jack & Jill emails and site, LinkedIn messages, Sales Navigator inbox, LinkedIn job tracker, LinkedIn notifications, Notion Applications and Contacts.
- Writes: Notion Applications and Contacts rows (replies, new applications, closed postings).
- Uses skills: notion-crm, crm-sync.
- Integrations: chrome, notion-api.
- Runs in: local.
- Source: `.claude/skills/linkedin-inbox/SKILL.md`

## Scheduled and queue
Cloud tasks run these on a schedule; they also run locally on request.

### scout
Find open roles that fit Emmet and add the best ones to Notion Job Leads as New, with Fit scored and adjusted by what he has applied to, passed on and got screens for. Use for the weekday Job Search Scout cloud routine and for "run the scout", "find me new roles", "anything new on the boards". Writes Job Leads, and the watchlist on a monthly discovery run. Never applies, emails or messages anyone.

- How to run it: In Claude Code in the job-search folder, type /scout, or say "run the scout"; "find me new roles"; "anything new on the boards".
- Reads: the ATS boards, the web, Notion Job Leads and Applications, my-context.
- Writes: Notion Job Leads rows as New, with Fit; the watchlist on a monthly discovery run.
- Uses skills: notion-crm, job-recommender, my-context.
- Integrations: notion-api, ats-boards, web; optional: parallel.
- Runs in: local, cloud.
- Source: `.claude/skills/scout/SKILL.md`

### outbound
Recommend the people Emmet should reach at each target company (the likely hiring manager, the recruiter, a warm path) and add them to Notion Contacts as Suggested with an opener, plus list follow-ups that are due. Use for the Monday and Thursday Outbound Connector cloud routine and for "who should I reach out to", "find the hiring manager at [company]". Recommends only: never sends, never drafts in Gmail, never changes an existing contact's status.

- How to run it: In Claude Code in the job-search folder, type /outbound, or say "who should I reach out to"; "find the hiring manager at [company]".
- Reads: Notion Applications and Job Leads, the web, Gmail.
- Writes: Notion Contacts rows as Suggested with an opener.
- Uses skills: notion-crm, my-context.
- Integrations: notion-api, web; optional: gmail.
- Runs in: local, cloud.
- Source: `.claude/skills/outbound/SKILL.md`

### weekly-prep
Sunday-evening plan for the week ahead: every interview Monday to Friday with its prep status, follow-ups and nudges due, referral asks to send, drafts waiting for my OK, decisions only I can make, and the top three outcomes for the week, laid out day by day. Runs prep for the early-week calls and drafts the nudges. Use for "weekly prep", "plan my week", "what's on this week", "Sunday prep", and in the Sunday Weekly Prep cloud task. Reads Notion, Gmail, the calendar, calls/, drafts/, recommendations/ and Friday's recap; writes digests/, calls/ and drafts/. Sends nothing.

- How to run it: In Claude Code in the job-search folder, type /weekly-prep, or say "weekly prep"; "plan my week"; "what's on this week"; "Sunday prep".
- Reads: Notion, Gmail, the calendar, calls/, drafts/, recommendations/, Friday's recap.
- Writes: digests/ weekly prep, calls/ prep files, drafts/ nudges.
- Uses skills: notion-crm, crm-sync, prep, pipeline-review, job-recommender, humanizer, my-context.
- Integrations: notion-api, gmail; optional: google-calendar.
- Runs in: local, cloud.
- Source: `.claude/skills/weekly-prep/SKILL.md`

### weekly-recap
Friday-morning recap of what I got done this week: applications sent, calls held and their scores, outreach and referral asks sent, replies in, stage moves, what I built or published, checked against the plan Sunday's weekly-prep set. Use for "weekly recap", "what did I get done this week", "Friday digest", "weekly update", and in the Friday Weekly Recap cloud task. Reads Notion, Gmail sent, calls/, companies/, drafts/, recommendations/, git log and sessions/chats; writes digests/. Sends nothing.

- How to run it: In Claude Code in the job-search folder, type /weekly-recap, or say "weekly recap"; "what did I get done this week"; "Friday digest"; "weekly update".
- Reads: Notion, Gmail sent, calls/, companies/, drafts/, recommendations/, git log, sessions/chats.
- Writes: digests/ weekly recap.
- Uses skills: notion-crm, crm-sync, humanizer.
- Integrations: notion-api, gmail.
- Runs in: local, cloud.
- Source: `.claude/skills/weekly-recap/SKILL.md`

### requests
Work the Notion Requests queue: every row with Status New gets the skill its Type names, the output written into the row's page, and Status set to Done or Needs you. Use for the hourly Notion Requests cloud routine and for "check my requests", "anything in the queue". This is how Emmet asks the engine for work from Notion, his phone or anywhere without opening VS Code. Never sends anything.

- How to run it: In Claude Code in the job-search folder, type /requests, or say "check my requests"; "anything in the queue".
- Reads: Notion Requests rows with Status New.
- Writes: the answer into each row's page, Status Done or Needs you.
- Uses skills: notion-crm, crm-sync, prep, pipeline-review, weekly-prep, weekly-recap, job-recommender, humanizer, my-context.
- Integrations: notion-api.
- Runs in: local, cloud.
- Source: `.claude/skills/requests/SKILL.md`
