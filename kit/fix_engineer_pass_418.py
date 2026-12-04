#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 418 (app origin/main 4d3704e93): comment-thread marks the agent reply Planned; x-browser-loading, x-browser-error and x-side-error Waits on an app PR; logo-* and conn-defs/conn-compare say Design only. Idempotent; --dry-run."""
import os, re, sys
from html.parser import HTMLParser
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P1=os.path.join(ROOT,'artifacts','engineer-designs.html'); P2=os.path.join(ROOT,'artifacts','engineer-designs-2.html')
PIN='Pass 418 (app origin/main 4d3704e93).'
DRY='--dry-run' in sys.argv
rd=lambda p: open(p,encoding='utf-8',newline='').read()
class Bal(HTMLParser):
    V={'area','base','br','col','embed','hr','img','input','link','meta','param','source','track','wbr'}
    def __init__(s): super().__init__(convert_charrefs=False); s.st=[]; s.bad=0
    def handle_starttag(s,t,a):
        if t not in s.V: s.st.append(t)
    def handle_endtag(s,t):
        if t in s.V: return
        if s.st and s.st[-1]==t: s.st.pop()
        else: s.bad+=1
def bal(x): b=Bal(); b.feed(x); return b.bad+len(b.st)
def rep(s,a,b):
    assert s.count(a)==1,('mismatch',a[:80]); return s.replace(a,b)
p1,p2=rd(P1),rd(P2)
if PIN in p1 or PIN in p2: print('Pass 418: already applied'); sys.exit(0)
def sec(t,i):
    m=re.search(r'<section id="'+re.escape(i)+r'">.*?</section>',t,re.S); return m
# comment-thread (page 1)
M=sec(p1,'comment-thread'); s=M.group(0)
s=rep(s,'<span><b>Agent</b> · Done: <span class="code">inside()</span> now accepts <span class="code">./</span> paths.</span>','<span><b>Agent</b> · Done: <span class="code">inside()</span> now accepts <span class="code">./</span> paths. <span class="st planned"><i class="sd"></i>Planned</span></span>')
s=rep(s,'The agent’s reply under it, Reply and Resolve are Planned:','The agent’s reply under it (marked Planned on the stage), Reply and Resolve are Planned:')
s=s.replace('</p><div class="stage">',' '+PIN+'</p><div class="stage">',1) if '</p><div class="stage">' in s else s.replace('</p>',' '+PIN+'</p>',1)
p1=p1.replace(M.group(0),s)
assert bal(sec(p1,'comment-thread').group(0))==0
# design-only notes
NOTE='Design only: no app test can read this frame. '
done=[]
for i in ['logo-mark','logo-app-icon','logo-small-sizes','logo-mono-tray','logo-family','logo-about','logo-settings-about','logo-blank-state','logo-cards','conn-defs','conn-compare']:
    for k,t in (('p1',p1),('p2',p2)):
        M=sec(t,i)
        if not M: continue
        s=M.group(0)
        if re.search(r'Moved to <a|Moved to page 2',s[:s.find('<div class="stage">')] if '<div class="stage">' in s else s): continue
        h=re.search(r'</h2><p>',s); assert h,i
        n=s[:h.end()]+NOTE+s[h.end():]
        n=n.replace('</p>',' '+PIN+'</p>',1)
        assert bal(n)==0
        if k=='p1': p1=p1.replace(s,n)
        else: p2=p2.replace(s,n)
        done.append(i); break
assert len(done)==11,done
# Waits on an app PR (Lead ruling): x-browser-loading, x-browser-error, x-side-error
CHIP='<span class="st planned" style="vertical-align:middle;margin-left:8px"><i class="sd"></i>Planned</span>'
for i,h,lead in (('x-browser-loading','Browser: loading a page','Waits on an app PR (the service sends no page-load events and the Browser panel has no loading state: both are new work; Eng 4 takes it after a design check with the Lead). '),
                 ('x-browser-error','Browser: page error','Waits on an app PR (the service sends no page-load events and the Browser panel has no error page: both are new work; Eng 4 takes it after a design check with the Lead). '),
                 ('x-side-error','Side chat: error','Waits on an app PR (built on a branch, not merged yet; it flips when that pull request merges). The build says “Couldn’t answer” with the service’s own message and Retry, as drawn here. Other threads keep “Run failed” and “Resend”. ')):
    M=sec(p1,i); s=M.group(0)
    s=rep(s,'<h2>'+h+'</h2><p>','<h2>'+h+CHIP+'</h2><p>'+lead)
    s=s.replace('</p><div class="stage">',' '+PIN+'</p><div class="stage">',1)
    assert PIN in s and bal(s)==0
    p1=p1.replace(M.group(0),s)
ids=re.findall(r'<section id="([^"]+)"',p1); assert len(ids)==len(set(ids))
assert len(p1.encode())<16_600_000
if DRY: print('dry run ok'); sys.exit(0)
open(P1,'w',encoding='utf-8',newline='').write(p1); open(P2,'w',encoding='utf-8',newline='').write(p2); print('Pass 418 applied')
