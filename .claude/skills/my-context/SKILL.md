---
name: my-context
description: >
  The single source of truth for me as a candidate: target roles, comp, non-negotiables, my story,
  how I write and my form answers. Career facts, resume bullets by id, canonical numbers and the
  claims to keep tight are in docs/career-record.md; read that file with this one. Every other job-search skill
  READS this and never restates it. Invoke to check a fact before it goes in a draft or script, or
  when I say "update my context" / "my comp floor is now..." / "add this bullet".
metadata:
  needs: none
  runs-in: local cloud
  reads: docs/career-record.md
  writes: nothing; reference read by every workflow
---

# My context (v17, 2026-12-04)

Only what I have said or what is on my resume. `TODO` where I haven't said; ask when a workflow
needs it. Change facts here only; bump the version; add a changelog line.

## Target roles
- Titles, main (since 2026-12-03, after the Sierra call): Sales Director and Sales Engineer, and
  close kin (Solutions Engineer, Enterprise AE, Account Director) at AI-native companies, best
  where the buyer is brand, CX or marketing teams. Quota is fine.
- Titles, second: Product Marketing, Growth, GTM lead, Deployment / Adoption Strategist.
  (Alex George's 2026-10-28 read, "pure quota-carrying AE is not the target", is superseded.)
- Also in play since 2026-12-02: Sierra (Product Marketing Manager), OpenAI (Account Director,
  Startups | New Business) and Profound (intro to James, who runs GTM).
- Companies in play: ElevenLabs, Suno, Simile, Subject. Scout list: ElevenLabs, Suno, Simile,
  Subject, Udio, Runway, Pika, Hedra, Captions, Descript, Cartesia, Hume, Sesame, Anthropic.
- Location: Los Angeles. Remote fine. US + Europe hours OK.
- Level: Manager or Senior, or founding / first hire. Comp floor: $130,000 base. Equity stance:
  either cash or equity. San Francisco in person: for the right role. (Said 2026-11-14.) Target: TODO

## Non-negotiables
- TODO

## How I write (from ~60 of my sent emails, 2025-07 to 2026-11; scan 2026-11-10)
- Open: "Hi <Name>," (most), "Hi <Name>!" when warm, "Hey <Name>" with people I know.
- Close: "Best," then "Emmet". Never "Thanks,", "Regards" or "Cheers".
- Warm and short. Words I use: "Appreciate", "Looking forward", "excited". About one "!" per
  email; none reads cold. No emojis.
- Dates to people read "Thursday, October 30th", never YYYY-MM-DD (that is for notes only).
- Dashes are spaced hyphens " - ", not em dashes.
- 2026 emails are shorter and more direct than 2025. Follow 2026.
- Never write "Open to meeting this week" (or any "Open to ...?" ask) or "happy to". I don't use
  either phrase (said 2026-12-08). For a meeting ask, my wording is "Any chance you would be
  interested in meeting this week or next?"

## Outbound ask (my approved copy, 2026-12-04)
The message I send to a hiring manager, founder or exec at a company where I've applied. First sent
to Arjun Prakash (Distyl CEO) as LinkedIn InMail on 2026-12-04, with my resume attached. Start every
cold ask from this text. Change only the name, the subject's role and Cornell clause (drop it when
the person has no Cornell tie), and a proof clause if the role calls for a different account. Keep
it this short: I get better replies when it reads low-effort.

Subject: [Role] role you're hiring for: Cornell grad, built GTM at Kartel ai

```
Hi [Name],

This past year I built the GTM system from 0 to 1 at https://kartel.ai/, a seed-stage agentic marketing company.

I've been selling AI strategy into enterprise brands across 10 industries, including health, CPG and automotive, with accounts like Newell Brands and Prestige Consumer Healthcare. I drove over $1M in pipeline on a two-person, founder-led sales team.

Would you have 15 minutes next week to talk about my background and the role? If you're busy, could you point me to whoever is hiring?

I've attached my resume, and my site is emmetreilly.com.

Best,
Emmet
```
- Attach the resume sent with that application (companies/<Company>/).
- Over 300 characters: InMail or a message after they connect. For a connection note, cut to the
  first sentence of each paragraph plus the ask.
