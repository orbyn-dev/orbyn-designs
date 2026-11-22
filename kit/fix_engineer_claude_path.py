#!/usr/bin/env python3
"""Engineer page: the Claude path (Claude (SDK) and Claude (CLI)), Planned until orbyn-engineering step 5 of docs/sdk-default-plan.md merges.

Read against the app (read only, origin/main 4166056bb): docs/sdk-default-plan.md (step 5), web/src/features/enginehost/{gaps.ts,hostText.ts,HostUi.tsx},
web/src/features/settings/engineHost/*, crates/orbyn-core/src/agents/driver/host/{state.rs,outcome.rs,pool.rs}, and Eng 3's strings (the coordinator's message).

What the code says (it decides):
- Nothing of the setting exists: no claude_engine_path key, no Claude (SDK) or Claude (CLI) label anywhere; the engine is still "Claude Code" and the host is opt-in
  through ORBYN_ENGINE_HOST_CLAUDE=1. So every frame here is Planned.
- Built and reused: the picker's host state row (PickerGapRow), the line above the composer (ComposerHostLine), the Providers detail page and its host card.
  The service sentences are state.rs problem(): "The engine host stopped and is restarting." / "The engine host is unavailable after repeated failures: <reason>" /
  "The engine host does not match this app version (app protocol N, host protocol M). Update Orbyn." and outcome.rs "The engine host stopped. Your work in the project is kept; send your message again."

New frames: NEW (36). Idempotent: does nothing when claude-path-picker-sdk exists. `--out PATH` writes to PATH and leaves the artifact alone.
All counts asserted; the bytes outside the new and changed sections (TOC links and the screen count aside) are asserted identical."""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None
src = open(PATH, encoding='utf-8').read()
out = src

PICK_IDS = ['picker-sdk', 'picker-cli', 'picker-not-found', 'picker-signed-out', 'picker-host-unavailable', 'picker-host-mismatch', 'picker-host-restarting']
THREAD_IDS = ['thread-cli-switch', 'thread-host-restarting', 'thread-host-unavailable', 'thread-host-mismatch', 'thread-run-cut']
SET_IDS = ['settings-sdk', 'settings-cli', 'settings-host-restarting', 'settings-host-unavailable', 'settings-host-mismatch']
PROV_IDS = ['providers-list']
BASES = PICK_IDS + THREAD_IDS + SET_IDS + PROV_IDS
NEW = []
for b in BASES:
    NEW += ['claude-path-' + b, 'claude-path-' + b + '-narrow']
assert len(NEW) == 36 and len(set(NEW)) == 36, len(NEW)
CHANGED = ['enginehost-detail-running']

if 'id="claude-path-picker-sdk"' in out:
    assert all(('id="%s"' % n) in out for n in NEW)
    print('already applied: nothing to do')
    sys.exit(0)
assert not any(('id="%s"' % n) in out for n in NEW)


def sec(text, sid):
    ms = list(re.finditer(r'<section id="%s">.*?</section>' % re.escape(sid), text, re.S))
    assert len(ms) == 1, (sid, len(ms))
    return ms[0]


def balanced(t, start, tag):
    assert t.startswith('<' + tag, start), t[start:start + 40]
    depth = 0
    for m in re.finditer(r'<%s\b|</%s>' % (tag, tag), t[start:]):
        depth += 1 if not m.group(0).startswith('</') else -1
        if depth == 0:
            return start + m.end()
    raise AssertionError('unbalanced')


def replace_block(t, start_marker, new, tag='div'):
    assert t.count(start_marker) == 1, start_marker
    i = t.index(start_marker)
    return t[:i] + new + t[balanced(t, i, tag):]


n_before = len(re.findall(r'<section id=', src))
m_count = re.search(r'Sample data, not a real workspace\. (\d+) screens', src)
assert m_count and int(m_count.group(1)) == n_before, (m_count and m_count.group(1), n_before)


# ================================================================ changed captions (text only)
def edit(sid, old, new, count=1):
    global out
    m = sec(out, sid)
    s = m.group(0)
    assert s.count(old) == count, (sid, old[:90], s.count(old))
    out = out[:m.start()] + s.replace(old, new) + out[m.end():]


