#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 417b (app origin/main 292ae670c): pulls flips to Beta; x-chat-code stays Planned (Needs owner decision) with the build’s test cited as information, stages matched to the build.
Idempotent; --dry-run; --page1 PATH / --page2 PATH (page 2 is only read, to check ids)."""
import os, re, sys
from html.parser import HTMLParser
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def arg(name,default):
    if name in sys.argv:
        i=sys.argv.index(name); assert i+1<len(sys.argv),name; return sys.argv[i+1]
    return default
P1=arg('--page1',os.path.join(ROOT,'artifacts','engineer-designs.html'))
P2=arg('--page2',os.path.join(ROOT,'artifacts','engineer-designs-2.html'))
PIN='Pass 417b (app origin/main 292ae670c).'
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
    assert s.count(a)==1,('mismatch',a[:90]); return s.replace(a,b)
t1,t2=rd(P1),rd(P2)
if PIN in t1: print('Pass 417b: already applied'); sys.exit(0)
assert PIN not in t1 and PIN not in t2
BETA='<span class="sbb-label">Beta</span>'

# ---- 1 pulls
TP='pulls: the open list draws four rows with their state words, checks, review words, your review, comment counts and ages'
AVS='display:inline-grid;place-items:center;width:18px;height:18px;border-radius:50%;background:var(--sel);color:var(--t1);font-size:9px;font-weight:500'
av=lambda x: '<span style="'+AVS+'">'+x+'</span>'
COUNT=lambda n: '<span><span class="t3" style="display:inline-flex;align-items:center;gap:4px;font-size:12px"><svg class="ic sm"><use href="#i-chat"/></svg>'+str(n)+'</span></span>'
S=sec(t1,'pulls'); s=S.group(0)
OLD_CAP=('Pull requests across projects, one row each. Open and Drafts, then Merged and Closed, are quick filters above a search (Search, or label:bug) with Project, Filters and Sort. '
 'A row has the title and its state word (Draft, Ready to merge), the checks, who was asked to review and what the reviews say, your own review, a comment count and when it was updated. '
 'Changes is amber only on a pull request you opened. Review requested shows once the app knows the signed-in GitHub login. '
 'The “Crew run” marker is Planned, and it shows on the device that ran the crew: the ledger does not sync, so another device has no marker and no link (runpage-other-device).')
NEW_CAP=('Beta (jsdom-tested; web/src/features/pulls/list/PullsPage.frames.test.tsx, ‘'+TP+'’). '
 'Not asserted: pixels, colours, motion; the reviewer avatars’ letters and colours, the row icon, the tooltips under the cells, the “Updated 4 minutes ago” wording after Updated; '
 'the row’s select box and its Close, Ready for review and Merge actions (the build shows them on hover or focus, and this stage does not); '
 'Ready to merge on Calendar feed token (the build draws it for an approved pull request whose checks pass and that has no known conflict; the test asserts only Draft); '
 'the amber on Changes (the build draws it only on a pull request you opened, and this stage draws it in ink); '
 'the Crew run marker, which is not on this stage (the build draws it only on a pull request a crew run made, and only on the device that ran the crew: the ledger does not sync, so another device has no marker and no link, runpage-other-device). '
 'Pull requests across projects, one row each. Open and Drafts, then Merged and Closed, are quick filters above a search (Search, or label:bug) with All projects, Filters and Sort: Updated. '
 'A row has the title and its state word (Draft), the checks, who was asked to review and what the reviews say, your own review, a comment count and when it was updated. '
 'Running · N of M counts the checks that have finished: 4 of 6 means four finished and two still running. '
 'Review requested shows once the app knows the signed-in GitHub login. '+PIN)
s=rep(s,'<h2>Pull requests</h2><p>'+OLD_CAP+'</p>','<h2>Pull requests'+BETA+'</h2><p>'+NEW_CAP+'</p>')
s=rep(s,'<span class="sel">Project<svg class="ic sm"><use href="#i-down"/></svg></span>','<span class="sel">All projects<svg class="ic sm"><use href="#i-down"/></svg></span>')
# row 1: no Crew run marker; two requested reviewers (me, riley)
s=rep(s,'<span class="pf-crewrun pf-first" title="Made by a crew. Opens its run page."><svg class="ic sm" aria-hidden="true"><use href="#i-flow"/></svg> Crew run</span><span class="st planned" style="margin-left:0;margin-right:6px;height:18px;padding:0 7px;font-size:10.5px">Planned</span> #142 ','#142 ')
s=rep(s,'Running · 4 of 6</span></span><span>'+av('SK')+'</span><span><span class="pillx amber">Review requested</span>',
        'Running · 4 of 6</span></span><span>'+av('ME')+'<span style="margin-left:-2px">'+av('RY')+'</span></span><span><span class="pillx amber">Review requested</span>')
# row 2: checks word only, one reviewer (riley), Changes in ink
s=rep(s,'Failing · test</span></span><span>'+av('SK')+'<span style="margin-left:6px;font-size:12px;color:var(--amber-text)">Changes</span></span>',
        'Failing</span></span><span>'+av('RY')+'<span class="t3" style="margin-left:6px;font-size:12px">Changes</span></span>')
# row 3: Ready to merge word, one reviewer (sam), Approved, four comments
s=rep(s,'<b style="font-weight:500">Calendar feed token</b><br>','<b style="font-weight:500">Calendar feed token</b><span class="t3" style="font-size:12px;margin-left:8px">Ready to merge</span><br>')
s=rep(s,'<span>'+av('SK')+'<span style="margin-left:-2px">'+av('MR')+'</span><span class="t3" style="margin-left:6px;font-size:12px">Approved</span></span>',
        '<span>'+av('SM')+'<span class="t3" style="margin-left:6px;font-size:12px">Approved</span></span>')
s=rep(s,'You approved</span></span><span></span><span class="t3">1d</span>','You approved</span></span>'+COUNT(4)+'<span class="t3">1d</span>')
t1=t1.replace(S.group(0),s)

# ---- 2 x-chat-code
TC='x-chat-code: a fenced block shows its language, wrap and Copy code controls, highlighted tokens, and Copied after copying'
S=sec(t1,'x-chat-code'); s=S.group(0)
OLD_H='<h2>Long code block with copy<span class="st planned" style="vertical-align:middle;margin-left:8px"><i class="sd"></i>Planned</span></h2><p>'
i=s.index(OLD_H); j=s.index('</p>',i)
old=s[i+len(OLD_H):j]
assert old.startswith('Needs owner decision: Built in the app (web/src/features/content/code/CodeBlock.tsx): ') and old.endswith('Pass 355 (app origin/main e306c7492).')
for frag in ('The only test that reads a code block is web/e2e/workspace.spec.ts','so this frame stays Planned.','Not for the beta: the file name in the header, the line count, Apply to file, line numbers, and the fold with Show 31 more lines (the app shows the whole block).'):
    assert old.count(frag)==1,frag
new=('Needs owner decision: not Beta until the owner decides. A jsdom test now reads this frame (web/src/features/content/code/CodeBlock.frames.test.tsx, ‘'+TC+'’), so the stage below is shown as built. '
 'Not asserted: pixels, colours, motion; the header buttons showing only on hover or focus; the real highlighter’s colours (the test stubs it); the chat and side panel around the block; the sample code on the stage (the test uses a shorter one). '
 'Built in the app (web/src/features/content/code/CodeBlock.tsx): a fenced code block has a header with the language as written in the fence, a line wrap toggle and a Copy code button, and the code below it with highlighted tokens and no line numbers. '
 'Copying turns the button into a check mark and its label into Copied for about a second and a half; there is no word Copied beside it. '
 'Not for the beta: the file name in the header, the line count, Apply to file, line numbers, and the fold with Show 31 more lines (the app shows the whole block). '+PIN)
s=s[:i]+OLD_H+new+s[j:]
t1=t1.replace(S.group(0),s)

# ---- checks
ids=re.findall(r'<section id="([^"]+)"',t1); assert len(ids)==len(set(ids))
assert len(t1.encode())<16_600_000
x=sec(t1,'pulls').group(0); assert bal(x)==0 and x.count(PIN)==1 and 'Planned</span>' not in x.split('<div class="stage">')[0]
x=sec(t1,'x-chat-code').group(0); assert bal(x)==0 and x.count(PIN)==1 and 'Planned</span>' in x and 'Needs owner decision: ' in x and 'sbb-label">Beta' not in x
if DRY: print('dry run ok'); sys.exit(0)
open(P1,'w',encoding='utf-8',newline='').write(t1); print('Pass 417b applied')
