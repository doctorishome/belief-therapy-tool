"""Add each card's QR code to its existing downloadable PDFs (one-time job, Dec 2026).

The card pages got a printed QR code on Dec 24 2026 (tools/add_qr_codes.py). This script
puts the same code, at the same spot (top right of the first homework page, "My Plan
for Replacing"), onto the PDFs that were already built, without rebuilding them:
    <card>.pdf, <card>-Homework.pdf, and each topic's "All ... Cards and Homework" packet.

Cards built later get the code from their HTML automatically when the print_*_cards.py
scripts make their PDFs, so this script is only needed for PDFs made before Dec 24 2026.
Safe to run again: a PDF that already has the code is left alone.

    python3 tools/stamp_pdf_qr.py          (all)
    python3 tools/stamp_pdf_qr.py --check  (report only, change nothing)
"""
import html
import io
import re
import subprocess
import sys
from pathlib import Path

from pypdf import PdfReader, PdfWriter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from add_qr_codes import qr_svg  # noqa: E402
from add_share_buttons import SITE, card_files  # noqa: E402

QR = 38.0        # QR code size in points (about 0.53 inch; the PDFs have less room than the web print)
CAP_W = 75.6     # caption width in points (1.05 inch)
GAP = 4.5
BLOCK_W = CAP_W + GAP + QR
MARK = "Scan to open this card"


def page_words(pdf):
    """Words with boxes for every page, from pdftotext -bbox."""
    out = subprocess.run(["pdftotext", "-bbox", str(pdf), "-"], capture_output=True, text=True).stdout
    pages = []
    for chunk in out.split("<page ")[1:]:
        w, h = re.search(r'width="([\d.]+)" height="([\d.]+)"', chunk).groups()
        words = [
            (float(a), float(b), float(c), float(d), html.unescape(t))
            for a, b, c, d, t in re.findall(
                r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>', chunk)
        ]
        pages.append((float(w), float(h), words))
    return pages


def practicing_pages(pages):
    """Pages whose big heading starts 'My Plan for Replacing', with the top of the 'Homework' tag line."""
    found = []
    for i, (w, h, words) in enumerate(pages):
        for k in range(len(words) - 3):
            a, b, c, d = words[k:k + 4]
            if (a[4], b[4], c[4], d[4]) == ("My", "Plan", "for", "Replacing") and a[3] - a[1] > 14 and a[1] < 200:
                tag = [x for x in words if x[3] <= a[1] + 2 and 0 < a[1] - x[1] < 30]
                top = (min(x[1] for x in tag) if tag else a[1]) - 1
                found.append((i, top))
                break
    return found


def place(page, top):
    w, h, words = page
    left_margin = min(x[0] for x in words)
    right = w - left_margin
    left = right - BLOCK_W
    bottom = top + QR
    clash = [x[4] for x in words if x[2] > left - 6 and x[0] < right and x[3] > top and x[1] < bottom + 1]
    return left, clash


def overlay(w, h, left, top, short):
    from weasyprint import HTML

    url = SITE + "/card/" + short
    doc = f"""<html><head><style>
@page{{size:{w}pt {h}pt;margin:0}}body{{margin:0}}
.b{{position:absolute;left:{left}pt;top:{top}pt;width:{BLOCK_W}pt;display:flex;align-items:center;gap:{GAP}pt;
font:6pt/1.3 "Liberation Sans",Arial,Helvetica,sans-serif;color:#333;text-align:right}}
.b span{{width:{CAP_W}pt}}.b b{{display:block;font-size:6.4pt;color:#000;margin-bottom:1.5pt}}
.b svg{{display:block;width:{QR}pt;height:{QR}pt;flex:none}}</style></head><body><div class="b">
<span><b>Scan to open this card on your phone</b>{url.replace("https://www.", "").replace("/card/", "/card/<wbr>")}</span>{qr_svg(url)}</div></body></html>"""
    return PdfReader(io.BytesIO(HTML(string=doc).write_pdf())).pages[0]


def stamp(pdf, shorts, check=False):
    """shorts: the card short name for each homework page 1, in order (one for a card PDF)."""
    pages = page_words(pdf)
    if any(MARK in " ".join(x[4] for x in p[2]) for p in pages):
        return "already has it"
    spots = practicing_pages(pages)
    if len(spots) != len(shorts):
        return f"PROBLEM: found {len(spots)} 'My Plan for Replacing' pages, expected {len(shorts)}"
    plan = []
    for (i, top), short in zip(spots, shorts):
        left, clash = place(pages[i], top)
        if clash:
            return f"PROBLEM: page {i + 1} has text where the code would go: {' '.join(clash[:8])}"
        plan.append((i, left, top, short))
    if check:
        return "ok (not changed)"
    reader = PdfReader(str(pdf))
    writer = PdfWriter(clone_from=reader)
    for i, left, top, short in plan:
        w, h, _ = pages[i]
        writer.pages[i].merge_page(overlay(w, h, left, top, short))
    buf = io.BytesIO()
    writer.write(buf)
    pdf.write_bytes(buf.getvalue())
    return "stamped"


def lie_words(card_html):
    t = card_html.read_text(encoding="utf-8")
    m = re.search(r'<div class="tag">Homework.*?<h1>(.*?)</h1>', t, re.S)
    text = html.unescape(re.sub(r"<[^>]+>", " ", m.group(1)))
    return [x for x in re.findall(r"[A-Za-z]+", text.replace("My Plan for Replacing", ""))][:6]


def jobs():
    cards = list(card_files())
    by_folder = {}
    for path, short in cards:
        for pdf in (path.with_suffix(".pdf"), path.with_name(path.stem + "-Homework.pdf")):
            if pdf.exists():
                yield pdf, [short], None
        by_folder.setdefault(path.parent, []).append((path, short))
    for folder, items in by_folder.items():
        for packet in sorted(folder.glob("*All*Cards*Homework*.pdf")):
            items = sorted(items, key=lambda x: x[0].name)
            yield packet, [s for _, s in items], [p for p, _ in items]


def packet_order_ok(packet, card_paths):
    """Each homework page 1 must belong to its own card, in order."""
    pages = page_words(packet)
    spots = [i for i, _ in practicing_pages(pages)]
    plans = [i for i, p in enumerate(pages) if "My Plan for Replacing" in " ".join(x[4] for x in p[2])]
    if len(plans) != len(card_paths) or len(spots) != len(card_paths):
        return False
    for plan_i, spot_i, card in zip(plans, spots, card_paths):
        if not plan_i <= spot_i:
            return False
        text = " ".join(" ".join(x[4] for x in pages[j][2]) for j in (plan_i, plan_i + 1) if j < len(pages))
        words = re.findall(r"[A-Za-z]+", text)
        want = lie_words(card)
        if not any(words[k:k + len(want)] == want for k in range(len(words))):
            return False
    return True


def main():
    check = "--check" in sys.argv
    tally = {}
    for pdf, shorts, card_paths in jobs():
        if card_paths and not packet_order_ok(pdf, card_paths):
            result = "PROBLEM: packet cards not in the expected order"
        else:
            result = stamp(pdf, shorts, check)
        key = result.split(":")[0]
        tally[key] = tally.get(key, 0) + 1
        if result.startswith("PROBLEM"):
            print(pdf.relative_to(Path.cwd()) if pdf.is_relative_to(Path.cwd()) else pdf, "->", result, flush=True)
    print(tally)


if __name__ == "__main__":
    main()
