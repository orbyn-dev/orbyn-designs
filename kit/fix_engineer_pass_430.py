#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 430 (app origin/main b6791c3ef; app #2601 merged as c7fb6fb88): summary-work-group redrawn: a failed command stays inside its Ran group, the two fetches read as one row. Idempotent; --dry-run."""
import os, re, sys
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P1=os.path.join(ROOT,'artifacts','engineer-designs.html')
PIN='Pass 430 (app origin/main b6791c3ef).'
DRY='--dry-run' in sys.argv
t=open(P1,encoding='utf-8',newline='').read()
if PIN in t: print('Pass 430: already applied'); sys.exit(0)
def rep(s,a,b):
    assert s.count(a)==1,('mismatch',s.count(a),a[:90]); return s.replace(a,b)
m=re.search(r'<section id="summary-work-group">.*?</section>',t,re.S); o=m.group(0); s=o
s=rep(s,'<span class="tla">Ran 5 commands</span>','<span class="tla">Ran 6 commands · <span class="fail" style="font-weight:400">1 failed</span></span>')
a=s.index('<div class="tg"><div class="tcr s-fail"'); b=s.index('<div class="tg">',a+10); s=s[:a]+s[b:]
CH='<span class="chev"><svg class="ic sm" aria-hidden="true"><use href="#i-right"/></svg></span></div></div>'
f1='<div class="tg"><div class="tcr" role="button" tabindex="0" aria-expanded="false"><span class="tic"><svg class="ic sm" aria-hidden="true"><use href="#i-globe"/></svg></span><span class="lb"><span class="tla">Fetched</span><span class="tlb">example.com</span></span><span class="du">1.1s</span>'+CH
f2='<div class="tg"><div class="tcr" role="button" tabindex="0" aria-expanded="false"><span class="tic"><svg class="ic sm" aria-hidden="true"><use href="#i-minus"/></svg></span><span class="lb"><span class="tla">Fetched</span><span class="tlb">example.com</span></span><span class="du">No result reported · ended without one</span>'+CH
new='<div class="tg"><div class="tcr" role="button" tabindex="0" aria-expanded="false"><span class="tic"><svg class="ic sm" aria-hidden="true"><use href="#i-globe"/></svg></span><span class="lb"><span class="tla">Fetched 2 pages · 1 no result reported</span></span><span class="du">1.1s</span>'+CH
s=rep(s,f1+f2,new)
s=rep(s,'Calls of one kind that ran in a row sit under one count. Failures are counted apart, never added to the successes: a failed command stands as its own row, marked with a cross, outside the “Ran” count; a call with no reported result stands as its own row that says so and is not marked as a failure.','Calls of one kind that ran in a row sit under one count, with no cap of five. Failures are counted apart, never added to the successes: a failed command stays inside its “Ran” group, which reads “Ran 6 commands · 1 failed” with only the failed count in the danger colour; the two fetches read as one row, “Fetched 2 pages · 1 no result reported”, which is not marked as a failure.')
s=rep(s,' Pass 392 (app origin/main 99fdc02a6).</p>',' Not asserted: the line under the list (“16 tool calls · 14 succeeded · 1 failed · 1 no result reported”), the durations and the danger colour of the failed count. Pass 392 (app origin/main 99fdc02a6). '+PIN+'</p>')
t=t.replace(o,s)
ids=re.findall(r'<section id="([^"]+)"',t); assert len(ids)==len(set(ids)); assert len(t.encode())<16_600_000
if DRY: print('dry run ok'); sys.exit(0)
open(P1,'w',encoding='utf-8',newline='').write(t); print('Pass 430 applied')
