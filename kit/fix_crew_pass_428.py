#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 428 (app origin/main c4f463421): the escape report page head is the escape log's: title 'Escape report' and the tab strip All escapes · Possible · Report (Report on).
The Review-strip 'Dashboard' segment is no longer drawn on these frames (that segment is the Crew dashboard's). The Report tab and the title wait on an app PR: Planned pill on the tab.
Idempotent; --dry-run; --crew PATH."""
import argparse,re,sys
from html.parser import HTMLParser
ap=argparse.ArgumentParser(); ap.add_argument('--crew',default='artifacts/crew-designs.html'); ap.add_argument('--dry-run',action='store_true'); a=ap.parse_args()
PIN='Pass 428 (app origin/main c4f463421).'
t=open(a.crew,encoding='utf-8',newline='').read()
if PIN in t: print('Pass 428: already applied'); sys.exit(0)
class Bal(HTMLParser):
    V={'area','base','br','col','embed','hr','img','input','link','meta','param','source','track','wbr'}
    def __init__(s): super().__init__(convert_charrefs=False); s.st=[]; s.bad=0
    def handle_starttag(s,tg,at):
        if tg not in s.V: s.st.append(tg)
    def handle_endtag(s,tg):
        if tg in s.V: return
        if s.st and s.st[-1]==tg: s.st.pop()
        else: s.bad+=1
def bal(x): b=Bal(); b.feed(x); return b.bad+len(b.st)
def rep(s,x,y):
    assert s.count(x)==1,('mismatch',s.count(x),x[:90]); return s.replace(x,y)
def sec(i):
    m=re.findall(r'<section id="%s">.*?</section>'%i,t,re.S); assert len(m)==1,i; return m[0]
def close_of(s,start):
    d=0
    for m in re.finditer(r'<div\b|</div>',s[start:]):
        d+=1 if m.group(0)=='<div' else -1
        if d==0: return start+m.end()
    raise AssertionError('no close')
CR='<div class="flcr"><span>Dashboard</span><svg class="ic sm" aria-hidden="true"><use href="#i-right"/></svg><b>Escape log</b></div>'
PL='<span class="cwpv" style="height:16px;margin-left:6px;vertical-align:middle;white-space:nowrap" title="Planned: waits on an app PR (the Report tab and the title Escape report)">Planned</span>'
TABS='<div style="display:flex"><span class="cwseg" role="tablist" aria-label="Escape log views"><span role="tab" aria-selected="false" class="">All escapes</span><span role="tab" aria-selected="false" class="">Possible</span><span role="tab" aria-selected="true" class="on">Report'+PL+'</span></span></div>'
CWTOOL='<div class="cwtool"><span class="cwseg"><span class="">Review queue · 7</span><span class="">Merge queue · 3</span><span class="">Digest</span><span class="">Trust</span><span class="on">Dashboard</span><span class="">Background</span></span><span style="margin-left:auto">Main is healthy · watched since 09:00</span></div>'
OLDC=('the Crew tab strip and the Dashboard tab around the page, which are the design’s placement: the built page opens at #/settings/crew/escapes/dashboard (preview #/preview/crew/escape-dashboard), behind Crew Preview, and nothing links to it yet;')
NEWC=('the Crew tab strip around the page, which is the design’s placement; the page head, which is the escape log’s (title Escape report, tabs All escapes, Possible and Report, with the Possible count left off because it is the log’s own): Waits on an app PR (the Report tab and the title; today the built page is titled Dashboard and opens at #/settings/crew/escapes/dashboard, preview #/preview/crew/escape-dashboard, behind Crew Preview, with nothing linking to it);')
WIDE=['escape-dashboard-figures','escape-dashboard-low-sample','escape-dashboard-cut-list','escape-dashboard-model-lane','escape-dashboard-window','escape-dashboard-loading','escape-dashboard-refused','escape-dashboard-empty','escape-dashboard-error']
for i in WIDE+['escape-dashboard-narrow']:
    o=sec(i); s=o
    s=rep(s,OLDC,NEWC)
    s=rep(s,' Pass 427 (app origin/main c4f463421).',' Pass 427 (app origin/main c4f463421). '+PIN)
    if i in WIDE:
        s=rep(s,CWTOOL,CR)
        s=rep(s,'<div class="t10hd"><b>Dashboard</b>','<div class="t10hd"><b>Escape report</b>')
        k=s.index('<div class="t10hd">'); e=close_of(s,k); s=s[:e]+TABS+s[e:]
    else:
        k=s.index('<div style="display:flex"><span class="t10r" style="margin-left:0;white-space:nowrap;display:inline-flex;align-items:center;gap:2px" role="link" aria-label="Open the escape log">'); e=close_of(s,k); s=s[:k]+s[e:]
        s=rep(s,'<div class="t10hd"><b>Dashboard</b>','<div class="t10hd"><b>Escape report</b>')
        k=s.index('<div class="t10hd">'); e=close_of(s,k)
        k2=s.index('<div style="display:flex;gap:6px;flex-wrap:wrap;align-items:center">',e); e2=close_of(s,k2); s=s[:e2]+TABS+s[e2:]
    assert bal(s)==0,i
    t=t.replace(o,s)
ids=re.findall(r'<section id="([^"]+)"',t); assert len(ids)==len(set(ids))
if a.dry_run: print('dry run ok'); sys.exit(0)
open(a.crew,'w',encoding='utf-8',newline='').write(t); print('Pass 428 applied')
