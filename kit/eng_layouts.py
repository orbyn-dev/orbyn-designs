"""Builds out/eng_layouts.json: the window-width breakpoints for the Engineering app.

Rules (decided by the designer, 2026-11-07):
  1160 px and wider  full layout (every other frame on the page)
  900 to 1159 px     medium: sidebar docked, side panel is a non-modal overlay on the right of the thread
  720 to 899 px      small: sidebar is a drawer too, panel stays an overlay
  below 720 px       desktop app minimum is 720; the web app uses the small layout from 600 and the phone layout below 600
"""
import json
import re
from eng_more_lib import *

CSS = EXTRA + """
.app.collapsed .ebody{padding-top:44px;box-sizing:border-box}
.app.collapsed::before{content:"";position:absolute;left:0;right:0;top:0;height:44px;background:var(--main);z-index:5}
.app.uni.collapsed>.tb{z-index:25}
.panel.ov{position:absolute;right:0;top:58px;bottom:0;border-top:1px solid var(--line);border-top-left-radius:12px;z-index:10;box-shadow:-14px 0 32px rgba(0,0,0,.14),-1px 0 0 var(--line2);border-left:0}
.app[data-th="dark"] .panel.ov,.app[data-th="dim"] .panel.ov{box-shadow:-14px 0 32px rgba(0,0,0,.55),-1px 0 0 var(--line2)}
.lscrim{position:absolute;left:0;right:0;bottom:0;top:0;background:rgba(0,0,0,.28);z-index:15}
.ldrawer{position:absolute;left:0;top:0;bottom:0;width:224px;z-index:20;background:var(--bg);box-shadow:14px 0 32px rgba(0,0,0,.18),1px 0 0 var(--line2);display:flex}
.ldrawer .side{width:224px;flex:none}
.bptbl{display:grid;grid-template-columns:150px 120px minmax(0,1fr) minmax(0,1fr);gap:0;font-size:12.5px;color:var(--t2);line-height:1.5}
.bptbl>div{padding:10px 12px;border-top:1px solid var(--line)}
.bptbl>div.h{color:var(--t3);font-size:11.5px;border-top:0}
.bptbl>div.w{color:var(--t1);font-family:var(--mono);font-size:12px}
.bpbar{display:flex;height:34px;border-radius:9px;overflow:hidden;font-size:11.5px;color:var(--t2);margin:6px 0 0;box-shadow:inset 0 0 0 1px var(--line)}
.bpbar span{display:flex;align-items:center;justify-content:center;border-left:1px solid var(--line);white-space:nowrap;padding:0 8px}
.bpbar span:first-child{border-left:0}
.bpbar span.a{background:var(--raise)}.bpbar span.b{background:var(--sel)}
"""

T = []
def add(id, title, desc, stage):
    T.append((id, title, desc, stage))

TABS5 = ["Diff", "Files", "Browser", "Activity", "Side chat"]
PBODY = PB(FILE("auth/redirect.ts", num(2, 1), on=True) + FILE("auth/redirect.test.ts", num(2, 2)) + HUNK())

def THREAD(panel_open, w_note=None):
    hdr = HDR(status=ic("check") + "Done · 1m 16s", acts=HACTS(panel_open), title='<span style="white-space:nowrap">Fix login redirect</span>')
    return COL(hdr + TL(YOU(Q1), BASE_STEPS, SAY("The redirect ignored <code>next</code>. I changed it and the tests now expect the original page.")) + COMP())

def SIZED(html, w, h):
    return html.replace('<div class="app">', '<div class="app" style="width:%dpx;height:%dpx">' % (w, h), 1)

def PANEL_OV(width=380):
    return PANEL("Diff", PBODY, tabs=TABS5, st="width:%dpx" % width).replace('<aside class="panel"', '<aside class="panel ov"', 1)

