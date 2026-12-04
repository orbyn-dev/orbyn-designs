#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 419 (app origin/main a7828c4ba): x-browser-error marks Start npm run dev Planned (v1 offers Reload only); x-browser-loading draws the spinner and Stop only, no skeleton. Both keep Waits on an app PR. Idempotent; --dry-run."""
import os, re, sys
from html.parser import HTMLParser
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P1=os.path.join(ROOT,'artifacts','engineer-designs.html')
PIN='Pass 419 (app origin/main a7828c4ba).'
DRY='--dry-run' in sys.argv
t=open(P1,encoding='utf-8',newline='').read()
if PIN in t: print('Pass 419: already applied'); sys.exit(0)
class Bal(HTMLParser):
    V={'area','base','br','col','embed','hr','img','input','link','meta','param','source','track','wbr'}
    def __init__(s): super().__init__(convert_charrefs=False); s.st=[]; s.bad=0
    def handle_starttag(s,tg,a):
        if tg not in s.V: s.st.append(tg)
    def handle_endtag(s,tg):
        if tg in s.V: return
        if s.st and s.st[-1]==tg: s.st.pop()
        else: s.bad+=1
def bal(x): b=Bal(); b.feed(x); return b.bad+len(b.st)
def rep(s,a,b):
    assert s.count(a)==1,('mismatch',a[:80]); return s.replace(a,b)
def sec(i): return re.search(r'<section id="'+i+r'">.*?</section>',t,re.S)
M=sec('x-browser-error'); s=M.group(0)
s=rep(s,'The dev server isn’t answering. Red says it failed, and the fix is one button. Pass 418 (app origin/main 4d3704e93).','The dev server isn’t answering. The card reads “Can’t reach {host}”, a reason line (for a refused localhost: “Nothing is listening on this port. The dev server may have stopped.”) and Reload. Start npm run dev is Planned: v1 offers Reload only. A page that answers with an HTTP 4xx or 5xx shows no card. '+PIN)
s=rep(s,'<span class="btn">Start npm run dev</span>','<span class="btn">Start npm run dev</span><span class="st planned"><i class="sd"></i>Planned</span>')
assert bal(s)==0; t=t.replace(M.group(0),s)
M=sec('x-browser-loading'); s=M.group(0)
s=rep(s,'Nothing shows until 400 ms have passed, so a quick answer never flashes a skeleton. Pass 418 (app origin/main 4d3704e93).','A spinner and Stop show in the address bar only after 400 ms of loading, so a quick answer shows nothing. No skeleton is drawn: not for the beta. '+PIN)
sk='<div class="site"><div style="padding:18px;display:flex;flex-direction:column;gap:10px"><span class="skel" style="width:40%"></span><span class="skel" style="width:88%"></span><span class="skel" style="width:70%"></span><span class="skel" style="width:92%"></span><span class="skel" style="width:56%"></span></div></div>'
s=rep(s,sk,'<div class="site"></div>')
assert bal(s)==0; t=t.replace(M.group(0),s)
ids=re.findall(r'<section id="([^"]+)"',t); assert len(ids)==len(set(ids)); assert len(t.encode())<16_600_000
if DRY: print('dry run ok'); sys.exit(0)
open(P1,'w',encoding='utf-8',newline='').write(t); print('Pass 419 applied')
