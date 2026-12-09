# Simile Deployment Strategist resume. 2026-12-08.
# The SE resume of record (resume/master/Emmet_Reilly_Resume_SE.docx), word for word, with three
# changes only, following the Distyl build (approved 2026-12-04):
#  1. Header drops "Open to relocation to San Francisco": the role is onsite in New York, and
#     my-context has no New York relocation answer (ask Emmet).
#  2. Kartel bullets reordered for the posting ("Own your Customers", "Drive Deployments ... from
#     first call to full deployment", "building lightweight tools or automations", "how we land new
#     customers"): Newell, Prestige/Holley, multi-agent system, Qualified Founders, launch, Lookbook.
#  3. Skills line: the one Emmet approved for Distyl, with Customer Success and Enterprise Pilots first.
# No bullet text is rewritten.
# Usage: python3 build_resume_Simile.py ../master/Emmet_Reilly_Resume_SE.docx <out.docx>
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

def body(p): return p.text[2:] if p.text.startswith('•\t') else p.text

old_header = "Los Angeles, CA | Open to relocation to San Francisco | 213-222-3707 | e@emmetreilly.com | emmetreilly.com"
assert P[1].text == old_header, P[1].text
for r in P[1].runs:
    if "Open to relocation to San Francisco | " in r.text:
        r.text = r.text.replace("Open to relocation to San Francisco | ", ""); break
else:
    raise SystemExit("relocation text split across runs; edit the header by hand")
assert P[1].text == "Los Angeles, CA | 213-222-3707 | e@emmetreilly.com | emmetreilly.com", P[1].text

# 4. Company line: "30 million American consumers" -> "30 million consumers" (2026-12-08). Crosswalk's
#    public site says 30M worldwide, about 10M US; the US count is unconfirmed (docs/career-record.md).
old_co = "30 million American consumers."
for r in P[5].runs:
    if old_co in r.text:
        r.text = r.text.replace(old_co, "30 million consumers."); break
else:
    raise SystemExit("company line text split across runs; edit by hand")

kartel = [body(P[i]) for i in range(6, 12)]
starts = ["Brought", "Built Kartel Lookbook", "Managed Newell", "Main point of contact", "Designed a multi-agent", "Led GTM through"]
for t, s in zip(kartel, starts): assert t.startswith(s), (s, t[:40])
launch, lookbook, newell, prestige, agents, qf = kartel
for i, t in zip(range(6, 12), [newell, prestige, agents, qf, launch, lookbook]): set_text(P[i], t)

assert P[25].text.startswith("Demo Building"), P[25].text
set_text(P[25], "Customer Success · Enterprise Pilots · Use Case Definition · Consultative Sales · Demo Building · AI Agents · Claude Code", keep_bullet=False)
d.save(out)
