# How AI twins predict human choices

Private to Emmet. Written 2026-12-08 from the research notes in `companies/Simile/research_notes/How AI digital twins work/`.

An AI simulation of human behavior is a large language model (LLM: software trained on huge amounts of text to predict the next word) that has been taught to answer the way a specific group of real people would answer. You describe an audience, a situation and the allowed answers in plain English, and the model returns a predicted share for each answer, which the vendor checks against what real people said or did. Simile's version, per its own posts, is an open-weight model that Simile trained further on four kinds of human evidence (interviews, surveys, behavioral records such as transactions, and experiments); it returns a distribution over actions, and a second model grades how far off that distribution is likely to be ([Simile, confidence](https://www.simile.com/blog/confidence?source=homepage)). No single "percent accurate" number exists for these systems: Simile's working bar is a total variation distance under 0.16, and its confidence model ranks a good result above a bad one roughly three times in four (AUROC 0.74). The research says these models get direction, rankings and go/no-go decisions right more often than they get magnitudes, subgroups, extreme answers, prices and brand-new categories right. The credible users (CVS, Gallup, Itaú, Bain) use simulation to screen ideas and decide what goes to human research. Sellers fall into four camps: pure plays (Simile at a $2B valuation, Aaru), smaller specialists, research incumbents adding synthetic respondents to their panels (Qualtrics, Kantar, NIQ, Toluna, YouGov), and behavioral-panel owners selling "data twins" built from observed behavior, the same kind of data Kartel's platform used.

## One run, end to end, in plain language

