---
name: warm-connections
description: >
  Find everyone I could reach at a company, ranked by warmth, and record them in Notion. Use for
  "who do I know at [company]", "find warm connections at [company]", "find me a referral at
  [company]", "any secondaries at [company]", "my contact at [company] is [name]", and before any
  `apply` (the deal model asks for a person, then a referral, then the application). Searches the
  LinkedIn export, Notion Contacts, Gmail, the calendar, Tactiq and Clay (shared school or
  employer). Finds and records people only: never drafts in Gmail, never sends.
metadata:
  needs: linkedin-export contacts-index notion-api gmail
  optional: google-calendar tactiq clay notion-mcp
  uses-skills: notion-crm job-recommender
  runs-in: local
  reads: LinkedIn export, contacts index, Notion Contacts, Gmail, the calendar, Tactiq, Clay
  writes: Notion Contacts rows and the lead
---

# Warm connections

Input: a company. Optional: a role (a Job Lead) or a person I name ("my contact at Hone is Oliver
Brady"). Output: a ranked list of people, the Notion rows to match, and what is still unknown.
Drafting the ask belongs to `job-recommender` section C and the humanizer rule in CLAUDE.md.

## Before searching
1. Read the Notion rules in `docs/notion.md` ("Deal model", "Contacts") and the `notion-crm` skill.
2. What is already on file. `python3 .claude/skills/notion-crm/scripts/notion.py query contacts
   --fields Name,Company,Title,Status,Warmth,Relationship,Email,LinkedIn` and match the company
   name loosely (spelling variants, "AI" suffix). No token: `notion-search` with the company name
   and `data_source_url` = `collection://a110f6a7-3593-40da-9388-a184a06f24f1`, then
   `notion-fetch` each hit (`query-data-sources` fails on this plan). Also find the company's
   Job Lead (`query leads --where "Company=<Company>"`) and any Applications row.
3. `drafts/` and `calls/<Company>/`: anyone I already wrote to, was offered an introduction to, or
   met in an interview. Say so up top.
4. The company's email domain, from the posting, a past email or its site. Unknown means search by
   name only and say so.

## Tiers, warmest first
Run the sources for tiers 1 and 2 in parallel. Each person gets one line of evidence: the source,
the date, what it shows.

### 1. Direct: someone I already talk to who works there
- My contacts index, first: `python3 .claude/skills/warm-connections/scripts/contacts.py company
  "<Company>" --domain <domain>` and `contacts.py person "<Name>"`. One local file merging Google
  Takeout contacts, Mac Contacts vCards, WhatsApp (counts and last date, never text), the LinkedIn
  export and mailbox headers from Takeout Mail. Warmth words: close (two-way, 20+ messages,
  within two years), talked, lapsed (two-way but over two years ago), one-way, saved only.
  When I say someone is not a route (family, an ex, anyone personal), run `contacts.py mark
  "<Name>" "<my words, short>" --hide` and `ties.py mark` with the same note, then rebuild.
  Hidden people never appear in a list, a draft or Notion. Keep the reason vague in the note. Employer is known only for LinkedIn connections, cards with an
  organization and work email domains, so a phone-only friend who works there will not show up by
  company: ask me. Rebuild with `contacts.py build` when a new export lands in
  `job-search/contacts-import/` (git-ignored; data/imports/ also works); I browse it with `contacts.py open`. The index and panel live
  in git-ignored `data/` and never leave this Mac: never paste rows into Notion, Clay or a draft
  beyond the one person being recorded.
- LinkedIn export: `python3 .claude/skills/job-recommender/scripts/ties.py company "<Company>"
  [--alias "<other spellings>"]`. Tie words: real, light, one-way, none. It lists current
  employers only and respects every NOTE on a person (`ties.py mark`); obey them.
- Notion Contacts: the rows found above.
- Gmail (claude.ai connector, `search_threads`). Confirm the account first: a thread's viewUrl
  `authuser` or the To header must be e@emmetreilly.com. If it is emmet@kartel.ai, skip Gmail and
  say so. Search `"<Company>"` and `from:<domain> OR to:<domain> OR cc:<domain>`. Read headers and
  subjects; open a body only to confirm one relationship, never in bulk. ATS mail, job alerts and
  newsletters are not people. Takeout exports for my other addresses, if present, sit in
  `job-recommender/data/takeout/<account>/`; read their headers the same way.
- Google Calendar (`search_events` on the company name and domain). This connector is signed into
  emmet@kartel.ai, my work calendar. A hit means I met the person through Kartel: say so, write
  "Kartel calendar, <date>" as the source, keep deal details out of Notion, and ask me before
  using a Kartel customer or prospect as a job-search route.
- Tactiq (`search_meetings` with the company name and each name found). Search and list only on
  this plan; a transcript call returns access_required.
Warmth: Hot if we wrote both ways or met (ties.py "real", a two-way thread, an invite, a meeting).
Warm if only connected or one side wrote.

### 2. Named by me
When I name a person, record my words and the date verbatim in Relationship ("Emmet,
2026-12-04: my contact at Hone is Oliver Brady"). Then find the real touchpoints: Gmail and Tactiq
for the full name and first name plus domain, the calendar, and `ties.py person "<Name>"`. On
2026-12-04 this found a 2026-10-28 calendar invite from oliver@hone.com. Add each touchpoint with
its date. Status = To contact, Added by = Emmet. Hot if a touchpoint shows we are talking; else Warm.

### 3. Secondary: shared school or employer (Clay)
Personal Clay workspace "emmetreilly" (id 1456754) only. Never the Kartel Clay webhook; it writes
into Kartel's HubSpot. My ties (docs/career-record.md): Cornell University (B.S. Information
Science, 2017-2021), Disney Streaming / BAMTech / Hulu / ESPN (2021-2025), Kartel AI (2025-present);
smaller ones: The FarmLink Project (2020), Activist Artist Management (2019), Inserve (2016-2018).
- Run it: `python3 .claude/skills/warm-connections/scripts/clay_ties.py "<Company>" [--domain
  <domain>] [--tie cornell --tie disney] [--limit 5]`. `--dry-run` prints the queries and spends
  nothing; run it first. Default ties: cornell, disney, kartel.
- Quota: the free plan allows 100 results per rolling 30 days, and every result returned counts.
  Keep `--limit` small (5 or less), start with the one or two likeliest ties, and narrow by domain
  when known. quota_exceeded means stop: say when it resets and put the rest under "to find out".
  Results are cached for the day in `job-recommender/data/clay/`; do not rerun the same search.
- One query per tie. Clay returns only `matched_experiences` for the current role, never which
  school or employer matched, so a combined query cannot say which tie a person shares.
- By hand, if the script fails: `env -u CLAY_API_KEY npx -y @clay-run/cli searches query-mode
  create --query '<query>'`, then, as a separate command, `... searches query-mode run --limit 5
  <searchId>`. npm prints EBADENGINE warnings: capture stdout and grep the searchId. Piping create
  straight into a parser inside one `$(...)` failed twice on 2026-12-04. A query that worked:
  `select from people where experiences.any(is_current = true and company_name contains "Distyl")
  and education.any(school_name contains "Cornell")`. Grammar: `... searches query-mode reference`.
- Check each find against the export: `ties.py person "<Name>"`. A connection moves to tier 1.
- Record at most three per company: the closest to the role first, then the most senior.
Warmth: Cold (a shared school is a reason to write, not a relationship). Warm path: "Cornell alum
(Clay, <date>)" or "ex-Disney Streaming (Clay, <date>)".

### 4. Secondary: a mutual connection
The export cannot see mutuals. Give me the exact check: LinkedIn > search the company > People >
filter "1st" connections; then search the founder or the likely hiring manager, open "Connections
of", and filter "1st". Record what I report:
`ties.py mutuals "<Company>" --via "<Name (role)>" --names "A, B"`.
A mutual is a question ("how well do you know A?"), not a tie. Add the mutual to Contacts (Type =
Warm connector, Company = where they work, linked to the target lead) only after I say I know them
well enough to ask.

### 5. Cold: the likely hiring manager
From the posting and the `outbound` rules for who hires each role. A name only if a source shows
it (posting, team page, LinkedIn); otherwise the title, marked "guess from the title". Warmth =
Cold, Status = Suggested.

## Recording in Notion (same turn)
- Update before you create: a person already in Contacts gets a dated line added to Relationship
  and their missing fields filled. Never lower Status, never overwrite Relationship or Notes.
- New rows: `notion.py create contacts` (or `notion-create-pages` under the Contacts collection
  id) with Name, Company, Title, Email (from a header or a source only), LinkedIn, Type, Warmth,
  Status (Suggested for my finds; To contact for people I named), Added by (Agent, or Emmet for
  tier 2), Relationship (how I know them, with dates and sources; if no source says, "how you met
  is not on file; add it"), Warm path, Why reach out (one line: why this person for this role),
  Leads and Application relations.
- Into Notion goes the fact of the tie (dates, the tie word, the source's name), never message
  text or anything copied out of `job-recommender/data/`.
- Job Lead: set "Referral route" (who, tier, warmth, source; or "No one found yet. Checked:
  <sources>, <date>") and link "Referral contacts".
- Deal model: once a real person in tiers 1 to 3 (or a mutual I confirmed) is found for a lead,
  create the Applications row at Drafting with Lead and Contacts linked, Referral = Person found,
  Last activity = today, and set the lead's Status to Applying. If the row exists, link the people
  and move Referral to Person found only from "No person yet". A cold guess alone does not open a
  deal. No Job Lead for the company: record the contacts only and say no lead exists.

## Output to me
1. A ranked list, one line each: tier, name, role, the tie and its source with the date, the
   suggested first move (ask for a referral, ask how well I know them, check LinkedIn, wait).
2. Checked and empty: each source with what was searched ("Gmail e@emmetreilly.com: 'Distyl',
   distyl.ai, nothing").
3. To find out: unknown relationships, Clay ties not run (and why), the LinkedIn mutual check.
4. What changed in Notion, with links.
Then offer the ask for the top person, drafted by `job-recommender` section C.

## Rules that do not bend
- Never fabricate a fact about a person. Every name, title, email and relationship has a source;
  otherwise "unknown" under "to find out". Never guess how I know someone.
- They/them for anyone whose pronouns I have not confirmed. Confirmed: Tanner Skenderian is she/her.
- `job-recommender/data/` (the LinkedIn export, takeout, Clay cache) never leaves this machine:
  never commit it, paste it into a draft, or copy it into Notion.
- Never send anything and never draft in Gmail. This skill finds and records people.
- Clay: personal workspace only, small limits, stop on quota_exceeded.
