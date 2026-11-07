"""Helpers for the Settings 'every option' frames: same shell as the s-general frame, a new right pane."""
import re

S = "/private/tmp/claude-501/-Users-anhdang-Documents-Github-orbyn-engineering/7f8989a2-8032-45bc-a45a-f3338b757961/scratchpad"
SRC = open(S + "/pub/orbyn-engineer-designs.src.html").read()
_TPL = re.search(r'<section id="s-general">.*?</section>', SRC, re.S).group(0)
_HEAD = _TPL[:_TPL.index('<div class="r">')]
TAIL_MAIN = "</div></div></div></div>"            # pad, r, split, ecol
TAIL_END = "</main></div></div></div></section>"   # main, ebody, app, stage

NAVS = ["General", "Appearance", "Chat", "Diffs & pull requests", "Keybindings", "Providers", "Threads",
        "Scheduled tasks", "Projects", "Source control", "Worktrees", "Maintenance", "Labs", "About", "Archive"]

def I(n, sm=True):
    return '<svg class="ic' + (' sm' if sm else '') + '"><use href="#i-' + n + '"/></svg>'

def sel(t, w=None):
    st = ' style="min-width:' + str(w) + 'px;justify-content:space-between"' if w else ''
    return '<span class="sel"' + st + '>' + t + I("down") + '</span>'

def tg(on=False, dis=False):
    return '<span class="tgl' + (' on' if on else '') + '"' + (' style="opacity:.45"' if dis else '') + '></span>'

def seg(opts, on):
    return '<span class="segx">' + ''.join('<span' + (' class="on"' if i == on else '') + '>' + o + '</span>' for i, o in enumerate(opts)) + '</span>'

def row(lab, sub="", ctl="", style=""):
    s = '<small>' + sub + '</small>' if sub else ''
    st = ' style="' + style + '"' if style else ''
    return '<div class="srow"' + st + '><div class="lab2"><b>' + lab + '</b>' + s + '</div>' + ctl + '</div>'

def grp(t):
    return '<div class="grp" style="padding:18px 0 4px">' + t + '</div>'

def scope(t="Applies to this computer"):
    return '<div class="scope">' + I("info") + t + '</div>'

def scopebar(project="orbyn-engineering", device="This Mac", opened=None):
    """Applying settings for [project] on [device]: the scope of a project-scoped Settings page."""
    def one(t, key):
        menu = ""
        if opened == key:
            items = ["orbyn-engineering", "orbyn-planner", "orbyn-engine"] if key == "p" else ["This Mac", "Work laptop"]
            menu = '<div class="menu" style="position:absolute;left:0;top:32px;min-width:190px;box-shadow:0 0 0 1px var(--line2),0 12px 32px rgba(0,0,0,.14);background:var(--main);border-radius:12px;padding:6px;z-index:6">' + "".join('<div class="nav' + (' on' if x == t else '') + '" style="height:32px;justify-content:space-between">' + x + (I("check") if x == t else "") + '</div>' for x in items) + '</div>'
        return '<span style="position:relative;display:inline-block">' + sel(t) + menu + '</span>'
    return '<div class="scopebar" style="position:relative;z-index:5">Applying settings for ' + one(project, "p") + ' on ' + one(device, "d") + '</div>'

def inh(kind="project"):
    """Small layers icon: where a value comes from. kind: project, device or default."""
    tip = {"project": "Set for this project", "device": "From this device", "default": "Default"}[kind]
    return '<span class="inh" title="' + tip + '" aria-label="' + tip + '">' + I("layers") + '</span>'

def wi(kind, ctl):
    return '<span style="display:inline-flex;align-items:center;gap:10px">' + inh(kind) + ctl + '</span>'

def pill(t, k=""):
    return '<span class="pillx ' + k + '">' + t + '</span>'

def ghost(t, icon=None, style="", sm=False):
    st = ' style="' + style + '"' if style else ''
    return '<span class="ghost' + (' sm' if sm else '') + '"' + st + '>' + (I(icon) if icon else '') + t + '</span>'

def btn(t, icon=None, dis=False):
    return '<span class="btn"' + (' style="opacity:.45"' if dis else '') + '>' + (I(icon) if icon else '') + t + '</span>'

def danger(t):
    return '<span class="danger">' + t + '</span>'

def redlink(t):
    return '<span style="color:var(--red)">' + t + '</span>'

def banner(t, icon="info", kind="", end=""):
    e = '<div class="end">' + end + '</div>' if end else ''
    return '<div class="banner ' + kind + '" style="margin:10px 0">' + I(icon) + '<div>' + t + '</div>' + e + '</div>'

def num(v, unit="", err=False):
    st = ' style="border-color:var(--red)"' if err else ''
    return '<span class="numin"><span class="box"' + st + '>' + v + '</span>' + ('<span class="t3">' + unit + '</span>' if unit else '') + '</span>'

def tin(v, w=240, mono=False, ph=False, err=False, icon=None):
    cls = 'tin' + (' mono' if mono else '') + (' ph' if ph else '')
    st = 'width:' + str(w) + 'px' + (';border-color:var(--red)' if err else '')
    return '<span class="' + cls + '" style="' + st + '">' + (I(icon) if icon else '') + v + '</span>'

def tx(v, w=420, h=84):
    return '<div class="tx" style="width:' + str(w) + 'px;height:' + str(h) + 'px">' + v + '</div>'

def kc(*keys):
    return ' '.join('<span class="kc">' + k + '</span>' for k in keys)

def sw(c):
    return '<span class="swc" style="background:' + c + '"></span>'

def tr(cols, cells, h=False):
    return '<div class="tr' + (' h' if h else '') + '" style="grid-template-columns:' + cols + '">' + ''.join('<span>' + c + '</span>' for c in cells) + '</div>'

