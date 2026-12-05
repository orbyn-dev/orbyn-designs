#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 441 (B66): plan mode is not in Orbyn. motion-designs `plan` (Plan proposed, Approve plan) is marked Not in Orbyn; engineer-designs `plan` says so in plain words. Ids stay. Idempotent; --dry-run."""
import os, re, sys
from html.parser import HTMLParser
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PE=os.path.join(ROOT,'artifacts','engineer-designs.html'); PM=os.path.join(ROOT,'artifacts','motion-designs.html')
PIN='Pass 441 (B66).'
DRY='--dry-run' in sys.argv
te=open(PE,encoding='utf-8',newline='').read(); tm=open(PM,encoding='utf-8',newline='').read()
if PIN in te or PIN in tm: print('Pass 441: already applied'); sys.exit(0)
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
    assert s.count(a)==1,('mismatch',a[:90]); return s.replace(a,b)
# engineer-designs: plan
m=re.search(r'<section id="plan">.*?</section>',te,re.S); s=o=m.group(0)
s=rep(s,'<p>Plan mode is removed:','<p>Not in Orbyn: plan mode is removed (B66; web #900, and the box run in app #2656 shows it): /plan goes to the engine as plain text, Shift+Tab does nothing, and a proposed plan is a timeline card of the engine’s plan steps (tc-plan) with no Plan ready bar and no approval step. Plan mode is removed:')
a=s.index('</p>'); s=s[:a]+' '+PIN+s[a:]
assert bal(s)==0; te=te.replace(o,s)
# motion-designs: plan
m=re.search(r'<section id="plan">.*?</section>',tm,re.S); s=o=m.group(0)
s=rep(s,'<h2>Plan proposed</h2><p>The plan arrives for approval and starts running when you approve.</p>','<h2>Plan proposed <span class="tag">Not in Orbyn</span></h2><p>Not in Orbyn: plan mode is removed (B66; app web #900, and the box run in app #2656), so there is no plan approval to move. The demo below drew a plan arriving for approval, an Approve plan button and the work starting on approval; the app has none of that: a proposed plan is a timeline card of the engine’s plan steps (tc-plan in Engineer Designs) with no Plan ready bar. The frame is kept only so its id stays; do not build it. '+PIN+'</p>')
assert bal(s)==0; tm=tm.replace(o,s)
tm=rep(tm,'<a href="#plan">Plan proposed</a>','<a href="#plan">Plan proposed (not in Orbyn)</a>')
if DRY: print('dry run ok'); sys.exit(0)
open(PE,'w',encoding='utf-8',newline='').write(te); open(PM,'w',encoding='utf-8',newline='').write(tm); print('Pass 441 applied')
