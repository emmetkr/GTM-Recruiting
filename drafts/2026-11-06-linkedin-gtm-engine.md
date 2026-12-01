# LinkedIn post: gtm-engine (open-source GTM skeleton for founders)


Update 2026-12-01: post deleted. Luke objected and said the gtm-engine system is Kartel IP. Do not repost or reuse.
Status: draft, not posted. Repo has no GitHub remote yet; needs a public link before this goes up.
Sources: ~/Desktop/gtm-engine README.md, SETUP.md, STACK.md, CLAUDE.md; my-context [B1].
Rewritten 2026-11-06 with the ASD-STE100 skill (STE-flavored mode).

---

I am the first GTM hire at Kartel. With our CTO, I built a sales engine that cut sales ops from 25 hours a week to minutes. I deleted everything specific to Kartel and open-sourced the skeleton. Now any founder can run it.

The skeleton is a go-to-market system that Claude Code agents run. Clone it. Tell it what you sell. Connect your CRM and your call recorder. Then you get:

- Prep before every meeting. The agent builds it from your playbook and the history of the deal.
- A full loop after every call. The agent scores the transcript from 0 to 100 against your playbook. It updates the deal, creates follow-up tasks and drafts a follow-up email. Then it posts a card in your sales Slack channel. Nobody types anything.
- A pipeline digest every Friday. It names the real blocker on each deal.
- One file per fact. Prices and product claims stay the same across all agents.

Two rules keep the system honest:
1. Skills hold the knowledge. Agents do the work. No agent keeps its own copy of a fact. Change a price in one file, and every agent uses the new price on its next run.
2. Agents write drafts. People send them. No agent sends an email or changes a deal stage without a person.

Three mistakes we paid for. The repo documents each one:
- Call transcripts arrive in parts. If you score a 7-minute stub of a 40-minute call, you post a wrong F grade to Slack. Wait until the call duration stops changing.
- If you create a scheduled agent from inside a session, the agent can have no repo and no connectors. It can still look healthy for days.
- In at least one sequencing tool, when you delete a lead from a campaign, the tool unsubscribes that lead for your whole team. Test destructive calls on yourself first.

The minimum stack is Claude Code, GitHub, a CRM and a call recorder. Setup to your first scored call takes about an hour. The license is MIT.

The link is in the comments.