edit('enginehost-detail-running', 'On Claude Code the host is used only when the Agent SDK path is on; the CLI driver stays the default for subscription sign-in until Anthropic approves in writing, so with the flag off this group reads Not used.',
     'On Claude Code the host is used only on the SDK path. The decision of 2026-11-22 makes the SDK the default and the CLI the person’s choice (claude-path-settings-sdk, claude-path-settings-cli, Planned; docs/sdk-default-plan.md, step 5); '
     'until that step merges the app keeps the host opt-in (ORBYN_ENGINE_HOST_CLAUDE=1) and this group reads Not used with the flag off.')

# ================================================================ pieces
SVG_ALERT = ('<svg class="ic" aria-hidden="true" viewBox="0 0 24 24" style="flex:none;width:14px;height:14px;color:%s"><circle cx="12" cy="12" r="10"/><path d="M12 8v4"/><path d="M12 16h.01"/></svg>')
HELP_SDK = 'Runs through Orbyn’s engine host with the Claude Agent SDK, using your own Claude Code. Default.'
HELP_CLI = 'Runs your Claude Code directly, without the engine host.'
SET_HELP = 'SDK runs Claude through Orbyn’s engine host, using your own Claude Code. CLI runs your Claude Code directly. Your threads keep their history on both.'
S_RESTARTING = 'The engine host stopped and is restarting.'
S_UNAVAILABLE = 'The engine host is unavailable after repeated failures: the engine host closed its output'
S_MISMATCH = 'The engine host does not match this app version (app protocol 1, host protocol 2). Update Orbyn.'
S_CUT = 'The engine host stopped. Your work in the project is kept; send your message again.'
S_NOTFOUND = 'Claude Code was not found. Install it, then try again.'
S_SIGNEDOUT = 'Sign in to Claude Code in a terminal, then try again.'
CAP_NOTE = ('The app has no claude_engine_path setting and no Claude (SDK) or Claude (CLI) label today (the engine is “Claude Code” and the host is opt-in through ORBYN_ENGINE_HOST_CLAUDE=1), '
            'and docs/sdk-default-plan.md step 5 is Planned; the host state rows and the line above the composer are built, the strings and actions here are not. ')
CODE_READ = 'Code read (app origin/main 4166056bb): enginehost/{gaps.ts,hostText.ts,HostUi.tsx}, host/state.rs, host/outcome.rs, docs/sdk-default-plan.md.'


def chip(label, cls=''):
    return '<span class="st %s"><i class="sd"></i>%s</span>' % (cls, label)


def ghost(t):
    return '<span class="ghost sm" role="button">%s</span>' % t


HOST_CHIP = {'running': chip('Running', 'ok'), 'restarting': '<span class="st info"><i class="spin" aria-hidden="true"></i>Restarting</span>',
             'unavailable': chip('Can’t start', 'err'), 'mismatch': chip('Version mismatch', 'err')}
DOWN = {'restarting': (S_RESTARTING, ['Use Claude (CLI)', 'Try again'], 'Restarting the engine host'),
        'unavailable': (S_UNAVAILABLE, ['Use Claude (CLI)', 'Try again'], 'Can’t start'),
        'mismatch': (S_MISMATCH, ['Update Orbyn', 'Use Claude (CLI)'], 'Version mismatch')}

# ================================================================ picker
MPH = 'display:flex;align-items:center;gap:6px;flex-wrap:wrap'
SMALL = 'white-space:normal;overflow:visible;text-overflow:clip'
HLP = 'font-size:11.5px;color:var(--t3);padding:0 9px 4px;line-height:1.35'
CHECK = '<svg class="ic sm" aria-hidden="true"><use href="#i-check"/></svg>'


def models(selected):
    r = ''
    for n, name in enumerate(['Opus 5.5', 'Sonnet 5.5', 'Haiku 5.5']):
        sel = selected and n == 0
        r += '<div class="mpr%s"><span class="mtx"><b>%s</b></span>%s</div>' % (' on' if sel else '', name, CHECK if sel else '')
    return r


