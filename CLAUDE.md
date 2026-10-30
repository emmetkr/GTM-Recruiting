# Job search engine

A sales CRM for one person's job hunt. Two layers, one tracker.

## Knowledge layer (read by everything, edited rarely)
- `my-context` skill: target roles, comp floor, non-negotiables, my story, and my resume bullets.
  The ONLY place my own facts live. Everything else links to it and never restates it.
- `interview-playbook` skill: how I answer, the plays I run, objection handling.
- `scoring-rubric` skill: what good and bad look like at each stage.

## Agent layer (workflows)
- `intake`: after any interview, drop the transcript or notes. Score, update the tracker, draft the
  thank-you, create follow-ups.
- `prep`: company + role + interviewer names in, a battle plan out.
- `pipeline-review`: every open row in the tracker: stalled, needs a nudge, or dead.
- `weekly-update`: the Friday digest across every live application.

## Files
- `tracker.md`: one row per opportunity. The source of truth for status. (A Google Sheet can
  replace it later with the same columns.)
- `notes/<company>-<role>.md`: everything about one opportunity: the job post (pasted verbatim),
  interview notes, transcripts, scores, the activity log. Facts about a company come from here.
- `drafts/`: every message drafted for me, waiting for my OK.
- `digests/`: weekly updates and pipeline reviews, dated.

## Non-negotiables (apply to every skill)
1. Never fabricate a fact about a company, a role or a person. Pull it from the job post or my
   notes in `notes/`, and say where it came from. If it isn't there, say "unknown" and list it as
   something to find out. Never guess.
2. Never send anything on my behalf. Every message is written to `drafts/` and shown to me first.
3. One source of truth for my facts: `my-context`. Quote or link it; never reword my bullets
   differently in two places. If a draft needs a fact about me that isn't there, ask me.
4. Plain text. No emojis. Dates as YYYY-MM-DD.
