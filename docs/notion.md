# Notion: the CRM

Workspace "emmet reilly's Space". Hosted Notion MCP (user scope) in Claude Code; the cloud routines
use a Notion internal integration token ("Emmet Reilly Recruiting Engine") over the REST API.
Since 2026-12-04 every read and write can go through one script, `.claude/skills/notion-crm/scripts/notion.py`
(skill `notion-crm`), which reads whole databases with filters and enforces the stage rules in
`rules.py`. It needs NOTION_TOKEN in `.env` or the environment. Schema and ids:
`.claude/skills/notion-crm/references/schema.md`.

| Database | MCP collection (search / fetch / create) | REST database id (routines) |
|---|---|---|
| Job Search page (dashboard) | 4075f51d536681a387c5e02db9db6116 | same |
| Applications (deals) | collection://aeb23e2b-8685-49e7-a4fb-1c06f997a3a6 | 302c8067-6aca-4a20-a42a-aa3ac379a036 |
| Calls (call log, scored) | collection://43c53be2-9b2b-4681-a337-5ac0f380ec63 | 99e5d9fe-e0c4-4448-a7fe-b992b750a30a |
| Contacts (buying committee) | collection://a110f6a7-3593-40da-9388-a184a06f24f1 | f2df3145-9909-47d2-849b-e43759124f07 |
| Job Leads (prospects) | collection://f50b2974-8455-471b-8145-e843421b37a6 | 803d05a6-f253-496f-be48-ac744dbe0cdb |
| Requests (asks to the engine) | collection://42c5f51d-5366-81cd-90bd-000b722da802 | 42c5f51d-5366-8178-af51-dbc34aa6f3e7 |

Agent instruction pages: Job Search Scout 4075f51d536681c1a1aac2e9e86af022, Outbound Connector
4075f51d53668170b72fdb66a621202e. Their text moved into the `scout` and `outbound` skills on
2026-12-04; the pages stay live only until the scheduled tasks are switched (docs/routines.md).

## Stages (Applications)
Drafting → Reached out → Applied → Screen → Interviewing → Offer → Accepted / Rejected / Withdrawn.
Stalled (added 2026-12-02): a deal in Reached out or Applied with no response for 14 days and no
future next step. It carries a "Stalled reason" and goes back to its real stage when a reply or a
call comes in. "Last activity" is the date the rule counts from; set it whenever a deal is touched.
The rule is coded in `notion-crm/scripts/rules.py` and applied by the `crm-sync` skill: at the
start of each session (sessions/START-HERE.md), in pipeline-review, and in the CRM Sync task.
A booked call (an invite in Gmail or an event on the calendar) always beats a stall or a nudge.
Emailing a recruiter is "Reached out", not "Applied". Applied only when a real application exists
(LinkedIn Easy Apply counts, even with no confirmation email).

## Contacts
Type: Hiring manager / Recruiter / Team member / Exec / Warm connector.
Status: Suggested → To contact → Reached out → Replied → Meeting set → Converted / Pass.

## How to read and write from Claude Code (plan limits)
- `query-data-sources` needs a Business plan and FAILS here. Find rows with `notion-search`
  (query = company name, page_url = the Job Search page id), then `notion-fetch` the row.
- Fetching a row returns the data source schema; use those exact property names.
- Create rows with `notion-create-pages` and the collection:// id as the parent data source.
- Update with `notion-update-page` `update_properties`. Dates use `date:<Prop>:start`.
- Calls rows link to the Application (relation) and carry the score, grade and the path of the
  writeup in `calls/`. Rows made before 2026-11-05 point at the old path
  `Job Search/Interview Calls/<Company>/...`; the same files now live in `calls/<Company>/`.

