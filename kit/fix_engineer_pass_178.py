#!/usr/bin/env python3
"""Engineer page, pass 178: three Planned Windows integrated-toolbar frames Eng 3 asked for (app issue #976, Notes-style toolbar).

Adds after windows-integrated-toolbar-menu-window (TOC entry ' (Planned)', Planned pill each):
  windows-controls-states      Minimize / Maximize-Restore / Close, 46 x 32 px, default, hover, pressed, inactive window, maximized window.
  windows-drag-regions         the integrated bar with the drag area shaded and the no-drag areas outlined, and what the code does and does not back.
  windows-high-contrast-dpi    the bar in Windows high contrast (system colours) and a note on 100 / 150 / 200 % scaling; design intent, not measured.

Read against the app (read only, origin/main a6608827f, git show): desktop/src-tauri/src/chrome.rs (Frame::Native on Windows), capabilities/main-macos.json (start-dragging and
internal-toggle-maximize are granted to macOS only), web/src/app/TitleBar.tsx (the 44 px drag layer, INTERACTIVE, useDragStrip), web/src/app/barDrag.ts (double click toggles maximize),
web/src/styles/base.css (focus ring 2px solid var(--color-focus), offset 2px), web/src/styles/shell.css (--bar-end-w), and a git grep for forced-colors / prefers-contrast / high contrast
in web and desktop (no rule exists).

New markup is drawn here from the existing windows-integrated-toolbar markup and the win-chrome-css rules; the DeepSeek harness was not used (this worker's rules forbid starting it).
Idempotent: does nothing once windows-controls-states exists. `--out PATH` writes to PATH and leaves the artifact alone. All counts asserted; bytes outside the new sections, the style
block, the three TOC links and the screen count are asserted identical."""
import os
import re
import sys
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None
src = open(PATH, encoding='utf-8').read()
out = src

NEW = ['windows-controls-states', 'windows-drag-regions', 'windows-high-contrast-dpi']
AFTER = 'windows-integrated-toolbar-menu-window'

if 'id="windows-controls-states"' in out:
    assert all(('id="%s"' % n) in out for n in NEW) and 'id="win-controls-css"' in out
    print('already applied: nothing to do')
    sys.exit(0)
assert not any(('id="%s"' % n) in out for n in NEW)


def sec(text, sid):
    ms = list(re.finditer(r'<section id="%s">.*?</section>' % re.escape(sid), text, re.S))
    assert len(ms) == 1, (sid, len(ms))
    return ms[0]


def once(text, old, new, count=1):
    assert text.count(old) == count, (old[:90], text.count(old))
    return text.replace(old, new)


def balanced_div(t, start):
    assert t.startswith('<div', start)
    depth = 0
    for m in re.finditer(r'<div\b|</div>', t[start:]):
        depth += 1 if m.group(0) != '</div>' else -1
        if depth == 0:
            return start + m.end()
    raise AssertionError('unbalanced')


def app_of(sid):
    s = sec(src, sid).group(0)
    a = s.index('<div class="stage">') + len('<div class="stage">')
    return s[a:balanced_div(s, a)]


n_before = len(re.findall(r'<section id=', src))
for need in ('i-minus', 'i-max', 'i-x', 'i-restore', 'i-down', 'i-sidebar', 'i-left', 'i-right'):
    assert ('<symbol id="%s"' % need) in src, need


def svg(i, cls='ic sm'):
    return '<svg class="%s" aria-hidden="true"><use href="#%s"/></svg>' % (cls, i)


