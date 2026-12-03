import docx, sys
from docx.oxml.ns import qn
src, out = sys.argv[1], sys.argv[2]
d = docx.Document(src)
P = d.paragraphs

def set_text(p, text, keep_bullet=True):
    # drop hyperlinks, keep the first text run's formatting
    for h in p._p.findall(qn('w:hyperlink')): p._p.remove(h)
    runs = p.runs
    start = 1 if keep_bullet and runs and runs[0].text == '•\t' else 0
    if start == 0 and runs and runs[0].text.startswith('•\t'):
        runs[0].text = '•\t' + text; rest = runs[1:]
    else:
        runs[start].text = text; rest = runs[start+1:]
    for r in rest: r._r.getparent().remove(r._r)

set_text(P[2], "Enterprise seller at a seed-stage agentic marketing company selling into Fortune 1000 brands. At Kartel AI I built the sales process and run strategy, pipeline, pitching, and account management alongside the founders. Before Kartel AI, Technical Project Manager at Disney Streaming serving 200M+ subscribers.")
t = P[4].runs
t[0].text = ""
t[1].text = "GTM, Kartel "
set_text(P[5], "Seed-stage ($5.5M) growth intelligence platform for brands: the first business strategy engine built on proprietary data of 30 million American consumers.", keep_bullet=False)
bullets = [
 "Ran 450+ external meetings, worked 100+ deals, and generated $1M+ in pipeline as Kartel’s only non-founder revenue hire, with companies from small businesses to Fortune 1000 brands across 10 industries.",
 "Coded Kartel Lookbook, presentation software made with Claude Code, and created the decks and case studies for enterprise deals, including the pitch to Gap’s CMO, the Newell case study for its executive leadership, and the deck to join Instacart’s vendor program.",
 "Grew a multi-hundred-million-dollar auto parts company into a $192K expansion opportunity in negotiation after a demo across its teams for its VP and CMO. Also created Kartel’s Qualified Founders program, a credit-based trial where companies prove a use case before they buy.",
 "Led Kartel’s services-to-SaaS pivot, rebuilding positioning, pricing, and case studies, and owned enterprise relationships with Prestige, Holley, and Newell across consumer, healthcare, and automotive brands.",
 "Built Kartel’s sales engine with the CTO: AI agents that run outbound, lead enrichment, call scoring, deal updates, and follow-ups, cutting sales operations from 25 hours a week to minutes.",
 "Served as Newell Brands’ main point of contact during a six-month pilot, translating its production workflow into a custom solution that cut product-accuracy fix time by 95% and opened Marmot and Newell Canada upsells.",
]
for i, b in zip(range(6, 12), bullets): set_text(P[i], b)
disney = [
 "Led engineering delivery for the Disney+ ad tier with 100+ ad partners and shipped the ad insertion technology behind Disney+ Basic in December 2022.",
 "First program management hire on the media engineering team. Built the roadmap for encoding, ad insertion, ingest, and playback with the engineering leads, and explained each roadmap to non-technical executives.",
 "Managed Hulu’s content integration into Disney+, moving 100,000+ assets through ingest without downtime.",
]
for i, b in zip(range(14, 17), disney): set_text(P[i], b)
set_text(P[20], "Built the donations page that raised $150K+ for FarmLink, a food-rescue nonprofit that has since moved 500M+ pounds of food.")
set_text(P[25], "Enterprise Sales · Sales Strategy · Consultative Selling · Account Management · Pricing · Enterprise Pilots · AI Agents · Claude Code · HubSpot · Clay", keep_bullet=False)
set_text(P[18], "Built Meeple.chat, an asynchronous networking community where AI agents match people and facilitate mutually opt-in introductions; launched its November 2026 beta using ElevenLabs’ real-time voice technology and embedded an agent on emmetreilly.com to screen inbound.")
d.save(out)
