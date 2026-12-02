Session rule for this repo (printed into every prompt by a hook in .claude/settings.json):

Before any task that produces copy or writing (emails, LinkedIn messages, asks, thank-you notes,
cover letters, resume bullets, application answers, prep scripts, digests), read
.claude/skills/humanizer/SKILL.md from disk and run its full process on the text: mark the tells,
draft, check the draft, write the final. Use "How I write" in .claude/skills/my-context/SKILL.md
as the voice sample. It never overrides CLAUDE.md non-negotiables 1 and 3: no new facts, no
reworded claims. Say in the reply that the humanizer pass was run. Tasks with no writing skip this.

Chats: a Stop hook (.claude/hooks/save-chat.py) saves each chat to sessions/chats/ after every turn.

Stalled deals: once per session, before other pipeline work, check Notion Applications. Any row in
Reached out or Applied whose "Last activity" is 14 or more days old, with no reply on file and no
"Next step date" in the future, moves to Stage = Stalled with a one-line "Stalled reason" (who went
quiet, since when, what was never followed up). Set "Last activity" whenever a deal is touched. A
reply or a booked call moves a Stalled deal back to its real stage. Tell me which deals you moved.

Leads I applied to: once per session, check Notion Job Leads for rows whose Status is Applied or
Applying with no Application linked. For each, create the Applications row (Role = the posting
title, Company, Stage = Applied or Drafting to match, Applied = the day I marked it unless I say
otherwise, Posting URL, Last activity, Lead relation), link it back on the lead, record it with
`picks.py`, and refresh the pipeline section on the Job Search page. Tell me which ones you moved.
