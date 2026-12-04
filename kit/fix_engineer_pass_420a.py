#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 420a (app origin/main b9950d970): the app retitled its frame tests (no assertion changed). Replaces the old citations with the exact new titles on
tc-denied-resolved and tc-side-needs-you; flips x-term-tab-close and x-term-end-confirm to Beta (group in TerminalDrawerBody.test.tsx) and matches the end-confirm stage to the build.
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
PIN='Pass 420a (app origin/main b9950d970).'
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
def between(s,a,b,start=0):
    i=s.index(a,start); j=s.index(b,i+len(a)); assert s.count(a)==1 and s.count(b)==1,(a[:40],b[:40]); return i,j
t1,t2=rd(P1),rd(P2)
if PIN in t1: print('Pass 420a: already applied'); sys.exit(0)
assert PIN not in t1 and PIN not in t2
BETA='<span class="sbb-label">Beta</span>'
PINS=r' Pass \d+ \(app origin/main [0-9a-f]+\)\.'

def caption(s):
    i=s.index('</h2><p>')+len('</h2><p>'); j=s.index('</p>',i); return i,j,s[i:j]

# ---- 1 tc-denied-resolved: new exact titles, same claims
S=sec(t1,'tc-denied-resolved'); s=S.group(0); i,j,old=caption(s)
assert old.startswith('Beta. A decided approval as the app draws it')
a=old.index(' jsdom, ApprovalCard.test.tsx:'); head=old[len('Beta. '):a]
b=old.index(' No test asserts: ',a); c=old.index('. Not for the beta:',b)
gaps=old[b+len(' No test asserts: '):c]
tail=old[c+2:]; tail=re.sub(PINS,'',tail).rstrip()
assert tail.startswith('Not for the beta:') and tail.endswith('are samples.') and 'Pass 3' not in tail
T_AC='web/src/features/thread/ApprovalCard.test.tsx'
new=('Beta (jsdom-tested; '+T_AC+', ‘tc-denied-resolved: draws a denied approval as Declined with the time it was decided’ and ‘tc-denied-resolved: draws a allowed approval as Approved with the time it was decided’ '
 '(the line reads the word, a middle dot and the clock time, and the Allow button is gone), ‘tc-denied-resolved: draws a decided approval with no time when the service sent none’ (the line is the bare word) and ‘offers no decisions on a closed approval’ (Expired, no Allow); '
 'web/src/features/codemode/Approval.test.tsx, in ‘an approval asked for by a script’, ‘tc-denied-resolved: shows when a Code Mode call was decided, and nothing extra when the service sent no time’ (Approved, Declined and Expired each with the time; Declined alone when there is none)). '
 'Not asserted: pixels, colours, motion; '+gaps+'. '+head+' '+tail+' '+PIN)
for bad in ('(frame tc-denied-resolved)','Pass 352','Pass 363'): assert bad not in new,bad
s=s[:i]+new+s[j:]; t1=t1.replace(S.group(0),s)

# ---- 2 tc-side-needs-you
S=sec(t1,'tc-side-needs-you'); s=S.group(0); i,j,old=caption(s)
assert old.startswith('Beta. A command that needs approval in the side chat')
a=old.index(' jsdom, web/src/features/thread/SideChatApproval.test.tsx'); head=old[len('Beta. '):a]
m=old.index('It mounts the real SideChatPanel',a); me=old.index(' No test asserts: ',m)
mount=old[m:me]
b=old.index('. The main thread’s trail',me); gaps=old[me+len(' No test asserts: '):b]
tail=re.sub(PINS,'',old[b+2:]).rstrip()
assert tail.startswith('The main thread’s trail') and tail.endswith('are samples.') and 'Not for the beta:' in tail
mount=mount[:1].lower()+mount[1:]
new=('Beta (jsdom-tested; web/src/features/thread/SideChatApproval.test.tsx, ‘tc-side-needs-you: a command that needs approval in a side chat draws the same Needs you card, waiting with no timer, and Allow decides it’; app pull request #2368, merged; '
 +mount.rstrip('.')+'). Not asserted: pixels, colours, motion; '+gaps+'. '+head+' '+tail+' '+PIN)
assert '(frame tc-side-needs-you)' not in new and 'Pass 3' not in new
s=s[:i]+new+s[j:]; t1=t1.replace(S.group(0),s)

