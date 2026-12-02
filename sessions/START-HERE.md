Session rule for this repo (printed into every prompt by a hook in .claude/settings.json):

Before any task that produces copy or writing (emails, LinkedIn messages, asks, thank-you notes,
cover letters, resume bullets, application answers, prep scripts, digests), read
.claude/skills/humanizer/SKILL.md from disk and run its full process on the text: mark the tells,
draft, check the draft, write the final. Use "How I write" in .claude/skills/my-context/SKILL.md
as the voice sample. It never overrides CLAUDE.md non-negotiables 1 and 3: no new facts, no
reworded claims. Say in the reply that the humanizer pass was run. Tasks with no writing skip this.

Sentence endings (all copy, same tasks as above): no sentence or clause may end with a preposition
or an object pronoun (me, him, her, us, them, it). Place the preposition before its object or
rephrase the sentence cleanly:
- Avoid: "That is the project I was talking about." Use: "That is the project about which I was
  speaking." or "I mentioned that project earlier."
- Avoid: "They gave the report to us." Use: "They gave us the report."
- Avoid: "What are you looking at?" Use: "At what are you looking?" or "What catches your attention?"
Before finishing, check every sentence to make sure the final word is not a preposition or an
object pronoun.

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
