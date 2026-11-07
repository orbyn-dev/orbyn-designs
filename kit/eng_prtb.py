"""Builds out/eng_prtb.json and out/eng_prtb.html: the Pull requests page toolbar, every state."""
import json
import eng_prs as E
from eng_more_lib import *

CSS = E.CSS + """
.tbx{display:flex;align-items:center;gap:10px;padding:4px 28px 10px}
.tbx .tbp{display:flex;gap:6px}
.tbx .tbr{margin-left:auto;display:flex;align-items:center;gap:6px;min-width:0}
.tbx.narrow{flex-wrap:wrap}
.tbx.narrow .tbs{order:3;flex:1 0 100%;display:flex;align-items:center;gap:10px}
.tbx.narrow .tbs .fld{flex:1}
.fld.sr{width:210px;flex:none}
.fld.sr .inp{height:28px;border-radius:9px;padding:0 6px 0 9px;gap:6px;font-size:12.5px}
.fld.sr .inp kbd{margin-left:auto;font-family:var(--mono);font-size:10.5px;color:var(--t3);padding-right:3px}
.fld.sr .inp .v{flex:1;min-width:0}
.fld .inp .ph{padding:0;display:inline;flex:1;white-space:nowrap;overflow:hidden}
.tok{display:inline-flex;align-items:center;gap:2px;height:20px;padding:0 2px 0 7px;border-radius:6px;background:var(--raise);color:var(--t1);font-size:11.5px;flex:none}
.tok .icb,.fchip .icb{width:16px;height:16px;border-radius:5px}
.tok .icb svg,.fchip .icb svg{width:10px;height:10px}
.caret{display:inline-block;width:1.5px;height:14px;background:var(--t1);margin-left:1px;vertical-align:-3px}
.sel.on{box-shadow:inset 0 0 0 1px var(--line2);background:var(--main)}
.sel .t4,.tbr .upd{color:var(--t3);font-size:11.5px;white-space:nowrap}
.dots{display:inline-flex}
.dots i{width:8px;height:8px;border-radius:50%;margin-right:-3px;box-shadow:0 0 0 1.5px var(--raise)}
.chiprow{display:flex;gap:6px;padding:0 28px 10px;align-items:center;flex-wrap:wrap}
.fchip{display:inline-flex;align-items:center;gap:4px;height:24px;padding:0 4px 0 9px;border-radius:999px;background:var(--raise);color:var(--t2);font-size:11.5px;white-space:nowrap}
.cbx{width:15px;height:15px;border-radius:5px;border:1.5px solid var(--line2);flex:none;display:inline-grid;place-items:center;color:var(--main)}
.cbx.on{background:var(--t1);border-color:var(--t1)}
.cbx svg{width:10px;height:10px}
.mcols{display:grid;grid-template-columns:1fr 1fr;gap:0 10px}
.mcols .mc{display:flex;flex-direction:column;gap:1px;min-width:0}
.mfoot{display:flex;align-items:center;gap:8px;border-top:1px solid var(--line);margin:4px 2px 0;padding:6px 4px 2px}
.msub{padding:2px 9px 4px;display:flex;flex-direction:column;gap:6px}
.msub .fld .inp{height:28px;border-radius:8px;font-size:12px}
.phone .bsheet{position:absolute;left:0;right:0;bottom:0;background:var(--main);border-radius:20px 20px 0 0;box-shadow:0 -10px 30px rgba(0,0,0,.16);display:flex;flex-direction:column;z-index:5}
.phone .bsheet .grab{width:36px;height:4px;border-radius:2px;background:var(--line2);align-self:center}
.phone .scr{position:absolute;inset:0;background:rgba(0,0,0,.16);z-index:4}
.phone .mi{height:38px}
.av2{width:20px;height:20px;border-radius:50%;display:inline-grid;place-items:center;font-size:9px;font-weight:500;color:#fff;box-shadow:0 0 0 2px var(--main);flex:none}
.avs{display:inline-flex;align-items:center}
.avs .av2+.av2{margin-left:-6px}
.av2.team{border-radius:5px;background:var(--raise);color:var(--t2);box-shadow:0 0 0 2px var(--main),inset 0 0 0 1px var(--line2)}
.av2.team svg{width:12px;height:12px}
.tip{position:absolute;z-index:7;background:var(--t1);color:var(--main);font-size:11.5px;line-height:1.45;padding:6px 9px;border-radius:7px;width:max-content;max-width:230px;white-space:normal;pointer-events:none;font-weight:400}
.tcell{position:relative;min-width:0}
.rv .tr>span{min-width:0}
.tbp{flex:none;white-space:nowrap}
.tbp .pill{white-space:nowrap;flex:none}
.cs{width:14px;height:14px;display:inline-grid;place-items:center;flex:none;color:var(--t1)}
.cs svg{width:14px;height:14px}
.hsw{position:relative;flex:none}
.hs{display:flex;gap:6px;padding:0 16px 8px;overflow-x:auto;scrollbar-width:none}
.hs::-webkit-scrollbar{display:none}
.hs>*{flex:none;white-space:nowrap}
.hsw::after{content:"";position:absolute;right:0;top:0;bottom:8px;width:32px;pointer-events:none;background:linear-gradient(90deg,transparent,var(--bg))}
.prs{display:flex;align-items:center;gap:8px;height:30px;padding:0 9px;border-radius:8px;color:var(--t3);white-space:nowrap;font-size:12.5px}
.prs.kf{background:var(--raise);box-shadow:inset 0 0 0 1.5px var(--t2)}
.prs .pn{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis}
.prs .hd{color:var(--t3);font-size:11.5px}
.prs b{font-weight:500;color:var(--t1)}
.av{width:20px;height:20px;border-radius:50%;background:var(--line2);color:var(--t1);font-size:9.5px;display:grid;place-items:center;flex:none}
.phone .bsheet{height:650px;padding:8px 0 0;gap:0}
.phone .bsheet .sh{display:flex;align-items:center;padding:8px 16px 10px;border-bottom:1px solid var(--line)}
.phone .bsheet .sbody{flex:1;min-height:0;overflow:hidden;position:relative;padding:0 16px}
.phone .bsheet .sin{margin-top:-210px}
.phone .bsheet .sfoot{display:flex;gap:8px;align-items:center;padding:10px 16px 28px;border-top:1px solid var(--line);background:var(--main)}
.phone .bsheet .mh2{padding-left:0}
.phone .bsheet .xtrack{right:4px}
"""
S = []


