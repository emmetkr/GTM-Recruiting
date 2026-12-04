# Distyl AI Strategist resume, built from the SE master (resume of record). 2026-12-04.
import docx, sys
from docx.oxml.ns import qn
src, out = sys.argv[1], sys.argv[2]
d = docx.Document(src); P = d.paragraphs
def set_text(p, text, keep_bullet=True):
    for h in p._p.findall(qn('w:hyperlink')): p._p.remove(h)
    runs = p.runs
    start = 1 if keep_bullet and runs and runs[0].text == '•\t' else 0
    if start == 0 and runs and runs[0].text.startswith('•\t'):
        runs[0].text = '•\t' + text; rest = runs[1:]
    else:
        runs[start].text = text; rest = runs[start+1:]
    for r in rest: r._r.getparent().remove(r._r)
assert P[6].text.startswith('•\tBrought'), P[6].text
set_text(P[2], "Customer-facing AI operator who leads enterprise engagements from first meeting to adoption. At Kartel AI I ran Newell Brands’ six-month pilot, managed key accounts through procurement, and built agentic GTM systems with our CTO. Formerly TPM at Disney Streaming.")
bullets = [
 "Ran Newell Brands’ six-month pilot: trained its Outdoor division, held weekly executive syncs, and worked with forward-deployed engineering and production teams on a custom workflow that cut product-accuracy fix time by 95%. Opened Marmot and Newell Canada upsells.",
 "Main point of contact for Prestige Consumer Healthcare ($1B+ over-the-counter health) through budget approval and contract redlines. Took Holley ($600M+ auto parts) from first pitch through an executive demo to a $192K expansion opportunity.",
 "Designed a multi-agent system with Kartel’s CTO that automated lead enrichment, qualification, follow-ups, deal documentation, and CRM updates, cutting sales operations from 25 hours a week to minutes.",
 "Brought Kartel’s strategy platform to market in September 2026, coding the website and product demo (1,000+ commits) and creating onboarding flows, case studies, and campaigns that generated $1M+ in pipeline.",
 "Built Kartel Lookbook, presentation software coded with Claude Code, plus the sales playbook, objection library, Kartel Academy for customer training, and pitch decks for brands including Gap, Instacart, and SharkNinja.",
 "Led GTM through Kartel’s services-to-SaaS pivot and created Qualified Founders, a credit-based trial for companies including The Joint Chiropractic, Travelpro, and the University of Virginia.",
]
for i, b in zip(range(6, 12), bullets): set_text(P[i], b)
set_text(P[25], "Enterprise Pilots · User Onboarding & Adoption · Program Management · Consultative Selling · Demo Building · AI Agents · Claude Code · HubSpot · Clay", keep_bullet=False)
d.save(out)
