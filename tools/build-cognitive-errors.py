import re,html
from bs4 import BeautifulSoup
P='/home/claude/belief-therapy-tool/members/'
proc=open(P+'process.html').read()
css=proc[proc.index('<style>')+7:proc.index('</style>')]
nav=proc[proc.index('<body>')+6:proc.index('<div class="hero"')]
foot=proc[proc.index('<div class="foot"'):]
foot=foot[:foot.index('<script>/* Members-only')]
foot_top='<script>/* When moving between pages inside the Wix page, show the new page from its top. */' 
extra_css='''
.intro p{margin:0 0 12px}
.icr{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:14px;margin:18px 0 8px}
.icr div{background:#fff;border:1px solid var(--line);border-top:4px solid var(--gold);border-radius:8px;padding:14px 16px}
.icr b{display:block;color:var(--navy);font-size:1.08rem;margin-bottom:4px}.icr span{color:var(--mut);font-size:.95rem}
a.card .n{display:inline-block;background:var(--navy);color:var(--gold);font:bold .8rem Arial,Helvetica,sans-serif;border-radius:12px;padding:2px 9px;margin-bottom:8px}
a.card q{display:block;margin-top:8px;color:var(--navy);font-style:italic;font-size:.94rem}
a.card .go{display:block;margin-top:10px;font:bold .82rem Arial,Helvetica,sans-serif;color:var(--navy)}
.note{background:#fff;border:1px solid var(--gold);border-radius:8px;padding:14px 18px;margin:26px 0 6px;color:var(--ink)}
.back{margin:0 0 6px}.back a{font:bold .9rem Arial,Helvetica,sans-serif;color:var(--navy);text-decoration:none}
.step{display:inline-block;font:bold .72rem Arial,Helvetica,sans-serif;letter-spacing:1px;text-transform:uppercase;color:var(--navy);background:var(--gold);border-radius:12px;padding:2px 10px;margin-left:8px;vertical-align:middle}
.sec{background:#fff;border:1px solid var(--line);border-left:4px solid var(--gold);border-radius:0 8px 8px 0;padding:14px 18px;margin:12px 0}
.sec h3{margin:0 0 6px;color:var(--navy);font-size:1.1rem}.sec h4{margin:12px 0 4px;color:var(--navy)}
blockquote{margin:10px 0;padding:10px 16px;background:var(--cream);border-left:4px solid var(--navy);border-radius:0 6px 6px 0}
blockquote p{margin:4px 0}
table{border-collapse:collapse;width:100%;margin:8px 0}td,th{border:1px solid var(--line);padding:6px 8px;text-align:left;vertical-align:top}
.hear{background:var(--navy);color:#dfe6f2;border-radius:8px;padding:14px 18px;margin:16px 0}.hear b{color:var(--gold)}
.nextprev{display:flex;justify-content:space-between;gap:10px;margin:22px 0 0;flex-wrap:wrap}.nextprev a{font:bold .88rem Arial,Helvetica,sans-serif;text-decoration:none;color:var(--navy);border:1.5px solid var(--navy);border-radius:20px;padding:5px 14px}
'''
def page(title,hero_eyebrow,hero_h1,hero_p,body):
    n=nav  # keep Process highlighted
    return f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title><style>{css}{extra_css}</style></head><body>{n}<div class="hero"><div class="eyebrow">{hero_eyebrow}</div><h1>{hero_h1}</h1><p>{hero_p}</p></div><div class="wrap">{body}</div>{foot}</body></html>'

soup=BeautifulSoup(open('/tmp/cm.html').read(),'html.parser')
h1s=soup.find_all('h1')
start=[h for h in h1s if 'Ten Cognitive Errors' in h.get_text()][0]
errs=[];cur=None
for el in start.find_all_next():
    if el.name=='h1':break
    if el.name=='h2':
        cur={'title':el.get_text().strip(),'secs':{},'order':[]};errs.append(cur);sec=None;continue
    if cur is None: continue
    if el.name=='h3':
        sec=el.get_text().strip();cur['secs'][sec]=[];cur['order'].append(sec);continue
    if el.parent and el.parent.name in ('body',) or (el.parent and el.parent.name=='section'):
        pass
# simpler: walk siblings
errs=[]
node=start.find_next_sibling()
while node and node.name!='h1':
    if node.name=='h2':
        cur={'title':node.get_text().strip(),'secs':{},'order':[]};errs.append(cur);sec='_'
        cur['secs'][sec]=[]
    elif node.name=='h3':
        sec=node.get_text().strip();cur['secs'][sec]=[];cur['order'].append(sec)
    elif errs:
        cur['secs'][sec].append(str(node))
    node=node.find_next_sibling()
clinical=''
print(len(errs),[e['title'] for e in errs],[e['order'] for e in errs][:1])
import json
json.dump(errs,open('/home/claude/ce/errs.json','w'))

