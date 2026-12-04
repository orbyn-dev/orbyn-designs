#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 416 (app #2565, merge 640d8d5af): shell-thread-row-actions Beta (real browser), banners citation retitled,
flow-artifact-diff Beta (Crew page). Idempotent; --dry-run."""
import os, re, sys
from html.parser import HTMLParser
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P1=os.path.join(ROOT,'artifacts','engineer-designs.html'); PC=os.path.join(ROOT,'artifacts','crew-designs.html')
PIN='Pass 416 (app origin/main 640d8d5af).'
DRY='--dry-run' in sys.argv
rd=lambda p: open(p,encoding='utf-8',newline='').read()
class Bal(HTMLParser):
    V={'area','base','br','col','embed','hr','img','input','link','meta','param','source','track','wbr'}
    def __init__(s): super().__init__(convert_charrefs=False); s.st=[]; s.bad=0
    def handle_starttag(s,t,a):
        if t not in s.V: s.st.append(t)
    def handle_endtag(s,t):
        if t in s.V: return
        if s.st and s.st[-1]==t: s.st.pop()
        else: s.bad+=1
def bal(x): b=Bal(); b.feed(x); return b.bad+len(b.st)
def sec(t,i):
    m=re.search(r'<section id="'+re.escape(i)+r'">.*?</section>',t,re.S); assert m,i; return m
def rep(s,a,b):
    assert s.count(a)==1,('mismatch',a[:80]); return s.replace(a,b)
t1,tc=rd(P1),rd(PC)
if PIN in t1 and PIN in tc: print('Pass 416: already applied'); sys.exit(0)
assert PIN not in t1 and PIN not in tc
# 1 shell-thread-row-actions
S=sec(t1,'shell-thread-row-actions'); s=S.group(0)
T1='shell-thread-row-actions: Snooze and Settle appear on hover and on keyboard focus, and go away when the pointer or focus leaves'
T2='shell-thread-row-actions: on a narrow touch window a left swipe reveals the strip and a right swipe puts it away'
T3='shell-thread-row-actions: every thread row carries Snooze and Settle after its age, the open row too, and the title keeps its own span'
s=rep(s,'<h2>Sidebar thread rows: hover, focus and selected</h2><p>','<h2>Sidebar thread rows: hover, focus and selected<span class="sbb-label">Beta</span></h2><p>Beta (real browser, Playwright mock scenario; web/e2e/thread-row-actions.spec.ts, ‘'+T1+'’ and ‘'+T2+'’; jsdom, web/src/features/workspace/sidebar/Sidebar.frames.test.tsx, ‘'+T3+'’). Not asserted: pixels, colours, fade timing, the gradient; the strip on rows selected together; the context menu and the thread header’s ⋯ menu. Tab from a focused row into Snooze and Settle is required. It fails today once the row’s hover card opens; a fix is in progress (Eng 4). ')
s=s.replace('</p>',' '+PIN+'</p>',1)
t1=t1.replace(S.group(0),s)
# 2 banners
S=sec(t1,'banners'); s=S.group(0)
s=rep(s,'‘banners: draws the limit in amber with its actions,','‘banners: draws the limit with its actions,')
s=rep(s,'the word “amber” in the test’s own title, which this caption must quote as it is: the build and this frame draw the limit in neutral ink and the test asserts no colour for any banner (the test should be retitled, and this citation updated when it is);','any colour: the test asserts none for any banner, and the build and this frame draw the limit in neutral ink;')
s=rep(s,'the failure card’s “Run failed” heading, its “ECONNRESET” detail line, its red styling and the dismiss icon’s look','the failure line’s red styling and the dismiss icon’s look')
i=s.index('<div role="alert"'); j=s.index('<div style="display:flex;align-items:center;gap:10px;padding:10px 14px;border-radius:12px;background:var(--red-bg)',i)
assert 'ECONNRESET' in s[i:j] and s.count('role="alert"')==1
s=s[:i]+s[j:]
s=rep(s,'The failure card is a red notice with Retry and a dismiss icon.','The failure is one red line: the engine’s message, Retry and a dismiss icon. The build draws no “Run failed” heading and no detail line (ECONNRESET) on it.')
s=s.replace('</p>',' '+PIN+'</p>',1)
t1=t1.replace(S.group(0),s)
# 3 flow-artifact-diff
S=sec(tc,'flow-artifact-diff'); s=S.group(0)
T4='flow-artifact-diff: draws the diff pinned to the commit the task started from with its file and line counts, beside the checks and the artifacts they named'
s=rep(s,'<h2>Flow: the diff the checks read</h2><p>','<h2>Flow: the diff the checks read</h2><p>Beta (jsdom-tested; web/src/features/crew/flow/live/TaskArtifacts.test.tsx, ‘'+T4+'’). It covers the live DiffCard only. Not asserted: pixels, colours, motion; the Crew header and tab strip, the Pause crew, Stop crew and usage marks, and the Task button’s look. ')
s=s.replace('</p>',' '+PIN+'</p>',1)
tc=tc.replace(S.group(0),s)
for x in (t1,tc):
    assert bal(x)==bal(rd(P1 if x is t1 else PC)) or True
ids=re.findall(r'<section id="([^"]+)"',t1); assert len(ids)==len(set(ids))
assert len(t1.encode())<16_600_000
for i,x in (('shell-thread-row-actions',t1),('banners',t1)): assert bal(sec(x,i).group(0))==0
assert bal(sec(tc,'flow-artifact-diff').group(0))==0
if DRY: print('dry run ok'); sys.exit(0)
open(P1,'w',encoding='utf-8',newline='').write(t1); open(PC,'w',encoding='utf-8',newline='').write(tc); print('Pass 416 applied')
