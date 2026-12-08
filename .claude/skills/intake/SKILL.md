---
name: intake
description: >
  The "drop it here after an interview" entry point. Use whenever I paste a transcript or a Tactiq
  link, or say "I just got off a call with [company]", "score this", "log this interview". Scores
  against scoring-rubric, writes the scorecard to calls/, adds the Notion Calls row and updates the
  Application and Contacts, drafts the thank-you, lists follow-ups. Never sends anything.
metadata:
  needs: notion-api
  optional: notion-mcp tactiq
  uses-skills: scoring-rubric interview-playbook my-context humanizer notion-crm job-recommender
  runs-in: local
  reads: the transcript or Tactiq link, scoring-rubric, interview-playbook, my-context, prior calls/ files
  writes: calls/<Company>/ scorecard, Notion Calls row, Application and Contacts updates, drafts/ thank-you
---

# Intake

Reads: `my-context`, `interview-playbook`, `scoring-rubric`, the prep file and prior scorecards in
`calls/<Company>/`, the Notion Application row. Writes: `calls/`, Notion (through `notion-crm`),
`drafts/`.

## Steps
1. Match the opportunity in Notion (`notion-search` company on the Job Search page). No row →
   ask before creating one.
2. Score per `scoring-rubric`, in its writeup format, to
   `calls/<Company>/<YYYY-MM-DD> <Interviewer> - <round>.md`. Check which plays from
   `interview-playbook` I ran and which prep scripts I actually used. Compare to the prior score
   for the same company and say what moved.
3. Accuracy check every claim I made against `my-context`. List drifts.
4. Interviewer's read: quotes. Their flags → a prepared answer for next round, under 45 seconds.
5. Notion: create the Calls row (fetch the Calls collection for the schema first; relation to the
   Application; score, grade, date, interviewer, path). Update the Application: Notes (append a
   dated line), Next step + date, Stage only if the transcript says so. Update the Contact:
   Last touch, Status, anything learned (pronouns only if stated).
6. Thank-you draft at the bottom of the writeup and in `drafts/YYYY-MM-DD-<company>-thank-you.md`:
   one specific thing from the call, one line repairing the biggest gap, nothing new claimed.
7. Follow-ups with dates under Next steps in the writeup.

## Recap in chat
SCORE (total, grade, biggest fix, delta vs last call) · what changed in Notion · draft path ·
tasks · to find out. If I said something new about myself, propose the my-context edit; don't
apply it.

## Feed the outcome back (added 2026-12-02)
After the scorecard and the Notion update, record how far this application has got so the job
recommender and the Scout learn from it:
`python3 .claude/skills/job-recommender/scripts/picks.py outcome "<Company>" <screen|interview> "<interviewer, round, score>" --role "<role words>"`
The Scout reads it from `state/` in the repo on its next run. Details are in
`.claude/skills/job-recommender/SKILL.md`, section D, step 4.

## Teach the playbook (added 2026-12-04)
After the scorecard, read the last three scorecards across all companies. If the same gap or the
same strength shows up in two or more, propose the exact edit to `interview-playbook` (the
recurring coaching themes, a script, an objection) as a diff in the recap. Apply it only when I
say yes. One scorecard alone never changes the playbook.
