# Job search engine

One folder, one VS Code window, for everything about my job search. It is the Kartel sales engine
pointed at me: Notion is the CRM, scheduled routines keep it full, every interview is scored like a
sales call, and no message goes out without me. `docs/Personal GTM System.md` is the long version.

## Layout
- `calls/<Company>/<YYYY-MM-DD> <Interviewer> - <round>.md`: one file per interview. Prep before,
  scorecard after (same file name pattern; prep files end in `prep`). Transcript links, the
  interviewer's read, intel, next steps, thank-you drafts all live here.
- `companies/<Company>/`: the tailored resume and cover letter per company, as sent.
- `resume/master/`: the master resume. `resume/archive/`: old versions.
- `drafts/`: every email or message written for me, waiting for my OK. Nothing is sent from here.
- `digests/`: weekly recaps (Friday), weekly preps (Sunday) and pipeline reviews, dated.
- `recommendations/`: dated files of moves from the job recommender (roles worth going after,
  each with the fit, the gap, the route in and the drafted ask).
- `sessions/START-HERE.md`: the rule a hook prints into every prompt: read the `humanizer` skill
  before any writing task. Edit that file to change what every session is told.
- `sessions/chats/<YYYY-MM-DD> <session id>.md`: every chat, saved by a hook after each turn. My
  prompts, the replies and one line per tool call. Tool output is left out.
- `docs/career-record.md`: the canonical career record. Every role, fact (by id), number and
  claim rule, with sources and open conflicts. Read it before writing a resume, cover letter or
  answer; add new facts there first.
- `docs/kartel-record.md`: the evidence behind every Kartel claim (HubSpot, git, offer letter,
  year-in-review), each marked Verified, Partly, Not supported or Open. Its status wins over the
  career record. Private: never paste it into an application or anything shared.
- `docs/meeple/HOW-MEEPLE-IS-BUILT.md`: how Meeple is built, with the ElevenLabs integration in
  depth. The source for any claim about Meeple.
- `docs/notion.md`: database ids, routines, stage rules, how to read/write Notion from here.
- `docs/routines.md`: the cloud scheduled tasks, each running one skill from this repo.
- `.claude/skills/`: the knowledge layer and the workflows (below).

The tracker is Notion, not a file. See `docs/notion.md`. `companies/Submissions-legacy.csv` is a
pre-Notion list kept for history only.

## Knowledge layer (read by every workflow, edited rarely)
- `my-context`: who I am as a candidate. Target roles, comp, non-negotiables, story, how I write,
  form answers. My career facts live in `docs/career-record.md`, which it points to.
- `interview-playbook`: how I answer, the plays per stage, the scripts I've rehearsed, the
  objections, the recurring coaching themes from past scorecards.
- `scoring-rubric`: the 8-dimension, 0–100 scorecard used on every call.
- `notion-crm`: one script (`notion.py`) for every Notion read and write, and the stage rules as
  tested code (`rules.py`). Every skill and scheduled task that touches Notion goes through it.
- `humanizer`: the AI-writing-tells checklist (from github.com/blader/humanizer). Every piece of
  copy passes through it before it is saved or shown to me. See non-negotiable 8.

## Workflows
- `prep`: company + round + interviewer in; a battle plan out, saved to `calls/`.
- `intake`: transcript in; scorecard to `calls/`, Notion Calls row + Application update, thank-you
  draft to `drafts/`, follow-ups.
- `apply`: a Shortlisted lead in; tailored resume + cover letter to `companies/`, the form filled in
  Chrome up to Submit (I click it), Application row, hiring-manager note drafted in Gmail.
- `job-recommender`: the front of the chain. I paste a role or say "scan [company]'s board"; it
  reads the real posting against `my-context`, answers yes, close or no with quotes, finds who I
  know there from my LinkedIn export, and drafts the ask. A yes hands off to `apply`. Its `data/`
  folder is git-ignored and stays local.
- `warm-connections`: a company in; everyone I could reach there, ranked (direct, named by me,
  shared school or employer via Clay, mutuals, cold), recorded in Notion Contacts and the lead.
- `pipeline-review`: every open Application: healthy, nudge, stalled, dead, with the nudge drafted.
- `weekly-recap`: Friday morning. What got done this week, graded against Sunday's plan, plus
  every live Application. Replaced `weekly-update`.
- `weekly-prep`: Sunday evening. The week ahead day by day: calls and their prep, follow-ups,
  asks, drafts to send, the top three outcomes. Runs `prep` for early-week calls.
- `crm-sync`: Gmail (and calendar) against Notion: replies, invites, stalls, leads marked Applied.
  Runs at the start of every session and in the weekday CRM Sync task. A booked call is never a nudge.
- `scout`, `outbound`: what the weekday Scout and the Mon/Thu Outbound tasks do (Job Leads, Contacts).
- `requests`: works the Notion Requests database, so I can ask for prep, a review, a fit check or
  a draft from Notion and get the answer in the row.

One agent, many skills: the scheduled tasks are Claude Code on this repo told which skill to run.
To change what an agent does, edit its skill, not a prompt or a Notion page.

## Keeping Notion and GitHub in sync
- Notion: any turn that changes the state of an application (new files in `companies/`, a call
  file, a draft reply, a status email read) updates the matching Applications / Job Leads / Calls /
  Contacts row in that same turn. Don't leave it for the CRM Sync task. Stage rules in
  `docs/notion.md` still apply (no "Applied" without a real submission).
- GitHub: `.claude/hooks/autosync.sh` runs as a Stop hook after every turn. It commits and pushes
  to the private origin only, and skips anything that looks like a secret file.

## Non-negotiables
1. Never fabricate a fact about a company, a role or a person. Cite the posting, an email, a
   transcript, a Notion row or a link. Otherwise say "unknown" and add it to "to find out".
2. Never send anything on my behalf. Drafts go to `drafts/` or into the writeup, and I send.
3. One source of truth for my facts: `docs/career-record.md` for what I've done, `my-context` for
   who I am as a candidate. Quote them; never reword a claim two ways.
4. Pronouns: they/them for anyone whose pronouns I haven't confirmed. Never infer from a name.
   Confirmed: Tanner Skenderian (ElevenLabs Talent) is she/her.
5. Plain text, my words, no emojis, dates as YYYY-MM-DD, answers short.
6. Check which Gmail account a connector is signed into before drafting (see `docs/notion.md`).
7. This repo is private. Its only remote is the private GitHub repo emmetkr/GTM-Recruiting. Never
   push it to the public website repo or any public remote.
8. Any task that produces copy or writing runs it through the `humanizer` skill before the text is
   saved or handed to me: emails, LinkedIn messages, asks, thank-you notes, cover letters, resume
   bullets, application answers, prep scripts, digests. Load the skill, apply it in embedded mode
   (final text only), and use my own sent emails or the voice in `my-context` as the writing sample
   when one is at hand. It never overrides non-negotiables 1 and 3: no new facts, no reworded claims.