def add(id, title, desc, stage):
    S.append(("pr-tb-" + id, title, desc, stage))


def X(label):
    return '<span class="icb" role="button" aria-label="%s">%s</span>' % (label, ic("x"))


def CB(on, label, k=""):
    return '<div class="mi"><span class="cbx%s">%s</span>%s%s</div>' % (" on" if on else "", ic("check2") if on else "", label, ('<span class="k">%s</span>' % k) if k else "")


def SEARCH(txt=None, tok=None, focus=False, ph="Search, or label:bug", w=None, st=""):
    inner = ic("search")
    if tok:
        inner += '<span class="tok">%s<span class="icb" role="button" aria-label="Remove %s">%s</span></span>' % (tok, tok, ic("x"))
    if txt:
        inner += '<span class="v">%s</span>%s' % (txt, '<span class="caret"></span>' if focus else "")
    elif focus:
        inner += '<span class="caret"></span><span class="ph">%s</span>' % ph
    elif not tok:
        inner += '<span class="ph">%s</span>' % ph
    if txt or tok:
        inner += '<span class="icb" role="button" aria-label="Clear search" style="margin-left:auto;width:20px;height:20px">%s</span>' % ic("x")
    elif not focus:
        inner += "<kbd>/</kbd>"
    return '<div class="fld sr%s"%s><div class="inp">%s</div></div>' % (" focus" if focus else "", (' style="%s"' % (st)) if st else "", inner)


PROJ = {"all": '<span class="dots"><i style="background:#3b82f6"></i><i style="background:#16a34a"></i><i style="background:#a855f7"></i></span>&nbsp;&nbsp;All projects'}


def PROJSEL(on=False, proj=None):
    lead = PROJ["all"] if not proj else '<span class="sw" style="background:%s;width:9px;height:9px;border-radius:50%%"></span>&nbsp;%s' % (proj[1], proj[0])
    return '<span class="sel%s">%s%s</span>' % (" on" if on else "", lead, ic("down"))


def FILT(n=0, on=False):
    return '<span class="sel%s">%s%s%s</span>' % (" on" if on or n else "", ic("sliders"), "Filters" + (" · %d" % n if n else ""), "")


def SORT(on=False, label="Updated"):
    return '<span class="sel%s">Sort: %s%s</span>' % (" on" if on else "", label, ic("down"))


def REFR(spin=False, upd=True, word="Refreshing"):
    if spin:
        b = '<span class="icb" role="button" aria-label="Refresh" aria-busy="true"><i class="spin" style="border-top-color:var(--blue)"></i></span>'
        t = '<span class="upd">%s</span>' % word + ''
    else:
        b = B("refresh", "Refresh")
        t = '<span class="upd">Updated 2 min ago</span>'
    return (t if upd else "") + b


