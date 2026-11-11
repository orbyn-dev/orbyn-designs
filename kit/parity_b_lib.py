"""Helpers for Part B of the unfinished-rows designs (Engineer Designs): device panel (H20-H27, H31, N11),
Snap Shot (H33, H34, K49) and the Preview more menu (H35). Used by fix_parity_part_b.py.
All colours are tokens; every class added here starts with pb-."""
import re
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shell2_lib import (svg, balanced, pick, strip, phd, panel, left_bar, project_tree, files_rows, frame,  # noqa: E402,F401
                        menu, ph_variant, ex)


def section_of(s, sid):
    a = s.index('<section id="%s"' % sid)
    return s[a:s.index('</section>', a) + 10]


class Base:
    """Title bar, thread header, thread and composer taken from a frame that already has the final shell."""

    def __init__(self, s):
        sec = section_of(s, 'panel-launcher-menu')
        self.tb = pick(sec, '<div class="tb">')
        self.ph = pick(sec, '<div class="ph bar">')
        self.tl = pick(sec, '<div class="tl">')
        self.ecomp = pick(sec, '<div class="ecomp">')
        self.sec = sec


def chip(kind, text, dot=True):
    d = '<i class="sd"></i>' if dot else ''
    return '<span class="st %s">%s%s</span>' % (kind, d, text)


def btn(t, kind='btn', icon=None, extra=''):
    i = svg(icon) if icon else ''
    return '<span class="%s"%s>%s%s</span>' % (kind, (' style="%s"' % extra) if extra else '', i, t)


def banner(kind, icon, text, actions=''):
    return ('<div class="banner %s" style="margin:6px 0">%s<div>%s</div><div class="end">%s</div></div>'
            % (kind, svg(icon), text, actions))


def pill(text, icon=None, kind=''):
    return '<span class="pillx %s">%s%s</span>' % (kind, svg(icon) if icon else '', text)


PLANNED = '<span class="st planned"><i class="sd"></i>Planned</span>'


# ------------------------------------------------------------------ the thread used by the device frames
def thread(*rows):
    return '<div class="tl"><div class="col">%s</div></div>' % ''.join(rows)


def you(t):
    return '<div class="you">%s</div>' % t


def say(t):
    return '<div class="say">%s</div>' % t


def steps(*rows):
    return '<div class="steps">%s</div>' % ''.join(rows)


def step(icon, text, extra=''):
    return '<div class="step">%s%s%s</div>' % (svg(icon), text, extra)


DEV_TL = thread(
    you('Open the sign-in screen on the iPhone simulator and check that the keyboard does not cover the button.'),
    steps(step('i-phone', 'Opened <span class="t2">iPhone 16 · iOS 18.2</span>'),
          step('i-eye', 'Took a screenshot of the device'),
          step('i-cursor', 'Tapped <span class="t2">Email</span>')),
    say('The keyboard covers the Sign in button on this screen size. I will scroll the form up when the keyboard opens.'))


# ------------------------------------------------------------------ device pieces
def dev_bar(label='iPhone 16', sub='iOS 18.2', status='Running', kind='ok', more=True, picker_on=False, rec=False):
    st = {'ok': chip('', status), 'boot': '<span class="st"><i class="spin" aria-label="Working"></i>%s</span>' % status,
          'bad': chip('err', status), 'idle': chip('', status)}[kind]
    h = ('<div class="pb-bar"><span class="pb-dsel%s" role="button" aria-haspopup="menu" aria-label="Choose a device">%s<b>%s</b><span class="t3">%s</span>%s</span>'
         '<span class="pb-sp"></span>%s' % (' on' if picker_on else '', svg('i-phone'), label, sub, svg('i-down'), st))
    if rec:
        h += '<span class="pb-rec"><i class="recdot"></i>0:14</span>'
    h += ('<span class="icb" role="button" aria-label="Take a screenshot" title="Take a screenshot">%s</span>'
          '<span class="icb" role="button" aria-label="Record" title="Record">%s</span>' % (svg('i-scan'), svg('i-rec')))
    if more:
        h += '<span class="icb" role="button" aria-label="Device menu" title="Device menu">%s</span>' % svg('i-more')
    return h + '</div>'


