#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 447 (restore 10 in 30): Lead ruling, orbyn-engineering#2748. A demoted area returns to the person's ceiling once 10 merged crew
tasks land in 30 days with no escape, revert or requested change; any escape or revert resets the count. Redraws autonomy-recovering,
autonomy-criteria-met and autonomy-restored, and brings the two sentences that state the return rule (autonomy-tripped, autonomy-thresholds)
into line. Ids stay. Idempotent; --dry-run."""
import os, re, sys
from html.parser import HTMLParser
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PC=os.path.join(ROOT,'artifacts','crew-designs.html')
PIN='Pass 447 (restore 10 in 30).'
DRY='--dry-run' in sys.argv
t=open(PC,encoding='utf-8',newline='').read()
if PIN in t: print('Pass 447: already applied'); sys.exit(0)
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
def sec(i): return re.search(r'<section id="%s">.*?</section>'%i,t,re.S).group(0)
RULE=('Lead ruling (orbyn-engineering#2748): a demoted area returns to your ceiling once 10 merged crew tasks have landed in 30 days with no escape, revert or requested change; any escape or revert starts the count again. It is checked at a merge, and it is counts only. Escapes are not measured, so the Escaped column still reads Not measured and the count resets on a revert or a requested change. ')
def edit(i,pairs,capold=None,capnew=None,note=''):
    global t
    s=o=sec(i)
    for a,b in pairs: s=rep(s,a,b)
    if capold: s=rep(s,capold,capnew)
    a=s.index('</p>'); s=s[:a]+(' '+note if note else '')+' '+PIN+s[a:]
    assert bal(s)==0; t=t.replace(o,s)
# recovering
edit('autonomy-recovering',[
 ('Recovering: day 7 of 14 with no revert; 3 of 5 merges since, none reverted','Recovering: 6 of 10 clean crew merges in the last 30 days'),
 ('<div><b>0 of 3</b></div><div><b>Not measured</b></div><div>7 days<span class=t13sub>3 merges</span></div>','<div><b>0 of 6</b></div><div><b>Not measured</b></div><div>30 days<span class=t13sub>6 merges</span></div>'),
 ('<div><span>7 of the 14 days with no revert.</span></div><div><span>3 of the 5 merges needed since then, none reverted. Nothing returns before both counts are met.</span></div>','<div><span>6 of the 10 merged crew tasks needed in the last 30 days.</span></div><div><span>None had an escape, a revert or a requested change. Nothing returns before 10 are in.</span></div>'),
 ('A new revert in this area starts the count again.','Any escape or revert in this area starts the count again.')],
 'the days since the last revert with none, out of 14, and the merges since then with none reverted, out of the 5 needed (Proposed). Both have to be met. A new revert starts the count again, and the panel says so.',
 RULE+'While an area is lowered the row counts toward its return in plain counts, never a bar: the clean merged crew tasks in the last 30 days, out of the 10 needed. Any escape or revert starts the count again, and the panel says so.')
# criteria met
edit('autonomy-criteria-met',[
 ('<div><b>0 of 6</b></div><div><b>Not measured</b></div><div>14 days<span class=t13sub>6 merges</span></div><div><b>docs/guides</b>','<div><b>0 of 10</b></div><div><b>Not measured</b></div><div>30 days<span class=t13sub>10 merges</span></div><div><b>docs/guides</b>'),
 ('<div><span>No revert for 14 of the 14 days.</span></div><div><span>6 merges since then, none reverted (5 needed).</span></div>','<div><span>10 merged crew tasks in the last 30 days (10 needed).</span></div><div><span>None had an escape, a revert or a requested change.</span></div>'),
 ('Both counts are met, but the restore is checked','The count is met, but the restore is checked')],
 'The criteria are met, and the area has not returned yet.',RULE+'The criteria are met, and the area has not returned yet.')
# restored
edit('autonomy-restored',[
 ('<div><b>0 of 6</b></div><div><b>Not measured</b></div><div>14 days<span class=t13sub>6 merges</span></div><div><b>docs/guides</b>','<div><b>0 of 10</b></div><div><b>Not measured</b></div><div>30 days<span class=t13sub>10 merges</span></div><div><b>docs/guides</b>'),
 ('web/auth returned to your ceiling at the next merge, at 16:10.','web/auth returned to your ceiling at the next merge, at 16:10, after 10 clean crew merges in 30 days.')],
 'At the first merge after the criteria are met',RULE+'At the first merge after the criteria are met')
# the two sentences that state the return rule
edit('autonomy-tripped',[('14 days have passed since the last revert with none, and 5 merges since then with none reverted (Proposed)','10 merged crew tasks land in 30 days with no escape, revert or requested change; any escape or revert starts the count again')],note='The “It returns when” line now states the Lead’s return rule (10 merged crew tasks in 30 days); it had read 14 days and 5 merges.')
edit('autonomy-thresholds',[
 ('A demoted area goes back to Full once 14 days have passed since its last revert and 5 merges since then were none reverted. Checked at a merge; counts only.','A demoted area goes back to Full once 10 merged crew tasks have landed in 30 days with no escape, revert or requested change. Any escape or revert starts the count again. Checked at a merge; counts only.'),
 ('<span class="sv ro">14 days, 5 merges · Proposed</span>','<span class="sv ro">10 merges in 30 days</span>'),
 ('20 merges in 30 days · Proposed<span class="cwpv">Planned</span>','20 merges in 30 days · Proposed<span class="cwpv">Post-beta</span>')],note='The Return when row now states the Lead’s rule (10 merged crew tasks in 30 days, no escape, revert or requested change; not Proposed any more). Earn upward is Post-beta (autonomy-promoted).',capold='Earning upward is Planned.',capnew='Earning upward is Post-beta.')
ids=re.findall(r'<section id="([^"]+)"',t); assert len(ids)==len(set(ids))
if DRY: print('dry run ok'); sys.exit(0)
open(PC,'w',encoding='utf-8',newline='').write(t); print('Pass 447 applied')
