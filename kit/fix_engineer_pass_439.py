#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 439 (app origin/main 6d35ace8d): welcome-agents-none (app #2628, 534c062e8) and device-float, -starting, -stopped, -no-frame (app #2630, 6d35ace8d) flip to Beta. Idempotent; --dry-run."""
import os, re, sys
from html.parser import HTMLParser
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P1=os.path.join(ROOT,'artifacts','engineer-designs.html'); P2=os.path.join(ROOT,'artifacts','engineer-designs-2.html')
PIN='Pass 439 (app origin/main 6d35ace8d).'
DRY='--dry-run' in sys.argv
t1=open(P1,encoding='utf-8',newline='').read(); t2=open(P2,encoding='utf-8',newline='').read()
if PIN in t1 or PIN in t2: print('Pass 439: already applied'); sys.exit(0)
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
FW='web/src/features/onboarding/WelcomeAgentsNone.test.tsx'
FF='web/src/features/devices/FloatingDeviceLive.test.tsx'
NA='Not asserted: pixels, colours, motion; nothing seen on a real device (all jsdom with mocked clients). '
W=('Beta (jsdom-tested; app pull request #2628; '+FW+', ‘welcome-agents-none: none installed after the read says so, links the maker the service has a page for and shows no Not installed rows’, ‘welcome-agents-none: an empty list after the read is the same state, and Continue stays enabled’, ‘welcome-agents-none: while the engines are loading only Looking for agents… shows’, ‘welcome-agents-none: a failed read is not none found’, ‘welcome-agents-none: an installed agent keeps today\'s rows and the ACP registry row’, ‘welcome-agents-none: Check again reads the engines list once more and shows the agents when one appears’, ‘welcome-agents-none: Continue moves on to adding a project’ and ‘welcome-agents-none: a failed install-page read says so for that agent, and a refresh that failed after an empty read is not \'none found\'’). With no agent found the step titled “Connect an agent” says so plainly and offers each maker’s own install page as a link, taken from the vendor pages the installer keeps (vendor_pages.rs, as vendor_page {url, domain}); an engine with no page has no link. A vendor whose install-page read failed shows “&lt;Name&gt; · couldn’t read its install page” in place of its link (built, not drawn here). Check again, Skip for now and Continue are as in the built wizard; a failed read is never shown as none found. '+NA)
F={
'device-float':('Beta (jsdom-tested; app pull request #2630; '+FF+', ‘device-float: draws the polled frame in place and asks again 400 ms after each answer’, ‘device-float: is view only, with no taps, typing or toolbar of its own, and Dock stays’, ‘device-float: asks nothing while the window is hidden and resumes when visible’, ‘device-float: docking or closing the window stops the requests’ and ‘device-float: a device that is not booted keeps its own sentence and asks nothing’). The floating window shows the live screen the docked Devices tab shows: one frame at a time, asked again 400 ms after each answer, nothing asked while the window is hidden or after it is docked or closed. It is view-only: no taps, no Type text and no toolbar of its own, and Dock stays the way to control the device. While the device’s capabilities are still being read the window says “Reading the device…”. A device that is not booted keeps its own sentence, “Shut down. Start this device in its own tools to use the controls.” '+NA),
'device-float-starting':('Beta (jsdom-tested; app pull request #2630; '+FF+', ‘device-float-starting: says Starting until the first frame, and a non-PNG answer is dropped’). Until the first frame arrives the floating window says “Starting the live screen…”; a frame that is not a PNG is dropped, so a service that answers anything else stays here. '+NA),
'device-float-stopped':('Beta (jsdom-tested; app pull request #2630; '+FF+', ‘device-float-stopped: five failures in a row stop it, nothing is asked, and Try again restarts it’ and ‘device-float-stopped: a terminal service answer stops it at once’). After five failed asks in a row, or a terminal service answer, the window says “The live screen stopped. Try again.” with a quiet Try again button that starts the stream again; nothing is asked while it is stopped. '+NA),
'device-float-no-frame':('Beta (jsdom-tested; app pull request #2630; '+FF+', ‘device-float-no-frame: a booted device without the frame action keeps the Planned sentence and asks nothing’). A booted device whose detail does not list the frame action gets the sentence the docked tab shows in that case, “No screenshot yet. The live screen is Planned.”, and nothing is asked. '+NA),
}
def flip(t,i,cap):
    m=re.search(r'<section id="'+i+r'">.*?</section>',t,re.S); s=o=m.group(0)
    s=s.replace('<span class="st planned" style="vertical-align:middle;margin-left:8px"><i class="sd"></i>Planned</span></h2>','<span class="sbb-label">Planned</span></h2>',1)
    s=re.sub(r'<span class="sbb-label">Planned</span></h2>','<span class="sbb-label">Beta</span></h2>',s,count=1); assert 'Beta</span></h2>' in s,i
    a=s.index('<p>'); b=s.index('</p>'); s=s[:a]+'<p>'+cap+PIN+s[b:]
    assert bal(s)==0,i
    return t.replace(o,s)
t1=flip(t1,'welcome-agents-none',W)
for i,c in F.items(): t2=flip(t2,i,c)
for t in (t1,t2):
    ids=re.findall(r'<section id="([^"]+)"',t); assert len(ids)==len(set(ids)); assert len(t.encode())<16_600_000
if DRY: print('dry run ok'); sys.exit(0)
open(P1,'w',encoding='utf-8',newline='').write(t1); open(P2,'w',encoding='utf-8',newline='').write(t2); print('Pass 439 applied')
