#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 429c: escape-route-shifted: the unequal sentence is only for two or more engines; one engine, under the minimum or at it, gets the neutral sentence. Idempotent; --dry-run; --crew PATH."""
import argparse,re,sys
ap=argparse.ArgumentParser(); ap.add_argument('--crew',default='artifacts/crew-designs.html'); ap.add_argument('--dry-run',action='store_true'); a=ap.parse_args()
t=open(a.crew,encoding='utf-8',newline='').read()
m=re.search(r'<section id="escape-route-shifted">.*?</section>',t,re.S); o=m.group(0); s=o
def rep(x,y):
    global s
    assert s.count(x)==1,('mismatch',s.count(x),x[:90]); s=s.replace(x,y)
if 'one engine, under the minimum or at it' in s: print('Pass 429c: already applied'); sys.exit(0)
rep('With any engine under the minimum merges (default 10) it says','With two or more engines and any under the minimum merges (default 10) it says')
rep('with no project, with an empty area or a single engine at the minimum it says only','with no project, with an empty area, or with one engine, under the minimum or at it, it says only')
rep('and the app still hard-codes it there (Waits on an app PR: name the setting);','and the app still hard-codes it there (Waits on an app PR: name the setting). The app also picks the unequal sentence for one engine under the minimum, because it checks only that some engine is low sample; the design gives one engine the neutral sentence, with no claim of equality or about merges (Waits on an app PR: ask for two or more engines first);')
if a.dry_run: print('dry run ok'); sys.exit(0)
t=t.replace(o,s); open(a.crew,'w',encoding='utf-8',newline='').write(t); print('Pass 429c applied')
