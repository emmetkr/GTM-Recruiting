# LinkedIn comment reply: disputed call scores (gtm-engine post)

Status: draft, not sent. Reply to the comment: "Love that a human approves anything that goes
out... Curious how you handle a call score the rep disagrees with: do they correct it, and does
that feed back into the scoring?"

Sources: gtm-engine .claude/skills/sales-call-scorer/RUBRIC.md ("Changing this rubric"),
agents/postcall/RUNBOOK.md (CORRECTION entries), SETUP-PROGRESS.md step 3b. The one-click
dispute tally is not built; docs/Personal GTM System.md lists the automatic feedback loop as future.

---

Yes, and the disagreement is the useful part.

Every sub-score has to cite a quote from the transcript, or state that the thing was absent. So the rep is never arguing with a number, they're arguing with a line. Half the time they read the quote and agree. The other half they're right, and that's signal.

When they're right: the original score stays, a dated correction gets appended underneath. Scores are never edited in place, so you can see where the rubric and the humans disagree.

Feedback into scoring is deliberate, not automatic. The rubric is a versioned file with a rule at the bottom: change it when five scored calls disagree with your judgment in the same direction. Then bump the version, write down what changed and why, commit. Before automation turns on at all, the first five calls get scored by hand to tune it.

What I haven't built yet is the rep flagging a dispute with one click and the system tallying them and proposing the rubric change. That's next. I'd rather the rubric change through a commit a human can read than drift one override at a time.
