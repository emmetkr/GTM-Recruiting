# Scoring

How a role is judged. Written after a first scored run on 2026-11-13 went wrong: it gave points
for words like "prototype", "automation" and "Claude", and so ranked GTM Engineer roles above
everything else. Every company writes "AI-native builder" into its postings now. Wording is not
fit.

## 1. The function gate (first, always)
Judge what the job is, not how it is written. `common.classify()` tags the title; confirm it
against the posting's duties.

| Tag | Meaning | Track |
|---|---|---|
| sales-side | sales director, sales engineer, solutions engineer or consultant, enterprise AE, account director (main track since 2026-12-03) | sales-side |
| outward | product marketing, growth, founding marketing, go-to-market lead: customers, story, launches | outward |
| gtm-eng | GTM or growth engineer | gtm-eng |
| deploy | deployment, adoption, delivery | shown only if I ask, or on the watch list |
| enablement | sales or product enablement | not shown (named gap), unless the posting says it is the first hire |
| internal, specialist, sales, other | operations, analytics, paid or SEO or events specialists, SDR, BDR, inside sales, head of sales, everything else | not shown |

Building is how I work, not what the job is. "Builder" wording may break a tie between two
roles that both passed. It may never lift a role past this gate or above a better-fitting one.

## 2. Two tracks, never ranked against each other
- **outward** is the main track. Three ElevenLabs interviewers independently said product
  marketing and growth.
- **gtm-eng** is a second guess I asked to look at on 2026-11-14. Split it on reading:
  - *founding* (keep): first or founding GTM engineer at a small company, builds the outbound
    engine, owns a pipeline or meetings number, works with the founder. This is my Kartel job
    (B1, B4) and sits on the revenue side.
  - *systems* (drop): revenue or marketing operations at a larger company, asks for years of
    operations, SQL, warehouse or Salesforce architecture. Behind the scenes, which is what I
    left Disney to get away from.
  Say which kind each one is, with the quote that shows it.

## 3. Hard limits (checked before any judgement)
From `BRIEF.md`: place, company size, exclusions, and level and pay once I have set them.
A role that fails one is not shown, however good it looks. Say how many were dropped and why.

## 4. The quote rule
Every requirement or duty cited must be verbatim from the posting (`boards.py quote`), and
paired with a `my-context` id or named as a gap. No quote, no claim. Never use the aggregator's
AI summaries as evidence: read the posting.

## 5. Exact and close
- **exact**: no stated must-have is missed.
- **close**: exactly one is missed, and it is named. This is how an adjacent role gets in.
- Two or more missed: not shown.
Years of experience are not a must-have. Count only gaps in what the work needs (skills, scale,
licences). See section 9.

## 6. What raises a role, in this order
1. The buyer is one I know (marketing, creative, media, brand, sales teams). Developers as the
   audience is a named gap, not a tiebreak.
2. The stage fits the brief (see BRIEF.md "Company").
3. First or founding hire in the function, or a team being built now.
4. A route in exists (step 5 of the run). A strong fit with no route is still shown, and says so.
5. Place: LA, then remote, then SF. No New York (2026-12-03).

## 7. What lowers or removes a role
- Posted more than 120 days ago: say so, it may be a ghost. Still on the board is not proof it
  is being filled.
- The same company has the leadership role above it open (for example Head of Marketing): the
  team is in flux. Say so.
- Company under about 15 people with no funding source found: fails "safe enough" until checked.

## 8. No numbers
No scores out of 10 or 100. Verdicts are exact or close, in order, with the reasons. If two
roles are hard to separate, say so and let me choose.

## 9. The years line (a tiebreaker, never the verdict; rewritten 2026-12-03)
I said: "why are you overindexing on years rather than qualifications?" Judge the work: what the
job does day to day, quoted, against what I have done (career-record ids). A years line never
makes a verdict no, never hides a role, and is mentioned once at most. The real gaps are skills
or scale I have not shown (for example "manage SDRs", "seven-figure deals", "security clearance").
How to read a years line, for the one mention:
- **Firm:** years in the exact title or function, stated as a requirement ("5+ years of product
  marketing experience"). I have about one year of that work. It is a real gap: name it.
- **Counts related work:** "in product marketing, product, growth, strategy, or another ..." or
  "in B2B software". My whole working life counts here (`my-context`: Disney 2021 to 2025,
  Kartel since 2025, Inserve 2016 to 2018). Say how many years I have by their own wording.
- **Softened by the posting itself:** "scope matters more than exact years", "less interested in
  checking boxes", "or equivalent", "grow into the rest". Quote the softening. Not a gap.
- Seven or more years: still judged on the work. Mention it once.
A years gap is where a person matters most: a cold application gets filtered on it, an
introduction does not. So when the only gap is years, section C of the skill is the next step.

## 10. A move (the format for anything written to recommendations/)
Company, team and role; link, place, pay, size, posted, confirmed open; found by; the guess it
tests; why it fits (quotes); the gap; the route; the ask; to find out.