# ---------------------------------------------------------------- css (everything inside .app, so the page's theme switch reaches it)
CSS = '''<style id="win-controls-css">
.app.wcs,.app.wd{--wd-drag:repeating-linear-gradient(135deg,transparent 0 5px,color-mix(in srgb,var(--c1) 42%,transparent) 5px 6px),linear-gradient(color-mix(in srgb,var(--c1) 10%,transparent),color-mix(in srgb,var(--c1) 10%,transparent))}
.app.wcs{display:flex;flex-direction:column;gap:20px;height:auto;padding:24px 28px;border-radius:16px}
.wcs .wc-gap{margin-top:12px}
.stage>.app+.app{margin-top:12px}
.wc-h{margin:0;font-size:13px;font-weight:500;color:var(--t1)}
.wc-p{margin:0;font-size:12.5px;color:var(--t2);max-width:92ch}
.wc-b{width:46px;height:32px;flex:none;display:inline-grid;place-items:center;color:var(--t2);background:transparent}
.wc-b.hov{background:var(--sel);color:var(--t1)}
.wc-b.pr{background:var(--line2);color:var(--t1)}
.wc-b.ina{color:var(--t3)}
.wc-b.cl.hov{background:#c42b1c;color:#fff}
.wc-b.cl.pr{background:#a82417;color:#fff}
.wc-mx{display:grid;grid-template-columns:220px repeat(3,minmax(0,1fr));border:1px solid var(--line);border-radius:12px;overflow:hidden;background:var(--main)}
.wc-mx>div{display:flex;align-items:center;min-height:56px;padding:0 16px;border-top:1px solid var(--line);font-size:12.5px;color:var(--t1)}
.wc-mx>.hd{min-height:38px;border-top:0;font-size:12px;color:var(--t3)}
.wc-mx>.rl{flex-direction:column;align-items:flex-start;justify-content:center;gap:1px}
.wc-mx>.rl span{font-size:12px;color:var(--t3)}
.wc-scr{display:flex;gap:20px}
.wc-sc{flex:1;min-width:0;display:flex;flex-direction:column;gap:8px}
.wc-sc>.cap{font-size:12.5px;color:var(--t2)}
.wc-sc>.cap b{font-weight:500;color:var(--t1)}
.wc-ds{position:relative;height:168px;border-radius:10px;background:var(--line2);overflow:hidden}
.wc-ds .win{position:absolute;background:var(--main);display:flex;flex-direction:column;overflow:hidden}
.wc-ds .win.rs{left:20px;right:20px;top:18px;bottom:0;border-radius:8px 8px 0 0;border:1px solid var(--line2);border-bottom:0}
.wc-ds .win.mx{left:0;right:0;top:0;bottom:0;border-radius:0}
.wc-ds .bar{height:32px;flex:none;display:flex;align-items:center;gap:2px;padding-left:8px;border-bottom:1px solid var(--line)}
.wc-ds .bar .tbi{width:28px;height:28px}
.wc-ds .bar .wc-ctl{margin-left:auto;display:flex;height:32px;align-self:flex-start}
.wc-ds .bar .wc-ctl .wc-b{height:31px}
.wc-ds .pg{display:flex;flex-direction:column;gap:8px;padding:14px 16px}
.wc-ds .pg i{display:block;height:10px;border-radius:5px;background:var(--sel)}
.wc-nr{font-size:12px;color:var(--t3)}
.wc-fly{position:relative;height:176px;border:1px solid var(--line);border-radius:12px;background:var(--main);overflow:hidden}
.wc-fly .bar{height:32px;display:flex;align-items:flex-start;justify-content:flex-end;border-bottom:1px solid var(--line)}
.wc-fly .fl{position:absolute;right:12px;top:40px;width:236px;height:112px;box-sizing:border-box;border:1.5px dashed var(--t3);border-radius:8px;padding:10px 12px;display:flex;flex-direction:column;gap:4px;font-size:12.5px;color:var(--t1)}
.wc-fly .fl span{font-size:12px;color:var(--t3)}
.wc-fly .lb{position:absolute;left:16px;top:44px;max-width:300px;font-size:12.5px;color:var(--t2)}
.wc-key .rz{display:inline-block;width:44px;height:20px;border-radius:4px;border:1px solid var(--line2);background:var(--main);position:relative;flex:none}
.wc-key .rz::before{content:"";position:absolute;left:0;right:0;top:0;height:2px;background:var(--c3)}
.app.wd::after{content:"";position:absolute;left:0;top:0;right:0;height:2px;background:var(--c3);z-index:8;pointer-events:none}
.wc-n{display:grid;grid-template-columns:190px minmax(0,1fr);gap:4px 16px;font-size:12.5px;color:var(--t2);padding:10px 0;border-top:1px solid var(--line)}
.wc-n:first-of-type{border-top:0}
.wc-n>b{font-weight:500;color:var(--t1)}
.wc-key{display:flex;flex-wrap:wrap;gap:8px 24px;align-items:center;font-size:12.5px;color:var(--t1)}
.wc-key>span{display:inline-flex;align-items:center;gap:8px}
.wc-sw{display:inline-block;width:44px;height:20px;border-radius:4px;flex:none}
.wc-sw.wk-d{background:var(--wd-drag);border:1px solid var(--c1)}
.wc-sw.wk-n{background:var(--main);outline:2px solid var(--t1);outline-offset:-2px}
.app.wd::before{content:"";position:absolute;left:0;top:0;right:0;height:44px;background:var(--wd-drag);z-index:5;pointer-events:none}
.wd>.tb .tbi{background:var(--bg);outline:2px solid var(--t1);outline-offset:-2px}
.wd>.tbr.wnr .wn-menu{background:var(--main);outline:2px solid var(--t1);outline-offset:-2px}
.wd>.winc{background:var(--main);outline:2px solid var(--t1);outline-offset:-2px}
.wd .ph.bar .acts>*{outline:2px solid var(--t1);outline-offset:-1px;position:relative;z-index:6}
.hc{--ft:#fff;--fb:#000;--fh:#1aebff;--fht:#000;--fg:#3ff23f;background:var(--fb);color:var(--ft);border:1px solid var(--ft);font-size:12px;min-width:0}
.hc.w{--ft:#000;--fb:#fff;--fh:#37006e;--fht:#fff;--fg:#600000}
.hc-bar{height:44px;display:flex;align-items:center;gap:2px;padding-left:16px;border-bottom:1px solid var(--ft)}
.hc-bt{width:28px;height:28px;display:inline-grid;place-items:center;border:1px solid var(--ft);border-radius:7px;color:var(--ft)}
.hc-bt.foc{outline:2px solid var(--fh);outline-offset:2px}
.hc-bt.dim{color:var(--fg);border-color:var(--fg)}
.hc-pill{margin-left:auto;display:inline-flex;align-items:center;height:22px;padding:0 9px;border:1px solid var(--ft);border-radius:999px;font-size:11.5px;white-space:nowrap}
.hc-menu{display:inline-flex;align-items:center;gap:6px;height:28px;margin:0 8px;padding:0 9px;border:1px solid var(--ft);border-radius:8px;white-space:nowrap}
.hc-ctl{display:flex;align-self:flex-start;height:32px}
.hc-c{box-sizing:border-box;width:46px;height:32px;flex:none;display:inline-grid;place-items:center;border:1px solid var(--ft);color:var(--ft);background:var(--fb)}
.hc-ctl .hc-c+.hc-c,.hc-r .hc-c+.hc-c{margin-left:-1px}
.hc-c.hov{background:var(--fh);color:var(--fht);border-color:var(--ft)}
.hc-c.pr{background:var(--ft);color:var(--fb)}
.hc-c.ina{color:var(--fg);border-color:var(--fg)}
.hc-r{display:flex;align-items:center;gap:16px;min-height:44px;padding:6px 16px;border-top:1px solid var(--ft)}
.hc-r:first-child{border-top:0}
.hc-r>.rn{width:120px;flex:none}
.hc-r>.cs{display:flex}
.hc-cap{padding:8px 16px;border-top:1px solid var(--ft)}
.wc-dpi{display:flex;gap:20px;align-items:flex-start;flex-wrap:wrap}
.wc-dpi>div{display:flex;flex-direction:column;gap:8px;align-items:flex-start;font-size:12.5px;color:var(--t2)}
.wc-dpi .bx{background:var(--main);border:1px dashed var(--line2);display:grid;place-items:center;color:var(--t2)}
.wc-dpi .bx .ic{width:13px;height:13px}
.wc-dpi b{font-weight:500;color:var(--t1)}
</style>'''