def screen(kind='app', agent=False, touch=None, kb=False, dark=False, big=False, android=False):
    """The simulated device screen. kind: app | boot | off | frozen | crash."""
    if kind == 'off':
        inner = '<div class="pb-off">%s<span>Shut down</span></div>' % svg('i-stop')
    elif kind == 'boot':
        inner = '<div class="pb-off"><i class="spin" aria-label="Starting"></i><span>Starting…</span></div>'
    else:
        form = ('<div class="pb-app"><div class="pb-sb"><span>9:41</span>%s</div>' % ('<span class="pb-punch"></span>' if android else '<span class="pb-ind"></span>') +
                '<div class="pb-ttl">Sign in</div>'
                '<span class="pb-f">Email</span><span class="pb-f">Password</span><span class="pb-b">Sign in</span>'
                '<span class="pb-lnk">Forgot your password?</span></div>')
        inner = form
        if kb:
            inner += ('<div class="pb-kb">%s</div>' % ''.join('<span>%s</span>' % c for c in 'qwertyuiopasdfghjklzxcvbnm@.'))
        if touch:
            x, y = touch
            inner += '<span class="pb-touch" style="left:%dpx;top:%dpx"></span>' % (x, y)
        if agent:
            inner += '<span class="pb-cur" style="left:96px;top:154px">%s</span>' % svg('i-cursor')
        inner += '<span class="pb-home"></span>'
    cls = 'pb-phone' + (' big' if big else '') + (' and' if android else '')
    over = ''
    if kind == 'frozen':
        over = ('<div class="pb-over">%s<b>Not responding</b><i class="pb-ot">The simulator has not answered for 12 seconds.</i>'
                '<span class="btn">Restart device</span></div>' % svg('i-alert'))
    if kind == 'crash':
        over = ('<div class="pb-over bad">%s<b>The simulator stopped</b><i class="pb-ot">Exit code 9 · 0:04 ago</i>'
                '<span class="btn">Start it again</span></div>' % svg('i-alert'))
    return '<div class="%s" role="img" aria-label="Device screen">%s%s</div>' % (cls, inner, over)


def rail(android=False, active=None, agent=False, kb=False):
    items = [('i-home', 'Home', 'Home')]
    if android:
        items = [('i-left', 'Back', 'Back'), ('i-home', 'Home', 'Home'), ('i-layers', 'Recents', 'Recents')]
    items += [('i-refresh', 'Rotate', 'Rotate'), ('i-bolt', 'Power', 'Power')]
    h = '<div class="pb-rail" role="toolbar" aria-label="Device controls" aria-orientation="vertical">'
    for ic, lab, tip in items:
        h += '<span class="icb%s" role="button" aria-label="%s" title="%s">%s</span>' % (' on' if active == lab else '', lab, tip, svg(ic))
    h += '<span class="pb-rsep"></span>'
    h += '<span class="icb%s" role="button" aria-label="Type text" title="Type text">%s</span>' % (' on' if kb else '', svg('i-keyboard'))
    h += '<span class="icb%s" role="button" aria-label="Device tools" title="Device tools">%s</span>' % (' on' if active == 'Tools' else '', svg('i-sliders'))
    if agent:
        h = h.replace('class="pb-rail"', 'class="pb-rail lock"', 1)
    return h + '</div>'


def stage(*parts, cls=''):
    return '<div class="pb-stage%s">%s</div>' % ((' ' + cls) if cls else '', ''.join(parts))


def foot(*parts):
    return '<div class="pb-foot">%s</div>' % ''.join(parts)


def dev_body(bar, st, ft=''):
    return '<div class="pb-wrap">%s%s%s</div>' % (bar, st, ft)


def dtabs(names, active=0, rename=None, plus=True):
    h = '<div class="pb-tabs" role="tablist" aria-label="Devices">'
    for i, n in enumerate(names):
        if rename == i:
            h += ('<span class="pb-tab on ren" role="tab" aria-selected="true">%s<span class="pb-in">%s<i class="pb-caret"></i></span></span>'
                  % (svg('i-phone'), n))
        else:
            h += ('<span class="pb-tab%s" role="tab" aria-selected="%s">%s%s<span class="pb-x">%s</span></span>'
                  % (' on' if i == active else '', 'true' if i == active else 'false', svg('i-phone'), n, svg('i-x', 'ic xs')))
    if plus:
        h += '<span class="icb" role="button" aria-label="Open another device" style="width:24px;height:24px">%s</span>' % svg('i-plus')
    return h + '</div>'