def PILLS(open_n=4, drafts_n=1, on=0):
    labs = ["Open · %s" % open_n, "Drafts · %s" % drafts_n, "Merged", "Closed"]
    return '<div class="tbp">%s</div>' % "".join('<span class="pill%s">%s</span>' % (" on" if i == on else "", l) for i, l in enumerate(labs))


def TB(search="", filt=0, spin=False, narrow=False, open_n=4, drafts_n=1, mon=None, proj=None, **kw):
    s = SEARCH(**kw)
    ctrl = PROJSEL(mon == "proj", proj) + FILT(filt, mon == "filt") + SORT(mon == "sort") + (B("refresh", "Refresh") if False else "")
    if narrow:
        return '<div class="tbx narrow">%s<div class="tbr">%s</div><div class="tbs">%s</div></div>' % (PILLS(open_n, drafts_n), ctrl, s.replace("fld sr", "fld"))
    return '<div class="tbx">%s<div class="tbr">%s%s</div></div>' % (PILLS(open_n, drafts_n), s, ctrl)


def CHIPS(items=("Review: needs my review", "Checks: failing")):
    return '<div class="chiprow">%s%s</div>' % ("".join('<span class="fchip">%s<span class="icb" role="button" aria-label="Remove filter %s">%s</span></span>' % (t, t, ic("x")) for t in items), G("Clear all", None, "ghost sm"))


E_ROWS = [E.ROW(E.T142, E.M142, E.CK("run", " · 2 of 4"), E.RV("wait"), "4m"), E.R139, E.R3, E.R57]
F_ROW = [E.ROW(E.T142, "#142 · fix/login · orbyn-engineering · riley", E.CK("fail", " · e2e (macOS)"), E.RV("you"), "4m")]


def PAGE(tb, rows=None, chips="", over="", body=None, width=None, spin=False, word="Refreshing"):
    w = E.WIN(E.PH("Pull requests", "", REFR(spin, True, word)) + tb + chips + (body if body is not None else E.TABLE(rows if rows is not None else E_ROWS)), over=over)
    return w.replace('<div class="app">', '<div class="app" style="width:%spx">' % width, 1) if width else w


# --- menus ---
def AV(n):
    return '<span class="av">%s</span>' % "".join(w[0] for w in n.split()[:2]).upper()


def HL(t, q):
    i = t.lower().find(q.lower())
    if i < 0 or not q:
        return t
    return "%s<b>%s</b>%s" % (t[:i], t[i:i + len(q)], t[i + len(q):])


def PERSON(name, handle, q, kf=False):
    return '<div class="prs%s" role="option"%s>%s<span class="pn">%s</span><span class="hd">@%s</span></div>' % (
        " kf" if kf else "", ' aria-selected="true"' if kf else "", AV(name), HL(name, q), HL(handle, q))


PEOPLE = [("Riley Chen", "riley"), ("Marilyn Ortiz", "marilyn"), ("Daril Nasser", "daril"), ("Sheril Gomez", "sheril"), ("Cyril Moreau", "cyril")]


def FMENU(mode="default"):
    left = ('<div class="mc"><div class="mh2">State</div>' + CB(True, "Open") + CB(False, "Closed") + CB(False, "Merged") +
            '<div class="mh2">Draft</div><div class="msub">' + SEG("Include", "Exclude", "Only", on=0) + "</div>" +
            '<div class="mh2">Review</div>' + CB(True, "Needs my review") + CB(False, "Approved") + CB(False, "Changes requested") +
            '<div class="mh2">Checks</div>' + CB(False, "Passing") + CB(True, "Failing") + CB(False, "Running") + "</div>")
    if mode == "default":
        auth = field(None, "", "Search people", icon="search")
        extra = ""
        labels = CB(False, "bug", "3") + CB(False, "auth", "2") + CB(False, "docs", "1") + CB(False, "flaky-test", "1") + CB(False, "ui", "4")
    else:
        auth = '<div class="fld focus"><div class="inp">' + ic("search") + '<span class="v">ril</span><span class="caret"></span></div></div>'
        if mode == "results":
            extra = '<div role="listbox" aria-label="Authors matching ril">' + "".join(PERSON(n, h, "ril", i == 1) for i, (n, h) in enumerate(PEOPLE)) + "</div>"
        else:
            extra = '<div class="t3" style="padding:4px 9px;font-size:12px">No one matches “ril”</div>'
        extra += ('<div style="padding:4px 9px"><span class="fchip">Sam Reyes<span class="icb" role="button" aria-label="Remove author Sam Reyes">%s</span></span></div>' % ic("x"))
        labels = CB(False, "bug", "3") + CB(False, "auth", "2")
    right = ('<div class="mc"><div class="mh2">Author</div><div class="msub">' + SEG("Me", "Anyone", on=1) + auth + "</div>" + extra +
             '<div class="mh2">Label</div><div class="msub">' + field(None, "", "Search labels", icon="search") + "</div>" + labels + "</div>")
    return ('<div class="menu" style="right:154px;top:98px;width:470px"><div class="mcols">%s%s</div><div class="mfoot">%s<span class="t3" style="margin-left:auto;font-size:12px">2 active</span></div></div>'
            ) % (left, right, G("Clear all", None, "ghost sm"))


