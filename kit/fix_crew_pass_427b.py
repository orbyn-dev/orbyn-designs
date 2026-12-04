#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 427b: escape-settings 'Merges before a rate' now says the report page draws the rates (built, app #2555). Idempotent; --dry-run; --crew PATH."""
import argparse,sys
ap=argparse.ArgumentParser(); ap.add_argument('--crew',default='artifacts/crew-designs.html'); ap.add_argument('--dry-run',action='store_true'); a=ap.parse_args()
t=open(a.crew,encoding='utf-8',newline='').read()
OLD=('the report withholds a rate under it). No page draws a rate yet<span class="cwpv" style="height:16px;margin-left:6px;vertical-align:middle;white-space:nowrap" title="Planned: the Dashboard page that reads GET /api/crew/escapes/report (the report is built on the service, app #2477) is not built">Planned</span>.</small>')
NEW='the report withholds a rate under it). The escape Dashboard shows a rate on each engine and area row from this many merges, and says Not enough merges yet under it.</small>'
if OLD not in t: print('Pass 427b: already applied'); sys.exit(0)
assert t.count(OLD)==1
if a.dry_run: print('dry run ok'); sys.exit(0)
open(a.crew,'w',encoding='utf-8',newline='').write(t.replace(OLD,NEW)); print('Pass 427b applied')
