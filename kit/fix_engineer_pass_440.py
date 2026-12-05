#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 440: P28 menu-bar popover and P29 quick launcher frames (page 2), Planned. Idempotent; --dry-run."""
import os, re, sys
from html.parser import HTMLParser
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P2=os.path.join(ROOT,'artifacts','engineer-designs-2.html')
IDS=os.path.join(ROOT,'briefs','engineering-design-match','ids.txt')
PIN='Pass 440.'
NEW=['menubar-icon-count','quick-launcher-shortcut-failed','menubar-popover','menubar-popover-empty','quick-launcher','quick-launcher-results','quick-launcher-empty']
DRY='--dry-run' in sys.argv
t=open(P2,encoding='utf-8',newline='').read()
def addids():
    it=open(IDS,encoding='utf-8').read(); add=[i for i in NEW if i not in it.split()]
    if add and not DRY: open(IDS,'w',encoding='utf-8').write(it+('' if it.endswith('\n') else '\n')+'\n'.join(add)+'\n'); print('ids.txt: +%d'%len(add))
if PIN in t: addids(); print('Pass 440: already applied'); sys.exit(0)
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
CAPT='Not for the beta (Lead ruling): after the beta it waits on an app PR (P28 and P29 have no UI yet; both are native desktop-shell work: a tray icon and a global shortcut; desktop/src-tauri/src/activity.rs already feeds the tray count). Designer-worded where marked: the per-row fields, the click action and the default shortcut are not specified yet. '
IC=lambda n,st='':'<svg class="ic" aria-hidden="true" style="%s"><use href="#%s"/></svg>'%(st,n)
MK='<svg class="mk" width="18" height="18" aria-hidden="true" style="color:var(--t1)"><use href="#m-eng-tray"/></svg>'
def strip(inner='',w='100%'):
    return '<div style="display:flex;align-items:center;gap:16px;height:30px;padding:0 14px;border-radius:8px;background:var(--raise);font-size:12.5px;color:var(--t1);width:%s;box-sizing:border-box"><span>Orbyn Engineering</span><span style="margin-left:auto;display:flex;align-items:center;gap:14px"><span>Sat 7 Nov</span>%s<span>14:32</span></span></div>'%(w,inner)
def trayicon(count=None,amber=False):
    x=MK
    if count is not None: x+='<span style="margin-left:4px;font-size:12px;font-variant-numeric:tabular-nums">%s</span>'%count
    if amber: x+='<span class="dot amber" style="margin-left:5px" aria-label="Something needs you"></span>'
    return '<span style="display:inline-flex;align-items:center" aria-label="Orbyn in the menu bar">%s</span>'%x
def lab(s): return '<div class="t3" style="font-size:11.5px;padding:10px 10px 4px">%s</div>'%s
def row(lead,title,sub,when='',sel=False):
    bg='background:var(--sel);' if sel else ''
    return '<div role="button" style="display:flex;align-items:center;gap:10px;min-height:44px;padding:4px 10px;border-radius:8px;%s"><span style="width:16px;display:inline-flex;justify-content:center;flex:none">%s</span><span style="flex:1;min-width:0;display:flex;flex-direction:column"><span style="font-size:12.5px;color:var(--t1);white-space:nowrap;overflow:hidden;text-overflow:ellipsis">%s</span><span class="t3" style="font-size:11.5px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">%s</span></span><span class="t3" style="font-size:11.5px;flex:none">%s</span></div>'%(bg,lead,title,sub,when)
SPIN='<i class="spin" aria-label="Running"></i>'
AMB='<span class="dot amber" aria-label="Needs you"></span>'
OK=IC('i-check','width:14px;height:14px;color:var(--t3)')
POP_SH='box-shadow:0 10px 30px rgba(0,0,0,.14),0 0 0 1px var(--line2)'
def popover(body,w=340):
    return '<div role="dialog" aria-label="Orbyn menu" style="position:absolute;right:48px;top:44px;width:%dpx;background:var(--main);border-radius:12px;padding:6px;%s;display:flex;flex-direction:column;gap:1px;font-size:12.5px">%s</div>'%(w,POP_SH,body)
