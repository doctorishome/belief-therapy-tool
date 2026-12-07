"""Build the 'Hear This Error in Action' page for cognitive error N.
Usage: python3 build_session.py N "Error Name" ClientName picture.jpg script.json audio.mp3 "alt text" "listen1|listen2|..."
script.json: [[speaker, text], ...] with speaker N (narrator), C (counselor), P (client)."""
import sys, os, json, re, subprocess, shutil, html
n, name, client, pic, scr, mp3, alt, listen = sys.argv[1:9]
n = int(n)
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
tpl = open(os.path.join(root, 'counselors/sessions/guideline-15/index.html'), encoding='utf-8').read()
slug = open(os.path.join(root, 'members')).name if False else None
page = [f for f in os.listdir(os.path.join(root, 'members')) if f.startswith(f'cognitive-error-{n:02d}-')][0]
out = os.path.join(root, f'counselors/sessions/error-{n}')
os.makedirs(out, exist_ok=True)
for f in os.listdir(out):
    if f.startswith('part') and f.endswith('.mp3'):
        os.remove(os.path.join(out, f))
img = client.lower() + '.jpg'
shutil.copy(pic, os.path.join(out, img))
# split audio into 90-second parts
dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', mp3], capture_output=True, text=True).stdout)
seg = []
k = 0
while k * 90 < dur:
    p = os.path.join(out, f'part{k}.mp3')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(k * 90), '-t', '90', '-i', mp3, '-b:a', '192k', p], check=True)
    seg.append([f'part{k}.mp3', round(k * 90.0, 3)])
    k += 1
# real offsets from actual part durations
off = 0.0
for s in seg:
    s[1] = round(off, 3)
    off += float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', os.path.join(out, s[0])], capture_output=True, text=True).stdout)
total = round(off, 2)
L = json.load(open(scr))
def fmt(t):
    t = html.escape(t, quote=False)
    t = re.sub(r'"([^"]*)"', '“\\1”', t).replace("'", '’')
    t = re.sub(r'\[([^\]]+)\]', r'<i class="dir">[\1]</i>', t)
    return t
cls = {'N': ('nar', 'Narrator'), 'C': ('cou', 'Counselor'), 'P': ('lin', client)}
body = '\n'.join(f'<p class="{cls[s][0]}"><b>{cls[s][1]}:</b> {fmt(t)}</p>' for s, t in L)
h = tpl
h = h.replace('Hear Guideline 15 in Action', 'Hear This Error in Action')
h = h.replace('href="../../guidelines.html">&larr; Back to the Guidelines', f'href="../../../members/{page}">&larr; Back to {html.escape(name)}')
h = re.sub(r'<p class="sub">.*?</p>', f'<p class="sub">Cognitive Error {n}: {html.escape(name)} &middot; about {round(total/60)} minutes</p>', h)
h = h.replace('A dramatized third session', 'A dramatized session')
h = re.sub(r'<img src="rick.jpg"[^>]*>', f'<img src="{img}" class="on" data-k="main" alt="{html.escape(alt)}">', h)
h = re.sub(r'<div class="cap" id="cap">.*?</div>', f'<div class="cap" id="cap">Cognitive Error {n}: {html.escape(name)}</div>', h)
h = re.sub(r'max="\d+"', f'max="{int(total)}"', h)
h = re.sub(r'<ul class="listen">.*?</ul>', '<ul class="listen">\n' + '\n'.join(f'<li>{html.escape(x)}</li>' for x in listen.split('|')) + '\n</ul>', h, flags=re.S)
h = re.sub(r'<div class="script">.*?</div>\n<div class="foot">', '<div class="script">\n' + body + '\n</div>\n<div class="foot">', h, flags=re.S)
h = re.sub(r'const SEG=\[.*?\],TOTAL=[0-9.]+;', 'const SEG=' + json.dumps(seg) + f',TOTAL={total};', h)
open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(h)
print('built', out, seg, total)