def MI(label, on=False, dot=None, k=""):
    d = ('<span class="sw" style="%s;width:9px;height:9px;border-radius:50%%;flex:none"></span>' % dot) if dot else ""
    return '<div class="mi" role="menuitemradio" aria-checked="%s"><span class="cs">%s</span>%s%s%s</div>' % (
        "true" if on else "false", ic("check2") if on else "", d, label, ('<span class="k">%s</span>' % k) if k else "")


def SMENU():
    return ('<div class="menu" style="right:28px;top:98px;width:200px"><div class="mh2">Sort by</div>' + MI("Updated", True) + MI("Created") + MI("Most comments") + MI("Oldest") +
            '<div class="msep"></div><div class="mh2">Direction</div><div class="msub">' + SEG("Newest first", "Oldest first", on=0) + "</div></div>")


def PMENU():
    return ('<div class="menu" style="right:141px;top:98px;width:240px"><div class="mh2">Project</div>' +
            MI("All projects", True, "background:transparent;box-shadow:inset 0 0 0 1.5px var(--line2)", "4") +
            MI("orbyn-engineering", False, "background:#3b82f6", "2") + MI("orbyn-planner", False, "background:#16a34a", "1") + MI("orbyn-engine", False, "background:#a855f7", "1") + "</div>")


add("default", "Toolbar: default", "Pills on the left. Search, project, Filters, Sort and Refresh on the right, with the last refresh said quietly.", PAGE(TB()))
add("search", "Toolbar: search focused", "One field, one border. A typed label:bug becomes a removable token inside it. Clear shows once there is text, and Escape clears.",
    PAGE(TB(txt="login", tok="label:bug", focus=True), rows=F_ROW[:0] or [E.ROW(E.T142, E.M142, E.CK("run", " · 2 of 4"), E.RV("wait"), "4m")]))
add("filters", "Toolbar: Filters menu open", "Groups for state, draft, review, checks, author and label. The button carries the count of what is on.",
    PAGE(TB(filt=2, mon="filt"), rows=F_ROW, chips=CHIPS(), over=FMENU()))
add("chips", "Toolbar: active filter chips", "Every active filter is a removable chip under the toolbar, with Clear all.", PAGE(TB(filt=2), rows=F_ROW, chips=CHIPS()))
add("sort", "Toolbar: Sort menu open", "Four sort options and a direction: the target set. The current sort is named on the button.", PAGE(TB(mon="sort"), over=SMENU()))
add("project", "Toolbar: Project menu open", "A project colour dot for each project, and how many pull requests each has.", PAGE(TB(mon="proj"), over=PMENU()))
add("refreshing", "Toolbar: refreshing", "A blue spinner replaces the icon. The rows stay put and the text quietly says Refreshing.", PAGE(TB(spin=True), spin=True))
def SKTABLE(n=6):
    g = E.GRID
    sk = lambda w: '<span class="skel" style="width:%s;border-radius:6px"></span>' % w
    rows = "".join('<div class="tr" style="grid-template-columns:%s"><span><span class="skel" style="width:18px;height:18px;border-radius:6px"></span></span>'
                   '<span style="display:flex;flex-direction:column;gap:8px">%s%s</span><span>%s</span><span>%s</span><span>%s</span></div>'
                   % (g, sk("55%"), sk("30%"), sk("60px"), sk("72px"), sk("32px")) for _ in range(n))
    return ('<div class="pad" style="padding-top:0"><div class="tbl"><div class="tr h" style="grid-template-columns:%s"><span></span><span>Pull request</span>'
            '<span>Checks</span><span>Review</span><span>Updated</span></div>%s</div></div>') % (g, rows)


add("loading", "Toolbar: loading", "Before the list loads: counts show \u201c\u2026\u201d, never 0. Nothing shows under the header for the first 400ms; then six static skeleton rows. Rows cross-fade in over 200ms when the data arrives.",
    PAGE(TB(open_n="\u2026", drafts_n="\u2026"), body=SKTABLE(), spin=True, word="Loading"))