def head(sub): return '<div style="display:flex;align-items:baseline;gap:8px;padding:8px 10px 4px"><b style="font-weight:600;font-size:13px">Orbyn</b><span class="t3" style="font-size:11.5px">%s</span></div>'%sub
FOOT='<div style="height:1px;background:var(--line);margin:6px 4px"></div><div role="button" style="display:flex;align-items:center;gap:10px;height:32px;padding:0 10px;border-radius:8px">Open Orbyn<span class="t3" style="margin-left:auto;font-size:11.5px">⌘O</span></div><div role="button" style="display:flex;align-items:center;gap:10px;height:32px;padding:0 10px;border-radius:8px">New thread<span class="t3" style="margin-left:auto;font-size:11.5px">⌘N</span></div><div role="button" style="display:flex;align-items:center;gap:10px;height:32px;padding:0 10px;border-radius:8px">Quit Orbyn<span class="t3" style="margin-left:auto;font-size:11.5px">⌘Q</span></div>'
def frame(i,h2,cap,inner,h=420,w=760):
    return '<section id="%s"><h2>%s<span class="sbb-label">Planned</span></h2><p>%s %s</p><div class="stage"><div class="app" style="width:%dpx;height:%dpx;display:block;position:relative;padding:14px;box-sizing:border-box">%s</div></div></section>'%(i,h2,CAPT+cap,PIN,w,h,inner)
# P28
count_frame=''.join('<div style="margin-bottom:18px"><h3 style="margin:0 0 8px;font-size:12.5px;font-weight:600;color:var(--t2)">%s</h3>%s</div>'%(l,strip(trayicon(*a))) for l,a in [('macOS, nothing running',()),('macOS, two running',(2,)),('macOS, nine running',(9,))])
count_frame+='<div style="margin-bottom:6px"><h3 style="margin:0 0 8px;font-size:12.5px;font-weight:600;color:var(--t2)">Windows: no number, a tooltip</h3><div style="display:flex;align-items:center;gap:12px;height:44px;padding:0 14px;border-radius:8px;background:var(--raise);justify-content:flex-end">'+MK+'<span class="t3" style="font-size:12px">14:32</span></div><div role="tooltip" style="margin:6px 0 0 auto;width:max-content;max-width:340px;padding:7px 10px;border-radius:8px;background:var(--main);box-shadow:0 6px 20px rgba(0,0,0,.14),0 0 0 1px var(--line2);font-size:12px;line-height:1.45">Orbyn: 2 running, 1 needs you, 1 finished you have not seen</div></div>'
f1=frame('menubar-icon-count','Menu bar: the icon and its count','The tray icon is the one-colour mark (logo-mono-tray). On macOS the tray title is the number of running threads, beside the icon, and only while more than none are running (the app sets it with set_title); at zero there is no number. Windows has no badge, so it keeps the mark alone and puts a summary in the tooltip: how many threads are running, how many need the person and how many finished unseen. The tooltip sentence is designer-worded. Linux is not a target.',count_frame,h=420)
pop=popover(head('2 running · 1 needs you')+lab('Needs you')+row(AMB,'Project icon picker','orbyn-engineering · Waiting for approval','2 min')+lab('Running')+row(SPIN,'Fix login redirect','orbyn-engineering · Running','14 min')+row(SPIN,'Crew: usage report','orbyn-planner · Running','3 min')+lab('Finished')+row(OK,'Usage cost filters','orbyn-engineering · Passed','1 h')+lab('Plan usage')+'<div class="t3" style="font-size:12.5px;padding:0 10px 6px">38% of this week used</div>'+FOOT)
f2=frame('menubar-popover','Menu bar: the popover','Clicking the tray icon opens a small popover under it with the person’s threads in three groups: Needs you first (amber dot), Running (the working spinner) and Finished (a check, the last few only). Each row shows the thread, its project and one state sentence, and when it last changed. A row opens that thread in the app and brings the window forward. The footer has Open Orbyn, New thread and Quit Orbyn. Plan usage is read when the popover opens (the usage sentence is designer-worded). A row opens that thread in the main window; that click action is designer-worded. The popover holds no controls for a thread itself: approving and answering happen in the app.',strip(trayicon(2))+pop,h=560)
pop2=popover(head('Nothing is running')+'<div class="t3" style="font-size:12.5px;padding:14px 10px 10px">No thread is running or waiting for you.</div>'+lab('Plan usage')+'<div class="t3" style="font-size:12.5px;padding:0 10px 6px">38% of this week used</div>'+FOOT)
f3=frame('menubar-popover-empty','Menu bar: the popover with nothing running','With no thread running or waiting the popover says so in one muted line and keeps the footer, so New thread and Open Orbyn are one click away. Finished threads from today stay listed under Finished when there are any; this frame has none. Plan usage is read when the popover opens, so it is shown here too.',strip(trayicon())+pop2,h=300)
# P29
def win(inner,h): return '<div style="position:absolute;left:50%%;top:60px;transform:translateX(-50%%);width:560px;background:var(--main);border-radius:16px;box-shadow:0 16px 48px rgba(0,0,0,.18),0 0 0 1px var(--line2);overflow:hidden;font-size:13px" role="dialog" aria-label="Quick launcher">%s</div>'%inner
def sbar(text,typed=False):
    c='color:var(--t1)' if typed else 'color:var(--t3)'
    return '<div style="display:flex;align-items:center;gap:10px;height:52px;padding:0 16px;border-bottom:1px solid var(--line)">%s<span style="flex:1;font-size:14.5px;%s">%s</span><kbd class="t3" style="font-size:11.5px">Esc</kbd></div>'%(IC('i-search','width:16px;height:16px;color:var(--t3)'),c,text)
