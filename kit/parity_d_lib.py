"""Helpers for Part D of the unfinished-rows designs (Engineer Designs): command blocks (W1), secret redaction (W4), code editor tab (W5),
Changes hunk actions (W6), batched review feedback (W7) and execution profiles (W8). Used by fix_parity_part_d.py.
All colours are tokens. Every class added here starts with pd-. Do not use the bare class l (it styles diff lines)."""
import re
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parity_b_lib import (Base, svg, balanced, pick, strip, phd, panel, left_bar, project_tree, files_rows, frame,  # noqa: E402,F401
                          menu, ph_variant, ex, chip, btn, banner, thread, you, say, steps, step, section_of, PLANNED)
from shell2_frames import body_changes  # noqa: E402,F401
from shell2_lib import ch_header, file_list, fhead, ln, FILES  # noqa: E402,F401

PD_CSS = """
/* Part D: command blocks, redaction, editor, hunk actions, profiles */
.ptab{position:relative}
.ptab .pd-tdot{position:absolute;top:4px;right:5px;width:7px;height:7px;border-radius:50%;background:var(--t1);box-shadow:0 0 0 2px var(--main)}
.ptab.on .pd-tdot{box-shadow:0 0 0 2px var(--sel)}
.pd-blks{flex:1;min-height:0;overflow:hidden;display:flex;flex-direction:column;gap:8px;padding:8px 10px;position:relative}
.pd-blk{border:1px solid var(--line);border-radius:10px;background:var(--main);overflow:hidden;flex:none;position:relative}
.pd-blk.pd-fail{box-shadow:inset 2px 0 var(--red)}
.pd-blk.pd-on{box-shadow:0 0 0 1.5px var(--t1)}
.pd-blk.pd-dim{opacity:.55}
.pd-bh{display:flex;align-items:center;gap:8px;height:30px;padding:0 4px 0 10px;background:var(--raise);min-width:0}
.pd-bh .pd-mk{display:inline-grid;place-items:center;width:14px;flex:none;color:var(--t3)}
.pd-bh .pd-mk.er{color:var(--red)}
.pd-cmd{font:12px var(--mono);color:var(--t1);flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.pd-meta{font:11px var(--mono);color:var(--t3);white-space:nowrap;flex:none}
.pd-meta.er{color:var(--red)}
.pd-bacts{display:flex;gap:0;flex:none}
.pd-bacts .icb{width:24px;height:24px;border-radius:7px}
.pd-bacts .icb.on{background:var(--sel);color:var(--t1)}
.pd-out{font:11.5px/1.65 var(--mono);color:var(--t2);padding:6px 12px;white-space:pre;overflow:hidden}
.pd-out .ok{color:var(--t1)}
.pd-out .er{color:var(--red)}
.pd-out .pd-m{background:var(--sel);box-shadow:inset 0 0 0 1px var(--line2);border-radius:3px;color:var(--t1)}
.pd-out .pd-m.cur{background:var(--t1);color:var(--main);box-shadow:none}
.pd-bf{display:flex;align-items:center;gap:6px;padding:6px 8px;border-top:1px solid var(--line);flex-wrap:wrap}
.pd-bf .t3{font-size:12px}
.pd-more{display:flex;align-items:center;gap:8px;padding:6px 12px;border-top:1px solid var(--line);color:var(--t3);font-size:12px;background:var(--raise)}
.pd-fade{position:relative}
.pd-fade::after{content:"";position:absolute;left:0;right:0;bottom:0;height:22px;background:linear-gradient(transparent,var(--main));pointer-events:none}
.pd-prompt{display:flex;align-items:center;gap:8px;padding:8px 14px;border-top:1px solid var(--line);font:12px var(--mono);color:var(--t2);flex:none;min-height:36px}
.pd-prompt .p{color:var(--t3)}
.pd-prompt.dis{color:var(--t3)}
.pd-caret{display:inline-block;width:1.5px;height:14px;background:var(--t1);vertical-align:-3px;margin-left:1px}
.pd-bar2{display:flex;align-items:center;gap:8px;padding:6px 12px;border-bottom:1px solid var(--line);font-size:12px;color:var(--t3);flex:none;background:var(--main)}
.pd-bar2 .pd-in{display:flex;align-items:center;gap:6px;height:26px;border:1px solid var(--line2);border-radius:8px;padding:0 8px;flex:1;min-width:0;color:var(--t1);background:var(--main)}
.pd-bar2 .pd-in.ph{color:var(--t3)}
.pd-full{flex:1;min-height:0;background:var(--raise);margin:8px 10px;border-radius:10px;padding:8px 12px;font:11.5px/1.6 var(--mono);color:var(--t2);overflow:hidden;white-space:pre}
.pd-full .pd-t{color:var(--t3)}
.pd-empty{flex:1;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:6px;text-align:center;color:var(--t3);font-size:12.5px;padding:16px}
.pd-empty b{font-weight:600;color:var(--t1);font-size:13.5px}
.pd-mask{display:inline-block;background:var(--sel);color:var(--t2);border-radius:4px;padding:0 5px;letter-spacing:1px;box-shadow:inset 0 0 0 1px var(--line)}
.pd-mask.rev{letter-spacing:0;background:var(--raise);color:var(--t1);box-shadow:none;border:1px dashed var(--t3);padding:0 4px}
.pd-rb{display:flex;align-items:center;gap:8px;padding:6px 10px;border-top:1px solid var(--line);font-size:12px;color:var(--t2);background:var(--raise);flex-wrap:wrap}
.pd-rb .end{margin-left:auto;display:flex;gap:6px}
.pd-chip{display:inline-flex;align-items:center;gap:6px;height:26px;padding:0 6px 0 9px;border-radius:8px;background:var(--raise);color:var(--t2);font-size:12px;max-width:100%}
.pd-chip b{font-weight:400;color:var(--t1);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.pd-chip .pd-x{display:inline-grid;place-items:center;width:18px;height:18px;border-radius:5px;color:var(--t3)}
.pd-chips{display:flex;gap:6px;flex-wrap:wrap}
.pd-tip{position:absolute;background:var(--main);border-radius:10px;padding:8px 10px;font-size:12px;line-height:1.45;color:var(--t2);box-shadow:0 10px 30px rgba(0,0,0,.14),0 0 0 1px var(--line2);z-index:5;max-width:260px}
.app[data-th="dark"] .pd-tip,.app[data-th="dim"] .pd-tip{box-shadow:0 10px 30px rgba(0,0,0,.6),0 0 0 1px var(--line2)}
.pd-ed{display:flex;flex-direction:column;min-height:0;flex:1;margin:0 -6px;position:relative}
.pd-code{flex:1;min-height:0;overflow:hidden;padding:4px 0}
.pd-l{display:grid;grid-template-columns:44px minmax(0,1fr);font:11.5px/19px var(--mono);color:var(--t2);position:relative;padding-right:10px;white-space:pre}
.pd-l>i{font-style:normal;text-align:right;padding-right:10px;color:var(--t3);user-select:none}
.pd-l>code{font:inherit;color:inherit;overflow:hidden;text-overflow:ellipsis}
.pd-l.pd-cur{background:var(--raise)}
.pd-l.pd-cur>i{color:var(--t1)}
.pd-l.pd-chg{box-shadow:inset 2px 0 var(--t2)}
.pd-l.pd-sel{background:var(--sel)}
.pd-l.pd-hov>i{background:var(--btn);color:var(--btnt);border-radius:5px;width:16px;height:16px;line-height:15px;text-align:center;margin:1.5px 6px 0 auto;padding:0;font-family:var(--sans);font-size:13px}
.pd-l.pd-dot>i::after{content:"";display:inline-block;width:6px;height:6px;border-radius:50%;background:var(--t2);margin-left:4px;vertical-align:1px}
.pd-l.pd-ghost{opacity:.55}
.pd-k{color:color-mix(in srgb,var(--c3) 72%,var(--t1))}
.pd-s{color:color-mix(in srgb,var(--c2) 70%,var(--t1))}
.pd-f{color:color-mix(in srgb,var(--c1) 72%,var(--t1))}
.pd-n{color:color-mix(in srgb,var(--c4) 72%,var(--t1))}
.pd-c{color:var(--t3)}
.pd-m{background:var(--sel);box-shadow:inset 0 0 0 1px var(--line2);border-radius:3px;color:var(--t1)}
.pd-m.cur{background:var(--t1);color:var(--main);box-shadow:none}
.pd-es{display:flex;align-items:center;gap:12px;height:26px;padding:0 12px;border-top:1px solid var(--line);font-size:11.5px;color:var(--t3);flex:none;background:var(--main)}
.pd-es .end{margin-left:auto;display:flex;gap:8px;align-items:center}
.pd-find{display:flex;align-items:center;gap:6px;padding:6px 10px;border-bottom:1px solid var(--line);flex:none;background:var(--main)}
.pd-find .pd-in{display:flex;align-items:center;gap:6px;height:26px;border:1px solid var(--line2);border-radius:8px;padding:0 8px;flex:1;min-width:0;color:var(--t1)}
.pd-find .pd-cnt{font-size:11.5px;color:var(--t3);white-space:nowrap}
.pd-skel{display:flex;flex-direction:column;gap:9px;padding:12px 14px;flex:1}
.pd-skel i{display:block;height:9px;border-radius:5px;background:var(--sel)}
.pd-note{margin:8px 12px;padding:10px 12px;border-radius:10px;background:var(--raise);font-size:12.5px;color:var(--t2);display:flex;flex-direction:column;gap:8px}
.pd-note b{font-weight:500;color:var(--t1)}
.pd-note .row{display:flex;gap:6px;flex-wrap:wrap}
.pd-hh{display:flex;align-items:center;gap:8px;min-height:26px}
.pd-hh .pd-ha{margin-left:auto;display:flex;gap:4px;font-family:var(--sans)}
.pd-hb{display:inline-flex;align-items:center;gap:5px;height:22px;padding:0 8px;border-radius:7px;background:var(--main);box-shadow:0 0 0 1px var(--line2);color:var(--t2);font:12px var(--sans)}
.pd-hb.ic1{padding:0;width:24px;justify-content:center}
.pd-ledit{display:grid;grid-template-columns:44px 14px minmax(0,1fr);font:11.5px/19px var(--mono);color:var(--t1);background:var(--main);box-shadow:inset 0 0 0 1.5px var(--t1);border-radius:3px;margin:1px 6px 1px 0;position:relative}
.pd-ledit>i{font-style:normal;text-align:right;padding-right:8px;color:var(--t3)}
.pd-ledit>b{font-weight:400;color:var(--t3)}
.pd-sbar{margin:4px 12px 6px 12px;display:flex;gap:4px;padding:4px;border-radius:10px;background:var(--main);box-shadow:0 6px 18px rgba(0,0,0,.14),0 0 0 1px var(--line2);width:max-content;max-width:calc(100% - 24px);flex-wrap:wrap}
.app[data-th="dark"] .pd-sbar,.app[data-th="dim"] .pd-sbar{box-shadow:0 6px 18px rgba(0,0,0,.6),0 0 0 1px var(--line2)}
.pd-sbar span{display:inline-flex;align-items:center;gap:6px;height:26px;padding:0 9px;border-radius:7px;font:12px var(--sans);color:var(--t2)}
.pd-sbar span.on{background:var(--btn);color:var(--btnt)}
.pd-pen{position:absolute;right:6px;top:-1px}
.pd-ebar{margin:2px 12px 6px 56px;display:flex;align-items:center;gap:8px;font:12px var(--sans);color:var(--t3);flex-wrap:wrap}
.pd-ebar .end{margin-left:auto;display:flex;gap:6px}
.pd-list{display:flex;flex-direction:column;gap:6px}
.pd-li{display:grid;grid-template-columns:minmax(0,1fr);gap:2px;padding:8px 10px;border-radius:8px;background:var(--raise);font-size:12.5px}
.pd-li .mono{font-size:11.5px;color:var(--t2)}
.pd-pre{font:11.5px/1.6 var(--mono);background:var(--raise);border-radius:10px;padding:8px 12px;color:var(--t2);white-space:pre-wrap;display:flex;flex-direction:column}
.pd-pre b{font-weight:400;color:var(--t1)}
.pd-fld{display:flex;flex-direction:column;gap:4px}
.pd-fld>span:first-child{font-size:12px;color:var(--t3)}
.pd-fld>small{font-size:12px;color:var(--t3)}
.pd-fld .pd-err{color:var(--red)}
.pd-fld .tin.pd-bad{box-shadow:inset 0 0 0 1px var(--red);border-color:var(--red)}
.pd-grid2{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:10px 14px}
.pd-trow{display:grid;align-items:center;gap:12px;min-height:46px;border-top:1px solid var(--line);padding:6px 4px}
.pd-trow.h{min-height:26px;color:var(--t3);font-size:11.5px;border-top:0;padding:0 4px}
.pd-trow b{font-weight:400;color:var(--t1)}
.pd-trow small{display:block;color:var(--t3);font-size:12px}
.pd-trow:last-child{border-bottom:1px solid var(--line)}
.pd-seg3{display:inline-flex;background:var(--raise);border-radius:9px;padding:2px;gap:2px}
.pd-seg3 span{height:24px;padding:0 10px;border-radius:7px;display:inline-flex;align-items:center;font-size:12px;color:var(--t3);white-space:nowrap}
.pd-seg3 span.on{background:var(--main);color:var(--t1);box-shadow:0 0 0 1px var(--line)}
.pd-pick{display:flex;align-items:center;gap:8px;min-height:34px;padding:6px 9px;border-radius:8px;color:var(--t2)}
.pd-pick.on{background:var(--sel);color:var(--t1)}
.pd-pick small{display:block;color:var(--t3);font-size:11.5px;line-height:1.35}
.pd-pick .pd-pt{flex:1;min-width:0}
.pd-pick .pd-pt b{font-weight:500;color:var(--t1)}
.pd-lockrow{display:flex;align-items:center;gap:6px;color:var(--t3);font-size:12px}
.pd-ex{font:11.5px var(--mono);color:var(--t3)}
"""


