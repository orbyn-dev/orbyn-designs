#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 457: the phone panel button (C31, app #2835, merge c4c097b78) and the agent-device request card in the Devices panel
(H27 step 1, app #2837, merge 2eb22d81f) are built. Eight frames go Planned -> Beta citing their tests;
device-agent-panel-waiting-several stays Planned, relabelled 'Waits on an app PR'. Page 1 only, no new ids.
Idempotent; --dry-run."""
import os, re, sys
from html.parser import HTMLParser
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P1=os.path.join(ROOT,'artifacts','engineer-designs.html')
PIN='Pass 457 (app origin/main c4c097b78; phone panel button built, app #2835).'
DRY='--dry-run' in sys.argv
t=open(P1,encoding='utf-8',newline='').read()
if PIN in t: print('Pass 457: already applied'); sys.exit(0)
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
def sec(i):
    m=re.findall(r'<section id="%s">.*?</section>'%i,t,re.S); assert len(m)==1,i; return m[0]
def edit(i,fn):
    global t
    o=sec(i); s=fn(o); assert bal(s)==0,i; t=t.replace(o,s)
def label(s): return rep(s,'<span class="sbb-label">Planned</span></h2>','<span class="sbb-label">Beta</span></h2>')
def cap(s,old_start,new_start,end_pin,mid=None):
    """replace the caption start `old_start` with `new_start`, append the pin before </p>"""
    s=rep(s,'<p>'+old_start,'<p>'+new_start)
    return rep(s,'</p><div class="stage">',' '+end_pin+'</p><div class="stage">')
def cite(app,groups):
    return 'Beta (jsdom-tested; '+app+', '+'; '.join(p+', '+', '.join('‘%s’'%x for x in ts) for p,ts in groups)+').'

# A) C31 phone panel button
LT='web/src/app/layouts.test.tsx'
A_APP='app #2835, merge c4c097b78'
TB='phone-panel-button: the Layout group draws Show side panel between Terminal and the thread menu, never pressed'
TS=['phone-panel-sheet: tapping it opens the sheet over the thread with the drawer header and no Maximise',
    'phone-panel-sheet: Back to thread returns to the thread and focuses the header button',
    'phone-panel-sheet: Close side panel returns to the thread and focuses the header button']
A_OLD='Planned: the phone header has no panel button today (app origin/main); the sheet opens only from Ctrl+Alt+B. Not built. '
A_NOT=' Not asserted: layout and colour (jsdom).'
A_REAL=' Also a real run: web/e2e/real/panel-tabs.spec.ts.'
A_PIN='Pass 457 (app origin/main c4c097b78).'
A_PIN1=PIN
HIT='every target uses the shared --hit size, 44 px on touch and 28 px otherwise, the same as the Terminal and more-menu buttons (the drawing shows 40 by 40)'
def btn(s):
    s=label(s)
    s=rep(s,'every target is 40 by 40',HIT)
    return cap(s,A_OLD,cite(A_APP,[(LT,[TB])])+A_REAL+A_NOT+' ',A_PIN1)
def btn_dark(s):
    s=label(s)
    s=rep(s,'every target is 40 by 40',HIT)
    return cap(s,A_OLD,cite(A_APP,[(LT,[TB])])+A_REAL+A_NOT+' ',A_PIN)
def tap(s):
    s=label(s)
    return cap(s,A_OLD,cite(A_APP,[(LT,[TB])])+A_REAL+A_NOT+' ',A_PIN)
def sheet(s):
    s=label(s)
    return cap(s,A_OLD,cite(A_APP,[(LT,TS)])+A_REAL+A_NOT+' ',A_PIN)
for i,f in [('phone-panel-button',btn),('phone-panel-button-dark',btn_dark),('phone-panel-button-tap',tap),('phone-panel-sheet',sheet),('phone-panel-sheet-dark',sheet)]: edit(i,f)

# B) H27 step 1 agent device card
B_APP='app #2837, merge 2eb22d81f'
B_OLD='Planned: needs owner hardware (agent-device, H27). Step 1 of #2753: the card in the Devices panel; the thread header status, Device chip and sidebar dot stay Planned (step 2). Not built. '
DTP='web/src/features/devices/DevicesToolsPreview.test.tsx'
AR='web/src/features/devices/agent/AgentRequests.test.tsx'
PH='web/src/features/panels/PanelHost.devices.test.tsx'
T_PH='counts a waiting agent request on the Devices tab, and drops the count once it is answered'
B_TAIL=(' Vitest only: no real spec exists for the card. The panel draws nothing while Agent access is off or revoked (the switch keeps its off sentence). '
        'The thread header status, the Device chip and the sidebar dot stay Planned (step 2 of #2753).')
LEAD_NOTE=' The row’s mode segment title-cases the service’s string (autopilot_full reads “Autopilot Full”) and is left out when the service sends none.'
B_PIN='Pass 457 (app origin/main 2eb22d81f; agent-device request card in the Devices panel built, H27 step 1, app #2837).'
def bf(groups,extra=''):
    def f(s):
        s=label(s)
        return cap(s,B_OLD,cite(B_APP,groups)+B_TAIL+extra+' ',B_PIN)
    return f
edit('device-agent-panel-waiting',bf([(DTP,['draws the one waiting request in the Devices panel and the thread (device-agent-panel-waiting)']),
  (AR,['draws the waiting request at the top of the Devices panel, above the device tabs']),(PH,[T_PH])]))
edit('device-agent-panel-answered',bf([(DTP,['clears both cards when the panel answers (device-agent-panel-answered)']),
  (AR,['sends one answer for one press and clears the card (device-agent-panel-answered)']),(PH,[T_PH])]))
edit('device-agent-panel-lead',bf([(DTP,['draws no card in the panel for the answered and lead frames, and the lead’s row in the lead frame'.replace('’',"'")]),
  (AR,['replaces the card with the lead\'s one line when the lead answered'])],LEAD_NOTE))

# C) several: stays Planned, waits on the service
def several(s):
    return cap(s,B_OLD,'Waits on an app PR (the service’s GET /api/devices/agent-access carries one request, the newest, so the Devices tab count is at most 1 until a service change; the stacked cards and the count “2” are not built): Step 1 of #2753 built the card for that one request in the Devices panel (app #2837, merge 2eb22d81f); the thread header status, Device chip and sidebar dot stay Planned (step 2). ',
      'Pass 457 (app origin/main 2eb22d81f; waits on a service change).')
edit('device-agent-panel-waiting-several',several)

assert 'Pass 457' in t and t.count(PIN)==1
i=re.findall(r'<section id="([^"]+)"',t); assert len(i)==len(set(i)),'duplicate ids'
assert len(t.encode('utf-8'))<16.6e6,'page 1 size guard'
if DRY: print('dry run ok',len(t.encode('utf-8'))); sys.exit(0)
open(P1,'w',encoding='utf-8',newline='').write(t); print('Pass 457 applied')
