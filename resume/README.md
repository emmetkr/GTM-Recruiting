# Which resume is current

Updated 2026-12-03. Start any new tailoring from a file in `master/`. Everything in `archive/` is
an old version or draft, kept for history only.

## Current (start here)
| Role type | File | Notes |
|---|---|---|
| **Sales, all kinds (SE, AE, sales director): the source of record** | `master/Emmet_Reilly_Resume_SE.docx` (+ `.pdf`) | "Full-stack GTM engineer and account executive." Approved by Emmet 2026-12-03 as the resume of record. Same file as `companies/Sierra/Emmet_Reilly_Resume.pdf`. Default for every sales-side role. |
| Sales, older variant | `master/Emmet_Reilly_Resume_Sales.docx` (+ `.pdf`) | Earlier Sierra sales version, 2026-12-03. Use only if Emmet asks. |
| Sales director / AE | `master/Emmet_Reilly_Resume_SalesDirector.docx` (+ `.pdf`) | Copy of the Sierra Sales Director resume, 2026-12-03. Selling work first. |
| Product marketing / GTM | `master/Emmet_Reilly_Resume_PMM.docx` | The Sierra PMM resume as approved line by line, 2026-12-02. Form answers in `master/PMM-application-answers.md`. |

## As sent, per company (don't edit; these are the record)
| Company | Role | File | Sent |
|---|---|---|---|
| Sierra | Enterprise Sales Director, Retail / Sales Engineer, CBS | `companies/Sierra/Emmet_Reilly_Resume.pdf` (the SE resume; the only resume in that folder) | Not yet: goes with the Jack note |
| Distyl | AI Strategist | `companies/Distyl/Emmet_Reilly_Resume.pdf` (Sierra SE resume, bullets reordered, skills led by Consultative Sales, Use Case Definition, Customer Success; build/build_resume_Distyl.py) | 2026-12-04 |
| Sierra | Product Marketing Manager | `archive/Emmet_Reilly_Resume_Sierra_PMM_sent-2026-12-02.pdf` | 2026-12-02 |
| ElevenLabs | PMM, Agents | `companies/ElevenLabs/Emmet_Reilly_Resume_ElevenLabs_PMMAgents.pdf` (with answers) and `_ResumeOnly.pdf` | 2026-12-02 |
| ElevenLabs | GTM Enablement | `companies/ElevenLabs/Emmet_Reilly_Resume_ElevenLabs_GTMEnablement.docx` | 2026-10 |
| OpenAI | Account Director, Startups / New Business | `companies/OpenAI/Emmet_Reilly_Resume_OpenAI.pdf` | 2026-11-30 |
| OpenAI | PMM, Advertising | `companies/OpenAI/Emmet_Reilly_Resume_OpenAI_PMMAdvertising.pdf` | 2026-11 |
| Hightouch | PMM, Competitive Intel | `companies/Hightouch/Emmet_Reilly_Resume_Hightouch_PMMCompetitiveIntel.pdf` | 2026-11 |
| Subject | PMM | `companies/Subject/Emmet_Reilly_Resume_Subject_PMM.pdf` | 2026-10 |
| Suno | GTM | `companies/Suno/Emmet_Reilly_Resume_GTM_Suno.pdf` | 2026-10 |
| Simile | Deployment Strategist | `companies/Simile/Emmet_Reilly_Resume_Simile_DeploymentStrategist.pdf` | 2026-10 |

Sent dates for the October and November files come from file dates; Notion has the exact ones.

## Rules
- New version of a master: copy the old one into `archive/` as `<name>_pre-<what changed>-<YYYY-MM-DD>`
  first, then edit the master.
- Nothing goes in the repo root. A resume for a company lives in `companies/<Company>/`.
- One resume per company folder, named `Emmet_Reilly_Resume.pdf`: the one to send. Variants live in
  `master/`, build scripts in `build/` (said 2026-12-03: "it gets too confusing").
- Rebuild: `cd resume/build && python3 build_resume_SE.py base_Sierra_PMM_sent-2026-12-02.docx ../master/Emmet_Reilly_Resume_SE.docx`
  (same for `_Sales` and `_SD` → `SalesDirector`), convert with `soffice --headless --convert-to pdf --outdir ../master`,
  then copy the SE PDF to `companies/Sierra/Emmet_Reilly_Resume.pdf`.
