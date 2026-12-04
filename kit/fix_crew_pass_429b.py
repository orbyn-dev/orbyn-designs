#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 429b: escape-route-shifted names the minimum-merges setting (stored, 1 to 1,000, default 10) instead of a fixed 10. Idempotent; --dry-run; --crew PATH."""
import argparse,re,sys
ap=argparse.ArgumentParser(); ap.add_argument('--crew',default='artifacts/crew-designs.html'); ap.add_argument('--dry-run',action='store_true'); a=ap.parse_args()
t=open(a.crew,encoding='utf-8',newline='').read()
m=re.search(r'<section id="escape-route-shifted">.*?</section>',t,re.S); o=m.group(0); s=o
def rep(x,y):
    global s
    assert s.count(x)==1,('mismatch',s.count(x),x[:90]); s=s.replace(x,y)
if 'minimum merges (default 10)' in s: print('Pass 429b: already applied'); sys.exit(0)
rep('both at the threshold; not run','both at the minimum merges; not run')
rep('With any engine under 10 merges it says “The engines are not shown as equal here: both need at least 10 merges in this area, and they don’t.','With any engine under the minimum merges (default 10) it says “The engines are not shown as equal here: both need at least 10 merges in this area, and they don’t.')
rep('and they don’t. The Router does not read escape counts in v1, so they did not decide, and you can pin either engine.” While','and they don’t. The Router does not read escape counts in v1, so they did not decide, and you can pin either engine.” The minimum is the project’s stored setting (1 to 1,000, default 10), as in the escape log: the 10 in this wording and in the What this changes box is the default, and the app still hard-codes it there (Waits on an app PR: name the setting); the low sample line under the rows already reads the stored value. While')
rep('or a single engine at the threshold it says only','or a single engine at the minimum it says only')
rep('both have at least 10 merges in the area','both have at least the minimum merges (default 10) in the area')
if a.dry_run: print('dry run ok'); sys.exit(0)
t=t.replace(o,s); open(a.crew,'w',encoding='utf-8',newline='').write(t); print('Pass 429b applied')
