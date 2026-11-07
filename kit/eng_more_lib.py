"""Helpers for eng_more.py: copies the Engineer page's own markup patterns."""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *

ROOT = "/private/tmp/claude-501/-Users-anhdang-Documents-Github-orbyn-engineering/7f8989a2-8032-45bc-a45a-f3338b757961/scratchpad"
PUB = open(ROOT + "/pub/orbyn-engineer-designs.html").read()
EXISTING_IDS = set(re.findall(r'<section id="([^"]*)"', PUB))
# Sidebar copied verbatim from the shell-console section (includes the Tools group).
SIDE = re.search(r'<aside class="side">.*?</aside>', PUB, re.S).group(0)
assert "Security audit" in SIDE and "Inspect" in SIDE

SP = '<i class="spin" aria-label="Working"></i>'
CARET = '<span style="display:inline-block;width:7px;height:14px;background:var(--t2);vertical-align:-2px;margin-left:2px"></span>'
EXTRA = """
.side .nav.tool{height:26px;font-size:12.5px}
.side .nav.tool .ic{width:14px;height:14px}
.ebody{grid-template-rows:minmax(0,1fr)}
.side{min-height:0}
.side .nav:not(.tool){height:28px}
.panel .ptabs{padding-left:10px;padding-right:10px}
.panel .ptab{padding:0 7px}
.xhl{background:var(--sel);color:var(--t1);border-radius:3px}
.xhl.cur{box-shadow:0 0 0 1px var(--t2)}
.xtrack{position:absolute;right:6px;top:8px;bottom:8px;width:4px;border-radius:2px;background:var(--raise)}
.xtrack i{position:absolute;left:0;right:0;border-radius:2px;background:var(--line2)}
.xbar{height:3px;border-radius:2px;background:var(--raise);overflow:hidden;display:block}
.xbar i{display:block;height:100%;background:var(--t2)}
.xbar.blue i{background:var(--blue-solid)}
.xwave{display:inline-flex;align-items:center;gap:3px;height:24px}
.xwave i{width:3px;border-radius:2px;background:var(--t2);display:block}
"""


def B(n, label, on=False, st="", sm=True):
    s = (' style="%s"' % st) if st else ""
    return '<span class="icb%s" role="button" aria-label="%s"%s>%s</span>' % (" on" if on else "", label, s, ic(n, sm))


def G(label, icon=None, kind="ghost", st=""):
    return ghost(label, icon, st, kind)


def BT(label, icon=None, kind="btn", st=""):
    return btn(label, icon, kind, st)


def num(a=None, r=None):
    o = ""
    if a is not None:
        o += "+%s" % a
    if r is not None:
        o += ' <span class="r">−%s</span>' % r
    return '<span class="num">%s</span>' % o


def PICKS(model="Opus 5.5"):
    return ('<span class="pick">' + model + ic("down") + '</span><span class="pick">' + ic("sparkle") + 'High</span>'
            '<span class="pick">' + ic("shield") + 'Supervised</span>')


def COMP(hint="Ask anything, @ to add files, / for commands", txt=None, stop=False, top="", mid="", model="Opus 5.5",
         st="", clipon=False, sendlabel="Send message", dis=False):
    body = ('<span class="txt">%s</span>' % txt) if txt is not None else ('<span class="phd">%s</span>' % hint)
    if stop:
        send = '<span class="send" role="button" aria-label="Stop">%s</span>' % ic("stop", False)
    else:
        send = '<span class="send" role="button" aria-label="%s"%s>%s</span>' % (
            sendlabel, ' style="opacity:.35"' if dis else "", ic("up", False))
    sty = (' style="%s"' % st) if st else ""
    return '<div class="ecomp"%s>%s%s<div class="r">%s%s%s%s</div></div>' % (
        sty, top, body, B("clip", "Attach files", clipon, sm=False), PICKS(model), mid, send)


def HDR(status=None, acts="", title="Fix login redirect", branch="fix/login"):
    if status is None:
        status = SP + "Working · 42s"
    return ('<div class="ph"><h3>%s</h3><span class="sub"><span class="hm">%s%s</span><span class="status">%s</span></span>'
            '<div class="acts">%s</div></div>') % (title, ic("branch"), branch, status, acts)


def YOU(t):
    return '<div class="you">%s</div>' % t


def SAY(t):
    return '<div class="say">%s</div>' % t


