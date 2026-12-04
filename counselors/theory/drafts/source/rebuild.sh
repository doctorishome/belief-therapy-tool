set -e
cd /home/claude/model
pandoc new.md -f markdown+smart -o built.docx --reference-doc=orig.docx
python3 post.py >/dev/null
python3 - <<'P'
import docx,re
qs=[l[2:].strip() for l in open('new.md') if l.startswith('> ') and len(l)>5]
d=docx.Document('built.docx')
def norm(s): return re.sub(r'[\W_]+','',s)[:60]
keys={norm(q) for q in qs}
n=0
for p in d.paragraphs:
    if norm(p.text) in keys: p.style=d.styles['Quote'];n+=1
print('quotes',n,len(qs))
d.save('built.docx')
P
SK=/root/.claude/skills/synced/ea4870ac-f4a3-46c6-a59d-20d4f952e9cb_c7add960-5235-4ccf-b8af-01e66d8eda85/docx; zip -d built.docx '*/' >/dev/null 2>&1 || true
python3 $SK/scripts/office/soffice.py --headless --convert-to pdf built.docx >/dev/null 2>&1; pdfinfo built.pdf | grep Pages
