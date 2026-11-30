Session rule for this repo (printed into every prompt by a hook in .claude/settings.json):

Before any task that produces copy or writing (emails, LinkedIn messages, asks, thank-you notes,
cover letters, resume bullets, application answers, prep scripts, digests), read
.claude/skills/humanizer/SKILL.md from disk and run its full process on the text: mark the tells,
draft, check the draft, write the final. Use "How I write" in .claude/skills/my-context/SKILL.md
as the voice sample. It never overrides CLAUDE.md non-negotiables 1 and 3: no new facts, no
reworded claims. Say in the reply that the humanizer pass was run. Tasks with no writing skip this.

Chats: a Stop hook (.claude/hooks/save-chat.py) saves each chat to sessions/chats/ after every turn.