## Scheduled cloud routines (Claude Code routines, env "Default", network = Full)
Being moved onto this repo's skills: one agent, one skill per task, no token in any prompt. The
full plan, prompts and what is still waiting on Emmet are in `docs/routines.md`.
| Routine | Trigger id | Schedule (UTC) | Skill |
|---|---|---|---|
| Job Search Scout | trig_01EZDaWnMzc6scaQ5iNRzGpp | 0 16 * * 1-5 | scout → Job Leads |
| Outbound Connector | trig_01S5rcmT9xDLCFPVN5W7tmKa | 30 16 * * 1,4 | outbound → Contacts (Suggested). Never sends. |
| Inbox Tracker → CRM Sync | trig_013Tykd1tNYKPz5z5MKHg5jw | 30 15 * * 1-5 | crm-sync → Applications, Contacts, Calls |
| Notion Requests | not created yet | hourly 7am-9pm PT | requests → works the Requests database |
| Weekly Recap | not created yet | 30 16 * * 5 (Fri 8:30am PT) | weekly-recap → digests/ |
| Weekly Prep | not created yet | 0 2 * * 1 (Sun 6pm PT) | weekly-prep → digests/, calls/, drafts/ |

Ashby check: `https://api.ashbyhq.com/posting-api/job-board/<slug>?includeCompensation=true`
says whether a posting is really open; web search is often stale.

## Accounts
Job search runs on e@emmetreilly.com. Before any Gmail draft, check the viewUrl's `authuser`:
the claude.ai Gmail connector has flipped back to emmet@kartel.ai before. Never put job-search
email in the Kartel inbox.

## Enrichment: Clay CLI (personal workspace "emmetreilly", id 1456754)
Set up 2026-11-05. Signed in via `clay login --device`; session in `~/.config/clay/config.json`.
`CLAY_API_KEY` in `.env` is a scoped key that only allows searches; run enrichment with the OAuth
session (`env -u CLAY_API_KEY npx -y @clay-run/cli ...`). Never use the Kartel Clay webhook for
job-search contacts; it writes into Kartel's HubSpot.
- Find a person: `clay searches query-mode create --query 'select from people where full_name contains "X" and experiences.any(is_current = true and company_name contains "Co")'` then `clay searches query-mode run <searchId>`.
- Work email: `clay routines runs start function:t_0tnqqjc52aCaY6PFz8S --input '{"items":[{"id":"x","inputs":{"Full Name":"...","Company Name":"...","Company Domain":"...","LinkedIn URL":"..."}}]}'` then `clay routines runs get <runId>`. 11-step waterfall with validation.
- First use: John Santorum → john@elevenlabs.io (2026-11-05).

## Sidebar and CRM layout (set 2026-12-02)
The Notion sidebar has a "Job Search" tab laid out like a CRM: Deals (Applications, "Next steps"
view), Contacts (Contacts, "People to contact" view) and Leads (Job Leads, "Shortlisted" view), with
shortcuts to the dashboard and the four databases. The labels are sidebar-only; the databases keep
their names. Applications also has a "Pipeline board" view grouped by Stage. "New leads to triage"
is grouped by Role type. The dashboard opens with ONE dated line, then the kanban board (Emmet, 2026-12-02: he scrolls
past anything longer; tables of stages and deals above the board were "way too hard to follow").
The line: date, counts of active deals, stalled deals and leads, the furthest-along deal with its
next date, and referrals out of open deals. Everything else is read off the board, whose cards
show Role, Company, Referral, Posting URL, Next step and Next step date. Refresh the line when a
stage changes. No stage tables, deal tables or change logs on the dashboard.

## Job Leads: roles and who to contact (set 2026-12-02)
- Role type is finer now: PMM, Growth marketing, GTM strategy & ops, Partnerships, Marketing
  programs (partner, customer, field, events, integrated, content, influencer), Marketing
  leadership, GTM Enablement, Deployment / Solutions, Sales. "GTM / Growth" and "Other" are
  retired; no open row uses them.
- "Who to contact" (text): the likely hiring manager's title, marked as a guess from the title,
  then the people already in Contacts at that company with warmth, Hot and Warm first. Names come
  only from Contacts or the posting. The Scout page says how to fill it for new rows.