def clean(t): return re.sub(r'\s+',' ',t).strip()
cards=[
 ('all-or-none-thinking','All-or-None Thinking','Seeing people and situations in absolute categories, with no degrees or exceptions.','I always fail.'),
 ('catastrophizing','Catastrophizing','Expecting the worst possible outcome and treating it as likely or certain.','If I lose this job, my life is over.'),
 ('overgeneralization','Overgeneralization','Drawing a broad conclusion from one experience or a few.','One person rejected me; nobody will ever love me.'),
 ('selective-attention','Selective Attention','Focusing on one part of an experience, often the negative, and overlooking the rest.','I remember the one criticism, not the ten compliments.'),
 ('confirmation-bias','Confirmation Bias','Looking for and remembering evidence that supports what we already believe.','See? More proof he doesn’t respect me.'),
 ('emotional-reasoning','Emotional Reasoning','Treating a feeling as proof that something is true.','I feel guilty, so I must have done something wrong.'),
 ('mind-reading','Mind Reading','Assuming we know what another person is thinking, without enough evidence.','She didn’t smile, so she must be angry with me.'),
 ('fortune-telling','Fortune Telling','Predicting the future with certainty it hasn’t earned, usually a bad future.','I know I will fail.'),
 ('personalization','Personalization','Taking too much responsibility for events or for other people’s choices.','My friend seems unhappy; I must have done something.'),
 ('faulty-causal-reasoning','Faulty Causal Reasoning','Assuming that because one thing came before or alongside another, it caused it.','I prayed, and then I lost my job. God must be punishing me.'),
]
clin=''
for i,(e,c) in enumerate(zip(errs,cards),1):
    slug,name,defn,ex=c
    S={clean(k):v for k,v in e['secs'].items()}
    def J(k): return ''.join(S.get(k,[]))
    ba=J('Behavioral Assignment')
    if i==10 and 'An important clinical distinction' in ba:
        k=ba.index('<blockquote>',ba.index('An important clinical distinction')-400) if '<blockquote>' in ba else ba.index('<p><strong>An important')
        clin=ba[k:];ba=ba[:k]
    full=clean(e['title'].split('. ',1)[1])
    prev=f'<a href="cognitive-error-{i-1:02d}-{cards[i-2][0]}.html">&larr; {cards[i-2][1]}</a>' if i>1 else '<span></span>'
    nxt=f'<a href="cognitive-error-{i+1:02d}-{cards[i][0]}.html">{cards[i][1]} &rarr;</a>' if i<10 else '<span></span>'
    body=f'''<div class="back"><a href="cognitive-errors.html">&larr; The Ten Cognitive Errors</a></div>
<div class="sec"><h3>Identify <span class="step">Step 1</span></h3>{J('Definition')}<h4>Why the brain does this</h4>{J('Biological Connection')}</div>
<div class="sec"><h3>Challenge <span class="step">Step 2</span></h3><p>Questions to ask the client:</p>{J('Christian Counseling Questions')}</div>
<div class="sec"><h3>Replace <span class="step">Step 3</span></h3><h4>The truth from Scripture</h4>{J('Biblical Intervention')}<h4>Replacing the error with accurate thinking</h4>{J('Counseling Application')}</div>
<div class="sec"><h3>Practice: Behavioral Assignment</h3>{ba}</div>
<div class="hear"><b>&#127911; Hear This Error in Action</b><br>A short counseling scene showing this error being identified, challenged, and replaced. Recording coming soon.</div>
<div class="nextprev">{prev}{nxt}</div>'''
    open(P+f'cognitive-error-{i:02d}-{slug}.html','w').write(page(f'{name} | Cognitive Errors','Cognitive Error '+str(i)+' of 10',full,defn,body))
grid=''.join(f'<a class="card" href="cognitive-error-{i:02d}-{s}.html"><span class="n">{i}</span><h3>{n}</h3><p>{d}</p><q>{x}</q><span class="go">Open &rarr;</span></a>' for i,(s,n,d,x) in enumerate(cards,1))
body=f'''<div class="back"><a href="process.html">&larr; Back to The Process</a></div>
<div class="intro"><h2>Errors the Brain Makes</h2>
<p>God designed the brain to make fast judgments that help us survive. That same wiring can lead us astray. A cognitive error is a faulty way of interpreting what happens to us. It is not the same as a false belief, but repeated errors can build false beliefs and keep them alive, and they fuel unnecessary distress, conflict, and unhealthy behavior.</p>
<p>Cognitive errors go through the same three steps as false beliefs:</p></div>
<div class="icr"><div><b>1. Identify</b><span>Notice the error. Listen for its signal words, such as always, never, everyone, and must. Name which error it is.</span></div><div><b>2. Challenge</b><span>Question it. What is the evidence? What are the exceptions? What other explanations are there?</span></div><div><b>3. Replace</b><span>Put accurate thinking and the truth of Scripture in its place, and practice it with a homework assignment.</span></div></div>
<p class="lead">Each error below has its own page laid out in those three steps, with counseling questions, Scripture written out in full, a homework assignment, and a short recorded counseling scene.</p>
<h2>The Ten Cognitive Errors</h2>
<div class="grid">{grid}</div>
<div class="note">{clin}</div>
<p class="lead">Counselors can also use the <a target="_blank" rel="noopener" href="../counselors/forms/Belief-Counseling-Cognitive-Errors-Checklist.pdf">Cognitive Errors Checklist</a> to help clients spot these errors.</p>'''
open(P+'cognitive-errors.html','w').write(page('The Ten Cognitive Errors','Belief Counseling for Counselors','The Ten Cognitive Errors','Errors the brain makes, and how to identify, challenge, and replace them.',body))
print('clin',clin[:200])