add("empty", "Toolbar: no results", "A project is selected and the chips explain why nothing shows. Clear filters is the one way out.",
    PAGE(TB(filt=2, txt=None, tok="label:bug", open_n=0, drafts_n=0, proj=("orbyn-engineering", "#3b82f6")), chips=CHIPS(("Review: needs my review", "Checks: failing")),
         body=E.CENTER("search", "No pull requests", "No pull requests in orbyn-engineering match these filters.", BT("Clear filters", "x"))))
add("author", "Toolbar: Author search", "Typing in Author lists matches with the matched text in ink. One row has keyboard focus. A chosen author sits below as a removable chip.",
    PAGE(TB(filt=3, mon="filt"), rows=F_ROW, chips=CHIPS(("Review: needs my review", "Checks: failing", "Author: Sam Reyes")), over=FMENU("results")))
add("author-none", "Toolbar: Author, no match", "When nothing matches, one quiet line says so. The chosen author stays as a chip.",
    PAGE(TB(filt=3, mon="filt"), rows=F_ROW, chips=CHIPS(("Review: needs my review", "Checks: failing", "Author: Sam Reyes")), over=FMENU("none")))
E.GRID = "24px minmax(0,1fr) 120px 130px 50px"
add("narrow", "Toolbar: narrow window", "At about 900px the search moves to its own row. Everything else keeps its place.",
    PAGE(TB(narrow=True, filt=2, tok=None, txt="label:bug", focus=False), rows=F_ROW, chips=CHIPS(), width=900))

# phone
def HS(*items):
    return '<div class="hsw"><div class="hs">%s</div></div>' % "".join(items)


PROW = lambda t, m, st: '<div class="prow"><b style="font-weight:500">%s</b><span class="t3" style="font-size:12px">%s</span>%s</div>' % (t, m, st)
PPILLS = HS('<span class="pill on">Open · 4</span>', '<span class="pill">Drafts · 1</span>', '<span class="pill">Merged</span>', '<span class="pill">Closed</span>')
PCTRL = HS(PROJSEL(), FILT(2), SORT())
PCHIPS = HS(*['<span class="fchip">%s<span class="icb" role="button" aria-label="Remove filter %s">%s</span></span>' % (t, t, ic("x")) for t in ("Review: needs my review", "Checks: failing")], G("Clear all", None, "ghost sm"))
PSEARCH = '<div style="padding:0 16px 8px;display:flex;gap:6px;align-items:center"><div class="fld" style="flex:1"><div class="inp" style="height:36px;border-radius:10px">%s<span class="ph">Search, or label:bug</span></div></div>%s</div>' % (ic("search"), B("refresh", "Refresh"))
PLIST = '<div class="list">' + PROW(E.T142, "#142 · fix/login", E.CK("fail", " · e2e (macOS)")) + "</div>"
PBASE = PSEARCH + PPILLS + PCTRL + PCHIPS + PLIST
P1 = PHONE(PBASE, "Pull requests")
LBL = [("bug", "3"), ("auth", "2"), ("docs", "1"), ("flaky-test", "1"), ("ui", "4")]
SIN = ('<div class="sin"><div class="mh2">State</div>' + CB(True, "Open") + CB(False, "Closed") + CB(False, "Merged") +
       '<div class="mh2">Draft</div>' + SEG("Include", "Exclude", "Only", on=0) +
       '<div class="mh2">Review</div>' + CB(True, "Needs my review") + CB(False, "Approved") + CB(False, "Changes requested") +
       '<div class="mh2">Checks</div>' + CB(False, "Passing") + CB(True, "Failing") + CB(False, "Running") +
       '<div class="mh2">Author</div>' + SEG("Me", "Anyone", on=1) + '<div style="height:8px"></div>' + field(None, "", "Search people", icon="search") +
       '<div class="mh2">Label</div>' + field(None, "", "Search labels", icon="search") + "".join(CB(False, n, k) for n, k in LBL) + "</div>")
SHEET = ('<div class="scr"></div><div class="bsheet"><span class="grab"></span><div class="sh"><b style="font-weight:500;font-size:16px">Filters</b><span style="margin-left:auto;display:flex;gap:6px">%s</span></div>' % B("x", "Close filters") +
         '<div class="sbody">' + SIN + '<span class="xtrack" style="position:absolute"><i style="top:30%;height:34%"></i></span></div>' +
         '<div class="sfoot">' + G("Clear all", None, "ghost") + BT("Show 12 pull requests", None, "btn", "flex:1;justify-content:center") + "</div></div>")
