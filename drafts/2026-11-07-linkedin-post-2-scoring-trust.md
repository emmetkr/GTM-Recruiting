# LinkedIn post 2: how to score a call so the rep trusts the number


Update 2026-12-01: post deleted. Luke objected and said the gtm-engine system is Kartel IP. Do not repost or reuse.
Status: draft, scheduled to post 2026-11-08 late morning PT. First comment: link to RUBRIC.md. Follow-up to drafts/2026-11-06-linkedin-gtm-engine.md (30k impressions
by 2026-11-07). Built from the comment thread question about disputed scores.
Sources: gtm-engine .claude/skills/sales-call-scorer/RUBRIC.md (stage blocks, qualified-out rule,
"never charge the same moment twice", length-scaled checklist, "Changing this rubric"),
SKILL.md (evidence quote per sub-score, DEAL OVER-ADVANCED), agents/postcall/RUNBOOK.md
(CORRECTION appended, never edited), SETUP-PROGRESS.md step 3a/3b (first five calls by hand).
Hold the "pointed it at my job search" post until after the Kartel founders conversation.

---

48 hours after I open-sourced gtm-engine, 30 people had cloned it. The most common question was not about the agents. It was about trust: what happens when the agent scores a call and the rep disagrees?

That question is the whole design problem. A score nobody trusts gets switched off. Here are the rules the scorer in gtm-engine runs on, and why each one exists.

1. Every sub-score cites a quote from the transcript, or states that the thing was absent. The rep never argues with a number. They argue with a line. That is a conversation you can finish.

2. Score the call the rep was actually on. A demo graded against discovery objectives is a wrong grade with a confident face. The scorer takes the call type from the deal stage, and if the call is behind the stage it flags the deal as over-advanced instead of punishing the rep.

3. A clean disqualification is an A, not an F. If the rep surfaced budget, authority and fit and correctly parked the prospect, they did the job. Grading that as a failed advance teaches people to drag dead deals forward.

4. Never charge the same moment twice. A missing next-step date costs points once, in one place. Stack the same miss across three dimensions and a decent call reads as a disaster.

5. Scale the checklist to the call. A 25-minute call cannot run the full playbook. Everything out of scope is marked N/A, never MISSED.

6. Corrections are appended, never edited. When the rep is right, the original score stays and a dated correction goes under it. Over time that log shows you exactly where the rubric and the humans disagree.

7. The rubric changes by commit, not by override. The rule at the bottom of the file: change it when five scored calls disagree with your judgment in the same direction. Bump the version, write what changed and why. Before any automation turns on, the first five calls get scored by hand.

Not built yet: the rep flagging a dispute with one click and the system proposing the rubric change. That is next. I would rather the rubric move through a commit a person can read than drift one override at a time.

The rubric is a single markdown file in the repo. Link in the comments.
