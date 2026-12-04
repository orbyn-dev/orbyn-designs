#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 430 (app origin/main b6791c3ef; app #2598): escape-route-shifted: the stored minimum is named in the sentence and the box, one engine gets the neutral sentence; the Waits-on-an-app-PR notes go. Idempotent; --dry-run; --crew PATH."""
import argparse,re,sys
ap=argparse.ArgumentParser(); ap.add_argument('--crew',default='artifacts/crew-designs.html'); ap.add_argument('--dry-run',action='store_true'); a=ap.parse_args()
PIN='Pass 430 (app origin/main b6791c3ef).'
t=open(a.crew,encoding='utf-8',newline='').read()
if PIN in t: print('Pass 430: already applied'); sys.exit(0)
m=re.search(r'<section id="escape-route-shifted">.*?</section>',t,re.S); o=m.group(0); s=o
def rep(x,y):
    global s
    assert s.count(x)==1,('mismatch',s.count(x),x[:90]); s=s.replace(x,y)
i=s.index(' The minimum is the project’s stored setting'); j=s.index('already reads the stored value.')+len('already reads the stored value.')
s=s[:i]+' The minimum is the project’s stored setting (1 to 1,000, default 10), as in the escape log: the sentence and the What this changes box name it, so with a stored minimum of 20 they read “at least 20 merges”, and the low sample line under the rows reads it too. One engine, under the minimum or at it, gets the neutral sentence, with no claim of equality or about merges.'+s[j:]
rep('‘escape-route-shifted: a failed read says it can\'t read, never a zero’;','‘escape-route-shifted: a failed read says it can\'t read, never a zero’, ‘escape-route-shifted: the not-equal sentence and the tie-break rule name the stored minimum, not a fixed 10’ and ‘escape-route-shifted: one engine under the minimum says nothing of equal engines or of merges’;')
rep('app pull requests #2552 and #2589,','app pull requests #2552, #2589 and #2598,')
rep(' Pass 429 (app origin/main abb2891df).</p>',' Pass 429 (app origin/main abb2891df). '+PIN+'</p>')
assert 'Waits on an app PR: name' not in s and 'ask for two or more' not in s
if a.dry_run: print('dry run ok'); sys.exit(0)
t=t.replace(o,s); open(a.crew,'w',encoding='utf-8',newline='').write(t); print('Pass 430 applied')
