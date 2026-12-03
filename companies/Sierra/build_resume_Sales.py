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

set_text(P[2], "Account executive and sales engineer in one seat at a seed-stage company selling into Fortune 1000 brands. At Kartel AI I drive pipeline and help the founders close, and I build the strategy presentations, demos, and AI systems that go into each deal; before that, Technical Project Manager at Disney Streaming serving 200M+ subscribers.")
t = P[4].runs
t[0].text = ""
t[1].text = "GTM, Kartel "
set_text(P[5], "Seed-stage ($5.5M) growth intelligence platform for brands: the first marketing strategy engine built on proprietary data of 30 million American consumers.", keep_bullet=False)
bullets = [
 "Drove pipeline as Kartel’s only non-founder revenue hire: ran about 460 external meetings and owned 100+ deals worth $4.4M, with companies from small businesses to Fortune 500 and 1000 brands across 10 industries.",
 "Helped the founders close Kartel’s first enterprise contracts, including Newell Brands and the LA Tourism & Convention Board, and created the Qualified Founders trial that took a multi-hundred-million-dollar auto parts company to order form on a $192K deal.",
 "As Newell Brands’ main point of contact for a six-month technical pilot, translated its production workflow into a custom solution that cut product-accuracy fix time by 95% and opened Marmot and Newell Canada upsells.",
 "Built the strategy presentations and demos for enterprise pitches, including the deck for Gap’s CMO from Kartel’s read of 181,079 Gap customers and a demo across Holley’s teams for its VP and CMO, in Kartel Lookbook, software I coded with Claude Code.",
 "Brought Kartel’s platform to market in September 2026, coding the website and product demo (1,000+ commits) and creating the case studies and campaigns that drew inbound from Omnicom, Publicis, and FanDuel.",
 "Built Kartel’s sales engine with the CTO, a set of AI agents that run outbound, lead enrichment, call scoring, deal updates, and follow-ups, cutting sales operations from 25 hours a week to minutes.",
]
for i, b in zip(range(6, 12), bullets): set_text(P[i], b)
disney = [
 "Led engineering delivery for the Disney+ ad tier with 100+ ad partners and shipped the ad insertion technology behind Disney+ Basic in December 2022.",
 "First program management hire on the media engineering team. Built the roadmap for encoding, ad insertion, ingest, and playback with the engineering leads, and explained each roadmap to non-technical executives.",
 "Managed Hulu’s content integration into Disney+, moving 100,000+ assets through ingest without downtime.",
]
for i, b in zip(range(14, 17), disney): set_text(P[i], b)
set_text(P[20], "Built FarmLink’s donations page for a grassroots food-rescue nonprofit that raised $150K+.")
set_text(P[25], "Enterprise Sales · Demo Building · Sales Strategy · Consultative Selling · Enterprise Pilots · Pricing · AI Agents · Claude Code · Git/GitHub · HubSpot · Clay", keep_bullet=False)
d.save(out)
