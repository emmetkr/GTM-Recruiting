import docx, copy, re
from docx.shared import Pt, RGBColor
from docx.text.paragraph import Paragraph
md=open("application-PMMAgents.md").read().split("## To check before submitting")[0]
parts=re.split(r"^## (.+)$", md, flags=re.M)[1:]
qa=[(parts[i].strip(),[x.strip() for x in parts[i+1].strip().split("\n\n") if x.strip()]) for i in range(0,len(parts),2)]
d=docx.Document("/private/tmp/claude-501/-Users-emmetreilly-Desktop-job-search/a417ab28-aaac-46fc-8f58-242d85cce760/scratchpad/resume_src.docx")
hdr=[p for p in d.paragraphs if p.text=="EXPERIENCE"][0]
def run(p,t,bold=False,size=10.5):
    t=t.replace("'","’")
    r=p.add_run(t); r.bold=bold; r.font.size=Pt(size); r.font.name="Carlito"; r.font.color.rgb=RGBColor(0,0,0)
nm=d.add_paragraph(); nm.paragraph_format.space_after=Pt(0)
h=copy.deepcopy(hdr._p); nm._p.addnext(h); hp=Paragraph(h,nm._parent)
nm._p.getparent().remove(nm._p); hp.paragraph_format.page_break_before=True; hp.paragraph_format.space_before=Pt(0)
for r in hp.runs[1:]: r._r.getparent().remove(r._r)
hp.runs[0].text="APPLICATION QUESTIONS: PRODUCT MARKETING, AGENTS"
for q,ans in qa:
    qp=d.add_paragraph(); run(qp,q,True,11); f=qp.paragraph_format; f.space_before=Pt(6); f.space_after=Pt(3); f.keep_with_next=True
    for a in ans:
        ap=d.add_paragraph(); run(ap,a,size=10); ap.paragraph_format.space_after=Pt(3)
d.save("Emmet_Reilly_Resume_ElevenLabs_PMMAgents.docx")

# ---- work samples (added 2026-12-02) ----
import docx.opc.constants as C
from docx.oxml.shared import OxmlElement, qn
d=docx.Document("Emmet_Reilly_Resume_ElevenLabs_PMMAgents.docx")
hdr=[p for p in d.paragraphs if p.text=="EXPERIENCE"][0]
def link(p,url,text):
    rid=p.part.relate_to(url,C.RELATIONSHIP_TYPE.HYPERLINK,is_external=True)
    h=OxmlElement('w:hyperlink'); h.set(qn('r:id'),rid)
    r=OxmlElement('w:r'); rp=OxmlElement('w:rPr')
    for tag,val in (('w:rFonts',None),('w:color','1F4E9A'),("w:sz","20"),('w:u','single')):
        e=OxmlElement(tag)
        if tag=='w:rFonts': e.set(qn('w:ascii'),'Carlito'); e.set(qn('w:hAnsi'),'Carlito')
        else: e.set(qn('w:val'),val)
        rp.append(e)
    r.append(rp); t=OxmlElement('w:t'); t.text=text; t.set(qn('xml:space'),'preserve'); r.append(t); h.append(r); p._p.append(h)
last=d.paragraphs[-1]
h2=copy.deepcopy(hdr._p); last._p.addnext(h2); hp=Paragraph(h2,last._parent)
for r in hp.runs[1:]: r._r.getparent().remove(r._r)
hp.runs[0].text="WORK SAMPLES"
S=[("https://kartel.ai","kartel.ai"," - I built everything on this site myself: the positioning, copy, design, code, videos, product demo and case studies"),
   ("https://lookbook.kartel.ai/decks/kartel-x-gap-2026-10-29-e484/index.html","Gap pitch deck"," - the deck I built for Gap's CMO"),
   ("https://kartel.ai/cse/case-studies","kartel.ai/cse/case-studies"," - the customer case study pages I made and shared with clients"),
   ("https://kartel.ai/customers/newell/readout","Newell Brands pilot readout"," - the six-month readout I wrote (password: NewellKartel)"),
   ("https://emmetreilly.com","emmetreilly.com"," - my site, with my Meeple voice agent built on ElevenLabs Agents")]
anchor=hp
for url,txt,rest in S:
    p=d.add_paragraph(); anchor._p.addnext(p._p); anchor=p
    link(p,url,txt); run(p,rest,size=10); p.paragraph_format.space_after=Pt(2)
d.save("Emmet_Reilly_Resume_ElevenLabs_PMMAgents.docx")
