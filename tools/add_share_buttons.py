"""Add the "Share this information" email button to every belief card page.

Run after building or rebuilding cards:
    python3 tools/add_share_buttons.py            (all cards)
    python3 tools/add_share_buttons.py --list     (print short path -> card URL, for Wix redirects)

The button is a plain mailto link written straight into the page (no script), so the
visitor's own email program opens with the lie, the truth, the key verse, a short
beliefcounselor.com link back to the card, and a link to The Process page.

Each short link (for example https://www.beliefcounselor.com/card/psych-61) works like this:
one Wix group redirect sends every beliefcounselor.com/card/... address to the same name
under this repository's card/ folder, and this script writes a small forwarding page there
(card/psych-61.html) that opens the real card. New cards need nothing in Wix: just run this
script and push.

It also runs add_qr_codes.py, which puts the printed QR code on each card's homework.

Cards that are also on beliefcounselor.com (listed in tools/site-card-urls.json, card short name ->
the end of its address on the site) get three more things, so Google and visitors use the site's copy:
- the short link page (card/...) opens the card on beliefcounselor.com instead of GitHub;
- the GitHub card page gets a "canonical" link to the site's copy and, when someone opens it on
  github.io, sends them there (add ?stay=1 to the GitHub address to read the old copy; printing
  and PDF building from the files here are not affected);
- site/card-site-links.js is rebuilt; the belief list pages load it, and it opens the site's copy
  when someone clicks a GitHub card link.
A new card that is not on the site yet keeps working the old way until it is added to that file.

Safe to run again: it replaces the block it added before.
"""
import html
import json
import re
import sys
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
CARDS = ROOT / "belief-cards"
SITE = "https://www.beliefcounselor.com"
PAGES = "https://doctorishome.github.io/belief-therapy-tool/"
PROCESS = SITE + "/overview"
DISCLAIMER = "This educational resource is not a diagnosis or a substitute for professional care."
SUBJECT = "Belief Counseling information you may find helpful"
MARK = "<!-- ============ CARD ============ -->"
OLD_MARK = '<div class="card belief">'  # older Psychological cards (1-30) have no CARD comment
START = "<!-- share-button:start -->"
END = "<!-- share-button:end -->"
MAX_HREF = 1900
SITE_MAP_FILE = ROOT / "tools" / "site-card-urls.json"
SITE_MAP = json.loads(SITE_MAP_FILE.read_text(encoding="utf-8")) if SITE_MAP_FILE.exists() else {}
HEAD_START = "<!-- site-copy:start -->"
HEAD_END = "<!-- site-copy:end -->"
LIST_SCRIPT = '<script src="https://doctorishome.github.io/belief-therapy-tool/site/card-site-links.js?v=1"></script>'


def site_url(short):
    slug = SITE_MAP.get(short)
    return SITE + "/belief-cards/" + slug if slug else None

PREFIX = {
    "Belief": "spiritual",
    "Psych": "psych",
    "Bio": "bio",
    "Core": "core",
    "Inter": "inter",
    "Marriage": "marriage",
    "Socio": "socio",
    "Cult": "culture",
}
NAME = re.compile(r"^(%s)-(\d+)-.*\.html$" % "|".join(PREFIX))

STYLE = (
    "<style>.emailshare{margin:10px 0 14px;font:14px/1.3 Arial,Helvetica,sans-serif;display:flex;flex-wrap:wrap;gap:10px}"
    ".emailshare-btn{display:inline-flex;align-items:center;gap:6px;color:#1e3556;text-decoration:none;"
    "border:1px solid #c4b48a;background:#fffdf8;border-radius:999px;padding:5px 12px}"
    ".emailshare-btn:hover{border-color:#a8864f;color:#a8864f}.emailshare-btn svg{display:block}"
    "@media print{.emailshare{display:none !important}}</style>"
)
ICON = (
    '<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" aria-hidden="true" '
    'focusable="false"><rect x="3" y="5" width="18" height="14" rx="1.5" fill="none" stroke="currentColor" '
    'stroke-width="1.7"/><path d="M4 7l8 6 8-6" fill="none" stroke="currentColor" stroke-width="1.7"/></svg>'
)