# ------------------------------------------------------------------ settings-like blocks used inside the panel
def row(label, small='', right='', icon=None, on=False):
    ic = '<span class="pb-ri">%s</span>' % svg(icon) if icon else ''
    return ('<div class="pb-row%s">%s<div class="pb-rl"><b>%s</b>%s</div><div class="pb-rr">%s</div></div>'
            % (' on' if on else '', ic, label, ('<small>%s</small>' % small) if small else '', right))


def toggle(on=True):
    return '<span class="tgl%s" role="switch" aria-checked="%s"></span>' % (' on' if on else '', 'true' if on else 'false')


def seg(opts, on):
    return '<span class="segx x2seg" role="group">%s</span>' % ''.join('<span class="%s">%s</span>' % ('on' if o == on else '', o) for o in opts)


def progress(pct, label=''):
    return ('<div class="pb-prog" role="progressbar" aria-valuenow="%d" aria-valuemin="0" aria-valuemax="100"><i style="width:%d%%"></i></div>%s'
            % (pct, pct, ('<span class="t3" style="font-size:12px">%s</span>' % label) if label else ''))


def steps_head(n, labels):
    h = '<div class="pb-steps" role="list">'
    for i, lab in enumerate(labels, 1):
        state = 'on' if i == n else ('done' if i < n else '')
        mark = svg('i-check', 'ic xs') if i < n else str(i)
        h += '<span class="pb-s %s" role="listitem"><i>%s</i>%s</span>' % (state, mark, lab)
        if i < len(labels):
            h += '<span class="pb-sl"></span>'
    return h + '</div>'


def pbody(*parts, pad=True):
    return '<div class="pb-pad%s">%s</div>' % ('' if pad else ' flush', ''.join(parts))


def h4(t, sub=''):
    return '<div class="pb-h"><h4>%s</h4>%s</div>' % (t, ('<p>%s</p>' % sub) if sub else '')