# ---------------------------------------------------------------- pieces
GL = {'min': 'i-minus', 'max': 'i-max', 'res': 'i-restore', 'x': 'i-x'}
LBL = {'min': 'Minimize', 'max': 'Maximize', 'res': 'Restore', 'x': 'Close'}


def wb(kind, state=''):
    """One 46 x 32 window-control button. state: '', hov, dn, ina."""
    cls = 'wc-b' + (' ' + state if state else '') + (' cl' if kind == 'x' else '')
    return '<span class="%s" role="button" aria-label="%s">%s</span>' % (cls, LBL[kind], svg(GL[kind]))


def frame(sid, title, caption, body):
    return '<section id="%s"><h2>%s<span class="sbb-label">Planned</span></h2><p>%s</p><div class="stage">%s</div></section>' % (sid, title, caption, body)


NATIVE = 'Today Windows keeps its native frame (chrome.rs, Frame::Native), '

# ================================================================ 1. controls, every state
rows = [('Default', 'at rest', '', ['min', 'max', 'x']),
        ('Hover', 'the pointer is over the button', 'hov', ['min', 'max', 'x']),
        ('Pressed', 'the button is held down', 'pr', ['min', 'max', 'x']),
        ('Inactive window', 'another window has focus; the glyphs are muted', 'ina', ['min', 'max', 'x']),
        ('Maximized window', 'Restore takes the place of Maximize', '', ['min', 'res', 'x'])]
