#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 420b (app origin/main b9950d970): x-chat-tool, x-side-error and comment-thread flip to Beta; stages matched to the build.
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
PIN='Pass 420b (app origin/main b9950d970).'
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
if PIN in t1: print('Pass 420b: already applied'); sys.exit(0)
assert PIN not in t1 and PIN not in t2
BETA='<span class="sbb-label">Beta</span>'
PLANNED_H='<span class="st planned" style="vertical-align:middle;margin-left:8px"><i class="sd"></i>Planned</span>'
ICON=lambda n: '<svg class="ic sm" aria-hidden="true"><use href="#i-'+n+'"/></svg>'
CHEV='<span class="chev">'+ICON('right')+'</span>'

# ---- 1 x-chat-tool
S=sec(t1,'x-chat-tool'); s=S.group(0)
T1='x-chat-tool: offers Open full log for a capped output and opens the whole output in a dialog'
T2='x-chat-tool: does not offer Open full log for a short output'
T3='x-chat-tool: does not reopen the full log after the thread unmounts with it open and comes back'
OLD_CAP='A step opens to show what went in and what came out. Long output is cut with a link to the full log.'
NEW_CAP=('Beta (jsdom-tested; web/src/features/thread/trail/ToolTrail.test.tsx, ‘'+T1+'’, ‘'+T2+'’, ‘'+T3+'’). '
 'Not asserted: pixels, colours, motion; the fade under the twelfth line (the test checks only that the block is capped); the row’s “Failed · exit code 1”, the header with the command and Copy command, '
 'Show all 36 lines, and the footer with exit 1, 38s, the folder and Raw result; the sample lines on the stage (the test counts 20 lines and reads “8 more lines”; here the output has 36 lines, so the note reads 24 more lines). '
 'A command step opens to show the command and what it printed. Output longer than 12 lines is cut with a fade, and Open full log shows all of it in a dialog named Full log with a Close button; a short output has no such link. '
 'The dialog does not reopen when the thread leaves the page and comes back. '
 'Not for the beta: the Input and Output headings, the word bash, the count 1 of 48 failed, the Collapse link and a Copy button for the output (the arrow at the row’s end closes the step, and Copy command copies the command). '+PIN)
s=rep(s,'<h2>Tool call expanded</h2><p>'+OLD_CAP+'</p>','<h2>Tool call expanded'+BETA+'</h2><p>'+NEW_CAP+'</p>')
SAY='<div class="say">One test still expects the old page. Updating it now.</div>'
a=s.index('<div class="steps"><div class="step">'+ICON('eye')+'Read 4 files</div>')
assert s.count(SAY)==1
b=s.index(SAY)
assert a<b
LINES=['✓ auth/redirect.test.ts (6)','✓ auth/session.test.ts (9)','✓ auth/cookies.test.ts (7)','✓ auth/csrf.test.ts (5)','✓ auth/logout.test.ts (4)',
 '✓ api/users.test.ts (8)','✓ api/teams.test.ts (6)','✓ lib/url.test.ts (3)','✓ lib/dates.test.ts (2)','✗ e2e/login.spec.ts','   Expected "/settings", received "/home"','   at e2e/login.spec.ts:41']