def STEP(icon, t, extra="", st=""):
    s = (' style="%s"' % st) if st else ""
    return '<div class="step"%s>%s%s%s</div>' % (s, ic(icon) if icon else "", t, extra)


def STEPS(*a):
    return '<div class="steps">%s</div>' % "".join(a)


def TL(*a, gap=None):
    return '<div class="tl"><div class="col"%s>%s</div></div>' % ((' style="gap:%spx"' % gap) if gap else "", "".join(a))


Q1 = "Find out why login sends people back to /home instead of the page they were on."
BASE_STEPS = STEPS(STEP("eye", "Read 4 files"),
                   STEP("edit", 'Edited <span class="t2">auth/redirect.ts</span>', num(2, 1)))


def DIV(t, st=""):
    return ('<div style="display:flex;align-items:center;gap:10px;color:var(--t4);font-size:12px;%s">'
            '<span style="flex:1;height:1px;background:var(--line)"></span>%s<span style="flex:1;height:1px;background:var(--line)"></span></div>') % (st, t)


def COL(inner, st=""):
    return '<div class="ecol"%s>%s</div>' % ((' style="%s"' % st) if st else "", inner)


TABS = ["Diff", "Files", "Browser", "Activity", "PRs", "Side chat"]


def PANEL(on, body, end=None, st="", tabs=None, pre=""):
    tabs = tabs or TABS
    t = ""
    for x in tabs:
        lab, extra, sty = (list(x) + ["", ""])[:3] if isinstance(x, tuple) else (x, "", "")
        t += '<span class="ptab%s"%s>%s%s</span>' % (" on" if lab == on else "", (' style="%s"' % sty) if sty else "", lab, extra)
    if end is None:
        end = B("max", "Maximise panel") + B("x", "Close side panel")
    sty = (' style="%s"' % st) if st else ""
    return ('<aside class="panel"%s>%s<div class="ptabs">%s<span class="end" style="margin-left:auto;display:flex">%s</span></div>'
            '<div class="pbody">%s</div></aside>') % (sty, pre, t, end, body)


def HACTS(panel_open, term_open=False):
    """Thread header group: Terminal toggles the bottom drawer; Show side panel is pressed while the panel is open."""
    return B("term", "Terminal", term_open) + B("panel", "Show side panel", panel_open)


def PB(inner, st=""):
    return '<div style="display:flex;flex-direction:column;padding-top:6px;min-height:0;%s">%s</div>' % (st, inner)


def APP(ecol, panel="", over="", cols=None, crumb="Fix login redirect"):
    c = (' style="grid-template-columns:%s"' % cols) if cols else ""
    return ('<div class="app"><div class="tb"><div class="lights"><i></i><i></i><i></i></div><b>Orbyn</b><span>%s</span>'
            '<span style="margin-left:auto;display:flex;align-items:center;gap:8px"></span></div>'
            '<div class="ebody" style="grid-template-columns:224px minmax(0,1fr)">%s<main class="emain"%s>%s%s%s</main></div></div>'
            ) % (crumb, SIDE, c, ecol, panel, over)


def THREAD(extra_tl="", comp=None, hdr=None, between=""):
    """A standard thread column: header, short history, optional extras, composer."""
    return COL((hdr or HDR()) + TL(YOU(Q1), BASE_STEPS, extra_tl) + between + (comp if comp is not None else COMP()))


def WITH_PANEL(on, body, over="", **kw):
    """Standard thread plus a side panel."""
    return APP(THREAD(), PANEL(on, body, **kw), over)


def FILE(name, n=None, on=False, icon="diff", right=None, st=""):
    s = (' style="%s"' % st) if st else ""
    r = right if right is not None else (n or "")
    return '<div class="file%s"%s>%s<span class="nm">%s</span>%s</div>' % (" on" if on else "", s, ic(icon), name, r)


H0 = [("", 14, "", "export function after(req) {"), ("del", 15, "−", '  return "/home"'),
      ("add", 15, "+", "  const next = req.query.next"), ("add", 16, "+", '  return inside(next) ? next : "/"'),
      ("", 17, "", "}")]


def HUNK(rows=H0, head="@@ after(req) @@", st=""):
    o = '<div class="hunk"%s><div class="hh">%s</div>' % ((' style="%s"' % st) if st else "", head)
    for r in rows:
        if r[0] == "raw":
            o += r[1]
            continue
        k, n, s, t = r
        o += '<div%s><span>%s</span><span>%s</span>%s</div>' % ((' class="%s"' % k) if k else "", n, s, e(t))
    return o + "</div>"


