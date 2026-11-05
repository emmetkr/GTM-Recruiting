# Personal GTM System

A job search run like a sales motion: one source of truth, background agents that keep it full, a scoring loop after every call, and a human who makes every outbound move. Same design as the Kartel sales engine. The difference is the product being sold is me.

---

## How it's built

### 1. The CRM (Notion)

Four databases that work like a sales CRM:

| Database | Sales equivalent | Role |
|---|---|---|
| Job Leads | Prospect list | Open roles at target companies |
| Applications | Deals | One row per company + role, with stages: Drafting → Reached out → Applied → Screen → Interviewing → Offer |
| Contacts | Buying committee | Recruiters, hiring managers, and people who can introduce me, each with a suggested opener |
| Calls | Call log | Every interview scored, with a link to the full writeup |

The Job Search page is the dashboard, with views for next steps, new leads, people to contact, and a pipeline board.

### 2. My story (who I am, stated once)

The job-search version of a sales-context / product-context file. It includes:

- the wording I use and the exact claims to keep accurate (role titles, pipeline numbers, what I owned vs. contributed to)
- tailored resumes and cover letters per company in `Job Search/<Company>/`
- rules learned the hard way: emailing a recruiter isn't applying, never guess anyone's pronouns, keep personal and work accounts separate

Every agent reads from this, so they all describe me the same way.

### 3. Background agents (scheduled cloud routines)

| Agent | When | What it does | Sales equivalent |
|---|---|---|---|
| Job Search Scout | Weekdays | Checks target companies' job boards through the Ashby API (more current than web search) and adds open roles to Job Leads | Prospecting |
| Outbound Connector | Mon / Thu | Finds the right people at those companies and adds them to Contacts as "Suggested" with an opener. Never sends anything. | SDR research |
| Inbox Tracker | Weekdays | Reads Gmail (read-only), updates stages, and flags "Reply to X" | Logging activity into the CRM |

### 4. The post-call loop (me + Claude Code)

A transcript goes in. Out come:

- a scorecard (0–100) on 8 weighted dimensions, with quotes: rapport, discovery, narrative clarity, proof, role fit, technical depth, gap handling, close
- the interviewer's read, in their own words
- company intel and what's next
- Notion updates (Calls row, application stage, contacts)
- a thank-you draft for me to edit and send

### 5. Inbound (personal website)

A personal site with an ElevenLabs voice agent people can talk to before meeting me. It works like marketing: interviewers bring it up before I do.

### 6. Guardrails

- Nothing gets sent without me.
- Claims stay accurate and consistent across every channel.
- Stage definitions are strict, so the pipeline view is accurate.

That's why I can trust what the system puts in front of me.

---

## What building it taught me

- **Account separation matters.** The work and personal Gmail connections got mixed up once. Personal and work tools need to be fully separate.
- **Plans and permissions break things.** Notion's SQL query tool needs a Business plan, so the routines use a Notion API token instead. The cloud environment needed full network access to reach the Notion and job-board APIs.
- **Web search is stale.** Job-board APIs confirm a role is really open.
- **Scoring is what makes you improve.** Two scored calls already exposed a pattern (bringing up a different role in another role's interview, answers running long). Without scorecards I'd only have a feeling.

---

## How anyone could replicate it

Packaged as a template someone can set up in an afternoon:

1. **Write a one-page story about yourself.** Which roles and companies you're targeting, three proof points with exact numbers, claims to avoid, and how you talk.
2. **Duplicate the Notion template.** Four databases plus the dashboard.
3. **Turn on three routines.** Fill-in prompts for target companies, sources, and a Notion token.
4. **Install one post-call skill.** Paste a transcript; get a scorecard, Notion updates, and a thank-you draft.
5. **Do a weekly review.** What stalled, who needs a nudge, and which score dimension to fix next.
6. **Optional: a personal site with a voice agent,** so people can talk to you before they meet you.

### What it still needs

- A feedback loop where past scorecards automatically shape interview prep
- Funnel metrics: reply rate per outreach, screen-to-next-round rate
- One-click setup, since the API token and network setup are where non-technical users will get stuck

---

## Why this matters for enablement

This is a working example of building tools that let people create their own assets. It's a GTM system for a team of one, and it uses the same design you'd use to get a growing seller team ready for each launch:

| Personal GTM system | Seller enablement at scale |
|---|---|
| My story, stated once | One launch file per release (benchmarks, pricing, approved claims) |
| Scout + Connector agents | Per-account launch briefs generated on demand |
| Post-call scorecard | Launch calls scored against the messaging, so content gets fixed fast |
| Voice agent on my site | A practice-buyer agent sellers rehearse against |
| Weekly review | Launch readiness and adoption tracking |
| Nothing sent without me | Sellers own the conversation; the system arms them |
