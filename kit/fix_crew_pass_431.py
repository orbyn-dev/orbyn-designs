#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 431 (app origin/main 3c251fdeb; app #2597 merged as 3c251fdeb): the escape report page head is built (title Escape report, the Report tab), so the ten escape-dashboard-* frames lose the Planned pill on the Report tab and the Waits-on-an-app-PR notes, and cite reportTab.test.tsx. Idempotent; --dry-run; --crew PATH."""
import argparse,re,sys
ap=argparse.ArgumentParser(); ap.add_argument('--crew',default='artifacts/crew-designs.html'); ap.add_argument('--dry-run',action='store_true'); a=ap.parse_args()
PIN='Pass 431 (app origin/main 3c251fdeb).'
t=open(a.crew,encoding='utf-8',newline='').read()
if PIN in t: print('Pass 431: already applied'); sys.exit(0)
def rep(s,x,y):
    assert s.count(x)==1,('mismatch',s.count(x),x[:100]); return s.replace(x,y)
PL='<span class="cwpv" style="height:16px;margin-left:6px;vertical-align:middle;white-space:nowrap" title="Planned: waits on an app PR (the Report tab and the title Escape report)">Planned</span>'
OLD=('the page head, which is the escape log’s (title Escape report, tabs All escapes, Possible and Report, with the Possible count left off because it is the log’s own): Waits on an app PR (the Report tab and the title; today the built page is titled Dashboard and opens at #/settings/crew/escapes/dashboard, preview #/preview/crew/escape-dashboard, behind Crew Preview, with nothing linking to it);')
NEW=('the page head, which is the escape log’s: title Escape report and the tabs All escapes, Possible and Report (Report selected; Possible carries no count on this page), with no “Open the escape log” link in the head (the links above the lists stay); the page opens from the Report tab of the escape log at #/settings/crew/escapes/dashboard (preview #/preview/crew/escape-dashboard), behind Crew Preview;')
TT='reportTab.test.tsx ‘escape-dashboard-figures: All escapes, Possible and Report each select their own tab, and the report page is titled Escape report’'
IDS=['escape-dashboard-figures','escape-dashboard-low-sample','escape-dashboard-cut-list','escape-dashboard-model-lane','escape-dashboard-window','escape-dashboard-loading','escape-dashboard-refused','escape-dashboard-empty','escape-dashboard-error','escape-dashboard-narrow']
for i in IDS:
    m=re.search(r'<section id="%s">.*?</section>'%i,t,re.S); o=m.group(0); s=o
    s=rep(s,PL,'')
    s=rep(s,OLD,NEW)
    s=rep(s,'app pull request #2555,','app pull requests #2555 and #2597,')
    k=s.index('). Not asserted: pixels'); s=s[:k]+'; web/src/features/crew/escape/live/'+TT+s[k:]
    if i=='escape-dashboard-refused':
        s=rep(s,'the banner’s words “The Escape report shows 30, 60 or 90 days”, where the app still says “The Dashboard” (Waits on an app PR); ','')
    s=rep(s,' Pass 428 (app origin/main c4f463421).',' Pass 428 (app origin/main c4f463421). '+PIN) if s.count(' Pass 428 (app origin/main c4f463421).')==1 else s
    assert PIN in s,i
    t=t.replace(o,s)
ids=re.findall(r'<section id="([^"]+)"',t); assert len(ids)==len(set(ids))
if a.dry_run: print('dry run ok'); sys.exit(0)
open(a.crew,'w',encoding='utf-8',newline='').write(t); print('Pass 431 applied')