mx = ['<div class="hd">State</div><div class="hd">Minimize</div><div class="hd">Maximize (Restore while maximized)</div><div class="hd">Close</div>']
for name, sub, st, kinds in rows:
    mx.append('<div class="rl">%s<span>%s</span></div>' % (name, sub) + ''.join('<div>%s</div>' % (('<span class="wc-nr">Not required, see below</span>' if (k == 'max' and st == 'pr') else wb(k, st))) for k in kinds))
MATRIX = '<div class="wc-mx" role="group" aria-label="Window controls by state">%s</div>' % ''.join(mx)


def ctl(kinds):
    return '<div class="wc-ctl" aria-label="Window controls">%s</div>' % ''.join(wb(k) for k in kinds)


def bar_icons():
    return ''.join('<span class="tbi%s" aria-label="%s">%s</span>' % (d, n, svg(i, 'ic')) for n, i, d in [('Hide sidebar', 'i-sidebar', ''), ('Back', 'i-left', ''), ('Forward', 'i-right', ' dim')])


SKEL = '<div class="pg"><i style="width:34%"></i><i style="width:78%"></i><i style="width:62%"></i></div>'
SCREENS = ('<div class="wc-scr">'
           '<div class="wc-sc"><div class="wc-ds"><div class="win rs"><div class="bar">%s%s</div>%s</div></div>'
           '<div class="cap"><b>Restored window.</b> Rounded top corners and desktop around it; the bar is 32 px and the controls sit at its top-right corner, Maximize drawn as Maximize.</div></div>'
           '<div class="wc-sc"><div class="wc-ds"><div class="win mx"><div class="bar">%s%s</div>%s</div></div>'
           '<div class="cap"><b>Maximized window.</b> The window touches the screen edge: no rounded corner, no margin, the bar still 32 px, Restore in place of Maximize.</div></div>'
           '</div>') % (bar_icons(), ctl(['min', 'max', 'x']), SKEL, bar_icons(), ctl(['min', 'res', 'x']), SKEL)

