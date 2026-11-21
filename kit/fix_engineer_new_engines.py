#!/usr/bin/env python3
"""Settings > Providers: eight new engines (Kiro, Droid, OMP, Mistral Vibe, GLM, Pi, Muse Code, OpenCode serve), 19 frames with the id prefix engine-new-.
All of it is PLANNED: none of the eight has a driver in the app today except as the two Not built yet rows Pi and Muse Code. Built from the existing Providers frames by copying
their app shell and row/banner/setting-row markup, so no new component or style is introduced; nothing outside the new sections, one run of TOC links and the screen count changes.

Reviewed against the app code (read only, orbyn-engineering main c4f264c40) and the T3 Code reference (MIT, commit 9168ca73d, read for function only, no look taken):
  crates/orbyn-core/src/agents/provider_list.rs  PLANNED has Pi, Muse Code, ZCode only; a registered engine's group is Not found when its program is missing, Can't start when its
      manifest says the version is broken, More engines when it starts over ACP and was never run on a real install (only OpenCode was), else In use; only claude, codex and opencode open a detail.
  crates/orbyn-core/src/agents/engines/known.rs  no entry for Kiro, Droid, OMP, Mistral Vibe or GLM; OpenCode is `opencode acp`; nothing names a server mode.
  crates/orbyn-core/src/agents/engines/vendor_pages.rs  an install page exists for claude, codex, cursor, opencode, cline, copilot only; an engine with none has no link.
  crates/orbyn-core/src/agents/driver/acp/mod.rs, sign_in.rs  an ACP engine's auth is Not applicable (Login reads "No login needed"); its sign-in command is the one the engine names in its
      handshake, shown to copy and never run; its version is not probed (Version reads Unknown).
  web/src/features/settings/providers/ProviderDetail.tsx  the rows: Version, Login, Location, Models, Remove (an engine that is not OpenCode); an error banner with Check again;
      a signed-out engine shows Models as "Sign in to see the models this account can use.".
  Nothing in the code states a capability for any of the eight, so no capability chip is drawn: one Planned row, What it can do, says Orbyn would show only what the engine reports.
  T3 (function only): kiro-cli (whoami reads the sign-in, `kiro-cli login` signs in), pi (`pi --mode rpc`), muse (`muse login`, `muse serve`), OpenCode serve at a server URL
  (placeholder http://127.0.0.1:4096, optional password, blank means start it when needed). Droid, OMP, Vibe and GLM are ACP registry agents in T3 and in the T3 sync plan; their program
  names are not in the code, so their path and their sign-in are samples and the rows say so. Unknown means a generic row with a Planned pill.
Run: python3 kit/fix_engineer_new_engines.py. Idempotent: does nothing when engine-new-list is already in the page.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
src = open(PATH, encoding='utf-8').read()

if '<section id="engine-new-list">' in src:
    print('engine-new-list already present: nothing to do')
    sys.exit(0)


def section(text, sid):
    m = re.search(r'<section id="%s">.*?</section>' % re.escape(sid), text, re.S)
    assert m, sid
    return m.group(0)


wide_src = section(src, 'provider-list')
narrow_src = section(src, 'provider-list-narrow')
det_src = section(src, 'provider-opencode')
SHELL_W = wide_src[wide_src.index('<div class="stage">'):wide_src.index('<div class="r">')]
SHELL_N = narrow_src[narrow_src.index('<div class="stage">'):narrow_src.index('<div class="r">')]
assert det_src[det_src.index('<div class="stage">'):det_src.index('<div class="r">')] == SHELL_W
assert SHELL_W.count('style="height:784px"') == 1 and SHELL_N.count('style="width:560px;height:840px"') == 1

# ---------------------------------------------------------------- markup the existing frames use
I_INFO = '<svg class="ic sm" aria-hidden="true"><use href="#i-info"/></svg>'
I_ALERT = '<svg class="ic sm" aria-hidden="true"><use href="#i-alert"/></svg>'
I_LEFT = '<svg class="ic sm" aria-hidden="true"><use href="#i-left"/></svg>'
I_X = '<svg class="ic" aria-hidden="true"><use href="#i-x"/></svg>'
I_PLUS = '<svg class="ic sm" aria-hidden="true"><use href="#i-plus"/></svg>'
I_COPY = '<svg class="ic sm"><use href="#i-copy"/></svg>'
GRID = 'grid-template-columns:28px minmax(0,1fr) auto auto'
CLOSE = ('<span class="acts"><span class="icb" role="button" aria-label="Close settings" title="Close settings">' + I_X + '</span></span>')
GRP = '<div class="grp" style="padding:18px 0 4px">%s</div>'
OPEN = '<span class="ghost sm">Open</span>'


def pill(kind, text):
    if kind == 'planned':
        return '<span class="st planned">%s</span>' % text
    return '<span class="st %s"><i class="sd"></i>%s</span>' % (kind, text)


OK, NOTV, SIGNED, NOTF, CANT = 'ok', '', '', '', ''


def tr(mono, name, sub, pills, act=''):
    return ('<div class="tr" style="%s"><span><span class="pl" style="background:var(--sel);color:var(--t1)">%s</span></span>'
            '<span><b style="font-weight:400;color:var(--t1)">%s</b><br><small class="t3" style="font-size:12px">%s</small></span>'
            '<span style="display:flex;gap:6px;flex-wrap:wrap;justify-content:flex-end">%s</span><span>%s</span></div>') % (GRID, mono, name, sub, ''.join(pills), act)


def group(heading, rows, note=None):
    out = GRP % heading
    if note:
        out += '<div class="banner info" style="margin:6px 0"><div>%s</div><div class="end"></div></div>' % note
    return out + '<div class="tbl">' + ''.join(rows) + '</div>'


def banner(text, err=False, end=''):
    return '<div class="banner%s" style="margin:6px 0">%s<div>%s</div><div class="end">%s</div></div>' % (' err' if err else ' ', I_ALERT if err else I_INFO, text, end)


def srow(title, small=None, *ctl):
    return '<div class="srow"><div class="lab2"><b>%s</b>%s</div>%s</div>' % (title, '<small>%s</small>' % small if small else '', ''.join(ctl))


def ghost(text):
    return '<span class="ghost sm">%s</span>' % text


# ---------------------------------------------------------------- the eight engines
# program, path and sign-in are samples where the code does not say (see the docstring)
E = {
    'kiro': dict(name='Kiro', mono='Ki', prog='kiro-cli', path='/usr/local/bin/kiro-cli', how='Orbyn starts it over ACP', signin='kiro-cli login', acp=True),
    'droid': dict(name='Droid', mono='Dr', prog='droid', path='/usr/local/bin/droid', how='Orbyn starts it over ACP', acp=True),
    'omp': dict(name='OMP', mono='OM', prog='omp', path='/usr/local/bin/omp', how='Orbyn starts it over ACP', acp=True),
    'vibe': dict(name='Mistral Vibe', mono='MV', prog='vibe', path='/usr/local/bin/vibe', how='Orbyn starts it over ACP', acp=True),
    'glm': dict(name='GLM', mono='GL', prog='glm', path='/usr/local/bin/glm', how='Orbyn starts it over ACP', acp=True),
    'pi': dict(name='Pi', mono='Pi', prog='pi', path='/usr/local/bin/pi', how='Orbyn starts it as pi --mode rpc, not over ACP', acp=False),
    'muse': dict(name='Muse Code', mono='Mu', prog='muse', path='/usr/local/bin/muse', how='Orbyn starts it as muse serve, not over ACP', signin='muse login', acp=False),
    'serve': dict(name='OpenCode serve', mono='OS', prog='opencode', path='/usr/local/bin/opencode', how='A server mode of OpenCode', acp=False),
}
ORDER = ['kiro', 'droid', 'omp', 'vibe', 'glm', 'pi', 'muse', 'serve']
ADDR = '127.0.0.1:4096'
NOT_VERIFIED_SUB = 'Starts over ACP. Not verified on a real install.'


def found_row(k, with_open=True):
    e = E[k]
    if k == 'serve':
        return tr(e['mono'], e['name'], 'Server mode of OpenCode · ' + ADDR, [pill('ok', 'Running'), pill('', 'Not verified')], OPEN if with_open else '')
    sub = NOT_VERIFIED_SUB if e['acp'] else 'Its own protocol, not ACP. Not verified on a real install.'
    return tr(e['mono'], e['name'], sub, [pill('', 'Not verified')], OPEN if with_open else '')


def planned_row(k):
    e = E[k]
    if k == 'pi':
        sub = 'Pi speaks its own protocol, not ACP. Orbyn has no driver for it yet.'
    elif k == 'muse':
        sub = 'Muse Code speaks its own protocol, not ACP. Orbyn has no driver for it yet.'
    elif k == 'serve':
        sub = 'A server mode of OpenCode. Not built.'
    else:
        sub = 'Starts over ACP. Not added to Orbyn yet.'
    return tr(e['mono'], e['name'], sub, [pill('planned', 'Planned')])


def notfound_row(k):
    e = E[k]
    sub = 'OpenCode is not installed on this computer.' if k == 'serve' else 'Not found on this computer.'
    return tr(e['mono'], e['name'], sub, [pill('', 'Not found')], OPEN)


def error_row(k):
    e = E[k]
    reasons = {'serve': 'Couldn’t start the server at %s. The port is in use.' % ADDR, 'pi': 'Couldn’t run %s. It needs Pi 0.80.5 or later.' % e['path']}
    return tr(e['mono'], e['name'], reasons.get(k, 'Couldn’t run %s. It exited with code 1.' % e['path']), [pill('', 'Can’t start')], OPEN)


def signin_row(k):
    e = E[k]
    if k == 'kiro':
        return tr(e['mono'], e['name'], 'Run kiro-cli login in a terminal.', [pill('', 'Signed out'), pill('', 'Not verified')], OPEN)
    if k == 'muse':
        return tr(e['mono'], e['name'], 'Run muse login in a terminal.', [pill('', 'Signed out'), pill('', 'Not verified')], OPEN)
    if e['acp']:
        return tr(e['mono'], e['name'], 'Its own sign-in. It tells you when it runs.', [pill('', 'Not verified')], OPEN)
    if k == 'pi':
        return tr(e['mono'], e['name'], 'Sign-in is not checked yet.', [pill('planned', 'Planned')], OPEN)
    return tr(e['mono'], e['name'], 'Server mode of OpenCode · its sign-in is OpenCode’s own.', [pill('ok', 'Running'), pill('', 'Not verified')], OPEN)


# ---------------------------------------------------------------- frame builders
def tail():
    # after the .pad is closed: .r, .split, .ecol, <main>, .ebody, .app, .stage
    return '</div></div></div></main></div></div></div></section>'


def head(sid, h2, p):
    return '<section id="%s"><h2>%s</h2><p>%s</p>' % (sid, h2, p)


def list_frame(sid, h2, p, body, narrow=False, height=None):
    shell = SHELL_N if narrow else SHELL_W
    if narrow:
        shell = shell.replace('style="width:560px;height:840px"', 'style="width:560px;height:%dpx"' % (height or 840))
    else:
        shell = shell.replace('style="height:784px"', 'style="width:1000px;height:%dpx"' % (height or 784))
    r = '<div class="r"><div class="ph"><h3 style="font-size:18px">Providers</h3>' + CLOSE + '</div><div class="pad" style="gap:0px">' + body + '</div>'
    return head(sid, h2, p) + shell + r + tail()


def detail_frame(sid, h2, p, title, rows, pill_in_title=''):
    ph = ('<div class="ph"><span class="t3" style="font-size:12.5px;display:inline-flex;align-items:center;gap:4px">' + I_LEFT + 'Providers</span><h3 style="font-size:18px">%s</h3>%s' % (title, pill_in_title) + CLOSE + '</div>')
    r = '<div class="r">' + ph + '<div class="pad" style="gap:0px">' + rows + '</div>'
    return head(sid, h2, p) + SHELL_W + r + tail()


CAN_DO = srow('What it can do', 'Orbyn would show only what the engine itself reports. Nothing is reported yet.', pill('planned', 'Planned'))


def models_block(k, signed_out=False):
    if signed_out:
        return GRP % 'Models' + '<div class="card" style="gap:4px"><span class="t3" style="font-size:12.5px">Sign in to see the models this account can use.</span></div>'
    if k == 'kiro':
        body = srow('Kiro default', None, '<span class="tgl on" role="switch" aria-checked="true"></span>')
    elif k == 'serve':
        body = (srow('anthropic/claude-sonnet-5-5', None, '<span class="tgl on" role="switch" aria-checked="true"></span>')
                + srow('openai/gpt-5.5', None, '<span class="tgl on" role="switch" aria-checked="true"></span>'))
    else:
        body = '<div class="card" style="gap:4px"><span class="t3" style="font-size:12.5px">No models reported yet.</span></div>'
    return (GRP % 'Models' + body + '<div style="display:flex;gap:8px;padding:12px 0"><span class="ghost sm">' + I_PLUS + 'Add custom model</span>'
            + ghost('Refresh models') + '</div>')


REMOVE = srow('Remove', 'Removes this engine from Orbyn. Its sign-in and sessions stay with the engine.', '<span style="color:var(--red)">Remove…</span>')


def engine_detail(k, state='found'):
    e = E[k]
    rows = ''
    if state == 'error':
        rows += banner('Couldn’t run %s. It exited with code 1.' % e['path'], err=True, end=ghost('Check again'))
    else:
        rows += banner('Orbyn has not seen %s launch, list models or ask for approvals on a real install. Treat it as not verified.' % e['prog'] if k != 'serve'
                       else 'OpenCode serve is OpenCode’s server mode. It runs from the same program as OpenCode. Not verified on a real install.')
    ver = '2.2.5' if k == 'serve' else ('0.80.5' if k == 'pi' else 'Unknown')
    rows += srow('Version', ver, ghost('Check for update'), pill('', 'Can’t start' if state == 'error' else 'Not verified'))
    if k == 'serve':
        stopped = state == 'stopped'
        rows += srow('Server', 'Stopped. Orbyn starts it when a thread needs it.' if stopped else 'Running · started by Orbyn', pill('', 'Stopped') if stopped else pill('ok', 'Running'),
                     ghost('Start' if stopped else 'Stop'), pill('planned', 'Planned'))
        rows += srow('Address', '<span class="pd-ex">%s</span> · leave blank to let Orbyn start it when needed' % ADDR, pill('planned', 'Planned'))
        rows += srow('Server password', 'Optional. Kept apart from the address.', pill('planned', 'Planned'))
        rows += srow('Login', 'OpenCode’s own. Orbyn does not handle it.')
    elif state == 'signed-out':
        rows += srow('Login', 'Not signed in', '<span class="mono t2" style="font-size:11.5px">%s</span>' % e['signin'], '<span class="ghost sm">' + I_COPY + 'Copy</span>', ghost('Check again'))
    elif e['acp']:
        rows += srow('Login', 'Signed in' if k == 'kiro' else 'No login needed')
    elif k == 'muse':
        rows += srow('Login', 'Signed in')
    else:
        rows += srow('Login', 'Login unknown', pill('planned', 'Planned'))
    rows += srow('Location', '<span class="pd-ex">%s</span> · %s' % (e['path'], e['how']))
    rows += models_block(k, signed_out=(state == 'signed-out'))
    rows += CAN_DO
    if k != 'serve':
        rows += REMOVE
    return rows


# ---------------------------------------------------------------- the frames
LIST_BANNER = ('<div class="banner info" style="margin:6px 0">' + I_INFO + '<div>Orbyn lists an engine when it finds its program on this computer. A label says what Orbyn has seen work on a real install and what it has not; '
               '“Not verified” is not a promise that a feature works.</div><div class="end"></div></div>')
PLANNED_NOTE = ('Planned. None of the eight is in the app today except Pi and Muse Code, which sit under Not built yet. Pi, Muse Code and OpenCode serve are not ACP: each needs a driver of its own. '
                'The other five would start over ACP. Droid, OMP, Mistral Vibe and GLM have no program name in the code, so their paths in these frames are samples.')

frames = []
mix = (group('In use', [tr('O', 'OpenCode', '2.2.5', [pill('ok', 'Ready'), pill('beta', 'Preview')], OPEN), found_row('serve')])
       + group('More engines', [found_row('kiro'), found_row('droid'), found_row('omp')],
               'These start over ACP when Orbyn finds their program. Each was tried so far with a test agent, so launch, models and approvals are not verified.')
       + group('Found, can’t start', [error_row('vibe')])
       + group('Not found', [notfound_row('glm')])
       + group('Not built yet', [planned_row('pi'), planned_row('muse')]))
frames.append(list_frame('engine-new-list', 'Settings · Providers: eight new engines in the list (Planned)',
                         'Planned. The list as it would read once the eight are added, each in a different group so every group is drawn: OpenCode serve under In use next to OpenCode, '
                         'Kiro, Droid and OMP under More engines (Not verified: none was run on a real install), Mistral Vibe under Found, can’t start, GLM under Not found, '
                         'Pi and Muse Code under Not built yet (what the code says today). The words are the app’s own; the next frames draw every engine in each state. '
                         'The values are samples. ' + PLANNED_NOTE, LIST_BANNER + mix, height=930))

frames.append(list_frame('engine-new-list-planned', 'Settings · Providers: the eight today (Planned)',
                         'Planned. What the list can say until the drivers exist: all eight under Not built yet, each with the Planned label and no action. Pi and Muse Code are the words the app has now; '
                         'Kiro, Droid, OMP, Mistral Vibe, GLM and OpenCode serve are not in the code, so their rows are generic and would be added to the code’s Not built yet list.',
                         group('Not built yet', [planned_row(k) for k in ORDER]), height=784))

frames.append(list_frame('engine-new-list-narrow', 'Settings · Providers: eight new engines, in a narrow window (Planned)',
                         'Planned. The same list in a window of 560 px: the left bar and the category column are folded, rows keep their name, state labels and action on one line, descriptions wrap in their column and nothing is cut. '
                         'The values are samples.', mix, narrow=True, height=960))

frames.append(list_frame('engine-new-found', 'Settings · Providers: the eight, found (Planned)',
                         'Planned. Each engine as a found program: Not verified, because none was run on a real install, and no Ready label until a turn has run. The five ACP engines read “Starts over ACP”; '
                         'Pi and Muse Code say they use their own protocol; OpenCode serve reads Running with its address (a sample: T3 Code’s default server address, not something the app states). Open shows because each has a detail frame below.',
                         group('More engines', [found_row(k) for k in ORDER[:7]] + [found_row('serve')],
                               'These start when Orbyn finds their program. Each was tried so far with a test agent, so launch, models and approvals are not verified.'), height=784))

frames.append(list_frame('engine-new-signin', 'Settings · Providers: the eight, sign-in (Planned)',
                         'Planned. What the list can say about sign-in. An ACP engine has “No login needed” as its login in the app and keeps its own sign-in: it tells you when a run needs one, and Orbyn shows the command the engine names to copy, never runs it. '
                         'So Droid, OMP, Mistral Vibe and GLM carry no Signed out label. Only an engine Orbyn can ask is Signed out: Kiro (T3 reads kiro-cli whoami) and Muse Code (muse login). '
                         'Pi and OpenCode serve have no sign-in check anywhere in the code or T3, so Pi says so with a Planned label and OpenCode serve leaves sign-in to OpenCode.',
                         group('More engines', [signin_row(k) for k in ORDER]), height=784))

frames.append(list_frame('engine-new-not-found', 'Settings · Providers: the eight, not found (Planned)',
                         'Planned. Each engine whose program is missing, with the app’s Not found label. The detail card has an install page only where the app has one: of the eight, only OpenCode (so OpenCode serve) has; '
                         'the other seven have none, so their card has no link (the app’s rule for an engine with no page) and keeps Check again. The two cards are install-vendor and install-registry.',
                         group('Not found', [notfound_row(k) for k in ORDER]), height=784))

frames.append(list_frame('engine-new-error', 'Settings · Providers: the eight, can’t start (Planned)',
                         'Planned. Each engine whose program exists but does not run, with the app’s Can’t start label and the reason in one sentence (samples). Open leads to the detail with the error banner and Check again.',
                         group('Found, can’t start', [error_row(k) for k in ORDER]), height=784))

# details
SERVE_P = ('OpenCode serve is a server mode of OpenCode, not a second engine to install: it needs the OpenCode program, shares its models and sign-in, '
           'and adds a server that is Running or Stopped at an address. The address, the password and Start and Stop are Planned: the app states none of them; they are what T3 Code does with an OpenCode server, read for function only. The values are samples.')
frames.append(detail_frame('engine-new-opencode-serve', 'Settings · Providers: OpenCode serve, running (Planned)', 'Planned. ' + SERVE_P, 'OpenCode serve', engine_detail('serve')))
frames.append(detail_frame('engine-new-opencode-serve-stopped', 'Settings · Providers: OpenCode serve, stopped (Planned)',
                           'Planned. The server is not running: Start is offered and nothing else changes. Orbyn starts it when a thread needs it, which is also what an empty address means.', 'OpenCode serve', engine_detail('serve', 'stopped')))
DET = 'Planned. The detail as the app’s own rows would draw it, with the engine’s values as samples. “What it can do” is a Planned row: the code states no capability for this engine, so no capability chip is drawn.'
frames.append(detail_frame('engine-new-kiro', 'Settings · Providers: Kiro (Planned)', DET + ' Kiro is the only one of the five ACP engines with a model name in T3 (“Kiro default”); an ACP engine’s version is not probed, so it reads Unknown.', 'Kiro', engine_detail('kiro')))
frames.append(detail_frame('engine-new-kiro-signed-out', 'Settings · Providers: Kiro, signed out (Planned)',
                           'Planned. T3 reads Kiro’s sign-in with kiro-cli whoami and tells you to run kiro-cli login. The detail shows the command to copy, never runs it, offers Check again and says models need a sign-in, as the app does for a signed-out engine. In the app an ACP engine has no signed-out state today, so this needs a host adapter that asks.',
                           'Kiro', engine_detail('kiro', 'signed-out')))
frames.append(detail_frame('engine-new-droid', 'Settings · Providers: Droid (Planned)', DET + ' The program name and path are samples: the code does not name Droid’s program.', 'Droid', engine_detail('droid')))
frames.append(detail_frame('engine-new-droid-error', 'Settings · Providers: Droid, can’t start (Planned)',
                           'Planned. The app’s error banner: where Orbyn tried to run it, what failed, and Check again. The rows below stay so the person can see the path.', 'Droid', engine_detail('droid', 'error')))
frames.append(detail_frame('engine-new-omp', 'Settings · Providers: OMP (Planned)', DET + ' The program name and path are samples.', 'OMP', engine_detail('omp')))
frames.append(detail_frame('engine-new-vibe', 'Settings · Providers: Mistral Vibe (Planned)', DET + ' The program name and path are samples.', 'Mistral Vibe', engine_detail('vibe')))
frames.append(detail_frame('engine-new-glm', 'Settings · Providers: GLM (Planned)', DET + ' The program name and path are samples; the code does not say which program GLM is.', 'GLM', engine_detail('glm')))
frames.append(detail_frame('engine-new-pi', 'Settings · Providers: Pi (Planned)',
                           DET + ' Pi uses its own protocol, so it needs a driver the app does not have: the rows are what that driver would show. 0.80.5 is the version the existing Pi frame names as the least Orbyn would need. Pi’s sign-in is not stated anywhere, so Login reads Login unknown.',
                           'Pi', engine_detail('pi')))
frames.append(detail_frame('engine-new-muse', 'Settings · Providers: Muse Code (Planned)',
                           DET + ' Muse Code runs as muse serve with its own protocol, so it needs a driver the app does not have. Its login stays with Muse (muse login).', 'Muse Code', engine_detail('muse')))
frames.append(detail_frame('engine-new-muse-signed-out', 'Settings · Providers: Muse Code, signed out (Planned)',
                           'Planned. T3 tells you to sign in with muse login on the machine Muse runs on. The command is shown to copy and never run.', 'Muse Code', engine_detail('muse', 'signed-out')))

ids = [re.match(r'<section id="([^"]+)"', f).group(1) for f in frames]
assert len(ids) == len(set(ids)) == 19 and all(i.startswith('engine-new-') for i in ids)

# ---------------------------------------------------------------- insert, TOC, count
anchor = '<section id="provider-picker">'
assert src.count(anchor) == 1
at = src.index(anchor)
out = src[:at] + '\n'.join(frames) + '\n' + src[at:]

TITLE = {}
for f in frames:
    m = re.match(r'<section id="([^"]+)"><h2>(.*?)</h2>', f)
    TITLE[m.group(1)] = m.group(2)
toc_old = '<a href="#provider-list-narrow">Settings · Providers: in a narrow window</a>'
assert out.count(toc_old) == 1
links = ''.join('<a href="#%s">%s</a>' % (i, TITLE[i]) for i in ids)
out = out.replace(toc_old, toc_old + links)
m = re.search(r'(\d+) screens, each drawn', out)
n = int(m.group(1))
assert src.count('<section id=') == n and out.count('<section id=') == n + 19, (n, src.count('<section id='))
out = out.replace('%d screens, each drawn' % n, '%d screens, each drawn' % (n + 19), 1)
open(PATH, 'w', encoding='utf-8').write(out)
print('engine-new-* added: %d -> %d screens' % (n, n + 19))
