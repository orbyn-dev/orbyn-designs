#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 455: a panel button in the phone (390 px) thread header, and the full-screen side panel sheet it opens.
Five Planned frames in engineer-designs.html (page 1), cloned from the phone frames layout-phone / x-phone-panel (stage, status bar, composer, sheet content)
and the narrow header of details-popover-narrow / device-narrow-window (Details, Terminal, Show side panel). Dark is the stage's own data-th="dark".
Designer rulings: the same PanelRight icon button as wider layouts, 16 px icon, 40x40 target, in the Layout group between Terminal and the more menu;
a plain button on the phone (never pressed, the sheet replaces the thread); the sheet has Back to thread and Close side panel, no Maximise; no badge.
Idempotent; --dry-run."""
import os, re, sys
from html.parser import HTMLParser
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P1=os.path.join(ROOT,'artifacts','engineer-designs.html')
IDS=os.path.join(ROOT,'briefs','engineering-design-match','ids.txt')
PIN='Pass 455 (phone panel button; app origin/main 7bae5067b).'
DRY='--dry-run' in sys.argv
t=open(P1,encoding='utf-8',newline='').read()
ids_txt=open(IDS,encoding='utf-8',newline='').read()
if PIN in t: print('Pass 455: already applied'); sys.exit(0)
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

BASE='Planned: the phone header has no panel button today (app origin/main); the sheet opens only from Ctrl+Alt+B. Not built.'
IC='<svg class="ic" aria-hidden="true" style="width:16px;height:16px"><use href="#%s"/></svg>'
BTN='display:inline-grid;place-items:center;width:40px;height:40px;border-radius:10px;color:var(--t2);flex:none;box-sizing:border-box'
def ib(label,icon,extra=''):
    return '<span role="button" tabindex="0" aria-label="%s" style="%s%s">%s</span>'%(label,BTN,extra,IC%icon)
TAP='background:var(--sel);color:var(--t1);outline:2px solid var(--t1);outline-offset:-2px'
def header(tap=False):
    return ('<header style="display:flex;align-items:center;gap:2px;padding:0 6px 0 4px;height:56px;box-sizing:border-box;border-bottom:1px solid var(--line);flex:none">'
      +ib('Back','i-left')
      +'<div style="flex:1 1 0;min-width:0;padding:0 4px"><h1 title="Fix login redirect" style="margin:0;font-size:15px;line-height:1.25;font-weight:500;letter-spacing:0;color:var(--t1);white-space:nowrap;overflow:hidden;text-overflow:ellipsis">Fix login redirect</h1>'
       '<div style="font-size:12px;line-height:1.3;color:var(--t3);white-space:nowrap;overflow:hidden;text-overflow:ellipsis">fix/login · Working</div></div>'
      +'<div role="group" aria-label="Layout" style="display:flex;align-items:center;gap:0;flex:none">'
      +'<span role="button" tabindex="0" aria-haspopup="dialog" aria-pressed="false" aria-label="Details" style="display:inline-flex;align-items:center;gap:6px;height:40px;padding:0 8px;border-radius:10px;color:var(--t2);font-size:13px;white-space:nowrap;box-sizing:border-box">'+IC%'i-info'+'Details</span>'
      +ib('Terminal','i-term')
      +ib('Show side panel','i-panel',(';'+TAP) if tap else '')
      +'<span role="button" tabindex="0" aria-haspopup="menu" aria-label="Thread menu" style="%s">%s</span></div></header>'%(BTN,IC%'i-more'))
def thread_phone(dark=False,tap=False):
    th=' data-th="dark"' if dark else ''
    return ('<div class="stage"><div class="phonepair"><div class="phone app"%s><div class="top"><span>9:41</span><span>●●●</span></div>'%th
      +header(tap)
      +'<div class="list pbody2" style="padding-top:16px"><div style="display:flex;flex-direction:column;gap:12px;padding:0 4px"><div class="you">Find out why login sends people back to /home instead of the page they were on.</div><div class="say">The redirect ignored <code>next</code>. I changed it and the tests now expect the original page.</div></div><div style="flex:1"></div>'
       '<div class="ecomp" style="margin:0 0 12px"><span class="phd">Ask anything. @ files, $ skills, / commands</span><div class="r"><span class="icb" role="button" aria-label="Attach files"><svg class="ic" aria-hidden="true"><use href="#i-clip"/></svg></span><span class="pick">Opus 5.5<svg class="ic sm" aria-hidden="true"><use href="#i-down"/></svg></span><span class="pick"><svg class="ic sm" aria-hidden="true"><use href="#i-sparkle"/></svg>High</span><span class="pick"><svg class="ic sm" aria-hidden="true"><use href="#i-shield"/></svg>Supervised</span><span class="send" role="button" aria-label="Send message"><svg class="ic" aria-hidden="true"><use href="#i-up"/></svg></span></div></div></div>'
       '<div class="tabbar" style="grid-template-columns:repeat(3,1fr)"><span class="on"><svg class="ic" aria-hidden="true"><use href="#i-chat"/></svg>Threads</span><span><svg class="ic" aria-hidden="true"><use href="#i-pr"/></svg>Pull requests</span><span><svg class="ic" aria-hidden="true"><use href="#i-gear"/></svg>Settings</span></div></div></div></div>')
def sheet_phone(dark=False):
    th=' data-th="dark"' if dark else ''
    pill=lambda l,on=False,ic='':'<span class="pill%s" role="tab" aria-selected="%s" style="height:32px;flex:none">%s</span>'%(' on' if on else '','true' if on else 'false',l)
    return ('<div class="stage"><div class="phonepair"><div class="phone app"%s><div class="top"><span>9:41</span><span>●●●</span></div>'%th
      +'<header class="drawer-head" style="display:flex;align-items:center;justify-content:space-between;padding:0 6px 0 12px;height:56px;box-sizing:border-box;flex:none">'
       '<span role="button" tabindex="0" style="display:inline-flex;align-items:center;height:40px;padding:0 14px;border-radius:10px;background:var(--raise);color:var(--t1);font-size:13px;box-sizing:border-box">Back to thread</span>'
       '<span class="end" style="display:flex">'+ib('Close side panel','i-x')+'</span></header>'
      +'<div class="ctx-tabs" role="tablist" aria-label="Panel tabs" style="display:flex;gap:6px;padding:0 16px 10px;overflow:hidden;flex:none;-webkit-mask-image:linear-gradient(90deg,#000 86%,transparent);mask-image:linear-gradient(90deg,#000 86%,transparent)">'
       +pill('Changes',True)+pill('redirect.ts')+pill('Browser')+pill('Activity')+pill('Side chat')+'</div>'
      +'<div class="list pbody2"><div class="file on"><svg class="ic sm" aria-hidden="true"><use href="#i-diff"/></svg><span class="nm">auth/redirect.ts</span><span class="num">+2 <span class="r">−1</span></span></div><div class="file"><svg class="ic sm" aria-hidden="true"><use href="#i-diff"/></svg><span class="nm">auth/redirect.test.ts</span><span class="num">+2 <span class="r">−2</span></span></div>'
       '<div class="hunk" style="margin:8px 0"><div class="hh">@@ after(req) @@</div><div><span>14</span><span></span>export function after(req) {</div><div class="del"><span>15</span><span>−</span>  return &quot;/home&quot;</div><div class="add"><span>15</span><span>+</span>  const next = req.query.next</div><div class="add"><span>16</span><span>+</span>  return inside(next) ? next : &quot;/&quot;</div><div><span>17</span><span></span>}</div></div></div></div></div></div>')

FIT=' Fit at 390 px: Back, the title with the branch and state under it (a longer title truncates with an ellipsis), Details with its text, Terminal, the panel button and the more menu; every target is 40 by 40 and the row does not scroll sideways. Details keeps its text here; it collapses to its Info icon only on a phone narrower than this row allows. No badge in this pass: nothing in the app feeds one. Ctrl+Alt+B still toggles the panel.'
NOTE_BTN=' The button is the one wider layouts draw (aria-label “Show side panel”, 16 px icon) in the Layout group, between Terminal and the more menu. On the phone it is a plain button, never shown pressed: opening the sheet replaces the whole thread, header included.'
CAPS={
 'phone-panel-button':('Phone header: panel button','',NOTE_BTN+FIT, lambda: thread_phone()),
 'phone-panel-button-dark':('Phone header: panel button, dark','',NOTE_BTN+FIT, lambda: thread_phone(dark=True)),
 'phone-panel-button-tap':('Phone header: panel button, tapped','',' The brief highlight and focus ring while the finger is down, the only pressed look the button has; it is gone once the sheet opens. Tapping opens the sheet (phone-panel-sheet). No badge in this pass: nothing in the app feeds one. Ctrl+Alt+B still toggles the panel.', lambda: thread_phone(tap=True)),
 'phone-panel-sheet':('Phone: the side panel sheet','',' The sheet opens full screen over the thread with the existing drawer header: Back to thread and Close side panel (X); there is no Maximise on the sheet. Both return to the thread and focus goes back to the header button. Below the header is the panel tab strip, here on Changes. Ctrl+Alt+B opens and closes it the same way.', lambda: sheet_phone()),
 'phone-panel-sheet-dark':('Phone: the side panel sheet, dark','',' The same sheet in the dark theme: Back to thread, Close side panel, no Maximise, the panel tab strip on Changes. Focus returns to the header button. Ctrl+Alt+B still works.', lambda: sheet_phone(dark=True)),
}
F={}
for i,(h,_,extra,fn) in CAPS.items():
    s='<section id="%s"><h2>%s<span class="sbb-label">Planned</span></h2><p>%s%s %s</p>%s</section>'%(i,h,BASE,extra,PIN,fn())
    assert bal(s)==0,i; F[i]=s
anchor=sec(t,'layout-phone')
t=t.replace(anchor,anchor+''.join(F.values()))
k=t.index('aria-label="Screens"'); e=t.index('</nav>',k); assert t.count('</nav>',k,e+6)==1
t=t[:e]+''.join('<a href="#%s">%s</a>'%(i,v[0]) for i,v in CAPS.items())+t[e:]
ids=re.findall(r'<section id="([^"]+)"',t); assert len(ids)==len(set(ids)),'duplicate ids'
assert all(('<section id="%s">'%n) in t for n in CAPS)
assert len(t.encode('utf-8'))<16.6e6,'page 1 size guard'
assert t.count(PIN)==5
ids_new=ids_txt+('' if ids_txt.endswith('\n') else '\n')+''.join(n+'\n' for n in CAPS if n not in ids_txt.split())
if DRY: print('dry run ok',len(t.encode('utf-8'))); sys.exit(0)
open(P1,'w',encoding='utf-8',newline='').write(t); open(IDS,'w',encoding='utf-8',newline='').write(ids_new); print('Pass 455 applied')
