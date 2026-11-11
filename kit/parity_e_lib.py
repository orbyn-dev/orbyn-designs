"""Helpers for Part E of the unfinished-rows designs (Engineer Designs): smart terminal input (W2), plain English in the terminal (W3),
workflows, prompts and env sets (W9) and CLI-agent attention (W10). Used by fix_parity_part_e.py.
All colours are tokens. Every class added here starts with pe-. Do not use the bare classes l, f, sw, sel, tx, th, wrap, fail for new styling."""
import re
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parity_d_lib import *  # noqa: F401,F403
from parity_d_term import (drawer, blks, block, dtabs, narrowize, composer_with, dlg, TL, OUT_STATUS, OUT_TEST,  # noqa: E402,F401
                           fail_footer, PROMPT)

PE_CSS = """
/* Part E: smart terminal input, plain English, workflows and env sets, CLI-agent attention */
.pe-in{position:relative;border-top:1px solid var(--line);flex:none;background:var(--main);display:flex;flex-direction:column}
.pe-ihead{display:flex;align-items:center;gap:8px;padding:6px 12px 0;font-size:12px;color:var(--t3);min-height:30px;min-width:0}
.pe-ihead .pe-r{margin-left:auto;display:flex;align-items:center;gap:6px;white-space:nowrap;min-width:0;overflow:hidden;text-overflow:ellipsis}
.pe-mode{display:inline-flex;background:var(--raise);border-radius:8px;padding:2px;gap:2px;flex:none}
.pe-mode span{height:22px;padding:0 9px;border-radius:6px;display:inline-flex;align-items:center;gap:5px;font-size:12px;color:var(--t3);white-space:nowrap}
.pe-mode span.on{background:var(--main);color:var(--t1);box-shadow:0 0 0 1px var(--line)}
.pe-mode span.lk{color:var(--t3);box-shadow:inset 0 0 0 1px var(--line2);background:transparent}
.pe-mode.ic1 span{padding:0 7px}
.pe-ibody{display:flex;gap:8px;padding:6px 14px 8px;font:12px/1.6 var(--mono);color:var(--t1);min-height:34px;align-items:flex-start;min-width:0}
.pe-ibody.pe-nl{font:13px/1.5 var(--sans);padding-top:7px}
.pe-pg{color:var(--t3);flex:none;white-space:pre}
.pe-pg svg{vertical-align:-3px}
.pe-lines{display:flex;flex-direction:column;flex:1;min-width:0}
.pe-line{display:flex;gap:6px;white-space:pre;overflow:hidden;min-width:0}
.pe-line .pe-cont{color:var(--t3);width:10px;flex:none}
.pe-lt{white-space:pre;overflow:hidden;min-width:0;text-overflow:ellipsis}
.pe-ghost{color:var(--t3)}
.pe-sl{background:var(--sel);border-radius:3px;box-shadow:inset 0 0 0 1px var(--line2)}
.pe-ifoot{display:flex;align-items:center;gap:6px 12px;padding:0 14px 7px;font-size:11.5px;color:var(--t3);flex-wrap:wrap;min-width:0}
.pe-ifoot .pe-sp{margin-left:auto}
.pe-key{display:inline-flex;align-items:center;gap:4px;white-space:nowrap}
.pe-key b{font:500 11px var(--mono);padding:0 5px;border-radius:5px;background:var(--raise);color:var(--t2);height:18px;display:inline-flex;align-items:center}
.pe-c{color:color-mix(in srgb,var(--c1) 72%,var(--t1))}
.pe-fl{color:color-mix(in srgb,var(--c3) 72%,var(--t1))}
.pe-st{color:color-mix(in srgb,var(--c2) 70%,var(--t1))}
.pe-vr{color:var(--t1);font-weight:600}
.pe-op{color:var(--t3)}
.pe-pop{position:absolute;left:12px;bottom:calc(100% + 6px);width:470px;max-width:calc(100% - 24px);background:var(--main);border-radius:12px;padding:5px;box-shadow:0 10px 30px rgba(0,0,0,.14),0 0 0 1px var(--line2);display:flex;flex-direction:column;gap:1px;z-index:5}
.app[data-th="dark"] .pe-pop,.app[data-th="dim"] .pe-pop{box-shadow:0 10px 30px rgba(0,0,0,.6),0 0 0 1px var(--line2)}
.pe-phead{display:flex;align-items:center;gap:8px;padding:4px 9px 6px;font-size:11.5px;color:var(--t3)}
.pe-phead .pe-r{margin-left:auto}
.pe-q{display:flex;align-items:center;gap:7px;margin:2px 2px 4px;height:28px;border-radius:8px;padding:0 9px;box-shadow:inset 0 0 0 1px var(--line2);font:12px var(--mono);color:var(--t1)}
.pe-opt{display:flex;align-items:center;gap:9px;min-height:28px;padding:3px 9px;border-radius:8px;color:var(--t2);font:12px var(--mono);min-width:0}
.pe-opt .pe-n{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.pe-opt.on{background:var(--sel);color:var(--t1)}
.pe-opt .pe-d{margin-left:auto;font:11.5px var(--sans);color:var(--t3);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:52%;flex:none}
.pe-opt .pe-ok{color:var(--t2);flex:none;display:inline-grid;place-items:center;width:14px}
.pe-opt .pe-bad{color:var(--red);flex:none;display:inline-grid;place-items:center;width:14px}
.pe-hit{font-weight:600;color:var(--t1)}
.pe-docs{padding:7px 10px 5px;border-top:1px solid var(--line);margin-top:4px;font-size:12px;color:var(--t2);line-height:1.45}
.pe-docs code{font:11.5px var(--mono);color:var(--t1)}
.pe-pfoot{display:flex;gap:6px 12px;padding:5px 9px 3px;font-size:11.5px;color:var(--t3);flex-wrap:wrap}
.pe-empty{padding:12px 10px;color:var(--t2);font-size:12.5px;display:flex;flex-direction:column;gap:3px}
.pe-empty small{color:var(--t3);font-size:12px}
.pe-skelrow{display:flex;align-items:center;gap:9px;height:28px;padding:0 9px}
.pe-skelrow i{display:block;height:9px;border-radius:5px;background:var(--sel)}
.pe-note{display:flex;align-items:center;gap:8px;padding:7px 14px;font-size:12px;color:var(--t2);border-top:1px solid var(--line);background:var(--raise);flex-wrap:wrap}
.pe-note .pe-r{margin-left:auto;display:flex;gap:6px}
.pe-note b{font-weight:500;color:var(--t1)}
.pe-paste{display:flex;flex-direction:column;gap:6px;flex:1;min-width:0}
.pe-pchip{display:inline-flex;align-items:center;gap:7px;height:24px;padding:0 5px 0 9px;border-radius:8px;background:var(--raise);color:var(--t1);font:12px var(--sans);width:max-content;max-width:100%}
.pe-pchip .pe-x{display:inline-grid;place-items:center;width:18px;height:18px;border-radius:5px;color:var(--t3)}
.pe-prev{font:11.5px/1.55 var(--mono);color:var(--t2);background:var(--raise);border-radius:8px;padding:6px 10px;white-space:pre;overflow:hidden;text-overflow:ellipsis}
.pe-prop{margin:8px 10px;border:1px solid var(--line);border-radius:10px;background:var(--main);overflow:hidden;flex:none}
.pe-prop .pe-ph{display:flex;align-items:center;gap:8px;padding:8px 12px;font-size:12px;color:var(--t3);background:var(--raise);min-width:0}
.pe-prop .pe-ph b{font-weight:500;color:var(--t1)}
.pe-prop .pe-pb{padding:8px 12px;display:flex;flex-direction:column;gap:6px}
.pe-cmdbox{font:12px var(--mono);color:var(--t1);background:var(--raise);border-radius:8px;padding:8px 10px;white-space:pre-wrap;word-break:break-word}
.pe-prop .pe-acts{display:flex;gap:6px;padding:0 12px 10px;align-items:center}
.pe-prop .pe-acts .pe-r{margin-left:auto;font-size:12px;color:var(--t3)}
.pe-undo{display:flex;align-items:center;gap:8px;padding:6px 14px;font-size:12px;color:var(--t2);border-top:1px solid var(--line);background:var(--raise);min-width:0}
.pe-undo .pe-q2{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;color:var(--t1)}
.pe-undo .pe-bar{width:56px;height:3px;border-radius:2px;background:var(--line2);position:relative;flex:none;overflow:hidden}
.pe-undo .pe-bar i{position:absolute;left:0;top:0;bottom:0;width:62%;background:var(--t2)}
.pe-mask{display:inline-block;background:var(--sel);color:var(--t2);border-radius:4px;padding:0 5px;letter-spacing:1px;box-shadow:inset 0 0 0 1px var(--line)}
.pe-lib{display:flex;flex-direction:column;flex:1;min-height:0;padding:8px 10px;gap:8px;overflow:hidden}
.pe-libbar{display:flex;align-items:center;gap:8px}
.pe-search{display:flex;align-items:center;gap:7px;height:30px;border-radius:9px;padding:0 10px;box-shadow:inset 0 0 0 1px var(--line2);color:var(--t3);font-size:12.5px;flex:1;min-width:0}
.pe-search.on{color:var(--t1)}
.pe-search>span:first-of-type{white-space:nowrap;overflow:hidden;text-overflow:ellipsis;min-width:0}
.pe-path{display:flex;align-items:center;gap:6px;font-size:12px;color:var(--t3);flex-wrap:wrap}
.pe-path code{font:11.5px var(--mono);color:var(--t2)}
.pe-where{display:flex;align-items:flex-start;gap:6px;font-size:12px;color:var(--t3);line-height:1.45;padding:0 2px}
.pe-where svg{flex:none;margin-top:2px}
.pe-where code{font:11.5px var(--mono);color:var(--t2)}
.pe-grp{font-size:11.5px;color:var(--t3);padding:6px 6px 2px;display:flex;align-items:center;gap:8px}
.pe-grp .pe-r{margin-left:auto}
.pe-it{display:flex;gap:10px;padding:7px 8px;border-radius:9px;align-items:flex-start;min-width:0}
.pe-it.on{background:var(--sel)}
.pe-it .pe-ico{display:inline-grid;place-items:center;width:26px;height:26px;border-radius:8px;background:var(--raise);color:var(--t2);flex:none}
.pe-it.on .pe-ico{background:var(--main)}
.pe-it .pe-tx{flex:1;min-width:0;display:flex;flex-direction:column;gap:1px}
.pe-it .pe-nm{color:var(--t1);font-size:12.5px;font-weight:500;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.pe-it .pe-ds{color:var(--t3);font-size:12px;line-height:1.4;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.pe-it .pe-rt{margin-left:auto;display:flex;gap:4px;align-items:center;color:var(--t3);font-size:11.5px;flex:none;padding-top:2px}
.pe-par{display:inline-block;background:var(--raise);color:var(--t1);border-radius:5px;padding:0 5px;font:11.5px var(--mono);box-shadow:inset 0 0 0 1px var(--line)}
.pe-par.bad{box-shadow:inset 0 0 0 1px var(--red)}
.pe-back{display:flex;align-items:center;gap:6px;color:var(--t2);font-size:12.5px;padding:2px 2px 0}
.pe-h3{font-size:14px;font-weight:600;color:var(--t1);line-height:1.3}
.pe-sub{font-size:12.5px;color:var(--t2);line-height:1.5}
.pe-box{background:var(--raise);border-radius:10px;padding:8px 10px;font:12px/1.6 var(--mono);color:var(--t1);white-space:pre-wrap;word-break:break-word}
.pe-box.sans{font:12.5px/1.55 var(--sans);color:var(--t2)}
.pe-tbl{display:flex;flex-direction:column}
.pe-tr{display:grid;gap:8px;align-items:center;min-height:32px;border-top:1px solid var(--line);padding:3px 2px;font-size:12.5px;color:var(--t1)}
.pe-tr.h{min-height:24px;border-top:0;color:var(--t3);font-size:11.5px}
.pe-tr:last-child{border-bottom:1px solid var(--line)}
.pe-tr small{display:block;color:var(--t3);font-size:11.5px}
.pe-tr .mono{font:12px var(--mono)}
.pe-btns{display:flex;gap:6px;align-items:center;flex-wrap:wrap}
.pe-fld{display:flex;flex-direction:column;gap:4px}
.pe-fld>span:first-child{font-size:12px;color:var(--t3)}
.pe-fld>small{font-size:12px;color:var(--t3);line-height:1.4}
.pe-fld>small.pe-err{color:var(--red)}
.pe-fld .tin.pe-bad{box-shadow:inset 0 0 0 1px var(--red);border-color:var(--red)}
.pe-tin{display:flex;align-items:center;gap:6px;min-height:30px;border-radius:8px;padding:0 10px;background:var(--main);box-shadow:inset 0 0 0 1px var(--line2);color:var(--t1);font-size:12.5px;min-width:0}
.pe-tx1{min-width:0;flex:1;white-space:pre-wrap;word-break:break-word}
.pe-tin.mono{font:12px var(--mono)}
.pe-tin.bad{box-shadow:inset 0 0 0 1px var(--red)}
.pe-tin.ph{color:var(--t3)}
.pe-tin.multi{min-height:64px;align-items:flex-start;padding:7px 10px;white-space:pre-wrap;line-height:1.55}
.pe-seg{display:inline-flex;background:var(--raise);border-radius:9px;padding:2px;gap:2px;flex:none}
.pe-seg span{height:24px;padding:0 10px;border-radius:7px;display:inline-flex;align-items:center;font-size:12px;color:var(--t3);white-space:nowrap}
.pe-seg span.on{background:var(--main);color:var(--t1);box-shadow:0 0 0 1px var(--line)}
.pe-banner{display:flex;align-items:flex-start;gap:6px 9px;padding:8px 10px;border-radius:10px;background:var(--raise);color:var(--t2);font-size:12px;line-height:1.45;flex-wrap:wrap}
.pe-banner>span:nth-child(2){flex:1;min-width:190px}
.pe-banner .pe-r{margin-left:auto;display:flex;gap:6px;flex:none}
.pe-banner b{font-weight:500;color:var(--t1)}
.pe-dot{display:inline-block;width:7px;height:7px;border-radius:50%;background:var(--amber-text);flex:none}
.pe-badge{position:absolute;top:4px;right:4px;width:7px;height:7px;border-radius:50%;background:var(--amber-text);box-shadow:0 0 0 2px var(--main)}
.pe-badge.pe-in2{box-shadow:0 0 0 2px var(--sel)}
.pe-ask{border:1px solid var(--amber-line);background:var(--amber-bg);border-radius:14px;padding:12px 14px;display:flex;flex-direction:column;gap:10px;min-width:0}
.pe-ask .pe-lab{display:inline-flex;align-items:center;gap:7px;color:var(--amber-text);font-weight:500;font-size:12px}
.pe-ask .pe-q3{color:var(--t1);font-size:13px;line-height:1.45}
.pe-ask .pe-why{color:var(--t2);font-size:12px}
.pe-ask .pe-acts{display:flex;gap:6px;flex-wrap:wrap;align-items:center}
.pe-ask .pe-acts .pe-r{margin-left:auto;color:var(--t3);font-size:12px}
.pe-tail{font:11.5px/1.55 var(--mono);background:var(--main);border-radius:8px;padding:7px 10px;color:var(--t2);white-space:pre;overflow:hidden;box-shadow:inset 0 0 0 1px var(--line)}
.pe-tail .pe-hl{color:var(--t1);font-weight:600}
.pe-wait{display:flex;align-items:center;gap:8px;padding:6px 14px;border-top:1px solid var(--line);background:var(--amber-bg);color:var(--t1);font-size:12px;flex-wrap:wrap}
.pe-wait .pe-lab2{color:var(--amber-text);font-weight:500}
.pe-wait .pe-r{margin-left:auto;display:flex;gap:6px}
.pe-qrow{display:flex;align-items:center;gap:10px;padding:8px 0;border-top:1px solid var(--amber-line);min-width:0}
.pe-qrow:first-of-type{border-top:0}
.pe-qrow .pe-tx{flex:1;min-width:0;display:flex;flex-direction:column;gap:1px;font-size:12.5px;color:var(--t1)}
.pe-qrow .pe-tx small{color:var(--t2);font:11.5px var(--mono);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.pe-qrow .pe-acts{display:flex;gap:6px;flex:none}
.pe-cleared{display:flex;align-items:center;gap:8px;color:var(--t2);font-size:12.5px;padding:8px 2px;min-width:0}
.pe-os{position:absolute;top:54px;right:22px;width:340px;background:var(--main);border-radius:14px;padding:12px 14px;box-shadow:0 14px 40px rgba(0,0,0,.22),0 0 0 1px var(--line2);z-index:8;display:flex;flex-direction:column;gap:6px;font-size:12.5px;color:var(--t2)}
.app[data-th="dark"] .pe-os,.app[data-th="dim"] .pe-os{box-shadow:0 14px 40px rgba(0,0,0,.7),0 0 0 1px var(--line2)}
.pe-os .pe-oh{display:flex;align-items:center;gap:8px;color:var(--t3);font-size:11.5px}
.pe-os .pe-oh b{color:var(--t1);font-weight:500}
.pe-os .pe-ot{color:var(--t1);font-weight:500;font-size:13px}
.pe-os .pe-acts{display:flex;gap:6px;margin-top:2px}
.pe-os .pe-appic{display:inline-grid;place-items:center;width:20px;height:20px;border-radius:6px;background:var(--btn);color:var(--btnt)}
"""


