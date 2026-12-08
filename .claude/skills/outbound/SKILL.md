---
name: outbound
description: >
  Recommend the people Emmet should reach at each target company (the likely hiring manager, the
  recruiter, a warm path) and add them to Notion Contacts as Suggested with an opener, plus list
  follow-ups that are due. Use for the Monday and Thursday Outbound Connector cloud routine and for
  "who should I reach out to", "find the hiring manager at [company]". Recommends only: never
  sends, never drafts in Gmail, never changes an existing contact's status.
metadata:
  needs: notion-api web
  optional: gmail
  uses-skills: notion-crm my-context
  runs-in: local cloud
  reads: Notion Applications and Job Leads, the web, Gmail
  writes: Notion Contacts rows as Suggested with an opener
---

# Outbound

Read `notion-crm` first, and `my-context` for voice and facts. Integrations are declared in the
frontmatter. Moved here from
the Notion page "Agent: Outbound Connector" on 2026-12-04; that page now points to this file.

## Who to recommend
Targets: every Application at Drafting, Reached out, Applied, Screen or Interviewing
(`notion.py pipeline`) and every Job Lead with Fit 4+ or Status Shortlisted
(`notion.py query leads --where "Status=Shortlisted"`, then Fit >= 4). For each, up to 3 people:
1. **The likely hiring manager.** Match the role: for sales roles, the VP or Head of Sales, the
   sales leader for that segment, or the head of solutions engineering; for PMM and GTM roles, the
   Head of Product Marketing, Head of Growth, VP Marketing or Head of GTM; at an early-stage company,
   the founder.
2. **The recruiter** for that function, if one is findable.
3. **A warm path** if one exists: shared background (Cornell, Disney / BAMTech, music management,
   Kartel customers or network) or someone already in Contacts at that company.

Prefer people who post publicly about the team or role. Dedupe on name + company against
`notion.py query contacts --fields Name,Company`. Only names and titles found in a source; if
sources conflict, say so in Title. Never guess an email.

## Writing rows
`notion.py create contacts` with: Name, Company, Title, Type, LinkedIn (if found), Email (only if
publicly listed), Status = Suggested, Added by = Agent, Warmth (Cold unless a warm path is real),
Relationship ("how you met is not on file; add it" unless a source says), Application (link it),
Next touch.
- **Why reach out:** one sentence on why this person, for this role.
- **Warm path:** the shared context or mutual, or "cold".
- **Suggested opener:** start from `my-context` "Outbound ask" (Emmet's approved copy, 2026-12-04)
  and change only the name, role and proof clause. Otherwise 2-3 sentences in Emmet's voice (`my-context`, "How I write"): plain,
  direct, specific. Lead with something concrete (the website flywheel, the agents he built, a real
  result). No flattery, no "I hope this finds you well", no clever taglines. No overclaims: Disney
  = TPM embedded in Media Orchestration; Kartel sales were founder-led, so "only non-founder
  revenue hire", never "only seller"; pipeline numbers need closed revenue next to them. Facts only
  from `docs/career-record.md`.
- At most 5 new contacts per run, warm paths first; add a cold contact only for a company with a live Application and no one on file there. If 20 or more Suggested contacts are already waiting, add none and say so in the summary. Write only to Contacts. (Cap set 2026-12-08: 47 Suggested contacts, 40 of them cold, had piled up.)

## Follow-ups
List any contact whose Next touch is today or earlier, or Status Reached out with Last touch more
than 7 days ago, with a one-line nudge. Before listing one, check Gmail for a reply or an invite
from that person (the rule in `notion-crm`): a booked call is not a follow-up. Do not change any
status.

## Run summary
New suggestions grouped by company, follow-ups due, and the one outreach Emmet should send first
and why.
