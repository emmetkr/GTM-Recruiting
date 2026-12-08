---
name: job-recommender
description: >
  The front of my job-search chain. Use when I paste a role or a link and ask "is this a fit",
  "should I apply to this", "what about this one"; when I say "scan [company]'s board" or "what's
  open at [company] for me"; and for "who do I know at [company]". It reads the real posting
  against my-context, says yes, close or no with the reasons quoted, finds who I know there, and
  drafts the ask. A yes hands off to `apply`. Also holds optional sources ("what's new", "find me
  roles"). Reads my-context, BRIEF.md and SCORING.md. Sends nothing.
metadata:
  needs: ats-boards notion-api
  optional: linkedin-export gmail clay fantastic-jobs chrome notion-mcp google-calendar tactiq
  uses-skills: my-context
  runs-in: local cloud
  reads: the posting from the ATS boards, my-context, BRIEF.md, SCORING.md, the LinkedIn export
  writes: recommendations/ dated files, the drafted ask, picks log in its git-ignored data/ folder
---

# Job recommender

## My chain, and which skill does what
1. **I find a role** somewhere: LinkedIn, Wellfound, a newsletter, a friend. (Me.)
2. **Is this a fit?** or **scan this board.** (This skill.)
3. **Tailor the resume and cover letter, fill the form.** (`apply`.)
4. **People at the company.** People I know: this skill. The hiring manager I don't know: `apply`.
5. **Track it.** Notion, by the rules in `docs/notion.md`. (`apply`, `crm-sync`.)

This skill does steps 2 and 4. It does not suggest jobs unless I ask (see "Optional sources").
On 2026-11-14 I agreed that agents may look on their own across job boards as well as company
boards, and bring me a list. The weekday Scout routine (`scout` skill) does that into Job Leads.

## A. "Is this a fit?" (I paste the posting text or a link)
1. Get the full posting. A link on Ashby, Greenhouse or Lever: `python3 scripts/boards.py posting
   "<url>"`, which also proves it is still open. Anything else: use what I pasted, and say the
   posting was not re-checked.
2. Check before judging:
   - `state/exclusions.json` and Notion (an open Application or lead at this company; `apply`
     allows one role per company at a time). If I have already tried it, say so and stop.
   - Place, against BRIEF.md.
   - The years line (SCORING.md section 9): firm, softened, or counts related work.
3. Judge by `SCORING.md`. Every requirement quoted from the posting and paired with a
   `my-context` id, or named as a gap. Check quotes: `boards.py quote "<url>" "<text>"`.
4. Answer in this order, short:
   - **Verdict:** yes, close (one named gap), or no. One line of why.
   - **Why it fits:** two or three quote -> my-context pairs.
   - **The gap**, quoted. And whether the years line is firm.
   - **What `apply` would flag:** in person outside LA, pay under my floor, "Head of" or 8+ years.
   - **Who I know:** section C, run now.
   - **To find out.**
5. Record it: append to `state/seen.jsonl`. If the verdict is yes or close, add the role to Notion
   Job Leads as New with the verdict in its notes (`docs/notion.md`). Shortlisted is my call:
   when I say "apply" or "shortlist it", set it and hand to `apply`.

## B. "Scan [company]'s board"
1. `python3 scripts/boards.py scan "<company name | careers page URL | board URL>"`. It finds the
   board (a name is a guess: confirm it is the right company from the postings), lists roles in
   my functions and marks each: read this, wall (asks 7+ years), outside your places, already tried.
2. Run section A on each "read this" role, at most five, best first. List the rest in one line
   each with the reason they were not read.
3. If nothing fits, say so, and say what the board shows about the company instead: how many
   roles, which functions, whether a marketing leader is being hired (a team forming).
4. Offer to add the company to `state/watchlist.json` when the role I want is not posted yet.

## C. "Who do I know at [company]?"
For the full search (Notion Contacts, Gmail, the calendar, Tactiq, Clay secondaries by school or
employer, mutuals) and recording people in Notion, hand off to `warm-connections`; it hands back
here for step 4, the ask. The steps below are the quick version.
1. `python3 scripts/ties.py company "<Company>"`: direct connections with message history, people
   whose messages mention it, and mutual connections I recorded by hand.
2. If nobody: ask me to do the check the export cannot. LinkedIn > People > filter "1st" and
   "Connections of" a founder or the likely manager. Record it with `ties.py mutuals`.
3. Respect every NOTE on a person. A mutual connection is a question ("how well do you know X?"),
   not a tie.
4. Draft the ask in `drafts/<YYYY-MM-DD> <Company> - ask to <Person>.md`, in my voice from
   `my-context` "How I write". For someone I don't know, start from `my-context` "Outbound ask" (my
   approved copy) and change only what it says to change. Five parts: how we know each other, why now, one line of proof, a
   link, one small request. It names the team that fits me (BRIEF.md), not a generic one.
5. Open threads count too: before drafting, check `drafts/` and Notion Contacts for anyone at
   this company I already wrote to or was offered an introduction to, and say so.

## D. My list ("what's new", "what should I look at", "show me my list")
The default source of suggestions: 76 companies chosen by hand (creative and video AI; voice,
audio and music AI; go-to-market tools; AI platforms; since 2026-12-03, AI agents and AI for
brands), read from their own boards. Sales-side roles (Sales Director, Sales Engineer) rank first. I said on
2026-11-14 that this list was the one that worked.
1. `python3 scripts/picks.py list --new` (or without `--new` for everything). It gates by function,
   place, already tried and the 7-year wall, then orders by what I have opened, applied to and passed.
