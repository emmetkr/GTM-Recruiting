# Simile, Deployment Strategist: application answers

Posting: https://jobs.ashbyhq.com/simile/fa0a6f45-21af-43aa-96d0-6bcc4ece750e
Resume: companies/Simile/Emmet_Reilly_Resume.pdf (built 2026-12-08)
Note: Simile has a 90-day reapplication wait; first application 2026-10-18.

## What is a simulation use case you are excited about that would be highly impactful for a Fortune 500 company?

Draft 4, 2026-12-08 (Emmet: "give the actual technical explanation"). Sources: kartel.ai/data
("what they search, which sites and apps they use, what they watch and what they buy online"; "30M
consented consumers"); Simile's confidence and evals posts (population, situation and valid actions in,
distribution out; total variation distance; confidence grade; held-out evaluation). See
companies/Simile/reports/How AI digital twins work.md. Weighting step is my proposal; Simile has not
published how it weights agents.

Pairing behavioral panel data with simulation, for a Fortune 500 consumer brand. At Kartel I brought to market a strategy platform built on the consented behavioral data of 30 million consumers: what people search, watch and buy online, indexed against the average American. That data records what buyers already did. It can't show how they would react to a product or price that doesn't exist yet.

First, I'd pull the brand's real buyers from the panel and use their behavior to define the simulated population and its segment weights. Then I'd give the model the decision in plain language (the audience, the situation and the valid actions, such as three flavor and price combinations) and get back a predicted share for each option, cut by segment. Before anyone acts on the result, I'd backtest: take a past launch the panel already measured, simulate it blind, and score the gap against what buyers actually did with total variation distance. The confidence grade then decides which calls go straight to a decision and which go to a live test. After launch, the panel measures the real outcome, and that becomes the next eval case, so the model is checked against this brand's own buyers every cycle.

### Alternative answer, 2026-12-08: simulated B2B buyers
Use instead of draft 4 if Emmet prefers a B2B angle. Sources: career record (objection library, call
scoring as enablement proof); Bain 2026-05-04 (simulated CIO personas for sales practice); research
report sections on agreeable answers and evals. Idea prompted by James Underhill (Profound) on Stacked
GTM, 2026-06-30. Kartel's scorer is Kartel IP: mention it, never show or reuse it.

Simulated B2B buyers, built from a Fortune 500 software company's own sales calls. Large sales teams record every call and log what happened next in the CRM, yet reps still learn the hard objections live, on real customers. At Kartel I built the objection library and call scoring for our sales team, so I've seen how much of that knowledge sits unused in recordings.

I'd group past calls by deal stage and buyer type, then build a simulated buyer for each group from the transcripts and the objections those buyers raised. Reps and enablement teams could test openers and playbooks before trying them on accounts: which renewal pitch works on a security-minded IT lead, for example.

The company already holds the answer key. Each new call, and the deal stage that follows, becomes an eval case, so the team can see which simulated buyers behave like real ones and retire the rest. Simulated buyers tend to agree too easily, so each one has to be grounded in objections customers actually raised.

### Draft 3 (superseded 2026-12-08): behavioral data plus simulation, non-technical

Draft 3, 2026-12-08 (Emmet: write about the dataset I've been bringing to brands). Sources: resume
("Brought Kartel's strategy platform to market"); kartel.ai home page, read 2026-12-08 ("proprietary
behavioral data of 30 million Americans", "30 million consented Americans", "Find your
highest-converting audiences, make data-informed creative", results "indexed against the average
American", "who your audience is and what else they buy, watch and listen to"). Not called digital
twins: the site describes consented clickstream data. Crosswalk not named (vendor information).
"30 million consumers", not "Americans" (2026-12-08): US count unconfirmed; see docs/career-record.md.

Pairing behavioral data with simulation, for a Fortune 500 consumer brand. At Kartel I brought to market a strategy platform built on the consented behavioral data of 30 million consumers: what people buy, watch and follow, indexed against the average American. Brands use it to find their highest-converting audiences and make creative built on the data.

The data shows what customers already did. Simulation can show what they would do with something new. I'd want a brand to define its real buyers from that data, simulate how those buyers respond to a new product, price or campaign before launch, and then measure the launch against the same data. Every launch then tests the simulation, so the team learns where the model is accurate enough to trust before the next big decision.

### Draft 2 (superseded 2026-12-08): creative testing, Newell proof

Draft 2, 2026-12-08. Sources: career record [B3] (Newell readout: 1,180 finished assets, 4.3x monthly
output; Contigo, Bubba, Coleman Bev). Campaign testing is a use case Simile lists on simile.ai.

Testing creative before the media spend for a Fortune 500 consumer brand. At Kartel I ran Newell Brands' six-month pilot, where the team produced 1,180 finished assets for Contigo, Bubba and Coleman. Once a brand can make 4.3x more assets a month, the hard decision becomes which ones to run.

I'd want to simulate the brand's real buyers, like parents picking a school water bottle or campers choosing a cooler, and run every concept past those buyers before any money goes into media. The team could cut weak ideas in an afternoon, put only the strongest into a live test, and compare the simulation's picks with real results to see how much weight the model deserves.

### Draft 1 (rejected by Emmet 2026-12-08): Disney+ Basic pricing and packaging

Pricing and packaging for a subscription business. At Disney Streaming I shipped the ad insertion technology behind Disney+ Basic, the ad-supported tier that launched in December 2022. The business questions behind it were the price gap between the tiers, the number of ad minutes an hour, and how each kind of subscriber would respond. Those decisions reach millions of subscribers at once and are hard to reverse.

I'd want a simulation of the subscriber base to run each version before launch: how many people downgrade or cancel, and what that does to subscription and ad revenue together. It should also show how a family on the Disney Bundle reacts compared with a sports fan who came for ESPN+. Then I'd rerun the same model before every price change after that and check its predictions against what subscribers actually did, so the team can see how far to trust the model.

## Interview talking points (2026-12-08; no Simile interview booked yet, so no calls/ prep file)

1. Lead use case: creative and offer ranking for a consumer brand, checked against a behavioral panel.
   Rankings are where simulation is strongest; each launch becomes an eval case. Proof: Newell pilot
   (4.3x monthly output, so choosing became the bottleneck) and the Kartel panel data.
2. Expansion idea: simulated B2B buyers built from a company's own Gong calls, with CRM stage changes as
   the answer key. Bain already built CIO personas for sales practice; Evidenza sells B2B synthetic buyers.
   Say what would need validating first: Simile's public data is consumer, and simulated buyers agree too
   easily. Proof: objection library and call scoring at Kartel (do not show Kartel's code).
3. Ask them: how they weight agents to a population, whether a customer can pin a model version, and
   where market-level (multi-agent) simulation stands. Source: reports/How AI digital twins work.md.
4. Numbers: TVD under 0.16 is Simile's decision bar; High confidence clears it 95% of the time, Low 38%;
   85% is the 2024 paper's v1 normalized GSS score (v4 reports raw 69.4% interview vs 79.5% retest).
