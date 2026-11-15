"""Part C frames (Engineer Designs): Usage (usage-env-*, usage-claude-windows-*, usage-providers-*), Welcome (welcome-computers-*, welcome-agents-*),
host picker (host-picker-*), scoped access (scopes-*), Claude task lists and rich questions (tasklist-*, question-rich-*), update tracks (update-tracks-*)
and the native spec sheets (spec-native-*). frames(s) -> dict of group -> list of section html. All colours are tokens; classes added start with pc-."""
import re
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parity_a_lib import Tpl, ic, chip, btn, banner, back_ph, list_ph, srow, grp, prow, tile, section_of  # noqa: E402
from shell2_lib import menu, balanced  # noqa: E402

PC_CSS = """
/* Part C: usage environment, limits, welcome, hosts, scopes, task lists, update tracks, native spec */
.pc-wrap{position:relative;flex:1;min-height:0;display:flex;flex-direction:column}
.pc-dim{opacity:.5}
.pc-scan{display:flex;align-items:center;gap:10px;font-size:12.5px;color:var(--t3);padding:8px 14px 0;flex-wrap:wrap}
.pc-scan b{font-weight:400;color:var(--t2)}
.pc-bar{height:6px;border-radius:3px;background:var(--sel);overflow:hidden;min-width:120px;flex:1}
.pc-bar>i{display:block;height:100%;background:var(--t2);border-radius:3px}
.pc-bar.amb>i{background:var(--amber-text)}
.pc-win{display:grid;grid-template-columns:minmax(0,1fr) minmax(120px,1.3fr) 200px;gap:14px;align-items:center;padding:10px 0;border-top:1px solid var(--line)}
.pc-win:first-of-type{border-top:0}
.pc-win small{display:block;color:var(--t3);font-size:12px}
.pc-card{border:1px solid var(--line2);border-radius:12px;padding:14px 16px;background:var(--main);display:flex;flex-direction:column;gap:8px}
.pc-card h4{margin:0;font-size:14px;font-weight:500}
.pc-card p{margin:0;font-size:12.5px;color:var(--t3);line-height:1.5}
.pc-row{display:grid;grid-template-columns:28px minmax(0,1fr) auto;gap:12px;align-items:center;padding:10px 0;border-top:1px solid var(--line)}
.pc-row:first-of-type{border-top:0}
.pc-row small{display:block;color:var(--t3);font-size:12px}
.pc-row b{font-weight:400;color:var(--t1)}
.pc-sc{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:12px;align-items:center;padding:9px 0;border-top:1px solid var(--line)}
.pc-sc code{font:11.5px var(--mono);color:var(--t2)}
.pc-sc small{display:block;color:var(--t3);font-size:12px}
.pc-q{display:flex;flex-direction:column;gap:10px;border:1px solid var(--line2);border-radius:14px;padding:14px 16px;background:var(--main)}
.pc-q h5{margin:0;font-size:14px;font-weight:500}
.pc-q p,.pc-q li{font-size:13px;line-height:1.55;color:var(--t2);margin:0}
.pc-q ul{margin:0;padding-left:18px;display:flex;flex-direction:column;gap:3px}
.pc-q code{font:12px var(--mono);background:var(--raise);padding:1px 5px;border-radius:5px;color:var(--t1)}
.pc-img{height:120px;border-radius:10px;background:var(--raise);display:grid;place-items:center;color:var(--t3);font-size:12px;border:1px solid var(--line)}
.pc-dgm{display:flex;gap:10px;align-items:center;flex-wrap:wrap;padding:10px;background:var(--raise);border-radius:10px;font-size:12px;color:var(--t2)}
.pc-dgm>span{border:1px solid var(--line2);border-radius:8px;padding:5px 10px;background:var(--main)}
.pc-task{display:grid;grid-template-columns:18px minmax(0,1fr) auto;gap:10px;align-items:center;min-height:30px;border-top:1px solid var(--line);font-size:13px}
.pc-task:first-of-type{border-top:0}
.pc-task small{color:var(--t3);font-size:12px}
.pc-task.done .t{color:var(--t3);text-decoration:line-through;text-decoration-color:var(--line2)}
.pc-opt{border:1px solid var(--line2);border-radius:12px;padding:12px 14px;display:flex;gap:12px;align-items:flex-start;background:var(--main)}
.pc-opt.on{box-shadow:inset 0 0 0 1.5px var(--t1)}
.pc-opt.off{opacity:.55}
.pc-opt b{font-weight:500;color:var(--t1);display:block}
.pc-opt small{color:var(--t3);font-size:12.5px;line-height:1.45;display:block;margin-top:2px}
.pc-tab{display:grid;grid-template-columns:150px minmax(0,1fr) minmax(0,1.2fr);gap:12px;padding:9px 0;border-top:1px solid var(--line);font-size:12.5px;align-items:start}
.pc-tab.h{color:var(--t3);border-top:0}
.pc-tab b{font-weight:500;color:var(--t1)}
.pc-tab span{color:var(--t2)}
.pc-doc{max-width:820px;display:flex;flex-direction:column;gap:6px;padding:28px 40px}
.pc-scan .pc-bar{max-width:220px}
"""

PLN = '<span class="st planned"><i class="sd"></i>Planned</span>'
NV = chip('', 'Not verified')


def ecol_of(sec):
    a = sec.index('<div class="ecol">') + len('<div class="ecol">')
    b = sec.index('</div></main>', a)
    return a, b


def clone_page(sec, old_id, sid, title, desc, inner, width=None, over=''):
    t = sec.replace('id="%s"' % old_id, 'id="%s"' % sid, 1)
    t = re.sub(r'<h2>.*?</h2><p>.*?</p>', lambda m: '<h2>%s</h2><p>%s</p>' % (title, desc), t, count=1, flags=re.S)
    a, b = ecol_of(t)
    t = t[:a] + inner + t[b:]
    if width:
        t = t.replace('<div class="app uni has-side">', '<div class="app uni has-side collapsed" style="width:%dpx;height:700px">' % width, 1)
        t = t.replace('aria-label="Hide sidebar"', 'aria-label="Show sidebar"', 1)
        x = t.index('<aside class="side')
        y = t.index('</aside>', x) + 8
        t = t[:x] + t[y:]
        t = re.sub(r'<div class="ebody" style="grid-template-columns:\d+px minmax\(0,1fr\)">', '<div class="ebody" style="grid-template-columns:minmax(0,1fr)">', t, count=1)
    if over:
        t = t.replace('</main>', over + '</main>', 1)
    return t


def tabs2(on):
    return '<div class="tabs2"><span class="tab2%s">Usage</span><span class="tab2%s">Limits</span></div>' % (' on' if on == 'Usage' else '', ' on' if on == 'Limits' else '')


def head(title='Usage'):
    return '<div class="ph bar"><h3>%s</h3><span class="sub"></span><div class="acts"></div></div>' % title


def sel(t, w=None):
    return '<span class="sel"%s>%s%s</span>' % ((' style="min-width:%dpx;justify-content:space-between"' % w) if w else '', t, ic('i-down'))


def seg(opts, on):
    return '<span class="segx">%s</span>' % ''.join('<span class="%s">%s</span>' % ('on' if o == on else '', o) for o in opts)


