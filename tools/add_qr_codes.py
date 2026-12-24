"""Add a printed QR code to the homework of every belief card page.

Run after building or rebuilding cards (add_share_buttons.py runs it for you):
    python3 tools/add_qr_codes.py

The code is drawn right into each page as a small picture (inline SVG), so it does not
depend on any outside service. It sits at the top right of the second homework page
("Practicing the Truth") and shows ONLY on paper: on screen it is hidden. Scanning it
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
    "@media print{.hwqr{display:flex;align-items:center;gap:7px;position:absolute;top:0;right:0;"
    "font:8.5px/1.3 Arial,Helvetica,sans-serif;color:#333;text-align:right}"
    ".hwqr span{width:1.05in}.hwqr b{display:block;font-size:9px;color:#000}"
    ".hwqr svg{display:block;width:.8in;height:.8in;flex:none}}</style>"
)


def qr_svg(url):
    import segno

    qr = segno.make(url, error="m", micro=False)
    svg = qr.svg_inline(border=4, omitsize=True, dark="#000", light="#fff")
    return svg.replace("<svg ", '<svg role="img" aria-label="QR code for this card" ', 1)


def qr_block(short):
    url = SITE + "/card/" + short
    caption = (
        "<span><b>Open this card on your phone</b>Scan with your phone’s camera to find "
        "the songs, recordings and Scriptures.<br>" + url.replace("https://www.", "") + "</span>"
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
            print("skipped (no second homework page):", path)
            continue
        at = spots[1]
        page = page[:at] + qr_block(short) + page[at:]
        path.write_text(page, encoding="utf-8")
        done += 1
    print("QR code written to", done, "cards")


if __name__ == "__main__":
    main()