FLY = ('<div class="wc-fly"><div class="bar"><div class="wc-ctl" style="display:flex" aria-label="Window controls">%s%s%s</div></div>'
       '<div class="lb">Maximize is hovered. Our hover fill is drawn on the button; the area under it belongs to Windows.</div>'
       '<div class="fl" aria-label="System snap flyout, not ours"><b style="font-weight:500">System snap flyout, not ours</b><span>Windows draws it below the button. Nothing of ours is drawn in this area.</span></div></div>') % (
    wb('min'), wb('max', 'hov'), wb('x'))

SPEC = ''.join('<div class="wc-n"><b>%s</b><span>%s</span></div>' % kv for kv in [
    ('Size', 'Each button is 46 × 32 px with a 13 px glyph (the frames’ small icon size): Minimize, Maximize or Restore, Close. The buttons sit flush against each other and against the window’s top-right corner.'),
    ('Default and inactive', 'Glyph in --t2 on the bar. In an inactive window the glyph is --t3 and nothing else changes.'),
    ('Hover and pressed', 'Hover fills the button with --sel and takes the glyph to --t1; pressed fills it with --line2.'),
    ('Close', 'Hover is a red fill (#c42b1c) with a white glyph, pressed #a82417 with a white glyph. --red is not used: its Dark and Dim values do not hold a white glyph at 4.5:1. #c42b1c with solid white is 5.7:1, the same in all three themes because the fill does not change (5.5:1 measured at the brightest pixel of the thin drawn glyph).'),
    ('Maximized', 'Restore replaces Maximize. The bar is 32 px at the screen edge and the window has no rounded corner. The button stays 46 × 32 px in every state, Restore included.'),
    ('Per Eng 3, not yet built or tested', 'The three buttons are drawn by us: as far as Eng 3 knows Tauri 2 has no Windows title-bar overlay (he confirms when he builds it). The shell is meant to answer the system’s hit test '
     'for the Maximize button’s rectangle (WM_NCHITTEST, HTMAXBUTTON) so Windows 11 can show its snap flyout when the pointer rests there.'),
    ('Snap flyout', 'The flyout is the system’s and opens below the button. Our UI keeps clear of that area. While it is open the system owns the mouse, so our own hover or pressed painting may not receive events: '
     'the Maximize pressed state is therefore not required (the matrix says so), and the other buttons keep default, hover, pressed and inactive. Restore is meant to behave the same way; that is not confirmed.'),
])

FR1 = frame(
    'windows-controls-states', 'Windows: window controls, every state',
    'Planned design: nothing on this frame is built. ' + NATIVE + 'so the app draws no window controls. The idea: Minimize, Maximize (Restore while the window is maximized) and Close in the integrated bar, each 46 × 32 px, '
    'shown by state: default, hover, pressed, inactive window and maximized window. The integrated-toolbar frames above draw the controls 44 px tall, as tall as the web bar (--titlebar-h); this frame draws the 32 px height asked for in '
    'app issue #976, so one of the two changes when this is built. The buttons are drawn by us, and Maximize’s hover is the state the system snap flyout is meant to sit under (per Eng 3, not yet built or tested). Sample: the page behind the bar is a sketch.',
    '<div class="app wcs">%s%s%s%s</div>' % (
        '<div style="display:flex;flex-direction:column;gap:10px"><p class="wc-h">Each state</p>%s</div>' % MATRIX,
        '<div style="display:flex;flex-direction:column;gap:10px"><p class="wc-h">Restored and maximized</p>%s</div>' % SCREENS,
        '<div style="display:flex;flex-direction:column;gap:10px"><p class="wc-h">Maximize hover and the system snap flyout</p>%s</div>' % FLY,
        '<div style="display:flex;flex-direction:column"><p class="wc-h" style="margin-bottom:6px">What each state is</p>%s</div>' % SPEC))

