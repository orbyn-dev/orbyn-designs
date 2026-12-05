#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 433 (app origin/main 0862e3629): H26 show-elements UI frames (Android list, loading, empty, truncated, three service errors, iOS disabled). Planned: the service half is built, the drawer is not. Idempotent; --dry-run."""
import os, re, sys
from html.parser import HTMLParser
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P1=os.path.join(ROOT,'artifacts','engineer-designs.html')
IDS=os.path.join(ROOT,'briefs','engineering-design-match','ids.txt')
PIN='Pass 433 (app origin/main 0862e3629).'
NEW=['device-tools-accessibility-elements','device-tools-accessibility-loading','device-tools-accessibility-empty','device-tools-accessibility-truncated','device-tools-accessibility-error-refused','device-tools-accessibility-error-adb','device-tools-accessibility-error-not-ready','device-tools-accessibility-ios']
DRY='--dry-run' in sys.argv
t=open(P1,encoding='utf-8',newline='').read()
def addids():
    it=open(IDS,encoding='utf-8').read(); have=set(it.split()); add=[i for i in NEW if i not in have]
    if add and not DRY: open(IDS,'w',encoding='utf-8').write(it+('' if it.endswith('\n') else '\n')+'\n'.join(add)+'\n'); print('ids.txt: +%d'%len(add))
if PIN in t: addids(); print('Pass 433: already applied'); sys.exit(0)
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
base=sec('device-tools-accessibility')
ROWICON=re.search(r'<span class="pb-ri">(<svg.*?</svg>)</span>',base,re.S).group(1)
a=base.index('<div class="pb-dc">'); b=base.index('</div></div></div></aside>',a)
HEAD,TAIL=base[:a]+'<div class="pb-dc">',base[b:]
NV='<div style="display:flex;align-items:center;gap:8px;margin-bottom:2px"><span class="st "><i class="sd"></i>Not verified</span><span class="t3" style="font-size:11.5px">Not seen on a real device yet</span></div>'
BTN='<span role="button" aria-label="Read again" %s style="display:inline-flex;align-items:center;height:26px;padding:0 10px;border-radius:8px;background:var(--raise);color:var(--t1);font-size:12px%s">Read again</span>'
def head(sub,dis=False):
    btn=BTN%('aria-disabled="true"' if dis else '',';opacity:.5' if dis else '')
    return '<div class="pb-row" style="border-top:0"><div class="pb-rl"><b>Elements on screen</b><small>%s</small></div><div class="pb-rr">%s</div></div>'%(sub,btn)
def row(lbl,role,w,h,l,tp):
    return '<div class="pb-row"><span class="pb-ri">%s</span><div class="pb-rl"><b>%s</b><small>%s · %d × %d · at %d, %d</small></div></div>'%(ROWICON,lbl,role,w,h,l,tp)
