"""Slides for the Ten Cognitive Errors HeyGen videos (same look as the Guideline videos).
Usage: python3 make_slides.py 1   -> counselors/videos/ce1/*.jpg"""
import sys, os, json, textwrap
from PIL import Image, ImageDraw, ImageFont

W, H = 1920, 1080
NAVY1, NAVY2 = (18, 40, 76), (29, 58, 107)
CREAM, GOLD, INK, WHITE = (250, 246, 236), (201, 162, 39), (24, 38, 64), (255, 255, 255)
FD = '/usr/share/fonts/truetype/liberation/'
def F(style, size):
    name = {'r': 'LiberationSerif-Regular.ttf', 'b': 'LiberationSerif-Bold.ttf',
            'i': 'LiberationSerif-Italic.ttf', 'bi': 'LiberationSerif-BoldItalic.ttf'}[style]
    return ImageFont.truetype(FD + name, size)

def base(dark):
    if dark:
        im = Image.new('RGB', (W, H), NAVY1)
        px = im.load()
        top = Image.linear_gradient('L').resize((W, H))
        grad = Image.new('RGB', (W, H), NAVY2)
        im = Image.composite(grad, im, Image.blend(top, top.transpose(Image.ROTATE_90).resize((W, H)), .5))
    else:
        im = Image.new('RGB', (W, H), CREAM)
    d = ImageDraw.Draw(im)
    d.rectangle([36, 36, W - 37, H - 37], outline=GOLD, width=3)
    return im, d

def spaced(s):
    return ' '.join(s.upper())

def ctext(d, y, s, font, fill, spacing=0):
    w = d.textlength(s, font=font) if not spacing else sum(d.textlength(c, font=font) for c in s) + spacing * (len(s) - 1)
    x = (W - w) / 2
    if not spacing:
        d.text((x, y), s, font=font, fill=fill)
    else:
        for c in s:
            d.text((x, y), c, font=font, fill=fill); x += d.textlength(c, font=font) + spacing

def wrap(d, s, font, maxw):
    words, lines, cur = s.split(), [], ''
    for w_ in words:
        t = (cur + ' ' + w_).strip()
        if d.textlength(t, font=font) <= maxw: cur = t
        else: lines.append(cur); cur = w_
    lines.append(cur); return lines

def block(d, y, s, font, fill, maxw=1500, lh=1.3):
    for line in wrap(d, s, font, maxw):
        ctext(d, y, line, font, fill); y += int(font.size * lh)
    return y

def footer(d, dark, text='BELIEF COUNSELING · THE TWELVE COGNITIVE ERRORS'):
    ctext(d, H - 100, text, F('r', 26), GOLD, spacing=5)

def height(d, s, font, maxw=1500, lh=1.3):
    return len(wrap(d, s, font, maxw)) * int(font.size * lh)

def slide(kind, data, path):
    dark = kind in ('title', 'navy', 'end')
    im, d = base(dark)
    main = WHITE if dark else INK
    if kind in ('title', 'end'):
        y = 380
        ctext(d, y, data['eyebrow'], F('r', 34), GOLD, spacing=8); y += 80
        y = block(d, y, data['title'], F('b', 92), WHITE); y += 30
        d.line([(W/2 - 90, y), (W/2 + 90, y)], fill=GOLD, width=4); y += 50
        if data.get('sub'): block(d, y, data['sub'], F('i', 44), (225, 230, 240))
        footer(d, dark)
    elif kind in ('navy', 'cream'):
        heads = data['head']; lines = data['lines']
        fs = data.get('size', 54)
        f = F('i' if data.get('italic') else 'r', fs)
        tot = 90 + sum(height(d, l, f) + 26 for l in lines)
        y = (H - tot) / 2 - 20
        ctext(d, y, heads, F('b', 36), GOLD if dark else NAVY1, spacing=8); y += 90
        for l in lines:
            col = main
            if l.startswith('*'): l = l[1:]; col = GOLD
            y = block(d, y, l, F('b', fs) if col == GOLD else f, col) + 26
        footer(d, dark, data.get('foot', 'BELIEF COUNSELING · THE TWELVE COGNITIVE ERRORS'))
    im.save(path, quality=90)

if __name__ == '__main__':
    n = int(sys.argv[1])
    spec = json.load(open(os.path.join(os.path.dirname(__file__), f'ce{n}.json')))
    out = os.path.join(os.path.dirname(__file__), '..', '..', 'counselors', 'videos', f'ce{n}')
    os.makedirs(out, exist_ok=True)
    for i, s in enumerate(spec, 1):
        p = os.path.join(out, f'CE{n}-{i:02d}-{s["name"]}.jpg')
        slide(s['kind'], s, p); print(p, os.path.getsize(p))