def gap_row(title, sentence, end):
    return ('<div class="mpr" style="padding-top:6px;padding-bottom:6px"><span class="mtx"><b>%s</b><small style="%s">%s</small></span>'
            '<span style="display:flex;flex-direction:column;gap:6px;align-items:flex-end">%s</span></div>') % (title, SMALL, sentence, end)


def pick_menu(case, narrow):
    sel = 'cli' if case == 'cli' else 'sdk'
    host = {'host-unavailable': 'unavailable', 'host-mismatch': 'mismatch', 'host-restarting': 'restarting'}.get(case, 'running')
    ready = chip('Ready', 'ok')
    state = {'not-found': chip('Not found'), 'signed-out': chip('Signed out')}.get(case, ready)
    sdk_head = state + HOST_CHIP[host]
    cli_head = state
    if case == 'not-found':
        sdk_body = cli_body = gap_row('Not installed', S_NOTFOUND, '')
    elif case == 'signed-out':
        sdk_body = cli_body = gap_row('Signed out', S_SIGNEDOUT, '')
    elif host in DOWN:
        sentence, btns, title = DOWN[host]
        sdk_head = chip('Ready', 'ok') + HOST_CHIP[host]
        sdk_body = gap_row(title, sentence, ''.join(ghost(b) for b in btns))
        cli_body = models(False)
    else:
        sdk_body = models(sel == 'sdk')
        cli_body = models(sel == 'cli')
    tabs = ''.join('<span class="mc%s" role="tab">%s</span>' % (' on' if n == 0 else '', t) for n, t in enumerate(['All', 'Claude (SDK)', 'Claude (CLI)', 'Codex'] + ([] if narrow else ['Cursor'])))
    width, left = (320, 24) if narrow else (480, 96)
    return ('<div class="menu mpick" role="dialog" aria-label="Choose an engine and model" style="width:%dpx;left:%dpx;bottom:110px"><div class="mps"><svg class="ic sm" aria-hidden="true"><use href="#i-search"/></svg><span>Search models</span></div>'
            '<div class="mpc" role="tablist" aria-label="Provider">%s</div><div class="mpl" style="height:auto;padding-bottom:6px">'
            '<div class="mph" style="%s">Claude (SDK)%s</div><div style="%s">%s</div>%s'
            '<div class="mph" style="%s">Claude (CLI)%s</div><div style="%s">%s</div>%s</div></div>') % (
        width, left, tabs, MPH, sdk_head, HLP, HELP_SDK, sdk_body, MPH, cli_head, HLP, HELP_CLI, cli_body)


PICK_TXT = {
    'picker-sdk': ('Engine picker: Claude (SDK) selected', 'The picker open on an idle thread (the model picker; the composer, the draft and the project default use the same one). Claude gets two rows, Claude (SDK) and Claude (CLI), each with its one helper line; the SDK is selected (Default). '
                   'Both rows are the same installed claude, so their state is the same word (Ready); the SDK row adds the engine host chip (Running). Pickers are disabled while a turn runs, so this is an idle thread. Which path runs is the per-install setting claude_engine_path, decided per run; picking a row sets it. '),
    'picker-cli': ('Engine picker: Claude (CLI) selected', 'The same picker with the CLI chosen by the person (the manual fallback). The SDK row keeps its host chip; nothing is switched back for them. The thread keeps its history on both paths. '),
    'picker-not-found': ('Engine picker: Claude Code not found', 'Both Claude rows show the engine’s own state in place of the models, in the same words, because both paths use the same installed claude: Not found, “Claude Code was not found. Install it, then try again.” (the app writes “claude isn’t installed on this computer.” today; a question for Eng 3). Nothing on a state row can be picked. '),
    'picker-signed-out': ('Engine picker: Claude Code signed out', 'Both Claude rows show Signed out with “Sign in to Claude Code in a terminal, then try again.” in place of the models; the state is the engine’s and is the same on both paths. '),
    'picker-host-unavailable': ('Engine picker: the engine host is unavailable, SDK selected', 'The SDK row shows the service’s sentence (host/state.rs, Unavailable; the reason here is a sample) with two actions: Use Claude (CLI) sets claude_engine_path to cli, Try again asks the host to start; the CLI row stays pickable below. Nothing switches by itself and the thread keeps the person’s choice. '),
    'picker-host-mismatch': ('Engine picker: the engine host does not match this app, SDK selected', 'The SDK row shows the service’s mismatch sentence with its action Update Orbyn (offered only when the app has an update to apply, as today) and Use Claude (CLI). The CLI row is unaffected. '),
    'picker-host-restarting': ('Engine picker: the engine host is restarting, SDK selected', 'The SDK row shows “The engine host stopped and is restarting.” with Use Claude (CLI) and Try again. The host restarts by itself (up to five times in five minutes); Try again is drawn because Eng 3 lists it for every host problem (a question in the PR). '),
}
PICK_NARROW = 'In a 640 px window the picker is 320 px: helper lines and sentences wrap under their names and the actions stay on the row; nothing is cut. '


