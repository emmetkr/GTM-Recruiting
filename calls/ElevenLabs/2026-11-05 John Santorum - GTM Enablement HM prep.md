# ElevenLabs — John Santorum (GTM Enablement) — hiring manager prep

**When:** Thu 2026-11-05, 1:30–2:00 PM PST (30 min). "Virtual 1."
**Where:** Google Meet https://meet.google.com/uxh-nwsk-qqh. Recorded + transcribed by their AI notetaker (opt-out exists; don't use it).
**Who:** John Santorum, GTM Enablement. Based near Arlington, VA per LinkedIn. The JD says this role reports to the Product & Technical Enablement Lead, so John is almost certainly your manager. Pronouns unconfirmed; don't guess.
**Role:** GTM Enablement – Product. Their first Product Enablement hire. Posting is now off the Ashby board (two sibling enablement reqs, Partner Program and Global Onboarding & Ops, went up 2026-10-23, so the 4-this-quarter build-out Tanner mentioned is real).
**Prior calls:** Alex George 2026-10-28 (68/B-), Tanner Skenderian 2026-10-29 (63/C+). Tanner's flags go to John; assume John opens there.
**What you promised in writing (10/30 email to Tanner):** "I will come prepared with a few tangible examples of how [the Kartel system] can be applied, leveraging ElevenLabs' existing stack." No artifact got built. The plan below covers that verbally plus one page you can share if asked.

---

## Win condition (30 minutes, one outcome)

John ends the call believing three things:
1. You have already run the enablement function, just without the title. The Kartel sales engine is the proof.
2. You know the product and the API well enough to teach senior sellers. You can say v4, Turbo, latency, pricing, and the Nov 2 changelog without notes.
3. You have a plan for launch-to-field that you could start on Monday, built on ElevenAgents.

And one thing you do NOT do: mention PMM, Growth, or "best fit role." You are here for this job. Full stop.

## Hard bar (Tanner's words, John's starting point)
> "The lack of formalized enablement experience, and the relatively recent and relatively smaller scale enterprise revenue exposure."
> "Would you feel like you could answer all the questions that come from these experienced sellers?"

What got you through: "Builder mindset, technically minded enough, industry expertise… John loves hiring people who love ElevenLabs, who understand the technology, who are Builders."

---

## The 30-minute plan

| Min | What | Your job |
|---|---|---|
| 0–2 | Hellos | One line on the website agent being built on their Agents product. Then shut up. |
| 2–5 | "Tell me about yourself" | 45 seconds. Script below. End on this role. |
| 5–12 | John's questions on the flags | Short answers (under 45s). Scripts below. |
| 12–18 | "What would you build" / how you think | The launch-to-field plan. Offer to share the one-pager. |
| 18–25 | Your discovery | Find John's top problem in the first question. Tie two stories to it. |
| 25–30 | Close | Ask the blocker question. Name the next step and date. |

Rule for every answer: situation in one sentence, what you did, the number, how it maps to this role. Stop. No "but yeah," no "hopefully that answers it."

---

## Scripts (rehearse out loud, time them)

**Tell me about yourself (45s).**
"I'm the first GTM hire at Kartel, a seed-stage AI marketing platform. For the past year I've run the whole motion solo: about 350 enterprise meetings, first contracts with Newell Brands, Prestige, and LA Tourism. Because I was alone, I had to build the enablement system instead of being enabled: a canonical sales repo every rep and agent works from, an objection library from those calls, demo videos, case studies, onboarding. Before Kartel I was a TPM at Disney Streaming embedded in media engineering, shipping the ad-insertion tech behind Disney+ Basic. So I've lived on both sides: translating what engineers built into what sellers say. That's this job."

**Why ElevenLabs (30s).**
"Three reasons. I use it: my site runs an ElevenAgents agent that recruiters keep asking me about. The launch velocity, a release roughly every week, means enablement is a real bottleneck, not a nice-to-have. And I come from media, so dubbing and localization is a category I already know the buyers and objections for."

