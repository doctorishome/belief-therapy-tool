#!/usr/bin/env python3
"""Make the Contents list in "When Expectations Go Wrong" clickable.

Usage: python3 add_contents_links.py INPUT.pdf OUTPUT.pdf

The article already has a printed Contents list (page 2). This script:
  * puts an invisible link over each Contents line that jumps to that
    section's heading (taken from the PDF's own bookmarks);
  * adds a small blue "Back to Contents" link at the top right of every page
    after the Contents page, which jumps back to the Contents heading.
Nothing else on the pages changes. Run it again after any rebuild of the PDF
(always on a copy that does not already have the links).
"""
import io
import re
import sys

import pdfplumber
import pypdf
from pypdf.generic import ArrayObject, DictionaryObject, FloatObject, NameObject, NumberObject
from reportlab.lib.colors import Color
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

pdfmetrics.registerFont(TTFont("SansBold", "/usr/share/fonts/truetype/crosextra/Carlito-Bold.ttf"))
BLUE = Color(0.310, 0.506, 0.741)   # same blue as the Back to Contents link in the Model manual
BACK_TEXT = "Back to Contents"
RIGHT = 612 - 72                    # the article's right text margin
BACK_Y = 750                        # baseline, in the top margin above the text

ENTRY = re.compile(r"^\W*(\d+)\.\s")


def bookmarks(reader):
    out = {}
    def walk(items):
        for it in items:
            if isinstance(it, list):
                walk(it)
                continue
            out[it.title.strip()] = (reader.get_destination_page_number(it),
                                     float(it.get("/Left") or 72), float(it.get("/Top") or 792))
    walk(reader.outline)
    return out


def add_link(writer, page, rect, target, left, top):
    annot = DictionaryObject({
        NameObject("/Type"): NameObject("/Annot"),
        NameObject("/Subtype"): NameObject("/Link"),
        NameObject("/Rect"): ArrayObject([FloatObject(v) for v in rect]),
        NameObject("/Border"): ArrayObject([NumberObject(0)] * 3),
        NameObject("/Dest"): ArrayObject([target.indirect_reference, NameObject("/XYZ"),
                                          FloatObject(left), FloatObject(top), NumberObject(0)]),
    })
    if "/Annots" not in page:
        page[NameObject("/Annots")] = ArrayObject()
    page["/Annots"].append(writer._add_object(annot))


def main(src, dst):
    reader = pypdf.PdfReader(src)
    marks = bookmarks(reader)
    if "Contents" not in marks:
        sys.exit("No 'Contents' bookmark found")
    toc_page, toc_left, toc_top = marks["Contents"]
    # section number -> bookmark, for the numbered top-level sections
    sections = {}
    for title, dest in marks.items():
        m = re.match(r"^(\d+)\.\s", title)
        if m:
            sections[int(m.group(1))] = (title, dest)

    # Find the Contents lines (bulleted "• N. Title") on the Contents page(s):
    # from the Contents heading until the first body heading.
    found = []
    with pdfplumber.open(src) as pdf:
        for pn in range(toc_page, min(toc_page + 3, len(pdf.pages))):
            page = pdf.pages[pn]
            ph = float(page.height)
            started = pn > toc_page
            for line in page.extract_text_lines():
                t = line["text"].strip()
                if not started:
                    started = t == "Contents"
                    continue
                if not t.startswith("•"):
                    if found and found[-1][0] == pn:
                        break          # end of the list
                    continue
                m = ENTRY.match(t)
                if not m:
                    continue
                found.append((pn, int(m.group(1)), t,
                              (86, ph - line["bottom"] - 3.5, 526, ph - line["top"] + 3.5)))

    writer = pypdf.PdfWriter(clone_from=reader)
    for pn, num, text, rect in found:
        title, (page, left, top) = sections[num]
        add_link(writer, writer.pages[pn], rect, writer.pages[page], left, top)
        print(f"page {pn + 1}: {text[:60]!r} -> page {page + 1} ({title[:40]})")

    # "Back to Contents" on every page after the last Contents page.
    ob = io.BytesIO()
    c = canvas.Canvas(ob, pagesize=(612, 792))
    c.setFillColor(BLUE)
    c.setFont("SansBold", 9)
    c.drawRightString(RIGHT, BACK_Y, BACK_TEXT)
    c.showPage()
    c.save()
    ob.seek(0)
    overlay = pypdf.PdfReader(ob).pages[0]
    tw = pdfmetrics.stringWidth(BACK_TEXT, "SansBold", 9)
    back_rect = (RIGHT - tw - 4, BACK_Y - 4, RIGHT + 4, BACK_Y + 10)
    last_toc = max(p for p, *_ in found)
    for i in range(last_toc + 1, len(writer.pages)):
        page = writer.pages[i]
        page.merge_page(overlay)
        add_link(writer, page, back_rect, writer.pages[toc_page], toc_left, toc_top)

    with open(dst, "wb") as f:
        writer.write(f)
    print(f"{len(found)} Contents links; Back to Contents on pages {last_toc + 2}-{len(writer.pages)}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