def frame(sid, title, caption, stage):
    return '<section id="%s"><h2>%s (Planned)<span class="sbb-label">Planned</span></h2><p>Planned. %s</p>%s</section>' % (sid, title, caption, stage)


def stage_of(sid):
    s = sec(src, sid).group(0)
    return s[s.index('<div class="stage">'):s.rindex('</section>')]


new_html = {}
for case in PICK_IDS:
    c = case[len('picker-'):]
    for narrow in (False, True):
        base = stage_of('enginehost-picker-narrow' if narrow else 'enginehost-picker-states')
        st = replace_block(base, '<div class="menu mpick"', pick_menu(c, narrow))
        sid = 'claude-path-' + case + ('-narrow' if narrow else '')
        title, cap = PICK_TXT[case]
        new_html[sid] = frame(sid, title + (' in a narrow window' if narrow else ''), CAP_NOTE + cap + (PICK_NARROW if narrow else '') + CODE_READ, st)

# ================================================================ thread
LINE_ST = 'display:flex;align-items:center;gap:10px;padding:10px 14px;border-radius:12px;background:%s;font-size:13px;margin:0 28px 8px;max-width:660px;flex-wrap:wrap'
TXT_BTN = 'display:inline-flex;align-items:center;justify-content:center;height:24px;padding:0;border-radius:7px;background:transparent;color:var(--t2);font-size:12.5px;white-space:nowrap'
RAN_CUT = ('<div class="steps"><div class="step"><svg class="ic sm" aria-hidden="true" style="color:var(--red)"><use href="#i-term"/></svg>Ran <span class="t2">npm test</span>'
           '<span class="t3" style="margin-left:8px;font-size:12px">stopped when the engine host stopped</span></div></div>')


def thread_line(kind):
    if kind == 'cli-switch':
        return ('<div style="display:flex;align-items:center;gap:8px;margin:0 28px 8px;max-width:660px;font-size:12.5px;color:var(--t3);flex-wrap:wrap"><span>Claude (CLI) ·</span>'
                '<span role="button" tabindex="0" style="%s">Switch to Claude (SDK)</span></div>') % TXT_BTN
    sentence, btns, _ = DOWN[kind]
    tone = 'blue' if kind == 'restarting' else 'red'
    return ('<div role="alert" style="%s">%s<span style="flex:1 1 240px;min-width:0">%s</span><span style="display:flex;gap:8px;flex-wrap:wrap">%s</span></div>') % (
        LINE_ST % ('var(--%s-bg)' % tone), SVG_ALERT % ('var(--%s)' % tone), sentence, ''.join(ghost(b) for b in btns))


