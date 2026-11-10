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
- `digests/`: weekly updates and pipeline reviews, dated.
- `docs/notion.md`: database ids, routines, stage rules, how to read/write Notion from here.
- `.claude/skills/`: the knowledge layer and the workflows (below).

The tracker is Notion, not a file. See `docs/notion.md`. `companies/Submissions-legacy.csv` is a
pre-Notion list kept for history only.

## Knowledge layer (read by every workflow, edited rarely)
- `my-context`: my facts. Target roles, comp, non-negotiables, story, resume bullets with ids,
  the claims to keep tight. The ONLY place my facts live.
- `interview-playbook`: how I answer, the plays per stage, the scripts I've rehearsed, the
  objections, the recurring coaching themes from past scorecards.
- `scoring-rubric`: the 8-dimension, 0–100 scorecard used on every call.

## Workflows
- `prep`: company + round + interviewer in; a battle plan out, saved to `calls/`.
- `intake`: transcript in; scorecard to `calls/`, Notion Calls row + Application update, thank-you
  draft to `drafts/`, follow-ups.
- `apply`: a Shortlisted lead in; tailored resume + cover letter to `companies/`, the form filled in
  Chrome up to Submit (I click it), Application row, hiring-manager note drafted in Gmail.
- `pipeline-review`: every open Application: healthy, nudge, stalled, dead, with the nudge drafted.
- `weekly-update`: the Friday digest across every live Application.

## Keeping Notion and GitHub in sync
- Notion: any turn that changes the state of an application (new files in `companies/`, a call
  file, a draft reply, a status email read) updates the matching Applications / Job Leads / Calls /
  Contacts row in that same turn. Don't leave it for the Inbox Tracker routine. Stage rules in
  `docs/notion.md` still apply (no "Applied" without a real submission).
- GitHub: `.claude/hooks/autosync.sh` runs as a Stop hook after every turn. It commits and pushes
  to the private origin only, and skips anything that looks like a secret file.

## Non-negotiables
1. Never fabricate a fact about a company, a role or a person. Cite the posting, an email, a
   transcript, a Notion row or a link. Otherwise say "unknown" and add it to "to find out".
2. Never send anything on my behalf. Drafts go to `drafts/` or into the writeup, and I send.
3. One source of truth for my facts: `my-context`. Quote it; never reword a claim two ways.
4. Pronouns: they/them for anyone whose pronouns I haven't confirmed. Never infer from a name.
   Confirmed: Tanner Skenderian (ElevenLabs Talent) is she/her.
5. Plain text, my words, no emojis, dates as YYYY-MM-DD, answers short.
6. Check which Gmail account a connector is signed into before drafting (see `docs/notion.md`).
7. This repo is private. Its only remote is the private GitHub repo emmetkr/GTM-Recruiting. Never
   push it to the public website repo or any public remote.
