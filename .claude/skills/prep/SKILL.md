---
name: prep
description: >
  Interview battle plan for my job search. Use for "prep me for [company]", "I have an interview
  with [names] at [company] for [role]", "build a plan for my onsite". Given a company, a role and
  the interviewers' names, it builds: the win condition for the stage, likely questions with the
  story to answer each, landmines and how to defuse them, what to find out, and what NOT to do.
  Reads my-context, interview-playbook, scoring-rubric and the opportunity's notes; never invents
  facts about the company or the people.
---

# Prep

Reads: `my-context`, `interview-playbook`, `scoring-rubric`, `tracker.md`,
`notes/<company>-<role>.md` (the job post, past rounds).

## Inputs
Company, role, stage, interviewer names (and titles if I have them). If the job post isn't in the
notes file, ask me to paste it before building the plan. Research the company only from sources
I give or that you can cite with a link; label anything else "unverified".

## Output
1. **Setup and win condition.** The stage, what this round is for (from `scoring-rubric`), what a
   win looks like by the end of it.
2. **Per interviewer.** What they likely care about given their role (say it's an inference), the
   question they'll probably push on, and the story from `my-context` (by bullet id) that answers it.
3. **Likely questions.** Eight to twelve, each mapped to a story or a playbook answer. Tied to
   lines from the job post, quoted.
4. **Landmines.** Gaps between the job post and my context (missing skill, level, location, comp),
   past-round concerns from my notes, and how to defuse each.
5. **What to find out.** The unknowns from the tracker and notes, as questions to ask.
6. **What NOT to do.** From the playbook's "Things I don't do" plus anything specific here.
7. **Prep to-do.** What to read, rehearse or bring.

Write the plan to `notes/<company>-<role>.md` under `## YYYY-MM-DD prep: <stage>`, and show it.
Every company fact cites the job post, my notes or a link. If you don't know, say so.