def thread_stage(kind, narrow):
    base = stage_of('enginehost-thread-fallback-narrow' if narrow else 'enginehost-thread-unavailable')
    col = '<div class="col" style="gap:16px">'
    first = base[base.index(col) + len(col):base.index('<div class="you">Now run the redirect tests.</div>')]
    tl_start = base.index('<div class="tl">')
    tl_end = balanced(base, tl_start, 'div')
    line_start = base.index('<div style="display:flex;align-items:center;gap:10px;padding:10px 14px;border-radius:12px;background:var(--red-bg)')
    assert line_start >= tl_end
    line_end = balanced(base, line_start, 'div')
    if kind == 'run-cut':
        alert = ('<div role="alert" style="display:flex;gap:8px;padding:10px 14px;border-radius:12px;background:var(--red-bg);font-size:13px;overflow-wrap:anywhere">%s'
                 '<div style="display:flex;flex-direction:column;gap:4px;align-items:flex-start;min-width:0;flex:1"><b style="color:var(--red);font-weight:500">Run failed</b><span>%s</span>'
                 '<span style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin-top:2px">%s</span></div></div>') % (
            SVG_ALERT % 'var(--red)', S_CUT, ghost('Use Claude (CLI)') + ghost('Try again'))
        new_tl = '<div class="tl">' + col + first + '<div class="you">Now run the redirect tests.</div>' + RAN_CUT + alert + '</div></div>'
        new_line = ''
    else:
        say = '<div class="you">Now run the redirect tests.</div><div class="steps"><div class="step"><svg class="ic sm" aria-hidden="true"><use href="#i-term"/></svg>Ran <span class="t2">npm test</span></div></div><div class="say">The redirect tests pass.</div>' if kind == 'cli-switch' else ''
        new_tl = '<div class="tl">' + col + first + say + '</div></div>'
        new_line = thread_line(kind)
    st = base[:tl_start] + new_tl + new_line + base[line_end:]
    if kind != 'run-cut' and not narrow:   # the template's sidebar says the first two threads failed: only the cut run did
        f = '<span class="nm">Fix login redirect</span><span class="n" style="color:var(--red)">failed</span>'
        g = '<span class="nm">Project icon picker</span><span class="n" style="color:var(--red)">failed</span>'
        assert st.count(f) == 1 and st.count(g) == 1
        st = st.replace(f, '<span class="nm">Fix login redirect</span><span class="n">now</span>').replace(g, '<span class="nm">Project icon picker</span><span class="n"><span class="dot amber"></span></span>')
    return st


THREAD_TXT = {
    'thread-cli-switch': ('Thread: Claude (CLI) selected and the host is fine', 'The CLI is the person’s choice and nothing is wrong, so the extra is one quiet line above the composer with a text button, Switch to Claude (SDK). It sets claude_engine_path to sdk for the next message; the thread keeps its history. No notice, no dialog. '),
    'thread-host-restarting': ('Thread: the engine host stopped and is restarting, SDK selected', 'The service’s sentence above the composer with Use Claude (CLI), which sets claude_engine_path to cli for the next message (the same thread; nothing is reopened and the message is not sent again by itself), and Try again. The line is blue because the host restarts by itself. '),
    'thread-host-unavailable': ('Thread: the engine host is unavailable, SDK selected', 'The service’s sentence (the reason is a sample) with Use Claude (CLI) and Try again. The person’s choice is the SDK and stays the SDK until they change it; nothing falls back by itself and Send is not redirected. '),
    'thread-host-mismatch': ('Thread: the engine host does not match this app, SDK selected', 'The service’s sentence with its action Update Orbyn (only when the app has an update to apply) and Use Claude (CLI). '),
    'thread-run-cut': ('Thread: the engine host stopped during a run, SDK selected', 'A run the host cut: the failed run keeps the service’s sentence (host/outcome.rs) and its actions are Use Claude (CLI) and Try again; Try again does not send the message by itself either. '),
}
for case in THREAD_IDS:
    kind = {'thread-cli-switch': 'cli-switch', 'thread-run-cut': 'run-cut'}.get(case) or case[len('thread-host-'):]
    for narrow in (False, True):
        sid = 'claude-path-' + case + ('-narrow' if narrow else '')
        title, cap = THREAD_TXT[case]
        new_html[sid] = frame(sid, title + (' in a narrow window' if narrow else ''), CAP_NOTE + cap + ('In an 800 px window the line wraps and its actions drop under the sentence. ' if narrow else '') + CODE_READ, thread_stage(kind, narrow))