- Facts behind it: docs/career-record.md ([B1]/[B16] GTM from zero, two-person team, "$1M+ in
  pipeline", Newell [B3], Prestige key account, 10 industries [B14] from an unchecked file scan).

## Application form answers (the `apply` workflow fills forms from this; nothing else)
- Legal name: Emmet Reilly. Email: e@emmetreilly.com. Phone: 213-222-3707.
- Current location: Los Angeles, CA. Site: https://emmetreilly.com
- Work authorization: US citizen, authorized to work in the US. Sponsorship: no, now or later.
- Start date: ASAP. On a date field, use two weeks after the application date.
- In-office: yes to any US office 3 days a week. Looking mainly in LA and SF. Fully onsite
  (5 days) is fine in LA or SF; elsewhere only if hybrid 3 days.
- LinkedIn: https://www.linkedin.com/in/emmetreilly/
- Salary expectation: ask for their band. Text field: "Open; I can discuss once I know the
  range for the level." Leave optional number fields blank. If a number is required, ask me.
- EEO / self-ID (voluntary): Male; White (Not Hispanic or Latino); not a protected veteran;
  no disability.
- How did you hear about us: the company's careers page, unless a referral or recruiter applies.
- Favorite junk food (Sierra asked, 2026-12-02): the coffee almond Häagen-Dazs ice cream bar.
- Relocation: open to relocating to San Francisco (on the Sierra resume and form, 2026-12-02).
- "Are you able to work from our office?" when the office is in San Francisco: "not currently
  based there, open to relocation".
- AI notetaker consent (Metaview and similar): TODO, ask me.
- Languages I'm fluent in beyond English: TODO, ask me.
- Optional "anything else" box: I want to show, not tell. Lead with links to my work (see "Work
  links" in docs/career-record.md), then a short why-this-company paragraph, then location.
- Never auto-accept: arbitration agreements, certifications, attestations. I check those myself.

## My story
- One line: First GTM hire at Kartel AI. Built the pipeline, the CRM and the sales engine, and
  closed the company's first enterprise contracts. Before that, shipped Disney+ as a TPM.
- Why I'm looking (the only version I say): "Seed stage, I've done GTM solo for a year, we
  launched in September and signed four contracts since. I want a bigger team to push against."
  Never: fundraising, payroll, "the future is unclear", "a product that didn't exist".
- Differentiator: the flywheel. Website → demo videos → inbound → agents qualify, prep and
  follow up → I pitch. The site runs an ElevenLabs agent recruiters bring up unprompted.
- Gaps I own: no enablement title (I ran the function); enterprise revenue is recent and small
  (first contracts in 2026); selling-to-developers motion is new to me; no strong software
  engineering foundation (said 2026-12-04: "I dont have a strong software engineering foundation").
  I code with Claude Code, but roles that ask for an engineering background are a real gap.
- Why agents (said 2026-12-02, for Sierra): "I'm passionate about building agents for industries.
  I saw work trending in this direction by doing consultative sales and training teams to use AI
  and training a platform to have context about their brand and role."
- Why Sierra's business model (said 2026-12-02): "I LOVE this business model" and "I've wanted to
  work in a company that has this model". Sierra's own words (sierra.ai/blog/
  outcome-based-pricing-for-ai-agents, 2024-12-10): "Sierra gets paid only when we complete a task
  for you", with outcomes such as a resolved support conversation or a saved cancellation. My link
  to it: the Qualified Founders credit-based trial, where companies prove a use case before buying.
- Product marketing story (said 2026-12-02): I launched an entire platform. I defined the ICP and
  the strategic positioning of the strategy engine, built every single thing on the site, wrote
  the positioning copy, ad scripts and thought-leader posts, the Newell readout and the case
  studies, and built the decks. "I'm perfect for this role. We just have to sell it."
- Sales positioning (said 2026-12-03, for Sierra): "I'm both a sales engineer and an account
  executive because I've been having to play that role at a small company that's been selling into
  large Fortune 1000 brands." I've mainly driven pipeline and helped close, with founder-led sales,
  and I build the strategy presentations and use my engineering skills to position each deal. I like
  thinking about strategy and positioning, building the angle and the presentation with Claude Code,
  then pitching it. Headline (said 2026-12-03): "Full-stack GTM engineer and account executive". Resume
  sent for Sierra sales: companies/Sierra/Emmet_Reilly_Resume.pdf.
- Weakness I name: timing on usage-based pricing / "product-market fit is also the business
  model". Stop at the lesson.

## How I want resumes worked on (said 2026-12-02)
- Start from my own latest resume for that kind of role and edit it; don't rebuild from scratch.
- When I flag a line, fix it and show me the new line. Keep the point, tighten the words.
- Results and named companies over activity lists. No small numbers.
- Not too many bullets: five or six for Kartel. Order them by what the posting asks for first.
- Scan the posting for anything the resume doesn't back up, and ask me before assuming I haven't
  done it.

## Career facts: moved to `docs/career-record.md`
My roles, resume bullets by id ([B1]...), canonical numbers, "Claims to keep tight" and the open
conflicts now live in `docs/career-record.md`. Read that file whenever a workflow says to quote
my-context for a career fact, a number or a claim. This file keeps who I am as a candidate.

## People who'll vouch
- TODO

## Changelog
- v1: created, empty.
- v2 2026-11-05: filled from the GTM Enablement resume, the ElevenLabs scorecards and copy rules.
- v3 2026-11-10: application form answers (authorization, start date, in-office, LinkedIn,
  salary approach, EEO), from Emmet in chat.
- v4 2026-11-10: "How I write" from the email scan; Kartel title, one-line pitch and Disney
  title locked after the document scan found drift.
- v5 2026-11-14: level, comp floor, equity stance and San Francisco, from Emmet in chat.
- v6 2026-11-28: [B9] AI songs, 350K+ TikTok views, from Emmet in chat.
- v7 2026-11-28: [B2] I designed, wrote and coded all of kartel.ai, from Emmet in chat.
- v8 2026-11-28: [B2] LinkedIn launch posts and ads made with the CRO and Ben Kusin, from Emmet in chat.
- v9 2026-11-28: [B9] Suno and the track; [B2] LinkedIn ads drove Omnicom pipeline and the campaign numbers.
- v10 2026-11-28: [B10]-[B13] and site notes, read from emmetreilly.com.
- v11 2026-11-28: [B14] industry pitches across 10 industries, from Emmet's screenshot.
- v12 2026-11-28: pointer to docs/meeple/HOW-MEEPLE-IS-BUILT.md under [B12].
- v13 2026-11-28: career facts, canonical numbers and claims moved to docs/career-record.md.
- v14 2026-12-02: Sierra, OpenAI and Profound in play; relocation and office answers; junk food;
  "anything else" approach; why agents; product marketing story; how I want resumes worked on.
- v15 2026-12-03: target roles: Sales Director and Sales Engineer become the main track.
- v16 2026-12-04: gap added: no strong software engineering foundation, from Emmet in chat.
- v17 2026-12-04: "Outbound ask": the approved cold-ask copy (first sent to Arjun Prakash, Distyl).
- v18 2026-12-08: How I write: no "Open to ...?" asks and no "happy to", from Emmet in chat.