assert len(LINES)==12
esc=lambda x: x.replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')
CMD='npm test -- --reporter=dot'
steps=('<div class="steps tc">'
 '<div class="tg"><div class="tcr" role="button" tabindex="0" aria-expanded="false" aria-label="Read 4 files 0.4s"><span class="tic">'+ICON('eye')+'</span><span class="lb"><span class="tla">Read 4 files</span></span><span class="du">0.4s</span>'+CHEV+'</div></div>'
 '<div class="tg"><div class="tcr is-open s-fail" role="button" tabindex="0" aria-expanded="true" aria-label="'+CMD+' Failed · exit code 1, failed"><span class="tic">'+ICON('x')+'</span><span class="lb"><span class="tlb tlfill">'+CMD+'</span></span><span class="du"><span class="fail" style="font-weight:400">Failed</span> · exit code 1</span>'+CHEV+'</div>'
 '<div class="cb"><div class="cm"><span class="pr">$</span><span class="cx">'+CMD+'</span><span class="icb" role="button" aria-label="Copy command">'+ICON('copy')+'</span></div>'
 '<div class="co cap">'+'\n'.join(esc(l) for l in LINES)+'</div>'
 '<div class="mo" role="button" tabindex="0">'+ICON('down')+'Show all 36 lines<span class="sp"></span><span class="t4">Fades after 12 lines</span></div>'
 '<div class="mo" role="button" tabindex="0">'+ICON('doc')+'Open full log<span class="sp"></span><span class="t4">24 more lines</span></div>'
 '<div class="cf"><span class="tfm"><span class="er">exit 1</span> <span class="t4">·</span> 38s <span class="t4">·</span> ~/orbyn-engineering</span><span class="bt" role="button" aria-label="Raw result">'+ICON('doc')+'<span class="t">Raw result</span></span></div></div></div></div>')
s=s[:a]+steps+s[b:]
t1=t1.replace(S.group(0),s)

# ---- 2 x-side-error
TS='x-side-error: a failed side question says Couldn’t answer with the service\'s words and a Retry that asks it again'
S=sec(t1,'x-side-error'); s=S.group(0)
OLD_START='Waits on an app PR (built on a branch, not merged yet; it flips when that pull request merges). The build says “Couldn’t answer” with the service’s own message and Retry, as drawn here. Other threads keep “Run failed” and “Resend”. A failed side question says so and offers Retry. The main thread is untouched. Pass 418 (app origin/main 4d3704e93).'
NEW_CAP=('Beta (jsdom-tested; web/src/features/thread/items.test.tsx, ‘'+TS+'’). '
 'Not asserted: pixels, colours, motion; the card’s colour and icon, and the panel around it (the side chat chips, the composer). '
 'A failed side question says “Couldn’t answer” with the service’s own message and a Retry that asks the same question again. Other threads keep “Run failed” and “Resend”. A failed side question says so and offers Retry. The main thread is untouched. '+PIN)
s=rep(s,'<h2>Side chat: error'+PLANNED_H+'</h2><p>'+OLD_START+'</p>','<h2>Side chat: error'+BETA+'</h2><p>'+NEW_CAP+'</p>')
# the run card of thread-run-no-reply, worded for a side question
CARD="""<div role="alert" style="display:flex;gap:8px;padding:10px 14px;border-radius:12px;background:var(--red-bg);font-size:13px;overflow-wrap:anywhere"><svg class="ic" aria-hidden="true" viewBox="0 0 24 24" style="flex:none;margin-top:2px;width:16px;height:16px;color:var(--red)"><path d="M12 16h.01"/><path d="M12 8v4"/><path d="M15.312 2a2 2 0 0 1 1.414.586l4.688 4.688A2 2 0 0 1 22 8.688v6.624a2 2 0 0 1-.586 1.414l-4.688 4.688a2 2 0 0 1-1.414.586H8.688a2 2 0 0 1-1.414-.586l-4.688-4.688A2 2 0 0 1 2 15.312V8.688a2 2 0 0 1 .586-1.414l4.688-4.688A2 2 0 0 1 8.688 2z"/></svg><div style="display:flex;flex-direction:column;gap:4px;align-items:flex-start;min-width:0"><b style="color:var(--red);font-weight:500">Run failed</b><span>No reply: the engine finished without answering. Send your message again.</span><span style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin-top:2px"><span role="button" tabindex="0" aria-label="Resend" style="display:inline-flex;align-items:center;justify-content:center;gap:6px;height:28px;padding:0 10px;border:1px solid transparent;border-radius:9px;background:transparent;color:var(--t1);font-size:13px;font-weight:500;line-height:20px;white-space:nowrap"><svg class="ic" aria-hidden="true" viewBox="0 0 24 24" style="width:12px;height:12px"><path d="M3 12a9 9 0 1 0 9-9 9.75 9.75 0 0 0-6.74 2.74L3 8"/><path d="M3 3v5h5"/></svg>Resend</span></span></div></div>"""
CARD=rep(CARD,'>Run failed</b>','>Couldn’t answer</b>')
CARD=rep(CARD,'<span>No reply: the engine finished without answering. Send your message again.</span>','<span>The provider timed out.</span>')
CARD=rep(CARD,'aria-label="Resend"','aria-label="Retry"')
CARD=rep(CARD,'</svg>Resend</span>','</svg>Retry</span>')
OLD_CARD=('<div class="card" style="gap:4px;background:var(--red-bg)"><div style="display:flex;align-items:center;gap:12px"><span class="fail" style="white-space:nowrap">'+ICON('x')+'Couldn’t answer</span>'
 '<span style="margin-left:auto"><span class="ghost sm">'+ICON('refresh')+'Retry</span></span></div><span class="t2">The provider timed out.</span></div>')