# ---- 3 x-term-tab-close
TG="x-term-tab-close, x-term-end-confirm: a tab's own X ends every pane of the tab"
TF='web/src/features/panels/terminal/TerminalDrawerBody.test.tsx'
S=sec(t1,'x-term-tab-close'); s=S.group(0)
s=rep(s,'<h2>Terminal: closing a split tab</h2>','<h2>Terminal: closing a split tab'+BETA+'</h2>')
i,j,old=caption(s)
assert old.startswith('A tab’s X ends every pane of the tab.') and 'Target design: the app’s tab X ends only the first pane today' in old
new=('Beta (jsdom-tested; '+TF+', group ‘'+TG+'’, x-term-tab-close cases: '
 '‘asks once for the whole tab when any shell runs, names the count and the running one, and ends them all with one click each’ (the dialog “End this tab?”, “This tab has 2 terminals and dev is still running. Ending the tab ends both of them and stops dev.”, Cancel has focus, nothing ends before End all, a double click on End all ends each pane once, and the tab goes); '
 '‘asks when only a later pane is still running’; '
 '‘closes a tab whose shells have all finished without asking, every pane of it’; '
 '‘keeps the terminal wording for a tab of one pane’ (“End this terminal?”); '
 '‘Cancel ends nothing, and End process in the menu and the close shortcut act on the whole tab’; '
 '‘a pane\'s own X still ends only that pane’). '
 'Not asserted: pixels, colours, motion; that End all is the red button (the tests read its name and that Cancel has focus); the dialog’s width or the dimmed page behind it; the spinner and the output in the pane rows (the second pane here shows a finished test run as a sample); the sample thread, side panel and composer around the drawer. '
 'A tab’s X ends every pane of the tab. If any shell in it is still running, the app asks once for the whole tab: “End this tab?”, with the number of terminals and the one that is running. End all is the red button and Cancel has focus. A tab whose shells have all finished closes without asking. A pane’s own X ends only that pane (see x-term-pane-close). '+PIN)
s=s[:i]+new+s[j:]; t1=t1.replace(S.group(0),s)

# ---- 4 x-term-end-confirm
S=sec(t1,'x-term-end-confirm'); s=S.group(0)
s=rep(s,'<h2>Terminal: ending a running terminal</h2>','<h2>Terminal: ending a running terminal'+BETA+'</h2>')
s=rep(s,'<h4>End this terminal?</h4><p>npm run dev is still running. Ending the terminal stops it.</p>','<h4>End this terminal?</h4><p>dev is still running. Ending the terminal stops it.</p>')
i,j,old=caption(s)
assert old.startswith('A tab’s X ends that shell. When a process is still running the app asks first:')
new=('Beta (jsdom-tested; '+TF+', group ‘'+TG+'’, x-term-end-confirm cases: '
 '‘keeps the terminal wording for a tab of one pane’ (the dialog “End this terminal?” and “dev is still running. Ending the terminal stops it.”); '
 '‘closes a tab whose shells have all finished without asking, every pane of it’ (no dialog); '
 '‘Cancel ends nothing, and End process in the menu and the close shortcut act on the whole tab’ (Cancel ends nothing)). '
 'Not asserted: pixels, colours, motion; that End is the red button; that Cancel has focus in this one-pane dialog (the group checks the focus on the tab dialog, “End this tab?”, see x-term-tab-close); that End ends the shell here (the group clicks End all, and the pane test x-term-pane-close clicks End); '
 'that a single shell with nothing running closes without asking (the group tests a two-pane tab); that the dialog has no close X; the Agent tab, the command block and the Running dock behind the dialog. '
 'The dialog names the shell by its tab title, so it reads “dev”, not the command “npm run dev” the block shows. '
 'A tab’s X ends that shell. When a process is still running the app asks first: End is the red button and Cancel has focus. A shell with nothing running closes without asking. The dialog has a footer, so it has no close X. '+PIN)
s=s[:i]+new+s[j:]; t1=t1.replace(S.group(0),s)

# ---- checks
ids=re.findall(r'<section id="([^"]+)"',t1); assert len(ids)==len(set(ids))
assert len(t1.encode())<16_600_000
for k in ('tc-denied-resolved','tc-side-needs-you','x-term-tab-close','x-term-end-confirm'):
    x=sec(t1,k).group(0); assert bal(x)==0 and x.count(PIN)==1,k
    assert '(frame ' not in x.split('<div class="stage">')[0],k
for k in ('x-term-tab-close','x-term-end-confirm'):
    x=sec(t1,k).group(0); assert x.count(BETA)==1 and 'sbb-note' not in x.split('<div class="stage">')[0],k
assert 'Target design' not in sec(t1,'x-term-tab-close').group(0)
assert 'npm run dev is still running' not in sec(t1,'x-term-end-confirm').group(0)
if DRY: print('dry run ok'); sys.exit(0)
open(P1,'w',encoding='utf-8',newline='').write(t1); print('Pass 420a applied')