2. Show me at most ten, numbered, one line each. Do not judge all of them: wait for me to pick.
3. **Record every reaction, in the same turn, without being asked:**
   - I ask "is this a fit" about one, or say "tell me more": `picks.py mark <n> open`
   - I say shortlist it: `picks.py mark <n> shortlist`
   - `apply` finishes and I have submitted: `picks.py mark <n> applied`
   - I pass. A role has a dozen traits and I am rejecting one of them, so act on my reason:
     - **I gave a reason about a kind of role** ("not influencer marketing", "no paid social",
       "too senior"): turn it into the trait it names and make it a rule at once:
       `picks.py mark <n> pass "<my words>" --trait "title has: influencer" --hide`
       Use `--hide` when I reject the kind of work outright, `--lower` when I am lukewarm. Traits
       are `title has: <word>`, `function: ...`, `place: ...`, `in person`, `years asked: ...`,
       `flag: ...`, `company: ...`, `field: ...`. A new title word becomes a trait from then on.
     - **I gave a reason about this one role only** ("posted in July", "pay too low"): record it
       with my words and no `--trait`.
     - **I gave no reason:** record it, then ask once, offering the two or three traits that
       most likely explain it. Do not guess silently.
   - Then tell me, in four short lines, exactly what the script printed: what was recorded, the
     rule it made and how to undo it, what it did NOT assume (company, field, place), which other
     roles disappeared, and what took the empty place.
   A reaction to a role that came from somewhere else (pasted, LinkedIn) is recorded too: add a
   line to `state/verdicts.jsonl` with the same fields.
4. **Record outcomes, in the same turn, without being asked.** When a role I went after moves
   (a screen is booked or held, an interview, an offer, a rejection), run
   `picks.py outcome "<Company>" <screen|interview|offer|rejected> "<what happened>" [--role "<words>"]`.
   A screen counts +5, an interview +7, an offer +9, a rejection -3, each as its own line. If the
   rejection came with a reason, name the trait it is about (`--trait "function: enablement"`) so
   only that is counted against. For a role with nothing on file, add `--title`, `--field`, `--loc`,
   `--arr`, `--years`. Nothing else: since 2026-12-04 the Scout runs on this repo (the `scout`
   skill) and reads `state/` with `picks.py export` itself, after autosync pushes it. Until the
   scheduled tasks are switched over (`docs/routines.md`, "Status"), also replace the "Learned
   preferences" section on the Notion page "Agent: Job Search Scout" with what `picks.py export` prints.
5. `picks.py learned` shows what I have said outright and what my actions add up to. Stated rules
   live in `state/preferences.json`; `picks.py forget "<trait>"` undoes one. A rule that should
   outlive this list (a kind of work I never want) is proposed for `BRIEF.md` and added only if I agree.
6. A company I mention liking goes on the list: `picks.py add <system> <board name> "<Company>" "<field>"`
   (find the board with `boards.py scan`).

## Optional sources (only when I ask to look wider)
- `scripts/boards.py watch`: named companies, for a role that is not posted yet. Free.
- `scripts/radar.py poll`: 170-odd company boards, new roles within minutes of posting. Free.
- `scripts/feeds.py newsletters | hn | jobs | launches`: newsletters and community threads. They
  find companies more than roles. Next Play's lists are cut off for non-members.
- `scripts/fj.py`: paid aggregator, capped. Use it to re-rank a wide pool by my rules, not to browse.
  `--feed jb` reads LinkedIn, Wellfound and Y Combinator listings (added 2026-11-14); the same
  role posted in several cities costs one credit per city.
- `scripts/li_mine.js` (added 2026-11-14): my own LinkedIn in a separate Chrome window that I log
  in to myself. `node li_mine.js` reads my job picks and saved jobs; `node li_mine.js search` reads
  the Jobs home page and six searches. LinkedIn's terms do not allow automated access: one light
  read a day at most, and it stops at any verification page.
- Keys in `.env` for sources not wired yet: `SOCIALFETCH_API_KEY` (live LinkedIn job search and a
  posting's hiring team, 6 credits a search) and `XAI_API_KEY` (Grok, posts on X).
Whatever a source returns goes through section A before I see it. Write results to
`recommendations/<YYYY-MM-DD>.md` as moves (format in SCORING.md).

## Files
- `BRIEF.md`: what I am looking for and what never to show. Facts about me stay in `my-context`.
- `SCORING.md`: how to judge. Read it before judging anything.
- `state/` (tracked): `exclusions.json`, `watchlist.json`, `seen.jsonl`, `verdicts.jsonl`,
  `feeds.json`, `universe.json`.
- `data/` (git-ignored, never commit, never send outside): cached postings, the LinkedIn export
  copies, `people_notes.json`.

## Rules that do not bend
- Never send anything. Drafts only.
- No fact about a company, role or person without a source; otherwise "unknown" under "To find out".
- They/them for anyone whose pronouns I have not confirmed.
- No scores. Yes, close or no, with quotes.
- "Builder" wording is not fit. Judge what the job is (SCORING.md section 1).
- When I react to a verdict, append to `state/verdicts.jsonl` and propose the change to
  `BRIEF.md`. Change it only when I agree.
