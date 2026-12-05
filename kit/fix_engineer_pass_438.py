#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 438: new frame hunk-revert-partial (a partly staged hunk); hunk-revert-staged caption names the service values. Both Planned. Idempotent; --dry-run."""
import os, re, sys
from html.parser import HTMLParser
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P1=os.path.join(ROOT,'artifacts','engineer-designs.html')
IDS=os.path.join(ROOT,'briefs','engineering-design-match','ids.txt')
PIN='Pass 438.'
DRY='--dry-run' in sys.argv
t=open(P1,encoding='utf-8',newline='').read()
def addids():
    it=open(IDS,encoding='utf-8').read()
    if 'hunk-revert-partial' not in it.split() and not DRY: open(IDS,'w',encoding='utf-8').write(it+('' if it.endswith('\n') else '\n')+'hunk-revert-partial\n'); print('ids.txt: +1')
if PIN in t: addids(); print('Pass 438: already applied'); sys.exit(0)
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
def sec(i):
    m=re.search(r'<section id="'+i+r'">.*?</section>',t,re.S); return m.group(0)
base=sec('hunk-revert-staged')
SVC='The service (app PR #2634, not merged when drawn) sends a state for each hunk: “none”, “partial” (some of its changed lines are staged, some not) or “staged”; absent means unknown (other scopes, untracked files, jj) and the hunk behaves as today, with both actions on. '
# staged frame: name the service values
s=base
a=s.index(' Target: needs the staged state'); b=s.index('</p>')
s=s[:a]+' '+SVC+'A partly staged hunk is hunk-revert-partial. '+PIN+s[b:]
assert bal(s)==0; t=t.replace(base,s)
# partial frame
p=base
p=rep(p,'<section id="hunk-revert-staged">','<section id="hunk-revert-partial">')
p=rep(p,'<h2>Changes: reverting a staged hunk','<h2>Changes: reverting a partly staged hunk')
a=p.index('<p>'); b=p.index('</p>')
p=p[:a]+'<p>Planned: waits on an app PR (app PR #2634 sends the per-hunk state; the Changes tab does not use it yet). When some of a hunk’s changed lines are staged and some are not, Revert hunk and Edit a line are both off, as for a staged hunk, and the tip reads “Partly staged: unstage it in your Git tool first”. Reverting only the unstaged part would leave a half-reverted hunk that Git then shows as a new change, so the safe answer is to ask for the unstage first. '+SVC+'Nothing here is red: a partly staged hunk is not an error. '+PIN+p[b:]
p=rep(p,'>Staged: unstage it in your Git tool first</div>','>Partly staged: unstage it in your Git tool first</div>')
p=rep(p,'aria-label="Edit this line (staged: unstage it first)" title="Staged: unstage it in your Git tool first"','aria-label="Edit this line (partly staged: unstage it first)" title="Partly staged: unstage it in your Git tool first"')
assert bal(p)==0
t=rep(t,sec('hunk-revert-staged'),sec('hunk-revert-staged')+p)
t=rep(t,'<a href="#hunk-revert-staged">Changes: reverting a staged hunk</a>','<a href="#hunk-revert-staged">Changes: reverting a staged hunk</a><a href="#hunk-revert-partial">Changes: reverting a partly staged hunk</a>')
ids=re.findall(r'<section id="([^"]+)"',t); assert len(ids)==len(set(ids)); assert len(t.encode())<16_600_000
if DRY: print('dry run ok'); sys.exit(0)
open(P1,'w',encoding='utf-8',newline='').write(t); addids(); print('Pass 438 applied')
