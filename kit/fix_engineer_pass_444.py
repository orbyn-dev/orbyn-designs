#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 444: engine host, orbyn-engineering#1011 / #2736. Five frames on page 2: the "anyway" confirm that follows the
background-task question on Stop and Restart (Beta, built in HostProcesses.tsx) and the crashed host's Try again (Planned,
Lead ruling, restarts only that host): idle, restarting, failed. Idempotent; --dry-run."""
import os, re, sys
from html.parser import HTMLParser
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P2=os.path.join(ROOT,'artifacts','engineer-designs-2.html'); IDS=os.path.join(ROOT,'briefs','engineering-design-match','ids.txt')
PIN='Pass 444 (engine host anyway and Try again).'
NEW=['enginehost-anyway-stop','enginehost-anyway-restart','enginehost-crashed-try-again','enginehost-crashed-try-again-busy','enginehost-crashed-try-again-failed']
DRY='--dry-run' in sys.argv
t=open(P2,encoding='utf-8',newline='').read()
def addids():
    it=open(IDS,encoding='utf-8').read(); add=[i for i in NEW if i not in it.split()]
    if add and not DRY: open(IDS,'w',encoding='utf-8').write(it+('' if it.endswith('\n') else '\n')+'\n'.join(add)+'\n'); print('ids.txt: +%d'%len(add))
if PIN in t: addids(); print('Pass 444: already applied'); sys.exit(0)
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
def stage(i):
    b=re.search(r'<section id="%s">(.*?)</section>'%i,t,re.S).group(1); return b[b.index('</p>')+4:]
def frame(i,h2,label,cap,st): return '<section id="%s"><h2>%s<span class="sbb-label">%s</span></h2><p>%s %s</p>%s</section>'%(i,h2,label,cap,PIN,st)
TESTS='web/src/features/enginehost/hostControl.test.tsx'
# --- anyway dialogs (Beta) ---
A=stage('enginehost-actions-restart-ask'); i=A.index('<div class="scrim">'); head=A[:i]
def dlg(title,msg,label): return '<div class="scrim"><div class="dlg" style="width:460px"><h4>%s</h4><p>%s</p><div class="acts"><span class="ghost" style="outline:2px solid var(--t1);outline-offset:2px">Cancel</span><span class="danger" role="button">%s</span></div></div></div></div></div>'%(title,msg,label)
COMMON=('Beta (jsdom-tested; app origin/main 00b419641, web/src/features/settings/engineHost/HostProcesses.tsx; %s, “a 409 background_open shows the question and sends again with stop_background only after the confirm”, “cancelling the background question sends nothing more”). '
 'Not asserted: pixels, the dialog’s width, the focus ring, the wording of a sentence the service chose. '
 'Stop and Restart each ask a first question (enginehost-maint-processes-stop, enginehost-actions-restart-ask). When the service then refuses with 409 background_open, because a background task is still open on that host, the first question closes and this second one takes its place: the title says “anyway”, the body is the service’s own sentence cut to 200 characters as plain text, Cancel has the focus, and only the red button sends the request again with stop_background set. Nothing is sent again by itself and Cancel sends nothing more. '
 'The names, the count and the sentence are samples; the page behind is the Processes page as the first question draws it.')%TESTS
f1=frame('enginehost-anyway-stop','Settings · Maintenance: Stop a host that has background tasks open','Beta',COMMON+' Here the question follows Stop.',head+dlg('Stop the Claude Code engine host anyway?','2 background tasks are still running. Stopping the host ends them.','Stop anyway'))
f2=frame('enginehost-anyway-restart','Settings · Maintenance: Restart a host that has background tasks open','Beta',COMMON+' Here the question follows Restart; the button reads Restart anyway (HostProcesses.tsx; the tests click Stop anyway by name and open the Restart one by its “anyway” title only).',head+dlg('Restart the Claude Code engine host anyway?','1 background task is still running. Restarting the host ends it.','Restart anyway'))
# --- crashed host Try again (Planned) ---
C=stage('enginehost-crash-stderr')
STATE='<div class="srow"><div class="lab2"><b>State</b><small>Stopped at 09:41. 2 threads failed. Restarting next.</small></div><span class="st err"><i class="sd"></i>Crashed</span></div>'
assert C.count(STATE)==1
def card(btn,alert=''):
    row='<div class="srow"><div class="lab2"><b>State</b><small>Stopped at 09:41. 2 threads failed.</small></div><span style="display:inline-flex;align-items:center;gap:10px"><span class="st err"><i class="sd"></i>Crashed</span>%s</span></div>%s'%(btn,alert)
    return rep(C,STATE,row)
CAP=('Planned: the Lead’s ruling for orbyn-engineering#1011 and #2736, not built. A crashed engine host gets Try again beside its Crashed state in Settings · Providers: one press asks the service to restart only that host (POST /api/engine-host/{family}/restart, the route Restart and the can’t-start Try again already use), and nothing else is touched: no other host, no thread, no confirm, because a crashed host has no thread left running on it. It is the same ghost button the can’t-start row draws (enginehost-card-states). Today the app draws none for a crashed host (hostControl.test.tsx “Try again appears for a host that can’t start, once per click, and not for a crashed one”). The sentence “Restarting next.” is dropped from the state line here because the person can now restart it themselves; that rewording and the sample times and counts are designer-worded. ')
BTN='<span class="ghost sm" role="button">Try again</span>'
BUSY='<span class="ghost sm" role="button" aria-busy="true" style="display:inline-flex;align-items:center;gap:6px"><i class="spin" aria-label="Restarting"></i>Try again</span>'
ALERT='<div role="alert" style="color:var(--red);font-size:12px;padding:0 0 8px;line-height:1.4">The service did not answer. Nothing changed.</div>'
f3=frame('enginehost-crashed-try-again','Settings · Providers: Codex crashed, with Try again','Planned',CAP+'Details are shown open here, as in enginehost-crash-stderr; Try again is there with them closed too.',card(BTN))
f4=frame('enginehost-crashed-try-again-busy','Settings · Providers: Codex crashed, Try again sent','Planned',CAP+'While the request is out the word gets the working spinner and the button cannot be pressed again: one write per press, as for Restart in Processes. The row changes to Restarting when the service reports it.',card(BUSY))
f5=frame('enginehost-crashed-try-again-failed','Settings · Providers: Codex crashed, Try again failed','Planned',CAP+'A failed press leaves the row as it was and says why under it in red, in the service’s own words cut to plain text, the same line Processes draws (enginehost-actions-processes). The words in the sample are that frame’s.',card(BTN,ALERT))
out=f1+f2+f3+f4+f5
for s in (f1,f2,f3,f4,f5): assert bal(s)==0,s[:70]
i=t.rfind('</section>'); assert i>0
t=t[:i+10]+out+t[i+10:]
j=t.index('</nav>',t.index('aria-label="Screens"'))
t=t[:j]+''.join('<a href="#%s">%s</a>'%(a,b) for a,b in [('enginehost-anyway-stop','Maintenance: Stop anyway'),('enginehost-anyway-restart','Maintenance: Restart anyway'),('enginehost-crashed-try-again','Providers: a crashed host, Try again'),('enginehost-crashed-try-again-busy','Providers: a crashed host, Try again sent'),('enginehost-crashed-try-again-failed','Providers: a crashed host, Try again failed')])+t[j:]
ids=re.findall(r'<section id="([^"]+)"',t); assert len(ids)==len(set(ids)); assert len(t.encode())<5_000_000
if DRY: print('dry run ok'); sys.exit(0)
open(P2,'w',encoding='utf-8',newline='').write(t); addids(); print('Pass 444 applied')