P2 = PHONE(PBASE, "Pull requests")
assert P2.endswith("</div>")
P2 = P2[:-6] + SHEET + "</div>"
add("phone", "Toolbar: phone", "Search is a bar of its own. Pills, project, Filters, Sort and chips scroll sideways with a fade. Filters opens a sheet that scrolls, with a sticky footer.", '<div class="phonepair">' + P1 + P2 + "</div>")

# ---------- row variants ----------
RG = "24px minmax(0,1fr) 190px 96px 170px 56px 50px"


def AU(ini, color, team=False):
    if team:
        return '<span class="av2 team" title="Team">%s</span>' % ic("users", False)
    return '<span class="av2" style="background:%s">%s</span>' % (color, ini)


def RVW(team=False):
    a = (AU("", "", True) if team else AU("RC", "#3b82f6")) + AU("SR", "#16a34a")
    return '<span class="avs">%s</span><span class="t3" style="margin-left:6px;font-size:11.5px">+1</span>' % a


def CKX(kind):
    m = {"fail": E.CK("fail", " · e2e (macOS)"), "fail3": E.CK("fail", " · e2e (macOS) +2"), "run": E.CK("run", " · 2 of 4"), "pass": E.CK("pass"),
         "skip": '<span class="res">' + ic("check") + "Passing · 2 skipped</span>", "ran": '<span class="res ok">No checks ran</span>',
         "none": '<span class="t4">No checks</span>', "gl": '<span class="t4">\u2014</span>'}
    return m[kind]


def YR(kind):
    m = {"appr": '<span class="res" style="color:var(--green)">' + ic("check") + "You approved</span>", "chg": '<span class="res ok">You requested changes</span>',
         "com": '<span class="res ok">You commented</span>', "dis": '<span class="t4">Your review was dismissed</span>',
         "fin": '<span class="pillx amber">Finish your review</span>', "req": '<span class="pillx amber">Review requested</span>', "": "", "gl": '<span class="t4">\u2014</span>'}
    return m[kind]


def RROW(title, meta, ck, rv, yr, cm, up, tip_ck="", tip_rv="", tip_cm="", draft=False):
    n = ('<span class="t3" style="display:inline-flex;align-items:center;gap:4px">%s%s</span>' % (ic("chat"), cm)) if cm else ""
    if cm == "\u2014":
        n = '<span class="t4">\u2014</span>'
    return ('<div class="tr" style="grid-template-columns:%s"><span>%s</span><span style="display:block;overflow:hidden;white-space:nowrap;text-overflow:ellipsis"><b style="font-weight:500">%s</b><br>'
            '<span class="t3" style="font-size:12px">%s</span></span><span class="tcell">%s%s</span><span class="tcell">%s%s</span><span>%s</span><span class="tcell">%s%s</span>'
            '<span><span class="t3">%s</span></span></div>') % (RG, ic("pr"), title, meta, ck, tip_ck, rv, tip_rv, yr, n, tip_cm, up)


def TIP(t, pos="left:0;top:28px"):
    return '<div class="tip" role="tooltip" style="%s">%s</div>' % (pos, t)


rows = [
    RROW("Return to the page people came from", "#142 · fix/login · orbyn-engineering", CKX("fail"), RVW(), YR("appr"), "12", "4m",
         tip_cm=TIP("12 comments, including review comments", "right:-4px;top:30px")),
    RROW("Project icon picker", "#139 · feat/icon-picker · orbyn-engineering", CKX("fail3"), RVW(), YR("chg"), "3", "2h",
         tip_ck=TIP("<b style=\"font-weight:500\">Failing</b><br>e2e (macOS)<br>e2e (Linux)<br>docs build", "left:0;top:30px")),
    RROW("Usage cost filters", "#138 · feat/usage-filters · orbyn-engineering", CKX("run"), RVW(), YR("com"), "1", "5h"),
    RROW("Settings scoped rows", "#137 · fix/settings-rows · orbyn-engineering", CKX("pass"), RVW(), YR("dis"), "2", "1d"),
    RROW("Calendar feed token", "#3 · feat/calendar · orbyn-planner", CKX("skip"), RVW(True), YR("fin"), "5", "1d",
         tip_rv=TIP("Riley Chen, @orbyn-dev/web", "left:0;top:30px")),
    RROW("Rename workspace", "#131 · chore/rename · orbyn-engineering", CKX("ran"), RVW(), YR("req"), "", "2d"),
    RROW("Flaky E2E shard", "#136 · fix/e2e-shard · orbyn-planner", CKX("none"), RVW(), YR(""), "1", "3d"),
    RROW("Docs for the login flow", "#140 · docs/login-flow · orbyn-engineering", CKX("pass"), RVW(), YR(""), "\u2014", "3d",
         tip_cm=TIP("Comment counts are paused until GitHub's rate limit resets", "right:-4px;bottom:30px")),
    RROW("Footer links", "!57 · fix/footer · orbyn-engine · GitLab", CKX("gl"), '<span class="t4">\u2014</span>', YR("gl"), "4", "3d",
         tip_ck=TIP("GitLab doesn't provide check counts", "left:0;bottom:30px")),
]
RHEAD = ('<div class="tr h" style="grid-template-columns:%s"><span></span><span>Pull request</span><span>Checks</span><span>Reviewers</span><span>Your review</span>'
         '<span aria-label="Comments">%s</span><span>Updated</span></div>') % (RG, ic("chat"))
