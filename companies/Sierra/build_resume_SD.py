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

set_text(P[2], "Enterprise seller who builds the strategy, the deck, and the pitch. Head of GTM and first non-founder revenue hire at Kartel AI, where I built the sales process from zero to one and run the full cycle, from strategy and pipeline to closing and account management; former Technical Project Manager at Disney Streaming serving 200M+ subscribers.")
t = P[4].runs
t[1].text = "GTM, Kartel "
bullets = [
 "Ran about 460 external meetings and owned 100+ deals worth $4.4M in pipeline from first touch to close as Kartel’s only seller, with brands from small businesses to enterprise accounts in 10 industries.",
 "Built the pitch deck for Gap’s CMO: a year of behavior from 181,079 Gap customers, read overnight and turned into strategy and ads, in Kartel Lookbook, presentation software I coded with Claude Code.",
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
