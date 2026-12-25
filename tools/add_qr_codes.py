"""Add a printed QR code to the homework of every belief card page.

Run after building or rebuilding cards (add_share_buttons.py runs it for you):
    python3 tools/add_qr_codes.py

The code is drawn right into each page as a small picture (inline SVG), so it does not
depend on any outside service. It sits at the top right of the first homework page
("My Plan for Replacing", beside the Homework line and the first heading line; Brian's
choice, Dec 25 2026) and shows ONLY on paper: on screen it is hidden. Scanning it
with a phone camera opens that same card through its short link, for example
https://www.beliefcounselor.com/card/psych-61 (see add_share_buttons.py for how the
short links work).

It takes no room on the page (it floats in the empty space beside the heading), so it
does not change where the printed pages break.

Needs the free "segno" package once:  python3 -m pip install segno

Safe to run again: it replaces the block it added before.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from add_share_buttons import SITE, card_files  # noqa: E402

START = "<!-- qr-code:start -->"
END = "<!-- qr-code:end -->"
HOMEWORK_TAG = '<div class="tag">Homework'

STYLE = (
    "<style>.hwqr-a{position:relative;height:0}.hwqr{display:none}"
    "@media print{.hwqr{display:flex;align-items:center;gap:5px;position:absolute;top:0;right:0;"
    "font:7.5px/1.3 Arial,Helvetica,sans-serif;color:#333;text-align:right}"
    ".hwqr span{width:1.1in}.hwqr b{display:block;font-size:8px;color:#000;margin-bottom:2px}"
    ".hwqr svg{display:block;width:.5in;height:.5in;flex:none}}</style>"
)


def qr_svg(url, border=2):
    import segno

    qr = segno.make(url, error="l", micro=False)  # low level keeps the code small (version 3); segno raises it when room allows
    svg = qr.svg_inline(border=border, omitsize=True, dark="#000", light="#fff")
    return svg.replace("<svg ", '<svg role="img" aria-label="QR code for this card" ', 1)


def qr_block(short):
    url = SITE + "/card/" + short
    caption = (
        "<span><b>Scan to open this card on your phone</b>"
        + url.replace("https://www.", "").replace("/card/", "/card/<wbr>") + "</span>"
    )
    return (
        START + STYLE + '<div class="hwqr-a"><div class="hwqr">' + caption + qr_svg(url)
        + "</div></div>" + END
    )


def strip_old(page):
    return re.sub(re.escape(START) + r".*?" + re.escape(END), "", page, flags=re.S)


def main():
    done = 0
    for path, short in card_files():
        page = strip_old(path.read_text(encoding="utf-8"))
        spots = [m.start() for m in re.finditer(re.escape(HOMEWORK_TAG), page)]
        if len(spots) < 2:
            print("skipped (no homework pages):", path)
            continue
        at = spots[0]
        page = page[:at] + qr_block(short) + page[at:]
        path.write_text(page, encoding="utf-8")
        done += 1
    print("QR code written to", done, "cards")


if __name__ == "__main__":
    main()