def TBAR():
    return ('<div class="tb"><div class="lights"><i></i><i></i><i></i></div>'
            '<span class="tbi" aria-label="Show sidebar"><svg class="ic" aria-hidden="true"><use href="#i-sidebar"/></svg></span>'
            '<span class="tbi" aria-label="Back"><svg class="ic" aria-hidden="true"><use href="#i-left"/></svg></span>'
            '<span class="tbi dim" aria-label="Forward"><svg class="ic" aria-hidden="true"><use href="#i-right"/></svg></span></div>')

def SMALL(w, h, panel_open=False, drawer=False):
    """Sidebar collapsed to a drawer: the title bar keeps the sidebar toggle, the thread takes the width."""
    ecol = THREAD(panel_open)
    panel = PANEL_OV() if panel_open else ""
    scrim = '<div class="lscrim"></div><div class="ldrawer">%s</div>' % SIDE if drawer else ""
    return ('<div class="app uni has-side collapsed" style="width:%dpx;height:%dpx">%s'
            '<div class="ebody" style="grid-template-columns:minmax(0,1fr)"><main class="emain" style="grid-template-columns:minmax(0,1fr);position:relative">%s%s</main>%s</div></div>'
            ) % (w, h, TBAR(), ecol, panel, scrim)

def MEDIUM(w, panel_open):
    panel = PANEL_OV() if panel_open else ""
    html = APP(THREAD(panel_open), panel, cols="minmax(0,1fr);position:relative")
    return SIZED(html, w, 700)

# ---------- the rule table ----------
ROWS = [
    ("1160 px and wider", "Full", "Sidebar, thread and side panel all docked; the thread narrows when the panel opens. Every other frame on this page.", "Panel width as set (360, 520 or 720 px)."),
    ("900 to 1159 px", "Medium", "Sidebar stays docked.", "The side panel becomes a non-modal overlay on the right of the thread, at its set width and at most 60% of the window. The thread does not reflow. Esc or the header button closes it."),
    ("720 to 899 px", "Small", "The sidebar collapses to a drawer opened from the title bar’s sidebar button. It opens over the thread with a scrim and closes on a choice or Esc.", "Overlay, as in medium."),
    ("Below 720 px", "Minimum", "The desktop app does not go below 720 px; its minimum window width is 720. The web app uses the small layout from 600 px.", "Overlay, as in small. Below 600 px the web app switches to the phone layout."),
]
tbl = '<div class="bptbl"><div class="h">Window width</div><div class="h">Layout</div><div class="h">Sidebar</div><div class="h">Side panel</div>'
for a, b, c, d in ROWS:
    tbl += '<div class="w">%s</div><div>%s</div><div>%s</div><div>%s</div>' % (a, b, c, d)
tbl += "</div>"
bar = ('<div class="bpbar" role="img" aria-label="Breakpoints from phone to full layout">'
       '<span class="a" style="flex:6">0 to 599 · phone (web)</span><span class="b" style="flex:1.2">600 to 719 · small (web)</span>'
       '<span class="a" style="flex:1.8">720 to 899 · small</span><span class="b" style="flex:2.6">900 to 1159 · medium</span><span class="a" style="flex:5">1160+ · full</span></div>')
add("layout-breakpoints", "Window widths and layouts",
    "Every other frame on this page is the full layout, which applies from 1160 px up. Below that the side panel stops docking, then the sidebar folds into a drawer. The frames after this one show each step. Build note: the numbers are the designer’s decision; 600 and 720 are the points where the web app and the desktop app change.",
    '<div style="display:flex;flex-direction:column;gap:14px;max-width:1100px">' + bar + tbl + "</div>")

add("layout-medium", "Medium layout, panel closed (1000 px)",
    "From 900 to 1159 px the sidebar stays docked and the thread takes the rest of the width. The header’s Show side panel button is plain because the panel is closed.",
    MEDIUM(1000, False))
add("layout-medium-panel", "Medium layout, panel open as an overlay (1000 px)",
    "The side panel opens over the right of the thread, under the header so the header buttons stay in reach, at its set width (here 380 px; never more than 60% of the window). It is non-modal: the thread behind it stays where it was and does not reflow. Escape or the header button closes it and returns focus to the button. Show side panel is pressed while the panel is open.",
    MEDIUM(1000, True))
