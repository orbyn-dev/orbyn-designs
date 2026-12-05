#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 452: engine-neutral copy of the agent-history import frames on page 1 (Settings › Agent history import lists Pi sessions too, app #2808).
welcome-history, welcome-history-none and s-x-history-import go Planned with the new copy and keep their pass 380/388/389 evidence; the Import history
row in s-threads (Beta frame, mostly built) takes the new description and a caption sentence. welcome-history-importing names no engine and is untouched.
Idempotent; --dry-run."""
import os, re, sys
from html.parser import HTMLParser
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P1=os.path.join(ROOT,'artifacts','engineer-designs.html')
P2=os.path.join(ROOT,'artifacts','engineer-designs-2.html')
PIN='Pass 452 (engine-neutral agent history import copy).'
DRY='--dry-run' in sys.argv
t=open(P1,encoding='utf-8',newline='').read()
if PIN in t: print('Pass 452: already applied'); sys.exit(0)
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
    assert s.count(a)==1,('mismatch',a[:90],s.count(a)); return s.replace(a,b)
def sec(i):
    m=re.findall(r'<section id="%s">.*?</section>'%i,t,re.S); assert len(m)==1,i; return m[0]
LEAD='Planned: engine-neutral copy, not built (the app still says “Claude Code and Codex”; Settings lists Pi sessions too since app #2808).'
TESTS='Tests (vitest, jsdom only; no layout or colour is measured):'
BEH='Behaviour as built in pass 388/389; tests (vitest, jsdom only; no layout or colour is measured):'
def edit(i,fn):
    global t
    o=sec(i); s=fn(o); assert bal(s)==0,i; t=t.replace(o,s)
def label(s): return rep(s,'<span class="sbb-label">Beta</span></h2>','<span class="sbb-label">Planned</span></h2>')
def pin(s): return rep(s,'</p><div class="stage">',' '+PIN+'</p><div class="stage">')
def wh(s):
    s=label(s)
    s=rep(s,'Beta. Step 3 of 3 (K36). The last step offers to bring in past sessions from Claude Code and Codex found on this computer.',LEAD+' Step 3 of 3 (K36). The last step offers to bring in past sessions from your coding agents found on this computer.')
    s=rep(s,TESTS,BEH)
    s=rep(s,'Orbyn found sessions that Claude Code and Codex kept on this computer from before Orbyn. Choose the ones to import as threads. Nothing in the agents’ own history is changed.','Orbyn found sessions your coding agents kept on this computer from before Orbyn. Choose the ones to import as threads. Nothing in the agents’ own history is changed.')
    return pin(s)
def whn(s):
    s=label(s)
    s=rep(s,'<p>BWhen no past sessions','<p>'+LEAD+' When no past sessions')
    s=rep(s,'Pass 380 (app origin/main be68c06d8).','Behaviour as built in pass 380 (app origin/main be68c06d8).')
    s=rep(s,'Orbyn didn’t find past sessions from Claude Code or Codex on this computer. You can look again later in Settings › Providers.','Orbyn didn’t find past sessions from your coding agents on this computer. You can look again later in Settings › Providers.')
    return pin(s)
def sx(s):
    s=label(s)
    s=rep(s,'Beta. Finds sessions Claude Code and Codex kept on this computer from before Orbyn and imports the ones you choose as threads. Nothing is changed in the provider’s own history.',LEAD+' Finds sessions your coding agents kept on this computer from before Orbyn and imports the ones you choose as threads. Nothing is changed in the agent’s own history.')
    s=rep(s,TESTS,BEH)
    return pin(s)
def st(s):
    s=rep(s,'<small>Claude Code and Codex sessions on this computer</small>','<small>Sessions your coding agents kept on this computer</small>')
    s=rep(s,' Tests (vitest',' The Import history row’s description is planned engine-neutral copy, not built (the app still says “Claude Code and Codex sessions on this computer”; Settings lists Pi sessions too since app #2808); the rest of the frame is as built. Tests (vitest')
    return pin(s)
edit('welcome-history',wh); edit('welcome-history-none',whn); edit('s-x-history-import',sx); edit('s-threads',st)
assert 'Claude Code and Codex sessions on this computer</small>' not in t
ids=re.findall(r'<section id="([^"]+)"',t); assert len(ids)==len(set(ids)),'duplicate ids'
assert len(t.encode('utf-8'))<16.6e6,'page 1 size guard'
assert os.path.getsize(P2)<5e6,'page 2 size guard'
assert t.count(PIN)==4,t.count(PIN)
if DRY: print('dry run ok',len(t.encode('utf-8'))); sys.exit(0)
open(P1,'w',encoding='utf-8',newline='').write(t); print('Pass 452 applied')
