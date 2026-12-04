# Skill Integrations Map Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Every skill declares the integrations it needs, and one command checks those declarations,
shows which skills can run in a cloud task, and writes the skill-by-integration table.

**Architecture:** Each `SKILL.md` declares its needs in frontmatter `metadata` (the Agent Skills
spec's free-form string map), so the dependency lives with the skill (the "declare dependencies"
point in the 2026-12-04 skills talk). One registry, `docs/integrations.json`, lists every
integration (where it is configured, which account, whether a cloud task can reach it) and every
cloud task (its skill and attached connectors). `scripts/integrations.py` reads both, checks them,
and generates `docs/integrations.md`. Nobody hand-edits the generated file.

**Tech Stack:** Python 3.9 standard library only (the repo's convention; no PyYAML). unittest.

**Spec:** No separate spec. Requirements come from the 2026-12-04 chat (`sessions/chats/2026-12-04 c764076d.md`):
list which skill needs which integration; say which account each connector is signed into; say
what works in cloud tasks; catch the cases that bit us that day (Calendar connector on
emmet@kartel.ai, Tactiq and Clay local-only, Notion token in prompts).

## Global Constraints
- Python 3.9, standard library only. Scripts run from the repo root.
- No secret values anywhere in the registry or the generated file: env var names and file paths only.
- Dates YYYY-MM-DD. Plain text, no emojis (CLAUDE.md non-negotiable 5).
- Frontmatter values are single-line strings (the `metadata` map in the Agent Skills spec is string to string). Lists are space-separated ids.
- `name` and `description` frontmatter stay exactly as they are.
- Integration ids are lowercase kebab-case and defined once, in `docs/integrations.json`.

## Review Focus
1. A skill with no `metadata` block (another session adds skills: `warm-connections`, `weekly-prep` and `weekly-recap` appeared on 2026-12-04): check must name the file and fail, never skip it. Test in Task 2.
2. A typo in an id (`gmial`): check fails and suggests the closest valid id. Test in Task 2.
3. `uses-skills` cycles (`requests` -> `crm-sync` -> `notion-crm`, and any future loop): the closure must terminate and still collect every need. Test in Task 2.
4. A word that matches an integration but is not one (the company "Clay" on the Scout watchlist): a keyword hit is a warning, never an error, and registry patterns name commands (`clay searches`), not bare words. Test in Task 2.
5. A cloud task whose skill (through `uses-skills`) needs a local-only integration or a connector the task does not attach: error naming the task, the skill chain and the missing piece; a connector signed into the wrong account (Calendar on emmet@kartel.ai): warning. Test in Task 2.

---

### Task 1: The registry

**Files:**
- Create: `docs/integrations.json`
- Test: `scripts/tests/test_integrations.py` (registry test only in this task)

**Interfaces:**
- Produces: `docs/integrations.json` with this shape, read by Task 2:
  ```json
  {"integrations": {"<id>": {"what": "...", "where": "...", "account": "...", "cloud": true,
                             "connector": "Gmail" , "secret": "NOTION_TOKEN in .env and cloud env",
                             "patterns": ["regex", "..."], "note": "..."}},
   "tasks": {"<task name>": {"trigger": "trig_...", "skill": "crm-sync", "connectors": ["Gmail"],
                             "status": "live | waiting: <why>"}}}
  ```
  `connector` is set only for claude.ai connectors (the name a task attaches). `cloud` is true only
  when a cloud task can reach it today or by attaching `connector`.

- [ ] **Step 1: Write the failing test** `test_registry_is_complete`: loads the file; every integration has `what`, `where`, `cloud`, `patterns`; every task's `skill` is a folder in `.claude/skills/`; no value matches `ntn_|sk-|secret_[A-Za-z0-9]{10}` (no secrets).
- [ ] **Step 2: Run** `python3 scripts/tests/test_integrations.py` and expect FAIL (file missing).
- [ ] **Step 3: Write `docs/integrations.json`** with these integrations. Values below are what is known on 2026-12-04; check each against its source while writing (`~/.claude.json` for scopes, `.mcp.json`, `docs/notion.md`, `docs/routines.md` and RemoteTrigger `list` for tasks):

| id | where | account | cloud | connector | patterns (start) |
|---|---|---|---|---|---|
| notion-api | `notion-crm/scripts/notion.py`, NOTION_TOKEN | integration "Emmet Reilly Recruiting Engine" | true once the token is in the cloud env | | `notion\.py`, `notion-crm` |
| notion-mcp | hosted Notion MCP, user scope; claude.ai connector "Notion" | emmet reilly's Space; no Business plan (query-data-sources fails) | true via connector | Notion | `notion-(search\|fetch\|update-page\|create-pages)` |
| gmail | claude.ai connector | e@emmetreilly.com (check `authuser` before drafting) | true | Gmail | `gmail`, `search_threads` |
| google-calendar | claude.ai connector | emmet@kartel.ai, NOT the job-search account | true | Google_Calendar | `calendar` |
| web | WebSearch, WebFetch | | true | | `web ?search`, `webfetch` |
| ats-boards | public Ashby, Greenhouse, Lever APIs via `boards.py`, `picks.py` | none | true | | `boards\.py`, `picks\.py`, `ashby` |
| linkedin-export | `job-recommender/data/linkedin/` (git-ignored) | | false | | `connections\.csv`, `ties\.py`, `data/linkedin` |
| clay | Clay CLI, OAuth in `~/.config/clay/`; `CLAY_API_KEY` in `.env` (search only); Clay MCP user scope | workspace "emmetreilly" | false | | `clay (searches\|routines\|login)`, `clay-run`, `mcp__clay` |
| tactiq | MCP, user scope | free plan: search and list only, no transcripts | false | | `tactiq` |
| chrome | Claude in Chrome | Emmet's Chrome profiles | false | | `chrome` |
| playwright | `.mcp.json` | | false | | `playwright` |
| fantastic-jobs | `fj.py`, `FANTASTIC_KEY` in `.env` | | false | | `fj\.py` |
| github-repo | cloud task checkout of emmetkr/GTM-Recruiting | | false until the Claude GitHub app has access | | |

  Tasks: CRM Sync, Job Search Scout, Outbound Connector, Notion Requests, plus any task `docs/routines.md` lists by the time this runs (the other session added a Sunday Weekly Prep and a Friday Weekly Recap). Copy skill, connectors and status from `docs/routines.md`.
- [ ] **Step 4: Run** the test and expect PASS.
- [ ] **Step 5: Commit** `git add docs/integrations.json scripts/tests/test_integrations.py && git commit -m "Add the integrations registry"`

### Task 2: The checker and the table

**Files:**
- Create: `scripts/integrations.py`
- Test: `scripts/tests/test_integrations.py` (add to it), fixtures in `scripts/tests/fixtures/skills/<name>/SKILL.md`

**Interfaces:**
- Consumes: `docs/integrations.json` (Task 1).
- Produces:
  - `read_skill(path: str) -> dict` with keys `name`, `needs` (list), `optional` (list), `uses_skills` (list), `runs_in` (list of "local", "cloud"), `has_metadata` (bool), `text` (str). Parses only the frontmatter between the first two `---` lines; handles folded `description: >` blocks; reads `metadata:` children `needs`, `optional`, `uses-skills`, `runs-in`.
  - `load_registry(path: str) -> dict`
  - `closure(name: str, skills: dict) -> tuple[set, set, list]`: all needs, all optional needs and the chain of skills visited, following `uses_skills` and stopping on repeats.
  - `check(skills: dict, registry: dict) -> list[tuple[str, str, str]]` as (level "error" or "warning", where, message).
  - `render(skills: dict, registry: dict) -> str`: the markdown for `docs/integrations.md`.
  - CLI: `check` (prints findings, exit 1 on any error), `render` (writes `docs/integrations.md`, then runs check), and `hook` (renders, then prints `{"systemMessage": "integrations check failed: run python3 scripts/integrations.py check"}` if there are errors; always exits 0 so it never blocks a commit).

- [ ] **Step 1: Write the failing tests**, each with fixtures:
  - `test_missing_metadata_is_error`: a fixture skill with no `metadata` gives `("error", "<path>", "no metadata block")`.
  - `test_unknown_id_suggests`: `needs: gmial` gives an error whose message contains `gmail`.
  - `test_cycle_terminates`: skills a uses b, b uses a, a needs web, b needs gmail; `closure("a")` returns needs `{"web", "gmail"}`.
  - `test_keyword_hit_is_warning_only`: a skill whose text says "Clay, Notion, Linear" (company names) with `needs: none` gives no error and no clay warning (pattern needs a command); a skill whose text says `clay searches query-mode` without declaring `clay` gives one warning.
  - `test_cloud_task_needs_local_integration`: a task whose skill uses a skill that needs `linkedin-export` gives an error naming the task, the chain and `linkedin-export`; a declared `optional` local need gives no error.
  - `test_cloud_task_missing_connector`: skill needs `gmail`, task connectors `[]`: error naming `Gmail`.
  - `test_wrong_account_warns`: `google-calendar` with an account note containing "NOT the job-search account" gives a warning on every task that attaches it.
  - `test_render_has_every_skill_and_integration`: rendered markdown contains one row per fixture skill and one column per integration in use.
  - `test_hook_warns_never_blocks`: with a fixture error, `hook` prints JSON whose `systemMessage` starts "integrations check failed" and exits 0; with no errors it prints nothing.
- [ ] **Step 2: Run** `python3 scripts/tests/test_integrations.py` and expect FAIL (module missing).
- [ ] **Step 3: Implement `scripts/integrations.py`.** Suggestion for typos with `difflib.get_close_matches`. `render` writes, in order: a generated-file header ("Generated by scripts/integrations.py on YYYY-MM-DD. Do not edit; edit SKILL.md metadata or docs/integrations.json."), the skill-by-integration table (`x` needed, `o` optional, blank otherwise, plus a runs-in column), the integrations table (where, account, cloud, secret location, note), the cloud tasks table (skill, connectors, status, and "ok" or the first error), then the current findings.
- [ ] **Step 4: Run** the tests and expect PASS.
- [ ] **Step 5: Commit** `git add scripts/ && git commit -m "Add the skill integrations checker"`

### Task 3: Declare needs in every skill

**Files:**
- Modify: frontmatter of every `.claude/skills/*/SKILL.md` (17 on 2026-12-04, plus any added since)

**Interfaces:**
- Consumes: ids from `docs/integrations.json`; `check` from Task 2.

- [ ] **Step 1: Run** `python3 scripts/integrations.py check` and expect one "no metadata block" error per skill.
- [ ] **Step 2: Read each SKILL.md in full** (the `no-skimming` rule) and add, after `description`:
  ```yaml
  metadata:
    needs: <ids or none>
    optional: <ids>
    uses-skills: <skill names>
    runs-in: <local and/or cloud>
  ```
  Starting proposal, from the 2026-12-04 scan. Confirm each line against the skill's text:

| skill | needs | optional | uses-skills | runs-in |
|---|---|---|---|---|
| apply | chrome gmail notion-mcp | clay | my-context interview-playbook humanizer job-recommender notion-crm | local |
| crm-sync | notion-api gmail | google-calendar | notion-crm job-recommender | local cloud |
| humanizer | none | | | local cloud |
| intake | notion-api | tactiq | scoring-rubric interview-playbook my-context humanizer notion-crm job-recommender | local cloud |
| interview-playbook | none | | | local cloud |
| job-recommender | ats-boards notion-api | linkedin-export gmail clay fantastic-jobs chrome | my-context | local cloud |
| my-context | none | | | local cloud |
| notion-crm | notion-api | | | local cloud |
| outbound | notion-api web | gmail | notion-crm my-context | local cloud |
| pipeline-review | notion-api gmail | | crm-sync notion-crm humanizer | local cloud |
| prep | gmail notion-mcp web | google-calendar | my-context interview-playbook scoring-rubric humanizer | local cloud |
| requests | notion-api | | notion-crm crm-sync prep pipeline-review weekly-prep weekly-recap job-recommender humanizer | cloud local |
| scoring-rubric | none | | | local cloud |
| scout | notion-api ats-boards web | | notion-crm job-recommender my-context | local cloud |
| warm-connections | linkedin-export notion-api gmail | google-calendar tactiq clay | notion-crm | local |
| weekly-prep | notion-api gmail | google-calendar | prep crm-sync humanizer | local cloud |
| weekly-recap | notion-api gmail | | humanizer | local cloud |

- [ ] **Step 3: Replace the prose "Needs:" lines** in `notion-crm`, `crm-sync`, `scout`, `outbound` and `requests` with what only prose can say (the account caveat, "stop if NOTION_TOKEN is missing"). The list itself lives in frontmatter only.
- [ ] **Step 4: Run** `python3 scripts/integrations.py check` and expect no errors. Fix real errors in the skill or the registry, never by loosening the checker. Expected warnings to keep and report: google-calendar account.
- [ ] **Step 5: Confirm the skills still load.** Invoke one edited skill (`notion-crm`) with the Skill tool and check that the skill list in the next system reminder still shows all of them.
- [ ] **Step 6: Commit** `git add .claude/skills && git commit -m "Declare integrations in every skill"`

### Task 4: Generate the table and keep it current

**Files:**
- Create (generated): `docs/integrations.md`
- Modify: `CLAUDE.md` (Layout and Knowledge layer), `docs/routines.md` (point its connector column at the registry), `.claude/hooks/autosync.sh`

**Interfaces:**
- Consumes: `render` and `check` CLIs from Task 2.

- [ ] **Step 1: Run** `python3 scripts/integrations.py render` and expect `docs/integrations.md` with 17+ skill rows and exit 0.
- [ ] **Step 2: CLAUDE.md:** under Layout add "`docs/integrations.md`: which skill needs which integration, which account, what runs in the cloud. Generated by `scripts/integrations.py`." Under Knowledge layer add one rule: "A new or changed skill declares its integrations in `metadata` (needs, optional, uses-skills, runs-in); run `python3 scripts/integrations.py render`."
- [ ] **Step 3: autosync.sh:** after `git add -A`, if a staged path matches `\.claude/skills/.*/SKILL\.md` or `docs/integrations\.json`, run `python3 scripts/integrations.py hook` and `git add docs/integrations.md`. The hook's own test (Task 2) covers the warning; the script never blocks the commit.
- [ ] **Step 4: Verify.** `bash -n .claude/hooks/autosync.sh` exits 0, and `python3 scripts/integrations.py hook` prints nothing on the real repo.
- [ ] **Step 5: Commit** `git add docs/integrations.md CLAUDE.md docs/routines.md .claude/hooks/autosync.sh && git commit -m "Generate docs/integrations.md and keep it current"`

## After the plan
When the scheduled tasks are switched (`docs/routines.md`, "Status"), rerun
`python3 scripts/integrations.py check`: it is the pre-flight for every task, and an error there
means a task would fail in the cloud.
