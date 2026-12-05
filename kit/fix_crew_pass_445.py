#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 445: the Crew Inbox row for a terminal attention item (orbyn-engineering#2737, W10), with a secret variant.
Two Planned frames in crew-designs.html: attention-inbox, attention-inbox-secret. Idempotent; --dry-run."""
import os, re, sys
from html.parser import HTMLParser
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PC=os.path.join(ROOT,'artifacts','crew-designs.html'); IDS=os.path.join(ROOT,'briefs','engineering-design-match','ids.txt')
SRC='needs-one-source-inbox-manual-check'; NEW=['attention-inbox','attention-inbox-secret']
DRY='--dry-run' in sys.argv
t=open(PC,encoding='utf-8',newline='').read()
if 'id="attention-inbox"' in t: print('Pass 445: already applied'); sys.exit(0)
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
m=re.search(r'<section id="'+SRC+'">.*?</section>',t,re.S); src=m.group(0)
tail=src[src.index('</p>')+4:]
a=tail.index('<div class="nyi"><span class="rk">1</span>'); z=tail.index('</div></div></main>')
def nyi(n,title,line,cost,primary):
    return ('<div class="nyi"><span class="rk">%d</span><div class="tt"><b>%s</b><div class="m"><span>%s</span></div><div class="cost">%s</div></div>'
            '<div class="ac"><span class="btn">Open terminal</span><span class="ghost">Dismiss</span></div></div>')%(n,title,line,cost)
def build(rows,count):
    x=tail[:a]+''.join(rows)+tail[z:]
    x=rep(x,'<span class="fil on">Needs you 1</span>','<span class="fil on">Needs you %d</span>'%count)
    x=rep(x,'<span class="cwpv">Preview</span><span class="n">1</span>','<span class="cwpv">Preview</span><span class="n">%d</span>'%count)
    return x
CAP=('Planned: the Inbox draws no row for this kind today (orbyn-engineering#2737). Built elsewhere: the service detects an engine console that stopped and waits (docs/cli-agent-attention.md, W10), appends the orbyn.terminal_attention event and answers GET /api/threads/{id}/terminal-attention; the thread draws the item (attention-thread, attention-password) and the toast, the system notification and the terminal tab dot follow. This frame adds the same wait to the one Needs you list. '
     'The row is one terminal: the engine and what it wants as the title, “Thread · terminal” under it, and the terminal’s own question line as plain text (never markup or a link, attention-hostile) with how long it has been silent. Two actions, as in the thread: Open terminal goes to the thread and brings that terminal forward and writes nothing; Dismiss hides the item on this device only and changes nothing on the service (a dismissed item stays dismissed here until the terminal waits again with a new id). '
     'There is no Answer here, Yes or No on the Inbox row: answering stays in the thread (attention-answer), so the Inbox only leads there. The row leaves the list when the service clears the item (the person typed in the terminal, it printed again, or it closed); turning the setting off clears nothing, as decided with the Designer on 29 Nov (#1764). '
     'It has no chip of its own: it counts under Needs you and in the sidebar’s Crew number, once per terminal (the service keeps one active item per terminal, at most 8 per thread), so those agree. Like the manual check it shows no risk or path. '
     'Designer-worded: the row’s title, the “Thread · terminal” line and the silence words; the question line is the sample excerpt from attention-thread. Sample data. Pass 445.')
def sec(i,h2,cap,rows,count): return '<section id="%s"><h2>%s<span class="sbb-label">Planned</span></h2><p>%s</p>%s'%(i,h2,cap,build(rows,count))
r1=nyi(1,'Claude Code is waiting for an answer','Fix login redirect · terminal “dev”','Which test command should I run to check the fix? · It stopped printing 38 s ago',1)
r2=nyi(2,'Codex is waiting for yes or no','Calendar feed token · terminal “codex”','Overwrite auth/redirect.ts? [y/N] · It stopped printing 1 min ago',1)
f1=sec('attention-inbox','Needs you inbox: a terminal agent is waiting',CAP+' Two non-secret kinds are drawn: a question and a yes or no. The yes or no row is the same as the question row; only the title’s words differ.',[r1,r2],2)
rs=nyi(1,'Claude Code asked for a password','Fix login redirect · terminal “dev”','Password: · Orbyn does not take passwords, tokens or keys here. Type it in the terminal, where it stays hidden.',1)
f2=sec('attention-inbox-secret','Needs you inbox: a terminal agent asked for a secret',CAP+' The secret kind: the service tells it apart by the terminal’s no-echo mode, not by the words, so the row never carries the prompt’s text, only its one-line label (“Password:”), exactly as attention-password does in the thread. The title says the engine asked for a password. Same two actions; the service never answers a secret (it refuses with “Open the terminal to answer this one.”), so Open terminal is the way. Windows never reports a secret prompt (its terminal has no no-echo mode), so this row comes from macOS and Linux terminals.',[rs],1)
for s in (f1,f2): assert bal(s)==0
t=t.replace(src,src+f1+f2)
lk='<a href="#'+SRC+'">Needs you inbox: a check only a person can make (Planned)</a>'
t=rep(t,lk,lk+'<a href="#attention-inbox">Needs you inbox: a terminal agent is waiting (Planned)</a><a href="#attention-inbox-secret">Needs you inbox: a terminal agent asked for a secret (Planned)</a>')
ids=re.findall(r'<section id="([^"]+)"',t); assert len(ids)==len(set(ids))
if DRY: print('dry run ok'); sys.exit(0)
open(PC,'w',encoding='utf-8',newline='').write(t)
it=open(IDS,encoding='utf-8').read(); add=[i for i in NEW if i not in it.split()]
open(IDS,'a',encoding='utf-8',newline='').write(('' if it.endswith('\n') else '\n')+'\n'.join(add)+'\n')
print('Pass 445 applied')