PLAY = (
    '<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" aria-hidden="true" '
    'focusable="false"><circle cx="12" cy="12" r="9" fill="none" stroke="currentColor" stroke-width="1.7"/>'
    '<path d="M10 8.5v7l6-3.5z" fill="currentColor"/></svg>'
)


def plain(fragment):
    text = re.sub(r"<[^>]+>", "", fragment)
    return re.sub(r"\s+", " ", html.unescape(text)).strip()


def first(pattern, text):
    m = re.search(pattern, text, re.S)
    return plain(m.group(1)) if m else ""


def card_files():
    for path in sorted(CARDS.rglob("*.html")):
        m = NAME.match(path.name)
        if m and "Homework" not in path.name:
            yield path, PREFIX[m.group(1)] + "-" + str(int(m.group(2)))


def build_body(lie, truth, verse, link):
    body = "I pray that this Belief Counseling information might be helpful:"
    body += '\n\nThe lie: "' + lie + '"'
    if truth:
        body += "\n\nThe truth: " + truth
    if verse:
        body += "\n\nScripture: " + verse
    body += "\n\nRead more here:\n" + link
    body += "\n\nFor a general overview of Belief Counseling, see:\n" + PROCESS
    body += "\n\n" + DISCLAIMER
    return body


def mailto(body):
    return "mailto:?subject=" + quote(SUBJECT, safe="") + "&body=" + quote(body, safe="")


def share_block(page, short):
    anchor = MARK if MARK in page else OLD_MARK
    card = page.split(anchor, 1)[1] if anchor in page else page
    lie = first(r"<h1[^>]*>(.*?)</h1>", card).strip("“”\"' ")
    truth = first(r'<p class="truth">(.*?)</p>', card)
    keybox = re.search(r'<div class="key">(.*?)</div>', card, re.S)
    keybox = keybox.group(1) if keybox else ""
    ref = first(r'<span class="ref">(.*?)</span>', keybox)
    words = plain(re.sub(r'<span class="ref">.*?</span>', "", keybox, flags=re.S))
    words = words.strip(" .").strip("\u201c\u201d\" ").rstrip(".")
    verse = ("“" + words + "”" + (" " + ref if ref else "")) if words else ""
    link = SITE + "/card/" + short
    href = mailto(build_body(lie, truth, verse, link))
    if len(href) > MAX_HREF:
        href = mailto(build_body(lie, truth, "", link))
    if not lie:
        raise ValueError("no belief heading found")
    return (
        START + STYLE
        + '<p class="emailshare noprint"><a class="emailshare-btn" target="_top" href="'
        + html.escape(href, quote=True)
        + '" aria-label="Share this information by email">' + ICON + " Share this information</a>"
        + '<a class="emailshare-btn" href="' + PROCESS + '" target="_blank" rel="noopener" '
        + 'aria-label="Overview of Belief Counseling (videos open in a new tab)">' + PLAY
        + " Overview of Belief Counseling</a></p>"
        + END + "\n"
    )


STUB = """<!doctype html><html lang="en"><head><meta charset="utf-8">
<title>Belief Counseling card</title>
<meta name="robots" content="noindex">
<meta http-equiv="refresh" content="0; url={url}">
<link rel="canonical" href="{url}">
<script>location.replace("{url}");</script>
</head><body><p>Opening the card&hellip; If it does not open, <a href="{url}">click here</a>.</p></body></html>
"""


def write_stub(short, path):
    url = site_url(short) or (PAGES + path.relative_to(ROOT).as_posix())
    out = ROOT / "card" / (short + ".html")
    out.parent.mkdir(exist_ok=True)
    out.write_text(STUB.format(url=url), encoding="utf-8")
    # Folder copy too, so the address works with or without ".html" on every web host.
    folder = ROOT / "card" / short
    folder.mkdir(exist_ok=True)
    (folder / "index.html").write_text(STUB.format(url=url), encoding="utf-8")


