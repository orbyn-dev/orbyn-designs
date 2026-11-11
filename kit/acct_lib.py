"""Helpers for the Account and sync frames of Engineer Designs (Settings › Account, sign-in, sign-up, two-factor, new-device approval, change password,
sync line and popover, devices, sign-out). Used by fix_account_sync.py. Every class added here starts with ac-. Colours are tokens."""
import re
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parity_d_lib import (Base, svg, balanced, pick, left_bar, project_tree, frame, ph_variant, ex, chip, btn, banner,  # noqa: E402,F401
                          thread, you, say, section_of)
from parity_a_lib import Tpl, back_ph, list_ph, srow, grp, ic  # noqa: E402,F401
from parity_d_term import dlg  # noqa: E402,F401
from parity_d_settings import tgl, tin, sel, seg3, fld, tall  # noqa: E402,F401

AC_CSS = """
/* Account and sync */
.ac-card{display:flex;flex-direction:column;gap:12px;max-width:420px;padding:18px 20px;border-radius:16px;background:var(--main);box-shadow:0 0 0 1px var(--line2)}
.ac-card h4{margin:0;font-size:16px;font-weight:500;color:var(--t1)}
.ac-card p{margin:0;font-size:12.5px;line-height:1.5;color:var(--t3)}
.ac-card .ac-acts{display:flex;gap:8px;align-items:center;flex-wrap:wrap}
.ac-card .ac-sub{font-size:12px;color:var(--t3)}
.ac-wide{max-width:520px}
.ac-lnk{color:var(--t2);text-decoration:underline;text-underline-offset:2px;font-size:12.5px}
.ac-lnks{display:flex;gap:6px 14px;flex-wrap:wrap;font-size:12.5px;color:var(--t3);align-items:center}
.ac-note{display:flex;gap:10px;align-items:flex-start;padding:10px 12px;border-radius:12px;background:var(--raise);font-size:12.5px;line-height:1.5;color:var(--t2)}
.ac-note .ic{flex:none;margin-top:2px;color:var(--t3)}
.ac-note b{font-weight:500;color:var(--t1)}
.ac-note.warn{box-shadow:inset 0 0 0 1px var(--line2)}
.ac-err{display:flex;gap:8px;align-items:flex-start;font-size:12.5px;line-height:1.45;color:var(--red)}
.ac-err .ic{flex:none;margin-top:1px}
.ac-fld-err .tin{box-shadow:inset 0 0 0 1px var(--red);border-color:var(--red)}
.ac-code{height:44px;font:500 19px var(--mono);letter-spacing:.14em;justify-content:center;width:100%}
.ac-code.bad{box-shadow:inset 0 0 0 1px var(--red);border-color:var(--red)}
.ac-code .ph{color:var(--t3)}
.ac-pair{display:flex;flex-direction:column;align-items:center;gap:4px;padding:14px;border-radius:12px;background:var(--raise)}
.ac-pair b{font:500 26px var(--mono);letter-spacing:.12em;color:var(--t1)}
.ac-pair span{font-size:12px;color:var(--t3)}
.ac-prog{display:flex;flex-direction:column;gap:6px}
.ac-bar{height:6px;border-radius:3px;background:var(--sel);overflow:hidden}
.ac-bar>i{display:block;height:100%;background:var(--t2);border-radius:3px}
.ac-prog small{font-size:12px;color:var(--t3);display:flex;justify-content:space-between;gap:8px}
.ac-id{display:flex;align-items:center;gap:12px;padding:6px 0}
.ac-avb{width:40px;height:40px;border-radius:50%;background:var(--line2);color:var(--t1);display:grid;place-items:center;font-size:14px;font-weight:500;flex:none}
.ac-avs{width:22px;height:22px;border-radius:50%;background:var(--line2);color:var(--t1);display:grid;place-items:center;font-size:10px;font-weight:500;flex:none}
.ac-foot{display:flex;align-items:center;gap:2px;height:36px;padding:0 4px 0 4px}
.ac-me{display:flex;align-items:center;gap:8px;flex:1;min-width:0;height:32px;padding:0 6px;border-radius:8px;color:var(--t2);font-size:12.5px;white-space:nowrap}
.ac-me.on{background:var(--sel);color:var(--t1)}
.ac-me .ac-st{display:inline-flex;align-items:center;gap:6px;min-width:0;overflow:hidden;text-overflow:ellipsis}
.ac-me .ac-st.warn{color:var(--t1)}
.ac-me .ac-st.bad{color:var(--red)}
.ac-d{width:7px;height:7px;border-radius:50%;flex:none;display:inline-block}
.ac-d.amber{background:var(--amber)}
.ac-d.red{background:var(--red)}
.ac-pop{position:absolute;z-index:6;width:304px;background:var(--main);border-radius:14px;box-shadow:0 12px 36px rgba(0,0,0,.16),0 0 0 1px var(--line2);padding:12px 14px;display:flex;flex-direction:column;gap:10px;font-size:12.5px;color:var(--t2)}
.app[data-th="dark"] .ac-pop,.app[data-th="dim"] .ac-pop{box-shadow:0 12px 36px rgba(0,0,0,.6),0 0 0 1px var(--line2)}
.ac-pop h5{margin:0;font-size:13.5px;font-weight:500;color:var(--t1)}
.ac-pop .ac-big{display:flex;align-items:center;gap:8px;font-size:14px;color:var(--t1);font-weight:500}
.ac-pop .ac-acts{display:flex;gap:6px;flex-wrap:wrap}
.ac-pop .ac-sub{font-size:12px;color:var(--t3);line-height:1.45}
.ac-zone{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:2px 10px;align-items:center;padding:8px 0;border-top:1px solid var(--line)}
.ac-zone b{font-weight:500;color:var(--t1)}
.ac-zone small{grid-column:1/-1;color:var(--t3);font-size:12px;line-height:1.4}
.ac-zone.later{opacity:.9}
.ac-dev{display:grid;grid-template-columns:28px minmax(0,1fr) auto 28px;gap:12px;align-items:center;min-height:56px;border-top:1px solid var(--line);padding:8px 0}
.ac-dev b{font-weight:500;color:var(--t1);display:block}
.ac-dev small{display:block;color:var(--t3);font-size:12px;line-height:1.4}
.ac-dev .ac-di{width:28px;height:28px;border-radius:8px;background:var(--raise);display:grid;place-items:center;color:var(--t2)}
.ac-dev.act{grid-template-columns:28px minmax(0,1fr) auto auto}
.ac-dev.wait{background:var(--raise);border-radius:12px;padding:8px 10px;border-top:0;margin-top:6px}
.ac-tag{display:inline-flex;align-items:center;height:20px;padding:0 8px;border-radius:999px;background:var(--raise);color:var(--t2);font-size:11.5px;white-space:nowrap}
.ac-tag.me{background:var(--sel);color:var(--t1)}
.ac-sk{display:flex;flex-direction:column;gap:14px;padding:6px 0}
.ac-sk i{display:block;height:10px;border-radius:5px;background:var(--sel)}
.ac-sk .ac-skr{display:flex;align-items:center;gap:12px}
.ac-sk .ac-skr i:first-child{flex:1}
.ac-merge{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,1fr) minmax(0,1fr) auto;gap:12px;align-items:center;min-height:52px;border-top:1px solid var(--line);padding:6px 4px}
.ac-merge.h{min-height:26px;color:var(--t3);font-size:11.5px;border-top:0}
.ac-merge b{font-weight:400;color:var(--t1)}
.ac-merge small{display:block;color:var(--t3);font-size:12px}
.ac-merge:last-child{border-bottom:1px solid var(--line)}
.ac-list{margin:0;padding:0 0 0 18px;display:flex;flex-direction:column;gap:3px;font-size:12.5px;color:var(--t2);line-height:1.5}
.ac-two{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:12px}
.ac-two>div{display:flex;flex-direction:column;gap:6px;padding:10px 12px;border-radius:12px;background:var(--raise);font-size:12.5px;color:var(--t2)}
.ac-two b{font-weight:500;color:var(--t1)}
.ac-two ul{margin:0;padding:0 0 0 16px;display:flex;flex-direction:column;gap:2px;line-height:1.45}
.ac-tbc{margin-left:auto;display:flex;align-items:center;gap:4px}
.ac-tbc .tbi.on{background:var(--sel);color:var(--t1)}
.ac-tbc .tbi.warn{color:var(--t1)}
.ac-steps{display:flex;gap:6px;align-items:center;font-size:12px;color:var(--t3)}
.ac-opt{display:flex;gap:10px;align-items:flex-start;padding:10px 12px;border-radius:12px;box-shadow:inset 0 0 0 1px var(--line2);font-size:12.5px;color:var(--t2);line-height:1.45}
.ac-opt.on{box-shadow:inset 0 0 0 1.5px var(--t1);color:var(--t1)}
.ac-opt b{font-weight:500;color:var(--t1);display:block}
.ac-rad{width:16px;height:16px;border-radius:50%;box-shadow:inset 0 0 0 1.5px var(--t3);flex:none;margin-top:1px}
.ac-opt.on .ac-rad{box-shadow:inset 0 0 0 5px var(--t1)}
"""


