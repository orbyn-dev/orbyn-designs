#!/usr/bin/env python3
"""Engine host (Planned): 26 new frames, prefix enginehost-, drawn for the T3 sync sprint (group 2).

Sources read (orbyn-engineering origin/main, read only): docs/engine-host-protocol.md (Eng 3; status Planned, host skeleton H1, only the `fake` family exists), docs/engine-run-contract.md,
output/harness-crew/plan-t3-sync-2026-11-21.md sections 1.3 and 2, brief-2026-11-21-sdk-sprint.md. T3 Code (MIT) was read for what each state does, never for its look.
Nothing here is built: every frame is Planned. The protocol doc gives: hello (protocol, host version, family, sdk name and version, capabilities), a 10 s hello timeout (30 s for the first
start after an install or update), restart backoff 1 s doubling to 30 s reset after 60 s of uptime, five restarts in five minutes marks the family unavailable until the person asks, the
sentences "The engine host stopped. Your work in the project is kept; send your message again." and "The engine host does not match this app version" (with the two numbers), the error shape
(name, message, code, status, kind, stack, cause nested up to 8, "[Circular error cause]"), the closed `kind` set, and that the stack is stored in diagnostics only. The credential opt-in and
the sign-in states come from plan section 1.3 (keychain only, never plaintext, never sent anywhere but the vendor, per-engine opt-in) and have no protocol; they are Planned and need the
owner's sign-off on the credentials rule.

Frames are cloned from existing ones so tokens, chips, rows, dialogs and notices are the app's own: provider-list / provider-list-narrow / provider-cursor (Settings > Providers),
provider-cursor-signout (dialog), s-x-provider-states (small windows), thread-run-session-lost and its narrow twin (run failed notice, Resend, red line), approval (approval card),
s-x-maint-diagnostics (Recent problems). Frames are inserted after provider-picker-narrow; one TOC link each; screen count +26.
Run: python3 kit/fix_engineer_engine_host.py. Idempotent: does nothing when enginehost-states is already in the page; all-or-none.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
src = open(PATH, encoding='utf-8').read()
if '<section id="enginehost-states">' in src:
    assert src.count('<section id="enginehost-') == 26, 'partial insert'
    print('engine host frames already present: nothing to do')
    sys.exit(0)
assert '<section id="enginehost-' not in src


def sec(i):
    m = re.search(r'<section id="%s">.*?</section>' % re.escape(i), src, re.S)
    assert m, i
    return m.group(0)


def sub(text, old, new, count):
    if text.count(old) != count:
        sys.exit('expected %d of %r, found %d' % (count, old[:90], text.count(old)))
    return text.replace(old, new)


# ---------------------------------------------------------------- small parts
def ic(name, cls='ic sm', style=''):
    return '<svg class="%s" aria-hidden="true"%s><use href="#i-%s"/></svg>' % (cls, (' style="%s"' % style) if style else '', name)


def chip(kind, text, spin=False):
    lead = '<i class="spin" aria-hidden="true"></i>' if spin else '<i class="sd"></i>'
    return '<span class="st %s">%s%s</span>' % (kind, lead, text)


PLANNED = '<span class="st planned">Planned</span>'
PLANNED_INLINE = '<span class="st planned" style="vertical-align:middle;margin:0 2px"><i class="sd"></i>Planned</span>'


def pl(letter):
    return '<span class="pl" style="background:var(--sel);color:var(--t1)">%s</span>' % letter


def ghost(text, icon=None, sm=True, rot=False):
    return '<span class="ghost%s" role="button">%s%s</span>' % (' sm' if sm else '', ic(icon, 'ic sm', 'transform:rotate(180deg)' if rot else '') if icon else '', text)


def btn(text, icon=None):
    return '<span class="btn" role="button">%s%s</span>' % (ic(icon) if icon else '', text)


def srow(title, small, right=''):
    return '<div class="srow"><div class="lab2"><b>%s</b><small>%s</small></div>%s</div>' % (title, small, right)


def mono(t):
    return '<span class="mono">%s</span>' % t


def hrow(letter, name, small, chips, action=''):
    return ('<div class="tr" style="grid-template-columns:28px minmax(0,1fr) auto auto"><span>' + pl(letter) + '</span><span><b style="font-weight:400;color:var(--t1)">' + name +
            '</b><br><small class="t3" style="font-size:12px">' + small + '</small></span><span style="display:flex;gap:6px;flex-wrap:wrap;justify-content:flex-end">' + chips +
            '</span><span>' + action + '</span></div>')


def grp(text):
    return '<div class="grp" style="padding:18px 0 4px">%s</div>' % text


def banner(kind, icon, text, end=''):
    return '<div class="banner %s" style="margin:6px 0">%s<div>%s</div><div class="end">%s</div></div>' % (kind, ic(icon), text, end)


# the host states: (label, chip kind, spin, one line the row shows)
HOST = {
    'notstarted': ('Not started', '', False),
    'starting': ('Starting', 'info', True),
    'running': ('Running', 'ok', False),
    'stopped': ('Stopped', '', False),
    'crashed': ('Crashed', 'err', False),
    'restarting': ('Restarting', 'info', True),
    'cantstart': ('Can’t start', 'err', False),
    'mismatch': ('Version mismatch', 'err', False),
    'notused': ('Not used', '', False),
}


def hchip(k):
    label, kind, spin = HOST[k]
    return chip(kind, label, spin)


# ---------------------------------------------------------------- shells cloned from existing frames
def head_of(t):
    return t[:t.find('<div class="stage">')]


def settings_frame(base_id, fid, title, desc, inner, height=None, scrim=None, ph=None):
    """Settings window cloned from base_id: everything before .r is kept; .r is rebuilt from `inner` (the ph + pad)."""
    t = sec(base_id)
    tail = '</div></div></div></main></div></div></div></section>'
    assert t.endswith(tail), base_id
    k = t.find('<div class="r">')
    assert k > 0 and t.count('<div class="r">') == 1
    pre = t[len('<section id="%s">' % base_id):k]
    pre = pre[pre.find('<div class="stage">'):]
    if height:
        pre = re.sub(r'height:\d+px', 'height:%dpx' % height, pre, count=1)
    out = '<section id="%s"><h2>%s</h2><p>%s</p>' % (fid, title, desc) + pre + '<div class="r">' + inner + tail
    if scrim:
        cut = len(out) - len('</div></div></section>')
        out = out[:cut] + scrim + out[cut:]
    return out


def ph_list(title='Providers'):
    return ('<div class="ph"><h3 style="font-size:18px">' + title + '</h3><span class="acts"><span class="icb" role="button" aria-label="Close settings" title="Close settings">' +
            ic('x', 'ic') + '</span></span></div>')


def ph_detail(name, chips=''):
    return ('<div class="ph"><span class="t3" style="font-size:12.5px;display:inline-flex;align-items:center;gap:4px">' + ic('left') + 'Providers</span><h3 style="font-size:18px">' + name +
            '</h3>' + chips + '<span class="acts"><span class="icb" role="button" aria-label="Close settings" title="Close settings">' + ic('x', 'ic') + '</span></span></div>')


def pad(content):
    return '<div class="pad" style="gap:0px">' + content + '</div>'


def dlg(h, p, acts, width=400):
    return '<div class="scrim"><div class="dlg" style="width:%dpx"><h4>%s</h4><p>%s</p><div class="acts">%s</div></div></div>' % (width, h, p, acts)


# thread windows
ALERT_START = '<div role="alert"'
LINE_START = '<div style="display:flex;align-items:center;gap:10px;padding:10px 14px;border-radius:12px;background:var(--red-bg);font-size:13px;margin:0 28px 8px'
OCT = ('<svg class="ic" aria-hidden="true" viewBox="0 0 24 24" style="flex:none;margin-top:2px;width:16px;height:16px;color:var(--red)"><path d="M12 16h.01"/><path d="M12 8v4"/>'
       '<path d="M15.312 2a2 2 0 0 1 1.414.586l4.688 4.688A2 2 0 0 1 22 8.688v6.624a2 2 0 0 1-.586 1.414l-4.688 4.688a2 2 0 0 1-1.414.586H8.688a2 2 0 0 1-1.414-.586l-4.688-4.688A2 2 0 0 1 2 15.312V8.688a2 2 0 0 1 .586-1.414l4.688-4.688A2 2 0 0 1 8.688 2z"/></svg>')
CIRC = '<svg class="ic" aria-hidden="true" viewBox="0 0 24 24" style="flex:none;width:14px;height:14px;color:var(--red)"><circle cx="12" cy="12" r="10"/><path d="M12 8v4"/><path d="M12 16h.01"/></svg>'
RESEND_ICON = '<svg class="ic" aria-hidden="true" viewBox="0 0 24 24" style="width:12px;height:12px"><path d="M3 12a9 9 0 1 0 9-9 9.75 9.75 0 0 0-6.74 2.74L3 8"/><path d="M3 3v5h5"/></svg>'
QUIET = ('display:inline-flex;align-items:center;justify-content:center;gap:6px;height:28px;padding:0 10px;border:1px solid transparent;border-radius:9px;background:transparent;'
         'color:var(--t1);font-size:13px;font-weight:500;line-height:20px;white-space:nowrap')


def quiet(label, icon_svg=''):
    return '<span role="button" tabindex="0" aria-label="%s" style="%s">%s%s</span>' % (label, QUIET, icon_svg, label)


def details_toggle(open_):
    chev = ic('down', 'ic sm', 'width:12px;height:12px' + (';transform:rotate(180deg)' if open_ else ''))
    return quiet('Hide details' if open_ else 'Show details', chev)


def notice(title, msg, extra='', actions=''):
    return ('<div role="alert" style="display:flex;gap:8px;padding:10px 14px;border-radius:12px;background:var(--red-bg);font-size:13px;overflow-wrap:anywhere">' + OCT +
            '<div style="display:flex;flex-direction:column;gap:4px;align-items:flex-start;min-width:0;flex:1"><b style="color:var(--red);font-weight:500">' + title + '</b><span>' + msg + '</span>' +
            extra + ('<span style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin-top:2px">' + actions + '</span>' if actions else '') + '</div></div>')


def redline(text, right=None):
    right = right if right is not None else '<span class="icb" role="button" aria-label="Dismiss error">' + ic('x') + '</span>'
    return ('<div style="display:flex;align-items:center;gap:10px;padding:10px 14px;border-radius:12px;background:var(--red-bg);font-size:13px;margin:0 28px 8px;max-width:660px">' + CIRC +
            '<span style="flex:1;min-width:0">' + text + '</span>' + right + '</div>')


def status_line(inner):
    return '<div class="status" style="padding:2px 0 0 2px;flex-wrap:wrap;row-gap:4px">' + inner + '</div>'


def thread_frame(narrow, fid, title, desc, col_after_you2, line_html, failed_two=True, height=None):
    """Thread window cloned from thread-run-session-lost (or its narrow twin): the transcript from 'Now run the redirect tests.' on and the red line are replaced."""
    base = 'thread-run-session-lost-narrow' if narrow else 'thread-run-session-lost'
    t = sec(base)
    a = t.find(ALERT_START)
    b = t.find(LINE_START)
    c = t.find('<div class="ecomp">')
    assert 0 < a < b < c
    old_alert = t[a:b]
    assert old_alert.endswith('Resend</span></span></div></div></div></div>'), old_alert[-80:]
    pre = t[len('<section id="%s">' % base):]
    pre = pre[pre.find('<div class="stage">'):]
    a2 = pre.find('<div class="you">Now run the redirect tests.</div>')
    b2 = pre.find(LINE_START)
    c2 = pre.find('<div class="ecomp">')
    assert 0 < a2 < pre.find(ALERT_START) < b2 < c2
    out = '<section id="%s"><h2>%s</h2><p>%s</p>' % (fid, title, desc) + pre[:a2] + col_after_you2 + '</div></div>' + line_html + pre[c2:]
    # the sidebar: this run and a second thread on the same host both failed
    if height:
        if narrow:
            out = sub(out, 'style="width:800px"', 'style="width:800px;height:%dpx"' % height, 1)
        else:
            out = sub(out, '<div class="app uni has-side">', '<div class="app uni has-side" style="height:%dpx">' % height, 1)
    if failed_two and not narrow:
        out = sub(out, '<div class="nav sub"><span class="nm">Project icon picker</span><span class="n"><span class="dot amber"></span></span></div>',
                  '<div class="nav sub"><span class="nm">Project icon picker</span><span class="n" style="color:var(--red)">failed</span></div>', 1)
    return out


def step(icon_name, text, extra='', red=False):
    return '<div class="step">' + ic(icon_name, 'ic sm', 'color:var(--red)' if red else '') + text + extra + '</div>'


CRASH_MSG = 'The engine host stopped. Your work in the project is kept; send your message again.'
RUN_STEPS = '<div class="steps">' + step('term', 'Ran <span class="t2">npm test</span>', '<span class="t3" style="margin-left:8px;font-size:12px">stopped when the engine host stopped</span>', red=True) + '</div>'
RESEND = quiet('Resend', RESEND_ICON)


# ---------------------------------------------------------------- frames
frames = []


def add(fid, title, desc, html):
    assert html.startswith('<section id="%s">' % fid) and html.endswith('</section>') and html.count('<section') == 1, fid
    title = re.search(r'<h2>(.*?)</h2>', html).group(1)
    frames.append((fid, title, html))


def mini(label, content, h=330):
    return ('<div class="app" style="width:auto;height:%dpx;grid-template-rows:minmax(0,1fr)"><main class="emain flat"><div class="ecol"><div class="ph" style="padding:14px 20px 4px">'
            '<span class="t3" style="font-size:12px">%s</span><span class="st planned" style="margin-left:auto">Planned</span></div><div class="pad" style="padding:0 20px 14px;gap:0">%s</div></div></main></div>' % (h, label, content))


def minis(fid, title, desc, cards, cols=3, h=330):
    html = ('<section id="%s"><h2>%s</h2><p>%s</p><div class="stage"><div style="display:grid;grid-template-columns:repeat(%d,minmax(300px,1fr));gap:14px;width:100%%">' % (fid, title, desc, cols) +
            ''.join(mini(l, c, h) for l, c in cards) + '</div></div></section>')
    add(fid, title, desc, html)


PLAN_NOTE = ('<div class="pa-cap" style="padding-top:10px">' + PLANNED + ' The engine host is not built yet: only its skeleton and a fake family exist, so nothing on this page is in the app today.</div>')

# ---- 1 states table (what each label means)
STATES = [
    ('notstarted', 'No thread has needed it yet. Orbyn starts it with the first thread that uses it.'),
    ('starting', 'Orbyn started the host and is waiting for it to say hello. It has 10 seconds; the first start after an install or update has 30.'),
    ('running', 'It said hello and is ready. The row shows its version and since when it has been running.'),
    ('stopped', 'Orbyn stopped it because nothing was using it. It starts again with the next thread. This is not a problem.'),
    ('crashed', 'The host exited. Every thread running on it failed with a message, and Orbyn is about to restart it.'),
    ('restarting', 'Waiting to start it again: 1 second, then twice as long each time, up to 30. The row says which try this is and when the next one is.'),
    ('cantstart', 'It would not start, or stopped five times in five minutes. Orbyn stopped trying and keeps the last error. Try again starts it by hand.'),
    ('mismatch', 'The host speaks a different protocol number than this app. Orbyn refuses it and runs nothing on it. The app and the host ship together.'),
    ('notused', 'This engine runs through its own program on this computer, so no host is needed here.'),
]
rows = ''.join('<div class="tr" style="grid-template-columns:200px minmax(0,1fr);align-items:start;padding:8px 4px"><span>' + hchip(k) + '</span><span>' + d + '</span></div>' for k, d in STATES)
add('enginehost-states', '', '', settings_frame(
    'provider-states', 'enginehost-states', 'Settings · Providers: engine host states (Planned)',
    'Planned. The nine labels an engine host row can carry, with what each promises. They reuse the Provider states chips: green only for Running, blue for waiting on its own, red for what failed, plain for the rest. '
    'Amber is not used: nothing here needs you in a hurry except Can’t start and Version mismatch, which are red. One host runs per engine family, per instance where the engine reads process-wide settings (Claude Code · Personal and Work are two). '
    'Source: engine host protocol, Handshake and Crash and recovery.',
    ph_list('Engine host states') + pad('<div class="tbl">' + rows + '</div>' + PLAN_NOTE)))

# ---- 2/3 the Providers page with the engine host group
LIST_ROWS = [
    ('C', 'Claude Code · Personal', 'Host 0.1.0 · protocol 1 · since 09:12', 'running', ''),
    ('C', 'Claude Code · Work', 'Stopped 20 minutes ago because nothing was using it. Starts with the next thread.', 'stopped', ''),
    ('Cu', 'Cursor', 'One host for every Cursor thread · since 09:30', 'running', ''),
    ('O', 'OpenCode', 'Waiting for the host to say hello', 'starting', ''),
    ('M', 'Muse', 'Starts with the first thread that uses it.', 'notstarted', ''),
    ('X', 'Codex', 'Restart 3 of 5 · next try in 4 s', 'restarting', ''),
    ('A', 'ACP agents', 'Stopped 5 times in 5 minutes. Last error: the host did not say hello within 10 seconds.', 'cantstart', ghost('Try again')),
    ('Pi', 'Pi', 'The engine host does not match this app version. Host protocol 2, app protocol 1.', 'mismatch', ''),
]
host_group = (grp('Engine host ' + PLANNED_INLINE) + '<div class="pa-cap" style="padding:0 0 6px">One helper program runs each engine family. Orbyn starts it, stops it when it is idle and restarts it if it crashes.</div>' +
              '<div class="tbl">' + ''.join(hrow(l, n, s, hchip(k), a) for l, n, s, k, a in LIST_ROWS) + '</div>')


def providers_inner(narrow):
    return (ph_list() + pad(
        banner('info', 'info', 'Orbyn lists an engine when it finds its program on this computer. A label says what Orbyn has seen work on a real install and what it has not; “Not verified” is not a promise that a feature works.') +
        grp('In use') + '<div class="tbl">' +
        hrow('C', 'Claude Code · Personal', '2.1.318', chip('ok', 'Ready'), ghost('Open')) +
        hrow('C', 'Claude Code · Work', '2.1.318', chip('ok', 'Ready'), ghost('Open')) +
        hrow('X', 'Codex', '0.166.0', chip('ok', 'Ready'), ghost('Open')) + '</div>' + host_group))


add('enginehost-list', '', '', settings_frame(
    'provider-list', 'enginehost-list', 'Settings · Providers: the engine host group (Planned)',
    'Planned. A new group at the end of the Providers page, one row per engine family: the state chip and one line that says what it is doing. Seen here: Running with its version and start time, Stopped when idle (starts again by itself), '
    'Starting, Not started, Restarting with the try and the next try, Can’t start with the last error and Try again, and Version mismatch with both protocol numbers. '
    'Try again is the only action: the protocol restarts crashed hosts by itself and stops idle ones, and only a family marked unavailable waits for the person. Nothing in the engine rows above changes, and a row there still shows one state. '
    'The group says “One helper program runs each engine family” in plain words; the words engine host stay for the group title.',
    providers_inner(False), height=860))
add('enginehost-list-narrow', '', '', settings_frame(
    'provider-list-narrow', 'enginehost-list-narrow', 'Settings · Providers: the engine host group in a narrow window (Planned)',
    'Planned. The same group in a 560 px window. Rows keep name, state and action; the line under the name wraps and nothing is cut. The chip never truncates; Try again stays on the row.',
    providers_inner(True), height=1010))

# ---- 4 Claude Code detail, host running
def detail_rows(extra_host_rows):
    return (srow('Version', '2.1.318', chip('ok', 'Ready')) +
            srow('Login', 'Signed in as sam@example.com') +
            srow('Location', '/usr/local/bin/claude') +
            grp('Engine host ' + PLANNED_INLINE) + extra_host_rows)


add('enginehost-detail-running', '', '', settings_frame(
    'provider-cursor', 'enginehost-detail-running', 'Settings · Providers: Claude Code, engine host running (Planned)',
    'Planned. The detail page of an engine gets an Engine host group under Location. Running shows what the host said when it started: its own version, the protocol number, the engine SDK it runs with and what it can do '
    '(the list comes from the host’s hello; Orbyn never asks for one it did not list), and since when. Only Claude Code, Codex and OpenCode have a detail page in the beta, so the group appears on those. '
    'On Claude Code the host is used only when the Agent SDK path is on; the CLI driver stays the default for subscription sign-in until Anthropic approves in writing, so with the flag off this group reads Not used.',
    ph_detail('Claude Code · Personal', '<span class="st planned" style="margin-left:10px">Planned</span>') +
    pad(detail_rows(
        srow('State', 'Since 09:12 today', chip('ok', 'Running')) +
        srow('Host', mono('orbyn-engine-host 0.1.0') + ' · protocol 1') +
        srow('Engine SDK', mono('@anthropic-ai/claude-agent-sdk') + ' 0.3.321') +
        srow('It can', 'Steer a run, fork, background work, roll back, list models, report usage'))
        + '<div class="pa-cap" style="padding-top:10px">' + PLANNED + ' Host version, protocol, SDK and since are not shown anywhere today.</div>')))

# ---- 5 restarting with the last error and its cause chain
CHAIN_HOST = [
    ('Error', 'write EPIPE', 'EPIPE'),
]


def chain_block(levels, kind_line=None, w=None):
    rows = ''
    for i, (name, msg, code) in enumerate(levels, 1):
        extra = (' <span class="t3">' + mono(code) + '</span>') if code else ''
        rows += ('<div style="display:grid;grid-template-columns:16px minmax(0,1fr);gap:8px;padding:3px 0;font-size:12.5px"><span class="t3">%d</span><span style="min-width:0;overflow-wrap:anywhere">' % i +
                 mono(name) + ' ' + msg + extra + '</span></div>')
    head = ('<div class="t3" style="font-size:12px;padding-bottom:2px">' + kind_line + '</div>') if kind_line else ''
    return '<div style="border-left:1px solid var(--line2);padding-left:12px;margin:2px 0 0 2px;width:100%;box-sizing:border-box">' + head + rows + '</div>'


add('enginehost-detail-restarting', '', '', settings_frame(
    'provider-cursor', 'enginehost-detail-restarting', 'Settings · Providers: Codex, engine host restarting (Planned)',
    'Planned. A crash on the Codex detail page. Restarting names the try (3 of 5 in five minutes) and the next try in seconds: the wait starts at 1 second, doubles each time, stops at 30 and resets after 60 seconds of uptime. '
    'The last error is one short line with Show details, which opens the cause chain (up to 8 causes; the stack is never shown here, only in Maintenance diagnostics). '
    'The banner says what happened to the work: threads on this host failed with a message and are not retried by themselves; the person sends the message again.',
    ph_detail('Codex', '<span class="st planned" style="margin-left:10px">Planned</span>') +
    pad(banner('err', 'alert', 'The Codex engine host stopped at 09:41. 2 threads that were running on it failed. Your work in the project is kept.') +
        srow('Version', '0.166.0', chip('ok', 'Ready')) +
        srow('Login', 'Signed in') +
        grp('Engine host ' + PLANNED_INLINE) +
        srow('State', 'Restart 3 of 5 · next try in 4 s', chip('info', 'Restarting', True)) +
        srow('Last error', 'The engine host closed its output', ghost('Hide details', 'down', rot=True)) +
        '<div style="padding:2px 0 10px 0">' + chain_block(CHAIN_HOST, 'Kind: host') + '</div>' +
        '<div class="pa-cap" style="padding-top:6px">' + PLANNED + ' The restart count, the next try and the error details are not shown anywhere today.</div>')))

# ---- 6 version mismatch
add('enginehost-detail-mismatch', '', '', settings_frame(
    'provider-cursor', 'enginehost-detail-mismatch', 'Settings · Providers: Pi, engine host does not match the app (Planned)',
    'Planned. The host said hello with a protocol number this app does not speak. Orbyn refuses it: nothing is running, so nothing fails, and nothing is retried. The message is the protocol’s own sentence with both numbers. '
    'There is no downgrade: the app and the host ship together, so the way out is a matching install. The page shows no button for that because the protocol names none; see the open question in the pull request.',
    ph_detail('Pi', '<span class="st planned" style="margin-left:10px">Planned</span>') +
    pad(banner('err', 'alert', 'The engine host does not match this app version. The host speaks protocol 2; this app speaks protocol 1.') +
        srow('Version', '0.9.4') +
        grp('Engine host ' + PLANNED_INLINE) +
        srow('State', 'Refused at hello. Nothing is running on it.', chip('err', 'Version mismatch')) +
        srow('Host', mono('orbyn-engine-host 0.2.0') + ' · protocol 2') +
        srow('This app', 'Protocol 1') +
        '<div class="pa-cap" style="padding-top:10px">' + PLANNED + ' This state is not shown today. Threads that choose Pi say the engine can’t start.</div>')))

# ---- 7 every state as a small card
CARDS = [
    ('Not started', srow('Engine host', 'Starts with the first thread that uses it.', hchip('notstarted'))),
    ('Starting', srow('Engine host', 'Waiting for the host to say hello. 10 seconds; 30 the first time after an update.', hchip('starting'))),
    ('Running', srow('Engine host', 'Since 09:12 today', hchip('running')) + srow('Host', mono('0.1.0') + ' · protocol 1') + srow('Engine SDK', mono('claude-agent-sdk') + ' 0.3.321')),
    ('Stopped, idle', srow('Engine host', 'Stopped because nothing was using it. Starts with the next thread.', hchip('stopped'))),
    ('Crashed', srow('Engine host', 'Stopped at 09:41. 2 threads failed. Restarting next.', hchip('crashed')) + srow('Last error', 'The engine host closed its output', ghost('Show details', 'down'))),
    ('Restarting', srow('Engine host', 'Restart 3 of 5 · next try in 4 s', hchip('restarting')) + srow('Waits', '1 s, 2 s, 4 s … up to 30 s')),
    ('Can’t start', srow('Engine host', 'Stopped 5 times in 5 minutes. Orbyn stopped trying.', hchip('cantstart')) + srow('Last error', 'Did not say hello within 10 seconds', ghost('Try again'))),
    ('Version mismatch', srow('Engine host', 'The engine host does not match this app version.', hchip('mismatch')) + srow('Protocol', 'Host 2 · app 1')),
    ('Not used', srow('Engine host', 'Claude Code runs through its own program here.', hchip('notused'))),
]
minis('enginehost-card-states', 'Settings · Providers: the engine host card, every state (Planned)',
      'Planned. The Engine host group of a provider detail page in each of its nine states, side by side. Each card is the same group as in the full pages; the window frame is dropped. '
      'A card never shows two states, and the last error and its Show details appear only after a crash or a failed start. Not used is the state with the Claude Agent SDK path off, and on Intel Macs, which keep the Rust drivers. '
      'Wording the protocol gives: “The engine host does not match this app version”; the rest is plain wording for Eng 1 to confirm.',
      CARDS, cols=3, h=230)

# ---- 8..12 the thread
def thread_you2():
    return '<div class="you">Now run the redirect tests.</div>'


def crash_col(extra_status):
    return thread_you2() + RUN_STEPS + notice('Run failed', CRASH_MSG, '', RESEND + details_toggle(False)) + extra_status


# 8 crash mid-run
add('enginehost-thread-crash', '', '', thread_frame(
    False, 'enginehost-thread-crash', 'Thread: the engine host crashed mid-run (Planned)',
    'Planned. The host exited while a run was open. Every run open on that host fails at once, so this thread and Project icon picker both turn red in the left bar. Each gets the same notice in its transcript: the engine host’s own sentence, '
    'which says the work in the project is kept, and Resend (built in #732), which sends the last message again as a new run. The red line above the composer repeats it with a dismiss, as for a lost conversation. '
    'The steps already taken stay in the transcript and the edit stays in Changes. Under the notice a quiet line says the host is restarting and which try it is. '
    '<span class="st planned" style="vertical-align:middle;margin:0 2px"><i class="sd"></i>Planned</span> are the sentence, the restarting line and Show details; Run failed, Resend and the red line are built.',
    crash_col(status_line('<span class="spin" aria-hidden="true"></span>Restarting the engine host · restart 1 of 5, next try in 1 s ' + PLANNED)),
    redline(CRASH_MSG)))

add('enginehost-thread-crash-narrow', '', '', thread_frame(
    True, 'enginehost-thread-crash-narrow', 'Thread: the engine host crashed mid-run, in a narrow window (Planned)',
    'Planned. The same notice in an 800 px window with the left bar folded. The sentence wraps, Resend and Show details sit on one line and wrap together when the window is narrower, and the restarting line wraps under its spinner.',
    crash_col(status_line('<span class="spin" aria-hidden="true"></span>Restarting the engine host · restart 1 of 5, next try in 1 s ' + PLANNED)),
    redline(CRASH_MSG)))

# 9 a pending approval at the crash
CLOSED_APR = ('<div class="ask apr" role="group" aria-label="Approval closed" style="background:var(--raise);border-color:var(--line)"><div class="apr-top"><span class="lab" style="color:var(--t2)"><span class="dot"></span>Closed · command</span><span class="apr-wait">No longer waiting</span></div>'
              '<div class="apr-tg">' + ic('term') + '<span class="apr-c">git push origin fix/login</span></div>'
              '<div class="apr-kv"><span>Why</span><b>Push the fix so CI runs on it</b></div>'
              '<div class="apr-kv"><span>Result</span><b>Not allowed. The engine host stopped before you answered, so nothing ran.</b></div></div>')
add('enginehost-thread-crash-approval', '', '', thread_frame(
    False, 'enginehost-thread-crash-approval', 'Thread: an approval that was waiting when the host crashed (Planned)',
    'Planned. An approval card that was open when the host stopped can no longer be answered: the host that asked is gone, so Orbyn closes the card as refused and it never runs after the restart. '
    'The card keeps what was asked (the command and why) but loses its buttons and says so in its own words; the run fails with the usual notice. The next turn happens only when the person sends a message. '
    'This is the only place the crash touches an approval; approvals on other hosts are untouched.',
    thread_you2() + CLOSED_APR + notice('Run failed', CRASH_MSG, '', RESEND + details_toggle(False)),
    redline(CRASH_MSG), height=800))

# 10 restarted
add('enginehost-thread-restarted', '', '', thread_frame(
    False, 'enginehost-thread-restarted', 'Thread: the engine host is back (Planned)',
    'Planned. After the restart the quiet line changes to say the host is running again and that Resend picks this conversation up: Orbyn reopens the session by its stored id. If the engine refuses it, the run ends with the existing '
    '“The engine lost this conversation.” notice (drawn in Run failed: the engine lost this conversation). The notice above stays; nothing is retried without the person.',
    crash_col(status_line(ic('check', 'ic sm', 'color:var(--green)') + 'The engine host restarted at 09:41. Resend continues this conversation. ' + PLANNED)),
    redline(CRASH_MSG)))

# 11 unavailable
UNAV = 'Claude Code can’t start: its engine host stopped 5 times in 5 minutes. Last error: the engine host closed its output.'
add('enginehost-thread-unavailable', '', '', thread_frame(
    False, 'enginehost-thread-unavailable', 'Thread: the engine host keeps stopping (Planned)',
    'Planned. After five restarts in five minutes Orbyn stops restarting the family and marks it unavailable with the last error; no restart happens until the person asks. The red line above the composer says so and carries Try again, '
    'which is the same button as on the Providers row; Show details opens the cause chain. The failed run keeps Resend. What Send does while the family is unavailable is an open question for Eng 2.',
    thread_you2() + RUN_STEPS + notice('Run failed', CRASH_MSG, '', RESEND + details_toggle(False)) +
    status_line(ic('alert', 'ic sm', 'color:var(--red)') + 'Orbyn stopped restarting the engine host after 5 tries. ' + PLANNED),
    redline(UNAV, ghost('Try again'))))

# ---- 13..15 errors with cause chains
NET = [('FetchError', 'request to the engine’s service failed', ''), ('Error', 'read ECONNRESET', 'ECONNRESET')]
net_msg = 'The connection to Claude Code’s service dropped.'
KIND_LINE_NET = 'Kind: network · retry in 8 s'

def err_col(open_chain):
    first = ('<div class="you">Run the redirect tests again.</div>' +
             notice('Run failed', net_msg, '', quiet('Retry', RESEND_ICON) + details_toggle(False)))
    second_title = '<div class="you">Now run the whole suite.</div>'
    second = notice('Run failed', net_msg, chain_block(NET, KIND_LINE_NET) if open_chain else '', quiet('Retry', RESEND_ICON) + details_toggle(open_chain))
    return first + second_title + second


add('enginehost-error-details', '', '', thread_frame(
    False, 'enginehost-error-details', 'Thread: an error with its cause chain, short and open (Planned)',
    'Planned. Any run error that arrives with a cause chain keeps the short notice a person already knows (Run failed and one plain sentence) and gains Show details. Closed, the notice is as short as before; open it lists each cause on one line, '
    'outermost first, with its name, message and code, and the kind and any retry time in one line above. The stack is never shown here: it goes to Maintenance diagnostics. Above: the same failure closed, below it open. '
    'x-chat-error draws the notice without Details; Details is Planned there too and this is its shape. The retry time comes from the host’s retry hint (rate limit, network or overloaded).',
    err_col(True), redline(net_msg), failed_two=False, height=960))
add('enginehost-error-details-narrow', '', '', thread_frame(
    True, 'enginehost-error-details-narrow', 'Thread: an error with its cause chain, in a narrow window (Planned)',
    'Planned. The same notices in an 800 px window. Each cause wraps inside its own line, long names and codes break anywhere, and Retry and Hide details wrap together.',
    err_col(True), redline(net_msg), failed_two=False, height=960))

DEEP = [
    ('SessionError', 'could not start the turn', ''),
    ('RequestError', 'the request was not sent', ''),
    ('FetchError', 'request to the engine’s service failed', ''),
    ('TLSError', 'secure connection closed early', ''),
    ('SocketError', 'the connection was reset', ''),
    ('Error', 'read ECONNRESET', 'ECONNRESET'),
    ('Error', 'the other side closed the connection', ''),
    ('Error', 'write EPIPE', 'EPIPE'),
]
CIRC_ROW = ('<div style="display:grid;grid-template-columns:16px minmax(0,1fr);gap:8px;padding:3px 0;font-size:12.5px"><span class="t3">9</span><span class="t2">[Circular error cause]</span></div>')
deep_block = chain_block(DEEP, 'Kind: network') [:-len('</div>')] + CIRC_ROW + '</div>'
add('enginehost-error-deep', '', '', thread_frame(
    False, 'enginehost-error-deep', 'Thread: the longest cause chain (Planned)',
    'Planned. The protocol nests causes up to 8 deep and ends a loop with “[Circular error cause]”; the fake host sends a chain nine deep to test it. Open, it is a numbered list that fits the notice: nothing is hidden and nothing is truncated, '
    'and the loop marker is the last row in plain grey. Closed, the notice is the same single sentence.',
    thread_you2() + notice('Run failed', net_msg, deep_block, quiet('Retry', RESEND_ICON) + details_toggle(True)), redline(net_msg), failed_two=False, height=980))

# ---- 16 what each kind says
KINDS = [
    ('auth', 'Sign in again.', 'A Sign in button for that engine opens its Login row.', 'protocol (“Sign in again”)'),
    ('rate_limit', 'Limit reached. It resets at 14:00.', 'The reset time comes from the host (resetsAt). The core already has a Limited event for it.', 'protocol (“Limit reached”)'),
    ('network', 'The connection to the engine’s service dropped.', 'Retry. If the host sent a retry time it is shown.', 'proposed'),
    ('invalid_request', 'The engine refused that request.', 'The engine’s own message is in Show details.', 'proposed'),
    ('unsupported', 'This engine can’t do that here.', 'Example: a writing Crew worker on a pooled Cursor host is refused.', 'proposed'),
    ('cancelled', 'Nothing shown: the person cancelled.', 'It is an outcome, not an error.', 'protocol'),
    ('engine', 'The engine reported an error.', 'Its message follows.', 'proposed'),
    ('host', 'The engine host stopped. Your work in the project is kept; send your message again.', 'Resend.', 'protocol'),
    ('session_lost', 'The engine lost this conversation.', 'Resend. Same notice as today.', 'existing'),
]
krows = ''.join('<div class="tr" style="grid-template-columns:120px minmax(0,1.2fr) minmax(0,1fr) 190px;align-items:start;padding:8px 4px;gap:14px"><span>' + mono(k) + '</span><span>' + s + '</span><span class="t3" style="font-size:12px">' + a + '</span><span class="t3" style="font-size:12px">' + w + '</span></div>' for k, s, a, w in KINDS)
minis('enginehost-error-kinds', 'Run errors: what each kind says (Planned)',
      'Planned. The closed set of error kinds the host sends, so the app can act without parsing a message, and the sentence a person sees for each. An error with no kind shows its message as it is. '
      'Only “Sign in again”, “Limit reached”, the host sentence and the lost-conversation sentence are given by the protocol or the app; the others are proposed wording for Eng 1 and Eng 3 to confirm. '
      'Messages reach the person only after the core’s redaction pass, and no kind carries anything that identifies a credential.',
      [('Run errors · what each kind says', '<div class="tr h" style="grid-template-columns:120px minmax(0,1.2fr) minmax(0,1fr) 190px;gap:14px"><span>Kind</span><span>What the notice says</span><span>What it offers</span><span>Wording from</span></div><div class="tbl">' + krows + '</div>' + PLAN_NOTE)],
      cols=1, h=640)

# ---- 17 Maintenance
CHAIN_MAINT = [('Error', 'write EPIPE', 'EPIPE')]
STACK = ('<div class="mono t3" style="padding:6px 0 2px;white-space:pre-wrap;overflow-wrap:anywhere;font-size:11px;line-height:1.5">'
         'at HostProcess.onExit (host.mjs:212)\nat ChildProcess.emit (node:events:518)\nat Process.onexit (node:child_process:293)</div>')
add('enginehost-maint-problems', '', '', settings_frame(
    's-x-maint-diagnostics', 'enginehost-maint-problems', 'Settings · Maintenance: a host crash under Recent problems (Planned)',
    'Planned. Recent problems gets a row for each host crash. The row is the short message and the time; Show opens the cause chain and, only here, the stack: it is stored in diagnostics and never shown in a thread or on the Providers page. '
    'Copy report includes the open row. Nothing about prompts or tokens is in it: the host redacts before it sends. Whether engine hosts also appear under Processes with a Stop is an open question; they are left out here.',
    ph_list('Maintenance') + pad(
        '<div class="scope">' + ic('info') + 'Applies to this computer</div>' + grp('Diagnostics') +
        '<div class="srow"><div class="lab2"><b>Recent problems</b><small>3 in the last 24 hours</small></div>' + ghost('Hide') + '</div>' +
        '<div class="tbl" style="margin-top:6px"><div class="tr" style="grid-template-columns:90px minmax(0,1fr) 70px;align-items:start;padding:8px 4px"><span>09:41</span><span>The Codex engine host stopped: the engine host closed its output.<div style="margin-top:6px;border-left:1px solid var(--line2);padding-left:12px">' +
        '<div class="t3" style="font-size:12px;padding-bottom:2px">Kind: host · restart 3 of 5 · 2 threads failed</div>' +
        ''.join('<div style="display:grid;grid-template-columns:16px minmax(0,1fr);gap:8px;padding:3px 0;font-size:12.5px"><span class="t3">%d</span><span>%s %s%s</span></div>' % (i, mono(n), m, (' <span class="t3">' + mono(c) + '</span>') if c else '') for i, (n, m, c) in enumerate(CHAIN_MAINT, 1)) +
        '<div class="t3" style="font-size:12px;padding:6px 0 0">Stack</div>' + STACK + '</div></span><span>' + ghost('Hide') + '</span></div>' +
        '<div class="tr" style="grid-template-columns:90px minmax(0,1fr) 70px"><span>09:41</span><span>Provider health check for Codex timed out after 10 s.</span><span></span></div>' +
        '<div class="tr" style="grid-template-columns:90px minmax(0,1fr) 70px"><span>Yesterday 22:03</span><span>Git fetch for orbyn-planner failed: network unreachable.</span><span></span></div></div>' +
        '<div class="pa-cap" style="padding-top:10px">' + PLANNED + ' Host crashes are not recorded here today, and a problem row has no Show for its own details yet.</div>')))

# ---- 18..22 keychain opt-in
CRED = [
    ('Cu', 'Cursor', 'Allowed. Its sign-in is kept in the keychain and goes only to Cursor.', chip('ok', 'Keychain on'), ghost('Revoke…')),
    ('X', 'Codex', 'Declined. Orbyn stores nothing; Codex keeps its own sign-in.', chip('', 'Declined'), ghost('Use keychain…')),
    ('A', 'Antigravity', 'Not asked yet. Orbyn stores nothing until you choose.', chip('', 'Not asked'), ghost('Choose…')),
]


def cred_group():
    return (grp('Sign-in storage ' + PLANNED_INLINE) + '<div class="pa-cap" style="padding:0 0 6px">Your choice, one engine at a time. Orbyn only ever uses the system keychain: never a file, and nothing leaves it except to the engine’s own service.</div>' +
            '<div class="tbl">' + ''.join(hrow(l, n, s, c, a) for l, n, s, c, a in CRED) + '</div>')


def cred_inner():
    return ph_list() + pad(
        banner('info', 'info', 'Orbyn lists an engine when it finds its program on this computer. A label says what Orbyn has seen work on a real install and what it has not; “Not verified” is not a promise that a feature works.') +
        grp('In use') + '<div class="tbl">' + hrow('C', 'Claude Code · Personal', '2.1.318', chip('ok', 'Ready'), ghost('Open')) + hrow('X', 'Codex', '0.166.0', chip('ok', 'Ready'), ghost('Open')) + '</div>' + cred_group())


add('enginehost-keychain-list', '', '', settings_frame(
    'provider-list', 'enginehost-keychain-list', 'Settings · Providers: sign-in storage per engine (Planned)',
    'Planned, and held for the owner: the plan proposes changing the rule “Orbyn never reads, stores or forwards tokens” for Cursor, Codex and Antigravity, with the system keychain as the only store, never plaintext, never sent anywhere but the engine’s own service, '
    'and an explicit choice per engine. This is that choice: one row each, in three states (Allowed, Declined, Not asked). Nothing is stored until you choose, and declining keeps today’s behaviour, where the engine keeps its own sign-in. '
    'The group sits at the end of the Providers page, after the engine host group. Locked and denied are drawn in the card frame.',
    cred_inner()))
add('enginehost-keychain-list-narrow', '', '', settings_frame(
    'provider-list-narrow', 'enginehost-keychain-list-narrow', 'Settings · Providers: sign-in storage in a narrow window (Planned)',
    'Planned. The same group in a 560 px window: the line under each engine wraps, the chip and the button stay on the row.',
    cred_inner(), height=840))

ASK_DLG = dlg('Keep Cursor’s sign-in in your keychain?',
              'Orbyn would store it in the system keychain, never in a file, and send it only to Cursor. If you don’t, Orbyn stores nothing and Cursor keeps its own sign-in. You can change this at any time.',
              ghost('Not now', sm=False) + ghost('Don’t store', sm=False) + btn('Use keychain'), 420)
add('enginehost-keychain-ask', '', '', settings_frame(
    'provider-cursor', 'enginehost-keychain-ask', 'Settings · Providers: ask before using the keychain (Planned)',
    'Planned. The first time a sign-in could be stored for Cursor, Codex or Antigravity, Orbyn asks once, per engine, in words that say where it goes and where it never goes. Three answers: Use keychain, Don’t store (a decision, kept) and Not now '
    '(no decision, asked again next time; the row stays Not asked). There is no default: closing the dialog is Not now. The same question opens from Choose… and Use keychain… on the row.',
    ph_detail('Cursor · Personal', '<span class="st planned" style="margin-left:10px">Planned</span>') +
    pad(srow('Login', 'Signed in as sam@example.com') + srow('Sign-in storage', 'Not asked yet. Orbyn stores nothing until you choose.', chip('', 'Not asked'))),
    scrim=ASK_DLG))

REVOKE_DLG = dlg('Remove Cursor’s sign-in from the keychain?',
                 'Orbyn deletes the item it stored. 2 threads are running on Cursor; they stop now and can be resumed after you sign in again. Orbyn stores nothing after this.',
                 ghost('Cancel', sm=False) + '<span class="danger" role="button">Stop 2 threads and remove</span>', 420)
add('enginehost-keychain-revoke', '', '', settings_frame(
    'provider-cursor', 'enginehost-keychain-revoke', 'Settings · Providers: revoke keychain use (Planned)',
    'Planned. Revoke asks first, like Sign out: it names how many threads on that engine are running and what happens to them, because the engine can no longer sign in without the stored item. '
    'Removing deletes only what Orbyn stored; the engine’s own sign-in, if it has one, is not touched. The button is red because it removes something.',
    ph_detail('Cursor · Personal', '<span class="st planned" style="margin-left:10px">Planned</span>') +
    pad(srow('Login', 'Signed in as sam@example.com') + srow('Sign-in storage', 'Allowed 21 Nov. Kept in the keychain; goes only to Cursor.', chip('ok', 'Keychain on') + ghost('Revoke…'))),
    scrim=REVOKE_DLG))

KC = [
    ('Not asked', srow('Sign-in storage', 'Orbyn stores nothing until you choose.', chip('', 'Not asked')) + '<div style="display:flex;gap:8px;padding:8px 0">' + ghost('Choose…') + '</div>'),
    ('Allowed', srow('Sign-in storage', 'Allowed 21 Nov. Kept in the keychain; goes only to Cursor.', chip('ok', 'Keychain on')) + '<div style="display:flex;gap:8px;padding:8px 0">' + ghost('Revoke…') + '</div>'),
    ('Declined', srow('Sign-in storage', 'Orbyn stores nothing; Cursor keeps its own sign-in.', chip('', 'Declined')) + '<div style="display:flex;gap:8px;padding:8px 0">' + ghost('Use keychain…') + '</div>'),
    ('Revoking', srow('Sign-in storage', 'Removing it from the keychain…', chip('info', 'Removing', True))),
    ('Keychain locked', banner('err', 'lock', 'The keychain is locked. Unlock it, then try again.', ghost('Try again')) + srow('Sign-in storage', 'Not saved. Cursor needs you to sign in again.', chip('err', 'Locked'))),
    ('Keychain denied', banner('err', 'lock', 'The system didn’t let Orbyn use the keychain. Allow it in the system’s keychain settings, then try again.', ghost('Try again')) + srow('Sign-in storage', 'Not saved. Orbyn stores nothing.', chip('err', 'Denied'))),
]
minis('enginehost-keychain-card-states', 'Settings · Providers: the sign-in storage row, every state (Planned)',
      'Planned. The row on a provider detail page in each state: Not asked, Allowed, Declined, Removing, and the two ways the keychain can fail. A locked keychain asks the person to unlock it; a denied one says where to allow it. '
      'Neither falls back to a file: Orbyn stores nothing and the engine’s sign-in says what is needed. Both banners are red because the choice could not be carried out. Try again repeats the same request.',
      KC, cols=3, h=200)

# ---- 23..26 sign-in states
ENG = [
    ('Cursor', 'Sign in with Cursor', 'Cursor', 'sam@example.com', 'Cursor didn’t accept the sign-in.'),
    ('Codex', 'Sign in with ChatGPT', 'ChatGPT', 'sam@example.com', 'The browser sign-in timed out.'),
    ('Antigravity', 'Sign in with Google', 'Google', 'sam@gmail.example', 'Google declined the sign-in.'),
]


def cell(state, e):
    name, action, vendor, acct, err = e
    if state == 'out':
        return '<div style="display:flex;flex-direction:column;gap:8px;align-items:flex-start">' + chip('', 'Signed out') + '<span class="t3">Not signed in.</span>' + btn(action) + '</div>'
    if state == 'in':
        return '<div style="display:flex;flex-direction:column;gap:8px;align-items:flex-start">' + chip('', 'Signing in', True) + '<span class="t3">Your browser opened on %s’s sign-in page. Finish there; Orbyn is waiting.</span>' % vendor + ghost('Cancel') + '</div>'
    if state == 'ok':
        return '<div style="display:flex;flex-direction:column;gap:8px;align-items:flex-start">' + chip('ok', 'Signed in') + '<span>Signed in as ' + acct + '</span><span style="display:flex;gap:6px">' + ghost('Change account…') + ghost('Sign out…') + '</span></div>'
    if state == 'exp':
        return '<div style="display:flex;flex-direction:column;gap:8px;align-items:flex-start">' + chip('err', 'Expired') + '<span class="t3">Your %s sign-in expired.</span>' % name + btn('Sign in again') + '</div>'
    return '<div style="display:flex;flex-direction:column;gap:8px;align-items:flex-start">' + chip('err', 'Sign-in failed') + '<span>' + err + '</span>' + ghost('Try again') + '</div>'


STATE_ROWS = [('out', 'Signed out'), ('in', 'Signing in'), ('ok', 'Signed in'), ('exp', 'Expired'), ('err', 'Error')]
mx = '<div class="tr h" style="grid-template-columns:110px repeat(3,minmax(0,1fr));gap:18px"><span></span>' + ''.join('<span>' + e[0] + '</span>' for e in ENG) + '</div><div class="tbl">'
for k, label in STATE_ROWS:
    mx += '<div class="tr" style="grid-template-columns:110px repeat(3,minmax(0,1fr));gap:18px;align-items:start;padding:12px 4px"><span class="t3">' + label + '</span>' + ''.join('<span>' + cell(k, e) + '</span>' for e in ENG) + '</div>'
mx += '</div>'
minis('enginehost-signin-states', 'Settings · Providers: sign-in states for Cursor, Codex and Antigravity (Planned)',
      'Planned, and held for the owner with the credentials rule. Today Orbyn shows the engine’s own sign-in command and never handles the login (Provider states, Signed out). The plan proposes that Orbyn opens the sign-in itself: your browser, the vendor’s own page, '
      'and the account name back. Orbyn never sees a password. The five states are the Login row of the provider detail page: Signed out, Signing in (browser opened, waiting, with Cancel), Signed in as an account, Expired and Error. '
      'Expired and Error are red because the engine can’t run until you act. Antigravity has no detail page today (its row says it is not an engine here); the row is for when it has one. The error sentences are proposed.',
      [('Login row · every state', mx + '<div class="pa-cap" style="padding-top:10px">' + PLANNED + ' Sign in, Cancel, Change account and Sign out inside Orbyn are not built; the engine’s own login is all there is today.</div>')],
      cols=1, h=700)


def signin_page(fid, name, version, extra_small, vendor, action, title_extra):
    return settings_frame(
        'provider-cursor', fid, 'Settings · Providers: %s, waiting for the browser (Planned)' % name,
        'Planned. %s' % title_extra,
        ph_detail(name, '<span class="st planned" style="margin-left:10px">Planned</span>') +
        pad(banner('info', 'info', 'Your browser opened on %s’s sign-in page. Sign in there; Orbyn waits here and never sees your password.' % vendor, ghost('Cancel')) +
            srow('Version', version) +
            srow('Login', 'Waiting for you to finish in the browser…', chip('info', 'Signing in', True)) +
            extra_small +
            '<div class="pa-cap" style="padding-top:10px">' + PLANNED + ' Signing in from inside Orbyn is not built. If you never finish, the wait ends with an error row (Sign-in failed) and Try again.</div>'),
        )


add('enginehost-signin-cursor', '', '', signin_page(
    'enginehost-signin-cursor', 'Cursor · Personal', 'cursor-agent 2026.11', srow('Sign-in storage', 'Not asked yet. If you sign in, Orbyn asks before it stores anything.', chip('', 'Not asked')),
    'Cursor', 'Sign in with Cursor',
    'Cursor’s sign-in page is open in your browser and the Login row is waiting. Only Cancel is live: the row can’t be edited while it waits, and Sign out and Change account are hidden until it ends. If you sign in, Orbyn asks about the keychain next.'))
add('enginehost-signin-codex', '', '', signin_page(
    'enginehost-signin-codex', 'Codex', '0.166.0', srow('Sign-in storage', 'Declined. Orbyn stores nothing; Codex keeps its own sign-in.', chip('', 'Declined')),
    'ChatGPT', 'Sign in with ChatGPT',
    'Codex signs in with a ChatGPT account in the browser. The row waits for the result; the Sign-in storage choice below is the person’s earlier decision and is not asked again.'))
add('enginehost-signin-antigravity', '', '', signin_page(
    'enginehost-signin-antigravity', 'Antigravity', 'Antigravity.app 2.29', srow('Sign-in storage', 'Not asked yet. If you sign in, Orbyn asks before it stores anything.', chip('', 'Not asked')),
    'Google', 'Sign in with Google',
    'Antigravity signs in with a Google account in the browser. Today it has no ACP server for Orbyn to start, so this page is for the day it has an engine; the row waits for the result the same way.'))

assert len(frames) == 26, len(frames)
ids = [f[0] for f in frames]
assert len(set(ids)) == 26

# ---------------------------------------------------------------- insert
at = src.index('<section id="acp-label">')
assert src.count('<section id="acp-label">') == 1
anchor_ok = src[:at].rstrip().endswith('</section>') and src[:at].rfind('<section id="provider-picker-narrow">') > 0
assert anchor_ok
out = src[:at] + '\n'.join(f[2] for f in frames) + '\n' + src[at:]
toc_old = '<a href="#provider-picker-narrow">Engine picker in a narrow window</a>'
links = ''.join('<a href="#%s">%s</a>' % (f[0], f[1]) for f in frames)
out = sub(out, toc_old, toc_old + links, 1)
m = re.search(r'(\d+) screens, each drawn', out)
n = int(m.group(1))
assert src.count('<section id=') == n and out.count('<section id=') == n + 26
out = out.replace('%d screens, each drawn' % n, '%d screens, each drawn' % (n + 26), 1)
open(PATH, 'w', encoding='utf-8').write(out)
print('engine host frames added: %d -> %d screens' % (n, n + 26))