# ================================================================ settings
def radio_row(label, on, note=None):
    dot = ('<span style="flex:none;width:16px;height:16px;border-radius:50%%;box-shadow:inset 0 0 0 1.5px %s;display:inline-flex;align-items:center;justify-content:center">%s</span>' % (
        'var(--t1)' if on else 'var(--t3)', '<i style="width:8px;height:8px;border-radius:50%;background:var(--t1);display:block"></i>' if on else ''))
    return ('<div class="srow" role="radio" aria-checked="%s" style="gap:12px">%s<div class="lab2"><b>%s%s</b></div></div>' % (
        'true' if on else 'false', dot, label, (' <span class="st"><i class="sd"></i>%s</span>' % note) if note else ''))


def path_group(sel, notice, host):
    r = '<div class="grp" style="padding:18px 0 4px">Claude path</div>'
    r += '<div class="pa-cap" style="padding:0 0 8px">%s</div>' % SET_HELP
    r += '<div role="radiogroup" aria-label="Claude path">' + radio_row('Claude (SDK)', sel == 'sdk', 'Default') + radio_row('Claude (CLI)', sel == 'cli') + '</div>'
    if notice:
        r += '<div class="status" style="padding:8px 0 0 2px"><svg class="ic sm" aria-hidden="true"><use href="#i-info"/></svg>Next message uses %s.</div>' % ('Claude (SDK)' if sel == 'sdk' else 'Claude (CLI)')
    if sel == 'cli':
        r += '<div style="padding:8px 0 0"><span role="button" tabindex="0" style="%s">Switch to Claude (SDK)</span></div>' % TXT_BTN
    state = chip('Not used') if sel == 'cli' else HOST_CHIP[host]
    r += '<div class="srow" style="margin-top:12px"><div class="lab2"><b>Engine host</b><small>Used by Claude (SDK)</small></div>%s</div>' % state
    return r


def banner(host):
    sentence, btns, _ = DOWN[host]
    return ('<div class="banner %s" style="margin:6px 0;flex-wrap:wrap"><svg class="ic sm" aria-hidden="true"><use href="#i-%s"/></svg><div style="flex:1 1 240px;min-width:0">%s</div><div class="end">%s</div></div>' % (
        'info' if host == 'restarting' else 'err', 'info' if host == 'restarting' else 'alert', sentence, ''.join(ghost(b) for b in btns)))


def detail_pad(sel, notice, host, full):
    s = stage_of('s-x-provider-detail')
    a = s.index('<div class="pad" style="gap:0px">')
    rows_end = s.index('<div class="grp" style="padding:18px 0 4px">Models</div>')
    head = s[a:rows_end]                      # pad open, Version, Login, Location
    tail = s[rows_end:s.index('</div></div></div></main>', rows_end)] if full else ''
    pre = banner(host) if (sel == 'sdk' and host != 'running') else ''
    head = head.replace('<div class="pad" style="gap:0px">', '<div class="pad" style="gap:0px">' + pre, 1)
    return head + path_group(sel, notice, host) + tail


def settings_stage(sel, notice, host, narrow):
    if narrow:
        base = stage_of('enginehost-list-narrow')
        r_start = base.index('<div class="r">')
        r_end = balanced(base, r_start, 'div')
        ph = ('<div class="ph"><span class="t3" style="font-size:12.5px;display:inline-flex;align-items:center;gap:4px"><svg class="ic sm"><use href="#i-left"/></svg>Providers</span><h3 style="font-size:18px">Claude Code</h3>'
              '<div class="acts"><span class="icb" role="button" aria-label="Close settings" title="Close settings"><svg class="ic" aria-hidden="true"><use href="#i-x"/></svg></span></div></div>')
        st = base[:r_start] + '<div class="r">' + ph + detail_pad(sel, notice, host, False) + '</div></div>' + base[r_end:]
        assert st.count('width:560px;height:1040px') == 1
        st = st.replace('width:560px;height:1040px', 'width:560px;height:820px', 1)
    else:
        base = stage_of('s-x-provider-detail')
        a = base.index('<div class="pad" style="gap:0px">')
        z = base.index('</div></div></div></main>', a)
        st = base[:a] + detail_pad(sel, notice, host, True) + base[z:]
        assert st.count('<div class="app uni has-side" style="height:784px">') == 1
        st = st.replace('<div class="app uni has-side" style="height:784px">', '<div class="app uni has-side" style="height:1000px">', 1)
    return st