def pe_in_css():
    return PE_CSS


# ------------------------------------------------------------------ shell command colouring
_TOKS = re.compile(r'("(?:[^"\\]|\\.)*"?|\'(?:[^\'\\]|\\.)*\'?)|(\$\{?[A-Za-z_]\w*\}?)|(\s--?[A-Za-z][\w-]*)|(\||&&|\|\||>>?|;)')


def sh(text):
    """Colour one shell line: the first word is the command, then flags, strings, variables and operators."""
    text = text.lstrip('\n') if False else text
    m = re.match(r'^(\s*)([^\s|;&]+)(.*)$', text, re.S)
    if not m:
        return esc(text)
    lead, cmd, rest = m.groups()
    out = esc(lead) + '<span class="pe-c">%s</span>' % esc(cmd)
    pos = 0
    for t in _TOKS.finditer(rest):
        out += esc(rest[pos:t.start()])
        st, vr, fl, op = t.groups()
        if st:
            out += '<span class="pe-st">%s</span>' % esc(st)
        elif vr:
            out += '<span class="pe-vr">%s</span>' % esc(vr)
        elif fl:
            out += esc(fl[:1]) + '<span class="pe-fl">%s</span>' % esc(fl[1:])
        else:
            out += '<span class="pe-op">%s</span>' % esc(op)
        pos = t.end()
    return out + esc(rest[pos:])