def ic(i, cls='ic sm'):
    return svg(i, cls)


# ------------------------------------------------------------------ syntax colour
_TOK = re.compile(r'(//.*$)|("(?:[^"\\]|\\.)*")|\b(import|export|function|return|const|from|type|if|else|let)\b|\b(\d+)\b|\b([a-zA-Z_]\w*)(?=\()')


def esc(t):
    return t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def hl(text):
    out, pos = '', 0
    for m in _TOK.finditer(text):
        out += esc(text[pos:m.start()])
        c, st, kw, num, fn = m.groups()
        if c:
            out += '<span class="pd-c">%s</span>' % esc(c)
        elif st:
            out += '<span class="pd-s">%s</span>' % esc(st).replace('"', '&quot;')
        elif kw:
            out += '<span class="pd-k">%s</span>' % kw
        elif num:
            out += '<span class="pd-n">%s</span>' % num
        else:
            out += '<span class="pd-f">%s</span>' % fn
        pos = m.end()
    return out + esc(text[pos:])


CODE = [
    'import { inside } from "./paths"',
    '',
    'export function after(req) {',
    '  const next = req.query.next',
    '  return inside(next) ? next : "/"',
    '}',
    '',
    '// Paths inside the app are allowed.',
    'export function inside(path) {',
    '  return path.startsWith("/") && !path.startsWith("//")',
    '}',
    '',
    'export function target(req) {',
    '  const dest = after(req)',
    '  return dest === "/home" ? "/" : dest',
    '}',
    '',
    'export const LIMIT = 25',
    'export const LABEL = "Home"',
]
START = 12  # the first line shown is number 12 (the file is longer; the frames show the part around the change)