SET_TXT = {
    'settings-sdk': ('Settings · Providers · Claude Code: Claude path, SDK selected', 'The setting lives on the Claude Code page, under Location (the app’s section is named Providers; Eng 3 calls it Engines): label Claude path, Eng 3’s help line, two choices, Claude (SDK) with the note Default and Claude (CLI). Applies per run with no restart and no dialog; a run in progress finishes on its own path. The Engine host row shows the host’s state, which the SDK path uses. ', ('sdk', False, 'running')),
    'settings-cli': ('Settings · Providers · Claude Code: Claude path, CLI selected', 'After a person picks Claude (CLI) the page says one line, “Next message uses Claude (CLI).”, and the Engine host row reads Not used. The quiet text button Switch to Claude (SDK) is the way back (it is the same choice as the radio; drawn because Eng 3 asks for it wherever the host-down actions appear, a question in the PR). ', ('cli', True, None)),
    'settings-host-restarting': ('Settings · Providers · Claude Code: the engine host is restarting, SDK selected', 'The page banner carries the service’s sentence with Use Claude (CLI) and Try again; the setting stays on Claude (SDK) until the person changes it. ', ('sdk', False, 'restarting')),
    'settings-host-unavailable': ('Settings · Providers · Claude Code: the engine host is unavailable, SDK selected', 'The banner carries the service’s sentence (the reason is a sample) with Use Claude (CLI) and Try again. Use Claude (CLI) changes the setting and the page then shows the CLI state (claude-path-settings-cli). ', ('sdk', False, 'unavailable')),
    'settings-host-mismatch': ('Settings · Providers · Claude Code: the engine host does not match this app, SDK selected', 'The banner carries the service’s mismatch sentence with Update Orbyn and Use Claude (CLI). ', ('sdk', False, 'mismatch')),
}
for case in SET_IDS:
    title, cap, (sel, notice, host) = SET_TXT[case]
    for narrow in (False, True):
        sid = 'claude-path-' + case + ('-narrow' if narrow else '')
        tail = 'In a 560 px window the help line and the banner wrap and nothing is cut; the models list (unchanged) is not drawn. ' if narrow else 'The Models, Send feedback and Remove rows are unchanged. '
        new_html[sid] = frame(sid, title + (' in a narrow window' if narrow else ''), CAP_NOTE + cap + tail + CODE_READ, settings_stage(sel, notice, host, narrow))


# ================================================================ providers list
def prov_row(letter, name, line, chips):
    return ('<div class="tr" style="grid-template-columns:28px minmax(0,1fr) auto auto"><span><span class="pl" style="background:var(--sel);color:var(--t1)">%s</span></span>'
            '<span><b style="font-weight:400;color:var(--t1)">%s</b><br><small class="t3" style="font-size:12px">%s</small></span>'
            '<span style="display:flex;gap:6px;flex-wrap:wrap;justify-content:flex-end">%s</span><span>%s</span></div>') % (letter, name, line, chips, ghost('Open'))


def providers_stage(narrow):
    base = stage_of('provider-list-narrow' if narrow else 'provider-list')
    a = base.index('<div class="tr" style="grid-template-columns:28px minmax(0,1fr) auto auto"><span><span class="pl" style="background:var(--sel);color:var(--t1)">C</span>')
    b = balanced(base, a, 'div')
    rows = prov_row('C', 'Claude (SDK)', '2.1.318 · ' + HELP_SDK, chip('Ready', 'ok') + chip('Running', 'ok')) + prov_row('C', 'Claude (CLI)', '2.1.318 · ' + HELP_CLI, chip('Ready', 'ok'))
    st = base[:a] + rows + base[b:]
    if narrow:
        assert st.count('width:560px;height:840px') == 1
        st = st.replace('width:560px;height:840px', 'width:560px;height:920px', 1)
    return st


