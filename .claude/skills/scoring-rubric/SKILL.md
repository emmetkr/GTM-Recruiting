---
name: scoring-rubric
description: >
  The 0–100 scorecard applied to every interview, in the format my calls/ files already use:
  eight weighted dimensions with evidence quotes, what landed, what hurt, an accuracy check of my
  claims, the interviewer's read in their words, company intel, next steps, thank-you draft. Read
  by intake. Invoke to see it or when I say "change the rubric".
metadata:
  needs: none
  runs-in: local cloud
  reads: nothing
  writes: nothing; reference read by intake
---

# Scoring rubric (v2, 2026-11-05)

Every score cites a quote or timestamp. No evidence, no points; write "not observed".

## Dimensions
| Dimension | Weight | Good | Bad |
|---|---|---|---|
| Rapport & presence | 10 | Easy, human, no self-undercuts | Jokes at my own expense, low energy |
| Discovery (questions I asked) | 15 | Scope, team, process, their top problem, early | All questions after minute 25, or none |
| Narrative clarity | 15 | Under 45s, lands the plane, one idea per answer | Rambles, lists four things, "but yeah" |
| Proof & quantification | 15 | Canonical numbers from my-context, closed $ next to pipeline | Vanity numbers, numbers that drift |
| Role-fit positioning | 20 | One consistent signal for THIS role | Role shopping, "is this the right fit for me" |
| Technical depth / handling redirects | 10 | Concrete product, API, developer answers; qualify a reroute | "Working with engineers" for a dev question; take a reroute on faith |
| Gap / weakness answer | 5 | Honest, then the reframe | "No" three times, no reframe |
| Close & next step | 10 | Named next step, date, format, who schedules | "We'll be in touch" |

## Grades
A 85–100 likely to advance. B 70–84 likely, one thing to shore up. C 55–69 at risk; the follow-up
must fix something specific. D/F under 55 unlikely; say why plainly.

## Writeup format (`calls/<Company>/<YYYY-MM-DD> <Interviewer> - <round>.md`)
1. Header: date, length, who (title, tenure, pronouns if confirmed), role, transcript link.
2. Score / 100 (grade) and a one-line verdict.
3. Dimension table with notes and quotes.
4. What landed (keep doing). 5. What hurt (numbered).
6. Accuracy check against my-context "claims to keep tight".
7. Interviewer's read, in their words (quotes). Their flags, and my prepared answer to each.
8. Intel on the company and role (only what was said; cite who).
9. Next steps checklist with dates. 10. Thank-you draft (not sent).