add("layout-small", "Small layout, sidebar collapsed (800 px)",
    "From 720 to 899 px the sidebar collapses. The title bar keeps the sidebar button next to Back and Forward, and the thread takes the full width.",
    SMALL(800, 700))
add("layout-small-sidebar", "Small layout, sidebar drawer open (800 px)",
    "The sidebar button opens the sidebar as a drawer over the thread, with a scrim over the rest. Choosing a thread, pressing Escape or tapping the scrim closes it and returns focus to the sidebar button.",
    SMALL(800, 700, drawer=True))
add("layout-small-panel", "Small layout, panel overlay open (800 px)",
    "The side panel overlays the thread exactly as in the medium layout. Only one of the drawer and the panel is open at a time: opening one closes the other.",
    SMALL(800, 700, panel_open=True))
add("layout-minimum", "Minimum window (720 px)",
    "The desktop app cannot be made narrower than 720 px. At the minimum the thread header keeps its title, branch and status; the composer’s model and effort pickers stay on one line. The web app between 600 and 719 px looks the same.",
    SMALL(720, 700))

# ---------- phone ----------
def PH_THREAD():
    body = ('<div style="display:flex;flex-direction:column;gap:12px;padding:0 4px">' + YOU(Q1) + SAY("The redirect ignored <code>next</code>. I changed it and the tests now expect the original page.") + "</div>"
            '<div style="flex:1"></div>' + COMP(st="margin:0 0 12px"))
    return phone("Fix login redirect", "fix/login · Done", body, tabbar=[("chat", "Threads", True), ("pr", "Pull requests", False), ("gear", "Settings", False)],
                 back=None)

def PH_PANEL():
    tabs = '<div style="display:flex;gap:6px;padding:0 16px 8px;overflow:hidden">' + "".join('<span class="pill%s">%s</span>' % (" on" if t == "Diff" else "", t) for t in ["Diff", "Files", "Browser", "Activity", "Side chat"]) + "</div>"
    body = tabs + FILE("auth/redirect.ts", num(2, 1), on=True) + FILE("auth/redirect.test.ts", num(2, 2)) + HUNK(st="margin:8px 0")
    return phone("Side panel", "Fix login redirect", body, back="Thread", head_acts="")

def PH_SIDEBAR():
    rows = "".join('<div class="thr" style="height:44px">%s<span class="nm">%s</span><span class="m">%s</span></div>' % (ic("chat"), n, m)
                   for n, m in [("Fix login redirect", "Working · 42s"), ("Project icon picker", "1d"), ("Usage cost filters", "1d"), ("Settings scoped rows", "2d")])
    body = '<div class="t3" style="padding:0 4px 4px;font-size:12px">orbyn-engineering</div>' + rows
    return phone("Threads", "3 projects", body, back="Close")

add("layout-phone", "Phone layout (under 600 px)",
    "Below 600 px in the web app, and on a phone, the layout is one column: a full-width thread with bottom navigation (Threads, Pull requests, Settings). The side panel and the sidebar are not docked or overlaid; each is a full-screen sheet with a back link, so Diff, Files, Browser, Activity and Side chat each take the whole screen. These are the same phone frames used elsewhere on this page.",
    '<div class="phonepair">' + PH_THREAD() + PH_PANEL() + PH_SIDEBAR() + "</div>")

ids = [s[0] for s in T]
assert len(ids) == len(set(ids)), "duplicate ids"
_src_ids = set(re.findall(r'<section id="([^"]*)"', open(ROOT + "/pub/orbyn-engineer-designs.src.html").read()))
assert not (set(ids) & _src_ids), set(ids) & _src_ids
body = '<p class="group-h">Window sizes</p>' + "".join(section(*s) for s in T)
toc = "".join('<a href="#%s">%s</a>' % (s[0], s[1]) for s in T)
json.dump({"body": body, "toc": toc, "count": len(ids), "css": CSS, "ids": ids}, open(ROOT + "/out/eng_layouts.json", "w"))
print("ok", len(ids))
for s in T:
    print(s[0], "|", s[1])
