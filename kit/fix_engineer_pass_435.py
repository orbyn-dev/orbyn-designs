#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 435 (app origin/main 23901878d): the eight device-tools-accessibility-* frames flip to Beta (app #2617). Idempotent; --dry-run."""
import os, re, sys
from html.parser import HTMLParser
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P1=os.path.join(ROOT,'artifacts','engineer-designs.html')
PIN='Pass 435 (app origin/main 23901878d).'
DRY='--dry-run' in sys.argv
t=open(P1,encoding='utf-8',newline='').read()
if PIN in t: print('Pass 435: already applied'); sys.exit(0)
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
def sec(i):
    m=re.search(r'<section id="'+i+r'">.*?</section>',t,re.S); return m.group(0)
F='web/src/features/devices/tools/ToolsAccessibility.test.tsx'
E2E='web/e2e/real/device-tools.spec.ts'
P='device-tools-accessibility-'
NA='Not asserted: pixels, colours, motion, the spinner’s look. '
CAP={
'elements':('Beta (jsdom-tested; '+F+', ‘device-tools-accessibility-elements: lists each labelled element with its role and box, and nothing reads by itself’, ‘device-tools-accessibility-elements: Read again reads once per click and ignores a press while a read is out’ and ‘device-tools-accessibility-elements: a new device drops the old list and reads only when pressed’; a real-service run against the stand-in adb: '+E2E+', ‘the Accessibility tab reads the element list only when Read again is pressed’). The Accessibility tab lists what the Android screen shows when Read again is pressed, in screen-tree order: one row for each labelled element with its label, its role (the widget class without its package) and its box, width × height at left, top. Nothing reads by itself: before the first read the header says “Not read yet” and the list is empty. A password field’s label reads “[hidden: password field]”. The Show elements outline switch is not in this pane; outlines need a live screen (device-tools-accessibility-no-screen, still Planned). Not verified on a real emulator: the service was built only against a stand-in adb. '+NA),
'loading':('Beta (jsdom-tested; '+F+', ‘device-tools-accessibility-loading: says Reading the screen…, disables Read again and dims the earlier list’). While a read is out the header says “Read in progress”, the pane says “Reading the screen…” with “Asking the device what it shows”, Read again is off and the earlier list stays dimmed under it, so nothing jumps. '+NA),
'empty':('Beta (jsdom-tested; '+F+', ‘device-tools-accessibility-empty: an empty list is one muted line, not an error’). A read that succeeds with no element says so in one muted line, “Nothing on the screen has a label.”, with “0 elements on the screen now” in the header and no red alert. A dump with no complete screen tree is the tool_failed error, not this. '+NA),
'truncated':('Beta (jsdom-tested; '+F+', ‘device-tools-accessibility-truncated: names the 500 cap in the header and ends with the muted line’). The service sends at most 500 elements in screen-tree order; when more were on the screen the header reads “500 elements, more were on the screen” and the list ends with “Showing the first 500 elements.” The rows after the fifth are cut from this drawing. '+NA),
'error-refused':('Beta (jsdom-tested; '+F+', ‘%s: draws the service\'s sentence in red under the header and keeps Read again on (%s)’, an it.each over the three error frames and four service codes: this frame is tool_failed, 502, “The device tool could not do that. Try again.”, and the same line carries tool_timeout “The device did not answer in time.”, tool_output_too_large “The device sent more than Orbyn can read.” and device_not_found “That device is no longer there.”). The header reads “Could not read the screen” and Read again stays on; pressing it reads again and the red line goes. The id says refused for history: the service has no refused answer. '+NA),
'error-adb':('Beta (jsdom-tested; '+F+', ‘%s: draws the service\'s sentence in red under the header and keeps Read again on (%s)’, the it.each row for tool_missing, 409: “Android tools were not found. Install Android platform-tools and the emulator.”). The header reads “Could not read the screen” and Read again stays on. '+NA),
'error-not-ready':('Beta (jsdom-tested; '+F+', ‘%s: draws the service\'s sentence in red under the header and keeps Read again on (%s)’, the it.each row for device_not_booted, 409: “Start the device first.”). The header reads “Could not read the screen” and Read again stays on; the pane does not read by itself when the device comes up. '+NA),
'ios':('Beta (jsdom-tested; '+F+', ‘device-tools-accessibility-ios: one disabled Show elements row with a Planned chip and its reason, and no service call’). Beta covers the built disabled row: on an iPhone simulator the Accessibility tab keeps one disabled Show elements switch, off, with a Planned chip and “iOS has no command that reads the element tree.”; reading elements on iOS stays Planned, which is what the chip says. No list and no Read again. '+NA),
}
dim=None
for k in CAP:
    i=P+k; s=sec(i); o=s
    s=rep(s,'<span class="sbb-label">Planned</span></h2>','<span class="sbb-label">Beta</span></h2>')
    a=s.index('<p>'); b=s.index('</p>')
    txt=CAP[k]
    s=s[:a]+'<p>'+txt+PIN+s[b:]
    if k=='elements':
        dim=re.findall(r'<div class="pb-row"><span class="pb-ri">.*?</div></div>',s[s.index('Elements on screen'):],re.S)
        assert len(dim)==6,len(dim)
    assert bal(s)==0,k
    t=t.replace(o,s)
s=sec(P+'loading'); o=s
s=rep(s,'<small>Asking the device what it shows</small></div></div>','<small>Asking the device what it shows</small></div></div><div style="opacity:.5">'+''.join(dim)+'</div>')
assert bal(s)==0; t=t.replace(o,s)
ids=re.findall(r'<section id="([^"]+)"',t); assert len(ids)==len(set(ids)); assert len(t.encode())<16_600_000
if DRY: print('dry run ok'); sys.exit(0)
open(P1,'w',encoding='utf-8',newline='').write(t); print('Pass 435 applied')
