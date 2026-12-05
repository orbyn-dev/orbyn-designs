#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 446 (autonomy post-beta): Lead ruling, orbyn-engineering#2748. "Start low" and earning upward from a first On are post-beta.
autonomy-promoted and review-promoted are marked Post-beta and say what the beta does instead. Ids stay. Idempotent; --dry-run."""
import os, re, sys
from html.parser import HTMLParser
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PC=os.path.join(ROOT,'artifacts','crew-designs.html')
PIN='Pass 446 (autonomy post-beta).'
DRY='--dry-run' in sys.argv
t=open(PC,encoding='utf-8',newline='').read()
if PIN in t: print('Pass 446: already applied'); sys.exit(0)
class Bal(HTMLParser):
    V={'area','base','br','col','embed','hr','img','input','link','meta','param','source','track','wbr'}
    def __init__(s): super().__init__(convert_charrefs=False); s.st=[]; s.bad=0
    def handle_starttag(s,tg,a):
        if tg not in s.V: s.st.append(tg)
    def handle_endtag(s,tg):
        if tg in s.V: return
        if s.st and s.st[-1]==tg: s.st.pop()
        else: s.bad+=1
def bal(x): b=Bal(); b.feed(x); return b.bad+len(b.st)
def rep(s,a,b):
    assert s.count(a)==1,('mismatch',a[:90],s.count(a)); return s.replace(a,b)
BETA=('Post-beta (Lead ruling, orbyn-engineering#2748): the beta has no “start low” and no earning upward from a first On. In the beta an area is only ever restored to the person’s ceiling after the circuit breaker demoted it, once 10 merged crew tasks land in 30 days with no escape, revert or requested change (autonomy-recovering, autonomy-criteria-met and autonomy-restored draw that return; their counts and window are not yet changed to the 10-in-30 rule). ')
m=re.search(r'<section id="autonomy-promoted">.*?</section>',t,re.S); s=o=m.group(0)
s=rep(s,'<h2>Autopilot by area: earning upward (Planned)</h2>','<h2>Autopilot by area: earning upward (Post-beta)</h2>')
s=rep(s,'<p>Planned: earning upward is not in v1 and not built. An area could also earn autonomy:','<p>'+BETA+'This frame draws the idea for after the beta, and is not built. An area could also earn autonomy:')
a=s.index('</p>'); s=s[:a]+' '+PIN+s[a:]
assert bal(s)==0; t=t.replace(o,s)
m=re.search(r'<section id="review-promoted">.*?</section>',t,re.S); s=o=m.group(0)
s=rep(s,'<h2>Review queue: items from a promoted area (Planned)</h2>','<h2>Review queue: items from a promoted area (Post-beta)</h2>')
s=rep(s,'<p>Planned: earning upward is not in v1 and not built (Autopilot by area draws no promotion).','<p>'+BETA+'Planned for after the beta, not built (Autopilot by area draws no promotion).')
a=s.index('</p>'); s=s[:a]+' '+PIN+s[a:]
assert bal(s)==0; t=t.replace(o,s)
t=rep(t,'<a href="#autonomy-promoted">Autopilot by area: earning upward (Planned)</a>','<a href="#autonomy-promoted">Autopilot by area: earning upward (Post-beta)</a>')
t=rep(t,'<a href="#review-promoted">Review queue: items from a promoted area (Planned)</a>','<a href="#review-promoted">Review queue: items from a promoted area (Post-beta)</a>')
ids=re.findall(r'<section id="([^"]+)"',t); assert len(ids)==len(set(ids))
if DRY: print('dry run ok'); sys.exit(0)
open(PC,'w',encoding='utf-8',newline='').write(t); print('Pass 446 applied')
