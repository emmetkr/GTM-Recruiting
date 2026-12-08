---
name: interview-playbook
description: >
  How I interview: answer structure, plays per stage, rehearsed scripts, objection handling, the
  questions I ask, and the coaching themes my scorecards keep surfacing. Read by prep (to build the
  plan) and intake (to check whether I ran the plays). Invoke to see it or when I say "add a play"
  / "change how I answer X". My facts come from my-context; this file only says how to use them.
metadata:
  needs: none
  runs-in: local cloud
  reads: my-context
  writes: nothing; reference read by prep and intake
---

# Interview playbook (v2, 2026-11-05)

## Answer structure
- Situation in one sentence, what I did, the number (from my-context), how it maps to their role.
  Under 45 seconds. Stop. No "but yeah", no "hopefully that answers it".
- Technical: restate, approach first, think out loud, edge cases, what I'd improve.
- "What's the one thing you'd do every day?" gets ONE sentence, not a list.

## Plays by stage
- Screen: real scope, team, level, comp band, process and timeline. Don't raise other roles.
- Hiring manager: find their top problem in the first question; tie two stories to it; bring
  the thing I said I'd build.
- Technical / case: clarify first, show how I think.
- Panel: one story per interviewer, same core story, different angle.
- Final: "Is there anything that would stop you from moving forward with me?" Name the next
  step and the date.

## Rehearsed scripts (keep current; prep copies these in)
- Tell me about yourself (45s): first GTM hire at Kartel → ran the motion solo → built the
  enablement system because nobody enabled me → Disney TPM shipping ad insertion → "both sides:
  translating what engineers built into what sellers say".
- Why I'm looking: the one sentence in my-context. Then stop.
- Formal-enablement gap: "I haven't had the title. I've run the function for a year." Then
  Kartel Academy, canonical repo, objection library, call scoring, "another team is cloning it".
- Credibility with senior sellers: "I won't out-sell a ten-year AE and won't pretend to. I'll know
  the product best." Then procurement/legal/security rooms with no sales team behind me.
- Developer / API motion: the CTO buys latency, cost and control. Know the model lineup, latency,
  pricing per unit, and the eval the CTO will run anyway.

## Objection handling
- Why are you leaving: my-context "Why I'm looking". Never fundraising or payroll.
- Salary: ask for the band first. If pressed, target range from my-context (TODO until set).
- No formal X experience: "not the title; here is the program I built" and map it to their words.
- "You'd get bored in pure sales": don't argue, don't shop. "This is the role I want."
- Why this company: built in prep from the posting and my notes, never generic. Use the product
  before the call so I can say I did.

## Questions I ask
- What did the last launch / quarter actually look like from your seat? (finds the top problem)
- What's the first thing this role owns end to end?
- How do you define success at 90 days, in a number?
- Hardest part of the role the posting doesn't say?
- Which people should I win over in the first month?
- What's the rest of the process?

## Things I don't do (each one has cost me points)
- Shop for a different role in front of the person hiring for this one. PMM goes to Sam's org
  separately, never inside an enablement process.
- Overshare Kartel's state.
- Ramble past 45 seconds.
- Self-undercut for a laugh ("taking out their trash", "25 pounds", "Loki stole it").
- Name someone as a reference without checking they still work there.
- Give a number before I know the band.
- Badmouth a past employer.

## Recurring coaching themes (from scorecards; prep must address each)
1. Mixed builder-vs-seller signal. Pick one per process and hold it.
2. Oversharing fundraising / payroll. One sentence.
3. Answer length. 45 seconds.
4. No developer/API answer prepared (ElevenLabs, 2026-10-29). Now scripted.
5. Numbers that drift between calls. Use the canonical lines in my-context.
6. The formal-enablement gap is the reason, not only a flag (ElevenLabs, rejected 2026-11-10).
   Tanner raised it at the screen, I reframed it at the HM, and it was still the stated reason:
   "deeper experience in formalized enterprise sales enablement and tracking adoption metrics."
   The reframe alone doesn't clear it. For enablement roles, bring an adoption-metrics answer:
   how I measure whether sellers use what shipped (e.g. the new capability shows up in deal
   notes within 30 days), not only what I built.
