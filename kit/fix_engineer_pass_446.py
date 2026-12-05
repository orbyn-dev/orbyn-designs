#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 446: the sidebar Pull requests count (orbyn-engineering#2749, Lead ruling). Two Planned frames on page 2:
sidebar-pulls-count and sidebar-pulls-count-zero, built from page 1's `pulls` stage. Idempotent; --dry-run."""
import os, re, sys
from html.parser import HTMLParser
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P1=os.path.join(ROOT,'artifacts','engineer-designs.html'); P2=os.path.join(ROOT,'artifacts','engineer-designs-2.html'); IDS=os.path.join(ROOT,'briefs','engineering-design-match','ids.txt')
PIN='Pass 446 (sidebar pull request count).'
NEW=['sidebar-pulls-count','sidebar-pulls-count-zero']
DRY='--dry-run' in sys.argv
t=open(P2,encoding='utf-8',newline='').read(); p1=open(P1,encoding='utf-8',newline='').read()
def addids():
    it=open(IDS,encoding='utf-8').read(); add=[i for i in NEW if i not in it.split()]
    if add and not DRY: open(IDS,'a',encoding='utf-8',newline='').write(('' if it.endswith('\n') else '\n')+'\n'.join(add)+'\n'); print('ids.txt: +%d'%len(add))
if PIN in t: addids(); print('Pass 446: already applied'); sys.exit(0)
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
b=re.search(r'<section id="pulls">(.*?)</section>',p1,re.S).group(1); BASE=b[b.index('</p>')+4:]
ROW='<div class="nav on"><svg class="ic"><use href="#i-pr"/></svg>Pull requests</div>'
RR='<span class="pillx amber">Review requested</span>'; RTM='<span class="t3" style="font-size:12px;margin-left:8px">Ready to merge</span>'
CAP=('Planned: waits on an app PR (orbyn-engineering#2749, Lead ruling). Today the Pull requests row in the left bar has no count: the app draws the label and the icon only (pr-tb-default). '
     'The count is the open pull requests that wait on the person: one whose review was requested from them, or one that is theirs and ready to merge. It is the same pattern as the Crew row’s needs-you count (NeedsCount in CrewNavRow.tsx): a bare number in the muted ink at the end of the row, the same for one and for many, hidden at zero and while the count is not known. '
     'Here two rows qualify: “Return to the page people came from” (Review requested) and “Calendar feed token” (Ready to merge); the two others do not. The count follows the list’s own data, so a pull request that merges, closes or gets reviewed leaves it at once. '
     'Designer-worded: the sample, and the scope. The request said “in the project”; the sidebar row is not per project, so this draws the count across every project the page lists (to be confirmed by the Lead). Sample data. ')
def frame(i,h2,cap,st): return '<section id="%s"><h2>%s<span class="sbb-label">Planned</span></h2><p>%s%s %s</p>%s</section>'%(i,h2,CAP,cap,PIN,st)
s1=rep(BASE,ROW,ROW[:-6]+'<span class="n">2</span></div>')
f1=frame('sidebar-pulls-count','Sidebar: the Pull requests count','Two are waiting on the person, so the row reads 2.',s1)
s2=rep(BASE,RR,''); s2=rep(s2,RTM,'')
f2=frame('sidebar-pulls-count-zero','Sidebar: the Pull requests count at zero','Nothing waits on the person here, so the row shows no number at all, exactly as it does today; open pull requests that wait on someone else do not count. The two rows that carried Review requested and Ready to merge in the frame above are drawn without them.',s2)
for s in (f1,f2): assert bal(s)==0
i=t.rfind('</section>'); t=t[:i+10]+f1+f2+t[i+10:]
j=t.index('</nav>',t.index('aria-label="Screens"'))
t=t[:j]+'<a href="#sidebar-pulls-count">Sidebar: the Pull requests count</a><a href="#sidebar-pulls-count-zero">Sidebar: the Pull requests count at zero</a>'+t[j:]
ids=re.findall(r'<section id="([^"]+)"',t); assert len(ids)==len(set(ids)); assert len(t.encode())<5_000_000
if DRY: print('dry run ok'); sys.exit(0)
open(P2,'w',encoding='utf-8',newline='').write(t); addids(); print('Pass 446 (page 2) applied')
