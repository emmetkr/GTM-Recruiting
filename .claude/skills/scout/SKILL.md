---
name: scout
description: >
  Find open roles that fit Emmet and add the best ones to Notion Job Leads as New, with Fit scored
  and adjusted by what he has applied to, passed on and got screens for. Use for the weekday Job
  Search Scout cloud routine and for "run the scout", "find me new roles", "anything new on the
  boards". Writes Job Leads, and the watchlist on a monthly discovery run. Never applies, emails or messages anyone.
metadata:
  needs: notion-api ats-boards web
  optional: parallel
  uses-skills: notion-crm job-recommender my-context
  runs-in: local cloud
  reads: the ATS boards, the web, Notion Job Leads and Applications, my-context
  writes: Notion Job Leads rows as New, with Fit; the watchlist on a monthly discovery run
---

# Scout

Read `notion-crm` first; the board scripts are `job-recommender`'s (`boards.py`, `picks.py`).
Integrations are declared in the frontmatter. Moved here from the Notion page "Agent: Job Search Scout" on 2026-12-04; that page now
points to this file. Edit this file to change what the Scout looks for.

## What to look for
- **Titles, main (since 2026-12-03):** Sales Director (enterprise, IC) and Sales Engineer, then close
  kin: Solutions Engineer / Consultant, Enterprise Account Executive, Account Director. Quota is fine.
- **Titles, second:** Product Marketing Manager (any level, especially founding / first PMM), Growth /
  GTM Lead, GTM Strategy, Deployment Strategist, founding GTM engineer.
- **Companies:** AI-native and AI-first. Best: AI agents and AI products sold to brand, CX and
  marketing teams (Sierra, Decagon, Parloa, Cresta, Giga, Profound, Siena AI, Gorgias, Lorikeet,
  Retell AI). Also voice / audio / music, media and entertainment tech, creative tools. Seed through
  late stage.
- **Location:** San Francisco Bay Area (onsite or hybrid), Los Angeles (onsite or hybrid), or US
  remote. Skip roles that require being onsite anywhere else (NYC, Seattle, London).
- **Skip:** SDR / BDR / inside sales; Head of Sales or VP Sales; roles that need 8+ years; agency roles.

## Where to look, in this order
1. **Emmet's list:** `python3 .claude/skills/job-recommender/scripts/picks.py list --all --top 40`.
   The companies he chose by hand, read from their own boards and already gated by function, place,
   already-tried and the years wall, in the order his actions point to.
2. **Watchlist and adjacent roles:** `python3 .claude/skills/job-recommender/scripts/boards.py watch`,
   and `boards.py scan "<Company>"` for each company with an open Application (new adjacent roles).
   Watchlist: ElevenLabs, Suno, Simile, Subject, Udio, Runway, Pika, Hedra, Captions, Descript,
   Cartesia, Hume, Sesame, Anthropic, OpenAI, Perplexity, Cursor, Vercel, Clay, Notion, Linear,
   Harvey, Decagon, Sierra, Parloa, Cresta, Giga, Profound, Siena AI, Gorgias, Lorikeet, Retell AI,
   AirOps, Scrunch, Daydream, Simple AI, Nectar Social, Pencil,
   Listen Labs, Outset.
3. **Web search** for recent postings (YC Work at a Startup, Wellfound, "sales engineer" AI agents,
   "founding product marketing"). Web results are often stale: confirm every posting is open with
   `boards.py posting "<url>"` (Ashby, Greenhouse, Lever) or skip it.

