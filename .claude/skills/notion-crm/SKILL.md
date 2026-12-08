---
name: notion-crm
description: >
  How to read and write the job-search CRM in Notion (Applications, Contacts, Job Leads, Calls,
  Requests) with one script, and the stage rules that every write must follow. Use whenever a
  skill or a cloud routine needs to query, create or update a Notion row, check what is open, or
  decide whether a deal is booked, stalled or due a nudge. The other skills call this one.
metadata:
  needs: notion-api
  optional: notion-mcp gmail google-calendar
  runs-in: local cloud
  reads: Notion Applications, Contacts, Job Leads, Calls and Requests
  writes: the same five databases, through notion.py and the stage rules in rules.py
---

# Notion CRM

Integrations are declared in the frontmatter (`docs/integrations.md` has the full map). The token
is `NOTION_TOKEN` (the "Emmet Reilly Recruiting Engine" integration), in the environment or in
`.env`. Python 3.9, standard library only. No MCP server needed, so it works in cloud routines and
on any Notion plan. If the token is missing the script says so: stop and report it, never look for
the token anywhere else and never print it.

## The script
`python3 .claude/skills/notion-crm/scripts/notion.py <command>`. `--help` lists everything.

| Job | Command |
|---|---|
| What fields a database has | `schema applications` (or contacts, leads, calls, requests) |
| Every row, filtered | `query leads --where "Status=New" --not "Company=Suno" --fields Posting,URL,Fit` |
| Open deals, their people, emails and a Gmail query each | `pipeline` (`--json` for the full record) |
| Apply the rules to every open deal | `assess --evidence ev.json` (see below) |
| Leads marked Applied/Applying with no deal | `leads-applied` |
| One row | `get <page id or URL>` |
| Change a row | `set <id> Stage=Screen "Next step date=2026-12-08" --append "Notes=2026-12-04: ..."` |
| New row | `create calls "Call=Profound - James, intro" "Date=2026-12-08T13:00:00-08:00" Status=Upcoming "Application=<id>"` |
| Read or add page content | `body <id>` / `body <id> --write out.md` |

`query` reads the whole database, every page of it. Notion's MCP search returns a sample and
cannot filter by status (that is how leads were missed on 2026-12-04); use this script for any
"every row where" question.

## Rules every write follows
Coded in `scripts/rules.py`, tested in `tests/test_rules.py` (run it after any change to the rules;
add a test case whenever a rule gets a real deal wrong).
- Stages: Drafting → Reached out → Applied → Screen → Interviewing → Offer → Accepted / Rejected /
  Withdrawn, plus Stalled. `set` refuses to move a Stage backwards or touch a closed deal. The one
  move back allowed: Stalled → its real stage when a reply or a booked call comes in.
- Applied only when a real application exists (an ATS or LinkedIn confirmation, or Emmet says so).
  Emailing a recruiter is Reached out.
- **A booked call beats everything.** Before calling any deal stalled or due a nudge, look for an
  invite or a reply in Gmail (and the calendar where connected). A call on or after today sets
  Stage to Screen (or keeps Interviewing / Offer), Next step = the call, Next step date = its day,
  the contact to Meeting set, and adds an Upcoming Calls row.
- Stalled: Reached out or Applied, 14+ days since Last activity (else Applied, else the last dated
  line in Notes), nothing back since, and no Next step date today or later. Write "Stalled reason"
  in one line: who went quiet, since when, what was never followed up.
- Set "Last activity" whenever a deal is touched. Append to Notes with a dated line; never
  overwrite Notes. Never delete rows.
- No fact without a source (CLAUDE.md non-negotiable 1). Emails only from a header or a source.

## The assess step
`pipeline --json` gives each deal its contacts' emails and a ready `gmail_query`. Run the query,
then write what you found to a JSON file keyed by deal id:
`{"<deal id>": [{"kind": "invite", "date": "2026-12-03", "when": "2026-12-08", "who": "James Underhill", "source": "Gmail invite"}]}`
(kinds: invite, reply, meeting). `assess --evidence that.json` returns one verdict per deal:
booked, replied, revive, stalled, nudge-due, ok or closed. Act on the verdict; do not re-judge it.

## Reference
`references/schema.md`: database ids, the main properties and what they mean. Run `schema <db>`
for the live option lists; they change.