s=rep(s,OLD_CARD,CARD)
t1=t1.replace(S.group(0),s)

# ---- 3 comment-thread
S=sec(t1,'comment-thread'); s=S.group(0)
OLD_CAP=('In the app today a sent comment shows under its line as “You”, the text and “Sent to the agent”. The agent’s reply under it (marked Planned on the stage), Reply and Resolve are Planned: a comment is meant to stay under its line as a thread, and Resolve folds it to a one-line marker in the gutter (a small dot) that opens it again. '
 'Review and comments, a tab of the thread, lists every comment of the thread in one place (see review-comments-drafts). Pass 418 (app origin/main 4d3704e93).')
NEW_CAP=('Beta (jsdom-tested; web/src/features/panels/diff/DiffPanel.test.tsx, ‘comment-thread: a sent comment stays under its line as You, its text and Sent to the agent, with no reply or resolve’). '
 'Not asserted: pixels, colours, motion; the comment’s wording on the stage (the test types another sentence); the agent’s reply, Reply, Resolve, the gutter dot and the thread tab (all Planned in the frame; their chips stay on the stage). '
 'In the app today a sent comment shows under its line as “You”, the text and “Sent to the agent”, with no button on it. The agent’s reply under it (marked Planned on the stage), Reply and Resolve are Planned: a comment is meant to stay under its line as a thread, and Resolve folds it to a one-line marker in the gutter (a small dot) that opens it again. '
 'Review and comments, a tab of the thread, lists every comment of the thread in one place (see review-comments-drafts). '+PIN)
s=rep(s,'<h2>Comments: a thread</h2><p>'+OLD_CAP+'</p>','<h2>Comments: a thread'+BETA+'</h2><p>'+NEW_CAP+'</p>')
t1=t1.replace(S.group(0),s)

# ---- checks
ids=re.findall(r'<section id="([^"]+)"',t1); assert len(ids)==len(set(ids))
assert len(t1.encode())<16_600_000
for i in ('x-chat-tool','x-side-error','comment-thread'):
    x=sec(t1,i).group(0); assert bal(x)==0,(i,bal(x)); assert x.count(PIN)==1 and x.count(BETA)==1,i
x=sec(t1,'x-chat-tool').group(0); assert 'Open full log' in x and 'Collapse</a>' not in x and '1 of 48 failed</span>' not in x
x=sec(t1,'x-side-error').group(0); assert 'Planned</span>' not in x and 'Waits on an app PR' not in x and 'Couldn’t answer</b>' in x
x=sec(t1,'comment-thread').group(0); assert x.count('Planned</span>')>=2
if DRY: print('dry run ok'); sys.exit(0)
open(P1,'w',encoding='utf-8',newline='').write(t1); print('Pass 420b applied')
