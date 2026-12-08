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

Pipeline check: once per session, before other pipeline work, run the `crm-sync` skill in quick
mode. It reads every open deal (not a search sample), checks Gmail for invites and replies before
calling anything stalled or due a nudge, moves stalled deals, turns leads I marked Applied into
deals, and says what changed. A booked call is never a nudge.
Then, in a local session (not a cloud task), run the `linkedin-inbox` skill: LinkedIn messages, the
Sales Navigator inbox, the job tracker and Jack & Jill. Together the two are the daily sweep; end
with one short "where things stand" summary.

Cloud scheduled tasks: skip the pipeline check above; the skill named in your prompt is the job.
