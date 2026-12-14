#!/usr/bin/env python3
"""Add a clickable Contents section to the front of the Model manual PDF.

Usage: python3 add_toc.py INPUT.pdf OUTPUT.pdf

Reads the PDF's existing bookmarks (chapters and their sub-headings), draws
Contents pages in the manual's own fonts and colors, puts them in front of
page 1, and makes every entry a link to its heading. Every page after the
Contents also gets a small "Back to Contents" link at the top right, in the
header line. Nothing else in the document changes. Run it again after any rebuild of the manual's PDF.
"""
import io
import sys

import pypdf
from pypdf.generic import (ArrayObject, DictionaryObject, FloatObject, NameObject,
                           NullObject, NumberObject)
from pypdf.generic import Fit
from reportlab.lib.colors import Color
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

FONTS = {
    "SerifBold": "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
    "Serif": "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf",
    "SerifItalic": "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf",
    "SansBold": "/usr/share/fonts/truetype/crosextra/Carlito-Bold.ttf",
}
for name, path in FONTS.items():
    pdfmetrics.registerFont(TTFont(name, path))

GREY = Color(0.392, 0.392, 0.392)
NAVY = Color(0.090, 0.212, 0.365)       # chapter heading color in the manual
HEAD2 = Color(0.122, 0.216, 0.325)      # sub-heading color in the manual
BLUE = Color(0.310, 0.506, 0.741)       # rule and subtitle blue
BLACK = Color(0, 0, 0)

W, H = 612, 792
LEFT, RIGHT = 61.3, 612 - 61.3
TOP, BOTTOM = 712, 66
NUM_W = 34          # room for the page number column
INDENT = 20

STYLE = {
    0: dict(font="SansBold", size=11.5, color=NAVY, lead=14.5, before=5.5, indent=0),
    1: dict(font="Serif", size=10.5, color=BLACK, lead=13.2, before=0, indent=INDENT),
}


def outline_entries(reader, max_depth=1):
    out = []

    def walk(items, depth):
        for it in items:
            if isinstance(it, list):
                if depth + 1 <= max_depth:
                    walk(it, depth + 1)
                continue
            out.append(dict(
                title=it.title.strip(),
                depth=depth,
                page=reader.get_destination_page_number(it),
                left=float(it.get("/Left") or LEFT),
                top=float(it.get("/Top") or H),
            ))

    walk(reader.outline, 0)
    return out


def wrap(text, font, size, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if pdfmetrics.stringWidth(trial, font, size) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    lines.append(cur)
    return lines


def layout(entries):
    """Place entries on pages. Returns list of pages, each a list of placed entries."""
    pages, cur, y = [], [], TOP - 44   # first page leaves room for the title
    for e in entries:
        s = STYLE[e["depth"]]
        x = LEFT + s["indent"]
        lines = wrap(e["title"], s["font"], s["size"], RIGHT - NUM_W - x)
        need = s["before"] + s["lead"] * len(lines)
        if y - need < BOTTOM:
            pages.append(cur)
            cur, y = [], TOP
        y -= s["before"]
        first = y
        y -= s["lead"] * len(lines)
        cur.append(dict(e, x=x, lines=lines, y0=first, y1=y, style=s))
    pages.append(cur)
    return pages


def header_footer(c):
    c.setFillColor(GREY)
    c.setFont("SerifBold", 9)
    c.drawCentredString(W / 2, 747.6, "A CHRISTIAN INTEGRATED MODEL")
    c.setFont("SerifItalic", 9)
    c.drawCentredString(W / 2, 38.5,
                        "A Christian Integrated Model of Psychopathology and Belief-Based Counseling")


def draw(pages, shift):
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=(W, H))
    links = []
    for pi, placed in enumerate(pages):
        header_footer(c)
        if pi == 0:
            c.setFillColor(NAVY)
            c.setFont("SansBold", 22)
            c.drawString(LEFT, TOP - 4, "Contents")
            c.setStrokeColor(BLUE)
            c.setLineWidth(1.2)
            c.line(LEFT, TOP - 14, RIGHT, TOP - 14)
            c.setFillColor(GREY)
            c.setFont("SerifItalic", 9.5)
            c.drawRightString(RIGHT, TOP - 4, "Click any topic to go to it.")
        for p in placed:
            s = p["style"]
            c.setFillColor(s["color"])
            c.setFont(s["font"], s["size"])
            y = p["y0"]
            for i, line in enumerate(p["lines"]):
                base = y - s["lead"] + (s["lead"] - s["size"]) / 2 + 2.5
                c.drawString(p["x"], base, line)
                if i == len(p["lines"]) - 1:
                    num = str(p["page"] + 1 + shift)
                    c.drawRightString(RIGHT, base, num)
                    # dot leaders between the text and the page number
                    start = p["x"] + pdfmetrics.stringWidth(line, s["font"], s["size"]) + 4
                    end = RIGHT - pdfmetrics.stringWidth(num, s["font"], s["size"]) - 4
                    c.setFont("Serif", s["size"])
                    dot = pdfmetrics.stringWidth(". ", "Serif", s["size"])
                    xx = start + (dot - (start % dot))
                    c.setFillColor(GREY)
                    while xx + dot <= end:
                        c.drawString(xx, base, ".")
                        xx += dot
                    c.setFillColor(s["color"])
                    c.setFont(s["font"], s["size"])
                y -= s["lead"]
            links.append(dict(toc_page=pi, rect=(p["x"] - 2, p["y1"] + 1, RIGHT + 2, p["y0"] - 0.5),
                              page=p["page"], left=p["left"], top=p["top"]))
        c.showPage()
    c.save()
    buf.seek(0)
    return buf, links