## Monthly company discovery (local runs only)
Finds companies that are not watched yet. Run on the first local scout of a month: skip if
`.claude/skills/job-recommender/state/discovery.json` already has a run dated this month, or in a
cloud task (the tool is signed in on Emmet's Mac only).
1. `~/.local/bin/parallel-cli balance get`. Existing credit only: below $2, skip and say so. Never
   run `balance add` and never add a card.
2. `~/.local/bin/parallel-cli findall run "Find AI-native companies that sell AI agents or AI products
   to brand, customer experience, or marketing teams, and that currently have open sales, sales
   engineering, or solutions engineering roles based in the San Francisco Bay Area, Los Angeles, or
   remote in the United States" -g base -n 30 --exclude '<JSON of {name, url} for watched companies>'
   -o <scratch file>`. Send company criteria only: nothing about Emmet, contacts or applications.
   List price is $0.25 plus $0.03 a match.
3. The results are leads to check, not facts. Drop companies already in `state/watchlist.json` or
   `state/universe.json` (the exclude list misses name variants) and large incumbents. For the rest,
   confirm open roles on the company's own board (`boards.py scan "<Company or careers URL>"`).
4. Add a company to `state/watchlist.json` (and `radar.py add`) only when it is AI-native, sells to
   brand, CX, marketing or media teams (not contact-center testing, field service or other back-office
   software: Emmet rejected Cyara and Neuron7 on 2026-12-08), and its Ashby, Greenhouse or
   Lever board shows a wanted role that passes the location rule. List others in the run summary.
5. Append the date, matches and companies added to `state/discovery.json`.

## Fit (1-5)
- **5:** Sales Director or Sales Engineer at an AI company selling agents or AI products to brand, CX
  or marketing teams; SF, LA or remote.
- **4:** Sales Director / Sales Engineer / Solutions Engineer / Enterprise AE at another AI company;
  or PMM / Growth / GTM at an AI media, voice or creative company.
- **3:** Adjacent function (deployment, enablement) or seniority is a stretch.
- **2 or below:** do not add.

Then adjust with what Emmet has done. Run `python3 .claude/skills/job-recommender/scripts/picks.py export`
(it reads `state/verdicts.jsonl` and `state/preferences.json` straight from the repo, so it is
always current):
- Never add a role that matches a "Never add" line.
- Add 1 (max 5) when the role matches two or more "Raise" lines.
- Take 1 off when it matches a "Lower" line and no "Raise" line.
- Say so at the end of Why it fits, for example "(+1: voice AI, product marketing title)".
- Never add a company + title already listed under "How far each application got".

## Writing rows
1. Dedupe first: `notion.py query leads --fields Posting,Company,URL` and
   `notion.py query applications --fields Role,Company,Posting URL`. Match on URL, then company + title.
2. `notion.py create leads` with: Posting = the exact title, Company, Industry, Role type, URL,
   Location, Remote, Comp (if listed), Posted (if listed), Found = today, Fit, Source, Status = New,
   Who to contact, Why it fits. Omit a property rather than guess it.
   - Company is a select: match existing spelling ("Fireworks AI", "Retell AI"); a new name adds an option.
   - Industry: Voice & audio AI, Music AI, Creative & video AI, AI labs, Customer service AI agents,
     AI dev tools, AI infrastructure, AI apps, Marketing tech, AI simulation. Reuse the Industry on
     that company's other rows.
   - Role type: PMM, Growth marketing, GTM strategy & ops, Partnerships, Marketing programs,
     Marketing leadership, GTM Enablement, Deployment / Solutions, Sales. Never GTM / Growth or Other.
   - Who to contact: "Likely hiring manager: <title> (guess from the title)." then "On file: <Name>
     (<title>, <Warmth>); ..." from `notion.py query contacts --where "Company=<Company>"`, Hot and
     Warm first, at most 4, or "On file: no one at this company yet." Never name anyone who is not
     in Contacts or cited in the posting.
   - Why it fits: one plain sentence tying the role to Emmet's background, from `my-context` and
     `docs/career-record.md` only (for example: full-stack GTM engineer and account executive at
     Kartel, 450+ sales meetings, built inbound and outbound agents, Disney media engineering TPM,
     music management). No hype, no new claims.
3. Skip any posting whose Posted date is more than 30 days old, or older than 30 days by its repost date if that is all the board shows (Emmet, 2026-12-08: no applying to roles open for months). At most 5 new rows per run, and only Fit 4 or 5, best Fit first. Before adding, count the New rows already in Job Leads: if there are 30 or more, add only Fit 5 rows (still at most 5) and say in the summary that the triage list is full. Write only to Job Leads. (Cap set 2026-12-08: 208 New leads had piled up and Emmet found Notion crowded.)

## Run summary
How many postings checked, how many added, the top 3 with links, and anything that looked like a
fit but was skipped, with the reason.
