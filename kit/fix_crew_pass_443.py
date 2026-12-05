#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 443: Needs you inbox row for manual_check (Eng 2, M23). One new Planned frame in crew-designs.html:
needs-one-source-inbox-manual-check. Idempotent; --dry-run."""
import os, re, sys
from html.parser import HTMLParser
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PC=os.path.join(ROOT,'artifacts','crew-designs.html'); IDS=os.path.join(ROOT,'briefs','engineering-design-match','ids.txt')
NEW='needs-one-source-inbox-manual-check'; SRC='needs-one-source-inbox'
DRY='--dry-run' in sys.argv
t=open(PC,encoding='utf-8',newline='').read()
if 'id="'+NEW+'"' in t: print('Pass 443: already applied'); sys.exit(0)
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
    assert s.count(a)==1,('mismatch',a[:90]); return s.replace(a,b)
m=re.search(r'<section id="'+SRC+'">.*?</section>',t,re.S); src=m.group(0)
tail=src[src.index('</p>')+4:]
tail=rep(tail,'<span class="fil on">Needs you 4</span><span class="fil">Approvals 1</span><span class="fil">Questions 1</span><span class="fil">Merges 2</span>','<span class="fil on">Needs you 1</span><span class="fil">Approvals 0</span><span class="fil">Questions 0</span><span class="fil">Merges 0</span>')
a=tail.index('<div class="nyi"><span class="rk">1</span>'); z=tail.index('</div></div></main>')
row=('<div class="nyi"><span class="rk">1</span><div class="tt"><b>Check the redirect on a real phone</b><div class="m"><span>Task task-9c41</span></div>'
     '<div class="cost">A check only a person can make is waiting.</div></div><div class="ac"><span class="btn">Open the check</span></div></div>')
tail=tail[:a]+row+tail[z:]
# the sidebar's Crew count reads the same field: 1
tail=rep(tail,'<span class="cwpv">Preview</span><span class="n">4</span>','<span class="cwpv">Preview</span><span class="n">1</span>')
CAP=('<p>Planned: the Inbox draws no row for this kind today. The one needs-you field has it as manual_check (crates/orbyn-contracts/src/crew/needs_you.rs; built in crates/orbyn-core/src/crew/needs_you.rs): a task whose worker is held on a check only a person can make (a manual check, report-manual; the Map says Needs you, the task is needs_person). '
     'The row is one task row: the task’s name as its title, its id (“Task task-9c41”), the task’s own scrubbed reason when it has one and otherwise the service’s fixed sentence “A check only a person can make is waiting.”, and one action, Open the check, which opens the task page (#/crew/flow/task/&lt;id&gt;) where the person passes or fails the check; it writes nothing itself. '
     'It has no Dismiss, because the wait ends when the person decides the check (crew_decide_manual_check), and the row leaves the list then. It has no chip of its own: it counts under Needs you only, and in the sidebar’s Crew number, so the sidebar and the field agree. Like the merge held at the gate it shows no waiting time and no risk or path, because the item carries none. '
     'Designer-worded: the task name and the button’s words, “Open the check”. The Approvals, Questions and Merges chips read 0 here only because this sample has no such wait. Sample data. Pass 443 (design, from Eng 2’s request for the last piece of M23).</p>')
sec='<section id="'+NEW+'"><h2>Needs you inbox: a check only a person can make<span class="sbb-label">Planned</span></h2>'+CAP+tail
assert bal(sec)==0
t=t.replace(src,src+sec)
lk='<a href="#'+SRC+'">Needs you inbox: the same three waits, from one field (Planned)</a>'
t=rep(t,lk,lk+'<a href="#'+NEW+'">Needs you inbox: a check only a person can make (Planned)</a>')
ids=open(IDS,encoding='utf-8').read()
if DRY: print('dry run ok'); sys.exit(0)
open(PC,'w',encoding='utf-8',newline='').write(t)
if NEW not in ids: open(IDS,'a',encoding='utf-8',newline='').write(('' if ids.endswith('\n') else '\n')+NEW+'\n')
print('Pass 443 applied')