A run starts with a question a business would normally take to a survey panel or a focus group, such as which of three drink flavors to launch, or what happens to retention if a car-insurance premium rises $40 a month ([Simile, evals](https://www.simile.com/blog/evals)). The customer sets who should answer: the audience, with screening rules ("bought a sparkling drink in the past three months") and segment quotas (half weekly buyers, half occasional buyers). The customer also sets what the audience sees, which should be the same concept images, prices and wording a human respondent would see. Simile's model takes "a prompt in natural language that describes the population, situation, and set of valid actions, and it returns a distribution over the actions that the population will take" ([Simile, confidence](https://www.simile.com/blog/confidence?source=homepage)). A distribution here is the predicted share choosing each option.

Simile's public worked example: Floridians who order food delivery, 2026-08, asked "When you check out, will you leave a tip for your driver?" The model said 93.4% yes and 6.6% no. A data provider that aggregates food-delivery app events showed 87.3% yes and 12.7% no. The gap, measured as total variation distance, was 0.0615, well inside Simile's 0.16 decision bar, and the confidence model had predicted an error of 0.054 ([Simile, confidence](https://www.simile.com/blog/confidence?source=homepage)).

Two jobs happen before any customer query. The first is training. The vendor collects evidence about real people and fine-tunes a model on it (fine-tuning means taking a model that was already trained on general text and training it further on a narrower dataset, which changes its internal settings, called weights). The second is validation. The vendor sets aside cases the model never trained on (a holdout), runs them, and measures the gap between predicted and real answers. Simile then trains a second model on those measured gaps so every new result carries a predicted-accuracy label of High, Moderately High, Medium or Low ([Simile, confidence](https://www.simile.com/blog/confidence?source=homepage); [Simile homepage](https://www.simile.com/)).

The result a buyer sees looks like a survey readout: share per option, cuts by segment, and a confidence label. Simile's homepage cards read like "Citrus, slim can, $3.49 47% / Berry, bottle, $3.99 31% / Original, multipack, $4.49 22%," each tagged "High confidence" or lower ([Simile homepage](https://www.simile.com/)).

## Data twins record what people did; generative twins predict new choices

The word "twin" covers two different products, and Emmet's Kartel background sits on the first.

A data twin is a record of observed behavior. Crosswalk defines its twin as "a working copy of a real person's behavior," built "from what they watch, search, buy, and pay for, not from what they tell a survey," with one twin per US panelist ([Crosswalk, Digital Twins IQ](https://www.crosswalknyc.com/digital-twins.html)). Numerator's receipt panel (2B+ shopping trips) and NIQ's purchase panels are the same kind of asset ([Numerator](https://www.numerator.com/omnipanels/); [NIQ, 2025-04-15](https://nielseniq.com/global/en/news-center/2025/niq-unveils-bases-ai-screener-helping-cpg-brands-thrive-in-the-age-of-hyper-innovation)). Its strength is ground truth about the past. Its limit, in Michael Bernstein's words: "Behavioral logs capture action at enormous scale, but stay mostly silent on motive" ([Simile, What-If Machine](https://www.simile.com/blog/what-if-machine)).

A generative twin is a model that predicts how a person or population would respond to a situation nobody has observed yet: a new price, a new message, a product that does not exist. Simile, Aaru and the Stanford "1,000 people" agents are generative twins. Their strength is answering "what if." Their limit is that nothing guarantees the answer is right, which is why validation is the core of the business.

The two fit together in two ways, and Simile uses both. Behavioral data is training input: Simile trains on "transactions from grocery stores and delivery apps that show us what people do," and uses interviews and surveys to learn why people act as they do ([Simile, confidence](https://www.simile.com/blog/confidence?source=homepage)). Behavioral data is also the answer key: the DoorDash tipping test above scored the simulation against food-delivery event data. Bernstein puts the principle this way: "Behavior gives us a way to test what people say against what they actually do" ([Simile, What-If Machine](https://www.simile.com/blog/what-if-machine)). Behavioral panels projected to census counts can also tie a simulated segment to a real number of people (inference).

The products blur at the edges. Crosswalk sorts an audience into at least 12 behavioral archetypes, gives each a named representative who "answers in two or three sentences, based on what their group did before" with a 1-to-5 confidence score, and weights each answer by how many real people that archetype represents ([Crosswalk methodology](https://www.crosswalknyc.com/digital-twins-methodology.html)). Answers in a persona's own words suggest a language model sits on top of the behavioral clusters, though Crosswalk does not name one (inference). Kantar describes the reverse move, using years of panel data "to fine-tune AI models that then allow us to 'extend' beyond previous survey questions into new categories" ([Kantar, 2024-08-08](https://www.kantar.com/inspiration/ai/synthetic-data-the-real-deal)).

## Four kinds of evidence go into Simile's model

Simile names four inputs and says each one constrains the others ([Simile, evals](https://www.simile.com/blog/evals); [Simile, What-If Machine](https://www.simile.com/blog/what-if-machine)).

| Input | What it tells the model | What it misses | Simile's source, as stated |
|---|---|---|---|
| Open-ended interviews | Beliefs, circumstances, life history; Park calls this "very long-tail information about people" | Hard to compare at scale | Simile's own AI interviewer, trained to get "the maximum amount of visibility about this person" in the least time ([Sequoia podcast, 2026-12-04](https://sequoiacap.com/podcast/simulating-humans-at-scale-similes-joon-sung-park)) |
| Surveys | Structured, comparable stated preferences | Limited to the questions someone thought to ask | Surveys on Simile's in-house platform |
| Behavioral records | What people did: "transactions, app usage, clickstreams, mobility" | Motive | "Transactions from grocery stores and delivery apps"; partners unnamed |
| Experiments | Causal evidence: what changes when one thing changes | Lab conditions can be unrepresentative | Park describes "a huge repo of RCTs... around pricing studies" |

An RCT (randomized controlled trial) splits people at random into groups that see different versions of something, so any difference in outcome comes from the change. Park calls causal data "perhaps the most important... the whys of people," and a secondary source says Simile weights training toward RCTs because customers ask which actions change an outcome ([Latent Space, 2026-08-21](https://www.latent.space/p/simile); [Sourcery, 2026-10-26](https://www.sourcery.vc/p/breaking-stanford-phd-built-2b-simulation)).

The idea that ties these together is the say-do gap: "What people say and what they do come apart in specific, patterned, learnable ways." The example is a person who says sustainability matters most and "consistently choose[s] the cheaper option at checkout" ([Simile, What-If Machine](https://www.simile.com/blog/what-if-machine)). Park's argument for collecting data is that web-trained LLMs learned "self-exposed attitudinal data with some behavior data... sprinkled around," and little of what people do in real life ([Latent Space](https://www.latent.space/p/simile)).

Customers can add their own data. Simile's site says "Loyalty data, balance histories, telemetry: your data, opt-in and customer-governed, trains your custom model" ([Simile homepage](https://www.simile.com/)). Park says Simile collects "tens of thousands people's data" weekly and has "panel partnerships that gets us to tens of millions of people globally"; another interview puts it at "over 40 million real people" ([Latent Space](https://www.latent.space/p/simile); [Sourcery](https://www.sourcery.vc/p/breaking-stanford-phd-built-2b-simulation)). Simile has not published its data mix, its volumes, how it links different records about the same person, or the names of its behavioral data partners ([Anicca, 2026-10-19](https://aniccaai.com/blog/manager-simile-en)).

## The model moved from prompted personas to trained weights

Three generations of method are in circulation, and a buyer who has only tried the first tends to judge every vendor by that experience (inference).

| Approach | How it works | Best-known result | Main weakness |
|---|---|---|---|
| Persona prompting, or "silicon sampling" (2023) | Give a general LLM a short demographic backstory and ask it to answer as that person | GPT-3 matched US vote choice by group, correlation 0.90 to 0.94 ([Argyle et al., Political Analysis](https://www.cambridge.org/core/journals/political-analysis/article/out-of-one-many-using-language-models-to-simulate-human-samples/035D7C8A55B237942FB6DBAD7CAA4E49)) | Flattens variety, caricatures groups; a plain regression on the same variables did as well ([Sleegers, 2026-11-21](https://www.willemsleegers.com/blog/47-silicon-sampling-baseline)) |
| Interview-grounded agents (2024) | Put a real person's two-hour interview transcript into the prompt, plus notes written by the LLM in the voice of four experts | Park et al., 1,052 people: 85% normalized accuracy on survey answers in the first version (v1), meaning the agents matched people's answers 85% as well as people matched their own answers two weeks later | Matched demographic guessing on money games; too rational |
| Fine-tuned behavior models (2025 onward) | Train the model's weights on millions of real human choices | Socrates: 26% closer to human answer distributions than its base model on unseen studies ([ACL Anthology](https://aclanthology.org/2025.emnlp-main.1530.pdf)) | Weaker on new domains than on new conditions inside a known one |

The Stanford lineage matters because Simile's founders wrote the papers. The 2023 "Smallville" paper by Joon Sung Park, Michael Bernstein, Percy Liang and others put 25 characters in a simulated town, each with a memory stream (a running log of experiences in plain text), a reflection step that writes higher-level conclusions back into memory, and a planning step ([Park et al., UIST 2023](https://dl.acm.org/doi/fullHtml/10.1145/3586183.3606763)). It was judged on believability by human raters, never on accuracy against real outcomes. The 2024 study swapped invented characters for 1,052 real Americans, sampled to be representative, each interviewed for two hours by an AI interviewer; "the full transcript was injected into the model prompt, which instructed the model to imitate the relevant individual" ([Stanford HAI](https://hai.stanford.edu/policy/simulating-human-behavior-with-ai-agents)). That move from "believable" to "accurate about a specific real person" is what made the work commercial (inference).

Simile's production model is a different object from the 2024 agents. A diagram in its confidence post labels the simulation model "Simile fine-tune of Qwen3.5-27B," an open-weight model, meaning one whose weights are published so others can train it further ([Simile, confidence](https://www.simile.com/blog/confidence?source=homepage)). Park says Simile always trains two models, "the population-level model" and "the individual-level model," and that training is needed when the model "has to learn new social physics." He reports "the early glimpse of scaling law in simulations," meaning more human data and compute give predictable gains ([Latent Space](https://www.latent.space/p/simile)). Simile has published no peer-reviewed paper on the commercial model, its training volume, or whether interviews enter as prompt context, training examples or both.

Two outside projects show the fine-tuning approach at scale. Centaur (Nature, 2025) trained Llama 3.1 70B on 10.7 million choices from 160 psychology experiments and beat purpose-built cognitive models in almost every experiment; a critic noted it recalled up to 256 digits in a memory test where humans manage roughly seven ([Nature](https://www.nature.com/articles/s41586-025-09215-4); [Science](https://www.science.org/content/article/researchers-claim-their-ai-model-simulates-human-mind-others-are-skeptical)). Socrates, co-authored by Park and Bernstein, trained on 2.9 million responses from 400,491 people in 210 social-science experiments ([ACL Anthology](https://aclanthology.org/2025.emnlp-main.1530.pdf)).

Classic research methods still sit underneath. Conjoint analysis shows people bundles of product features and prices, then works out how much each feature is worth from the choices they make ([Rao, Wiley](https://onlinelibrary.wiley.com/doi/full/10.1002/9781444316568.wiem02019)). Agent-based models simulate many simple rule-following agents to see what patterns emerge, and Park names Thomas Schelling and agent-based modeling as Simile's lineage ([Latent Space](https://www.latent.space/p/simile)). LLM twins differ by accepting open-ended scenarios in plain language, which helps with products no prior data covers and also removes any built-in guarantee of correctness (inference from the notes).

## How the answer is collected changes the answer

Three steps inside a run shape the result, and the way the answer is elicited can move accuracy as much as the choice of model (inference from the studies below).

Weighting comes first. Survey researchers adjust each respondent's weight until the sample matches population totals on chosen traits such as age, gender and education; the common method is raking, also called iterative proportional fitting (IPF) ([Pew, 2018](https://www.pewresearch.org/methods/2018/01/26/how-different-weighting-methods-work)). Pew built one twin per real panelist so it could weight the synthetic sample the same way as the human one ([Pew methodology, 2026-09-30](https://www.pewresearch.org/data-labs/2026/09/30/methodology-silicon-samples/)). Weighting fixes who is in the sample. It does not fix a model that answers wrongly: one study found post-stratifying synthetic data "leaves distributional error unchanged" ([Gordon et al., SSRN 2026](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7306183)).

Elicitation, meaning how you ask the model for its answer, is the second step. Asking an LLM for a 1-to-5 rating produces a pile-up on 3 and a distribution similarity score of only 0.26; letting it answer in free text and mapping that text to the scale raised the score to 0.88 on 57 Colgate-Palmolive surveys ([Maier et al., arXiv 2510.08338](https://arxiv.org/html/2510.08338v2)). Asking each persona for a probability over answers, instead of one forced pick, improved distribution accuracy 35% to 48% ([Gordon et al.](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7306183)). Raising the model's randomness setting (temperature) did little in two audits ([arXiv 2608.14606](https://arxiv.org/html/2608.14606v2); [AACL 2026](https://aclanthology.org/2026.aacl-long.144.pdf)). Simile does not describe its elicitation method publicly, which makes a good interview question.

Reading the output is the third step, and Simile's own fictional beverage example shows why segment cuts matter. The simulation picked the same winner as humans, Citrus & Sea Salt at 47% against 45%. Underneath, it ran 2 points low for frequent buyers and 6 points high for occasional buyers; "Those errors partially cancel out." It put the gap between segments at 32 points against 40 for humans, so it "gets the direction right while understating the size of the difference by eight points" ([Simile, evals](https://www.simile.com/blog/evals)).

Some studies need more than one question at a time. MaxDiff (maximum difference scaling) shows people sets of options and asks for the most and least important in each, forcing trade-offs; CVS ran one on its simulated patients and found trust in the pharmacy and confidence in correct handling ranked above convenience ([CVS x Simile whitepaper](https://www.cvshealth.com/content/dam/enterprise/cvs-enterprise/pdfs/2026/CVS_WhitepaperCVSxSimile.pdf)). Simulations over time and between many agents are the least proven layer. CVS's playbook sequences the work as "Start with individuals, prove fidelity, add time, then interaction, and only then the environment," and tests the later stages by retrodiction: replaying past changes to see whether the simulator reproduces what happened ([CVS whitepaper](https://www.cvshealth.com/content/dam/enterprise/cvs-enterprise/pdfs/2026/CVS_WhitepaperCVSxSimile.pdf)).

## Accuracy is a family of measures, each answering a different question

| Measure | Plain meaning | Where Emmet will see this |
|---|---|---|
| Test-retest consistency | How often a person gives the same answer when asked again later | Park: people matched their own GSS answers 81.25% of the time after two weeks (v1) |
| Normalized accuracy | Twin's accuracy divided by the person's own test-retest consistency | Park v1: 68.85% / 81.25% = 0.85 |
| Total variation distance (TVD) | Add up the absolute gap on every answer option and halve the sum; 0 means identical bar charts, 1 means no overlap | Simile's headline metric and its 0.16 bar |
| Mean absolute error (MAE) in points | Average percentage-point miss per option | Pew's 12.4-point average error |
| Kolmogorov-Smirnov (KS) similarity, Earth Mover's Distance (EMD) | Distribution distances for rating scales; EMD respects the order of options | Academic papers on Likert ratings |
| Correlation (Pearson r, Spearman) | Whether predicted and real numbers rise and fall together; 1 is perfect | Hewitt r = 0.85; Aaru's 0.90 Spearman with EY |
| Decision agreement, pass rate | Would the simulated and human results lead to the same business call? | Simile's pass criteria; Bain's "about 90% of key outcomes" |
| AUROC | Chance a scoring model ranks a good case above a bad one; 0.5 is a coin flip, 1 is perfect | Simile's confidence model at 0.74 |

The GSS (General Social Survey) is a long-running US survey of attitudes and was Park's main benchmark.

TVD needs care. Simile's arithmetic for the tipping case is |0.934 - 0.873| + |0.066 - 0.127| = 0.123, halved to 0.0615 ([Simile, confidence](https://www.simile.com/blog/confidence?source=homepage)). TVD and Pew's MAE are not interchangeable: on a human 50/30/20 split against an AI 70/25/5 split, MAE is 13.3 points and TVD is 0.20 (TVD calculated from Pew's example; [Pew](https://www.pewresearch.org/data-labs/2026/09/30/can-ai-stand-in-for-human-survey-takers-not-really/)). Simile also warns that "when two concepts are closely matched, a simulation can have a small overall error and still identify a different winner," so its pass criteria add task checks such as picking the leading option or reproducing Net Promoter Score ([Simile, evals](https://www.simile.com/blog/evals)). Net Promoter Score (NPS) is the share of customers who would recommend a brand minus the share who would not.

Staff judgment set the 0.16 bar. Simile staff rated whether pairs of distributions would lead to the same conclusion; the TVD cutoff that best matched their judgments (F1 0.856, where F1 scores how well a cutoff catches true cases without false alarms) was 0.16. That rested on ~2,750 ratings from 14 raters with a Fleiss's kappa of 0.75 (an agreement score where 1 is perfect and 0 is chance), and Simile expects the bar to change "with more ratings (particularly from external raters)" ([Simile, confidence](https://www.simile.com/blog/confidence?source=homepage)). Park has said TVD below 0.15 is "quite strong evidence for making decisions" ([Sequoia podcast](https://sequoiacap.com/podcast/simulating-humans-at-scale-similes-joon-sung-park)).

### Holdouts keep the test honest

The core threat is leakage, also called contamination: the model has already seen the answer, so measured accuracy is inflated. Simile's first evaluation principle is "Keep evaluation examples and near-duplicates out of training," including concept images and human responses, screening near-copies by similar wording or shared images ([Simile, evals](https://www.simile.com/blog/evals)). Its confidence model is tested by five-fold cross-validation, which splits the data into five slices, trains on four and tests on the fifth; "a question's text and its entire experimental sample always land in the same fold," so the model is never tested on a near-copy of its training material ([Simile, confidence](https://www.simile.com/blog/confidence?source=homepage)). For behavior, Simile recreates past cases "using only information available at the time," then compares against what happened, which is a backtest.

Critics push harder. A 2026 PNAS opinion calls LLM replications of textbook findings "data leakage, not genuine behavioral simulation" ([PNAS](https://www.pnas.org/doi/full/10.1073/pnas.2611363123)). In one benchmark, a model showed Asch conformity 0% of the time when the task was disguised and 83.3% when the experiment was named ([PsyAgentBench](https://arxiv.org/pdf/2609.22090)). Simile's holdouts address leakage from its own training data; leakage from the base model's original pretraining is a separate question its posts do not address (inference). Simile's own data, collected by Simile and never posted online, may give it an edge on leakage; Emmet should raise that as a question to Simile and keep it out of his pitch (inference).

### The confidence model grades every result

TVD needs the real answer, which does not exist when a customer runs a new question. Simile's fix is "a model to predict the error of a given simulation... We call the model that predicts error a 'confidence model'" ([Simile, confidence](https://www.simile.com/blog/confidence?source=homepage)). Simile tested this on ~8,600 held-out questions "roughly representative of our production queries." Simple features of the output (number of options, how spread out the answers are) scored AUROC 0.566. A general text embedding of the question scored 0.686. Further fine-tuning of Simile's own simulation model to predict its own error scored 0.736, with a correlation of 0.565 between predicted and actual error. "When we rate something 'High', it is 95% likely to meet the 0.16 TVD decision-quality threshold, compared to 'Low', which is only 38% likely."

Read plainly, the score is good triage: a High result still misses the bar 5% of the time and a Low result still passes 38% of the time (inference from the stated figures). An outside reviewer makes the same point: "A model that predicts its own likely error is useful, but it is not the same thing as an independent guarantee" ([DesignWhine, 2026-10-28](https://www.designwhine.com/synthetic-user-research-accuracy-ai-respondents/)).

Three Simile counts float around and measure different things: "more than 10,000 scenarios" in the evaluation suite ([Simile, evals, 2026-10-27](https://www.simile.com/blog/evals)), ~8,600 held-out questions in the confidence benchmark (2026-08-25), and "over 24,000+ example evaluations" run weekly on the homepage, which read 7,000+ in mid-2026 ([Simile homepage](https://www.simile.com/); [MLQ.ai, 2026-07-31](https://mlq.ai/news/simile-raises-more-than-200-million-at-a-2-billion-post-money-valuation)).

### Outside evidence is split by method

Grounded and fine-tuned approaches do well on rankings, direction and decisions. Bain built twins from a consumer tech company's historical respondent data, excluded the target study, and "replicated about 90% of key outcomes" of a prior conjoint, including launch-or-retain decisions (Gemini 3.0, n=1,500) ([Bain, 2026-05-04](https://www.bain.com/insights/synthetic-customers-earn-their-stripes)). BCG reports 92% accuracy in a fine-tuned beverage conjoint ([BCG, 2026-05-29](https://www.bcg.com/publications/2026/want-consumer-insights-faster-ai-can-help?)). Across 70 preregistered US survey experiments, GPT-4's predicted effects correlated r = 0.85 with real effects, matching pooled human forecasters, but they ran "roughly twice as large as the actual effect sizes," and for small effects the correlation fell to 0.25 ([Hewitt, Ashokkumar et al., Nature 2026](https://www.nature.com/articles/s41586-026-10742-x)). An effect size is how much a change moves the outcome.

General-purpose models prompted as personas do poorly on live public opinion. Pew built twins of its panelists on Claude Opus 4.6 and found an average error of 12.4 points across nearly 300 questions, over 15 points on ~28% of them, and concluded that "AI models are not an adequate replacement for traditional polling on topics of broad public importance" ([Pew, 2026-09-30](https://www.pewresearch.org/data-labs/2026/09/30/can-ai-stand-in-for-human-survey-takers-not-really/)). "Digital Twins are Funhouse Mirrors" tested twins on 19 new preregistered studies and found detailed personas scored 0.748 against 0.746 for demographics alone, a difference that was not statistically significant ([Science Advances](https://www.science.org/doi/full/10.1126/sciadv.aeh8260)).

Gallup is running the closest thing to an independent check on Simile. Since fall 2025, ~1,000 Gallup Panel members gave in-depth interviews used to build agents; early results for general-population estimates "particularly those closely aligned with the topics covered in the original interviews" were close enough "to warrant continued exploration." Gallup plans to test how accuracy falls as questions drift from interview topics and as time passes ([Gallup, 2026-05-11](https://news.gallup.com/opinion/methodology/709373/gallup-begins-research-simulated-responses.aspx)). On 2026-12-08, Simile and Gallup announced industry simulated populations built from Gallup Panel data, sold by monthly subscription from early 2027, with the caveat that "Using probability-based source data does not make simulated outputs probability-based survey estimates" ([Simile x Gallup](https://www.simile.com/blog/gallup-simile?source=homepage)). No Gallup accuracy numbers are public yet.

## Failures cluster in spread, subgroups, prices and anything new

| Failure | How big, per the research | What Simile says it does |
|---|---|---|
| Flattened variety (variance collapse: answers bunch toward the middle) | Twins less spread out than humans in 154 of 164 outcomes ([Science Advances](https://www.science.org/doi/full/10.1126/sciadv.aeh8260)); Pew found an answer option no AI picked on nearly half its questions | Predicts full distributions scored by TVD, plus segment-gap checks ([Simile, evals](https://www.simile.com/blog/evals)) |
| Stereotyped subgroups | Pew error 16.1 points for Republicans, 15.1 for Black adults; AI said 97% of Hispanic adults likely follow the World Cup against 43% actual | Scores subgroups and the gaps between them alongside the topline; only a fictional example is public |
| Too positive, too rational, too knowledgeable | Pew civics questions: 98% AI correct against 52% human; LLM willingness to pay "often inaccurate and in some cases wrong-signed" ([QME 2026](https://link.springer.com/article/10.1007/s11129-026-09317-x)) | Trains on transactions; separate checks for stated and observed behavior. Nothing stated on hyper-rationality |
| New categories and fast-moving topics | Strat7: synthetic surveys tracked real year-on-year change 47% of the time ([Research Live](https://www.research-live.com/article/news/synthetic-data-survey-responses-significantly-different-to-humans-finds-study/id/5151157)); fine-tuning helped for new features and did not help for new categories | Confidence score per result; refreshes data on drift; Gallup decay test pending |
| Prompt wording and model version | Same prompt gave different answers in 2023-04 and 2023-07; the retired model made the study unrepeatable ([Bisbee et al.](https://www.cambridge.org/core/journals/political-analysis/article/synthetic-replacements-for-human-survey-data-the-perils-of-large-language-models/B92267DC26195C7F36E63EA04A47D2FE)) | Owns its model; evals catch regressions. Version pinning not stated |
| Memorized results | Asch effect 0% disguised against 83.3% named | Holdouts and near-duplicate screening |
| Consent and privacy | Stanford HAI flags leaks of sensitive interview data and misuse of likenesses | Consented, incentivized recruits; minors excluded and withdrawal allowed (secondary source only) |

Sources for rows without a link: [Pew](https://www.pewresearch.org/data-labs/2026/09/30/can-ai-stand-in-for-human-survey-takers-not-really/), [PsyAgentBench](https://arxiv.org/pdf/2609.22090), [Stanford HAI brief](https://hai.stanford.edu/assets/files/hai-policy-brief-simulating-human-behavior-with-ai-agents.pdf), [Sourcery](https://www.sourcery.vc/p/breaking-stanford-phd-built-2b-simulation).

Flattening is the most replicated failure. It matters most for segmentation, driver analysis, pricing tails and "who are the extremes" questions, and least for picking a clear winner among three concepts (inference from the notes). Pricing is the riskiest common use case: Strat7 found synthetic price answers averaged 16% above real ones, and purely synthetic respondents broke the logical order of a standard price-sensitivity survey 68% of the time, falling to 32.8% when blended with real data ([Research Live](https://www.research-live.com/article/news/synthetic-data-survey-responses-significantly-different-to-humans-finds-study/id/5151157)).

Interview grounding helps with bias in the Stanford study and not in an independent one. Park's interview agents cut the accuracy gap between political groups on the GSS from 12.35% to 7.85% ([Park et al. v1](https://arxiv.org/pdf/2411.10109v1)). Toubia's team found grounding alone did not stop stereotyping ([Science Advances](https://www.science.org/doi/full/10.1126/sciadv.aeh8260)). The two used different grounding (two-hour open interviews against structured survey answers) and different tests, so neither result overturns the other (inference). Both camps' results point the same way on economic games with real money: the latest Park version says neither interviews nor surveys "reduced hyper-rationality in economic games" ([arXiv 2411.10109v4](https://arxiv.org/abs/2411.10109v4)).

The research consensus from Pew, AAPOR, Nielsen Norman Group, MeasuringU and WPP reads "Explore with AI, validate with Humans" ([WPP, 2026-06-24](https://research.wpp.com/blog/synthetic-audiences-as-proxies-for-human-users-a-systematic-literature-review)). Simile's partners say the same. CVS: "Simulations don't replace real-world research or human judgement. They help us prioritize what to test in market" ([CVS Health](https://www.cvshealth.com/news/innovation/how-cvs-health-test-drives-better-care-experiences-using-generative-agents.html)). Most published critiques tested general-purpose LLMs prompted as personas; Simile's claim of difference rests on its own trained model, which no peer-reviewed study has yet tested independently ([MeasuringU, 2026-04-14](https://measuringu.com/review-of-experiments-with-synthetic-users)).

## Simile is the best-funded seller in a four-camp market

Simile is the best-funded pure play: a $100M Series A led by Index Ventures on 2026-02-12, then "over $200 million at a $2 billion post-money valuation" co-led by Greenoaks and Index on 2026-07-30, with CVS Health Ventures among the investors ([Bloomberg](https://www.bloomberg.com/news/articles/2026-02-12/ai-startup-nabs-100-million-to-help-firms-predict-human-behavior); [Simile, Series B](https://www.simile.com/blog/series-b)). At the Series B it reported 5x revenue growth in five months and "tens of millions of simulations for Fortune 100 enterprises," without revenue figures. The only public price is an AWS Marketplace listing of $15,000,000 for a 36-month contract, best read as a list ceiling ([AWS Marketplace](https://aws.amazon.com/marketplace/pp/prodview-tmcdo53at4hq2)). Named customers are CVS, Gallup, Itaú, Deloitte, Wealthfront, Suntory and Garnett Station Partners ([Simile homepage](https://www.simile.com/)).

| Camp | Who | What grounds the agents |
|---|---|---|
| Pure plays | Simile; Aaru ($1B headline valuation, sold through EY and Accenture) | Simile: recruited, consented individuals plus its trained model. Aaru: public and licensed data ("anonymized transaction records, point-of-interest visit patterns") fused with statistical models ([aaru.com](https://aaru.com/simulation)) |
| Specialists | Electric Twin, Evidenza (B2B buyers), Artificial Societies, Synthetic Users, Brox, Fairgen, Expected Parrot | Client research data, interviews, or prompts alone |
| Research incumbents | Qualtrics Edge Audiences, Toluna, Ipsos PersonaBot, Kantar, YouGov Parallax, NIQ BASES AI Screener | Their own survey or purchase panels |
| Behavioral-panel owners | Crosswalk Digital Twins IQ, Numerator, NIQ | Observed behavior (clickstream, receipts, purchases) |

Every vendor reports accuracy with a different metric, so the numbers do not compare. Aaru claims mean TVD of 7.62% across 2,993 questions; Electric Twin claims 96% on 1 minus MAE; Evidenza claims "88% accuracy" without publishing its method ([FishDog market map](https://fish.dog/news/synthetic-research-platforms-the-2026-market-map); [aaru.com](https://aaru.com/)).

Buyers so far are insights, CX and product teams in large consumer, health and financial companies, plus consultancies and private equity. Documented uses: concept and message screening, conjoint and pricing extensions, CX drivers and NPS, hard-to-reach groups (CVS chronic-condition patients), and financial-product adoption. Itaú tested seven hypotheses on Pix Automático, cut a five-week research cycle to four business days, reported "about 86% distributional accuracy, or a Total Variation Distance of roughly 0.14," and called the results "operational outcomes, not evidence that simulation is universally accurate" ([Simile, Itaú](https://www.simile.com/blog/itau-at-esomar?source=homepage); [ESOMAR Congress 2026 papers](https://esocorpwebsitestg.blob.core.windows.net/strapi-uploads/uploads/Esomar_Congress_2026_Metamorphosis_Papers_14d94e0251.pdf)). Sapphire Ventures makes the expansion argument: "The biggest competitor to synthetic research may not be Kantar or Ipsos. It's the decision a company makes without doing any research at all" ([Sapphire, 2026-11-04](https://sapphireventures.com/blog/synthetic-research-ai-simulation)).

The Deployment Strategist role owns "enterprise customer engagements from first call to full deployment and beyond," requires knowing "simulations, population modeling, evals, and validations," and pays $150,000 to $300,000 plus equity ([Ashby posting](https://jobs.ashbyhq.com/simile/fa0a6f45-21af-43aa-96d0-6bcc4ece750e)). CVS and Itaú both started by reproducing research they had already done, then moved to new questions, and that sequence is the work the role would run (inference).

A customer validation plan, assembled from CVS, Bain and Simile's own guidance (inference):

| Step | What happens |
|---|---|
| Pick the studies | 3-5 past studies that drove real decisions, across at least two segments that matter to the customer |
| Lock the rules first | Write down the holdout and what counts as a match: same winner, TVD under 0.16, same top MaxDiff drivers, same direction of segment gaps |
| Rerun with identical inputs | Same screeners, stimuli and wording; report overall, by segment, with the confidence label |
| Judge against sampling noise | Simile: "Two well-run surveys can produce different estimates because they sample different people from the same population" |
| Run one forward test | Simulate before fieldwork, then compare, as CVS did when it "anticipated the direction and relative magnitude of new results ahead of fieldwork" |
| Add first-party data | Rerun and show the lift; Socrates cut error 13% after training on 10% of a study's participants |
| Agree a standing rule | Which decisions go to simulation alone, simulation then field, or field only, set by confidence bucket and stakes |

## How to talk about this in a Simile interview

### Numbers worth knowing

| Number | Exact meaning | Source |
|---|---|---|
| TVD < 0.16 | Simile's "decision-quality" bar, set from ~2,750 ratings by 14 internal raters (Fleiss's kappa 0.75) | [Simile, confidence](https://www.simile.com/blog/confidence?source=homepage) |
| 0.0615 | TVD on the DoorDash tipping test: 93.4% predicted yes against 87.3% observed | [Simile, confidence](https://www.simile.com/blog/confidence?source=homepage) |
| AUROC 0.74; High 95% / Low 38% | Confidence model on ~8,600 held-out questions; share of each bucket that meets the 0.16 bar | [Simile, confidence](https://www.simile.com/blog/confidence?source=homepage) |
| 85% (v1) | Park 2024 interview agents matched people's GSS answers 85% as well as the people matched themselves two weeks later (68.85% raw against 81.25% retest); demographic-only agents 71% | [arXiv 2411.10109v1](https://arxiv.org/pdf/2411.10109v1) |
| 69.4% / 72.8% / 60.4% vs 79.5% (v4) | Same study, revised 2026-11-16: raw GSS accuracy for interview, interview+survey and demographic agents, against 79.5% retest | [arXiv 2411.10109v4](https://arxiv.org/abs/2411.10109v4) |
| 10,000+ | Scenarios in Simile's evaluation suite, each grounded in hundreds or thousands of people | [Simile, evals](https://www.simile.com/blog/evals) |
| TVD ~0.14 | Itaú's reported result, "about 86% distributional accuracy"; five-week cycle down to four business days | [ESOMAR Congress 2026](https://esocorpwebsitestg.blob.core.windows.net/strapi-uploads/uploads/Esomar_Congress_2026_Metamorphosis_Papers_14d94e0251.pdf) |
| ~2x | LLM-predicted effect sizes ran roughly twice the real ones across 70 experiments, despite r = 0.85 | [Nature 2026](https://www.nature.com/articles/s41586-026-10742-x) |

### Claims to avoid or qualify

| Claim | Problem | Say instead |
|---|---|---|
| "85-99% accurate" | Simile's head of product told the NYT this, with no metric named ([NYT DealBook](https://www.nytimes.com/2026/07/30/business/dealbook/simile-ai-agents-funding.html)) | Name the metric: share of results under the 0.16 TVD bar, by confidence bucket |
| "85% accurate" | The 85% is v1 normalized individual accuracy on GSS attitudes, a research result on one benchmark; the paper has since been revised and retitled | "In the 2024 version, interview agents matched people 85% as well as people matched themselves" |
| "CVS sees 85-95% accuracy" | CVS's figure measures agreement with its own past studies ([IT Brew](https://www.itbrew.com/stories/2026/03/10/how-cvs-health-is-dabbling-in-digital-twin-technology)) | "CVS reproduced its known findings, agreement up to 95%" |
| "Gallup validated Simile" | Validation is ongoing, results so far qualitative; Gallup will not publish simulated estimates | "Gallup is independently validating the method and just announced a joint product" |
| "Simulation replaces surveys" | Simile, CVS and Gallup all say otherwise in public | "It decides which questions are worth taking to the field" |
| "Simile is an LLM reading your interview" | True of the 2024 study; the product is a trained model | "A fine-tuned behavior model, plus a confidence model" |
| CVS's "2.9 million responses, 400,000 participants" | These match the public SocSci210 dataset (inference); confirm before repeating | Cite CVS's own wording and source |
| Frontier models score "20-30%" on niche populations against "~85%" for Simile | Park's own claim, metric unstated ([Latent Space](https://www.latent.space/p/simile)) | Leave it out unless asked |
| Socrates "26% better" | ACL abstract page says 36% and 15%; the PDF and Simile say 26% and 13% | Quote the PDF figure and name the source |

### Skeptic questions and honest answers

| Question | Honest answer |
|---|---|
| "Pew says AI twins miss by 12 points." | Pew tested general-purpose models (Claude Opus 4.6, GPT-5.1) given panelist profiles, on fast-moving public-opinion topics. Simile trains its own model on behavior and attaches a confidence grade. No peer-reviewed test of Simile's model exists yet; Gallup's work is the closest. Offer a backtest on the customer's own data. |
| "Accurate by what measure?" | TVD against matched human data, a 0.16 bar calibrated on staff judgments, and a per-result confidence label. High clears the bar 95% of the time, Low 38%. |
| "Twins are too average." | The research agrees for persona prompting. Simile scores whole distributions and segment gaps. TVD can still hide a missing tail, and Simile has published no spread figures, so ask for the customer's tails in the backtest. |
| "Didn't the model just memorize the study?" | Simile holds evaluation cases and near-duplicates out of training and keeps each question's sample in one fold. Contamination from the base model's original training is not addressed publicly. |
| "Can it price a new product?" | Pricing and new categories are the weakest areas in the research. Validate on the customer's category first and keep price calls on a simulate-then-field rule. |
| "Who are these people, and did they consent?" | Recruited with consent and incentives; customer data is "opt-in and customer-governed." Minors excluded and withdrawal allowed per one secondary source. Ask Simile for its consent language. |
| "Why trust a model grading itself?" | AUROC 0.74 means the grade ranks a good result above a bad one roughly three times in four. The 0.16 bar came from 14 internal raters, and Simile says external raters may move the bar. |

Questions to ask Simile, since the notes show no public answer: how agents are weighted to census margins, how answers are elicited, whether a customer can pin a model version and rerun an old study, how customer data is kept out of shared models, and what share of production results land in each confidence bucket.

## Kartel's panel data maps to the data-twin side of Simile

Kartel sold a strategy platform built on a consented clickstream panel. That is a data twin in the terms above: an observed record of what people did online, projected to the population. Simile uses the same kind of data for training ("transactions, app usage, clickstreams, mobility") and as the answer key in validation ([Simile, What-If Machine](https://www.simile.com/blog/what-if-machine)). Emmet can speak from experience about what such a panel records, how it is projected to census totals, and its limit on motive, which is the gap Simile's interviews and experiments exist to fill (inference on how the background maps).

The panel-size wording carries risk. The three sources disagree.

| Source | What it says |
|---|---|
| kartel.ai | "30 million consented Americans" |
| Crosswalk public site (read 2026-12-08) | "30 million people worldwide, 10 million of them in the US... about 1 in 33 Americans," census-matched and projected to 329.9 million ([Crosswalk](https://www.crosswalknyc.com/behavioral-panel.html)) |
| Kartel internal call notes with Crosswalk (per `docs/career-record.md`) | 35M+ signed up to date, roughly 10M active at any time, projectable to the US Census |

No public source confirms that Kartel's data is Crosswalk's, so treat the vendor relationship as unconfirmed. The wording risk stands either way. Resumes sent in 2026-10 and on 2026-12-03 say "30 million American consumers" (per `docs/career-record.md`). The Simile files carry the same figure: the 2026-12-08 resume in `companies/Simile/` says "the behavioral data of 30 million Americans," and Draft 3 of the use-case answer in `companies/Simile/application-DeploymentStrategist.md` says "the consented behavioral data of 30 million Americans," both matching kartel.ai. The argument in Draft 3 (the data shows what customers already did, simulation shows what they would do with something new, and the launch is then measured against the same data) is the training-and-answer-key loop Simile describes, so the substance holds and only the count needs a decision. If the underlying panel matches Crosswalk's public figures, the US count is closer to 10 million, and an interviewer at a company that sells measured accuracy would likely notice the gap (inference). The career record already lists this as open ("is '30 million Americans' safe, or say 'a consented panel of 30M'?"); settle it there before the interview, and use one wording everywhere after that. The career record also says never to name Crosswalk in an application or on a recorded call.

Crosswalk's own twin product positions behavior-built twins against the Park lineage and claims that every funded twin tool "is built on what people say, none on what they do" ([Crosswalk, Digital Twins IQ](https://www.crosswalknyc.com/digital-twins.html)); that claim is wrong about Simile and Aaru, so Emmet should not repeat the line. Panel owners are both possible suppliers to Simile and possible competitors, since several now sell twins of their own (inference), and Emmet has worked on the selling side of that data.

## Conclusion

Simile sells a prediction with a measured error attached, and the research shows buyers trusting simulation where they can check it against results they already hold. Simile's evaluation suite, confidence model and Gallup partnership all work to widen that zone. A Deployment Strategist runs the same loop inside one account: start with a study the customer has already run, agree the pass rule in writing, show the confidence labels as they come, and move decisions into simulation one category at a time.

Emmet's Kartel work gives him the data-twin half of that loop, since he has sold behavioral panel data and explained what it shows and what it misses. Exact metrics (TVD, the 0.16 bar, AUROC, v1 against v4) and the habit of naming which "85%" he means cover the generative half, once the "30 million" wording is settled in the career record.

## Glossary

| Term | Meaning |
|---|---|
| LLM | Large language model, trained on text to predict the next word |
| Agent | One simulated person or respondent run by a model |
| Persona prompting | Telling a general LLM to answer as a described person, with no extra training |
| Fine-tune | Further training of an existing model on a narrower dataset, which changes its weights |
| Open-weight model | A model whose weights are published, so others can fine-tune it (Qwen, Llama) |
| Holdout | Cases kept out of training and used only for testing |
| Leakage, contamination | The model saw the test answer during training, inflating its score |
| Backtest, retrodiction | Rerunning a past case with only what was known at the time and comparing with what happened |
| Test-retest | The same person answering the same questions twice, weeks apart |
| Normalized accuracy | Twin accuracy divided by the person's own test-retest consistency |
| TVD | Total variation distance: half the summed gaps across answer options; 0 means identical |
| MAE | Mean absolute error, average percentage-point miss |
| AUROC | Chance a scoring model ranks a good case above a bad one; 0.5 is chance |
| Pearson r | Correlation from -1 to 1; 1 means two sets of numbers move together perfectly |
| F1 | A score for how well a cutoff catches true cases without false alarms |
| Fleiss's kappa | Agreement among several raters beyond chance; 1 is perfect |
| Conjoint | Survey method that shows feature-and-price bundles and infers what each feature is worth |
| MaxDiff | Survey method that asks for the most and least important option in each set |
| NPS | Net Promoter Score: share who would recommend minus share who would not |
| RCT | Randomized controlled trial; random groups see different versions of something |
| Effect size | How much a change moves an outcome |
| Raking, IPF | Weighting a sample until it matches population totals on chosen traits |
| Variance collapse, flattening | Simulated answers bunch together and lose the real spread |
| Say-do gap | The patterned difference between what people say and what they do |
| Data twin | A record of a real person's observed behavior |
| Generative twin | A model that predicts responses to situations not yet observed |