**Formal enablement gap.**
"I haven't had the title. I've run the function for a year. Kartel Academy for customers, a canonical sales repo, an objection library built from 350 enterprise calls, and a system that scores every call against the playbook and preps the rep before the next one. Another GTM team is cloning it now. What I'd bring here is the pipeline that turns a PMM drop into something sellers can use within 48 hours of GA."

**Credibility with senior sellers.**
"I won't out-sell a ten-year enterprise AE and I won't pretend to. I'll be the person in the room who knows the model best: benchmarks, latency, the pricing delta from the last model, what breaks in a POC. I'll bring in the AEs who've already closed it to co-teach. And I've sat through procurement, legal, and security reviews at Prestige and Holley with no sales team behind me, so I know what the seller is walking into."

**Developer / API depth (this was the hole last time; have it cold).**
"Selling to CTOs is selling a decision about latency, cost, and control. With v4 the pitch is quality plus Turbo at about 100 ms median inference, 150 ms to first speech over WebSocket, at $0.04 per thousand characters versus $0.08 for full v4. The CTO's questions are concurrency limits, PVC on v4, which LLM sits behind the agent, and how we price per minute for agents versus per character for TTS. I'd train sellers to run the eval the CTO is going to run anyway: same script, our model next to Cartesia or OpenAI, time-to-first-speech measured with network removed, the way your own v4 post does it."

**Kartel exit (one sentence, then stop).**
"Seed stage, I've done GTM solo for a year, we launched in September and signed four contracts since. I want a bigger team to push against and a product that ships every week."
Never: fundraising, payroll, "product didn't exist," "future is unclear."

**What's the one thing you'd do every day?**
"Build the system that gets every seller certified on a new release within two weeks of GA, and measure it." One sentence. That's the answer.

---

## The build (what you promised Tanner). Say it in 90 seconds, share the page if asked.

**Launch-to-field for one release. Use Eleven v4 (shipped 2026-09-28) as the worked example.**

- **T-14 (alpha/beta):** I'm in the release channel. Draft the one-page technical brief: what changed vs v3 (90+ languages, 10k chars per request, audio tags, PVC support), Turbo latency numbers and how they're measured, price (unchanged tiers, $0.08 / $0.04), what to say when it fails.
- **T-7:** CTO objection map (latency, cost at scale, concurrency, data/BAA, LLM choice). Competitive one-liners against the names in your own benchmark: Cartesia Sonic 3.6, OpenAI GPT-4o mini TTS, Google Gemini TTS, Inworld. 20-minute live lab, not a deck: every seller generates the same script on v3 and v4 and hears the difference.
- **T-0 (GA):** Demo script, 3 minutes, built around one customer story per segment. Record the best AE running it. Push to the repo as the canonical version.
- **T+14:** Certification: the seller runs the demo and handles three objections against a practice agent. Scored. Metric: % of sellers certified within 14 days of GA.

**The practice agent (say it like this).** "Instead of a workshop, I'd build a practice buyer on ElevenAgents. It's an agent prompted to play a skeptical CTO at a contact-center company evaluating v4. The seller pitches it, and it pushes back the way a real CTO does: what happens to your latency at 500 concurrent calls, what do I pay at 50 million characters a month, why not just use OpenAI Realtime. When the call ends, the transcript gets scored against the certification rubric and the seller gets a coaching note. That gives me the metric for free: who's certified, and which objection the whole team fumbles. I've built both halves already. My website runs an ElevenAgents agent with a custom persona, and at Kartel every sales call goes through a scorer that writes the coaching note. This is those two put together, on your product."


**The per-account brief tool.** Account plus release in, tailored brief out: which of the new capabilities matter to this customer, the right proof point, the pricing scenario at their volume. That's Tanner's "tools that let them create the assets for a given customer." It's the Kartel sales engine pointed at launches instead of deals.

**Metrics I'd own (straight from the JD):** % certified within two weeks of GA, demo/pitch quality score, win rate vs named competitors.

