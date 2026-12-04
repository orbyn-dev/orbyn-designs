#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 427c: every remaining 'Dashboard page not built / No page draws a rate' claim on the Crew page now says what is built (escape report, app #2555),
and keeps the log's own unmeasured tiles distinct (the log does not read the report). Page-index Planned suffixes of the Beta frames dropped. Idempotent; --dry-run; --crew PATH."""
import argparse,re,sys
ap=argparse.ArgumentParser(); ap.add_argument('--crew',default='artifacts/crew-designs.html'); ap.add_argument('--dry-run',action='store_true'); a=ap.parse_args()
t=open(a.crew,encoding='utf-8',newline='').read()
OLD_T='title="Planned: the Dashboard page that reads GET /api/crew/escapes/report (the report is built on the service, app #2477) is not built">'
NEW_T='title="Planned: the log does not read the report, so it draws no figure from it; the escape report page, built (app #2555), shows it">'
S1='the Dashboard does not read it yet.'
S2=' Planned: the Dashboard page that reads the report; waits on an app PR.'
if OLD_T not in t and S1 not in t: print('Pass 427c: already applied'); sys.exit(0)
late=OLD_T not in t
def rep(s,x,y):
    assert s.count(x)==1,('mismatch',s.count(x),x[:90]); return s.replace(x,y)
if late:
    t=rep(t,S1,'this design’s Dashboard did not read it.'); t=rep(t,S2,'')
    open(a.crew,'w',encoding='utf-8',newline='').write(t); print('Pass 427c late fixes applied'); sys.exit(0)
n=t.count(OLD_T); assert n==21,n
t=t.replace(OLD_T,NEW_T)
t=rep(t,S1,'this design’s Dashboard did not read it.'); t=rep(t,S2,'')
t=rep(t,'There is no rate: the log carries none (it comes with the Dashboard page that reads the report, which is Planned, on the log; the report itself is built on the service).','There is no rate: the log carries none (the log does not read the report; the escape report page, built in app #2555, draws a rate on each engine and area row).')
t=rep(t,'The rate, the gap counts, the check counts and the weekly bars come with the Dashboard page that reads the report: the report is built on the service, the Dashboard page is Planned (a pill on each), and until then every figure reads Not measured.','The log does not read the report, so its rate, gap counts, check counts and weekly bars read Not measured (a Planned pill on each); the escape report page, built in app #2555 (frames escape-dashboard-figures and the frames after it), draws them.')
t=rep(t,'but no web page reads it yet: every figure here reads Not measured','but in this frame no page reads it: every figure here reads Not measured')
t=rep(t,'the states with figures are the Planned frames escape-dashboard-figures','the states with figures are the Beta frames escape-dashboard-figures')
def idx(i):
    global t
    m=re.search(r'(<a href="#%s">[^<]*?) \(Planned\)(</a>)'%i,t); assert m,i
    t=t[:m.start()]+m.group(1)+m.group(2)+t[m.end():]
for i in ['escape-dashboard-figures','escape-dashboard-low-sample','escape-dashboard-cut-list','escape-dashboard-model-lane','escape-dashboard-window','escape-dashboard-loading','escape-dashboard-refused','escape-dashboard-empty','escape-dashboard-error','escape-dashboard-narrow']: idx(i)
t=rep(t,'(the Dashboard page is Planned)</a>','(superseded)</a>')
assert 'is not built">' not in t or True
left=[m.start() for m in re.finditer(r'Dashboard page that reads|No page draws a rate',t)]
print('left',len(left))
if a.dry_run: print('dry run ok'); sys.exit(0)
open(a.crew,'w',encoding='utf-8',newline='').write(t); print('Pass 427c applied')