# ================================================================ 2. drag regions
LEDGER_INT = app_of('windows-integrated-toolbar')
OPEN = '<div class="app uni has-side win wn-int">'
assert LEDGER_INT.startswith(OPEN) and LEDGER_INT.count(OPEN) == 1
assert LEDGER_INT.count('class="winc"') == 1 and LEDGER_INT.count('class="wn-menu"') == 1 and LEDGER_INT.count('class="ph bar"') == 1 and LEDGER_INT.count('class="acts"') == 1
DRAG_APP = LEDGER_INT.replace(OPEN, '<div class="app uni has-side win wn-int wd">', 1)

KEY = ('<div class="app wcs" style="padding:16px 28px;gap:0"><div class="wc-key" role="group" aria-label="Key">'
       '<span><span class="wc-sw wk-d"></span>Drag area: the window moves when it is pressed and dragged here</span>'
       '<span><span class="wc-sw wk-n"></span>No-drag: a click goes to the control</span>'
       '<span><span class="rz"></span>Resize edge: the top 1 to 2 px</span></div></div>')

NOTES2 = ''.join('<div class="wc-n"><b>%s</b><span>%s</span></div>' % kv for kv in [
    ('Built (macOS only)', 'The bar is one 44 px strip. A drag layer over it takes the pointer only while nothing interactive is under it (TitleBar.tsx: links, buttons, inputs, summaries, labels, role=button, tab, menuitem, '
     'contenteditable and tabindex elements), and a double click on the empty strip toggles the window’s maximized state (barDrag.ts). The window permissions for both are granted to macOS only (capabilities/main-macos.json); '
     'Windows has neither, because it keeps its native frame.'),
    ('As the code reads today', 'The page title, the environment pill and the waiting count are plain text, not interactive, so on macOS they drag. This picture follows that: they are shaded, not outlined. '
     'The sidebar button, Back, Forward and the page header’s buttons (Details, Terminal, side panel) are no-drag.'),
    ('Meant to (Windows)', 'The same layer over the integrated bar. Menu, a button, is no-drag, and so is the end block that holds the three window controls. A double click on the empty bar is meant to maximize the window, '
     'or restore it when it is maximized.'),
    ('Meant to (layout)', 'The page header’s actions stop short of the end block, as they do now (--bar-end-w). The sidebar and the thread list stay drawn below the bar, unchanged; they are not part of the drag area.'),
    ('Per Eng 3, not yet built or tested', 'A right click on the empty bar, or Alt+Space, is meant to open the system menu (Restore, Move, Size, Minimize, Maximize, Close); the shell is meant to bring it back, since the native title bar no longer does. '
     'The top 1 to 2 px of the bar stay a resize edge, also when the window is not maximized; a maximized window has none. The snap flyout under Maximize is on the controls frame.'),
])

FR2 = frame(
    'windows-drag-regions', 'Windows: drag and no-drag areas',
    'Planned design: nothing on this frame is built. ' + NATIVE + 'so there is no web drag area on Windows: the system’s title bar moves the window. The idea: the integrated bar moves the window wherever nothing interactive is under the pointer, '
    'drawn here with the drag area shaded and the no-drag areas outlined. The notes below say which parts the app already does on macOS and which are meant to follow on Windows. Sample: the version, the waiting count and the threads are examples.',
    KEY + DRAG_APP + '<div class="app wcs">%s</div>' % NOTES2)

# ================================================================ 3. high contrast and scaling
def hc_bar(light):
    cls = 'hc w' if light else 'hc'
    name = 'High contrast white' if light else 'High contrast black'
    bts = ''.join('<span class="hc-bt%s" aria-label="%s">%s</span>' % (d, n, svg(i, 'ic')) for n, i, d in [('Hide sidebar', 'i-sidebar', ''), ('Back', 'i-left', ' foc'), ('Forward', 'i-right', ' dim')])
    ctrl = '<div class="hc-ctl" aria-label="Window controls">%s</div>' % ''.join(
        '<span class="hc-c%s" role="button" aria-label="%s">%s</span>' % (h, LBL[k], svg(GL[k])) for k, h in [('min', ''), ('max', ' hov'), ('x', '')])
    return ('<div class="%s" role="group" aria-label="%s"><div class="hc-bar">%s<span class="hc-pill">v0.1.0</span><span class="hc-menu">Menu%s</span>%s</div>'
            '<div class="hc-cap">%s. Back has keyboard focus; the pointer is over Maximize; Forward is off.</div></div>') % (cls, name, bts, svg('i-down'), ctrl, name)