---

## Enablement functions I ran at Kartel, mapped to this job

| Kartel | ElevenLabs version |
|---|---|
| Canonical sales repo (one source of truth, no deviation) | Per-release brief: what changed, benchmarks, pricing vs last model, what to say when it fails. PMM deck becomes this within 48 hours |
| Objection library from ~350 enterprise calls | CTO objection map per launch: latency, cost at scale, concurrency, LLM choice, data |
| Call scoring against the playbook, coaching note per call | Certification: demo plus three objections against the practice agent, scored. % certified within 14 days of GA |
| Pre-call prep agent (account in, plan out) | Per-account brief tool: account plus release in, tailored pitch and pricing scenario out |
| Kartel Academy, Newell onboarding (95% fewer fixes) | AE onboarding onto the product; the "learn" half of learn, practice, iterate |
| Demo videos, case studies for the Sept launch (~$1M inbound) | 3-minute demo script per release, best AE recorded as canonical |

Does not transfer, don't claim it: enabling senior AEs, a developer-first buyer, weekly release cadence. Those are what I'd be learning.
The thread: the engine turns raw calls into playbook. A launch is the same loop pointed at a release instead of a deal.

## Systems I built and the metric each one moved (resume numbers only; cite by bullet)

| System | What it does | Metric (verbatim from resume) | When to use |
|---|---|---|---|
| Sales engine [B1] | Multi-agent system with the CTO on HubSpot, Clay, lemlist, Tactiq, Claude Code. Creates and enriches leads, preps reps, scores every call against the playbook, updates deals, drafts follow-ups, briefs leadership weekly. | Sales ops from 25 hours a week to minutes, 99% CRM accuracy | The enablement proof. Lead with it on the formal-enablement-gap question. |
| Launch [B2] | Website, demo videos, onboarding, case studies, paid, email, LinkedIn for the Sept 2026 launch. | ~$1M inbound pipeline incl. Omnicom, Publicis, FanDuel | "What have you launched?" Say the pipeline line once, canonical form. |
| Newell workflow [B3] | Custom engineering workflow that closed a product-accuracy gap in the six-month pilot; trained the Outdoor division; weekly exec syncs. | 95% fewer fixes; opened Marmot and Newell Canada upsells | Launch-to-field in miniature: find the break, build the fix with eng, train the field. |
| Disney+ Basic [B5] | Engineering delivery for the ad tier, 100+ external ad partners; shipped the ad-insertion tech (Dec 2022). | No percentage. Don't invent one. | Scale and "translating what engineers built." |

Say it as: system in one sentence, the number, how it maps to this job. If John probes the 99%, have the one-line "what I compared, over what period" ready or drop the 99% and keep 25 hours to minutes. No dollar figures on live deals; the call is recorded.

## Product facts to have cold (official sources, checked 2026-11-05)

- **Eleven v4 + v4 Turbo:** launched 2026-09-28. Most emotive TTS yet; multi-speaker dialogue; audio tags like [laughs]; better IPA; accent adherence; IVC from 10 seconds. 90+ languages (v3 was 70+). 10,000 chars per request (v3 was 5,000).
- **Turbo latency:** ~100 ms median inference, ~150 ms median time to first speech over WebSocket with network removed, measured Sept 2026 against Cartesia Sonic 3.6, xAI TTS, Gemini 3.8 Flash-Lite TTS, GPT-4o mini TTS (those ranged 262–814 ms). #1 on Artificial Analysis Voice Arena; ~75% blind preference.
- **Pricing (API):** v4 $0.08 / 1k chars, Turbo $0.04, same tiers as v3. Agents Speech Engine $0.08/min. Realtime v1 Mini / Max $0.08 per connected minute plus LLM tokens. Scribe v2 $0.22/hr, Realtime STT $0.39/hr. Dubbing v2 $2.20/min. Plans: Free, Starter $6, Creator $22, Pro $99, Scale $299, Business $990, Enterpbutrise custom. Concurrency 4 → 40 across tiers, burst $0.16/min above it.
- **Changelog cadence (weekly drops):** Oct 19 Eleven Realtime (v1 mini / max) + Realtime Translation for enterprise + Guardrails GA. Oct 26 `clone_strength` for v4 voices, Business plans pay ~17% fewer credits on image/video. **Nov 2:** SFX v3, Eleven Realtime to every workspace, **PVC fine-tuning on v4**, default agent LLM now Gemini 3.5 Flash, GPT-5 and Claude Sonnet 4.5 deprecations. That is a new thing to enable roughly every 6 days, which matches what Tanner said.
- **Company:** ~1,000 people, >50% enterprise revenue (Alex). UMG multi-year deal (Sept 10). ElevenLabs Summit NYC 2026-11-11, so John's team is probably heads-down on it this week. Alex: Localization BU closing its first big streamer dubbing deal.
- **Their own prep agents:** Becky and Oscar on the invite. If you talked to one, say so in one line. It's using the product.

