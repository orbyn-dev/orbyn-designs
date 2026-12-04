#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 430b: escape-route-shifted caption: only the not-equal sentence names the stored minimum; this frame's What this changes box names no number (the counts variant's box does). Idempotent; --dry-run; --crew PATH."""
import argparse,re,sys
ap=argparse.ArgumentParser(); ap.add_argument('--crew',default='artifacts/crew-designs.html'); ap.add_argument('--dry-run',action='store_true'); a=ap.parse_args()
t=open(a.crew,encoding='utf-8',newline='').read()
m=re.search(r'<section id="escape-route-shifted">.*?</section>',t,re.S); o=m.group(0); s=o
def rep(x,y):
    global s
    assert s.count(x)==1,('mismatch',s.count(x),x[:90]); s=s.replace(x,y)
if 'names no number' in s: print('Pass 430b: already applied'); sys.exit(0)
rep('the sentence and the What this changes box name it, so with a stored minimum of 20 they read “at least 20 merges”, and the low sample line under the rows reads it too.','the not-equal sentence names it, so with a stored minimum of 20 it reads “at least 20 merges”, and the low sample line under the rows reads it too; the What this changes box drawn here names no number (the tie-break box of escape-route-counts does).')
if a.dry_run: print('dry run ok'); sys.exit(0)
t=t.replace(o,s); open(a.crew,'w',encoding='utf-8',newline='').write(t); print('Pass 430b applied')