RTABLE = '<div class="pad rv" style="padding-top:0"><div class="tbl">%s%s</div></div>' % (RHEAD, "".join(rows))


def PI(label, avatar, on=False, k=""):
    return '<div class="mi"><span class="cbx%s">%s</span>%s%s%s</div>' % (" on" if on else "", ic("check2") if on else "", avatar, label, ('<span class="k">%s</span>' % k) if k else "")


RMENU = ('<div class="menu" role="group" aria-label="Review requested from" style="position:static;width:260px"><div class="mh2">Review requested from</div>' +
         PI("Me", AU("YO", "#111"), True) + '<div class="mh2">Teams</div>' + PI("@orbyn-dev/web", AU("", "", True), False, "team") +
         '<div class="mh2">People</div>' + PI("Riley Chen", AU("RC", "#3b82f6")) + PI("Sam Reyes", AU("SR", "#16a34a")) + PI("Marilyn Ortiz", AU("MO", "#a855f7")) + "</div>")
RWIN = E.WIN(E.PH("Pull requests", "", REFR()) + TB() + RTABLE)
S.append(("pr-row-variants", "Pull request rows, every data state",
          "Checks, reviewers, your review, comments (review comments included) and missing data, each as the row shows it. Tooltips are drawn open. Below, the Review requested from filter group.",
          RWIN + '<div style="margin-top:18px;display:flex;gap:18px;align-items:flex-start"><div class="app" style="width:300px;height:auto;display:block;padding:14px;border-radius:14px">' + RMENU + "</div></div>"))

# ---------- details pending / failed ----------
E.GRID = "24px minmax(0,1fr) 170px 150px 70px"
PG = "24px minmax(0,1fr) 72px 64px 84px 28px 50px"
SKB = lambda w, h=12, r=6: '<span class="skel" style="width:%spx;height:%spx;border-radius:%spx;display:block"></span>' % (w, h, r)
PDATA = [
    ("Return to the page people came from", "#142 · fix/login · orbyn-engineering", "4m", E.CK("fail"), "Approved", "12"),
    ("Project icon picker", "#139 · feat/icon-picker · orbyn-engineering", "2h", E.CK("run"), "Commented", "3"),
    ("Usage cost filters", "#138 · feat/usage-filters · orbyn-engineering", "5h", E.CK("pass"), '<span class="pillx amber">Requested</span>', "1"),
    ("Settings scoped rows", "#137 · fix/settings-rows · orbyn-engineering", "1d", E.CK("pass"), "Approved", "2"),
    ("Calendar feed token", "#3 · feat/calendar · orbyn-planner", "1d", E.CK("fail"), "Commented", "5"),
    ("Rename workspace", "#131 · chore/rename · orbyn-engineering", "2d", E.CK("pass"), '<span class="pillx amber">Requested</span>', "1"),
]


def PWRAP(w, inner, tip=""):
    return '<span class="tcell"><span style="display:flex;align-items:center;width:%spx;height:20px">%s</span>%s</span>' % (w, inner, tip)


def PEND_ROW(i, mode):
    t, m, up, ck, rv, cm = PDATA[i]
    tip = TIP("Couldn't load details", "left:0;top:30px") if (mode == "failed" and i == 0) else ""
    dash = '<span class="t4">\u2014</span>'
    if mode == "pending":
        c = (SKB(72), '<span style="display:flex;gap:4px"><span class="skel" style="width:20px;height:20px;border-radius:50%"></span><span class="skel" style="width:20px;height:20px;border-radius:50%"></span></span>', SKB(84), SKB(28))
    elif mode == "failed":
        c = (dash, dash, dash, dash)
    else:
        rvh = '<span class="avs"><span class="av2" style="background:#3b82f6;box-shadow:none">RC</span><span class="av2" style="background:#16a34a;box-shadow:none;margin-left:4px">SR</span></span>'
        c = (ck, rvh, '<span class="t2">%s</span>' % rv if "<" not in rv else rv, '<span class="t3" style="display:inline-flex;align-items:center;gap:2px"><svg class="ic" style="width:12px;height:12px" aria-hidden="true"><use href="#i-chat"/></svg>%s</span>' % cm)
    ws = (72, 44, 84, 28)
    cells = "".join(PWRAP(w, x, tip if j == 0 else "") for j, (w, x) in enumerate(zip(ws, c)))
    return ('<div class="tr" style="grid-template-columns:%s"><span>%s</span><span style="display:block;overflow:hidden;white-space:nowrap;text-overflow:ellipsis"><b style="font-weight:500">%s</b><br>'
            '<span class="t3" style="font-size:12px">%s</span></span>%s<span><span class="t3">%s</span></span></div>') % (PG, ic("pr"), t, m, cells, up)


