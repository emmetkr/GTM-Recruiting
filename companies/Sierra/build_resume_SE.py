import docx, docx.text.paragraph, sys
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

set_text(P[2], "Account executive and sales engineer with a technical background. At Kartel AI, a seed-stage agentic marketing company, I sold on a two-person team, ran about 460 external meetings across 10 industries, and owned key accounts in automotive, CPG, and consumer health. Before that, Technical Project Manager at Disney Streaming.")
# title line: 'Head of ' + 'GTM and Product Marketing' + ', Kartel ' + 'AI' + tab + dates
t = P[4].runs
t[0].text = ""
t[1].text = "GTM, Kartel "
set_text(P[5], "Seed-stage ($5.5M) growth intelligence platform for brands: the first business strategy engine built on proprietary data of 30 million American consumers.", keep_bullet=False)
bullets = [
 "Brought Kartel’s strategy platform to market in September 2026, coding the website and product demo (1,000+ commits) and creating onboarding flows, case studies, and campaigns that generated $1M+ in pipeline.",
 "Built Kartel Lookbook, presentation software coded with Claude Code, plus the sales playbook, objection library, Kartel Academy for customer training, and pitch decks for brands including Gap, Instacart, and SharkNinja.",
 "Managed Newell Brands’ six-month pilot with weekly executive syncs and team training, and wrote the readout its brand managers took to leadership: 4.3x monthly output and 47% faster kickoff-to-final.",
 "Worked with forward-deployed engineering and production teams to build a custom workflow for Newell that cut product-accuracy fix time by 95%, and opened Marmot and Newell Canada upsells.",
 "Main point of contact for Prestige Consumer Healthcare ($1B+ over-the-counter health) through budget approval and contract redlines, and took Holley ($600M+ auto parts) to order form on a $192K deal.",
 "Designed a multi-agent system with Kartel’s CTO that automated lead enrichment, qualification, follow-ups, deal documentation, and CRM updates, cutting sales operations from 25 hours a week to minutes.",
 "Led GTM through Kartel’s services-to-SaaS pivot for Fortune 500 and 1000 brands, and created the Qualified Founders program, a credit-based trial where companies prove a use case before they buy.",
]
import copy
extra = copy.deepcopy(P[11]._p); P[11]._p.addnext(extra)
KB = [P[6], P[7], P[8], P[9], P[10], P[11], docx.text.paragraph.Paragraph(extra, P[11]._parent)]
for p_, b in zip(KB, bullets): set_text(p_, b)
disney = [
 "Led engineering delivery for the Disney+ ad tier with 100+ ad partners and shipped the ad insertion technology behind Disney+ Basic in December 2022.",
 "First program management hire on the media engineering team. Built the roadmap for encoding, ad insertion, ingest, and playback with the engineering leads, and explained each roadmap to non-technical executives.",
 "Managed Hulu’s content integration into Disney+, moving 100,000+ assets through ingest without downtime.",
]
for i, b in zip(range(14, 17), disney): set_text(P[i], b)
set_text(P[20], "Built FarmLink’s donations page for a grassroots food-rescue nonprofit that raised $150K+.")
set_text(P[25], "Demo Building · Enterprise Pilots · Consultative Selling · Usage-Based SaaS · AI Agents · Claude Code · Git/GitHub · HubSpot · Clay", keep_bullet=False)
d.save(out)