ROWS=[('Sign in','Button',192,32,48,520),('Email','EditText',192,40,48,300),('[hidden: password field]','EditText',192,40,48,352),('Forgot password?','TextView',120,20,48,404),('Back','ImageButton',40,40,8,56),('Create account','Button',192,32,48,568)]
def rows(n=6): return ''.join(row(*r) for r in ROWS[:n])
ERR=lambda s:'<div role="alert" style="color:var(--red);font-size:12px;margin-top:6px">%s</div>'%s
FR={}
FR['elements']=('Device tools: accessibility, elements on screen','Planned: waits on an app PR (the service half is built: GET /api/devices/{id}/elements, Android only, a Local read; the drawer still draws Show elements as Planned, DeviceLive.test.tsx). The Accessibility tab lists what the Android screen shows now, in screen-tree order: one row for each labelled element with its label, its role (the widget class without its package, for example Button or EditText) and its box in screen pixels, width × height at left, top. A password field’s label reads “[hidden: password field]”: the service hides it, the drawer shows it as sent. “Read again” asks again; nothing refreshes by itself. The Show elements outline switch is gone from this pane: the service has no change for it, and outlines need a live screen (device-tools-accessibility-no-screen). Not verified: the service was built only against a stand-in adb, never a real emulator.',NV+head('6 elements on the screen now')+rows())
FR['loading']=('Device tools: accessibility, reading','Planned: waits on an app PR (service built, drawer not). While the read is out the pane says “Reading the screen…” with the working indicator, “Read again” is off and any earlier list stays dimmed under it, so nothing jumps. The read can take a moment because the service asks the device for its whole screen tree. The sentence is designer-worded: the service sends none while it works.',NV+head('Read in progress',True)+'<div class="pb-row"><div class="pb-rl"><b><i class="spin" aria-label="Reading" style="vertical-align:middle;margin-right:8px"></i>Reading the screen…</b><small>Asking the device what it shows</small></div></div>')
FR['empty']=('Device tools: accessibility, nothing labelled','Planned: waits on an app PR (service built, drawer not). A read that succeeds with an empty list says so in one muted line, “Nothing on the screen has a label.” It is not an error: the screen showed no element with a name or text (a full-screen game, a blank splash). The line is designer-worded. A dump with no complete hierarchy is a different case: the service answers tool_failed (device-tools-accessibility-error-refused).',NV+head('0 elements on the screen now')+'<div class="pb-row"><div class="pb-rl"><small>Nothing on the screen has a label.</small></div></div>')
FR['truncated']=('Device tools: accessibility, more than 500','Planned: waits on an app PR (service built, drawer not). The service sends at most 500 elements, in screen-tree order, and sets truncated when more were on the screen. The header then reads “500 elements, more were on the screen” and the list ends with one muted line, “Showing the first 500 elements.” The pane never scrolls the whole list into view at once: it is the drawer’s own scroll. Both sentences are designer-worded. The rows after the fifth are cut from this drawing.',NV+head('500 elements, more were on the screen')+rows(5)+'<div class="pb-row"><div class="pb-rl"><small>Showing the first 500 elements.</small></div></div>')
FR['error-refused']=('Device tools: accessibility, the device tool failed','Planned: waits on an app PR (service built, drawer not). When the read fails the pane shows the service’s own sentence in red under the header, and “Read again” works again: “The device tool could not do that. Try again.” (tool_failed, 502, also when the dump holds no complete screen tree). The same line style carries “The device did not answer in time.” (tool_timeout, 504) and “The device sent more than Orbyn can read.” (tool_output_too_large, 413), and “That device is no longer there.” (device_not_found, 404). The id says refused for history: the service has no refused answer, and this frame is tool_failed. Not verified: no real adb run backs these answers.',NV+head('Could not read the screen')+ERR('The device tool could not do that. Try again.'))
FR['error-adb']=('Device tools: accessibility, Android tools missing','Planned: waits on an app PR (service built, drawer not). When adb is not on the machine the service answers tool_missing (409) and the pane shows its sentence, “Android tools were not found. Install Android platform-tools and the emulator.”, in red. “Read again” works once they are installed. No link: the sentence is the service’s own and the drawer adds nothing to it.',NV+head('Could not read the screen')+ERR('Android tools were not found. Install Android platform-tools and the emulator.'))
FR['error-not-ready']=('Device tools: accessibility, device not started','Planned: waits on an app PR (service built, drawer not). A device that is not booted answers device_not_booted (409): the pane shows “Start the device first.” in red and “Read again” stays on, so the person starts the device and presses it. The pane does not read by itself when the device comes up.',NV+head('Could not read the screen')+ERR('Start the device first.'))
IOSROW='<div class="pb-row" style="border-top:0"><div class="pb-rl"><b>Show elements</b><small>iOS has no command that reads the element tree.</small></div><div class="pb-rr"><span class="st planned">Planned</span><span class="tgl" role="switch" aria-checked="false" aria-disabled="true" aria-label="Show elements" style="opacity:.5"></span></div></div>'
FR['ios']=('Device tools: accessibility on iOS','Planned: waits on an app PR (service built, drawer not). On an iPhone simulator the Accessibility tab keeps one disabled row: the Show elements switch, off and dimmed, with a Planned chip and the reason under the label, “iOS has no command that reads the element tree.” The drawer does not ask the service. If something did, the service answers action_unsupported (422) with “This device cannot do that.” before any tool runs. The reason line is designer-worded; the service gives no iOS-specific text. The list and the Read again button are not drawn on iOS.',NV+IOSROW)
out=''
for k,(h2,cap,body) in FR.items():
    i='device-tools-accessibility-'+k
    s=HEAD+body+TAIL
    s=rep(s,'<section id="device-tools-accessibility">','<section id="%s">'%i)
    s=rep(s,'<h2>Device tools: accessibility<span class="sbb-label">Planned</span></h2>','<h2>%s<span class="sbb-label">Planned</span></h2>'%h2)
    p0=s.index('<p>'); p1=s.index('</p>')
    s=s[:p0]+'<p>'+cap+' '+PIN+s[p1:]
    if k!='ios':
        s=s.replace('iPhone 16 · iOS 18.2','Pixel 8 · Android 15').replace('iPhone 16','Pixel 8').replace('iPhone simulator','Android emulator')
    assert bal(s)==0,(k,bal(s))
    out+=s
t=rep(t,sec('device-tools-accessibility-no-screen'),sec('device-tools-accessibility-no-screen')+out)
# the two earlier frames: no longer "no code and no spec"
LEAD='Not for the beta: no code and no spec yet (Lead ruling, pass 318). '
for i in ('device-tools-accessibility','device-tools-accessibility-no-screen'):
    s=sec(i); n=rep(s,LEAD,'Planned: waits on an app PR (the elements read is built in the service, Android only: GET /api/devices/{id}/elements; the drawer is not, see device-tools-accessibility-elements). ')
    n=n.replace('Show elements stays Planned on both platforms when the tools service is built: iOS has no command that reads the element tree, and Android can only do it from a live frame.','The outline switch drawn here needs a live screen and stays Planned: the service reads the element list without one on Android only, and iOS has no command that reads the element tree.')
    n=rep(n,' Pass 318 (app origin/main 36579c5d6).',' Pass 318 (app origin/main 36579c5d6). '+PIN)
    t=t.replace(s,n)
t=rep(t,'<a href="#device-tools-accessibility-no-screen">Device tools: accessibility, no live screen</a>','<a href="#device-tools-accessibility-no-screen">Device tools: accessibility, no live screen</a>'+''.join('<a href="#device-tools-accessibility-%s">%s</a>'%(k,FR[k][0]) for k in FR))
ids=re.findall(r'<section id="([^"]+)"',t); assert len(ids)==len(set(ids)); assert len(t.encode())<16_600_000
for i in NEW: assert bal(sec(i))==0
if DRY: print('dry run ok'); sys.exit(0)
open(P1,'w',encoding='utf-8',newline='').write(t); addids(); print('Pass 433 applied')