def code_lines(lines=None, cur=None, chg=(), sel=(), hov=None, dot=(), marks=None, after=None, start=START, upto=None, mark_html=None):
    """lines: list of raw code lines. marks: dict line-number -> replacement html for the code cell. after: dict line-number -> html inserted after."""
    lines = CODE if lines is None else lines
    out = ''
    for k, raw in enumerate(lines):
        n = start + k
        if upto and n > upto:
            break
        cls = 'pd-l'
        if n == cur:
            cls += ' pd-cur'
        if n in chg:
            cls += ' pd-chg'
        if n in sel:
            cls += ' pd-sel'
        if n == hov:
            cls += ' pd-hov'
        if n in dot:
            cls += ' pd-dot'
        gut = '<i aria-label="Comment on line %d">+</i>' % n if n == hov else '<i>%d</i>' % n
        code = marks[n] if marks and n in marks else hl(raw)
        out += '<div class="%s">%s<code>%s</code></div>' % (cls, gut, code)
        if after and n in after:
            out += after[n]
    return '<div class="pd-code">%s</div>' % out


def caret():
    return '<span class="pd-caret"></span>'


def status(left='Ln 16, Col 28', mid='TypeScript · UTF-8 · LF · 2 spaces', right='Saved', right_icon=None):
    r = '<span class="end">%s%s</span>' % (ic(right_icon, 'ic xs') if right_icon else '', right)
    return '<div class="pd-es"><span>%s</span><span>%s</span>%s</div>' % (left, mid, r)


def mono(t):
    return '<span class="mono" style="font-size:11.5px">%s</span>' % t


def icb(icon, label, on=False):
    return '<span class="icb%s" role="button" aria-label="%s" title="%s">%s</span>' % (' on' if on else '', label, label, ic(icon))
