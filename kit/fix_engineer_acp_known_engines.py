#!/usr/bin/env python3
"""ACP engines, known-engine data and start issues (Engineer): rebuilds the 18 engine-acp-* frames in place (same ids) and edits 17 engine-new-* frames, after orbyn-engineering #1152 and #1153.
Code read (read only, app origin/main 22ce0eb9): crates/orbyn-core/src/agents/engines/known.rs (Kiro `kiro-cli acp --agent-engine=v3 --auth-method=cli`, Factory Droid `droid exec --output-format acp`, Oh My Pi `omp acp`,
Mistral Vibe `vibe-acp`, GLM `glm-acp-agent`, Kimi Code `kimi acp`; the five new ones ask nothing yet (asks false), so they carry Unmanaged and Not verified; Kimi asks, so Not verified only), provider_list.rs,
provider_facts.rs, vendor_pages.rs; engine-host/src/families/{acp,codex}.mjs (#1150: the Node codex family exists, the Rust host hub still has claude and cursor slots only).
Eng 4 (messages of this task): sign-in `kiro-cli login`, `kimi login` (device-code OAuth, offered as an ACP terminal method, so the existing sign-in capture shows it); Droid takes its key from the environment; Vibe needs a Mistral API key or a Le Chat plan;
GLM needs a Z.AI GLM Coding Plan; Oh My Pi's sign-in is not stated. Droid, omp, vibe-acp, glm-acp-agent launch commands are UNVERIFIED in the code. A program that rejects its arguments is a failed start.
BETA now: the three list frames that draw only what the code builds (ready, not installed, ready narrow). PLANNED: signed-out and failed-start display for an ACP engine (EngineStatus.start_issue {kind signed_out|failed, message, at} and two provider
labels, shape agreed with Eng 2, messages are Orbyn's own sentences and never agent output), every engine host row and card for ACP and Codex (the hub has no slot), and the detail pages of these engines.
Not drawn: any autopilot claim (Eng 4 resolved it: Unmanaged label, nothing about autopilot in the UI; the note under the label reads exactly: Not seen asking before it acts.).
Run: python3 kit/fix_engineer_acp_known_engines.py. Idempotent: does nothing when engine-acp-droid-states already says Factory Droid; all-or-none; counts asserted.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
src = open(PATH, encoding='utf-8').read()

_done = re.search(r'<section id="engine-acp-droid-states">.*?</section>', src, re.S)
assert _done, 'engine-acp-* frames (PR #399) are not in this page'
if 'Factory Droid' in _done.group(0):
    print('known-engine update already applied: nothing to do')
    sys.exit(0)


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




# ---------------------------------------------------------------- the engines (known.rs, app main 22ce0eb9)
NV = ('', 'Not verified')
ACP = [
    dict(k='kiro', name='Kiro', mono='Ki', prog='kiro-cli', launch='kiro-cli acp --agent-engine=v3 --auth-method=cli', sign='kiro-cli login', unmanaged=True,
         out='Kiro isn’t signed in. Run kiro-cli login, then try again.'),
    dict(k='droid', name='Factory Droid', mono='FD', prog='droid', launch='droid exec --output-format acp', sign=None, unmanaged=True,
         out='Factory Droid isn’t signed in. Give it its API key in its environment, then try again.'),
    dict(k='omp', name='Oh My Pi', mono='OP', prog='omp', launch='omp acp', sign=None, unmanaged=True,
         out='Oh My Pi isn’t signed in. Sign in through its own CLI, then try again.'),
    dict(k='vibe', name='Mistral Vibe', mono='MV', prog='vibe-acp', launch='vibe-acp', sign=None, unmanaged=True,
         out='Mistral Vibe isn’t signed in. It needs a Mistral API key or a Le Chat plan. Sign in through its own CLI, then try again.'),
    dict(k='glm', name='GLM', mono='GL', prog='glm-acp-agent', launch='glm-acp-agent', sign=None, unmanaged=True,
         out='GLM isn’t signed in. It needs a Z.AI GLM Coding Plan. Sign in through its own CLI, then try again.'),
    dict(k='kimi', name='Kimi Code', mono='Km', prog='kimi', launch='kimi acp', sign='kimi login', unmanaged=False,
         out='Kimi Code isn’t signed in. Run kimi login, then try again.'),
]
for e in ACP:
    e['path'] = '/usr/local/bin/' + e['prog']
    e['fail'] = '%s exited when Orbyn started it as %s. Check its log or update it.' % (e['name'], e['launch'])
CODEX = dict(name='Codex', mono='X', prog='codex', path='/usr/local/bin/codex', sign='codex login', ver='0.166.0')


def labels(e):
    out = [pill('', 'Unmanaged')] if e['unmanaged'] else []
    return out + [pill('', 'Not verified')]


# ---------------------------------------------------------------- list rows (what the app's own list writes)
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
        return tr(e['mono'], e['name'], e['prog'] + (' · Not seen asking before it acts.' if e['unmanaged'] else ''), [pill('ok', 'Ready')] + labels(e))
    if state == 'not-found':
        return tr(e['mono'], e['name'], 'via ACP', [pill('', 'Not found')])
    if state == 'signed-out':
        # Planned: signed_out sets auth to logged out, so the row reads Signed out with the command, as Codex does
        return tr(e['mono'], e['name'], e['prog'], [pill('', 'Signed out')] + ([mono(e['sign'])] if e['sign'] else []) + labels(e))
    if state == 'failed':
        # Planned: a start issue of kind failed; the line is Orbyn's own sentence
        return tr(e['mono'], e['name'], 'Exited when Orbyn started it. Check its log or update it.', [pill('', 'Start failed')] + labels(e))
    raise AssertionError(state)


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


def list_frame(sid, h2, p, body, narrow=False, height=None, width=1000):
    shell = SHELL_N if narrow else SHELL_W
    if narrow:
        shell = shell.replace('style="width:560px;height:840px"', 'style="width:560px;height:%dpx"' % (height or 840))
    else:
        shell = shell.replace('style="height:784px"', 'style="width:%dpx;height:%dpx"' % (width, height or 784))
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


BETA = '<span class="sbb-label">Beta</span>'
frames = []
TITLES = {}  # id -> TOC title (the page's TOC carries the title without its status mark)


def add(fid, toc, html):
    assert html.startswith('<section id="%s">' % fid) and html.endswith('</section>'), fid
    frames.append(html)
    TITLES[fid] = toc


SAMPLES = ('Programs and launch commands are the app’s known-engine entries (known.rs): Kiro’s arguments are T3 Code’s; the Droid, Oh My Pi, Mistral Vibe and GLM commands are unverified in the code; '
           'paths and versions are samples.')
CODE = ' Code decides: orbyn-engineering #1152 and #1153 (known.rs, provider_list.rs, provider_facts.rs). '

# ---------------------------------------------------------------- lists
acp_ready = [acp_row(e, 'ready') for e in ACP]
T = 'Settings · Providers: the six ACP engines and Codex, ready'
add('engine-acp-list-ready', T, list_frame(
    'engine-acp-list-ready', T + BETA,
    'Beta. All seven engines found and usable, as the app’s own list writes them. Codex is In use with Ready and Open (Codex has a detail page). The six ACP engines are known engines, listed when their program is on this computer: each reads its program as the line, '
    'Ready (it starts) and Not verified (never observed on a real install). The five new ones also read Unmanaged, because none was observed asking before it acts; Kimi Code asks, so it has Not verified only. No Open: only Claude Code, Codex and OpenCode have a detail page. '
    + SAMPLES + CODE, LIST_BANNER + group('In use', [codex_row('ready')]) + group('More engines', acp_ready, MORE_NOTE), height=860))

T = 'Settings · Providers: the six ACP engines and Codex, signed out'
add('engine-acp-list-signed-out', T + ' (Planned)', list_frame(
    'engine-acp-list-signed-out', T + ' (Planned)',
    'Planned. Codex is Signed out with its own command to copy: built. The six ACP engines signed out is the shape agreed with Eng 2: a start issue of kind signed_out sets the engine’s auth to logged out and carries the sign-in command, so the row reads Signed out '
    'instead of Ready, with the command for Kiro (kiro-cli login) and Kimi Code (kimi login, which the agent also offers as an ACP terminal method, so the existing capture shows it). The other four name no command: their line stays the program and the sentence in the detail says how they sign in. '
    'Today an ACP engine never reads Signed out: its auth is Not applicable. ' + SAMPLES,
    LIST_BANNER + group('In use', [codex_row('signed-out')]) + group('More engines', [acp_row(e, 'signed-out') for e in ACP], MORE_NOTE), height=860, width=1120))

T = 'Settings · Providers: the six ACP engines and Codex, not installed'
add('engine-acp-list-not-installed', T, list_frame(
    'engine-acp-list-not-installed', T + BETA,
    'Beta. None of the seven is found. The app lists every registered engine that is missing under Not found with that label alone; the ACP rows read via ACP and have no Open. Codex keeps Open: its detail page carries the install page. '
    'The six ACP engines have no install page in the app (vendor_pages.rs lists claude, codex, cursor, opencode, cline and copilot). ' + SAMPLES + CODE,
    LIST_BANNER + group('Not found', [codex_row('not-found')] + [acp_row(e, 'not-found') for e in ACP]), height=784))

HOST_FAIL = [
    host_row('X', 'Codex', 'Stopped 5 times in 5 minutes. Last error: the host did not say hello within 10 seconds.', pill('err', 'Can’t start'), ghost('Try again')),
    host_row('A', 'ACP agents', 'Stopped 5 times in 5 minutes. Last error: the host did not say hello within 10 seconds.', pill('err', 'Can’t start'), ghost('Try again')),
]
T = 'Settings · Providers: the six ACP engines and Codex, failed to start'
add('engine-acp-list-failed', T + ' (Planned)', list_frame(
    'engine-acp-list-failed', T + ' (Planned)',
    'Planned. Codex is under Found, can’t start when the signed manifest names its version as incompatible: built. A failed start of an ACP engine is the agreed shape: a start issue of kind failed with a message that is Orbyn’s own sentence, never the agent’s output, '
    'and a provider label (here Start failed; the word is not fixed). A program that rejects its arguments is a failed start: the row says so in one line and the detail’s sentence names the launch command Orbyn used. Below, the engine host group for the Codex and ACP families, Planned (the Rust hub has claude and cursor slots only). ' + SAMPLES,
    LIST_BANNER + group('Found, can’t start', [codex_row('failed')]) + group('More engines', [acp_row(e, 'failed') for e in ACP], MORE_NOTE)
    + group('Engine host', HOST_FAIL, planned=True, cap=HOST_CAP), height=1000, width=1120))

T = 'Settings · Providers: the six ACP engines and Codex, ready, in a narrow window'
add('engine-acp-list-ready-narrow', T, list_frame(
    'engine-acp-list-ready-narrow', T + BETA,
    'Beta. The ready list in a window of 560 px: the left bar and the category column are folded, rows keep name, labels and action, the line under a name wraps and nothing is cut. ' + SAMPLES + CODE,
    LIST_BANNER + group('In use', [codex_row('ready')]) + group('More engines', acp_ready, MORE_NOTE), narrow=True, height=960))

T = 'Settings · Providers: the six ACP engines and Codex, failed to start, in a narrow window'
add('engine-acp-list-failed-narrow', T + ' (Planned)', list_frame(
    'engine-acp-list-failed-narrow', T + ' (Planned)',
    'Planned. The failed list in a window of 560 px: the sentence under each engine wraps, the labels never truncate and Try again stays on its row. ' + SAMPLES,
    LIST_BANNER + group('Found, can’t start', [codex_row('failed')]) + group('More engines', [acp_row(e, 'failed') for e in ACP[:2]], MORE_NOTE)
    + group('Engine host', HOST_FAIL, planned=True, cap=HOST_CAP), narrow=True, height=980))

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
T = 'Settings · Providers: the engine host rows of the Codex and ACP families'
add('engine-acp-host-group', T + ' (Planned)', list_frame(
    'engine-acp-host-group', T + ' (Planned)',
    'Planned. The Engine host group for the two families, each in the five states a person sees: Not started, Running, Stopped when idle, Restarting and Can’t start with Try again. The words are the app’s own (hostText.ts). '
    'The host has an acp family (#1141) and now a codex family (#1150), both in Node; the Rust hub still has claude and cursor slots only, so no row is read today. The ACP family runs one agent process per open session inside one host. The values are samples.',
    group('Engine host', HOST_ROWS, planned=True, cap=HOST_CAP), height=780))

# ---------------------------------------------------------------- Codex detail frames
INSTALL_PAGE = 'learn.chatgpt.com'
HOSTCARD_NOTE = ('<div class="pa-cap" style="padding-top:10px">' + PLANNED + ' Codex does not run through the engine host yet: the host has a codex family (#1150) but the Rust hub has claude and cursor slots only, '
                 'so no host state is read for Codex today.</div>')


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
T = 'Settings · Providers: Codex on the host, not installed'
add('engine-acp-codex-not-installed', T + ' (Planned)', detail_frame(
    'engine-acp-codex-not-installed', T + ' (Planned)',
    'Planned. Codex is not on this computer: the app’s Not found card with the vendor’s install page, ' + INSTALL_PAGE + ', and Check again. Orbyn installs nothing itself and looks again when you come back to the window.' + CODEX_P,
    'Codex',
    banner('Codex isn’t installed on this computer.')
    + srow('Install', 'Follow Codex’s own instructions on its official install page, %s. Orbyn installs nothing itself.' % INSTALL_PAGE, ghost('Open Codex’s instructions · %s' % INSTALL_PAGE))
    + srow('After installing', 'Orbyn looks again when you come back, or on demand.', ghost('Check again'))
    + srow('Version', 'Unknown', ghost('Check for update')) + srow('Login', 'Login unknown') + srow('Location', '<span class="pd-ex">Not found</span>')
    + host_card([srow('State', 'Starts with the first thread that uses it.', pill('', 'Not started'))]) + HOSTCARD_NOTE))
T = 'Settings · Providers: Codex on the host, installed'
add('engine-acp-codex-installed', T + ' (Planned)', detail_frame(
    'engine-acp-codex-installed', T + ' (Planned)',
    'Planned. Codex is found and its version read, but the sign-in could not be confirmed: Login reads Login unknown, and the router keeps refusing it until it is known. The list shows no label for this (provider_facts.rs). The host has not started: it starts with the first thread.' + CODEX_P,
    'Codex',
    srow('Version', CODEX['ver'], ghost('Check for update')) + srow('Login', 'Login unknown') + loc
    + host_card([srow('State', 'Starts with the first thread that uses it.', pill('', 'Not started'))]) + codex_models() + HOSTCARD_NOTE))
T = 'Settings · Providers: Codex on the host, signed out'
add('engine-acp-codex-signed-out', T + ' (Planned)', detail_frame(
    'engine-acp-codex-signed-out', T + ' (Planned)',
    'Planned. Codex reports it is not signed in: Login reads Not signed in with `codex login` to copy and Check again. Orbyn shows the command and never runs it. Models wait for the sign-in, as the app writes it.' + CODEX_P,
    'Codex',
    srow('Version', CODEX['ver'], ghost('Check for update'))
    + srow('Login', 'Not signed in', copy_cmd(CODEX['sign']), ghost('Check again')) + loc
    + host_card([srow('State', 'Starts with the first thread that uses it.', pill('', 'Not started'))]) + codex_models(True) + HOSTCARD_NOTE))
T = 'Settings · Providers: Codex on the host, ready'
add('engine-acp-codex-ready', T + ' (Planned)', detail_frame(
    'engine-acp-codex-ready', T + ' (Planned)',
    'Planned. Codex signed in and Running on the host: the card says since when and which host and protocol (the host’s own hello). Codex names the sign-in method, not the account, so Login reads Signed in alone.' + CODEX_P,
    'Codex',
    ver_ok + srow('Login', 'Signed in') + loc
    + host_card([srow('State', 'Since 09:12 today', pill('ok', 'Running')), srow('Host', '<span class="mono">orbyn-engine-host 0.1.0</span> · protocol 1')])
    + codex_models() + HOSTCARD_NOTE))
T = 'Settings · Providers: Codex on the host, failed to start'
add('engine-acp-codex-failed', T + ' (Planned)', detail_frame(
    'engine-acp-codex-failed', T + ' (Planned)',
    'Planned. Codex does not run: the app’s error banner names where Orbyn tried to run it and offers Check again, and the host card says Can’t start after five stops in five minutes, with the last error and Try again. The banner’s reason is a sample.' + CODEX_P,
    'Codex',
    banner('Couldn’t run %s. It exited with code 1.' % CODEX['path'], err=True, end=ghost('Check again'))
    + srow('Version', CODEX['ver'], ghost('Check for update'), pill('', 'Can’t start')) + srow('Login', 'Signed in') + loc
    + host_card([srow('State', 'Stopped 5 times in 5 minutes.', pill('err', 'Can’t start'), ghost('Try again')),
                 srow('Last error', 'The host did not say hello within 10 seconds')]) + HOSTCARD_NOTE))


# ---------------------------------------------------------------- one frame per ACP engine, five states
def acp_cards(e):
    n, path, sign = e['name'], e['path'], e['sign']
    lab = ''.join(labels(e))
    login = srow('Login', 'No login needed', *([copy_cmd(sign)] if sign else []))
    note = 'Unknown' + ('<br>Not seen asking before it acts.' if e['unmanaged'] else '')
    version = srow('Version', note, ghost('Check for update'), lab)
    location = srow('Location', ex(path))
    models = GRP % 'Models' + '<div class="card" style="gap:4px"><span class="t3" style="font-size:12.5px">Default model</span></div>'
    host_ok = GRP % ('Engine host ' + PLANNED_INLINE) + srow('State', 'Since 09:12 today', pill('ok', 'Running'))
    cards = []
    cards.append(('Not installed', banner('%s isn’t installed on this computer.' % n)
                  + srow('Install', 'Follow %s’s own install instructions. Orbyn installs nothing itself.' % n)
                  + srow('After installing', 'Orbyn looks again when you come back, or on demand.', ghost('Check again'))
                  + srow('Location', '<span class="pd-ex">Not found</span>')))
    cards.append(('Installed', version + login + location + host_card([srow('State', 'Starts with the first thread that uses it.', pill('', 'Not started'))])))
    cards.append(('Signed out', banner(e['out'], err=True) + srow('Version', note, lab)
                  + srow('Login', 'Not signed in', *([copy_cmd(sign)] if sign else []), ghost('Check again')) + location))
    cards.append(('Ready', version + login + location + host_ok + models))
    cards.append(('Failed to start', banner(e['fail'], err=True) + srow('Version', note, pill('', 'Start failed'), lab) + location
                  + host_card([srow('State', 'Stopped 5 times in 5 minutes.', pill('err', 'Can’t start'), ghost('Try again'))])))
    return cards


NEEDS = {
    'kiro': 'Kiro signs in with kiro-cli login (T3 Code’s command). ',
    'kimi': 'Kimi Code signs in with kimi login (device-code OAuth); the agent also offers it as an ACP terminal method, so the existing sign-in capture shows the command. ',
    'droid': 'Factory Droid takes its API key from its environment, so Login shows no command. ',
    'omp': 'Oh My Pi’s sign-in is not stated anywhere, so Login shows no command. ',
    'vibe': 'Mistral Vibe needs a Mistral API key or a Le Chat plan, so Login shows no command. ',
    'glm': 'GLM needs a Z.AI GLM Coding Plan, so Login shows no command. ',
}
UNVERIFIED = {'droid': ' Its launch command (droid exec --output-format acp) is unverified in the code.', 'omp': ' Its launch command (omp acp; guides also show --mode acp) is unverified in the code.',
              'vibe': ' Its launch command (vibe-acp) is unverified in the code.', 'glm': ' Its launch command (glm-acp-agent, an npm package) is unverified in the code.',
              'kiro': ' The host starts it as kiro-cli acp --agent-engine=v3 --auth-method=cli (T3 Code’s arguments).', 'kimi': ' It is launched as kimi acp.'}
for e in ACP:
    n = e['name']
    T = 'Settings · Providers: %s on the host, every state' % n
    add('engine-acp-' + e['k'] + '-states', T + ' (Planned)', minis(
        'engine-acp-' + e['k'] + '-states', T + ' (Planned)',
        'Planned. The detail page of %s in its five states: not installed, installed, signed out, ready and failed to start. The page is Planned: only Claude Code, Codex and OpenCode have a detail page (providerDetailFamily.ts), and the host does not run ACP yet. '
        'The rows are the app’s own: Version reads Unknown (an ACP engine’s version is not probed), Login reads No login needed, and the labels %s sit on the Version row. '
        'Signed out and Failed to start are the agreed start issue (Planned): Login reads Not signed in with the command when there is one, and the banner is Orbyn’s own sentence, never the agent’s output. ' % (n, 'Unmanaged and Not verified' if e['unmanaged'] else 'Not verified')
        + NEEDS[e['k']] + UNVERIFIED[e['k']] + ' Values are samples.', acp_cards(e), cols=2, h=430))

ids = [re.match(r'<section id="([^"]+)"', f).group(1) for f in frames]
assert len(ids) == len(set(ids)) == 18 and all(i.startswith('engine-acp-') for i in ids), ids


# ---------------------------------------------------------------- engine-new-* edits (counted)
out = src
edited = {}
NEWSEC = r'<section id="%s">.*?</section>'


def edit_section(text, sid, fn):
    m = re.search(NEWSEC % re.escape(sid), text, re.S)
    assert m, sid
    old = m.group(0)
    new = fn(old)
    assert new != old, sid
    edited[sid] = edited.get(sid, 0) + 1
    return text[:m.start()] + new + text[m.end():]


def rep(t, old, new, n=1):
    assert t.count(old) == n, (old[:70], t.count(old), n)
    return t.replace(old, new)


def setp(t, text):
    new, c = re.subn(r'(<h2>.*?</h2><p>).*?(</p>)', lambda m: m.group(1) + text + m.group(2), t, count=1, flags=re.S)
    assert c == 1
    return new


UM = '<span class="st "><i class="sd"></i>Unmanaged</span>'
NVP = '<span class="st "><i class="sd"></i>Not verified</span>'
ROWB = r'<b style="font-weight:400;color:var\(--t1\)">'
NEW5 = ('Kiro', 'Droid', 'OMP', 'Mistral Vibe', 'GLM')


def unmanaged_rows(t, expect):
    cnt = [0]

    def sub(m):
        cnt[0] += 1
        return m.group(1) + UM + NVP
    pat = re.compile(r'(' + ROWB + '(?:' + '|'.join(map(re.escape, NEW5)) + r')</b>(?:(?!' + ROWB + r').)*?justify-content:flex-end">(?:(?!' + ROWB + r')(?!' + re.escape(NVP) + r').)*?)' + re.escape(NVP), re.S)
    new = pat.sub(sub, t)
    assert cnt[0] == expect, (cnt[0], expect)
    return new


def unmanaged_version(t):
    # the Version row of a detail page: Unmanaged goes before Not verified
    t = rep(t, '<b>Version</b><small>Unknown</small>', '<b>Version</b><small>Unknown<br>Not seen asking before it acts.</small>')
    return rep(t, NVP, UM + NVP)


def names(t):
    t = re.sub(r'(?<!Factory )\bDroid\b', 'Factory Droid', t)
    t = re.sub(r'\bOMP\b', 'Oh My Pi', t)
    t = t.replace('>Dr<', '>FD<').replace('>OM<', '>OP<')
    t = re.sub(r'(?<![-\w])vibe(?![-\w])', 'vibe-acp', t)
    t = re.sub(r'(?<![-\w])glm(?![-\w])', 'glm-acp-agent', t)
    return t


def row_sub(t, name, old, new):
    return rep(t, '>%s</b><br><small class="t3" style="font-size:12px">%s</small>' % (name, old), '>%s</b><br><small class="t3" style="font-size:12px">%s</small>' % (name, new))


def finish(t):
    return names(t)


# lists
LP_OLD = ' Planned. None of the eight is in the app today except Pi and Muse Code, which sit under Not built yet. Pi, Muse Code and OpenCode serve are not ACP: each needs a driver of its own. The other five would start over ACP. Droid, OMP, Mistral Vibe and GLM have no program name in the code, so their paths in these frames are samples.'
LP_NEW = (' Planned. Kiro, Droid, OMP, Mistral Vibe and GLM are known engines in the app now (known.rs) and list when their program is found; the Droid, OMP, Vibe and GLM launch commands are unverified there. '
          'The five carry Unmanaged (none was seen asking before it acts) and Not verified. Pi and Muse Code sit under Not built yet, and OpenCode serve is not in the code: each needs a driver of its own. The paths in these frames are samples.')


def list_t(t):
    t = rep(t, LP_OLD, LP_NEW)
    t = rep(t, 'style="width:1000px;height:', 'style="width:1120px;height:')
    return finish(unmanaged_rows(t, 3))


out = edit_section(out, 'engine-new-list', list_t)
out = edit_section(out, 'engine-new-list-narrow', lambda t: finish(unmanaged_rows(t, 3)))
out = edit_section(out, 'engine-new-list-planned', lambda t: finish(setp(t,
    'Planned. What the list could say if no driver existed: all eight under Not built yet, each with the Planned label and no action. Today the app already lists Kiro, Droid, OMP, Mistral Vibe and GLM as known engines when their program is found '
    '(engine-acp-list-ready); this frame keeps the older all-Planned reading. Pi and Muse Code are the words the app has now; OpenCode serve is not in the code.')))


def found_t(t):
    t = rep(t, 'as the app writes it for a known engine; ', 'as the app writes it for a known engine, and carry Unmanaged because none was observed asking before it acts; ')
    t = rep(t, 'style="width:1000px;height:', 'style="width:1120px;height:')
    return finish(unmanaged_rows(t, 5))


out = edit_section(out, 'engine-new-found', found_t)


def signin_t(t):
    t = setp(t, 'Planned. What the list can say about sign-in. An ACP engine’s auth is Not applicable in the app today and it keeps its own sign-in. Planned: a start issue of kind signed_out (agreed with Eng 2) sets auth to logged out and shows the sign-in command, '
                'so a row reads Signed out. Kiro has the command kiro-cli login; Factory Droid takes its API key from its environment; Mistral Vibe needs a Mistral API key or a Le Chat plan; GLM needs a Z.AI GLM Coding Plan; Oh My Pi’s sign-in is not stated. '
                'Muse Code has muse login. Pi and OpenCode serve have no sign-in check anywhere in the code, so Pi says so with a Planned label and OpenCode serve leaves sign-in to OpenCode.')
    t = row_sub(t, 'Droid', 'Its own sign-in. It tells you when it runs.', 'Its API key comes from its environment.')
    t = row_sub(t, 'OMP', 'Its own sign-in. It tells you when it runs.', 'Sign in through its own CLI.')
    t = row_sub(t, 'Mistral Vibe', 'Its own sign-in. It tells you when it runs.', 'Needs a Mistral API key or a Le Chat plan.')
    t = row_sub(t, 'GLM', 'Its own sign-in. It tells you when it runs.', 'Needs a Z.AI GLM Coding Plan.')
    t = rep(t, 'style="width:1000px;height:', 'style="width:1120px;height:')
    return finish(unmanaged_rows(t, 5))


out = edit_section(out, 'engine-new-signin', signin_t)
out = edit_section(out, 'engine-new-not-found', finish)
out = edit_section(out, 'engine-new-error', finish)


# details
def detail(extra_p, um=True, drop_cmd=None, sentence=None):
    def f(t):
        if sentence:
            t = rep(t, sentence[0], sentence[1])
        if drop_cmd:
            t = rep(t, copy_cmd(drop_cmd), '')
        if um:
            t = unmanaged_version(t)
        return finish(t)
    return f


KIRO_L = ' It starts as kiro-cli acp --agent-engine=v3 --auth-method=cli. Unmanaged and Not verified sit on the Version row.'
out = edit_section(out, 'engine-new-kiro', detail(None, sentence=('so it reads Unknown.', 'so it reads Unknown.' + KIRO_L)))
out = edit_section(out, 'engine-new-kiro-signed-out', lambda t: finish(unmanaged_version(setp(t,
    'Planned. Kiro is signed out. The agreed start issue of kind signed_out sets its auth to logged out and carries kiro-cli login: the detail shows the command to copy, never runs it, offers Check again and says models need a sign-in, as the app does for a signed-out engine. '
    'Auth is reactive, so this shows after Kiro fails to open, not from a proactive check. The message is Orbyn’s own sentence. engine-acp-kiro-states draws the same state. Values are samples.'))))

DROID_OLD = 'The program name droid is Products Research’s ruling and the path is a sample. Login reads No login needed, with the sign-in command the engine names to copy (a sample here).'
OMP_OLD = 'The program name omp is Products Research’s ruling and the path is a sample. Login reads No login needed, with the sign-in command the engine names to copy (a sample here).'
VIBE_OLD = 'The program name vibe is Products Research’s ruling and the path is a sample. Login reads No login needed; this sample engine names no terminal sign-in, so no command shows.'
GLM_OLD = 'The program name glm is Products Research’s ruling and the path is a sample. Login reads No login needed; this sample engine names no terminal sign-in, so no command shows.'
LAB = ' Unmanaged and Not verified sit on the Version row.'
out = edit_section(out, 'engine-new-droid', detail(None, drop_cmd='droid login', sentence=(DROID_OLD,
    'The program is droid, started as droid exec --output-format acp (known.rs; unverified there); the path is a sample. Login reads No login needed and shows no command: Factory Droid takes its API key from its environment.' + LAB)))
out = edit_section(out, 'engine-new-droid-error', detail(None, um=False, drop_cmd='droid login', sentence=(
    ' Login reads No login needed, with the sign-in command the engine names to copy (a sample here).',
    ' Login reads No login needed with no command: Factory Droid takes its API key from its environment. A program that rejects its arguments is a failed start.')))
out = edit_section(out, 'engine-new-omp', detail(None, drop_cmd='omp login', sentence=(OMP_OLD,
    'The program is omp, started as omp acp (known.rs; unverified there, and guides also show --mode acp); the path is a sample. Login reads No login needed and shows no command: Oh My Pi’s sign-in is not stated.' + LAB)))
out = edit_section(out, 'engine-new-vibe', detail(None, sentence=(VIBE_OLD,
    'The program is vibe-acp, started as vibe-acp (known.rs; unverified there); the path is a sample. Login reads No login needed and shows no command: Mistral Vibe needs a Mistral API key or a Le Chat plan.' + LAB)))
out = edit_section(out, 'engine-new-glm', detail(None, sentence=(GLM_OLD,
    'The program is glm-acp-agent, an npm package (known.rs; unverified there); the path is a sample. Login reads No login needed and shows no command: GLM needs a Z.AI GLM Coding Plan.' + LAB)))

# ---------------------------------------------------------------- rebuild the 18 engine-acp-* frames in place
for fr, i in zip(frames, ids):
    out = edit_section(out, i, lambda t, fr=fr: fr)

# TOC titles
def toc(text, sid, title):
    m = re.search(r'<a href="#%s">(.*?)</a>' % re.escape(sid), text)
    assert m, sid
    return text[:m.start(1)] + title + text[m.end(1):]


for i in ids:
    out = toc(out, i, TITLES[i])
for sid in ('engine-new-droid', 'engine-new-droid-error', 'engine-new-omp'):
    m = re.search(r'<a href="#%s">(.*?)</a>' % sid, out)
    out = toc(out, sid, names(m.group(1)))

# the page's counts do not change
assert out.count('<section id=') == src.count('<section id='), 'section count moved'
assert 'Products Research’s ruling' not in ''.join(re.search(NEWSEC % 'engine-new-droid', out, re.S).group(0))
open(PATH, 'w', encoding='utf-8').write(out)
print('rebuilt %d engine-acp-* frames in place; edited %d engine-new-* frames: %s' % (len(ids), len([k for k in edited if k.startswith('engine-new')]), sorted(k for k in edited if k.startswith('engine-new'))))
