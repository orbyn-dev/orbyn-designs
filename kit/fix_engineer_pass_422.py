#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 422 (app origin/main 93faa0053): explorer-filter Beta (app #2581), shell-thread-row-actions cites the Tab tests (app #2585) and drops the Tab line. Idempotent; --dry-run."""
import os, re, sys
from html.parser import HTMLParser
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P1=os.path.join(ROOT,'artifacts','engineer-designs.html')
PIN='Pass 422 (app origin/main 93faa0053).'
DRY='--dry-run' in sys.argv
t=open(P1,encoding='utf-8',newline='').read()
if PIN in t: print('Pass 422: already applied'); sys.exit(0)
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
def sec(i): return re.search(r'<section id="'+re.escape(i)+r'">.*?</section>',t,re.S)
# shell-thread-row-actions
M=sec('shell-thread-row-actions'); s=M.group(0)
T1='shell-thread-row-actions: Snooze and Settle appear on hover and on keyboard focus, and go away when the pointer or focus leaves'
T2='shell-thread-row-actions: on a narrow touch window a left swipe reveals the strip and a right swipe puts it away'
T5='shell-thread-row-actions: Tab from a focused row reaches Snooze then Settle and Shift+Tab walks back, with full motion'
T6='shell-thread-row-actions: Tab from a focused row reaches Snooze then Settle and Shift+Tab walks back, with reduced motion'
s=rep(s,'‘'+T1+'’ and ‘'+T2+'’','‘'+T1+'’, ‘'+T2+'’, ‘'+T5+'’ and ‘'+T6+'’')
s=rep(s,' Tab from a focused row into Snooze and Settle is required. It fails today once the row’s hover card opens; a fix is in progress (Eng 4).',' Tab from a focused row reaches Snooze then Settle with the hover card open, and Shift+Tab walks back, under full and reduced motion (a reduced-motion bug that kept the strip out of the Tab order is fixed).')
s=s.replace('</p>',' '+PIN+'</p>',1)
assert bal(s)==0; t=t.replace(M.group(0),s)
# explorer-filter
M=sec('explorer-filter'); s=M.group(0)
s=rep(s,'<h2>Left bar: filter<span class="sbb-label">Planned</span></h2>','<h2>Left bar: filter<span class="sbb-label">Beta</span></h2>')
i=s.index('<p>')+3; j=s.index('</p>',i)
TA='explorer-filter: typing in the filter keeps matching files under their folders, Esc restores the tree, and no match says so with Clear'
TB='explorer-filter: Left or Enter on a folder the filter holds open leaves the saved tree as it was, and Left moves to its parent'
TC='explorer-filter: keeps matching files, case-insensitively, under the rows that lead to them'
TD='explorer-filter: an empty filter keeps every row and no match keeps none'
TE='explorer-filter: the search view opens every folder already read and draws no loading row for one not read'
cap=('Beta (jsdom-tested; web/src/features/workspace/explorer/Explorer.test.tsx, ‘'+TA+'’ and ‘'+TB+'’; web/src/features/workspace/explorer/model.test.ts, ‘'+TC+'’, ‘'+TD+'’ and ‘'+TE+'’). '
 'Not asserted: pixels, colours, motion; the field’s place between the header and the tree. The build draws no highlight on the matched text, and the stage draws none. '
 'Only folders already read are searched: an unread folder is not fetched. The filter covers every visible worktree. Collapse all is disabled while a filter is on. '
 'The quick-open list (⌘P) is Planned: waits on an app PR (the app has no ⌘P list). '
 'Filter files in this worktree: the field sits above the tree; typing keeps the matching files and the folders that lead to them, open. Esc clears the filter and restores the tree as it was. With no match the tree says “No files match “redirx”” with Clear. '+PIN)
s=s[:i]+cap+s[j:]
n=s.count('<mark>redir</mark>'); assert n==3,n
s=s.replace('<mark>redir</mark>','redir')
a='<i role="button" aria-label="Collapse all" title="Collapse all">'
s=rep(s,a,'<i role="button" aria-label="Collapse all" title="Collapse all" aria-disabled="true" style="opacity:.4">')
a='</span></div><div class="x2tree" role="tree" aria-label="Projects, worktrees and files">'
s=rep(s,a,'</span></div><div class="x2filter"><div class="flf"><svg class="ic sm" aria-hidden="true"><use href="#i-search"/></svg><span>redir</span></div></div><div class="x2tree" role="tree" aria-label="Projects, worktrees and files">')
assert bal(s)==0; t=t.replace(M.group(0),s)
ids=re.findall(r'<section id="([^"]+)"',t); assert len(ids)==len(set(ids)); assert len(t.encode())<16_600_000
if DRY: print('dry run ok'); sys.exit(0)
open(P1,'w',encoding='utf-8',newline='').write(t); print('Pass 422 applied')
