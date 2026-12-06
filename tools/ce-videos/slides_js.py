"""Print a JS snippet that draws the slides for error N on canvases in the HeyGen page
and puts them into the Media upload input. Usage: python3 slides_js.py 1 > out.js"""
import sys, json, os
n = int(sys.argv[1])
spec = json.load(open(os.path.join(os.path.dirname(__file__), f'ce{n}.json')))
JS = r"""
const SPEC=__SPEC__, N=__N__;
const W=1920,H=1080,GOLD='#c9a227',INK='#182640',NAVY='#12284c',WHITE='#ffffff',CREAM='#faf6ec';
const FF="'Times New Roman', Times, 'Liberation Serif', serif";
function font(st,sz){return (st==='i'?'italic ':st==='b'?'bold ':st==='bi'?'italic bold ':'')+sz+'px '+FF;}
function wrap(c,s,maxw){const w=s.split(' ');const L=[];let cur='';for(const x of w){const t=(cur+' '+x).trim();if(c.measureText(t).width<=maxw)cur=t;else{L.push(cur);cur=x;}}L.push(cur);return L;}
function ctext(c,y,s,f,col,sp){c.font=f;c.fillStyle=col;c.textBaseline='top';if(!sp){c.fillText(s,(W-c.measureText(s).width)/2,y);return;}let tw=0;for(const ch of s)tw+=c.measureText(ch).width+sp;tw-=sp;let x=(W-tw)/2;for(const ch of s){c.fillText(ch,x,y);x+=c.measureText(ch).width+sp;}}
function block(c,y,s,f,col,maxw=1500,lh=1.3){c.font=f;const sz=parseInt(f.match(/(\d+)px/)[1]);for(const l of wrap(c,s,maxw)){ctext(c,y,l,f,col);y+=Math.round(sz*lh);}return y;}
function hgt(c,s,f,maxw=1500,lh=1.3){c.font=f;const sz=parseInt(f.match(/(\d+)px/)[1]);return wrap(c,s,maxw).length*Math.round(sz*lh);}
function draw(s){const cv=document.createElement('canvas');cv.width=W;cv.height=H;const c=cv.getContext('2d');const dark=['title','navy','end'].includes(s.kind);
 if(dark){const g=c.createLinearGradient(0,0,W,H);g.addColorStop(0,'#12284c');g.addColorStop(1,'#1d3a6b');c.fillStyle=g;}else c.fillStyle=CREAM;c.fillRect(0,0,W,H);
 c.strokeStyle=GOLD;c.lineWidth=3;c.strokeRect(37.5,37.5,W-75,H-75);
 const main=dark?WHITE:INK;const foot=s.foot||'BELIEF COUNSELING · THE TWELVE COGNITIVE ERRORS';
 if(s.kind==='title'||s.kind==='end'){let y=380;ctext(c,y,s.eyebrow,font('r',34),GOLD,8);y+=80;y=block(c,y,s.title,font('b',92),WHITE);y+=30;c.strokeStyle=GOLD;c.lineWidth=4;c.beginPath();c.moveTo(W/2-90,y);c.lineTo(W/2+90,y);c.stroke();y+=50;if(s.sub)block(c,y,s.sub,font('i',44),'#e1e6f0');}
 else{const fs=s.size||54;const f=font(s.italic?'i':'r',fs);let tot=90;for(const l of s.lines)tot+=hgt(c,l.replace(/^\*/,''),f)+26;let y=(H-tot)/2-20;
  if(s.head)ctext(c,y,s.head,font('b',36),dark?GOLD:NAVY,8);y+=90;
  for(let l of s.lines){let col=main,ff=f;if(l.startsWith('*')){l=l.slice(1);col=GOLD;ff=font('b',fs);}y=block(c,y,l,ff,col)+26;}}
 ctext(c,H-100,foot,font('r',26),GOLD,5);return cv;}
const files=[];for(let i=0;i<SPEC.length;i++){const cv=draw(SPEC[i]);const b=await new Promise(r=>cv.toBlob(r,'image/jpeg',0.92));files.push(new File([b],`CE${N}-${String(i+1).padStart(2,'0')}-${SPEC[i].name}.jpg`,{type:'image/jpeg'}));}
window.__slides=files; files.map(f=>[f.name,f.size]);
"""
print(JS.replace('__SPEC__', json.dumps(spec, ensure_ascii=False)).replace('__N__', str(n)))