def key(k, label):
    return '<span class="pe-key"><b>%s</b>%s</span>' % (k, label)


def mode(on='Shell', locked=False, icons_only=False, engine='Ask engine'):
    sh_cls = 'on' if on == 'Shell' else ''
    en_cls = 'on' if on == engine else ''
    if locked:
        en_cls = 'lk'
    lab_s = '' if icons_only else 'Shell'
    lab_e = '' if icons_only else engine
    en_icon = ic('i-lock', 'ic xs') if locked else ic('i-sparkle', 'ic xs')
    return ('<span class="pe-mode%s" role="radiogroup" aria-label="Where this line goes">'
            '<span class="%s" role="radio" aria-checked="%s" aria-label="Shell" title="Shell">%s%s</span>'
            '<span class="%s" role="radio" aria-checked="%s" aria-label="%s" title="%s"%s>%s%s</span></span>'
            % (' ic1' if icons_only else '', sh_cls, 'true' if on == 'Shell' else 'false', ic('i-term', 'ic xs'), lab_s,
               en_cls, 'true' if on == engine else 'false', engine, engine, ' aria-disabled="true"' if locked else '', en_icon, lab_e))


def in_head(on='Shell', locked=False, right='', icons_only=False):
    return '<div class="pe-ihead">%s<span class="pe-r">%s</span></div>' % (mode(on, locked, icons_only), right)


