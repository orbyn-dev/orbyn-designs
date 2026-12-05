#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 442: device text size. Lead ruling: Default is the platform's real default; on iOS that is step 4, "Large (Default)", and step 3 reads "Medium". The frame had Default at step 3. Ids stay. Idempotent; --dry-run."""
import os, re, sys
from html.parser import HTMLParser
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PE=os.path.join(ROOT,'artifacts','engineer-designs.html')
PIN='Pass 442 (text size default).'
DRY='--dry-run' in sys.argv
te=open(PE,encoding='utf-8',newline='').read()
if PIN in te: print('Pass 442: already applied'); sys.exit(0)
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
m=re.search(r'<section id="device-tools-text">.*?</section>',te,re.S); s=o=m.group(0)
s=rep(s,'Default sets a quarter of the way up (step 3 of 12) and is marked only when the device is on it.','Default sets the platform’s own default, which on iOS is step 4 of 12, “Large (Default)”, and is marked only when the device is on it.')
s=rep(s,'2 Small, 3 Default, 4 Large, 5 Larger','2 Small, 3 Medium, 4 Large (Default on iOS), 5 Larger')
s=rep(s,'<small>Large · step 4 of 12</small>','<small>Large (Default) · step 4 of 12</small>')
old='font-size:11.5px;color:var(--t3)">Default</span>'
s=rep(s,'<span role="button" aria-pressed="false" style="display:inline-flex;align-items:center;height:22px;padding:0 8px;border-radius:6px;'+old,'<span role="button" aria-pressed="true" style="display:inline-flex;align-items:center;height:22px;padding:0 8px;border-radius:6px;font-size:11.5px;background:var(--main);color:var(--t1);box-shadow:0 0 0 1px var(--line)">Default</span>')
a=s.index('</p>'); s=s[:a]+' '+PIN+s[a:]
assert bal(s)==0; te=te.replace(o,s)
if DRY: print('dry run ok'); sys.exit(0)
open(PE,'w',encoding='utf-8',newline='').write(te); print('Pass 442 applied')
