---
name: intake
description: >
  The "drop it here after an interview" entry point for my job search. Use whenever I paste an
  interview transcript or my own notes, or say "I just got off a call with [company]", "log this
  interview", "score this", "process this". It scores the interview against scoring-rubric, updates
  the opportunity's row in tracker.md and its notes/ file, drafts the thank-you note into drafts/,
  and lists follow-up tasks. Never sends anything.
---

# Intake

Reads: `my-context`, `interview-playbook`, `scoring-rubric`, `tracker.md`, `notes/<company>-<role>.md`.
Writes: `tracker.md`, the notes file, `drafts/`.

## Steps
1. **Match the opportunity.** Find the tracker row by company and role. If there's none, ask
   whether to add one (company, role, stage, source); never invent a row from a vague mention.
2. **Save the raw input.** Append the transcript or notes to the notes file under
   `## YYYY-MM-DD <stage> with <names>`, verbatim.
3. **Score.** Apply `scoring-rubric` for this stage. Every point cites a quote or note line.
   Check which `interview-playbook` plays I ran and which I missed.
4. **Extract facts, with sources.** Comp band, team, scope, process, timeline, interviewer
   concerns: only what was said. Mark each `(said by <name>, YYYY-MM-DD)`. Unknowns go to
   "To find out".
5. **Update the tracker row.** Stage (move only if the transcript says so, e.g. "we'll set up the
   onsite"; otherwise leave it and note "stage assessment: ..."), last contact = today, next step
   with a date, score of last interaction, a one-line note.
6. **Draft the thank-you** to `drafts/YYYY-MM-DD-<company>-thank-you.md`: to each interviewer by
   name, one specific thing from the conversation, one line repairing the biggest gap if there
   was one, my facts quoted from `my-context` by bullet id. Short.
7. **Follow-ups.** A task for each gap or open question (e.g. "send the case study they asked
   for", "find out the comp band"), each with a due date, added under `## Tasks` in the notes file.

## Recap (what you show me)
- SCORE: total, grade, biggest fix.
- TRACKER: what changed in the row.
- DRAFT: path to the thank-you, and the text.
- TASKS: the list.
- TO FIND OUT: unknowns.

Nothing is sent. Ask before changing `my-context`, even if I said something new about myself in
the interview: propose the edit instead.