def in_body(lines, glyph=None, nl=False, cont=True):
    """lines: list of html strings. glyph: html for the first-column glyph (default the prompt)."""
    g = glyph if glyph is not None else '<span class="pe-pg">%s</span>' % esc(PROMPT)
    ls = ''
    for k, l in enumerate(lines):
        if not cont or len(lines) < 2:
            mk = ''
        else:
            mk = '<span class="pe-cont">&nbsp;</span>' if k == 0 else '<span class="pe-cont">&gt;</span>'
        ls += '<div class="pe-line">%s<span class="pe-lt">%s</span></div>' % (mk, l)
    return '<div class="pe-ibody%s">%s<div class="pe-lines">%s</div></div>' % (' pe-nl' if nl else '', g, ls)


def in_foot(*parts, right=''):
    return '<div class="pe-ifoot">%s%s</div>' % (''.join(parts), ('<span class="pe-sp">%s</span>' % right) if right else '')


def pe_input(head='', body='', foot='', extra='', pop=''):
    return '<div class="pe-in">%s%s%s%s%s</div>' % (pop, head, body, extra, foot)


def opt(icon, label, desc='', on=False, hit='', ok=None):
    """One option in a popup. hit: the part of the label that matches the text typed."""
    lab = esc(label)
    if hit and label.startswith(hit):
        lab = '<span class="pe-hit">%s</span>%s' % (esc(hit), esc(label[len(hit):]))
    mark = ''
    if ok is True:
        mark = '<span class="pe-ok">%s</span>' % ic('i-check', 'ic xs')
    elif ok is False:
        mark = '<span class="pe-bad">%s</span>' % ic('i-x', 'ic xs')
    ic_html = ic(icon, 'ic xs') if icon else '<span style="width:12px"></span>'
    return '<div class="pe-opt%s" role="option" aria-selected="%s">%s%s<span class="pe-n">%s</span>%s</div>' % (
        ' on' if on else '', 'true' if on else 'false', mark if ok is not None else ic_html, '', lab, ('<span class="pe-d">%s</span>' % desc) if desc else '')


