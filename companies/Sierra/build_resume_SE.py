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

set_text(P[2], "Full-stack GTM engineer and account executive at Kartel AI. I’ve run 450+ sales meetings with companies from startups to Fortune 1000 enterprises, taken enterprise deals from first pitch to contract, and built agentic GTM systems that help teams run sales, enablement, and product marketing end-to-end. Formerly TPM at Disney Streaming.")
# title line: 'Head of ' + 'GTM and Product Marketing' + ', Kartel ' + 'AI' + tab + dates
t = P[4].runs
t[0].text = ""
t[1].text = "GTM, Kartel "
set_text(P[5], "Seed-stage ($5.5M) growth intelligence platform for brands: the first business strategy engine built on proprietary data of 30 million American consumers.", keep_bullet=False)
bullets = [
 "Brought Kartel’s strategy platform to market in September 2026, coding the website and product demo (1,000+ commits) and creating onboarding flows, case studies, and campaigns that generated $1M+ in pipeline.",
 "Built Kartel Lookbook, presentation software coded with Claude Code, plus the sales playbook, objection library, Kartel Academy for customer training, and pitch decks for brands including Gap, Instacart, and SharkNinja.",
 "Managed Newell Brands’ six-month pilot through weekly executive syncs, working with forward-deployed engineering and production teams on a custom workflow that cut product-accuracy fix time by 95%. Wrote the leadership readout (4.3x output, 47% faster kickoff-to-final) and opened Marmot and Newell Canada upsells.",
 "Main point of contact for Prestige Consumer Healthcare ($1B+ over-the-counter health) through budget approval and contract redlines, and ran Holley ($600M+ auto parts) from first pitch and an executive demo for its VP and CMO to a $192K expansion now in negotiation.",
 "Designed a multi-agent system with Kartel’s CTO that automated lead enrichment, qualification, follow-ups, deal documentation, and CRM updates, cutting sales operations from 25 hours a week to minutes.",
 "Led GTM through Kartel’s services-to-SaaS pivot and created Qualified Founders, a credit-based trial that lets companies like The Joint Chiropractic, Travelpro, and the University of Virginia prove a use case before buying.",
]
for i, b in zip(range(6, 12), bullets): set_text(P[i], b)
disney = [
 "Led engineering delivery for the Disney+ ad tier with 100+ ad partners and shipped the ad insertion technology behind Disney+ Basic in December 2022.",
 "First program management hire on the media engineering team. Built the roadmap for encoding, ad insertion, ingest, and playback with the engineering leads, and explained each roadmap to non-technical executives.",
 "Managed Hulu’s content integration into Disney+, moving 100,000+ assets through ingest without downtime.",
]
for i, b in zip(range(14, 17), disney): set_text(P[i], b)
set_text(P[20], "Built the donations page that raised $150K+ for FarmLink, a food-rescue nonprofit that has since moved 500M+ pounds of food.")
set_text(P[25], "Demo Building · Enterprise Pilots · Consultative Selling · Usage-Based SaaS · AI Agents · Claude Code · Git/GitHub · HubSpot · Clay", keep_bullet=False)
set_text(P[18], "Built Meeple.chat, an asynchronous networking community where AI agents match people and facilitate mutually opt-in introductions; launched its November 2026 beta using ElevenLabs’ real-time voice technology and embedded an agent on emmetreilly.com to screen inbound.")
d.save(out)
