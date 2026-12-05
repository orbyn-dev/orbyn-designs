#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 456: the agent-device waiting-request card is drawn inside the Devices panel (H27 step 1, app issue #2753).
Four Planned frames on engineer-designs.html, cloned from device-agent-permission, -lead and -granted (same stage, same card markup and words):
device-agent-panel-waiting, -waiting-several, -answered, -lead. Both surfaces resolve the SAME request: answering on either clears the other.
Idempotent; --dry-run."""
import os, re, sys
from html.parser import HTMLParser
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P1=os.path.join(ROOT,'artifacts','engineer-designs.html')
IDS=os.path.join(ROOT,'briefs','engineering-design-match','ids.txt')
PIN='Pass 456 (the agent-device request card also sits in the Devices panel; H27 step 1, app issue #2753).'
DRY='--dry-run' in sys.argv
t=open(P1,encoding='utf-8',newline='').read()
ids_txt=open(IDS,encoding='utf-8',newline='').read()
if PIN in t: print('Pass 456: already applied'); sys.exit(0)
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
def sec(txt,i):
    m=re.findall(r'<section id="%s">.*?</section>'%i,txt,re.S); assert len(m)==1,i; return m[0]

PREFIX='Planned: needs owner hardware (agent-device, H27). Step 1 of #2753: the card in the Devices panel; the thread header status, Device chip and sidebar dot stay Planned (step 2). Not built.'
NOTE_BASE=' Drawn from device-agent-permission (same stage: thread beside the built Devices panel; same card, same words: Deny, Allow once, Allow for this thread). Sample data: the device, the agent and the thread text are examples.'

CARD_Q='Let <b>Claude Code</b> use the <b>%s</b> simulator?'
WHY='It can open the device, tap, type and take screenshots. It cannot install apps without asking again.'
def card(dev,panel):
    st=' style="flex-direction:column;align-items:stretch;gap:10px;min-width:0"' if panel else ''
    lab=' role="group" aria-label="Agent device request"' if panel else ''
    return ('<div class="ask"%s%s><div style="display:flex;flex-direction:column;gap:3px"><span class="lab"><span class="dot amber"></span>Needs you</span>'
            '<span class="q">%s</span><span class="why">%s</span></div>'
            '<div class="acts" style="flex-wrap:wrap;justify-content:flex-end"><span class="ghost">Deny</span><span class="ghost">Allow once</span><span class="btn">Allow for this thread</span></div></div>')%(lab,st,CARD_Q%dev,WHY)
OLD_CARD=card('iPhone 16',False)
def badge(n):
    return ('<span aria-hidden="true" style="position:absolute;top:1px;right:1px;min-width:14px;height:14px;padding:0 3px;box-sizing:border-box;border-radius:7px;'
            'background:var(--amber-text);color:var(--main);font-size:10px;font-weight:600;line-height:14px;text-align:center">%d</span>')%n
DEVTAB='<span class="ptab on" role="tab" tabindex="0" aria-selected="true" aria-label="Devices" title="Devices"><svg class="ic sm" aria-hidden="true"><use href="#i-phone"/></svg></span>'
PANEL_TOP='<div style="display:flex;flex-direction:column;gap:10px;padding:12px;min-width:0;height:100%;box-sizing:border-box;overflow:auto">'
SAME='<div class="t3" style="font-size:12px;margin-top:-2px">Same request: answering here or in the Devices panel clears both.</div>'

def frame(base,new_id,title,cap):
    s=sec(t,base).replace('<section id="%s">'%base,'<section id="%s">'%new_id,1)
    m=re.search(r'<h2>.*?<span class="sbb-label">Planned</span></h2><p>.*?</p><div class="stage">',s,re.S); assert m
    return s[:m.start()]+'<h2>%s<span class="sbb-label">Planned</span></h2><p>%s %s</p><div class="stage">'%(title,cap,PIN)+s[m.end():]
def tabcount(s,n):
    return rep(s,DEVTAB,DEVTAB.replace('aria-label="Devices"','aria-label="Devices, %d request%s waiting"'%(n,'' if n==1 else 's')).replace('</svg></span>','</svg>'+badge(n)+'</span>'))
def waiting(new_id,title,cap,devs):
    s=frame('device-agent-permission',new_id,title,cap)
    s=rep(s,OLD_CARD,''.join(card(d,False) for d in devs)+SAME)
    s=rep(s,'<div class="tl">','<div class="tl" style="opacity:.62">')
    s=rep(s,PANEL_TOP,PANEL_TOP+'<div style="display:flex;flex-direction:column;gap:8px;min-width:0">'+''.join(card(d,True) for d in devs)+'</div>')
    s=tabcount(s,len(devs))
    assert bal(s)==0,new_id; return s

F={}
F['device-agent-panel-waiting']=waiting('device-agent-panel-waiting','Device: the request card in the Devices panel',
 PREFIX+' The waiting request sits at the top of the Devices panel, above the device tabs and the device; the Devices tab in the panel tab strip shows a small count “1” while it waits. The thread beside it (muted here) still shows its own copy of the card, marked “Same request”: both resolve the one request, so answering on either clears the other and there are never two copies.'+NOTE_BASE+' Not asserted: the count badge size and colour, the “Same request” line (Designer-worded), pixels and motion.',
 ['iPhone 16'])
F['device-agent-panel-waiting-several']=waiting('device-agent-panel-waiting-several','Device: several requests in the Devices panel',
 PREFIX+' Two requests wait: the cards stack at the top of the Devices panel, oldest first, and the Devices tab shows the count “2”. The thread beside it (muted) shows the same two cards in the same order; each card resolves its own request in both places.'+NOTE_BASE+' Not asserted: the second request’s device (iPad Pro) is a sample; the count badge size and colour; the “Same request” line (Designer-worded).',
 ['iPhone 16','iPad Pro 11-inch'])

# answered: clone of device-agent-permission-granted; the panel card is gone, the transcript has the one-line answer
s=frame('device-agent-permission-granted','device-agent-panel-answered','Device: answered, the card is gone from both places',
 PREFIX+' After Allow for this thread, answered on either surface: the card is gone from the Devices panel and from the thread at once, the Devices tab count goes away, and the thread shows the one-line answer. The Device chip in the thread header and the panel’s device are as in device-agent-permission-granted. Cleared state: no card in the panel, no card in the transcript.'+NOTE_BASE+' Not asserted: the line “Allowed iPhone 16 for this thread” (Designer-worded; the lead frame has its own line); pixels and motion.')
s=rep(s,'<div class="steps"><div class="step"><svg class="ic sm" aria-hidden="true"><use href="#i-phone"/></svg>Opened','<div class="steps"><div class="step"><svg class="ic sm" aria-hidden="true"><use href="#i-shield"/></svg>Allowed <span class="t2">iPhone 16</span> <span class="t3">for this thread</span></div><div class="step"><svg class="ic sm" aria-hidden="true"><use href="#i-phone"/></svg>Opened')
assert bal(s)==0; F['device-agent-panel-answered']=s

# lead: clone of device-agent-permission-lead; the panel card is replaced by the lead's one-line row
s=frame('device-agent-permission-lead','device-agent-panel-lead','Device: the lead answered in the Devices panel',
 PREFIX+' In Autopilot Full the lead answered the request, and only because Agent access is on: the panel card is replaced by the one-line row “Lead allowed iPhone 16 for this thread · Autopilot Full · Agent access is on”, the same row the thread shows in device-agent-permission-lead, and the Devices tab count goes away. Nothing waits for the person.'+NOTE_BASE)
LEADROW='<div class="step" style="align-items:flex-start"><svg class="ic sm" aria-hidden="true"><use href="#i-shield"/></svg><span style="min-width:0">Lead allowed <span class="t2">iPhone 16</span> <span class="t3">for this thread · Autopilot Full · Agent access is on</span></span></div>'
s=rep(s,PANEL_TOP,PANEL_TOP+'<div class="steps">'+LEADROW+'</div>')
assert bal(s)==0; F['device-agent-panel-lead']=s

anchor=sec(t,'device-agent-off')
assert t.count(anchor)==1
t=t.replace(anchor,anchor+''.join(F.values()))
NAV={'device-agent-panel-waiting':'Device: the request card in the Devices panel','device-agent-panel-waiting-several':'Device: several requests in the Devices panel','device-agent-panel-answered':'Device: answered, the card is gone from both places','device-agent-panel-lead':'Device: the lead answered in the Devices panel'}
i=t.index('aria-label="Screens"'); j=t.index('</nav>',i); assert t.count('</nav>')==1
t=t[:j]+''.join('<a href="#%s">%s</a>'%(k,v) for k,v in NAV.items())+t[j:]
i=re.findall(r'<section id="([^"]+)"',t); assert len(i)==len(set(i)),'duplicate ids'
assert all(('<section id="%s">'%n) in t for n in F)
assert len(t.encode('utf-8'))<16.6e6,'page 1 size guard'
assert t.count(PIN)==4
ids_new=ids_txt+('' if ids_txt.endswith('\n') else '\n')+''.join(n+'\n' for n in F if n not in ids_txt.split())
if DRY: print('dry run ok',len(t.encode('utf-8'))); sys.exit(0)
open(P1,'w',encoding='utf-8',newline='').write(t); open(IDS,'w',encoding='utf-8',newline='').write(ids_new); print('Pass 456 applied')