def hc_states(light):
    cls = 'hc w' if light else 'hc'
    name = 'High contrast white' if light else 'High contrast black'
    rr = [('Default', ''), ('Hover', 'hov'), ('Pressed', 'pr'), ('Inactive window', 'ina')]
    body = ''.join('<div class="hc-r"><span class="rn">%s</span><div class="cs">%s</div></div>' % (
        n, ''.join('<span class="hc-c%s" role="button" aria-label="%s">%s</span>' % ((' ' + s) if s else '', LBL[k], svg(GL[k])) for k in ('min', 'max', 'x'))) for n, s in rr)
    return '<div class="%s" role="group" aria-label="%s, controls by state" style="flex:1">%s<div class="hc-cap">%s</div></div>' % (cls, name, body, name)


def dpi_cell(pct, f):
    w, h = round(46 * f), round(32 * f)
    gl = round(13 * f, 1)
    return ('<div><div class="bx" style="width:%dpx;height:%dpx">%s</div><span><b>%s</b><br>46 × 32 logical px<br>%d × %d device px</span></div>'
            % (w, h, '<svg class="ic" aria-hidden="true" style="width:%spx;height:%spx"><use href="#i-x"/></svg>' % (gl, gl), pct, w, h))


NOTES3 = ''.join('<div class="wc-n"><b>%s</b><span>%s</span></div>' % kv for kv in [
    ('Colours', 'In high contrast Windows picks the colours and the app’s themes do not apply: text and glyphs are ButtonText on ButtonFace, a disabled control is GrayText, a hovered one is Highlight with HighlightText. '
     'The two themes drawn are examples of what Windows ships; a person can change every colour, so the app is meant to use the system colour keywords and no fixed hex.'),
    ('Controls', 'The window controls keep their glyphs and gain a 1 px border in ButtonText, so they read as buttons without a fill. Close has no red here: a fill colour is not kept. Hover and pressed are told apart by Highlight and by inverted colours, not by tint.'),
    ('Focus ring', 'The ring stays visible: the app draws 2px solid var(--color-focus) with a 2 px offset on buttons today (base.css); in high contrast it is meant to take the system’s highlight colour, still 2 px, still outside the button.'),
    ('As the code reads today', 'No rule for high contrast exists in the web or the desktop shell (no forced-colors, prefers-contrast or system-colour rule), and Windows draws no web controls yet. Everything in this frame is intent.'),
])
NOTES_DPI = ''.join('<div class="wc-n"><b>%s</b><span>%s</span></div>' % kv for kv in [
    ('Size', 'The controls are 46 × 32 logical px at every scale; the picture above draws each at the device pixels it would take (1 px per screen pixel).'),
    ('Glyphs', 'The glyphs are SVG, no bitmaps, so they scale as vectors and are meant to stay sharp at 150 % and 200 %. As drawn in these frames a stroke is 1.6 of 24 units, under one device pixel at 100 %, so whether to snap it to whole pixels is open.'),
    ('Drag area', 'The drag strip is the bar’s height in logical px, the 44 px the app uses today (--titlebar-h), so it grows to 66 and 88 device px with it and its shape does not change.'),
    ('Not measured', 'This is design intent. No Windows machine, display or scale setting was used to draw or check any of it.'),
])

