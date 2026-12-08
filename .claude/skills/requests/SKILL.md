---
name: requests
description: >
  Work the Notion Requests queue: every row with Status New gets the skill its Type names, the
  output written into the row's page, and Status set to Done or Needs you. Use for the hourly
  Notion Requests cloud routine and for "check my requests", "anything in the queue". This is how
  Emmet asks the engine for work from Notion, his phone or anywhere without opening VS Code.
  Never sends anything.
metadata:
  needs: notion-api
  uses-skills: notion-crm crm-sync prep pipeline-review weekly-prep weekly-recap job-recommender humanizer my-context
  runs-in: local cloud
  reads: Notion Requests rows with Status New
  writes: the answer into each row's page, Status Done or Needs you
---

# Requests

Read `notion-crm` first. Each Type runs another skill from this repo; integrations are declared in
the frontmatter, and a skill that needs something a cloud run cannot reach makes the row Needs you. Database id and
fields: `notion-crm/references/schema.md`.

## Steps
1. `notion.py query requests --where "Status=New" --json`. None: stop and say "queue empty" in one
   line. Oldest first; at most 5 per run (the rest wait for the next hour).
2. For each: `notion.py set <id> Status=Working`, then run the skill for its Type. Read Request,
   Company and Details as the ask; read the page body too (`notion.py body <id>`), Emmet may have
   written more there.

| Type | Run | Output in the page |
|---|---|---|
| Sync now | `crm-sync`, full mode | its summary |
| Prep | `prep` for Company and the round in Details | the battle plan |
| Pipeline review | `pipeline-review` | the review, nudges drafted inline |
| Weekly update | `weekly-recap` | the recap |
| Weekly prep | `weekly-prep` | the plan for the week; prep files and drafts go in the page |
| Fit check | `job-recommender` section A on the link in Details | verdict, quotes, gap |
| Scan a board | `job-recommender` section B for Company | the roles worth reading |
| Draft a message | the voice and facts in `my-context`, through `humanizer` | the draft, marked "DRAFT, not sent" |
| Other | read the ask; if a skill fits, run it; if not, Needs you | the answer, or the question |

3. Write the output: `notion.py body <id> --write /tmp/out.md` (plain paragraphs, `## ` headings,
   blank line between paragraphs), then
   `notion.py set <id> Status=Done "Result=<one line>" "Done at=<today>"`.
4. **Needs you** instead of Done when the ask needs anything a cloud run cannot reach: the LinkedIn
   export (`job-recommender/data/` is local only, so "who do I know" runs on Emmet's machine),
   Chrome (`apply`), a missing fact, or a choice that is Emmet's. Put the question in Result, one line.
5. Every piece of writing (prep scripts, drafts, digests) goes through the `humanizer` skill before
   it is written to the page (CLAUDE.md non-negotiable 8). Nothing is ever sent; drafts are text in
   the page.
6. Files the skill would normally save (`calls/`, `digests/`, `drafts/`) go in the page instead.
   When Emmet next works locally and asks, copy them into the repo.

## Rules
- A request is never run twice: Working and Done rows are skipped.
- A request that fails partway: Status = Needs you, Result = what failed, in one line.
- No fact without a source, as in every other skill.