PB_CSS = r"""
/* Part B: device panel, Snap Shot, Preview more menu */
.pb-wrap{display:flex;flex-direction:column;height:100%;min-height:0;position:relative}
.pb-bar{display:flex;align-items:center;gap:6px;padding:8px 10px;border-bottom:1px solid var(--line);flex:none;min-width:0}
.pb-sp{flex:1;min-width:0}
.pb-dsel{display:inline-flex;align-items:center;gap:6px;height:28px;padding:0 9px;border-radius:8px;background:var(--raise);color:var(--t1);font-size:12.5px;min-width:0;white-space:nowrap;overflow:hidden}
.pb-dsel b{font-weight:500;flex:none}
.pb-dsel .ic{flex:none}
.pb-dsel .t3{overflow:hidden;text-overflow:ellipsis;min-width:0}
.pb-dsel .t3{font-size:11.5px}
.pb-dsel.on{background:var(--sel)}
.pb-rec{display:inline-flex;align-items:center;gap:5px;font-size:11.5px;color:var(--t2)}
.pb-stage{flex:1;min-height:0;display:flex;align-items:flex-start;justify-content:center;gap:12px;padding:14px 10px 10px;position:relative;overflow:hidden}
.pb-phone{width:192px;height:392px;border-radius:30px;border:5px solid var(--t2);background:var(--bg);position:relative;overflow:hidden;flex:none;box-sizing:border-box}
.pb-phone.big{width:216px;height:440px}
.pb-app{display:flex;flex-direction:column;gap:9px;padding:10px 16px 0;height:100%;box-sizing:border-box;font-size:12px;color:var(--t1)}
.pb-sb{display:flex;justify-content:space-between;align-items:center;font-size:11px;font-weight:600;padding:0 4px 18px}
.pb-punch{width:9px;height:9px;border-radius:50%;background:var(--t2);opacity:.6;margin-right:60px}
.pb-phone.and{border-radius:22px}
.pb-phone.and .pb-home{width:80px}
.pb-ind{width:30px;height:10px;border-radius:5px;background:var(--t2);opacity:.5}
.pb-ttl{font-size:16px;font-weight:600;margin:6px 0 4px}
.pb-f{display:flex;align-items:center;height:30px;border:1px solid var(--line2);border-radius:8px;padding:0 10px;color:var(--t3);font-size:12px}
.pb-b{display:flex;align-items:center;justify-content:center;height:32px;border-radius:9px;background:var(--btn);color:var(--btnt);font-weight:500}
.pb-lnk{color:var(--t3);font-size:11px;text-align:center}
.pb-home{position:absolute;left:50%;bottom:6px;width:64px;height:4px;margin-left:-32px;border-radius:2px;background:var(--t2);opacity:.6}
.pb-kb{position:absolute;left:0;right:0;bottom:0;height:216px;background:var(--bg);border-top:1px solid var(--line2);display:flex;flex-wrap:wrap;gap:6px 4px;padding:10px 6px;align-content:flex-start;justify-content:center}
.pb-kb span{width:16px;height:30px;border-radius:4px;background:var(--main);box-shadow:0 0 0 1px var(--line);font-size:10px;display:grid;place-items:center;color:var(--t2)}
.pb-touch{position:absolute;width:26px;height:26px;margin:-13px 0 0 -13px;border-radius:50%;background:var(--sel);box-shadow:0 0 0 2px var(--t1)}
.pb-cur{position:absolute;color:var(--t1);z-index:2}
.pb-off{height:100%;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:10px;color:var(--t3);font-size:12.5px}
.pb-over{position:absolute;inset:0;background:var(--bg);display:flex;flex-direction:column;align-items:center;justify-content:center;gap:8px;padding:16px;text-align:center;font-size:12px;color:var(--t2)}
.pb-ot{font-style:normal;display:block}
.pb-over b{font-weight:600;font-size:13px;color:var(--t1)}
.pb-over.bad b,.pb-over.bad .ic{color:var(--red)}
.pb-rail{display:flex;flex-direction:column;gap:4px;padding:6px;border-radius:14px;background:var(--raise);flex:none}
.pb-rail .icb{width:30px;height:30px}
.pb-rail .icb.on{background:var(--sel);color:var(--t1)}
.pb-rail.lock{opacity:.55}
.pb-rsep{height:1px;background:var(--line2);margin:3px 4px}
.pb-foot{display:flex;align-items:center;gap:8px;padding:8px 12px;border-top:1px solid var(--line);flex:none;font-size:12px;color:var(--t3);min-width:0}
.pb-foot .pb-sp{flex:1}
.pb-tabs{display:flex;align-items:center;gap:6px;padding:6px 10px 0;flex:none}
.pb-tab{display:inline-flex;align-items:center;gap:6px;height:26px;padding:0 6px 0 8px;border-radius:8px;background:var(--raise);color:var(--t2);font-size:12px;white-space:nowrap}
.pb-tab.on{background:var(--sel);color:var(--t1)}
.pb-tab .pb-x{color:var(--t3);display:inline-flex}
.pb-tab.ren{box-shadow:0 0 0 1px var(--line2)}
.pb-in{display:inline-flex;align-items:center;border-bottom:1px solid var(--t1);height:18px;color:var(--t1)}
.pb-caret{width:1px;height:13px;background:var(--t1);margin-left:1px}
.pb-pad{padding:12px 14px;display:flex;flex-direction:column;gap:10px;overflow:hidden;min-height:0;flex:1}
.pb-pad.flush{padding:0;gap:0}
.pb-h h4{margin:0;font-size:14px;font-weight:600;color:var(--t1)}
.pb-h p{margin:3px 0 0;font-size:12.5px;color:var(--t3);line-height:1.5}
.pb-steps{display:flex;align-items:center;gap:8px;font-size:12px;color:var(--t3);flex-wrap:wrap}
.pb-s{display:inline-flex;align-items:center;gap:6px}
.pb-s i{font-style:normal;width:18px;height:18px;border-radius:50%;background:var(--raise);display:grid;place-items:center;font-size:11px;color:var(--t2)}
.pb-s.on{color:var(--t1)}
.pb-s.on i{background:var(--btn);color:var(--btnt)}
.pb-s.done i{background:var(--sel);color:var(--t1)}
.pb-s .xs{width:10px;height:10px}
.pb-sl{flex:1;min-width:10px;max-width:28px;height:1px;background:var(--line2)}
.pb-row{display:flex;align-items:center;gap:10px;min-height:46px;padding:7px 2px;border-top:1px solid var(--line)}
.pb-row:first-child{border-top:0}
.pb-ri{width:28px;height:28px;border-radius:8px;background:var(--raise);display:grid;place-items:center;color:var(--t2);flex:none}
.pb-rl{flex:1;min-width:0;display:flex;flex-direction:column;gap:1px;font-size:12.5px;color:var(--t1)}
.pb-rl b{font-weight:500}
.pb-rl small{font-size:11.5px;color:var(--t3);line-height:1.4}
.pb-rr{display:flex;align-items:center;gap:6px;flex:none;color:var(--t2);font-size:12px}
.pb-cards{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.pb-card{border-radius:12px;border:1px solid var(--line2);padding:12px;display:flex;flex-direction:column;gap:6px;font-size:12.5px;color:var(--t2)}
.pb-card.on{border-color:var(--t1);box-shadow:inset 0 0 0 1px var(--t1);color:var(--t1)}
.pb-card.off{opacity:.6}
.pb-card b{font-weight:500;color:var(--t1)}
.pb-card small{font-size:11.5px;color:var(--t3);line-height:1.4}
.pb-card .ic.lg{width:22px;height:22px;color:var(--t2)}
.pb-prog{height:6px;border-radius:3px;background:var(--sel);overflow:hidden;min-width:100px;flex:1}
.pb-prog>i{display:block;height:100%;background:var(--t2);border-radius:3px}
.pb-log{background:var(--raise);border-radius:10px;padding:8px 12px;font:11.5px/1.65 var(--mono);color:var(--t2);display:flex;flex-direction:column}
.pb-log b{font-weight:400;color:var(--t1)}
.pb-log .bad{color:var(--red)}
.pb-drawer{position:absolute;left:0;right:0;bottom:0;background:var(--main);border-top:1px solid var(--line2);border-radius:14px 14px 0 0;box-shadow:0 -10px 30px rgba(0,0,0,.10);display:flex;flex-direction:column;z-index:3}
.pb-dtabs{display:flex;gap:2px;padding:8px 10px 0;overflow:hidden}
.pb-dtabs{align-items:center}
.pb-dtabs>span:not(.pb-sp):not(.icb){display:inline-grid;place-items:center;width:30px;height:28px;border-radius:8px;color:var(--t3)}
.pb-dn{font-size:12.5px;font-weight:500;color:var(--t1);margin-right:6px}
.pb-dtabs>span.on{background:var(--sel);color:var(--t1)}
.pb-dc{padding:8px 14px 12px;display:flex;flex-direction:column;gap:2px}
.pb-float{position:absolute;width:236px;height:476px;border-radius:16px;background:var(--main);box-shadow:0 18px 50px rgba(0,0,0,.22),0 0 0 1px var(--line2);display:flex;flex-direction:column;overflow:hidden;z-index:4}
.pb-fh{display:flex;align-items:center;gap:6px;height:36px;padding:0 6px 0 12px;border-bottom:1px solid var(--line);font-size:12.5px;color:var(--t1);flex:none;cursor:grab}
.pb-fh .pb-sp{flex:1}
.pb-grip{position:absolute;right:2px;bottom:2px;width:14px;height:14px;border-right:2px solid var(--t3);border-bottom:2px solid var(--t3);border-radius:0 0 8px 0;opacity:.7}
.pb-3d{position:relative;flex:1;min-height:0;display:grid;place-items:center;overflow:hidden;perspective:700px}
.pb-3d .pb-phone{transform:rotateY(-24deg) rotateX(8deg);box-shadow:20px 20px 30px rgba(0,0,0,.18)}
.pb-fold{display:flex;gap:2px;transform:rotateY(-14deg)}
.pb-fold .pb-phone{width:120px;transform:none;box-shadow:none}
.pb-ring{position:absolute;inset:6px;border-radius:12px;border:1px dashed var(--line2);pointer-events:none}
.pb-snap{display:flex;align-items:center;gap:10px;border-radius:12px;background:var(--raise);padding:8px 10px;font-size:12px;color:var(--t2);min-width:0}
.pb-snap .pbth{width:56px;height:38px;border-radius:7px;background:var(--bg);box-shadow:0 0 0 1px var(--line2);flex:none;overflow:hidden;position:relative}
.pb-snap .pbth:before{content:"";position:absolute;left:0;right:0;top:0;height:8px;background:var(--sel)}
.pb-snap .pbtx{flex:1;min-width:0;display:flex;flex-direction:column;gap:1px}
.pb-snap .pbtx b{font-weight:500;color:var(--t1);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.pb-snap .pbtx small{font-size:11.5px;color:var(--t3);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.pb-snap.pbwrap .pbtx small,.pb-snap.pbwrap .pbtx b{white-space:normal;overflow:visible}
.pb-scrim{position:absolute;inset:0;background:color-mix(in srgb,var(--t1) 28%,transparent);z-index:6;display:grid;place-items:center}
.pb-win{position:absolute;border-radius:12px;background:var(--main);box-shadow:0 0 0 2px var(--t1),0 12px 34px rgba(0,0,0,.25);overflow:hidden;display:flex;flex-direction:column}
.pb-win .t{height:26px;background:var(--raise);display:flex;align-items:center;gap:5px;padding:0 9px}
.pb-win .t i{width:8px;height:8px;border-radius:50%;background:var(--line2)}
.pb-hint{position:absolute;left:50%;transform:translateX(-50%);bottom:30px;background:var(--btn);color:var(--btnt);border-radius:10px;padding:8px 14px;font-size:12.5px;z-index:7;display:flex;gap:10px;align-items:center}
.pb-hint kbd{background:color-mix(in srgb,var(--btnt) 18%,transparent);border-radius:5px;padding:1px 6px;font:11px var(--mono);color:var(--btnt)}
.pb-flash{position:absolute;inset:0;background:var(--bg);opacity:.35;z-index:6;pointer-events:none}
.pb-keys{display:inline-flex;gap:5px}
.pb-keys kbd{min-width:24px;height:24px;border-radius:7px;background:var(--raise);box-shadow:0 1px 0 var(--line2);display:inline-grid;place-items:center;padding:0 6px;font:12px var(--sans);color:var(--t1)}
.pb-keys.rec kbd{box-shadow:0 0 0 2px var(--t1)}
.pb-zoom{display:inline-flex;align-items:center;gap:2px}
.pb-zoom span{display:inline-grid;place-items:center;min-width:26px;height:26px;border-radius:7px;color:var(--t2)}
.pb-zoom span.v{min-width:46px;color:var(--t1)}
.pb-sub{position:absolute;background:var(--main);border-radius:12px;padding:5px;box-shadow:0 10px 30px rgba(0,0,0,.14),0 0 0 1px var(--line2);display:flex;flex-direction:column;gap:1px;z-index:6;font-size:12.5px;width:178px}
.pb-two{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);flex:1;min-height:0}
.pb-two>*{min-width:0;position:relative;display:flex;flex-direction:column;min-height:0}
.pb-two>*+*{border-left:1px solid var(--line)}
.pb-win2{position:absolute;right:34px;top:96px;width:300px;height:360px;border-radius:12px;background:var(--main);box-shadow:0 18px 50px rgba(0,0,0,.22),0 0 0 1px var(--line2);display:flex;flex-direction:column;overflow:hidden;z-index:4}
.pb-site{margin:10px;border-radius:10px;box-shadow:0 0 0 1px var(--line);flex:1;min-height:0;display:flex;flex-direction:column;overflow:hidden;background:var(--bg)}
.pb-toast{position:absolute;right:14px;bottom:14px;background:var(--main);border-radius:12px;padding:9px 12px;box-shadow:0 10px 30px rgba(0,0,0,.14),0 0 0 1px var(--line2);display:flex;align-items:center;gap:9px;font-size:12.5px;color:var(--t1);z-index:8}
"""
