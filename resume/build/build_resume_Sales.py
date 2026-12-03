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

set_text(P[2], "Account executive and sales engineer with a technical background. At Kartel AI, a seed-stage agentic marketing company, I sold on a two-person team, ran 450+ external meetings across 10 industries, and owned key accounts in automotive, CPG, and consumer health. Before that, Technical Project Manager at Disney Streaming.")
t = P[4].runs
t[0].text = ""
t[1].text = "GTM, Kartel "
set_text(P[5], "Seed-stage ($5.5M) growth intelligence platform for brands: the first business strategy engine built on proprietary data of 30 million American consumers.", keep_bullet=False)
bullets = [
 "Generated $1M+ in pipeline across 100+ deals as Kartel’s only non-founder revenue hire, with companies from small businesses to Fortune 1000 brands.",
 "Built the pitch for Newell Brands, then managed the account through a six-month technical pilot, working with forward-deployed engineering and production teams on a custom workflow that cut product-accuracy fix time by 95% and opened Marmot and Newell Canada upsells.",
 "Main point of contact for key accounts Holley ($600M+ auto parts) and Prestige Consumer Healthcare ($1B+ over-the-counter health), and grew Holley into a $192K expansion opportunity in negotiation after a demo for its VP and CMO.",
 "Coded Kartel Lookbook, presentation software made with Claude Code, and created the decks and case studies for enterprise deals, including the pitch to Gap’s CMO, the Newell case study for its executive leadership, and the deck to join Instacart’s vendor program.",
 "Designed and coded Kartel’s website (1,000+ commits) and product demo for the September 2026 launch.",
 "Built Kartel’s sales engine with the CTO: AI agents that run outbound, lead enrichment, call scoring, deal updates, and follow-ups, cutting sales operations from 25 hours a week to minutes.",
]
for i, b in zip(range(6, 12), bullets): set_text(P[i], b)
disney = [
 "Led engineering delivery for the Disney+ ad tier with 100+ ad partners and shipped the ad insertion technology behind Disney+ Basic in December 2022.",
 "First program management hire on the media engineering team. Built the roadmap for encoding, ad insertion, ingest, and playback with the engineering leads, and explained each roadmap to non-technical executives.",
 "Managed Hulu’s content integration into Disney+, moving 100,000+ assets through ingest without downtime.",
]
for i, b in zip(range(14, 17), disney): set_text(P[i], b)
set_text(P[20], "Built the donations page that raised $150K+ for FarmLink, a food-rescue nonprofit that has since moved 500M+ pounds of food.")
set_text(P[25], "Enterprise Sales · Demo Building · Sales Strategy · Consultative Selling · Enterprise Pilots · Pricing · AI Agents · Claude Code · Git/GitHub · HubSpot · Clay", keep_bullet=False)
set_text(P[18], "Built Meeple.chat, an asynchronous networking community where AI agents match people and facilitate mutually opt-in introductions; launched its November 2026 beta using ElevenLabs’ real-time voice technology and embedded an agent on emmetreilly.com to screen inbound.")
d.save(out)
