import docx,copy
from docx.shared import Twips
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
d=docx.Document('built.docx')
total=9792  # text width in twips (same as orig 2x4896)
for t in list(d.tables):
    data=[[c.text for c in r.cells] for r in t.rows]
    ncol=len(data[0])
    import re as _re
    mw=[max(len(w) for r in data for w in _re.split(r'\s+',r[i]) if w) for i in range(ncol)]
    mins=[min(m*115+200,3000) for m in mw]
    av=[sum(len(r[i]) for r in data)/len(data) for i in range(ncol)]
    av=[max(av[i],30) if all(not r[i].strip() for r in data[1:]) else av[i] for i in range(ncol)]
    rest=total-sum(mins); sa=sum(av)
    w=[int(mins[i]+rest*av[i]/sa) for i in range(ncol)]; w[-1]=total-sum(w[:-1])
    nt=d.add_table(rows=len(data),cols=ncol)
    nt.style=d.styles['Light Shading Accent 1']
    for i,r in enumerate(data):
        for j,txt in enumerate(r):
            c=nt.cell(i,j); c.width=Twips(w[j]); c.text=txt
            for p in c.paragraphs:
                p.paragraph_format.space_after=docx.shared.Pt(2)
    grid=nt._tbl.tblGrid
    for j,gc in enumerate(grid.findall(qn('w:gridCol'))): gc.set(qn('w:w'),str(w[j]))
    # header repeat
    trPr=nt.rows[0]._tr.get_or_add_trPr(); h=OxmlElement('w:tblHeader'); trPr.append(h)
    t._tbl.addnext(nt._tbl); t._tbl.getparent().remove(t._tbl)
from collections import Counter
print(Counter(p.style.name for p in d.paragraphs))
for p in d.paragraphs:
    if p.style.name in ('Body Text','First Paragraph','Compact'): p.style=d.styles['Normal']
    elif p.style.name in ('Block Text',): p.style=d.styles['Quote']
d.save('built.docx')
# make hyperlinks visible
from docx.enum.style import WD_STYLE_TYPE
from docx.shared import RGBColor
if 'Hyperlink' not in [s.name for s in d.styles]:
    hs=d.styles.add_style('Hyperlink',WD_STYLE_TYPE.CHARACTER)
    hs.font.color.rgb=RGBColor(0x05,0x63,0xC1); hs.font.underline=True
    hs.element.set(qn('w:styleId'),'Hyperlink')
d.save('built.docx')
# remove leftover pandoc paragraph styles; update header/footer text
for p in d.element.body.iter(qn('w:pStyle')):
    if p.get(qn('w:val')) in ('FirstParagraph','BodyText','Compact'):
        p.getparent().remove(p)
for sec in d.sections:
    for part in (sec.header, sec.footer):
        for t in part._element.iter(qn('w:t')):
            if t.text=='THE CAMPBELL MODEL': t.text='A CHRISTIAN INTEGRATED MODEL'
            if t.text=='Christian Model of Psychopathology and Belief-Based Counseling': t.text='A Christian Integrated Model of Psychopathology and Belief-Based Counseling'
d.save('built.docx')