## Discovery questions for John (pick 4, ask the first one early)

1. "When v4 shipped on Sept 28, what did sellers actually get, and when? What would you have wanted it to look like?" (Finds the top problem fast.)
2. "What's the first launch this role would own end to end?"
3. "How do you define 'product certified' today, and who signs off?"
4. "How does the team split Agents, API, and Creative? Tanner said you spike on Agents. Where's the gap?"
5. "Which three sellers would you want me to win over in the first month?"
6. "What does success look like at 90 days, in a number?"
7. "What's the rest of the process after today?"

## Close (say this, then stop talking)
"Is there anything you've heard today that would stop you from moving me forward?" Handle it. Then: "What's the next step and when should I expect to hear?"

---

## Landmines (each one cost you points on the last two calls)

- **Role shopping.** Zero mentions of PMM, Growth, Sam's org, or "is this the right fit." If John asks what else you're looking at: "This is the role I want. I've thought hard about it since Tanner and I spoke."
- **Oversharing Kartel.** One sentence. See the exit script.
- **Rambling.** 45 seconds max. Land the plane. No "but yeah."
- **Self-undercuts.** No jokes at your own expense. Not "taking out their trash," not "25 pounds."
- **Carlos.** Gone from ElevenLabs. Don't name him. Alex George and Tanner are your only names inside.
- **"Working with engineers" ≠ "selling to developers."** If asked about developer motion, use the API script, not Disney.
- **The recording.** It's transcribed. Don't name live Kartel deals with dollar figures (Holley mid-procurement, etc.).

## Accuracy guardrails (keep claims tight; resume is the canonical source)

- **Meetings:** resume says ~350. You said 400+ on both calls. Say 350.
- **Pipeline:** one line only: "$2.5M sourced over the year, about $1M since the September launch, $200K signed." Don't mix three numbers.
- **Contracts:** "four since launch, plus Newell before that." Prestige's brands count as one customer.
- **Disney:** TPM embedded in Media Orchestration; first program management hire on BAMTech's media engineering team; shipped the ad-insertion tech behind Disney+ Basic. Not "roadmap owner," not "first PM after launch."
- **Horizon:** "largest independent media agency," their wording.
- **Spectrum / Gap / SharkNinja:** only if they were real engagements; otherwise don't.
- **$5.5M seed** is on the resume; fine to say, but don't volunteer fundraising talk beyond that.

## Logistics (now → 1:30)

- [ ] Read this once, then rehearse the five scripts out loud with a timer. Twice each.
- [ ] 10 minutes on elevenlabs.io/docs/changelog and the v4 post so the numbers are yours, not mine.
- [ ] Optional, 15 min: talk to Becky or Oscar (links in the Ashby confirmation) so you can say you did.
- [ ] Have this file open on a second screen; have the "build" section ready to share if asked "show me."
- [ ] Join at 1:28. Camera, mic, quiet room, light in front of you.
- [ ] After: drop the Tactiq transcript here and I'll score it, add the Calls row, and draft the thank-you.
