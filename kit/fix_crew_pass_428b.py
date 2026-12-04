#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 428b: 'the Dashboard' that means the escape report is named the Escape report (refused banner, captions, the cut-list cross reference). Idempotent; --dry-run; --crew PATH."""
import argparse,re,sys
ap=argparse.ArgumentParser(); ap.add_argument('--crew',default='artifacts/crew-designs.html'); ap.add_argument('--dry-run',action='store_true'); a=ap.parse_args()
t=open(a.crew,encoding='utf-8',newline='').read()
def rep(s,x,y):
    assert s.count(x)==1,('mismatch',s.count(x),x[:90]); return s.replace(x,y)
if '<span>The Dashboard shows 30, 60 or 90 days.' not in t: print('Pass 428b: already applied'); sys.exit(0)
t=rep(t,'<span>The Dashboard shows 30, 60 or 90 days.','<span>The Escape report shows 30, 60 or 90 days.')
t=rep(t,'The Dashboard with real figures: what the report gives','The Escape report with real figures: what the report gives')
t=rep(t,'The Dashboard in a narrow window (640 px), the layout only.','The Escape report in a narrow window (640 px), the layout only.')
t=rep(t,'(the Dashboard’s “Showing the 16 busiest areas. More areas had merges.” is another c','(the Escape report’s “Showing the 16 busiest areas. More areas had merges.” is another c')
# the refused frame: the banner text waits on an app PR (the app still says The Dashboard)
m=re.search(r'<section id="escape-dashboard-refused">.*?</section>',t,re.S); s=m.group(0)
s=rep(s,'Not asserted: pixels, colours, motion;','Not asserted: pixels, colours, motion; the banner’s words “The Escape report shows 30, 60 or 90 days”, where the app still says “The Dashboard” (Waits on an app PR);')
t=t.replace(m.group(0),s)
if a.dry_run: print('dry run ok'); sys.exit(0)
open(a.crew,'w',encoding='utf-8',newline='').write(t); print('Pass 428b applied')