# ------------------------------------------------------------------ the sidebar footer (signed in): avatar + sync status + Settings
def foot_state(state):
    """(icon html, text, css class) for the sync status next to the avatar."""
    spin = '<i class="spin" aria-label="Syncing"></i>'
    return {
        'ok': (ic('i-check2', 'ic xs'), 'Synced', ''),
        'syncing': (spin, 'Syncing…', ''),
        'offline': (ic('i-cloudoff', 'ic xs'), 'Offline · 3 waiting', ''),
        'paused': (ic('i-pause', 'ic xs'), 'Paused', ''),
        'conflict': ('<i class="ac-d amber" aria-hidden="true"></i>', 'Review changes', 'warn'),
        'error': (ic('i-alert', 'ic xs'), 'Couldn’t sync', 'bad'),
    }[state]


def foot_html(state='ok', open_=False, settings_on=False, initials='SR'):
    i, t, c = foot_state(state)
    return ('<div class="ac-foot" style="margin-top:auto"><div class="ac-me%s" role="button" aria-haspopup="dialog" aria-expanded="%s" aria-label="Account and sync: %s">'
            '<span class="ac-avs" aria-hidden="true">%s</span><span class="ac-st %s">%s%s</span></div>'
            '<span class="icb%s" role="button" aria-label="Settings" title="Settings">%s</span></div>'
            % (' on' if open_ else '', 'true' if open_ else 'false', t, initials, c, i, t, ' on' if settings_on else '', svg('i-gear', 'ic')))


