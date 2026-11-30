---
name: apply
description: >
  Apply to a role: tailored resume and cover letter in my voice, the application form filled in
  Chrome up to (not including) Submit, the Application row in Notion, and a drafted note to the
  hiring manager in Gmail. Use for "apply to [role]", "apply to my shortlist", "send in an
  application at [company]". Reads my-context and interview-playbook. Never submits or sends.
---

# Apply

## Which roles (check before any work)
- Only Job Leads rows with Status = Shortlisted, or a role I name in chat. New is my inbox.
- One role per company at a time. If the company already has an open Application, or another
  lead there is Applying/Applied, stop and ask. No near-duplicate roles.
- ElevenLabs: hold until I've talked to Bence (rejected from GTM Enablement 2026-11-10).
- Check the posting is still open: Ashby API (`docs/notion.md`), Greenhouse
  `boards-api.greenhouse.io/v1/boards/<co>/jobs/<id>`, or the page. Closed → set the lead to Pass.
- Flag before building: onsite outside LA, comp below the floor in my-context (TODO until set),
  or a "Head of" / 8+ years ask.

## The resume and cover letter
- Start from `resume/master/Emmet_Reilly_Resume_GTM.docx` and the cover letter layout in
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
- STOP before Submit. Screenshot the filled form, tell me what's in it, and I click Submit.

## After I submit
- Notion: create the Application row (Stage Applied, Applied date, Posting URL, Resume, Source,
  link the Lead) and set the lead to Applied with the Application relation.
- Hiring manager: find the likely HM from the posting, team page or LinkedIn. Name the source;
  if unconfirmed, write "likely HM". Email via personal Clay (see `docs/notion.md`; never the
  Kartel webhook). Contacts row, Type Hiring manager, Status To contact.
- Note to the HM: Gmail draft on e@emmetreilly.com (check authuser), copy in `drafts/`. Under
  120 words: applied today, the one thing from my background that matches their team, one
  link, one ask. I send it.

## End with
One line per role: files made, form state (filled, waiting on my Submit / blocked by X), HM
found or not, draft link.
