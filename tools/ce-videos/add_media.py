"""Put the training video (Wix-hosted) and the 'Hear This Error in Action' link on cognitive error page N.
Usage: python3 add_media.py N WIX_VIDEO_ID   (re-runnable; use none for WIX_VIDEO_ID when the video isn't made yet)"""
import sys, os, re, glob
n, vid = int(sys.argv[1]), sys.argv[2]
no_session = '--no-session' in sys.argv
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
path = glob.glob(os.path.join(root, f'members/cognitive-error-{n:02d}-*.html'))[0]
h = open(path, encoding='utf-8').read()
CSS = ('<style id="cevid">.cevid{margin:6px 0 16px}.cevid-k{font:bold .8rem system-ui,sans-serif;letter-spacing:1.5px;text-transform:uppercase;color:var(--navy);margin:0 0 6px}'
       '.cevid-f{position:relative;padding-top:56.25%;border:2px solid var(--gold);border-radius:8px;overflow:hidden;background:#12284c}'
       '.cevid-f video{position:absolute;inset:0;width:100%;height:100%;background:#12284c}'
       '.cectl{display:flex;justify-content:center;flex-wrap:wrap;gap:8px;margin:10px 0 4px}'
       '.cectl button{font:700 .95rem system-ui,sans-serif;cursor:pointer;border-radius:22px;border:1px solid var(--navy);background:#fff;color:var(--navy);padding:7px 14px}'
       '.cectl button.pri{background:var(--navy);color:#fff;min-width:7.5em}.cectl button:hover{border-color:var(--gold)}'
       '.hear .hrow{display:flex;gap:18px;align-items:center}.hear .hpic{flex:0 0 210px;line-height:0}.hear .hpic img{width:210px;height:auto;border:2px solid var(--gold);border-radius:8px}'
       '@media(max-width:560px){.hear .hrow{flex-direction:column;align-items:flex-start}.hear .hpic,.hear .hpic img{width:100%;flex-basis:auto}}'
       '.hear a.hbtn{display:inline-block;margin-top:10px;background:var(--gold);color:var(--navy);font:700 .95rem system-ui,sans-serif;text-decoration:none;border-radius:22px;padding:8px 18px}'
       '@media print{.cevid,.cectl{display:none}}</style>')
VIDEO = (f'<div class="cevid" id="cevid"><p class="cevid-k">Training video &middot; about 2 minutes</p>'
         f'<div class="cevid-f"><video controls playsinline preload="metadata" src="https://video.wixstatic.com/video/{vid}/file"></video></div>'
         '<div class="cectl"><button type="button" data-a="rew">&#9194; Back 10 sec</button><button type="button" data-a="pp" class="pri">&#9654; Play</button>'
         '<button type="button" data-a="stop">&#9632; Stop</button><button type="button" data-a="fwd">Forward 10 sec &#9193;</button></div></div>')
JS = ('<script id="cevid-js">(function(){var w=document.getElementById("cevid");if(!w)return;var v=w.querySelector("video"),b=w.querySelector("[data-a=pp]");'
      'function s(){b.innerHTML=v.paused?"&#9654; Play":"&#10074;&#10074; Pause"}["play","pause","ended"].forEach(function(e){v.addEventListener(e,s)});'
      'w.querySelector(".cectl").addEventListener("click",function(e){var t=e.target.closest("button");if(!t)return;var a=t.getAttribute("data-a");'
      'if(a==="pp"){v.paused?v.play():v.pause()}else if(a==="stop"){v.pause();v.currentTime=0}else if(a==="rew"){v.currentTime=Math.max(0,v.currentTime-10)}'
      'else if(a==="fwd"){v.currentTime=Math.min((v.duration||v.currentTime+10)-0.1,v.currentTime+10)}})})();</script>')
sdir = os.path.join(root, f'counselors/sessions/error-{n}')
pics = sorted(f for f in os.listdir(sdir) if f.lower().endswith('.jpg')) if os.path.isdir(sdir) else []
PIC = (f'<a class="hpic" href="../counselors/sessions/error-{n}/index.html"><img src="../counselors/sessions/error-{n}/{pics[0]}" '
       f'alt="The counselor and client in the counseling office" loading="lazy"></a>') if pics else ''
HEAR = (f'<div class="hear"><div class="hrow">{PIC}<div class="htxt"><b>&#127911; Hear This Error in Action</b><br>A short counseling scene showing this error being identified, challenged, and replaced, with a narrator who explains what the counselor is doing.'
        f'<br><a class="hbtn" href="../counselors/sessions/error-{n}/index.html">&#9654; Listen to the session</a></div></div></div>')
h = re.sub(r'<style id="cevid">.*?</style>', '', h, flags=re.S)
h = h.replace('</head>', CSS + '</head>', 1)
h = re.sub(r'<div class="cevid" id="cevid">.*?</div></div>', '', h, flags=re.S)
if vid != 'none':  # 'none' = no video yet; add only the session box
    h = re.sub(r'(<div class="back"><a href="cognitive-errors.html">&larr; The (?:Ten|Twelve) Cognitive Errors</a></div>)', r'\1' + VIDEO.replace('\\', '\\\\'), h, count=1)
if not no_session:
    h = re.sub(r'<div class="hear">.*?(?=\n?<div class="nextprev">)', HEAR, h, count=1, flags=re.S)
h = re.sub(r'<script id="cevid-js">.*?</script>', '', h, flags=re.S)
h = h.replace('</body>', JS + '</body>', 1)
open(path, 'w', encoding='utf-8').write(h)
print('updated', path)
