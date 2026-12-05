#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 432 (app origin/main 417bf59-era by-eye pass): runpage-plan-long, runpage-stale, hunk-revert-staged and welcome-agents-none are not built; mark them Planned with the reason. Idempotent; --dry-run."""
import os, re, sys
from html.parser import HTMLParser
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P1=os.path.join(ROOT,'artifacts','engineer-designs.html')
PIN='Pass 432 (by-eye against app origin/main).'
DRY='--dry-run' in sys.argv
t=open(P1,encoding='utf-8',newline='').read()
if PIN in t: print('Pass 432: already applied'); sys.exit(0)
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
CHIP='<span class="st planned" style="vertical-align:middle;margin-left:8px"><i class="sd"></i>Planned</span>'
def sec(i):
    m=re.search(r'<section id="'+i+r'">.*?</section>',t,re.S); return m.group(0)
def edit(i,h2,lead,tail=None):
    global t
    s=sec(i); o=s
    s=rep(s,'<h2>'+h2+'</h2><p>','<h2>'+h2+CHIP+'</h2><p>'+lead)
    a=s.index('</p>')
    s=s[:a]+' '+PIN+s[a:]
    assert bal(s)==0
    t=t.replace(o,s)
edit('runpage-plan-long','Run page: a long plan',
 'Planned: waits on an app PR (the run page draws only a Planned “Plan” line, because nothing stores a task’s plan steps; docs/crew-run-page.md lists this frame under Not built yet). ')
edit('runpage-stale','Run page: the proof is stale',
 'Planned: waits on an app PR (the run page has no stale banner, no “Run the checks again” and no Stale label, because the run read carries no pull request URL or head; docs/crew-run-page.md lists this frame under Not built yet). ')
edit('hunk-revert-staged','Changes: reverting a staged hunk',
 'Planned: waits on an app PR (a hunk carries no staged state yet, so Revert hunk and Edit a line are never disabled and the reason tip is not built; the built menu also has Copy hunk). ')
edit('welcome-agents-none','Welcome: No agents found',
 'Planned: waits on an app PR (the built step is titled “Connect an agent”. With no agent found it shows only “Looking for agents…” or rows reading “Not installed”: no headline, no vendor lines, no “Example” label. Its skip button is “Skip for now” and it always draws an ACP registry row). ')
for i in ('runpage-plan-long','runpage-stale','hunk-revert-staged','welcome-agents-none'): assert bal(sec(i))==0
ids=re.findall(r'<section id="([^"]+)"',t); assert len(ids)==len(set(ids)); assert len(t.encode())<16_600_000
if DRY: print('dry run ok'); sys.exit(0)
open(P1,'w',encoding='utf-8',newline='').write(t); print('Pass 432 applied')
