#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 427d: escape-dashboard-cut-list sample totals scaled under the 5,000-escape cap (escape-limit frame): 1,200 confirmed + 3,000 possible + 450 dismissed = 4,650.
The 16 area rows are scaled to fit each total and each rate is recomputed (confirmed / merges, shown to one decimal; the rate shows from 10 merges). Asserts the cap. Idempotent; --dry-run; --crew PATH."""
import argparse,re,sys
ap=argparse.ArgumentParser(); ap.add_argument('--crew',default='artifacts/crew-designs.html'); ap.add_argument('--dry-run',action='store_true'); a=ap.parse_args()
t=open(a.crew,encoding='utf-8',newline='').read()
CAP=5000; NEW=(1200,3000,450)
m=re.search(r'<section id="escape-dashboard-cut-list">.*?</section>',t,re.S); s=m.group(0)
if '4,650' in s or '>1,200<' in s and '1,412' not in s: print('Pass 427d: already applied'); sys.exit(0)
n=lambda x:int(x.replace(',',''))
f=lambda x:format(x,',')
def rep(x,a_,b):
    assert x.count(a_)==1,('mismatch',x.count(a_),a_[:80]); return x.replace(a_,b)
assert sum(NEW)<CAP
# tile
s=rep(s,'<span class="t10b">1,412<small>confirmed</small></span><span class="t10s">3,602 possible · 531 dismissed,','<span class="t10b">1,200<small>confirmed</small></span><span class="t10s">3,000 possible · 450 dismissed,')
rowre=re.compile(r'<div><b>([^<]+)</b></div><div>([\d,]+)</div><div>([\d,]+)</div><div>([\d,]+) · ([\d,]+)</div><div>(<b>[\d.]+%</b>|<div|[^<]*<small>[^<]*</small>)')
rows=list(re.finditer(r'<div><b>([^<]+)</b></div><div>([\d,]+)</div><div>([\d,]+)</div><div>([\d,]+) · ([\d,]+)</div>',s))
assert len(rows)==16,len(rows)
C=sum(n(r.group(3)) for r in rows); P=sum(n(r.group(4)) for r in rows); D=sum(n(r.group(5)) for r in rows)
fc,fp,fd=min(1,NEW[0]/C)*.97,NEW[1]/P*.97,NEW[2]/D*.97
out=s; tot=[0,0,0]; sc=[]
for r in rows:
    mg=n(r.group(2)); c=int(n(r.group(3))*fc); p=int(n(r.group(4))*fp); d=int(n(r.group(5))*fd)
    tot[0]+=c; tot[1]+=p; tot[2]+=d; sc.append((r,mg,c,p,d))
assert tot[0]<=NEW[0] and tot[1]<=NEW[1] and tot[2]<=NEW[2],tot
assert sum(NEW)<CAP and tot[0]+tot[1]+tot[2]<CAP
# rebuild from the end so offsets hold; the Rate cell follows each row
for r,mg,c,p,d in reversed(sc):
    end=r.end(); rest=out[end:]
    rm=re.match(r'<div>(<b>[\d.]+%</b>)</div>',rest)
    rate_new=None
    if rm:
        rate_new='<div><b>%.1f%%</b></div>'%(c/mg*100); tail=rest[rm.end():]
    else: tail=rest
    seg='<div><b>%s</b></div><div>%s</div><div>%s</div><div>%s · %s</div>'%(r.group(1),f(mg),f(c),f(p),f(d))+(rate_new or '')
    out=out[:r.start()]+seg+tail
assert out.count('<b>')>=16
if a.dry_run: print('dry run ok',tot); sys.exit(0)
t=t.replace(m.group(0),out)
open(a.crew,'w',encoding='utf-8',newline='').write(t); print('Pass 427d applied',tot)
