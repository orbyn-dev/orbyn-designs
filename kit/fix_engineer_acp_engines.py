#!/usr/bin/env python3
"""Engine host, ACP engines and Codex (Engineer): 18 new frames with the id prefix engine-acp-, and counted edits to 10 engine-new-* frames.
Every new frame is PLANNED (lead and Eng 4): on orbyn-engineering main 6dab5a33 only the engine host's generic `acp` family exists (PR #1141); the Rust side has host slots for claude and cursor only,
no `acp` or `codex` family, no known.rs entry for Kiro, Droid, OMP, Mistral Vibe or GLM (Kimi Code is there: `kimi acp`), and the list shows no signed-out or failed-start state for an ACP engine.
Code read (read only): crates/orbyn-core/src/agents/{provider_list.rs, provider_facts.rs, engines/known.rs, engines/vendor_pages.rs, driver/acp/{mod,sign_in}.rs, driver/diagnostics.rs, driver/codex/mod.rs,
driver/host/mod.rs}, crates/orbyn-contracts/src/engine_host.rs, engine-host/src/families/acp*.mjs, docs/engine-host-protocol.md, web/src/features/settings/{providers,engineHost}, web/src/features/enginehost.
Rules the frames follow: an ACP engine reads Version Unknown and Login "No login needed" with the sign-in command the engine named in its handshake (none when the method sets variables); a known engine that was
not run on a real install reads Ready beside Not verified, with its program as the line; auth is reactive: a signed-out ACP agent fails open with kind auth, so Sign in again appears after that failure; Codex keeps its
own states (Not found with the vendor page learn.chatgpt.com, Login unknown, Signed out with `codex login`, Ready, a Couldn't run banner). Kiro is started by the host as `kiro-cli acp --agent-engine=v3 --auth-method=cli` (Eng 4).
Sample values: paths, versions, and every sign-in command except `codex login` (code) are samples. Kimi's own sign-in command is unconfirmed (the code names none; its handshake would).
Run: python3 kit/fix_engineer_acp_engines.py. Idempotent: does nothing when engine-acp-list-ready is present; all-or-none; counts asserted.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
src = open(PATH, encoding='utf-8').read()

if '<section id="engine-acp-list-ready">' in src:
    print('engine-acp-* already present: nothing to do')
    sys.exit(0)
assert '<section id="engine-acp-' not in src


def section(text, sid):
    m = re.search(r'<section id="%s">.*?</section>' % re.escape(sid), text, re.S)
    assert m, sid
    return m.group(0)


wide_src = section(src, 'provider-list')
narrow_src = section(src, 'provider-list-narrow')
SHELL_W = wide_src[wide_src.index('<div class="stage">'):wide_src.index('<div class="r">')]
SHELL_N = narrow_src[narrow_src.index('<div class="stage">'):narrow_src.index('<div class="r">')]
assert SHELL_W.count('style="height:784px"') == 1 and SHELL_N.count('style="width:560px;height:840px"') == 1

# ---------------------------------------------------------------- markup the existing frames use
I_INFO = '<svg class="ic sm" aria-hidden="true"><use href="#i-info"/></svg>'
I_ALERT = '<svg class="ic sm" aria-hidden="true"><use href="#i-alert"/></svg>'
I_LEFT = '<svg class="ic sm" aria-hidden="true"><use href="#i-left"/></svg>'
I_X = '<svg class="ic" aria-hidden="true"><use href="#i-x"/></svg>'
I_PLUS = '<svg class="ic sm" aria-hidden="true"><use href="#i-plus"/></svg>'
I_COPY = '<svg class="ic sm"><use href="#i-copy"/></svg>'
GRID = 'grid-template-columns:28px minmax(0,1fr) auto auto'
CLOSE = '<span class="acts"><span class="icb" role="button" aria-label="Close settings" title="Close settings">' + I_X + '</span></span>'
GRP = '<div class="grp" style="padding:18px 0 4px">%s</div>'
PLANNED = '<span class="st planned">Planned</span>'
PLANNED_INLINE = '<span class="st planned" style="vertical-align:middle;margin:0 2px"><i class="sd"></i>Planned</span>'
PLANNED_CHIP = '<span class="st planned" style="margin-left:10px">Planned</span>'


def pill(kind, text):
    if kind == 'planned':
        return PLANNED
    if kind == 'info':
        return '<span class="st info"><i class="spin" aria-hidden="true"></i>%s</span>' % text
    return '<span class="st %s"><i class="sd"></i>%s</span>' % (kind, text)


def ghost(text):
    return '<span class="ghost sm" role="button">%s</span>' % text


def tr(mono, name, sub, pills, act=''):
    return ('<div class="tr" style="%s"><span><span class="pl" style="background:var(--sel);color:var(--t1)">%s</span></span>'
            '<span><b style="font-weight:400;color:var(--t1)">%s</b><br><small class="t3" style="font-size:12px">%s</small></span>'
            '<span style="display:flex;gap:6px;flex-wrap:wrap;justify-content:flex-end">%s</span><span>%s</span></div>') % (GRID, mono, name, sub, ''.join(pills), act)


def group(heading, rows, note=None, planned=False, cap=None):
    out = GRP % (heading + (' ' + PLANNED_INLINE if planned else ''))
    if note:
        out += '<div class="banner info" style="margin:6px 0">%s<div>%s</div><div class="end"></div></div>' % (I_INFO, note)
    if cap:
        out += '<div class="pa-cap" style="padding:0 0 6px">%s</div>' % cap
    return out + '<div class="tbl">' + ''.join(rows) + '</div>'


def banner(text, err=False, end=''):
    return '<div class="banner%s" style="margin:6px 0">%s<div>%s</div><div class="end">%s</div></div>' % (' err' if err else ' ', I_ALERT if err else I_INFO, text, end)


def srow(title, small=None, *ctl):
    return '<div class="srow"><div class="lab2"><b>%s</b>%s</div>%s</div>' % (title, '<small>%s</small>' % small if small else '', ''.join(ctl))


def mono(text):
    return '<span class="mono t2" style="font-size:11.5px">%s</span>' % text


def copy_cmd(cmd):
    return mono(cmd) + '<span class="ghost sm">' + I_COPY + 'Copy</span>'


def ex(text):
    return '<span class="pd-ex">%s</span>' % text


# ---------------------------------------------------------------- the engines
ACP = [
    dict(k='kiro', name='Kiro', mono='Ki', prog='kiro-cli', sign='kiro-cli login', args='acp --agent-engine=v3 --auth-method=cli'),
    dict(k='droid', name='Droid', mono='Dr', prog='droid', sign='droid login', args=None),
    dict(k='omp', name='OMP', mono='OM', prog='omp', sign='omp login', args=None),
    dict(k='vibe', name='Mistral Vibe', mono='MV', prog='vibe', sign=None, args=None),
    dict(k='glm', name='GLM', mono='GL', prog='glm', sign=None, args=None),
    dict(k='kimi', name='Kimi Code', mono='Km', prog='kimi', sign=None, args='acp'),
]
for e in ACP:
    e['path'] = '/usr/local/bin/' + e['prog']
CODEX = dict(name='Codex', mono='X', prog='codex', path='/usr/local/bin/codex', sign='codex login', ver='0.166.0')


# ---------------------------------------------------------------- list rows (what the app's own list would say)
def codex_row(state):
    c = CODEX
    if state == 'ready':
        return tr('X', 'Codex', c['ver'], [pill('ok', 'Ready')], ghost('Open'))
    if state == 'signed-out':
        return tr('X', 'Codex', c['ver'] + ' · Not signed in', [pill('', 'Signed out'), mono(c['sign'])], ghost('Open'))
    if state == 'not-found':
        return tr('X', 'Codex', '', [pill('', 'Not found')], ghost('Open'))
    if state == 'failed':
        return tr('X', 'Codex', 'This engine version is known to be incompatible with this Orbyn release.', [pill('', 'Can’t start')], ghost('Open'))
    raise AssertionError(state)


def acp_row(e, state):
    if state == 'ready':
        return tr(e['mono'], e['name'], e['prog'], [pill('ok', 'Ready'), pill('', 'Not verified')])
    if state == 'not-found':
        return tr(e['mono'], e['name'], 'via ACP', [pill('', 'Not found')])
    raise AssertionError(state)


def gap_row(e):
    return tr(e['mono'], e['name'], 'Your sign-in expired. Sign in with %s.' % e['prog'], [pill('err', 'Expired')], ghost('Sign in again'))


MORE_NOTE = 'These start over ACP when Orbyn finds their program. Each was tried so far with a test agent, so launch, models and approvals are not verified.'
LIST_BANNER = ('<div class="banner info" style="margin:6px 0">' + I_INFO + '<div>Orbyn lists an engine when it finds its program on this computer. A label says what Orbyn has seen work on a real install and what it has not; '
               '“Not verified” is not a promise that a feature works.</div><div class="end"></div></div>')
HOST_CAP = 'One helper program runs each engine family. Orbyn starts it, stops it when it is idle and restarts it if it crashes.'


def host_row(mono_, name, sub, chip, act=''):
    return tr(mono_, name, sub, [chip], act)


def head(sid, h2, p):
    return '<section id="%s"><h2>%s</h2><p>%s</p>' % (sid, h2, p)


def tail():
    return '</div></div></div></main></div></div></div></section>'


def list_frame(sid, h2, p, body, narrow=False, height=None):
    shell = SHELL_N if narrow else SHELL_W
    if narrow:
        shell = shell.replace('style="width:560px;height:840px"', 'style="width:560px;height:%dpx"' % (height or 840))
    else:
        shell = shell.replace('style="height:784px"', 'style="width:1000px;height:%dpx"' % (height or 784))
    r = '<div class="r"><div class="ph"><h3 style="font-size:18px">Providers</h3>' + CLOSE + '</div><div class="pad" style="gap:0px">' + body + '</div>'
    return head(sid, h2, p) + shell + r + tail()


def detail_frame(sid, h2, p, title, rows, height=None):
    shell = SHELL_W if not height else SHELL_W.replace('style="height:784px"', 'style="height:%dpx"' % height)
    ph = ('<div class="ph"><span class="t3" style="font-size:12.5px;display:inline-flex;align-items:center;gap:4px">' + I_LEFT + 'Providers</span><h3 style="font-size:18px">%s</h3>%s' % (title, PLANNED_CHIP) + CLOSE + '</div>')
    return head(sid, h2, p) + shell + '<div class="r">' + ph + '<div class="pad" style="gap:0px">' + rows + '</div>' + tail()


def mini(label, content, h):
    return ('<div class="app" style="width:auto;height:%dpx;grid-template-rows:minmax(0,1fr)"><main class="emain flat"><div class="ecol"><div class="ph" style="padding:14px 20px 4px">'
            '<span class="t3" style="font-size:12px">%s</span><span class="st planned" style="margin-left:auto">Planned</span></div><div class="pad" style="padding:0 20px 14px;gap:0">%s</div></div></main></div>') % (h, label, content)


def minis(sid, h2, p, cards, cols=3, h=360):
    return (head(sid, h2, p) + '<div class="stage"><div style="display:grid;grid-template-columns:repeat(%d,minmax(300px,1fr));gap:14px;width:100%%">' % cols
            + ''.join(mini(l, c, h) for l, c in cards) + '</div></div></section>')


frames = []
ALLSEVEN = 'Kiro, Droid, OMP, Mistral Vibe, GLM, Kimi Code and Codex'
SAMPLES = 'Program names droid, omp, vibe and glm are the lead’s ruling and kiro-cli and kimi come from the engine host and the code; paths, versions and sign-in commands are samples.'

# ---------------------------------------------------------------- lists
acp_ready = [acp_row(e, 'ready') for e in ACP]
frames.append(list_frame(
    'engine-acp-list-ready', 'Settings · Providers: the six ACP engines and Codex, ready (Planned)',
    'Planned. All seven engines found and usable, as the app’s own list would write them. Codex is In use with Ready and Open (Codex has a detail page). The six ACP engines sit under More engines: each reads its program as its line, '
    'Ready (it starts) and Not verified (it was only tried with a test agent), and has no Open because only Claude Code, Codex and OpenCode have a detail page. Planned: the five engines are not in the app’s known list yet '
    '(known.rs holds Kimi Code only) and the engine host does not run ACP or Codex yet. ' + SAMPLES,
    LIST_BANNER + group('In use', [codex_row('ready')]) + group('More engines', acp_ready, MORE_NOTE), height=860))

frames.append(list_frame(
    'engine-acp-list-signed-out', 'Settings · Providers: the six ACP engines and Codex, signed out (Planned)',
    'Planned. Codex is Signed out with its own command to copy, the app’s built state. An ACP engine has no signed-out state in the list: its Login reads No login needed and it stays Ready. A signed-out ACP agent fails when it opens, with the host’s error kind auth, '
    'and only then does Needs attention say so: Expired, with Sign in again. That display, and ACP and Codex on the host, are Planned; the lead owns the order. ' + SAMPLES,
    LIST_BANNER + group('In use', [codex_row('signed-out')]) + group('More engines', acp_ready, MORE_NOTE)
    + group('Needs attention', [gap_row(e) for e in ACP], planned=True,
            cap='Engines that can’t run yet, and why. Each row says one thing and offers the one action that can change it.'), height=1090))

frames.append(list_frame(
    'engine-acp-list-not-installed', 'Settings · Providers: the six ACP engines and Codex, not installed (Planned)',
    'Planned. None of the seven is found. The app lists every registered engine that is missing under Not found with that label alone; the ACP rows read via ACP and have no Open. Codex keeps Open: its detail page carries the install page. '
    'The six ACP engines have no install page in the app (vendor_pages.rs lists claude, codex, cursor, opencode, cline and copilot); they come from the ACP registry or the person’s own install. ' + SAMPLES,
    LIST_BANNER + group('Not found', [codex_row('not-found')] + [acp_row(e, 'not-found') for e in ACP]), height=784))

HOST_FAIL = [
    host_row('X', 'Codex', 'Stopped 5 times in 5 minutes. Last error: the host did not say hello within 10 seconds.', pill('err', 'Can’t start'), ghost('Try again')),
    host_row('A', 'ACP agents', 'Stopped 5 times in 5 minutes. Last error: the host did not say hello within 10 seconds.', pill('err', 'Can’t start'), ghost('Try again')),
]
frames.append(list_frame(
    'engine-acp-list-failed', 'Settings · Providers: the six ACP engines and Codex, failed to start (Planned)',
    'Planned. Codex is under Found, can’t start when the signed manifest names its version as incompatible (the app’s built label and sentence). An ACP engine has no Can’t start in the list: its start is tried on the first run, and a failed run '
    'says so in the thread. What the list can show is the engine host group: one row for the Codex family and one for the ACP family, Can’t start after five stops in five minutes with Try again. Both host rows are Planned (the hub has claude and cursor only). ' + SAMPLES,
    LIST_BANNER + group('Found, can’t start', [codex_row('failed')]) + group('More engines', acp_ready, MORE_NOTE)
    + group('Engine host', HOST_FAIL, planned=True, cap=HOST_CAP), height=1020))

frames.append(list_frame(
    'engine-acp-list-ready-narrow', 'Settings · Providers: the six ACP engines and Codex, ready, in a narrow window (Planned)',
    'Planned. The ready list in a window of 560 px: the left bar and the category column are folded, rows keep name, labels and action, the line under a name wraps and nothing is cut. ' + SAMPLES,
    LIST_BANNER + group('In use', [codex_row('ready')]) + group('More engines', acp_ready, MORE_NOTE), narrow=True, height=800))

frames.append(list_frame(
    'engine-acp-list-failed-narrow', 'Settings · Providers: the six ACP engines and Codex, failed to start, in a narrow window (Planned)',
    'Planned. The failed list in a window of 560 px: the sentence under Codex wraps, the Can’t start chip never truncates and Try again stays on its row. ' + SAMPLES,
    LIST_BANNER + group('Found, can’t start', [codex_row('failed')]) + group('Engine host', HOST_FAIL, planned=True, cap=HOST_CAP), narrow=True, height=640))

# host group
HOST_ROWS = []
for m, n in (('X', 'Codex'), ('A', 'ACP agents')):
    HOST_ROWS += [
        host_row(m, n, 'Starts with the first thread that uses it.', pill('', 'Not started')),
        host_row(m, n, 'Host 0.1.0 · protocol 1 · since 09:12', pill('ok', 'Running')),
        host_row(m, n, 'Stopped 20 minutes ago because nothing was using it. Starts with the next thread.', pill('', 'Stopped')),
        host_row(m, n, 'Restart 3 of 5 · next try in 4 s', pill('info', 'Restarting')),
        host_row(m, n, 'Stopped 5 times in 5 minutes. Last error: the host did not say hello within 10 seconds.', pill('err', 'Can’t start'), ghost('Try again')),
    ]
frames.append(list_frame(
    'engine-acp-host-group', 'Settings · Providers: the engine host rows of the Codex and ACP families (Planned)',
    'Planned. The Engine host group for the two families this work adds, each in the five states a person sees: Not started, Running, Stopped when idle, Restarting and Can’t start with Try again. The words are the app’s own (hostText.ts). '
    'The ACP family runs one agent process per open session inside one host, so its Running row reads the host, not an agent; Codex has no host family yet. The values are samples.',
    group('Engine host', HOST_ROWS, planned=True, cap=HOST_CAP), height=780))

# ---------------------------------------------------------------- Codex detail frames
INSTALL_PAGE = ('learn.chatgpt.com')
HOSTCARD_NOTE = '<div class="pa-cap" style="padding-top:10px">' + PLANNED + ' Codex does not run through the engine host yet: the host has no codex family and the app’s host list has claude and cursor only.</div>'


def host_card(rows):
    return GRP % ('Engine host ' + PLANNED_INLINE) + ''.join(rows)


def codex_models(signed_out=False):
    if signed_out:
        return GRP % 'Models' + '<div class="card" style="gap:4px"><span class="t3" style="font-size:12.5px">Sign in to see the models this account can use.</span></div>'
    body = srow('GPT-5.5', None, '<span class="tgl on" role="switch" aria-checked="true"></span>') + srow('GPT-5.5 mini', None, '<span class="tgl on" role="switch" aria-checked="true"></span>')
    return GRP % 'Models' + body + '<div style="display:flex;gap:8px;padding:12px 0"><span class="ghost sm">' + I_PLUS + 'Add custom model</span>' + ghost('Refresh models') + '</div>'


ver_ok = srow('Version', CODEX['ver'], ghost('Check for update'), pill('ok', 'Ready'))
loc = srow('Location', ex(CODEX['path']))
CODEX_P = ' Codex’s own states are the app’s built ones (ProviderDetail.tsx); the Engine host card under them is Planned, and so is the frame. Values are samples.'
frames.append(detail_frame(
    'engine-acp-codex-not-installed', 'Settings · Providers: Codex on the host, not installed (Planned)',
    'Planned. Codex is not on this computer: the app’s Not found card with the vendor’s install page, ' + INSTALL_PAGE + ', and Check again. Orbyn installs nothing itself and looks again when you come back to the window.' + CODEX_P,
    'Codex',
    banner('Codex isn’t installed on this computer.')
    + srow('Install', 'Follow Codex’s own instructions on its official install page, %s. Orbyn installs nothing itself.' % INSTALL_PAGE, ghost('Open Codex’s instructions · %s' % INSTALL_PAGE))
    + srow('After installing', 'Orbyn looks again when you come back, or on demand.', ghost('Check again'))
    + srow('Version', 'Unknown', ghost('Check for update')) + srow('Login', 'Login unknown') + srow('Location', '<span class="pd-ex">Not found</span>')
    + host_card([srow('State', 'Starts with the first thread that uses it.', pill('', 'Not started'))]) + HOSTCARD_NOTE))
frames.append(detail_frame(
    'engine-acp-codex-installed', 'Settings · Providers: Codex on the host, installed (Planned)',
    'Planned. Codex is found and its version read, but the sign-in could not be confirmed: Login reads Login unknown, and the router keeps refusing it until it is known. The list shows no label for this (provider_facts.rs). The host has not started: it starts with the first thread.' + CODEX_P,
    'Codex',
    srow('Version', CODEX['ver'], ghost('Check for update')) + srow('Login', 'Login unknown') + loc
    + host_card([srow('State', 'Starts with the first thread that uses it.', pill('', 'Not started'))]) + codex_models() + HOSTCARD_NOTE))
frames.append(detail_frame(
    'engine-acp-codex-signed-out', 'Settings · Providers: Codex on the host, signed out (Planned)',
    'Planned. Codex reports it is not signed in: Login reads Not signed in with `codex login` to copy and Check again. Orbyn shows the command and never runs it. Models wait for the sign-in, as the app writes it.' + CODEX_P,
    'Codex',
    srow('Version', CODEX['ver'], ghost('Check for update'))
    + srow('Login', 'Not signed in', copy_cmd(CODEX['sign']), ghost('Check again')) + loc
    + host_card([srow('State', 'Starts with the first thread that uses it.', pill('', 'Not started'))]) + codex_models(True) + HOSTCARD_NOTE))
frames.append(detail_frame(
    'engine-acp-codex-ready', 'Settings · Providers: Codex on the host, ready (Planned)',
    'Planned. Codex signed in and Running on the host: the card says since when and which host and protocol (the host’s own hello). Codex names the sign-in method, not the account, so Login reads Signed in alone.' + CODEX_P,
    'Codex',
    ver_ok + srow('Login', 'Signed in') + loc
    + host_card([srow('State', 'Since 09:12 today', pill('ok', 'Running')), srow('Host', '<span class="mono">orbyn-engine-host 0.1.0</span> · protocol 1')])
    + codex_models() + HOSTCARD_NOTE))
frames.append(detail_frame(
    'engine-acp-codex-failed', 'Settings · Providers: Codex on the host, failed to start (Planned)',
    'Planned. Codex does not run: the app’s error banner names where Orbyn tried to run it and offers Check again, and the host card says Can’t start after five stops in five minutes, with the last error and Try again. The banner’s reason is a sample.' + CODEX_P,
    'Codex',
    banner('Couldn’t run %s. It exited with code 1.' % CODEX['path'], err=True, end=ghost('Check again'))
    + srow('Version', CODEX['ver'], ghost('Check for update'), pill('', 'Can’t start')) + srow('Login', 'Signed in') + loc
    + host_card([srow('State', 'Stopped 5 times in 5 minutes.', pill('err', 'Can’t start'), ghost('Try again')),
                 srow('Last error', 'The host did not say hello within 10 seconds')]) + HOSTCARD_NOTE))


# ---------------------------------------------------------------- one frame per ACP engine, five states
def acp_cards(e):
    n, prog, path, sign = e['name'], e['prog'], e['path'], e['sign']
    login = srow('Login', 'No login needed', *( [copy_cmd(sign)] if sign else [] ))
    version = srow('Version', 'Unknown', ghost('Check for update'))
    location = srow('Location', ex(path))
    models = GRP % 'Models' + '<div class="card" style="gap:4px"><span class="t3" style="font-size:12.5px">Default model</span></div>'
    host_ok = GRP % ('Engine host ' + PLANNED_INLINE) + srow('State', 'Since 09:12 today', pill('ok', 'Running'))
    cards = []
    cards.append(('Not installed', banner('%s isn’t installed on this computer.' % n)
                  + srow('Install', 'Follow %s’s own install instructions. Orbyn installs nothing itself.' % n)
                  + srow('After installing', 'Orbyn looks again when you come back, or on demand.', ghost('Check again'))
                  + srow('Location', '<span class="pd-ex">Not found</span>')))
    cards.append(('Installed', version + login + location + host_card([srow('State', 'Starts with the first thread that uses it.', pill('', 'Not started'))])))
    fail_text = ('This engine is not signed in. Run <span class="mono">%s</span>, then try again.' % sign) if sign else 'This engine is not signed in. Sign in through its own CLI, then try again.'
    cards.append(('Signed out', banner('The last run failed: ' + fail_text, err=True) + login
                  + srow('Needs attention', 'Your sign-in expired. Sign in with %s.' % prog, pill('err', 'Expired'), ghost('Sign in again'))))
    cards.append(('Ready', version + login + location + host_ok + models))
    cards.append(('Failed to start', banner('%s (%s) ended the turn without running it. Check its log or update it.' % (n, path), err=True) + version + location
                  + host_card([srow('State', 'Stopped 5 times in 5 minutes.', pill('err', 'Can’t start'), ghost('Try again'))])))
    return cards


for e in ACP:
    n = e['name']
    sign_p = ('Its sign-in command is a sample: the engine names its own in its handshake and Orbyn only shows it to copy.' if e['sign']
              else 'This engine is drawn as one that names no terminal sign-in command (a method that sets variables gives none), so Login shows no command and the failed run says “Sign in through its own CLI”.')
    extra = ''
    if e['k'] == 'kiro':
        extra = ' The host starts Kiro as kiro-cli acp --agent-engine=v3 --auth-method=cli when the core names the agent kiro and no arguments; Kiro’s autopilot is never turned on.'
    if e['k'] == 'kimi':
        extra = ' Kimi Code is the one engine of the six that is in the app’s known list today (kimi acp); its own sign-in command is not confirmed anywhere in the code, so it names none here.'
    frames.append(minis(
        'engine-acp-' + e['k'] + '-states', 'Settings · Providers: %s on the host, every state (Planned)' % n,
        'Planned. The detail page of %s in its five states: not installed, installed, signed out, ready and failed to start. The page itself is Planned: only Claude Code, Codex and OpenCode have a detail page in the beta (providerDetailFamily.ts), and the host '
        'does not run ACP yet. The rows are the app’s own: Version reads Unknown (an ACP engine’s version is not probed), Login reads No login needed. Auth is reactive: Signed out appears after a run fails to open with kind auth, as a notice from that run and a Needs attention row, never before. ' % n
        + sign_p + extra + ' Values are samples.', acp_cards(e), cols=3, h=440))

ids = [re.match(r'<section id="([^"]+)"', f).group(1) for f in frames]
assert len(ids) == len(set(ids)) == 18 and all(i.startswith('engine-acp-') for i in ids), ids

# ---------------------------------------------------------------- edits to the engine-new frames (counted)
out = src
PROG = {'Kiro': 'kiro-cli', 'Droid': 'droid', 'OMP': 'omp', 'Mistral Vibe': 'vibe', 'GLM': 'glm'}
NV = 'Starts over ACP. Not verified on a real install.'
edited = {}


def edit_section(text, sid, fn):
    m = re.search(r'<section id="%s">.*?</section>' % re.escape(sid), text, re.S)
    old = m.group(0)
    new = fn(old)
    assert new != old, sid
    edited[sid] = edited.get(sid, 0) + 1
    return text[:m.start()] + new + text[m.end():]


def fix_rows(sec, expect):
    cnt = [0]

    def sub(m):
        cnt[0] += 1
        return (m.group(1) + PROG[m.group(2)] + m.group(3) + '<span class="st ok"><i class="sd"></i>Ready</span>' + m.group(4))
    pat = re.compile(r'(<b style="font-weight:400;color:var\(--t1\)">(%s)</b><br><small class="t3" style="font-size:12px">)%s(</small></span><span style="display:flex;gap:6px;flex-wrap:wrap;justify-content:flex-end">)(<span class="st "><i class="sd"></i>Not verified</span>)'
                     % ('|'.join(map(re.escape, PROG)), re.escape(NV)))
    new = pat.sub(sub, sec)
    assert cnt[0] == expect, (cnt[0], expect)
    return new


out = edit_section(out, 'engine-new-list', lambda t: fix_rows(t, 3))
out = edit_section(out, 'engine-new-list-narrow', lambda t: fix_rows(t, 3))


def list_taller(t):
    # the last Not built yet row was cut by the frame bottom (a clip the overlap scan flags): 930 px to 990 px
    assert t.count('style="width:1000px;height:930px"') == 1
    return t.replace('style="width:1000px;height:930px"', 'style="width:1000px;height:990px"')


out = edit_section(out, 'engine-new-list', list_taller)
out = edit_section(out, 'engine-new-found', lambda t: fix_rows(t, 5))
FOUND_OLD = 'Planned. Each engine as a found program: Not verified, because none was run on a real install, and no Ready label until a turn has run. The five ACP engines read “Starts over ACP”; '
FOUND_NEW = 'Planned. Each engine as a found program: Ready (it starts) beside Not verified, because none was run on a real install. The five ACP engines read their program as the line, as the app writes it for a known engine; '
def found_p(t):
    assert t.count(FOUND_OLD) == 1, 'found p'
    return t.replace(FOUND_OLD, FOUND_NEW)


out = edit_section(out, 'engine-new-found', found_p)

# Login rows and Location suffix of the ACP details
LOGIN_OLD = '<small>Sign in with <span class="pd-ex">%s</span> · the vendor program’s own sign-in; Orbyn does not handle it</small></div><span class="st planned">Planned</span></div>'
LOGIN_NEW = '<small>No login needed</small></div>%s</div>'
SIGNS = {'droid': 'droid login', 'omp': 'omp login', 'vibe': None, 'glm': None}
for k in ('droid', 'droid-error', 'omp', 'vibe', 'glm'):
    prog = k.split('-')[0]

    def f(t, prog=prog):
        old = LOGIN_OLD % prog
        assert t.count(old) == 1, prog
        return t.replace(old, LOGIN_NEW % (copy_cmd(SIGNS[prog]) if SIGNS[prog] else ''))
    out = edit_section(out, 'engine-new-' + k, f)

LOGIN_SENT = {
    'droid': ('Login reads “Sign in with droid”, the vendor program’s own command: Planned until it is confirmed.',
              'Login reads No login needed, with the sign-in command the engine names to copy (a sample here).'),
    'omp': ('Login reads “Sign in with omp”, the vendor program’s own command: Planned until it is confirmed.',
            'Login reads No login needed, with the sign-in command the engine names to copy (a sample here).'),
    'vibe': ('Login reads “Sign in with vibe”, the vendor program’s own command: Planned until it is confirmed.',
             'Login reads No login needed; this sample engine names no terminal sign-in, so no command shows.'),
    'glm': ('Login reads “Sign in with glm”, the vendor program’s own command: Planned until it is confirmed.',
            'Login reads No login needed; this sample engine names no terminal sign-in, so no command shows.'),
    'droid-error': ('Login reads “Sign in with droid”, Planned until the command is confirmed.',
                    'Login reads No login needed, with the sign-in command the engine names to copy (a sample here).'),
}
for k, (a, b) in LOGIN_SENT.items():
    def g(t, a=a, b=b):
        assert t.count(a) == 1, a
        return t.replace(a, b)
    out = edit_section(out, 'engine-new-' + k, g)

LOC_OLD = ' · Orbyn starts it over ACP</small>'
for k in ('kiro', 'kiro-signed-out', 'droid', 'droid-error', 'omp', 'vibe', 'glm'):
    def h(t):
        assert t.count(LOC_OLD) == 1
        return t.replace(LOC_OLD, '</small>')
    out = edit_section(out, 'engine-new-' + k, h)

# Kiro: Login reads No login needed (an ACP engine has no signed-in state); the signed-out frame says why it is Planned
def kiro_login(t):
    old = '<div class="lab2"><b>Login</b><small>Signed in</small></div></div>'
    assert t.count(old) == 1
    return t.replace(old, '<div class="lab2"><b>Login</b><small>No login needed</small></div>' + copy_cmd('kiro-cli login') + '</div>')
out = edit_section(out, 'engine-new-kiro', kiro_login)


def kiro_so(t):
    old = 'In the app an ACP engine has no signed-out state today, so this needs a host adapter that asks.'
    assert t.count(old) == 1
    return t.replace(old, 'In the app an ACP engine has no signed-out state today: auth is reactive, so the host reports kind auth when Kiro fails to open, and engine-acp-kiro-states draws that. This frame is the proactive check T3 makes, which needs a host adapter that asks.')
out = edit_section(out, 'engine-new-kiro-signed-out', kiro_so)

# ---------------------------------------------------------------- insert, TOC, count
last = section(out, 'engine-new-muse-signed-out')
at = out.index(last) + len(last)
out = out[:at] + '\n' + '\n'.join(frames) + out[at:]
TITLE = {}
for f in frames:
    m = re.match(r'<section id="([^"]+)"><h2>(.*?)</h2>', f)
    TITLE[m.group(1)] = m.group(2)
toc_old = '<a href="#engine-new-muse-signed-out">Settings · Providers: Muse Code, signed out (Planned)</a>'
assert out.count(toc_old) == 1
out = out.replace(toc_old, toc_old + ''.join('<a href="#%s">%s</a>' % (i, TITLE[i]) for i in ids))
m = re.search(r'(\d+) screens, each drawn', out)
n = int(m.group(1))
assert src.count('<section id=') == n and out.count('<section id=') == n + 18, (n, src.count('<section id='))
out = out.replace('%d screens, each drawn' % n, '%d screens, each drawn' % (n + 18), 1)
open(PATH, 'w', encoding='utf-8').write(out)
print('engine-acp-* added: %d -> %d screens; edited %s' % (n, n + 18, sorted(edited)))