def PEMPTY(title, text, action="", icon=None, extra=""):
    i = ('<span style="color:var(--t3)">%s</span>' % ic(icon, False)) if icon else ""
    return ('<div style="flex:1;display:flex;flex-direction:column;align-items:flex-start;justify-content:center;gap:8px;padding:0 20px 48px">'
            '%s<b style="font-weight:500;font-size:15px;color:var(--t1)">%s</b><span class="t3">%s</span>%s%s</div>') % (i, title, text, action, extra)


def SK(*w, pad="12px 14px"):
    return '<div style="display:flex;flex-direction:column;gap:10px;padding:%s">%s</div>' % (
        pad, "".join('<span class="skel" style="width:%s"></span>' % x for x in w))


def MENU(items, pos="right:12px;top:52px", w=240):
    o = '<div class="menu" style="%s;width:%spx">' % (pos, w)
    for it in items:
        if it == "-":
            o += '<div class="msep"></div>'
        elif isinstance(it, str):
            o += '<div class="mh2">%s</div>' % it
        else:
            lab, icon, k, kind = (list(it) + [None, None, ""])[:4]
            o += '<div class="mi%s">%s%s%s</div>' % (
                " " + kind if kind else "", ic(icon) if icon else "", lab, ('<span class="k">%s</span>' % k) if k else "")
    return o + "</div>"


def BANNER(icon, t, acts="", kind=""):
    return '<div class="banner %s">%s<span>%s</span><span style="margin-left:auto;display:flex;gap:6px">%s</span></div>' % (kind, ic(icon), t, acts)


def XCARD(inner, st="", row=True):
    if row:
        return '<div class="card" style="flex-direction:row;align-items:center;gap:12px;%s">%s</div>' % (st, inner)
    return '<div class="card" style="%s">%s</div>' % (st, inner)


def ACTROW(icon, kind, text, t, color=None, st=""):
    c = (' style="color:var(--%s)"' % color) if color else ""
    return ('<div class="file" style="height:32px;%s">%s<span style="width:46px" class="t3">%s</span><span class="nm mono" style="font-size:11.5px">%s</span>'
            '<span class="num"%s>%s</span></div>') % (st, ic(icon), kind, text, c, t)


def SEG(*labels, on=0):
    return '<span class="segx">%s</span>' % "".join('<span class="%s">%s</span>' % ("on" if i == on else "", l) for i, l in enumerate(labels))


def SRCH(txt, ph="Search", right="", icon="search", st=""):
    c = ('<span class="mono" style="color:var(--t1)">%s</span>' % txt) if txt else ('<span class="t4">%s</span>' % ph)
    return ('<div class="field" style="height:30px;border-radius:9px;gap:8px;%s">%s%s<span style="margin-left:auto;display:flex;align-items:center;gap:4px;color:var(--t3);font-size:11.5px">%s</span></div>'
            ) % (st, ic(icon), c, right)


# ---------- terminal ----------
def DRAWER(tabs, term, dock="", h=230, extra_head="", st=""):
    return ('<div class="drawer" style="height:%spx;%s"><div class="ptabs" style="border-bottom:1px solid var(--line)">%s<span class="end">%s</span></div>%s%s</div>'
            ) % (h, st, tabs, extra_head or (B("down", "Collapse terminal") + B("x", "Close terminal")), term, dock)


def TT(label, icon="term", on=False, spin=False, red=False, extra=""):
    lead = SP if spin else (('<span style="color:var(--red)">%s</span>' % ic("x")) if red else ic(icon))
    return '<span class="ptab%s">%s%s%s</span>' % (" on" if on else "", lead, label, extra)


PROMPT = '<span class="p">~/orbyn-engineering (fix/login) $</span>'
CUR = '<span style="background:var(--t2);color:var(--main)"> </span>'


def PHONE(inner, title=None, sub=None):
    t = ""
    if title:
        t += '<div class="ttl" style="font-size:19px">%s</div>' % title
    if sub:
        t += '<div class="sub">%s</div>' % sub
    return '<div class="phone app"><div class="top"><span>9:41</span><span>●●●</span></div>%s%s</div>' % (t, inner)