BACK_TEXT = "Back to Contents"
BACK_Y = 747.6      # same line as the running header


def add_link(writer, page, rect, target, left, top):
    annot = DictionaryObject({
        NameObject("/Type"): NameObject("/Annot"),
        NameObject("/Subtype"): NameObject("/Link"),
        NameObject("/Rect"): ArrayObject([FloatObject(v) for v in rect]),
        NameObject("/Border"): ArrayObject([NumberObject(0)] * 3),
        NameObject("/Dest"): ArrayObject([
            target.indirect_reference, NameObject("/XYZ"),
            FloatObject(left), FloatObject(top), NumberObject(0)]),
    })
    if "/Annots" not in page:
        page[NameObject("/Annots")] = ArrayObject()
    page["/Annots"].append(writer._add_object(annot))


def main(src, dst):
    reader = pypdf.PdfReader(src)
    entries = outline_entries(reader)
    pages = layout(entries)
    n = len(pages)
    toc_buf, links = draw(pages, n)
    toc = pypdf.PdfReader(toc_buf)

    writer = pypdf.PdfWriter(clone_from=reader)
    for i, pg in enumerate(toc.pages):
        writer.insert_page(pg, index=i)

    for L in links:
        add_link(writer, writer.pages[L["toc_page"]], L["rect"],
                 writer.pages[L["page"] + n], L["left"], L["top"])

    # "Back to Contents" at the top right of every page after the Contents.
    ob = io.BytesIO()
    c = canvas.Canvas(ob, pagesize=(W, H))
    c.setFillColor(BLUE)
    c.setFont("SansBold", 9)
    c.drawRightString(RIGHT, BACK_Y, BACK_TEXT)
    c.showPage()
    c.save()
    ob.seek(0)
    overlay = pypdf.PdfReader(ob).pages[0]
    tw = pdfmetrics.stringWidth(BACK_TEXT, "SansBold", 9)
    back_rect = (RIGHT - tw - 4, BACK_Y - 4, RIGHT + 4, BACK_Y + 10)
    for i in range(n, len(writer.pages)):
        page = writer.pages[i]
        page.merge_page(overlay)
        add_link(writer, page, back_rect, writer.pages[0], LEFT, H)

    # A "Contents" bookmark at the top of the sidebar outline.
    item_ref = writer.add_outline_item("Contents", 0, fit=Fit.xyz(left=LEFT, top=H, zoom=0))
    outlines = writer.get_outline_root()
    old_first = outlines.raw_get("/First")
    item = item_ref.get_object()          # added at the end; move it to the front
    prev_ref = item.raw_get("/Prev")
    prev = prev_ref.get_object()
    del prev[NameObject("/Next")]
    del item[NameObject("/Prev")]
    outlines[NameObject("/Last")] = prev_ref
    item[NameObject("/Next")] = old_first
    old_first.get_object()[NameObject("/Prev")] = item_ref
    outlines[NameObject("/First")] = item_ref

    # Open the document on the Contents page.
    writer._root_object[NameObject("/OpenAction")] = ArrayObject([
        writer.pages[0].indirect_reference, NameObject("/XYZ"),
        NullObject(), NullObject(), NumberObject(0)])

    with open(dst, "wb") as f:
        writer.write(f)
    print(f"{len(entries)} entries on {n} Contents page(s); {len(writer.pages)} pages total")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
