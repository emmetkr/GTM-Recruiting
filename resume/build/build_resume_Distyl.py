# Distyl AI Strategist resume. 2026-12-04, v3 (Emmet: "base it on the Sierra one").
# The Sierra SE resume of record (resume/master/Emmet_Reilly_Resume_SE.docx), word for word, with two
# changes only: Kartel bullets reordered so the customer-engagement work leads (Newell, then
# Prestige/Holley, then Qualified Founders), and Skills led by Consultative Sales, Use Case
# Definition and Customer Success (Emmet, 2026-12-04). No bullet text is rewritten.
# Usage: python3 build_resume_Distyl.py ../master/Emmet_Reilly_Resume_SE.docx <out.docx>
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

kartel = [body(P[i]) for i in range(6, 12)]
starts = ["Brought", "Built Kartel Lookbook", "Managed Newell", "Main point of contact", "Designed a multi-agent", "Led GTM through"]
for t, s in zip(kartel, starts): assert t.startswith(s), (s, t[:40])
launch, lookbook, newell, prestige, agents, qf = kartel
for i, t in zip(range(6, 12), [newell, prestige, qf, agents, launch, lookbook]): set_text(P[i], t)

assert P[25].text.startswith("Demo Building"), P[25].text
set_text(P[25], "Consultative Sales · Use Case Definition · Customer Success · Enterprise Pilots · Demo Building · AI Agents · Claude Code", keep_bullet=False)
d.save(out)
