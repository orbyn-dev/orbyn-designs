# RETIRED (2026-11-15): do not run or import this file to rebuild artifacts/crew-motion.html.
# What happened: PR #270 fixed 22 Crew Motion demos directly in the published HTML with kit/fix_crew_motion_pass.py, and
# the Engineer head that kit/crew_motion.py reads has moved on, so a rebuild from these sources would lose those fixes.
# artifacts/crew-motion.html is now the source of truth. Edit the HTML, using an idempotent fix script in kit/ that
# replaces exact strings in the published file (see kit/fix_crew_motion_pass.py and kit/fix_crew_motion_cleanup.py).
# The helper files (crew_motion_lib.py, crew_motion_d1..d4.py, crew_motion_demos.py, crew_motion*.css and *.js) are kept
# only as history of how the first version was written; crew_motion.py is the only one that writes the page.
"""Helpers for the Crew Motion page: spec, demo pair, seq steps, cross-fade stacks, windows."""
import json, html as _html
e = _html.escape

# ------------------------------------------------------------------ spec + demo helpers
EASE = {"out": "cubic-bezier(.2,.8,.2,1)", "io": "cubic-bezier(.4,0,.2,1)"}
DUR = {"fast": "fast 150ms", "base": "base 200ms", "page": "page 240ms", "slow": "slow 300ms", "stag": "stagger 60ms", "wait": "wait 400ms", "hover": "hover 500ms"}
OUTD = {"fast": 105, "base": 140, "page": 170, "slow": 210}


def dur(s):
    return ", ".join(DUR.get(p, p) for p in s.split("+"))


def spec(trigger, moves, d, ease="out", rm="", extra=""):
    ez = EASE.get(ease, ease) if "+" not in ease else EASE[ease.split("+")[0]] + ", exit " + EASE[ease.split("+")[1]]
    rm = rm or "movement becomes a short fade or nothing; the end state is the same"
    return ('<dl class="cmspec"><dt>Trigger</dt><dd>' + trigger + '</dd><dt>What moves</dt><dd>' + moves + '</dd>'
            '<dt>Duration</dt><dd>' + dur(d) + '</dd><dt>Easing</dt><dd>' + ez + '</dd><dt>Reduced motion</dt><dd>' + rm + '</dd>'
            + ('<dt>Notes</dt><dd>' + extra + '</dd>' if extra else "") + '</dl>')


def demo(d, frame, sp, seq=None, label="", rm=False, total=None):
    sq = ""
    if seq is not None:
        sq = ' data-seq="' + e(json.dumps(seq, separators=(",", ":")), quote=True) + '"'
    cls = "mdemo rmd" if rm else "mdemo"
    lab = '<div class="mlabel">' + label + "</div>" if label else ""
    return ('<div class="' + cls + '" data-d="' + d + '"' + sq + ">" + lab + frame +
            '<div class="mbar"><button type="button" class="mrep">Replay</button></div></div>')


def pair(d, frame, sp, seq, w=620):
    """Full motion beside the reduced-motion variant, then the spec."""
    a = demo(d, frame, sp, seq, label="Full motion")
    b = demo(d + "-rm", frame, sp, seq, label="Reduced motion", rm=True)
    return '<div class="cmpair">' + a + b + '</div><div class="cmspecbox">' + sp + '</div>'


# seq steps: [ms, op, selector, a, b]
def A(t, s, c): return [t, "a", s, c]
def R(t, s, c): return [t, "r", s, c]
def T(t, s, c): return [t, "t", s, c]
def X(t, s, x): return [t, "x", s, x]
def H(t, s, x): return [t, "h", s, x]
def V(t, s, n, v): return [t, "v", s, n, v]
def AP(t, s, x): return [t, "ap", s, x]
def CM(t, s, op, arg=None): return [t, "cm", s, op, arg]


def flat(*parts):
    out = []
    for p in parts:
        if p and isinstance(p[0], list):
            out.extend(p)
        else:
            out.append(p)
    return out


def sw(t, key, i):
    """Cross-fade a .cmx stack: show item i."""
    return [R(t, "." + key + ">span", "on"), A(t, "." + key + ">span[data-s=\"%d\"]" % i, "on")]


def xf(key, *items, cls=""):
    return ('<span class="cmx %s %s">' % (key, cls) + "".join('<span class="%s" data-s="%d">%s</span>' % ("on" if i == 0 else "", i, h) for i, h in enumerate(items)) + "</span>")


# ------------------------------------------------------------------ markup helpers
def ico(n, cls="ic sm"):
    return '<svg class="%s" aria-hidden="true"><use href="#i-%s"/></svg>' % (cls, n)


def pill(kind, label, spin=False, icon=None):
    lead = '<i class="spin" aria-label="Working"></i>' if spin else (ico(icon) if icon else '<i class="sd"></i>')
    return '<span class="st %s">%s%s</span>' % (kind, lead, label)


LIGHTS = '<div class="lights"><i></i><i></i><i></i></div>'
TBI = lambda n, dim=False: '<span class="tbi%s">%s</span>' % (" dim" if dim else "", ico(n, "ic"))


def win(body, h=320, w=640, cls="", title=None, acts="", bar_full=False):
    """A desktop window with the unified title row. Without a sidebar: lights only, content below 44px.
    With title/acts it uses the single-bar thread header (toggle, back, forward, title, actions)."""
    if title is not None:
        tb = ('<div class="tb">' + LIGHTS + TBI("sidebar") + TBI("left") + TBI("right", True) +
              '<span class="ttl"><b>%s</b></span></div><div class="tbr">%s</div>' % (title, acts))
        c = "app uni no-side wtr cmw cmbar " + cls
    else:
        tb = '<div class="tb">' + LIGHTS + "</div>"
        c = "app uni no-side wtr cmw " + cls
    return ('<div class="%s" style="width:100%%;max-width:%dpx;height:%dpx">%s<div class="body" style="grid-template-columns:minmax(0,1fr)">'
            '<main class="sheet flat"><div class="cmc">%s</div></main></div></div>' % (c, w, h, tb, body))


def winside(side_html, body, h=330, w=640, side_w=188, cls=""):
    tb = '<div class="tb">' + LIGHTS + TBI("sidebar") + TBI("left") + TBI("right", True) + "</div>"
    return ('<div class="app uni has-side cmw %s" style="width:100%%;max-width:%dpx;height:%dpx">%s'
            '<div class="ebody" style="grid-template-columns:%dpx minmax(0,1fr)"><aside class="side">%s</aside>'
            '<main class="emain" style="grid-template-columns:minmax(0,1fr)"><div class="cmc">%s</div></main></div></div>' % (cls, w, h, tb, side_w, side_html, body))