PHEAD = ('<div class="tr h" style="grid-template-columns:%s"><span></span><span>Pull request</span><span>Checks</span><span>Reviewers</span><span>Your review</span>'
         '<span aria-label="Comments">%s</span><span>Updated</span></div>') % (PG, ic("chat"))


def PTABLE(mode):
    return '<div class="pad" style="padding-top:0"><div class="tbl">%s%s</div></div>' % (PHEAD, "".join(PEND_ROW(i, mode) for i in range(6)))


RETRY = '<span class="upd">Details unavailable \u00b7</span><span class="upd" role="button" aria-label="Retry loading details" style="color:var(--t2);text-decoration:underline">Retry</span>'


def PWIN(mode, acts=None):
    w = E.WIN(E.PH("Pull requests", "", acts if acts is not None else REFR()) + TB() + PTABLE(mode))
    return w


S.append(("pr-row-pending", "Rows: details pending", "Details arrive about a second after the list. For the first 400ms the cells are empty but keep their space; then static skeleton bars. Values cross-fade in over 150ms and nothing moves.",
          PWIN("pending") + '<p class="note" style="margin:16px 0 8px">The same rows with the values landed</p>' + PWIN("landed")))
S.append(("pr-row-pending-failed", "Rows: details failed", "The details request failed. The four cells show a muted dash, the list stays, and the header says so quietly with Retry.",
          PWIN("failed", RETRY + REFR())))

WCHIP = ('<div class="chiprow"><span class="fchip">Needs my review<span style="width:16px;height:16px;display:inline-grid;place-items:center"><i class="spin" aria-label="Waiting for details"></i></span></span></div>')
S.append(("pr-tb-filter-waiting", "Toolbar: filter waiting for details", "A filter that needs details never runs on missing data. For 400ms the old rows stay as they are; then the loading skeleton. The chip keeps its place and shows a spinner.",
          PAGE(TB(filt=1, open_n="\u2026", drafts_n="\u2026"), body=SKTABLE(), chips=WCHIP)))
FCHIP = ('<div class="chiprow"><span class="fchip" style="color:var(--t2)"><span style="display:inline-flex;color:var(--t3)">%s</span>Needs my review<span class="icb" role="button" aria-label="Remove filter Needs my review">%s</span></span></div>') % (ic("alert"), ic("x"))
FBAN = E.NOTE("alert", "Couldn\u2019t load details, so this filter can\u2019t apply yet.", G("Retry", "refresh", "ghost sm") + G("Remove filter", None, "ghost sm"))
S.append(("pr-tb-filter-failed", "Toolbar: filter, details failed", "The list shows every row, unfiltered. A neutral banner explains and offers Retry or Remove filter, because nothing has been lost. The chip stays.",
          PAGE(TB(filt=1), chips=FCHIP + FBAN)))
_new = [S.pop(-1) for _ in range(4)][::-1]
_i = [x[0] for x in S].index("pr-tb-loading") + 1
S[_i:_i] = _new

ids = [s[0] for s in S]
assert len(ids) == len(set(ids))
for s in S:
    assert "!" not in re.sub(r"!\d+", "", re.sub(r"<[^>]*>", "", s[3])), s[0]  # GitLab ids like !57 are allowed
groups = [("Pull requests toolbar", S)]
body = "".join('<p class="group-h">%s</p>' % g + "".join(section(*s) for s in ss) for g, ss in groups)
toc = "".join('<a href="#%s">%s</a>' % (s[0], s[1]) for g, ss in groups for s in ss)
json.dump({"body": body, "toc": toc, "count": len(ids), "css": CSS}, open(ROOT + "/out/eng_prtb.json", "w"))
open(ROOT + "/out/eng_prtb.html", "w", encoding="utf-8").write("<!doctype html><meta charset=\"utf-8\">" + page(
    "Pull requests toolbar", "Search, project, filters, sort and refresh for the Pull requests page.", groups, "Preview only. Sample data.", extra_css=CSS))
print("ok", len(ids), ids)
