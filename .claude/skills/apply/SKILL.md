---
name: apply
description: >
  Apply to a role: tailored resume and cover letter in my voice, the application form filled in
  Chrome up to (not including) Submit, the Application row in Notion, and a drafted note to the
  hiring manager in Gmail. Use for "apply to [role]", "apply to my shortlist", "send in an
  application at [company]". Reads my-context and interview-playbook. Never submits or sends.
metadata:
  needs: chrome gmail notion-mcp docx-tools ats-boards
  optional: clay
  uses-skills: my-context interview-playbook humanizer job-recommender warm-connections notion-crm
  runs-in: local
  reads: my-context, docs/career-record.md, interview-playbook, the posting, warm-connections results
  writes: companies/<Company>/ resume and cover letter, the application form in Chrome up to Submit, Notion Applications row, Gmail draft to the hiring manager
---

# Apply

## Which roles (check before any work)
- Referral first (2026-12-02): before building anything, check the deal's Referral field. If it
  is "No person yet" or "Person found", find the person and draft the referral ask first, and tell
  me. Apply cold only if I say so.
- Only Job Leads rows with Status = Shortlisted, or a role I name in chat. New is my inbox.
- One role per company at a time. If the company already has an open Application, or another
  lead there is Applying/Applied, stop and ask. No near-duplicate roles.
- ElevenLabs: hold until I've talked to Bence (rejected from GTM Enablement 2026-11-10).
- Check the posting is still open: Ashby API (`docs/notion.md`), Greenhouse
  `boards-api.greenhouse.io/v1/boards/<co>/jobs/<id>`, or the page. Closed → set the lead to Pass.
- Flag before building: onsite outside LA, comp below the floor in my-context (TODO until set),
  or a "Head of" / 8+ years ask.

## The resume and cover letter
- Start from the master for the role type in `resume/README.md` (sales of any kind, the resume of record:
  `resume/master/Emmet_Reilly_Resume_SE.docx`; product marketing / GTM:
  `resume/master/Emmet_Reilly_Resume_PMM.docx`), add the new file to that README's "As sent"
  table once it is submitted, and use the cover letter layout in
  `companies/ElevenLabs/Emmet_Reilly_Cover_Letter_ElevenLabs_EnterprisePM.docx`. Edit with
  python-docx; remove `w:hyperlink` elements from a paragraph before rewriting it, or the old
  link text is left behind. PDF: `soffice --headless --convert-to pdf`. Resume stays one page:
  render page 1 with `sips` and look at it.
- Every fact comes from `docs/career-record.md`, by bullet id. Use the canonical numbers. Follow "Claims to
  keep tight": Disney is "built the roadmap with the engineering leads", never "owned"; don't
  name Netflix, FOX, Spectrum, Gap or SharkNinja as customers; Head of GTM, not Director.
- Reorder bullets and change labels to match the posting's words. Don't invent work to match it.
- Voice: first person, short sentences, concrete numbers, no hype, no emojis. Cover letter is
  five short paragraphs: the role and why I fit, the most relevant job, Kartel, "I also build",
  one closing line. Under 250 words.
- Save to `companies/<Company>/Emmet_Reilly_{Resume,Cover_Letter}_<Company>_<RoleShort>.{docx,pdf}`.

## The form (Claude in Chrome)
- New tab, open the posting's apply page. Fill name, email, phone, location, links, resume and
  cover letter upload, and free-text questions (answers from my-context, saved first to
  `companies/<Company>/application-<RoleShort>.md`).
- Standard questions (authorization, sponsorship, start date, in-office, LinkedIn, salary, EEO,
  how did you hear) come from "Application form answers" in my-context, word for word. A
  question it doesn't cover: leave it and list it for me, then add my answer there.
- Never fill: passwords, SSN or government IDs. Never tick arbitration agreements,
  certifications or attestations; I read and tick those myself.
- CAPTCHA, login wall or account creation: stop and hand it to me.

### How to fill it: the page tree, not pixels
- Act by ref, never by x/y. Read the form with `read_page` (full tree, not `filter: interactive`:
  that filter drops the question text, and the question text is what says which box is which).
  Fill with `form_input` on the ref, upload with `file_upload` on the ref, click with `ref`.
  Coordinates only for a control that has no ref in the tree (some custom dropdowns); say which
  one in the end report.
- Name check before every fill. Write down the pair first: the question as the tree words it,
  and the answer going in. If the ref's label is not that question, don't fill; re-read the tree
  and find the right ref. Two fields with the same label (two "Location" boxes, two "Other"
  boxes): tell them apart by the section heading above each, or leave both and list them for me.
- Refs go stale. After anything that changes the page (a dropdown choice that reveals new
  questions, an upload, "Add another", a next-page button), read the tree again before the next
  fill. Never reuse a ref from before the change.
- Any button named Submit, Apply, Send, Finish or Confirm is off limits. Next / Continue on a
  multi-page form is fine only when the tree shows more questions follow, not a submission.

### Done check: read it back
- When every field is filled, read the whole form back from the tree (`read_page`, or
  `get_page_text` for long free text) and compare each value to
  `companies/<Company>/application-<RoleShort>.md` and to "Application form answers" in
  my-context. The form is "filled" only when every value matches.
- Report a table: question, intended answer, what the form holds now, match or not. Include
  the uploaded file names as the form shows them, every required field still empty, and every
  question left for me.
- A mismatch gets fixed and read back again. Don't report from memory of what was typed: the
  read-back is the evidence, since autofill and input masks change values after they go in.
- STOP before Submit. Screenshot the filled form as well, give me the table, and I click Submit.

## After I submit
- Notion: create the Application row (Stage Applied, Applied date, Posting URL, Resume, Source,
  link the Lead) and set the lead to Applied with the Application relation.
- Hiring manager: find the likely HM from the posting, team page or LinkedIn. Name the source;
  if unconfirmed, write "likely HM". Email via personal Clay (see `docs/notion.md`; never the
  Kartel webhook). Contacts row, Type Hiring manager, Status To contact.
- Note to the HM: Gmail draft on e@emmetreilly.com (check authuser), copy in `drafts/`. Under
  120 words: applied today, the one thing from my background that matches their team, one
  link, one ask. I send it.

- Recommender: record the application so it learns (`picks.py mark <n> applied` for a role from
  my list; otherwise add a line to `.claude/skills/job-recommender/state/verdicts.jsonl`), and
  set the linked Job Lead to Applied so it leaves "Leads to triage".

## End with
One line per role: files made, form state (filled and read back, waiting on my Submit /
blocked by X), any field filled by coordinates, HM found or not, draft link.