def site_copy_head(page, short):
    """Point Google and github.io visitors to the card's copy on beliefcounselor.com."""
    page = re.sub(re.escape(HEAD_START) + r".*?" + re.escape(HEAD_END) + r"\n?", "", page, flags=re.S)
    url = site_url(short)
    if not url:
        return page
    block = (
        HEAD_START + '<link rel="canonical" href="' + url + '">'
        + '<script>if(location.hostname==="doctorishome.github.io"&&window.top===window&&!/[?&]stay=1/.test(location.search))'
        + 'location.replace("' + url + '");</script>' + HEAD_END + "\n"
    )
    m = re.search(r"<head[^>]*>", page)
    if not m:
        return page
    return page[:m.end()] + block + page[m.end():]


def write_list_links():
    """Rebuild site/card-site-links.js and make sure every belief list page loads it."""
    files = {}
    for path, short in card_files():
        if short in SITE_MAP:
            files[path.relative_to(CARDS).as_posix()] = SITE_MAP[short]
    js = (
        "/* Opens belief cards on beliefcounselor.com instead of the old GitHub copies.\n"
        "   Made by tools/add_share_buttons.py from tools/site-card-urls.json. */\n"
        "(function(){var M=" + json.dumps(files, ensure_ascii=False, separators=(",", ":"), sort_keys=True) + ";\n"
        "var P='https://doctorishome.github.io/belief-therapy-tool/belief-cards/',S='https://www.beliefcounselor.com/belief-cards/';\n"
        "function fix(a){var h=a&&a.getAttribute&&a.getAttribute('href');if(!h||h.indexOf(P)!==0)return;var k=h.slice(P.length).split('#')[0].split('?')[0];try{k=decodeURIComponent(k)}catch(e){}if(M[k])a.setAttribute('href',S+M[k]);}\n"
        "function all(){var l=document.querySelectorAll('a[href]');for(var i=0;i<l.length;i++)fix(l[i]);}\n"
        "document.addEventListener('click',function(e){var a=e.target&&e.target.closest&&e.target.closest('a[href]');if(a)fix(a);},true);\n"
        "if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',all);else all();})();\n"
    )
    (ROOT / "site" / "card-site-links.js").write_text(js, encoding="utf-8")
    n = 0
    for lst in sorted((ROOT / "belief-lists").glob("*.html")):
        page = lst.read_text(encoding="utf-8")
        page = re.sub(r'<script src="[^"]*site/card-site-links\.js[^"]*"></script>\n?', "", page)
        page = page.replace("</body>", LIST_SCRIPT + "</body>", 1) if "</body>" in page else page + LIST_SCRIPT
        lst.write_text(page, encoding="utf-8")
        n += 1
    print("card links on the site:", len(files), "cards;", n, "list pages load site/card-site-links.js")


def strip_old(page):
    page = re.sub(re.escape(START) + r".*?" + re.escape(END) + r"\n?", "", page, flags=re.S)
    page = re.sub(r'<p class="emailshare noprint">.*?</p>\n?', "", page, flags=re.S)
    page = re.sub(r'<script src="[^"]*site/email-share\.js[^"]*"></script>\n?', "", page)
    return page


def main():
    if "--list" in sys.argv:
        for path, short in card_files():
            print("/card/" + short + "\t" + (site_url(short) or PAGES + path.relative_to(ROOT).as_posix()))
        return
    done = 0
    for path, short in card_files():
        page = strip_old(path.read_text(encoding="utf-8"))
        anchor = MARK if MARK in page else OLD_MARK
        if anchor not in page:
            print("skipped (no card marker):", path)
            continue
        page = page.replace(anchor, share_block(page, short) + anchor, 1)
        page = site_copy_head(page, short)
        path.write_text(page, encoding="utf-8")
        write_stub(short, path)
        done += 1
    print("share button written to", done, "cards")
    write_list_links()
    add_qr_codes_too()


def add_qr_codes_too():
    """Rebuilding a card also removes its printed QR code, so put it back here."""
    try:
        import segno  # noqa: F401
    except ImportError:
        print("QR codes NOT updated. Run:  python3 -m pip install segno   then:  python3 tools/add_qr_codes.py")
        return
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import add_qr_codes
    add_qr_codes.main()


if __name__ == "__main__":
    main()