def pop(*inner, w=None):
    return '<div class="pe-pop" role="listbox"%s>%s</div>' % ((' style="width:%dpx"' % w) if w else '', ''.join(inner))


# ------------------------------------------------------------------ frame factory (same shell as Part D)
def make_F(B, side=None):
    SIDE = side or left_bar(project_tree('', False, True))
    CHG = panel(strip([('Changes', 'i-diff'), ('Browser', 'i-globe')], 'Changes'), body_changes(), phd('Changes'))

    def F(sid, title, desc, drw, overlay='', comp=None, narrow=False, panel_html='', tl=TL, width=None, height=None, side_html=None):
        ph = ph_variant(B.ph, False, bool(panel_html))
        if narrow:
            ph = re.sub(r'<span class="sub">.*?</span></span>', '', ph, count=1, flags=re.S)
        ec = (comp if comp is not None else B.ecomp) + drw
        t = frame(B, sid, title, desc, side_html or SIDE, panel_html, overlay, ph=ph, tl=tl, ecomp=ec, width=width, height=(None if narrow else (height or 860)))
        if narrow and panel_html:
            t = narrowize(t, 800, 860).replace('<aside class="panel" style="padding-top:44px">', '<aside class="panel" style="width:320px;padding-top:44px">', 1)
            return t
        return narrowize(t, 640, 860) if narrow else t
    return F, SIDE, CHG


def dim(html):
    return html.replace('class="pd-blk"', 'class="pd-blk pd-dim"', 1)


def b_status():
    return block('git status', OUT_STATUS, 'exit 0 · 0.1 s', 'ok')


def b_fail(sel=False):
    return block('npm test', OUT_TEST, 'exit 1 · 4.2 s', 'fail', sel=sel, footer=fail_footer())
