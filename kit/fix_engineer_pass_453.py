#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 453: the engine-neutral agent history import copy is built (app #2812, merge b63db9e9b).
welcome-history, welcome-history-none and s-x-history-import go Beta citing their tests; s-threads drops the planned caption sentence and cites #2812;
the Agent history import row description in the Providers frames takes the built sentence; new frame s-x-history-import-none (Settings empty scan).
Idempotent; --dry-run."""
import os, re, sys
from html.parser import HTMLParser
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P1=os.path.join(ROOT,'artifacts','engineer-designs.html')
P2=os.path.join(ROOT,'artifacts','engineer-designs-2.html')
IDS=os.path.join(ROOT,'briefs','engineering-design-match','ids.txt')
PIN='Pass 453 (agent history import copy built, app #2812).'
DRY='--dry-run' in sys.argv
t=open(P1,encoding='utf-8',newline='').read()
ids_txt=open(IDS,encoding='utf-8',newline='').read()
if PIN in t: print('Pass 453: already applied'); sys.exit(0)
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
APP='app #2812, merge b63db9e9b'
ONB='web/src/features/onboarding/'
T_WH='welcome-history: the ready step says the agents kept the sessions, names no engine and says nothing is changed'
T_WHN='welcome-history-none: an empty scan says so plainly instead of closing the welcome'
T_SP='s-providers: the page ends with Add provider, Check again, Agent history import, and the ACP registry row'
T_ST='s-threads: groups threads by project, names new threads, settles idle ones and offers the history import'
T_XN='s-x-history-import-none: an empty scan says no coding agent kept sessions, names no engine, and offers Scan again'
T_XI='s-x-history-import: imports exactly the sessions that are ticked'
def cite(path,*titles): return 'Beta (jsdom-tested; '+APP+', '+path+', '+', '.join('‘%s’'%x for x in titles)+').'
def edit(i,fn):
    global t
    o=sec(i); s=fn(o); assert bal(s)==0,i; t=t.replace(o,s)
def label(s): return rep(s,'<span class="sbb-label">Planned</span></h2>','<span class="sbb-label">Beta</span></h2>')
def pin(s): return rep(s,'</p><div class="stage">',' '+PIN+'</p><div class="stage">')
def wh(s):
    s=label(s)
    a=s.index('<p>Planned: engine-neutral'); b=s.index('</p><div class="stage">')
    s=s[:a]+'<p>'+cite(ONB+'HistoryImportStep.test.tsx',T_WH)+' Not asserted: pixels, colours, motion; the session table, which the built ready step does not draw (it shows the sentence and the buttons); the stepper, Back and Skip; the sample rows and “Import 3 sessions” (the step reads “Import N sessions”). The step offers to bring in past sessions from your coding agents found on this computer; Skip leaves the history where it is. Behaviour as built in pass 388/389: the three most recent are chosen; Select all and Scan again are in Settings › Providers. Nothing in the agents’ own history changes. Step 3 of 3 (K36). Pass 388 (app origin/main 99fdc02a6). Pass 452 (engine-neutral agent history import copy).'+s[b:]
    s=rep(s,'<span class="t3" style="font-size:12px">Found 42 sessions in 6 projects. 3 chosen. You can import more later in Settings › Providers.</span>','')
    return pin(s)
def whn(s):
    s=label(s)
    a=s.index('<p>Planned: engine-neutral'); b=s.index('</p><div class="stage">')
    s=s[:a]+'<p>'+cite(ONB+'WelcomeHistoryNone.test.tsx',T_WHN)+' Not asserted: pixels, colours, motion. When no past sessions are found the step says so plainly and offers Scan again; Finish ends the welcome. Nothing is an error. Behaviour as built in pass 380 (app origin/main be68c06d8). Pass 452 (engine-neutral agent history import copy).'+s[b:]
    return pin(s)
def sx(s):
    s=label(s)
    a=s.index('<p>Planned: engine-neutral'); b=s.index('</p><div class="stage">')
    s=s[:a]+'<p>'+cite('web/src/features/settings/providers/ProviderFrames.test.tsx',T_SP)+' The Providers row that opens this view reads “Finds sessions your coding agents kept on this computer from before Orbyn and imports the ones you choose as threads. Nothing is changed in the agent’s own history.” Behaviour as built in pass 388/389; the import itself: ProviderViews.test.tsx ‘'+T_XI+'’. Not asserted: pixels, colours, motion; "Select all", "Scan again", "Review" columns. Differences: sample data: stage shows "Found 42 sessions in 6 projects", four rows and "Import 3 sessions"; the mock has three sessions. No engine is named per row. Pass 389 (app origin/main 99fdc02a6). Pass 452 (engine-neutral agent history import copy).'+s[b:]
    return pin(s)
def st(s):
    a=s.index('<p>Beta. Naming'); b=s.index('</p><div class="stage">')
    s=s[:a]+'<p>'+cite('web/src/features/settings/pages/ThreadsFrames.test.tsx',T_ST)+' Not asserted: pixels, colours, motion; "Needs you at the top" option. Naming, settling and how long threads stay. Sort the sidebar and Show thread costs in the sidebar are Planned: the app has no such settings today (the sidebar order follows the Layout choice in Appearance). The bar under the title says which project and which device these settings apply to. Pass 388 (app origin/main 99fdc02a6). Pass 452 (engine-neutral agent history import copy).'+s[b:]
    return pin(s)
def sp(s):
    s=rep(s,' Pass 392 (app origin/main 99fdc02a6).</p>',' The Agent history import row’s description is the built sentence (app #2812). Pass 392 (app origin/main 99fdc02a6).</p>')
    return pin(s)
OLD='<small>Bring in sessions you ran in Claude Code or Codex outside Orbyn</small>'
NEW='<small>Finds sessions your coding agents kept on this computer from before Orbyn and imports the ones you choose as threads. Nothing is changed in the agent’s own history.</small>'
assert t.count(OLD)==5,t.count(OLD)
for i in ('welcome-history','welcome-history-none','s-x-history-import','s-threads','s-providers'):
    edit(i,{'welcome-history':wh,'welcome-history-none':whn,'s-x-history-import':sx,'s-threads':st,'s-providers':sp}[i])
t=t.replace(OLD,NEW)
# new frame
src=sec('s-x-history-import'); n=src.replace('<section id="s-x-history-import">','<section id="s-x-history-import-none">',1)
n=rep(n,'Settings · Providers: agent history import<span','Settings · Providers: agent history import, nothing found<span')
a=n.index('<p>'); b=n.index('</p><div class="stage">')
n=n[:a]+'<p>'+cite('web/src/features/settings/providers/ProviderViews.test.tsx',T_XN)+' When the scan finds no past sessions the view says so in one sentence, names no engine and offers Scan again beside it; there is no session table and no Select all. Not asserted: pixels, colours, motion; the “No sessions found” title and the position of the button (the test reads the sentence and the button, not their layout). A failed read is a toast, “Couldn’t read agent history: …”, not this state. '+PIN+n[b:]
p0=n.index('<div class="pad" style="gap:0px">'); END='Import 3 sessions</span></div></div>'; p1=n.index(END,p0)+len(END)
pad='<div class="pad" style="gap:0px"><div style="padding:26px 0;text-align:center"><b style="font-weight:500;color:var(--t1)">No sessions found</b><div style="display:flex;align-items:center;justify-content:center;gap:10px;padding-top:6px"><span class="t3" style="font-size:12.5px">Orbyn didn’t find past sessions from your coding agents on this computer.</span><span class="ghost sm">Scan again</span></div></div></div>'
n=n[:p0]+pad+n[p1:]
assert bal(n)==0
assert t.count(sec('s-x-history-import'))==1
t=t.replace(sec('s-x-history-import'),sec('s-x-history-import')+n)
L='<a href="#s-x-history-import">Settings · Providers: agent history import</a>'
t=rep(t,L,L+'<a href="#s-x-history-import-none">Settings · Providers: agent history import, nothing found</a>')
ids_new=rep(ids_txt,'s-x-history-import\n','s-x-history-import\ns-x-history-import-none\n')
ids=re.findall(r'<section id="([^"]+)"',t); assert len(ids)==len(set(ids)),'duplicate ids'
assert len(t.encode('utf-8'))<16.6e6,'page 1 size guard'
assert os.path.getsize(P2)<5e6,'page 2 size guard'
assert t.count(PIN)==6,t.count(PIN)
assert 'Bring in sessions you ran in Claude Code' not in t
if DRY: print('dry run ok',len(t.encode('utf-8'))); sys.exit(0)
open(P1,'w',encoding='utf-8',newline='').write(t); open(IDS,'w',encoding='utf-8',newline='').write(ids_new); print('Pass 453 applied')
