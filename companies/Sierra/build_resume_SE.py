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

set_text(P[2], "Technical seller and GTM operator with an engineering background. First non-founder revenue hire at Kartel AI, where I build the demos, pilots, and AI sales systems for a usage-based platform; before that, Technical Project Manager at Disney Streaming serving 200M+ subscribers.")
# title line: 'Head of ' + 'GTM and Product Marketing' + ', Kartel ' + 'AI' + tab + dates
t = P[4].runs
t[0].text = ""
t[1].text = "GTM, Kartel "
bullets = [
 "Led GTM through Kartel’s services-to-SaaS pivot, turning technical workflows into demos, pilots, and customer-facing materials for a usage-based SaaS platform; set pricing with the co-founders and owned enterprise relationships with Prestige, Holley, and Newell across consumer, healthcare, and automotive brands.",
 "Created Kartel’s Qualified Founders program, a credit-based trial where companies prove a use case before purchase, and took a multi-hundred-million-dollar auto parts company from trial to order form on a $192K deal, including a demo across its teams for its VP and CMO.",
 "Armed founder-led sales with a playbook, objection library, and Kartel Lookbook, custom presentation software coded with Claude Code that tracks visits and clicks; built Kartel Academy for customer training, agency landing pages, and industry decks for retail, healthcare, travel, and media, including Gap, Instacart, and SharkNinja.",
 "Served as Newell Brands’ main point of contact during a six-month technical pilot, translating its production workflow into a custom solution that cut product-accuracy fix time by 95% and opened Marmot and Newell Canada upsells.",
 "Designed a multi-agent system with Kartel’s CTO that automated lead enrichment, qualification, follow-ups, deal documentation, and CRM updates, cutting sales operations from 25 hours a week to minutes.",
 "Brought Kartel’s strategy platform to market in September 2026, coding the website with 1,000+ commits and creating demos, onboarding flows, case studies, and campaigns that generated ~$1M of $2.8M+ pipeline.",
]
for i, b in zip(range(6, 12), bullets): set_text(P[i], b)
disney = [
 "Led engineering delivery for the Disney+ ad tier with 100+ ad partners and shipped the ad insertion technology behind Disney+ Basic in December 2022.",
 "First program management hire on the media engineering team. Built the roadmap for encoding, ad insertion, ingest, and playback with the engineering leads, and explained each roadmap to non-technical executives.",
 "Managed Hulu’s content integration into Disney+, moving 100,000+ assets through ingest without downtime.",
]
for i, b in zip(range(14, 17), disney): set_text(P[i], b)
set_text(P[20], "Built FarmLink’s donations page for a grassroots food-rescue nonprofit that raised $150K+.")
set_text(P[25], "Demo Building · Enterprise Pilots · Consultative Selling · Usage-Based SaaS · AI Agents · Claude Code · Git/GitHub · HubSpot · Clay", keep_bullet=False)
d.save(out)