def nrow(proj,sel=False,typed=None):
    title='New thread in %s'%proj if not typed else 'Start a thread: “%s” in %s'%(typed,proj)
    return row(IC('i-edit','width:14px;height:14px;color:var(--t2)'),title,'','↵' if sel else '',sel)
LFOOT='<div style="display:flex;align-items:center;gap:16px;height:34px;padding:0 16px;border-top:1px solid var(--line);font-size:11.5px" class="t3"><span>↵ Open</span><span>↑ ↓ Move</span><span>Esc Close</span></div>'
BG='<div style="position:absolute;inset:0;background:color-mix(in srgb,var(--t1) 6%,transparent)"></div>'
q1=win(sbar('Start a thread, or find one')+'<div style="padding:6px">'+lab('New')+nrow('orbyn-engineering',True)+nrow('orbyn-planner')+lab('Running')+row(SPIN,'Fix login redirect','orbyn-engineering · Running','14 min')+row(SPIN,'Crew: usage report','orbyn-planner · Running','3 min')+lab('Needs you')+row(AMB,'Project icon picker','orbyn-engineering · Waiting for approval','2 min')+'</div>'+LFOOT,0)
g1=frame('quick-launcher','Quick launcher','A global shortcut (default ⌥ Space, designer-worded) opens a small window over whatever the person is doing, even when Orbyn is in the background. The field says “Start a thread, or find one”. Below it, New rows start a thread in a project (the last used project first, selected), then Running and Needs you threads to jump to. ↵ opens the selected row, ↑ ↓ move, Esc closes it. Choosing a thread brings the app forward on it; choosing New opens the new-thread composer in that project. The window is one column and never scrolls sideways.',BG+q1,h=560,w=760)
q2=win(sbar('login',True)+'<div style="padding:6px">'+lab('Threads')+row(SPIN,'Fix login redirect','orbyn-engineering · Running','14 min',True)+lab('New')+nrow('orbyn-engineering',False,'login')+'</div>'+LFOOT,0)
g2=frame('quick-launcher-results','Quick launcher: typing','Typing filters the threads by title and keeps one New row that carries the typed text, so ↵ on it starts a thread from what was typed. The matching thread is first and selected. Matching is on the thread title and its project name.',BG+q2,h=380,w=760)
q3=win(sbar('Start a thread, or find one')+'<div style="padding:6px">'+lab('New')+nrow('orbyn-engineering',True)+nrow('orbyn-planner')+'<div class="t3" style="font-size:12.5px;padding:12px 10px">No thread is running or waiting for you.</div></div>'+LFOOT,0)
g3=frame('quick-launcher-empty','Quick launcher: nothing running','With no thread running or waiting the Running and Needs you groups are left out and one muted line says so; the New rows stay.',BG+q3,h=420,w=760)
FOOT2=FOOT.replace('<div role="button" style="display:flex;align-items:center;gap:10px;height:32px;padding:0 10px;border-radius:8px">New thread','<div role="button" style="display:flex;align-items:center;gap:10px;height:32px;padding:0 10px;border-radius:8px">Open quick launcher<span class="t3" style="margin-left:auto;font-size:11.5px">no shortcut</span></div><div role="button" style="display:flex;align-items:center;gap:10px;height:32px;padding:0 10px;border-radius:8px">New thread',1)
pop3=popover(head('Nothing is running')+'<div class="t3" style="font-size:12.5px;padding:14px 10px 10px">No thread is running or waiting for you.</div>'+lab('Plan usage')+'<div class="t3" style="font-size:12.5px;padding:0 10px 6px">38% of this week used</div>'+FOOT2,w=300)
setc='<div style="position:absolute;left:14px;top:96px;width:340px;background:var(--main);border-radius:12px;padding:14px;box-shadow:0 0 0 1px var(--line2);display:flex;flex-direction:column;gap:10px"><b style="font-weight:600">Quick launcher</b><div style="display:flex;align-items:center;gap:10px"><span class="t3" style="flex:1;font-size:12.5px">Shortcut</span><span class="field" style="height:30px;width:120px;justify-content:center;color:var(--t1)">⌥ Space</span></div><div role="alert" style="color:var(--amber);font-size:12px;line-height:1.5">That shortcut could not be registered. Another app may be using it. Choose another key, or open the launcher from the menu bar.</div></div>'
g4=frame('quick-launcher-shortcut-failed','Quick launcher: the shortcut could not be registered','When the global shortcut cannot be registered (another app holds it) the launcher is not lost: the menu-bar popover gets an Open quick launcher row, and Settings shows the shortcut field with an amber sentence naming the cause and the way out. The shortcut is configurable in Settings; the default key (⌥ Space) and both sentences are designer-worded. The row says no shortcut while it is unregistered.',setc+strip(trayicon())+pop3,h=400)
out=f1+f2+f3+g1+g2+g3+g4
for s in (f1,f2,f3,g1,g2,g3,g4): assert bal(s)==0
anchor='</section>\n<script>'
i=t.rfind('</section>'); assert i>0
t=t[:i+10]+out+t[i+10:]
nav_end='</nav>'
j=t.index(nav_end,t.index('aria-label="Screens"'))
t=t[:j]+''.join('<a href="#%s">%s</a>'%(i2,h) for i2,h in [('menubar-icon-count','Menu bar: the icon and its count'),('menubar-popover','Menu bar: the popover'),('menubar-popover-empty','Menu bar: the popover with nothing running'),('quick-launcher','Quick launcher'),('quick-launcher-results','Quick launcher: typing'),('quick-launcher-empty','Quick launcher: nothing running'),('quick-launcher-shortcut-failed','Quick launcher: the shortcut could not be registered')])+t[j:]
ids=re.findall(r'<section id="([^"]+)"',t); assert len(ids)==len(set(ids)); assert len(t.encode())<16_600_000
if DRY: print('dry run ok'); sys.exit(0)
open(P2,'w',encoding='utf-8',newline='').write(t); addids(); print('Pass 440 applied')