def skel(*w):
    return ''.join('<span class="skel" style="width:' + str(x) + '%;display:block;margin:10px 0"></span>' for x in w)

def navfix(active):
    h = _HEAD.replace('<div class="nav on" style="height:28px">General</div>', '<div class="nav" style="height:28px">General</div>')
    a = '<div class="nav" style="height:28px">' + active + '</div>'
    assert a in h, active
    return h.replace(a, '<div class="nav on" style="height:28px">' + active + '</div>')

def frame(id, title, desc, active, h3, pad, scope_line=None, back=None, acts="", scrim=None, gap=0):
    ph = '<div class="ph">'
    if back:
        ph += '<span class="t3" style="font-size:12.5px;display:inline-flex;align-items:center;gap:4px">' + I("left") + back + '</span>'
    ph += '<h3 style="font-size:18px">' + h3 + '</h3>'
    if acts:
        ph += '<div class="acts">' + acts + '</div>'
    ph += '</div>'
    sc = scope(scope_line) if scope_line else ''
    body = navfix(active) + '<div class="r">' + ph + '<div class="pad" style="gap:' + str(gap) + 'px">' + sc + pad + '</div>' + TAIL_MAIN
    if scrim:
        body += '<div class="scrim">' + scrim + '</div>'
    body += TAIL_END
    return '<section id="' + id + '"><h2>' + title + '</h2><p>' + desc + '</p><div class="stage">' + body.split('<div class="stage">', 1)[1]

def dlg(w, h4, body, acts, sub=None):
    p = '<p>' + sub + '</p>' if sub else ''
    return '<div class="dlg" style="width:' + str(w) + 'px"><h4>' + h4 + '</h4>' + p + body + '<div class="acts">' + acts + '</div></div>'

def panes(items, cols=2, h=300):
    """items: list of (label, html). Small frames for the states of one pane."""
    out = ''
    for lab, html in items:
        out += ('<div class="app" style="width:auto;height:' + str(h) + 'px;grid-template-rows:minmax(0,1fr)"><main class="emain flat"><div class="ecol">'
                '<div class="ph" style="padding:14px 20px 4px"><span class="t3" style="font-size:12px">' + lab + '</span></div>'
                '<div class="pad" style="padding:0 20px 14px;gap:0">' + html + '</div></div></main></div>')
    return ('<div class="stage"><div style="display:grid;grid-template-columns:repeat(' + str(cols) + ',minmax(400px,1fr));gap:14px;width:100%">' + out + '</div></div>')

def states_section(id, title, desc, items, cols=2, h=300):
    return '<section id="' + id + '"><h2>' + title + '</h2><p>' + desc + '</p>' + panes(items, cols, h) + '</section>'

CSS = """
.scopebar{display:flex;align-items:center;gap:8px;font-size:12.5px;color:var(--t2);padding:2px 0 12px;flex-wrap:wrap}
.inh{display:inline-flex;align-items:center;color:var(--t3);flex:none}.inh .ic{width:14px;height:14px}
.tipx{display:inline-flex;align-items:center;height:24px;padding:0 9px;border-radius:7px;background:var(--t1);color:var(--main);font-size:12px;white-space:nowrap}
.numin{display:inline-flex;align-items:center;gap:8px;font-size:12.5px}
.numin .box{min-width:56px;height:28px;border:1px solid var(--line2);border-radius:8px;display:inline-flex;align-items:center;padding:0 10px;color:var(--t1);background:var(--main);font-variant-numeric:tabular-nums}
.tin{height:28px;border:1px solid var(--line2);border-radius:8px;padding:0 10px;display:inline-flex;align-items:center;gap:6px;color:var(--t1);background:var(--main);font-size:12.5px;overflow:hidden;white-space:nowrap}
.tin.mono{font-family:var(--mono);font-size:11.5px;color:var(--t2)}.tin.ph{color:var(--t4)}
.tx{border:1px solid var(--line2);border-radius:10px;padding:8px 10px;color:var(--t1);background:var(--main);font-size:12.5px;line-height:1.5;overflow:hidden}
.swc{display:inline-block;width:18px;height:18px;border-radius:5px;box-shadow:inset 0 0 0 1px var(--line2);flex:none}
.tokg{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:0 28px}
.tokg .tkn{display:flex;align-items:center;gap:10px;min-height:38px;border-top:1px solid var(--line)}
.tokg .tkn b{font-weight:400;color:var(--t1);flex:1;min-width:0}.tokg .tkn .mono{font-size:11.5px;color:var(--t2)}
.sgrid2{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px 24px}
"""


DETAIL_ROWS = ["Branch", "Changes", "Pull requests", "Automations", "Local servers", "Limits", "Usage", "Scripts", "Open in editor"]
DETAIL_DEFAULT = [r for r in DETAIL_ROWS if r != "Usage"]

def rows_menu(on=None, style="", width=220):
    """The checkable Rows menu. Same menu from the Settings button and from a right-click on the details card. Stays open on toggle."""
    on = DETAIL_DEFAULT if on is None else on
    items = "".join('<div class="nav' + (' on' if r in on else '') + '" role="menuitemcheckbox" aria-checked="' + ('true' if r in on else 'false') + '" style="height:32px;justify-content:space-between">' + r + (I("check") if r in on else '') + '</div>' for r in DETAIL_ROWS)
    return '<div class="menu" role="menu" aria-label="Rows" style="width:' + str(width) + 'px;box-shadow:0 0 0 1px var(--line2),0 12px 32px rgba(0,0,0,.14);background:var(--main);border-radius:12px;padding:6px;z-index:5;' + style + '">' + items + '</div>'