FOOT_PAT = re.compile(r'<div class="nav(?: on)?" style="margin-top:auto">(?:(?!</div>).)*?Settings</div>', re.S)


def with_footer(html, state='ok', open_=False, settings_on=False):
    """Replace the plain Settings row at the bottom of the left bar with the signed-in footer."""
    out, n = FOOT_PAT.subn(lambda m: foot_html(state, open_, settings_on), html, count=1)
    assert n == 1, 'footer row not found'
    return out


def popover(inner, left=10, bottom=48, width=304):
    return '<div class="ac-pop" role="dialog" aria-label="Sync" style="left:%dpx;bottom:%dpx;width:%dpx">%s</div>' % (left, bottom, width, inner)


# ------------------------------------------------------------------ small building blocks
def ac_card(title, *parts, sub='', cls=''):
    return '<div class="ac-card %s"><h4>%s</h4>%s%s</div>' % (cls, title, ('<p>%s</p>' % sub) if sub else '', ''.join(parts))


def acts(*parts):
    return '<div class="ac-acts">%s</div>' % ''.join(parts)


def lnks(*parts):
    return '<div class="ac-lnks">%s</div>' % ' · '.join(parts)


def lnk(t):
    return '<span class="ac-lnk" role="link" tabindex="0">%s</span>' % t


def err(t, icon='i-alert'):
    return '<div class="ac-err" role="alert">%s<span>%s</span></div>' % (ic(icon, 'ic sm'), t)


def note(t, icon='i-info', cls=''):
    return '<div class="ac-note %s">%s<div>%s</div></div>' % (cls, ic(icon, 'ic sm'), t)


def field(label, ctl, small='', bad=False, errtxt=''):
    return ('<div class="pd-fld%s"><span>%s</span>%s%s%s</div>'
            % (' ac-fld-err' if bad else '', label, ctl, ('<small>%s</small>' % small) if small else '', ('<small class="pd-err">%s</small>' % errtxt) if errtxt else ''))


def pw(n=10):
    return '•' * n


def bar(pct, left='', right=''):
    return ('<div class="ac-prog"><div class="ac-bar" role="progressbar" aria-valuenow="%d" aria-valuemin="0" aria-valuemax="100"><i style="width:%d%%"></i></div>'
            '<small><span>%s</span><span>%s</span></small></div>' % (pct, pct, left, right))


def dev_row(name, platform, app, sub, this=False, wait=False, icon='i-laptop', menu=True, actions=''):
    tags = ('<span class="ac-tag me">This device</span>' if this else '') + '<span class="ac-tag">%s</span>' % app
    if actions:
        m = '<span style="display:flex;gap:6px">%s</span>' % actions
    else:
        m = ('<span class="icb" role="button" aria-label="Device menu" title="Device menu">%s</span>' % svg('i-more', 'ic')) if menu else '<span></span>'
    cls = 'ac-dev%s%s' % (' wait' if wait else '', ' act' if actions else '')
    return ('<div class="%s"><span class="ac-di">%s</span><div><b>%s</b><small>%s</small><small>%s</small></div>'
            '<span style="display:flex;gap:6px;flex-wrap:wrap;justify-content:flex-end">%s</span>%s</div>'
            % (cls, svg(icon, 'ic'), name, platform, sub, tags, m))