for narrow in (False, True):
    sid = 'claude-path-providers-list' + ('-narrow' if narrow else '')
    new_html[sid] = frame(sid, 'Settings · Providers: Claude (SDK) and Claude (CLI) rows' + (' in a narrow window' if narrow else ''),
                          CAP_NOTE + 'Claude has two rows in the list, each with its version and Eng 3’s helper line; both read the engine’s own state (Ready here, or Not found and Signed out, the same on both), and the SDK row adds the host chip. '
                          'Open on either row goes to the one Claude Code page where the setting lives (a question for Eng 3). Which path is selected is the setting, not a row label. The rest of the list is unchanged from provider-list. ' + CODE_READ, providers_stage(narrow))

assert len(new_html) == 36, len(new_html)
for sid in NEW:
    h = new_html[sid]
    assert sid in new_html and h.count('<div') == h.count('</div>'), sid


# ================================================================ place, TOC, count
def place(after_sid, sids):
    global out
    m = sec(out, after_sid)
    out = out[:m.end()] + ''.join('\n' + new_html[s] for s in sids) + out[m.end():]


def ids(bases):
    r = []
    for b in bases:
        r += ['claude-path-' + b, 'claude-path-' + b + '-narrow']
    return r


TOC = {sid: re.search(r'<h2>(.*?)<span class="sbb-label">', new_html[sid]).group(1) for sid in NEW}
link = lambda s: '<a href="#%s">%s</a>' % (s, TOC[s])


def toc_after(anchor_sid, sids):
    global out
    ms = re.findall(r'<a href="#%s">[^<]*</a>' % re.escape(anchor_sid), out)
    assert len(ms) == 1, anchor_sid
    k = out.index(ms[0]) + len(ms[0])
    out = out[:k] + ''.join(link(s) for s in sids) + out[k:]


for after, bases in (('enginehost-picker-narrow', PICK_IDS), ('enginehost-thread-send-disabled-narrow', THREAD_IDS), ('enginehost-detail-mismatch', SET_IDS), ('enginehost-list-narrow', PROV_IDS)):
    place(after, ids(bases))
    toc_after(after, ids(bases))
old_count = 'Sample data, not a real workspace. %d screens' % n_before
assert out.count(old_count) == 1
out = out.replace(old_count, 'Sample data, not a real workspace. %d screens' % (n_before + len(NEW)))

# ================================================================ asserts
assert len(re.findall(r'<section id=', out)) == n_before + len(NEW)
for sid in NEW:
    s = sec(out, sid).group(0)
    assert s.count('<div') == s.count('</div>') and s.count('<span') == s.count('</span>'), sid
    assert ('href="#%s"' % sid) in out and 'sbb-label">Planned</span>' in s and TOC[sid].endswith('(Planned)'), sid
    assert 'After the beta' not in s, sid
for sid in CHANGED:
    s = sec(out, sid).group(0)
    assert s.count('<div') == s.count('</div>'), sid
check = out
for sid in NEW:
    check = check.replace('\n' + sec(check, sid).group(0), '', 1)
    check = check.replace(link(sid), '', 1)
check = check.replace('%d screens' % (n_before + len(NEW)), '%d screens' % n_before, 1)
for sid in CHANGED:
    m = sec(check, sid)
    check = check[:m.start()] + sec(src, sid).group(0) + check[m.end():]
assert check == src, 'bytes outside the new and changed frames changed'
for sid in CHANGED:   # caption-only: the stage is identical
    a, b = sec(src, sid).group(0), sec(out, sid).group(0)
    assert a[a.index('<div class="stage">'):] == b[b.index('<div class="stage">'):], sid
if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
    print('wrote %s: %d frames added, %d changed' % (OUT, len(NEW), len(CHANGED)))
else:
    open(PATH, 'w', encoding='utf-8').write(out)
    print('applied: %d frames added, %d changed' % (len(NEW), len(CHANGED)))