- Company is a select (was text, converted 2026-12-02 with values kept) so it filters from a
  dropdown. Industry (select) is set per company: Voice & audio AI, Music AI, Creative & video AI,
  AI labs, Customer service AI agents, AI dev tools, AI infrastructure, AI apps, Marketing tech,
  AI simulation.
- The dashboard's leads view is "All postings": one flat table, every lead not Pass or Applied,
  sorted by Fit, with quick filters for Role type, Status and Company (Emmet: groups by role were
  hard to scan). Shortlisted and New this week also have a Role type quick filter.
- 2026-12-02 17:41 UTC: "Data and automation" was moved to Trash, taking Contacts, Job Leads,
  Calls and both agent pages with it. Restored the same day. If every dashboard view says "the
  original database has been moved to Trash", restore that page first.

## Backlog (Emmet, 2026-12-02; not started, wait for his go)
- Outbound that finds the key people to reach at each target company, built the way Meeple's
  outbound is (see the OUTBOUND-PLAN page under Meeple in Notion). The Outbound Connector routine
  already adds Suggested contacts on Mondays and Thursdays; this would go further.
- A Companies database (accounts) that Deals, Contacts, Leads and Calls all relate to.

## How the Scout learns (built 2026-12-02; simpler once the Scout runs on the repo)
`.claude/skills/job-recommender/scripts/picks.py` keeps every action and outcome in
`state/verdicts.jsonl` (applied +3, shortlist +2, open +1, pass -2, screen +5, interview +7,
offer +9, rejected -3, averaged per trait). `picks.py export` prints the result as text, and that
text lives on the Scout's Notion page under "Learned preferences", with rules above it for moving
Fit up or down by 1. The Scout reads its page each run, so the section must be replaced by hand
(from a session) whenever an outcome is recorded. The apply, intake and pipeline-review skills each
say to do this.

## Lead to deal (rule set 2026-12-02)
A lead leaves "Leads to triage" the moment its Status is anything but New. Marking a lead Applied
in Notion is all Emmet has to do; the session-start rule in sessions/START-HERE.md then creates
the Applications row and links the two. `apply` does the same when it submits. Notion's own
database automations could do it instantly (Job Leads > lightning icon > when Status is set to
Applied, add a page to Applications), but they cannot be created through the connector and may
need a paid plan.

## Deal model: job + person, then referral (Emmet, 2026-12-02)
"I find the job, the person, and then merge them", then get a referral, then apply.
- A Job Lead with no person stays a lead (Shortlisted).
- Once a person is found, create the Applications row at Drafting with Lead and Contacts linked,
  and set the lead to Applying.
- Applications has "Referral": No person yet, Person found, Asked, Referred, Declined.
- Contacts has "Warmth": Hot (already talking to me or has acted for me), Warm (a connection or an
  introduction, not yet engaged), Cold (no relationship). Set it on every new contact.
- Ask for the referral before applying.
- Contacts has "Relationship": how Emmet knows the person, with dates and the source (LinkedIn
  export, LinkedIn messages, an email thread, Clay's work history). Blank means nothing on file.
  If the source says nothing about how you met, write "how you met is not on file; add it" and
  never guess. View: "Who I know" (Hot and Warm, grouped by company).
- Job Leads has "Referral contacts" (relation to Contacts) and "Referral route" (who, how warm, or
  "No one found yet" plus the sources checked). View: "Leads and who can refer me".
- Where relationship evidence lives: LinkedIn export (job-recommender/data/linkedin/Connections.csv
  and messages.csv), the Gmail connector (e@emmetreilly.com only), emmet@kartel.ai in Chrome
  (signed in as /mail/u/1), Clay work history (shared school or employer). emmetkr66@gmail.com and
  emmetkreilly@gmail.com are not signed in anywhere; their Google Takeout mail exports go in
  job-recommender/data/takeout/<account>/ (git-ignored). Read headers only (From, To, Cc, Date,
  Subject), never bodies in bulk.
The four databases and the two agent pages now live under "Data and automation" inside Job Search;
their ids are unchanged. Meeple's pages live under "Source of record".