def spin(label='Working'):
    return '<i class="spin" aria-label="%s"></i>' % label


def tlink(t):
    return '<a style="color:var(--t2);text-decoration:underline;cursor:default">%s</a>' % t


def frames(s):
    T = Tpl(s)
    U = section_of(s, 'usage')
    W = section_of(s, 'welcome-access')
    out = {k: [] for k in ('usage', 'welcome', 'host', 'scopes', 'tasklist', 'question', 'tracks', 'spec')}

    # base usage body (stats, bars, by model)
    ua, ub = ecol_of(U)
    base = U[ua:ub]
    pad_i = base.index('<div class="pad"')
    BODY = base[pad_i:]

    # ================================================================ USAGE: environment filter (J4)
    def filters(env=True, period='14 days', providers='All providers', status=''):
        return ('<div class="filters" style="padding-top:10px;flex-wrap:wrap">%s%s%s%s</div>'
                % (sel('This computer', 150) if env else '', seg(['7 days', '14 days', '30 days'], period), sel(providers), status))

    def scan_line(kind):
        if kind == 'ok':
            return '<div class="pc-scan"><span>Scanned <b>this computer</b> at 14:02 · <b>412 files read</b> · 3 unreadable</span>%s<span class="ghost sm">%s Scan again</span></div>' % (tlink('Details'), ic('i-refresh'))
        if kind == 'scanning':
            return '<div class="pc-scan">%s<span>Scanning <b>this computer</b>… <b>212 of 412 files</b></span><span class="pc-bar"><i style="width:51%%"></i></span></div>' % spin('Scanning')
        if kind == 'stale':
            return '<div class="pc-scan"><span>Showing the last scan: <b>3 days ago</b> · 388 files read</span><span class="ghost sm">%s Scan again</span></div>' % ic('i-refresh')
        if kind == 'error':
            return ('<div class="pc-scan"><span style="color:var(--red)">%s</span><span>Couldn’t scan this computer. The figures below are from 14:02.</span><span class="ghost sm">Try again</span></div>' % ic('i-alert'))
        return ''

    def usage_frame(sid, title, desc, status, dim=False, period='14 days', over='', width=None, env_open=False, tl=None):
        body = BODY.replace('<div class="pad" style="padding-top:0">', '<div class="pad%s" style="padding-top:0">' % (' pc-dim' if dim else ''), 1)
        inner = head() + tabs2('Usage') + filters(period=period) + scan_line(status) + body
        return clone_page(U, 'usage', sid, title, desc, inner, width=width, over=over)

    env_menu = menu([('#Environment'), ('i-check', 'This computer', 'on', ''), ('i-cpu', 'Other computers', '', 'Not in the beta')], 'left:260px;top:140px;width:260px', 'Environment')
    out['usage'].append(usage_frame(
        'usage-env-filter', 'Usage: the environment filter',
        'The environment filter sits first in the filter row. In the beta it has one entry, This computer, because usage is read from the history files of the agents installed here; other computers stay out of scope and the item says so instead of hiding. The provider filter beside it lists only the engines found on this computer. Under the filters one line says what was scanned: the time, files read and files that could not be read, with Details and Scan again.',
        'ok', over=env_menu))
    out['usage'].append(usage_frame(
        'usage-env-scanning', 'Usage: scanning this computer',
        'While the history is scanned the figures for the same period stay as they are and the line says how far the scan is. After 150 ms the figures that are about to change are dimmed, so a half-finished number is never read as final; before that nothing changes. A reply for an older period is ignored.',
        'scanning', dim=True))
    out['usage'].append(usage_frame(
        'usage-env-stale', 'Usage: figures from an older scan',
        'When the last scan is old, the figures stay but are dimmed and the line says how old they are, with Scan again. Nothing is recomputed until the person asks or opens the page again. Dimming is neutral; amber is for something the person must do.',
        'stale', dim=True))
    detail = ('<div class="prpop" role="dialog" aria-label="Scan details" style="left:300px;top:200px;width:420px;padding:12px 14px;display:flex;flex-direction:column;gap:2px">'
              '<div style="display:flex;align-items:center;gap:8px;padding-bottom:6px"><b style="font-weight:500">Scan details</b><span class="t3" style="margin-left:auto;font-size:12px">14:02 · this computer</span></div>'
              '<div class="pc-row"><span>%s</span><span><b>Claude Code</b><small>~/.claude/projects</small></span><span class="t3" style="font-size:12.5px">388 read · 3 unreadable</span></div>'
              '<div class="pc-row"><span>%s</span><span><b>Codex</b><small>~/.codex/sessions</small></span><span class="t3" style="font-size:12.5px">24 read · 0 unreadable</span></div>'
              '<div class="pc-row"><span>%s</span><span><b>OpenCode</b><small>No local history found</small></span><span>%s</span></div>'
              '<div class="t3" style="font-size:11.5px;padding-top:6px">Unreadable files are skipped and named in Copy details. Nothing leaves this computer.</div></div>' % (tile('C'), tile('X'), tile('O'), chip('', 'No history')))
    out['usage'].append(usage_frame(
        'usage-env-details', 'Usage: what the scan read',
        'Details lists each engine that was scanned: where, how many files were read and how many could not be read. An engine with no local history says so (No history) and contributes nothing, so a missing number is never mistaken for zero cost. Copy details puts the list, including the unreadable file names, on the clipboard.',
        'ok', over=detail))
    out['usage'].append(usage_frame(
        'usage-env-error', 'Usage: the scan failed',
        'If the scan cannot run, the figures from the last good scan stay on screen at full strength with a red line that says what happened and Try again. Red is used because the scan failed; the page is never emptied by a failed refresh.',
        'error'))
    out['usage'].append(usage_frame(
        'usage-env-narrow', 'Usage: environment filter, narrow window',
        'In a 640 px window the left bar is folded and the page uses the full width. The layout is the same as the wide frame: rows stay on one line, longer text wraps inside its column, and nothing is cut off or scrolls sideways.',
        'ok', width=640))

    # ================================================================ USAGE: Claude subscription windows (J12)
    def lim_frame(sid, title, desc, groups, width=None, over='', status=''):
        inner = head() + tabs2('Limits') + '<div class="pad" style="padding-top:0">%s</div>' % groups
        return clone_page(section_of(s, 'usage-limits'), 'usage-limits', sid, title, desc, inner, width=width, over=over)

    def window(name, sub, pct, resets, amber=False, state=''):
        right = ('<span class="pillx amber">%s</span>' % state) if state else ''
        return ('<div class="pc-win"><div><b style="font-weight:400;color:var(--t1)">%s</b><small>%s</small></div>'
                '<div style="display:flex;align-items:center;gap:10px"><span class="pc-bar%s"><i style="width:%d%%"></i></span><span class="t2" style="font-size:12.5px;min-width:70px">%d%% used</span></div>'
                '<span style="display:flex;gap:8px;justify-content:flex-end;align-items:center;white-space:nowrap"><span class="t3" style="font-size:12.5px">%s</span>%s</span></div>' % (name, sub, ' amb' if amber else '', pct, pct, resets, right))

    SRC = '<div class="t3" style="font-size:12px;padding:2px 0 6px">Reported by the Claude CLI on this computer. Orbyn reads no credentials. %s</div>' % chip('', 'Not verified')
    out['usage'].append(lim_frame(
        'usage-claude-windows', 'Usage, Limits: Claude subscription windows',
        'Claude Code reports its subscription windows through its own CLI, with no prompt and no credential read by Orbyn: the 5-hour window and the weekly window, each with how much is used and when it resets. A line under the group says where the figures come from. They are marked Not verified: live, signed-in windows have not been observed in the packaged app yet, so the wording and layout are from the protocol notes.',
        grp('Claude Code · Personal') + SRC + window('5-hour window', 'Resets in 2 h 18 min', 41, 'Resets 16:20') + window('Weekly window', 'Resets Mon 9 Nov', 38, 'Resets Mon 9 Nov')))
    out['usage'].append(lim_frame(
        'usage-claude-windows-loading', 'Usage, Limits: Claude windows, loading',
        'Opening Limits asks Claude Code once; the labels stay and the figures load. Nothing shows for the first 400 ms; after that each window row shows a quiet placeholder bar. The call is the CLI’s own and never prompts.',
        grp('Claude Code · Personal') + '<div class="t3" style="font-size:12px;padding:2px 0 6px">Asking Claude Code…</div>'
        + '<div class="pc-win"><div><b style="font-weight:400;color:var(--t1)">5-hour window</b></div><div style="display:flex"><span class="pc-bar"><i style="width:0"></i></span></div><span class="t3">%s</span></div>' % spin('Loading')
        + '<div class="pc-win"><div><b style="font-weight:400;color:var(--t1)">Weekly window</b></div><div style="display:flex"><span class="pc-bar"><i style="width:0"></i></span></div><span class="t3">%s</span></div>' % spin('Loading')))
    out['usage'].append(lim_frame(
        'usage-claude-windows-near', 'Usage, Limits: a Claude window near its cap',
        'A window at 90% or more is amber, because the person may need to change what runs; the row says when it resets. The thread header shows the same window beside the engine (see thread limit near).',
        grp('Claude Code · Personal') + SRC + window('5-hour window', 'Resets in 38 min', 93, 'Resets 15:10', amber=True, state='Near the limit') + window('Weekly window', 'Resets Mon 9 Nov', 38, 'Resets Mon 9 Nov')))
    out['usage'].append(lim_frame(
        'usage-claude-windows-reached', 'Usage, Limits: a Claude window reached',
        'At 100% the row says the limit is reached and when it resets. Orbyn does not block the thread; the engine reports its own refusal in the thread. Amber because the person decides whether to wait or switch engine.',
        grp('Claude Code · Personal') + SRC + window('5-hour window', 'Resets in 1 h 02 min', 100, 'Resets 16:20', amber=True, state='Limit reached') + window('Weekly window', 'Resets Mon 9 Nov', 71, 'Resets Mon 9 Nov')))
    out['usage'].append(lim_frame(
        'usage-claude-windows-unavailable', 'Usage, Limits: Claude didn’t report its windows',
        'If the CLI answers without windows (an older version, or no subscription), the row says so in plain words and keeps the other engines. It never shows a zero. The reason is the CLI’s own: “Claude Code 2.1.318 does not report subscription windows.”',
        grp('Claude Code · Personal') + '<div class="pc-win" style="grid-template-columns:minmax(0,1fr) auto"><div><b style="font-weight:400;color:var(--t1)">Subscription windows</b><small>Claude Code 2.1.318 doesn’t report them. Update it to see them.</small></div>%s</div>' % chip('', 'Not reported')
        + grp('Codex') + window('Weekly limit', 'Resets Mon 9 Nov', 62, 'Resets Mon 9 Nov')))
    out['usage'].append(lim_frame(
        'usage-claude-windows-signedout', 'Usage, Limits: Claude signed out',
        'If Claude Code is signed out, the windows can’t be read. The row says so and links to the provider’s page, where the sign-in happens in the engine’s own way; Orbyn handles no credentials.',
        grp('Claude Code · Personal') + '<div class="pc-win" style="grid-template-columns:minmax(0,1fr) auto"><div><b style="font-weight:400;color:var(--t1)">Subscription windows</b><small>Claude Code is signed out. Sign in with the CLI, then check again.</small></div><span style="display:flex;gap:8px">%s%s</span></div>' % (btn('Open Providers', 'ghost sm'), btn('Check again', 'ghost sm'))))
    out['usage'].append(lim_frame(
        'usage-claude-windows-narrow', 'Usage, Limits: Claude windows, narrow window',
        'In a 640 px window the left bar is folded and the page uses the full width. The layout is the same as the wide frame: rows stay on one line, longer text wraps inside its column, and nothing is cut off or scrolls sideways.',
        grp('Claude Code · Personal') + SRC + window('5-hour window', 'Resets in 2 h 18 min', 41, 'Resets 16:20') + window('Weekly window', 'Resets Mon 9 Nov', 38, 'Resets Mon 9 Nov'), width=640))

    # ================================================================ USAGE: other providers' limits (J14)
    def plim(letter, name, sub, right):
        return '<div class="pc-row"><span>%s</span><span><b>%s</b><small>%s</small></span><span style="display:flex;gap:8px;align-items:center">%s</span></div>' % (tile(letter), name, sub, right)

    PROV_NOTE = '<div class="t3" style="font-size:12px;padding:2px 0 8px">Orbyn reads a limit only through the engine’s own CLI or a supported session protocol. It never reads token files or calls a provider’s quota endpoint itself, so a provider with no such route says so.</div>'
    out['usage'].append(lim_frame(
        'usage-providers', 'Usage, Limits: other providers',
        'Antigravity, OpenCode Go, Cursor and Grok each get a row. A provider whose own CLI reports a limit shows it like any other window; one whose route is not established says Not reported and why. The allowed route is settled separately for each, so a provider that reports nothing is explicit rather than blank. Everything on this page is Not verified until a real install is observed.',
        grp('Reported by each engine') + PROV_NOTE
        + plim('O', 'OpenCode Go', 'Monthly allowance', '<span class="pc-bar" style="min-width:90px"><i style="width:24%"></i></span><span class="t2" style="font-size:12.5px">24% used</span>' + NV)
        + plim('A', 'Antigravity', 'No supported route yet', chip('', 'Not reported'))
        + plim('Cu', 'Cursor', 'No supported route yet', chip('', 'Not reported'))
        + plim('G', 'Grok', 'No supported route yet', chip('', 'Not reported'))))
    out['usage'].append(lim_frame(
        'usage-providers-unsupported', 'Usage, Limits: providers with no supported route',
        'When none of the four report a limit the group says so once, in one sentence, and each provider keeps its row with the same state. Nothing here is a promise that a limit will appear; it appears when a provider’s own CLI or session protocol gives one.',
        grp('Reported by each engine') + PROV_NOTE
        + plim('O', 'OpenCode Go', 'No supported route yet', chip('', 'Not reported'))
        + plim('A', 'Antigravity', 'No supported route yet', chip('', 'Not reported'))
        + plim('Cu', 'Cursor', 'No supported route yet', chip('', 'Not reported'))
        + plim('G', 'Grok', 'No supported route yet', chip('', 'Not reported'))))
    out['usage'].append(lim_frame(
        'usage-providers-error', 'Usage, Limits: a provider’s limit couldn’t be read',
        'If an engine’s own call fails, its row says it couldn’t read the limit and keeps the last figure dimmed with its time; the other providers are unaffected. Try again asks that engine only. Red because the read failed.',
        grp('Reported by each engine') + PROV_NOTE
        + '<div class="pc-row"><span>%s</span><span><b>OpenCode Go</b><small style="color:var(--red)">Couldn’t read the limit. Last read 13:41.</small></span><span style="display:flex;gap:8px;align-items:center"><span class="pc-bar pc-dim" style="min-width:90px"><i style="width:24%%"></i></span>%s</span></div>' % (tile('O'), btn('Try again', 'ghost sm'))
        + plim('A', 'Antigravity', 'No supported route yet', chip('', 'Not reported'))))
    out['usage'].append(lim_frame(
        'usage-providers-narrow', 'Usage, Limits: other providers, narrow window',
        'In a 640 px window the left bar is folded and the page uses the full width. The layout is the same as the wide frame: rows stay on one line, longer text wraps inside its column, and nothing is cut off or scrolls sideways.',
        grp('Reported by each engine') + plim('O', 'OpenCode Go', 'Monthly allowance', '<span class="pc-bar" style="min-width:60px"><i style="width:24%"></i></span>' + NV)
        + plim('A', 'Antigravity', 'No supported route yet', chip('', 'Not reported')), width=640))

    # ================================================================ WELCOME: computers and agents (K35)
    def stepper(n, total=5):
        return ('<div class="stepper" aria-label="Step %d of %d">%s<span class="t3" style="font-size:12px">Step %d of %d</span></div>'
                % (n, total, ''.join('<i class="%s"></i>' % ('on' if i < n else '') for i in range(total)), n, total))

    def welcome(sid, title, desc, step, h, sub, body, foot, width=None):
        inner = ('<div class="doc" style="max-width:720px;gap:14px">%s<h4 style="font-size:22px">%s</h4><p class="t3" style="font-size:13px">%s</p>%s'
                 '<div style="display:flex;justify-content:space-between;align-items:center;gap:8px">%s</div></div>' % (stepper(step), h, sub, body, foot))
        return clone_page(W, 'welcome-access', sid, title, desc, inner, width=width)

    BACK_NEXT = '<span class="ghost">Back</span><span class="btn">Continue</span>'
    SKIP = '<span class="ghost">Skip</span><span class="btn">Continue</span>'
    comp = ('<div class="pc-opt on"><span class="radio on" style="margin-top:3px"></span><div><b>This computer</b><small>Sam’s MacBook Pro · macOS 15 · Orbyn’s service runs here. Agents, projects and history stay on it.</small></div>%s</div>' % chip('ok', 'Ready'))
    out['welcome'].append(welcome(
        'welcome-computers', 'Welcome: Your computer', 'Step 1 of 5 in the longer welcome. The computers step shows the one computer Orbyn runs on and what it found there. Setting up other computers is outside the beta, so the step says so instead of offering it. The earlier three-step welcome frames keep their wording and would read “Step 3 of 5” to “Step 5 of 5”.',
        1, 'Your computer', 'Orbyn runs on this computer. You can skip this step.',
        '<div style="display:flex;flex-direction:column;gap:8px">%s<div class="pc-opt off"><span class="radio" style="margin-top:3px"></span><div><b>Another computer</b><small>Work on a project that lives on a different computer.</small></div>%s</div></div>' % (comp, PLN), SKIP))
    out['welcome'].append(welcome(
        'welcome-computers-found', 'Welcome: What Orbyn found on this computer', 'The computers step lists what Orbyn found here, in four short rows: the toolchain checks that matter for the first run. A missing item is a note with the vendor’s steps, never a blocker; every row is skippable.',
        1, 'Your computer', 'Orbyn checked what it can use here.',
        '<div class="tbl"><div class="pc-row"><span>%s</span><span><b>Git</b><small>2.47 · found</small></span>%s</div><div class="pc-row"><span>%s</span><span><b>Node</b><small>22.11 · found</small></span>%s</div>'
        '<div class="pc-row"><span>%s</span><span><b>Xcode command line tools</b><small>Not found · needed only for the iOS Simulator</small></span>%s</div></div>' % (ic('i-check'), chip('ok', 'Ready'), ic('i-check'), chip('ok', 'Ready'), ic('i-info'), chip('', 'Optional')), BACK_NEXT))

    def arow(letter, name, sub, right):
        return '<div class="pc-row"><span>%s</span><span><b>%s</b><small>%s</small></span><span style="display:flex;gap:8px;align-items:center">%s</span></div>' % (tile(letter), name, sub, right)

    ag = ('<div class="tbl">' + arow('C', 'Claude Code', '2.1.318 · signed in', chip('ok', 'Ready'))
          + arow('X', 'Codex', '0.166.0 · needs sign-in. Run codex login in a terminal.', chip('', 'Needs sign-in') + btn('Check again', 'ghost sm'))
          + arow('O', 'OpenCode', '2.2.5 · found. Add a model in its own config.', chip('', 'Needs a model') + btn('Check again', 'ghost sm'))
          + arow('Cu', 'Cursor', 'Not installed. Orbyn installs nothing itself.', btn('Open Cursor’s instructions · cursor.com', 'ghost sm') + chip('', 'Example')) + '</div>')
    out['welcome'].append(welcome(
        'welcome-agents', 'Welcome: Your agents', 'Step 2 of 5. Each agent Orbyn can use is listed with what it still needs: signed in, needs sign-in, needs a model, or not installed. Orbyn installs nothing and handles no credentials; the row says what to do in the engine’s own way and Check again looks once more. Every agent can be skipped, and at least one ready agent is not required to continue.',
        2, 'Your agents', 'These are the agents on this computer and what each one still needs.', ag, SKIP))
    out['welcome'].append(welcome(
        'welcome-agents-none', 'Welcome: No agents found', 'If no agent is found the step says so plainly, shows where each vendor explains the install (domain only, URLs are examples that Engineering confirms) and still lets the person continue and add one later in Settings › Providers.',
        2, 'Your agents', 'Orbyn didn’t find an agent on this computer yet.',
        '<div class="pc-card"><h4>Install one, then come back</h4><p>Claude Code, Codex and OpenCode are installed by their own makers. Orbyn installs nothing and keeps no keys.</p><div style="display:flex;gap:8px;flex-wrap:wrap">%s%s%s</div><div style="display:flex;gap:8px;align-items:center"><span class="ghost sm">%s Check again</span>%s</div></div>'
        % (btn('Claude Code · claude.com', 'ghost sm'), btn('Codex · openai.com', 'ghost sm'), btn('OpenCode · opencode.ai', 'ghost sm'), ic('i-refresh'), chip('', 'Example')), SKIP))
    out['welcome'].append(welcome(
        'welcome-agents-checking', 'Welcome: Checking for agents', 'While Orbyn looks, the labels stay and each row shows a quiet spinner after 400 ms. Nothing shows for a faster check. Continue stays available.',
        2, 'Your agents', 'Looking for agents on this computer…',
        '<div class="tbl">' + ''.join('<div class="pc-row"><span>%s</span><span><b>%s</b><small>Checking…</small></span>%s</div>' % (tile(l), n, spin('Checking')) for l, n in (('C', 'Claude Code'), ('X', 'Codex'), ('O', 'OpenCode'))) + '</div>', SKIP))
    out['welcome'].append(welcome(
        'welcome-agents-narrow', 'Welcome: Your agents, narrow window', 'In a 640 px window the left bar is folded and the page uses the full width. The layout is the same as the wide frame: rows stay on one line, longer text wraps inside its column, and nothing is cut off or scrolls sideways.',
        2, 'Your agents', 'These are the agents on this computer and what each still needs.',
        '<div class="tbl">' + arow('C', 'Claude Code', '2.1.318 · signed in', chip('ok', 'Ready')) + arow('X', 'Codex', 'Needs sign-in', chip('', 'Needs sign-in')) + '</div>', SKIP, width=640))
    out['welcome'].append(T.settings(
        'welcome-reopen', 'Settings · General: reopening the welcome steps',
        'The welcome opens once per device on the empty home and stays open while the person adds or trusts something elsewhere. Welcome steps in Settings › General reopens it at the first unfinished step; finished steps show a check, and skipping a step never marks it done. The same item is in the command palette.',
        list_ph('General') + '<div class="pad" style="gap:0px">' + srow('Welcome steps', 'Two steps are unfinished: Agents and Add a project.', btn('Continue where I left off', 'btn')) + srow('Finished steps', 'Your computer', ic('i-check')) + '</div>', nav_on='General'))

    # ================================================================ HOSTS (F3)
    def host_row(letter, name, sub, state, right):
        return ('<div class="tr" style="grid-template-columns:28px minmax(0,1fr) 150px 150px"><span>%s</span><span><b style="font-weight:500">%s</b><br><span class="t3" style="font-size:12px">%s</span></span><span>%s</span><span>%s</span></div>'
                % (tile(letter), name, sub, state, right))

    def hosts_page(rows, extra='', title='Source control'):
        return (list_ph(title) + '<div class="pad" style="gap:0px"><div style="display:flex;align-items:center;padding:16px 0 8px"><span class="grp" style="padding:0;flex:1">Hosts</span><span class="ghost sm">%s Rescan</span></div><div class="tbl">%s</div>%s</div>'
                % (ic('i-refresh'), rows, extra))

    MOREB = '<span class="icb" role="button" aria-haspopup="menu" aria-label="More" title="More">%s</span>' % ic('i-more')
    on_row = host_row('G', 'GitHub', 'github.com · sam-arden', '<span class="pillx">%s Signed in</span>' % ic('i-check'), btn('Sign out', 'ghost sm') + MOREB)
    out['host'].append(T.settings(
        'host-picker-off', 'Settings · Source control: a host turned off',
        'Each host Orbyn found has an on switch. Turning a host off stops Orbyn using it: its pull requests and checks leave the lists and a repository on it opens without them. Orbyn keeps no account for it and nothing is deleted. The row is dimmed with Off and Turn on. What it does not do is choose between accounts: that is Planned (next frames).',
        hosts_page(on_row + '<div class="pc-dim">' + host_row('L', 'GitLab', 'gitlab.com', chip('', 'Off'), btn('Turn on', 'ghost sm')) + '</div>'), nav_on='Source control'))
    menu_h = menu([('i-stop', 'Turn off', '', ''), ('i-refresh', 'Rescan this host', '', ''), ('i-lock', 'Sign out', '', '')], 'right:22px;top:156px;width:210px', 'GitHub')
    out['host'].append(T.settings(
        'host-picker-menu', 'Settings · Source control: the host menu',
        'The ⋯ on a host opens Turn off, Rescan this host and Sign out. Turning a host off asks nothing; signing out says that nothing is deleted. Both are undone in the same row.',
        hosts_page(on_row + host_row('L', 'GitLab', 'gitlab.com', '<span class="pillx amber">Not signed in</span>', btn('Sign in', 'btn sm'))), nav_on='Source control', over=menu_h))
    out['host'].append(T.settings(
        'host-picker-accounts', 'Settings · Source control: an account per host (Planned)',
        '<span class="st planned" style="vertical-align:middle"><i class="sd"></i>Planned</span> More than one account on one host, with a picker per host and account management, is outside the local build: the parity list keeps only turning a host on or off. It is drawn so the host row has a place for the picker; today a host has one sign-in.',
        hosts_page(host_row('G', 'GitHub', 'github.com · Account', '<span class="sel">sam-arden%s</span>' % ic('i-down'), PLN)
                   + host_row('G', 'GitHub', 'github.com · Account', '<span class="sel">acme-work%s</span>' % ic('i-down'), PLN)), nav_on='Source control'))
    out['host'].append(T.settings(
        'host-picker-narrow', 'Settings · Source control: hosts, narrow window',
        'In a 640 px window the left bar is folded and the page uses the full width. The layout is the same as the wide frame: rows stay on one line, longer text wraps inside its column, and nothing is cut off or scrolls sideways.',
        hosts_page(on_row + host_row('L', 'GitLab', 'gitlab.com', chip('', 'Off'), btn('Turn on', 'ghost sm'))), nav_on='Source control', collapsed=True))

    # ================================================================ SCOPED ACCESS (L27)
    def scope_row(code, name, small, right):
        return '<div class="pc-sc"><span><b style="font-weight:400;color:var(--t1)">%s</b> <code>%s</code><small>%s</small></span><span>%s</span></div>' % (name, code, small, right)

    GUARD = ('<div class="pc-card"><h4>This computer only</h4><p>Orbyn answers requests from the app on this computer. Each request must come with the launch token and from an address and page Orbyn trusts. Other computers and websites are refused.</p></div>')
    out['scopes'].append(T.settings(
        'scopes-local', 'Settings · Maintenance: local access',
        'The beta’s guarded access is local: a request must use the local route, carry the launch token that was made when the app started, and come from a trusted Host and Origin. This page shows that state read-only; there is nothing to configure. The permission scopes for outside clients are Planned (next frames) and are outside the local build.',
        back_ph('Maintenance', 'Access') + '<div class="pad" style="gap:0px">' + GUARD
        + srow('Local route', 'The app talks to Orbyn’s service on this computer only.', chip('ok', 'On'))
        + srow('Launch token', 'Made when the app starts. It is never written to a file you share.', chip('ok', 'Checked'))
        + srow('Host and Origin', 'Requests from other sites or addresses are refused.', chip('ok', 'Checked'))
        + srow('Outside clients', 'Other apps or computers asking for access with scopes.', PLN) + '</div>', nav_on='Maintenance'))
    out['scopes'].append(T.settings(
        'scopes-refused', 'Settings · Maintenance: a refused request',
        'When a request fails a local check it is refused and recorded: what was refused (which check), when, and from where, in words. The latest refusals show on this page; nothing is allowed by default and nothing asks the person to approve it, because a request that fails these checks is not from Orbyn.',
        back_ph('Maintenance', 'Access') + '<div class="pad" style="gap:0px">' + GUARD
        + '<div class="grp" style="padding:18px 0 4px">Recent refusals</div><div class="tbl">'
        '<div class="pc-row"><span>%s</span><span><b>A page on another site tried to reach Orbyn</b><small>Refused: the page’s Origin is not trusted · 14:02</small></span>%s</div>'
        '<div class="pc-row"><span>%s</span><span><b>A request had no launch token</b><small>Refused: missing token · 13:47</small></span>%s</div></div></div>' % (ic('i-x'), chip('', 'Refused'), ic('i-x'), chip('', 'Refused')), nav_on='Maintenance'))
    SC = [
        ('orchestration:read', 'See threads and runs', 'Read threads, messages and run state.'),
        ('orchestration:operate', 'Start and steer runs', 'Start a run, send a message, stop a run.'),
        ('settings:write', 'Change settings', 'Change app and project settings.'),
        ('providers:manage', 'Manage providers', 'Add, remove and update engines.'),
        ('environment:maintain', 'Maintain the app', 'Repair, restart and clear caches.'),
        ('preview:operate', 'Use the Preview', 'Open and drive a previewed page.'),
        ('diagnostics:read', 'Read diagnostics', 'Read logs and diagnostic reports.'),
        ('terminal:read', 'See terminals', 'Read terminal output.'),
        ('terminal:operate', 'Use terminals', 'Run commands in a terminal.'),
        ('source-control:write', 'Change source control', 'Commit, push and open pull requests.'),
        ('filesystem:read', 'Read files', 'Read files in allowed folders.'),
        ('filesystem:write', 'Change files', 'Create, edit and delete files in allowed folders.'),
        ('access:read', 'See who has access', 'List clients and their scopes.'),
        ('access:write', 'Manage access', 'Grant and revoke access.'),
        ('relay:read', 'See remote connections', 'Read remote connection state.'),
        ('relay:write', 'Manage remote connections', 'Open and close remote connections.'),
    ]
    out['scopes'].append(T.settings(
        'scopes-list', 'Settings · Maintenance: the 16 permission scopes (Planned)',
        '<span class="st planned" style="vertical-align:middle"><i class="sd"></i>Planned</span> An outside client would ask for some of sixteen scopes, each a plain sentence here with its code name in small type. Remote permission scopes are outside the local build: the parity list keeps only the local checks. The wording is a proposal built from the contract’s names; Products Research confirms it before anyone builds. Grouped by what they touch: runs, settings, files and terminals, source control, access.',
        back_ph('Maintenance', 'Access') + '<div class="pad" style="gap:0px"><div class="t3" style="font-size:12.5px;padding:4px 0 8px">What an outside client can be allowed to do. Each scope is separate. %s</div>' % PLN
        + grp('Threads and runs') + ''.join(scope_row(c, n, d, '<span class="tgl"></span>') for c, n, d in SC[:2])
        + grp('Settings and the app') + ''.join(scope_row(c, n, d, '<span class="tgl"></span>') for c, n, d in SC[2:7])
        + grp('Terminals and files') + ''.join(scope_row(c, n, d, '<span class="tgl"></span>') for c, n, d in SC[7:9] + SC[10:12])
        + grp('Source control') + ''.join(scope_row(c, n, d, '<span class="tgl"></span>') for c, n, d in SC[9:10])
        + grp('Access and remote connections') + ''.join(scope_row(c, n, d, '<span class="tgl"></span>') for c, n, d in SC[12:16]) + '</div>', nav_on='Maintenance'))
    out['scopes'][-1] = out['scopes'][-1].replace('<div class="app uni has-side">', '<div class="app uni has-side" style="height:1180px">', 1)
    out['scopes'].append(T.settings(
        'scopes-editor', 'Settings · Maintenance: choosing a client’s scopes (Planned)',
        '<span class="st planned" style="vertical-align:middle"><i class="sd"></i>Planned</span> An outside client has its own scope list: switches per scope, the guarded ones (Change files, Use terminals, Change source control, Manage access) marked, and Save. Granting the guarded scopes asks once more and names what each allows. Nothing is on by default.',
        back_ph('Access', 'Client: “Review bot”') + '<div class="pad" style="gap:0px">'
        + ''.join(scope_row(c, n, d, ('' if c in ('orchestration:read', 'diagnostics:read') else chip('', 'Guarded') + ' ') + '<span class="tgl%s"></span>' % (' on' if c in ('orchestration:read', 'diagnostics:read') else '')) for c, n, d in (SC[0], SC[6], SC[8], SC[9], SC[11]))
        + '<div style="display:flex;gap:8px;justify-content:flex-end;padding-top:14px">%s%s</div></div>' % (btn('Cancel', 'ghost'), btn('Save', 'btn')), nav_on='Maintenance'))
    req = ('<div class="dlg" role="dialog" aria-label="Access request" style="position:absolute;left:50%;top:44%;transform:translate(-50%,-50%);width:460px;z-index:7">'
           '<h3 style="margin:0;font-size:16px;font-weight:600">“Review bot” asks for access</h3><p style="margin:0;font-size:12.5px;color:var(--t3);line-height:1.5">It asks for three scopes. Nothing is allowed until you say so.</p>'
           + scope_row('orchestration:read', 'See threads and runs', 'Read threads, messages and run state.', chip('', 'Asked'))
           + scope_row('filesystem:write', 'Change files', 'Create, edit and delete files in allowed folders.', '<span class="pillx amber">Guarded</span>')
           + scope_row('source-control:write', 'Change source control', 'Commit, push and open pull requests.', '<span class="pillx amber">Guarded</span>')
           + '<div style="display:flex;gap:8px;justify-content:flex-end;margin-top:6px">%s%s</div></div>' % (btn('Deny', 'ghost'), btn('Allow these three', 'btn')))
    out['scopes'].append(T.settings(
        'scopes-request', 'Settings · Maintenance: a client asks for scopes (Planned)',
        '<span class="st planned" style="vertical-align:middle"><i class="sd"></i>Planned</span> When an outside client asks for scopes, a dialog lists each in plain words with its guarded ones marked amber, because the person must decide. Deny is the default action; Allow names exactly what is granted.',
        back_ph('Maintenance', 'Access') + '<div class="pad" style="gap:0px">' + GUARD + '</div>', nav_on='Maintenance', over='<div class="scrim"></div>' + req))
    out['scopes'].append(T.settings(
        'scopes-revoked', 'Settings · Maintenance: a client’s access revoked (Planned)',
        '<span class="st planned" style="vertical-align:middle"><i class="sd"></i>Planned</span> Revoking takes effect at once: the client’s next request is refused and the row says Revoked with the time. The list keeps the client for the record and offers Remove.',
        back_ph('Maintenance', 'Access') + '<div class="pad" style="gap:0px"><div class="grp" style="padding:18px 0 4px">Clients</div><div class="tbl">'
        '<div class="pc-row"><span>%s</span><span><b>Review bot</b><small>3 scopes · revoked 14:20</small></span><span style="display:flex;gap:8px">%s%s</span></div></div></div>' % (ic('i-plug'), chip('', 'Revoked'), btn('Remove', 'ghost sm')), nav_on='Maintenance'))
    out['scopes'].append(T.settings(
        'scopes-narrow', 'Settings · Maintenance: local access, narrow window',
        'In a 640 px window the left bar is folded and the page uses the full width. The layout is the same as the wide frame: rows stay on one line, longer text wraps inside its column, and nothing is cut off or scrolls sideways.',
        back_ph('Maintenance', 'Access') + '<div class="pad" style="gap:0px">' + GUARD + srow('Local route', 'Orbyn’s service on this computer only.', chip('ok', 'On')) + srow('Host and Origin', 'Other sites are refused.', chip('ok', 'Checked')) + '</div>', nav_on='Maintenance', collapsed=True))

    # ================================================================ CLAUDE TASK LISTS (C10) and rich questions (C40)
    def tl_you(t):
        return '<div class="you">%s</div>' % t

    def tasks_block(items, head_right=''):
        rows = ''.join('<div class="pc-task%s"><span>%s</span><span class="t">%s</span><small>%s</small></div>' % (' done' if st == 'done' else '', ic('i-check') if st == 'done' else ('<i class="spin" aria-label="Working"></i>' if st == 'run' else '<span style="width:13px;height:13px;border-radius:50%;box-shadow:inset 0 0 0 1.5px var(--line2);display:inline-block"></span>'), txt, note) for st, txt, note in items)
        done = sum(1 for st, _, _ in items if st == 'done')
        return ('<div class="pa-sum"><div class="pa-h">%s<b>Tasks</b><span class="t3" style="font-size:12.5px">%d of %d done</span><span style="margin-left:auto">%s</span></div>%s</div>' % (ic('i-list'), done, len(items), head_right, rows))

    ITEMS = [('done', 'Read the redirect handler', ''), ('done', 'Write a failing test for /home', ''), ('run', 'Change the handler to use next', 'Working'), ('', 'Run the auth tests', ''), ('', 'Update the login docs', '')]
    out['tasklist'].append(T.chat(
        'tasklist-row', 'Claude task lists: the Tasks row', 'When Claude uses its task tools, the thread shows one Tasks row in the same place as the plan checklist: a count, then each task with its state. It appears only when the engine uses these tools; Orbyn sets no flag and nothing is drawn for an engine that does not. A live run with the modern task tools is not observed yet, so this frame is from the driver’s tests.',
        tl_you('Fix the login redirect and keep a task list.') + tasks_block(ITEMS, head_right=NV)))
    out['tasklist'].append(T.chat(
        'tasklist-expanded', 'Claude task lists: all tasks done', 'When every task is done the row collapses to one line, “Tasks · 5 of 5 done”, and opens on click. Struck-through text and a check mark show finished tasks; nothing is amber.',
        tl_you('Fix the login redirect and keep a task list.') + tasks_block([('done', t, '') for _, t, _ in ITEMS])))
    out['tasklist'].append(T.chat(
        'tasklist-subagent', 'Claude task lists: a subagent’s tasks', 'A subagent’s tasks show under its own heading in the row, with its name; the driver reports them with a parent id when it has one. A subagent that creates tasks by text only has no parent id yet, so those tasks are listed at the top level with a note: Not verified.',
        tl_you('Review the redirect change.') + tasks_block([('done', 'Read the diff', ''), ('run', 'Check the new test', 'explorer')], head_right=chip('', 'Subagent: explorer'))))
    out['tasklist'].append(T.chat(
        'tasklist-failed', 'Claude task lists: an update failed', 'A failed task update leaves the list as it was and shows a tool failure in the thread with the engine’s own reason. The row is not changed to match what the agent said it did.',
        tl_you('Mark the tests task done.') + tasks_block(ITEMS) + '<div class="pa-sum" style="margin-top:8px"><div class="pa-h"><span style="color:var(--red)">%s</span><b>TaskUpdate failed</b><span class="t3" style="font-size:12.5px">Task not found: “Run the auth tests”</span></div></div>' % ic('i-alert')))
    out['tasklist'].append(T.chat(
        'tasklist-none', 'Claude task lists: an engine without task tools', 'An engine that does not use task tools shows no Tasks row and no empty one. The plan checklist stays as it is for engines that use it.',
        tl_you('Fix the login redirect.') + '<div class="t3" style="font-size:12.5px">Working… no task list.</div>', engine='GPT-5.5'))

    def qcard(inner, title='Which target should the redirect use?'):
        return '<div class="pc-q"><h5>%s</h5>%s<div style="display:flex;gap:8px;flex-wrap:wrap;justify-content:flex-end">%s%s</div></div>' % (title, inner, btn('Something else', 'ghost'), btn('Use next', 'btn'))

    out['question'].append(T.chat(
        'question-rich-markdown', 'Question: Markdown prose and a diagram', 'A question’s prose keeps its Markdown: emphasis, lists and code. A diagram written as Mermaid renders as a diagram in the same card; anything the renderer does not accept stays plain text. Choices sit under the content as in any question.',
        qcard('<p>The handler ignores <code>next</code>. Two ways to fix it:</p><ul><li><b>Use <code>next</code></b> when it points inside the app.</li><li>Always go to <code>/home</code>.</li></ul><div class="pc-dgm"><span>/login?next=/billing</span><span>→</span><span>check</span><span>→</span><span>/billing</span></div>')))
    out['question'].append(T.chat(
        'question-rich-image', 'Question: an image from the project', 'A question that names an image inside the thread’s checkout shows it as an image, loaded from this thread’s own files route; the path is resolved against the thread’s folder. A missing file, a path outside the checkout, a file: address and a question with no thread stay plain text, never an empty box.',
        qcard('<p>Is this the screen you mean?</p><div class="pc-img">docs/login-redirect.png · 1280 × 800</div>')))
    out['question'].append(T.chat(
        'question-rich-remote', 'Question: a remote image becomes a link', 'An image at a web address is never loaded into the card. It becomes a link with its domain, which opens in the browser, so a question can’t make Orbyn fetch anything from the web.',
        qcard('<p>See the mock-up:</p><p>%s <span class="t3" style="font-size:12px">images.example.com · opens in your browser</span></p>' % tlink('login-redirect.png'))))
    out['question'].append(T.chat(
        'question-rich-inert', 'Question: content that stays text', 'Raw HTML or SVG in a question stays text: it is shown as written, with no script, picture or frame created. The same holds for a missing image, a path outside the checkout and a file: address. Nothing here is hidden or executed.',
        qcard('<p>Raw tags stay as text:</p><p><code>&lt;svg onload=…&gt;</code> <code>&lt;script&gt;…&lt;/script&gt;</code></p><p class="t3" style="font-size:12.5px">docs/missing.png: file not found</p>')))
    out['question'].append(T.chat(
        'question-rich-narrow', 'Question: rich content, narrow window', 'In a 640 px window the left bar is folded and the page uses the full width. The layout is the same as the wide frame: rows stay on one line, longer text wraps inside its column, and nothing is cut off or scrolls sideways.',
        qcard('<p>The handler ignores <code>next</code>.</p><div class="pc-img">docs/login-redirect.png</div>'), width=640))

    # ================================================================ UPDATE TRACKS (P6)
    def track(name, small, on=False, off=False, badge=''):
        return '<div class="pc-opt%s%s"><span class="radio%s" style="margin-top:3px"></span><div><b>%s</b><small>%s</small></div><span style="margin-left:auto">%s</span></div>' % (' on' if on else '', ' off' if off else '', ' on' if on else '', name, small, badge)

    def tracks_page(body, sub=''):
        return back_ph('Maintenance', 'App updates') + '<div class="pad" style="gap:0px">' + srow('Version', '0.1.0 (1) · up to date', btn('Check for updates', 'ghost')) + '<div class="grp" style="padding:18px 0 4px">Update track</div>' + body + sub + '</div>'

    NIGHT = track('Nightly', 'A build every night. Newer, and sometimes broken.', off=True, badge=PLN)
    out['tracks'].append(T.settings(
        'update-tracks', 'Settings · Maintenance: update tracks',
        'Stable is the only track that exists: it is selected and Nightly is shown dimmed and marked Planned, because no Nightly build is published yet, so there is nothing to switch to. The control exists so the setting has a place; choosing Nightly does nothing today. The command line installers already take ORBYN_CHANNEL=nightly, which is a separate path.',
        tracks_page('<div style="display:flex;flex-direction:column;gap:8px">%s%s</div>' % (track('Stable', 'Tested releases. Recommended.', on=True, badge=chip('ok', 'Current')), NIGHT)), nav_on='Maintenance'))
    sw = ('<div class="scrim"></div><div class="dlg" role="dialog" aria-label="Switch to Nightly" style="position:absolute;left:50%%;top:44%%;transform:translate(-50%%,-50%%);width:440px;z-index:7">'
          '<h3 style="margin:0;font-size:16px;font-weight:600">Switch to Nightly?</h3><p style="margin:0;font-size:12.5px;color:var(--t3);line-height:1.5">Nightly builds are tested less and can break. Your threads and settings stay. You can switch back to Stable, and Orbyn will install it on the next check.</p>'
          '<div style="display:flex;gap:8px;justify-content:flex-end;margin-top:6px">%s%s</div></div>' % (btn('Cancel', 'ghost'), btn('Switch to Nightly', 'btn')))
    out['tracks'].append(T.settings(
        'update-tracks-switch', 'Settings · Maintenance: switching to Nightly (Planned)',
        '<span class="st planned" style="vertical-align:middle"><i class="sd"></i>Planned</span> Once a Nightly build exists, choosing it asks once: what changes, that data stays, and that switching back is possible. The dialog is drawn now so the words are settled; it is not built.',
        tracks_page('<div style="display:flex;flex-direction:column;gap:8px">%s%s</div>' % (track('Stable', 'Tested releases. Recommended.', on=True), track('Nightly', 'A build every night. Newer, and sometimes broken.', badge=PLN))), nav_on='Maintenance', over=sw))
    out['tracks'].append(T.settings(
        'update-tracks-nightly', 'Settings · Maintenance: on the Nightly track (Planned)',
        '<span class="st planned" style="vertical-align:middle"><i class="sd"></i>Planned</span> On Nightly the page says so near the version, with the build’s date, and the update check uses Nightly’s own endpoint. A banner explains the track in one sentence; red is not used.',
        tracks_page('<div style="display:flex;flex-direction:column;gap:8px">%s%s</div>' % (track('Stable', 'Tested releases. Recommended.'), track('Nightly', 'A build every night. Newer, and sometimes broken.', on=True, badge=chip('', 'Current'))), banner('info', 'i-info', 'You are on Nightly. This build is from 8 Nov. Orbyn checks for the next one every day.')), nav_on='Maintenance'))
    out['tracks'].append(T.settings(
        'update-tracks-back', 'Settings · Maintenance: back to Stable (Planned)',
        '<span class="st planned" style="vertical-align:middle"><i class="sd"></i>Planned</span> Choosing Stable from Nightly installs the newest Stable on the next check. Until it is installed the page says it is waiting, and Nightly keeps working. If Stable is older than the running build, the page says that the app will go back a version and asks first.',
        tracks_page('<div style="display:flex;flex-direction:column;gap:8px">%s%s</div>' % (track('Stable', 'Tested releases. Recommended.', on=True), track('Nightly', 'A build every night. Newer, and sometimes broken.', badge=chip('', 'Running'))), banner('', 'i-info', 'Stable will be installed on the next check. Nightly keeps working until then.', btn('Check now', 'ghost sm'))), nav_on='Maintenance'))
    out['tracks'].append(T.settings(
        'update-tracks-narrow', 'Settings · Maintenance: update tracks, narrow window', 'In a 640 px window the left bar is folded and the page uses the full width. The layout is the same as the wide frame: rows stay on one line, longer text wraps inside its column, and nothing is cut off or scrolls sideways.',
        tracks_page('<div style="display:flex;flex-direction:column;gap:8px">%s%s</div>' % (track('Stable', 'Tested releases.', on=True, badge=chip('ok', 'Current')), NIGHT)), nav_on='Maintenance', collapsed=True))

    # ================================================================ SPEC SHEETS (K25, P23, P24)
    def spec_page(sid, title, desc, rows, h=('Item', 'What it does', 'State')):
        body = ('<div class="pc-doc"><h4 style="font-size:22px;margin:6px 0 0">%s</h4><p class="t3" style="font-size:13px;margin:0 0 6px">%s</p><div class="pc-tab h"><span>%s</span><span>%s</span><span>%s</span></div>%s</div>'
                % (title, desc, h[0], h[1], h[2], ''.join('<div class="pc-tab"><b>%s</b><span>%s</span><span>%s</span></div>' % r for r in rows)))
        return clone_page(W, 'welcome-access', sid, title, desc, body)

    out['spec'].append(spec_page(
        'spec-native-dock', 'Spec: the Dock badge',
        'A short spec, not a mock-up. The badge is a count on the app’s Dock icon (macOS) and shows how many threads need a look.',
        [('Count', 'Unread threads plus runs waiting on the person (approvals, questions). Zero shows no badge.', 'Counted by the service: unit and real-service tests. Seen on a packaged macOS app: not yet.'),
         ('When it changes', 'On every change of either count; clearing a thread’s unread state lowers it at once.', 'Built'),
         ('Wording', 'A number only, up to 99; 100 or more shows “99+”.', 'Proposed'),
         ('Other platforms', 'Windows shows an overlay count on the taskbar icon; Linux shows none.', 'Not verified')]))
    out['spec'].append(spec_page(
        'spec-native-menus', 'Spec: native View, Edit and Window menus',
        'What the native menus contain on macOS and what has been pressed on a real app. Orbyn’s own commands stay in the app; these are the platform’s.',
        [('View · Reload, Force Reload', 'Reload the window; Force Reload also clears the cache.', 'Built; not pressed on a real app'),
         ('View · Developer Tools', 'Open the web inspector for the app window.', 'Built; not pressed on a real app'),
         ('View · Actual Size, Zoom In, Zoom Out', 'Change the window’s zoom, including the keypad keys; the level is kept.', 'Built; seen working and restored'),
         ('View · Full Screen', 'Enter or leave full screen.', 'Built'),
         ('Edit · Paste as Plain Text', 'Paste without formatting.', 'Built; not pressed on a real app'),
         ('Edit · Speech', 'macOS Speech: start and stop speaking.', 'Built; not pressed on a real app'),
         ('Window · Minimize, Zoom', 'The platform’s window commands.', 'Built'),
         ('File · Settings, Close Window', 'Open Settings; close the window without quitting.', 'Built')], h=('Menu · item', 'What it does', 'State')))
    return out