FR3 = frame(
    'windows-high-contrast-dpi', 'Windows: high contrast and display scaling',
    'Planned design: nothing on this frame is built. ' + NATIVE + 'so the app draws no window controls, and the web has no high-contrast rule at all. The idea: in Windows high contrast the integrated bar uses the system colours, '
    'its controls keep their glyphs and borders and the focus ring stays visible; at 100, 150 and 200 % scaling the controls stay 46 × 32 logical px. This is design intent, not measured on a Windows machine. '
    'Sample: the version is an example.',
    '<div class="app wcs">%s%s%s%s%s%s</div>' % (
        '<p class="wc-h">The bar in high contrast</p>',
        '<div style="display:flex;flex-direction:column;gap:12px">%s%s</div>' % (hc_bar(False), hc_bar(True)),
        '<p class="wc-h">The window controls by state</p>',
        '<div style="display:flex;gap:20px">%s%s</div>' % (hc_states(False), hc_states(True)),
        '<div style="display:flex;flex-direction:column;gap:12px"><p class="wc-h">Display scaling</p><div class="wc-dpi">%s%s%s</div></div>' % (dpi_cell('100 %', 1), dpi_cell('150 %', 1.5), dpi_cell('200 %', 2)),
        '<div style="display:flex;flex-direction:column"><p class="wc-h" style="margin-bottom:6px">Notes</p>%s%s</div>' % (NOTES3, NOTES_DPI)))

new_html = {'windows-controls-states': FR1, 'windows-drag-regions': FR2, 'windows-high-contrast-dpi': FR3}

# ---------------------------------------------------------------- place
m = sec(out, AFTER)
out = out[:m.end()] + '\n' + CSS + ''.join('\n' + new_html[s] for s in NEW) + out[m.end():]

TOC = {'windows-controls-states': 'Windows: window controls, every state (Planned)', 'windows-drag-regions': 'Windows: drag and no-drag areas (Planned)',
       'windows-high-contrast-dpi': 'Windows: high contrast and display scaling (Planned)'}
link = lambda s: '<a href="#%s">%s</a>' % (s, TOC[s])
anchor = '<a href="#windows-integrated-toolbar-menu-window">Windows: integrated toolbar, Menu, Window (Planned)</a>'
out = once(out, anchor, anchor + ''.join(link(s) for s in NEW))
out = once(out, 'Sample data, not a real workspace. %d screens' % n_before, 'Sample data, not a real workspace. %d screens' % (n_before + len(NEW)))


class Bal(HTMLParser):
    VOID = {'br', 'img', 'input', 'meta', 'link', 'hr', 'path', 'use', 'rect', 'circle', 'line'}

    def __init__(self):
        super().__init__()
        self.stack = []
        self.bad = []

    def handle_starttag(self, tag, attrs):
        if tag not in self.VOID:
            self.stack.append(tag)

    def handle_startendtag(self, tag, attrs):
        pass

    def handle_endtag(self, tag):
        if tag in self.VOID:
            return
        if not self.stack or self.stack[-1] != tag:
            self.bad.append(tag)
        else:
            self.stack.pop()


# ================================================================ checks and write
assert len(re.findall(r'<section id=', out)) == n_before + len(NEW)
for sid in NEW:
    s = sec(out, sid).group(0)
    p = Bal()
    p.feed(s)
    assert not p.bad and not p.stack, (sid, p.bad[:3], p.stack[:3])
    assert s.count('<div') == s.count('</div>'), sid
    assert ('href="#%s"' % sid) in out and out.count('id="%s"' % sid) == 1, sid
    assert 'sbb-label">Planned</span>' in s and 'Frame::Native' in s, sid
check = out
for sid in NEW:
    check = check.replace('\n' + new_html[sid], '', 1).replace(link(sid), '', 1)
check = check.replace('\n' + CSS, '', 1).replace('%d screens' % (n_before + len(NEW)), '%d screens' % n_before, 1)
assert check == src, 'bytes outside the new frames changed'
if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
    print('wrote %s: %d frames added' % (OUT, len(NEW)))
else:
    open(PATH, 'w', encoding='utf-8').write(out)
    print('applied: %d frames added' % len(NEW))
