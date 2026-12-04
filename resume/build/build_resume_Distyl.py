# Distyl AI Strategist resume, built from the SE master (resume of record). 2026-12-04.
# Summary: the SE resume of record's, word for word (Emmet, 2026-12-04).
# v2 2026-12-04: consultative sales, use-case definition and Newell customer success up front;
# Newell readout figures; feedback-to-workflow bullet; "$1M+ in pipeline" cut (kartel-record: Not supported).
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
set_text(P[2], "Full-stack GTM engineer and account executive at Kartel AI. I’ve run 450+ sales meetings with companies from startups to Fortune 1000 enterprises, taken enterprise deals from first pitch to contract, and built agentic GTM systems that help teams run sales, enablement, and product marketing end-to-end. Formerly TPM at Disney Streaming.")
bullets = [
 "Ran Newell Brands’ six-month pilot as customer success manager: trained its Outdoor division, held weekly executive syncs, and wrote the readout its brand managers took to leadership (1,180 finished assets, 4.3x monthly output, kickoff-to-final cut from 24.8 business days to 13.2). Opened Marmot and Newell Canada upsells.",
 "Turned Newell’s product-accuracy feedback into a custom workflow built with forward-deployed engineering and production teams, cutting fix time by 95%.",
 "Ran consultative sales of agentic products as Kartel’s only non-founder revenue hire, across 450+ meetings with mid-sized businesses and enterprise accounts. Main point of contact for Prestige Consumer Healthcare ($1B+ over-the-counter health) through budget approval and contract redlines; took Holley ($600M+ auto parts) from first pitch through an executive demo to a $192K expansion opportunity.",
 "Created Qualified Founders, a credit-based trial where companies such as The Joint Chiropractic, Travelpro, and the University of Virginia prove out their use case with me doing the work.",
 "Designed a multi-agent system with Kartel’s CTO that automated lead enrichment, qualification, follow-ups, deal documentation, and CRM updates, cutting sales operations from 25 hours a week to minutes.",
 "Brought Kartel’s strategy platform to market in September 2026: coded the website and product demo (1,000+ commits) and built onboarding flows, case studies, and Kartel Academy for customer training.",
]
for i, b in zip(range(6, 12), bullets): set_text(P[i], b)
set_text(P[25], "Consultative Sales · Use Case Definition · Customer Success · Enterprise Pilots · User Adoption · Demo Building · AI Agents · Claude Code", keep_bullet=False)
# One page: FarmLink side project cut for this role.
for p_ in list(d.paragraphs):
    if p_.text.startswith("•\tBuilt the donations page"): p_._p.getparent().remove(p_._p)
d.save(out)
