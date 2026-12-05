#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 436 (app origin/main b28cac03): device-float shows the live screen like the docked Devices tab (Lead ruling); new frames device-float-starting, -stopped, -no-frame. All Planned until built. Idempotent; --dry-run."""
import os, re, sys
from html.parser import HTMLParser
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P2=os.path.join(ROOT,'artifacts','engineer-designs-2.html')
IDS=os.path.join(ROOT,'briefs','engineering-design-match','ids.txt')
PIN='Pass 436 (app origin/main b28cac03).'
NEW=['device-float-starting','device-float-stopped','device-float-no-frame']
DRY='--dry-run' in sys.argv
t=open(P2,encoding='utf-8',newline='').read()
def addids():
    it=open(IDS,encoding='utf-8').read(); add=[i for i in NEW if i not in it.split()]
    if add and not DRY: open(IDS,'w',encoding='utf-8').write(it+('' if it.endswith('\n') else '\n')+'\n'.join(add)+'\n'); print('ids.txt: +%d'%len(add))
if PIN in t: addids(); print('Pass 436: already applied'); sys.exit(0)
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
def divblock(s,start):
    d=0
    for m in re.finditer(r'<div\b|</div>',s[start:]):
        d+=1 if m.group(0)=='<div' else -1
        if d==0: return s[start:start+m.end()]
    raise AssertionError('unbalanced')
live=sec('device-live-screen')
ph=divblock(live,live.index('<div class="pb-phone and"'))
assert bal(ph)==0 and 'Live screen of Pixel 8' in ph
base=sec('device-float')
OLD_STAGE_RE=re.compile(r'<div style="display:flex;align-items:center;justify-content:center;min-height:240px;padding:16px;background:var\(--raise\)"><p style="margin:0;color:var\(--t2\);font-size:12px;overflow-wrap:anywhere;line-height:1\.4">No screenshot yet\. The live screen is Planned\.</p></div>')
assert len(OLD_STAGE_RE.findall(base))==1
def stage(inner,min_h=240): return '<div style="display:flex;align-items:center;justify-content:center;min-height:%dpx;padding:12px;background:var(--raise)">%s</div>'%(min_h,inner)
NOTE=lambda s:'<p style="margin:0;color:var(--t2);font-size:12px;overflow-wrap:anywhere;line-height:1.4">%s</p>'%s
LIVE=stage('<div style="position:relative;display:flex;justify-content:center;width:100%">'+ph+'</div>',300)
STOP=stage('<div role="status" style="display:flex;flex-direction:column;align-items:center;gap:8px;text-align:center"><span style="font-size:12px;color:var(--t2)">The live screen stopped. Try again.</span><span class="ghost" role="button" style="height:24px;padding:0 10px;font-size:12px">Try again</span></div>')
H2_OLD='<h2>Device: floating over the chat<span class="sbb-label">Beta</span></h2>'
STATES={
 'device-float':('Device: floating over the chat, live screen',LIVE,'Planned: waits on an app PR (Lead ruling: the floating window shows the live screen like the docked Devices tab; today it draws only the note “No screenshot yet. The live screen is Planned.”, FloatingDevice.tsx). The stage draws each frame the docked tab draws (liveStream.ts, DeviceView.tsx): when GET /api/devices/{id} lists the frame action the window asks for one PNG at a time, 400 ms after each answer, and draws it in place; nothing is asked while the window is hidden, and five failures in a row stop it (device-float-stopped). The window is view-only: no taps, no Type text and no toolbar of its own, so Dock is still how you control the device; the title bar, drag, resize, Dock and close × are as built (Float over chat, device-float-docked-hint). Before the first frame the stage says “Starting the live screen…” (device-float-starting). A device that is not booted keeps its own sentence, “Shut down. Start this device in its own tools to use the controls.” '),
 'device-float-starting':('Device: floating over the chat, starting the live screen',stage(NOTE('Starting the live screen…')),'Planned: waits on an app PR (same ruling as device-float). Until the first frame arrives the floating window says “Starting the live screen…”, the sentence the docked stage uses (DeviceView.tsx waitingForFrame). A frame that is not a PNG is dropped, so a service that answers anything else stays here. '),
 'device-float-stopped':('Device: floating over the chat, the live screen stopped',STOP,'Planned: waits on an app PR (same ruling as device-float). After five failed asks in a row, or a terminal service answer, the window says “The live screen stopped. Try again.” with a quiet Try again button that starts the stream again, as the docked stage does (DeviceView.tsx). Nothing is asked while it is stopped. '),
 'device-float-no-frame':('Device: floating over the chat, no screenshot',stage(NOTE('No screenshot yet. The live screen is Planned.')),'Planned: waits on an app PR (same ruling as device-float). A booted device whose detail does not list the frame action gets the sentence the docked tab shows in that case, “No screenshot yet. The live screen is Planned.”; it is the old floating-window note kept for a service without the live screen, not the first-frame wait. '),
}
out=''
for i,(h2,st,cap) in STATES.items():
    s=base
    s=rep(s,H2_OLD,'<h2>%s<span class="sbb-label">Planned</span></h2>'%h2)
    s=OLD_STAGE_RE.sub(lambda m:st,s,count=1)
    s=s.replace('<b style="font-weight:500;white-space:nowrap">iPhone 17 Pro</b>','<b style="font-weight:500;white-space:nowrap">Pixel 8</b>')
    a=s.index('<p>'); b=s.index('</p>')
    s=s[:a]+'<p>'+cap+PIN+s[b:]
    if i!='device-float': s=rep(s,'<section id="device-float">','<section id="%s">'%i)
    assert bal(s)==0,i
    out+=s if i!='device-float' else ''
    if i=='device-float': t=t.replace(base,s)
t=rep(t,sec('device-float'),sec('device-float')+out)
t=rep(t,'<a href="#device-float">Device: floating over the chat</a>','<a href="#device-float">Device: floating over the chat, live screen</a>'+''.join('<a href="#%s">%s</a>'%(i,STATES[i][0]) for i in NEW))
for i in ['device-float']+NEW: assert bal(sec(i))==0
ids=re.findall(r'<section id="([^"]+)"',t); assert len(ids)==len(set(ids)); assert len(t.encode())<16_600_000
if DRY: print('dry run ok'); sys.exit(0)
open(P2,'w',encoding='utf-8',newline='').write(t); addids(); print('Pass 436 applied')
