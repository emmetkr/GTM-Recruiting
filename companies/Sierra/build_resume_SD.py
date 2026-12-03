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
set_text(P[5], "Seed-stage ($5.5M) growth intelligence platform for brands: the first marketing strategy engine built on proprietary data of 30 million American consumers.", keep_bullet=False)
bullets = [
 "Ran about 460 external meetings, worked 100+ deals, and generated $1M+ in pipeline as Kartel’s only non-founder revenue hire, with companies from small businesses to Fortune 500 and 1000 brands across 10 industries.",
 "Built the pitch deck for Gap’s CMO from Kartel’s read of a year of behavior across 181,079 Gap customers, in Kartel Lookbook, presentation software I coded with Claude Code.",
 "Created Kartel’s Qualified Founders program, a credit-based trial where companies prove a use case before purchase, and took a multi-hundred-million-dollar auto parts company from trial to order form on a $192K deal, including a demo across its teams for its VP and CMO.",
 "Led Kartel’s services-to-SaaS pivot, rebuilding positioning, pricing, and case studies, and owned enterprise relationships with Prestige, Holley, and Newell across consumer, healthcare, and automotive brands.",
 "Built Kartel’s sales engine with the CTO, a set of AI agents that run outbound, lead enrichment, call scoring, deal updates, and follow-ups, cutting sales operations from 25 hours a week to minutes.",
 "Served as Newell Brands’ main point of contact during a six-month pilot, translating its production workflow into a custom solution that cut product-accuracy fix time by 95% and opened Marmot and Newell Canada upsells.",
]
for i, b in zip(range(6, 12), bullets): set_text(P[i], b)
disney = [
 "Led engineering delivery for the Disney+ ad tier with 100+ ad partners and shipped the ad insertion technology behind Disney+ Basic in December 2022.",
 "First program management hire on the media engineering team. Built the roadmap for encoding, ad insertion, ingest, and playback with the engineering leads, and explained each roadmap to non-technical executives.",
 "Managed Hulu’s content integration into Disney+, moving 100,000+ assets through ingest without downtime.",
]
for i, b in zip(range(14, 17), disney): set_text(P[i], b)
set_text(P[20], "Built FarmLink’s donations page for a grassroots food-rescue nonprofit that raised $150K+.")
set_text(P[25], "Enterprise Sales · Sales Strategy · Consultative Selling · Account Management · Pricing · Enterprise Pilots · AI Agents · Claude Code · HubSpot · Clay", keep_bullet=False)
d.save(out)
