#!/usr/bin/env python3
"""Engine host gaps (Engineer): 16 new frames, 5 rebuilt and 23 edited frames, prefix enginehost-, drawn after the engine host frames of kit/fix_engineer_engine_host.py (PR #361).

Sources read (orbyn-engineering origin/main, read only): docs/engine-host-protocol.md, docs/engine-run-contract.md; Eng 3 and Products Research rulings (messages of this task).
Code decides. Planned = the engine host and what depends on it is not built (only a skeleton and a fake family exist). "Behind a setting" = approved to build behind a setting
(the API key in the keychain and in-app sign-in); the setting is off until the person turns it on.

NEW (16): enginehost-picker-states, -picker-missing, -picker-narrow (engine picker), -gaps-list, -gaps-list-narrow, -gaps-cards (Settings > Providers: SDK missing, not installed per CLI,
login expired), -thread-fallback(-narrow) (Send while a family is unavailable and a Rust driver exists: runs without the host), -thread-send-disabled(-narrow) (no driver: Send off, Restart engine host),
-maint-processes, -maint-processes-stop (Maintenance > Processes rows with Stop and Restart), -keychain-enter, -keychain-saved, -keychain-replace, -keychain-rejected.
REBUILT in place, same id (5): enginehost-keychain-list, -keychain-list-narrow, -keychain-ask, -keychain-revoke, -keychain-card-states (now the API key, Behind a setting).
EDITED through exact, counted substitutions (23): see EDITS below.
Run: python3 kit/fix_engineer_engine_host_gaps.py. Idempotent: does nothing when enginehost-picker-states is present; all-or-none; counts asserted.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
src = open(PATH, encoding='utf-8').read()
NEW_IDS = ['picker-states', 'picker-missing', 'picker-narrow', 'gaps-list', 'gaps-list-narrow', 'gaps-cards', 'thread-fallback', 'thread-fallback-narrow',
           'thread-send-disabled', 'thread-send-disabled-narrow', 'maint-processes', 'maint-processes-stop', 'keychain-enter', 'keychain-saved', 'keychain-replace', 'keychain-rejected']
if '<section id="enginehost-picker-states">' in src:
    for n in NEW_IDS:
        assert src.count('<section id="enginehost-%s">' % n) == 1, n
    print('engine host gap frames already present: nothing to do')
    sys.exit(0)
for n in NEW_IDS:
    assert '<section id="enginehost-%s"' % n not in src, n

# the helpers of the first engine host kit (sec, sub, ic, chip, ghost, btn, srow, hrow, grp, banner, settings_frame, thread_frame, notice, redline, minis ...)
old = open(os.path.join(HERE, 'fix_engineer_engine_host.py'), encoding='utf-8').read()
a = old.index('def sec(i):')
b = old.index('# ---- 1 states table')
exec(compile(old[a:b], 'fix_engineer_engine_host.py', 'exec'), globals())
HOSTCHIP = HOST  # noqa: F821 (defined by the exec above)

BEHIND = '<span class="st planned">Behind a setting</span>'
BEHIND_INLINE = '<span class="st planned" style="vertical-align:middle;margin:0 2px"><i class="sd"></i>Behind a setting</span>'
BEHIND_CHIP = '<span class="st planned" style="margin-left:10px">Behind a setting</span>'
PLANNED_CHIP = '<span class="st planned" style="margin-left:10px">Planned</span>'
PLANNED_HEAD = PLANNED_CHIP  # the ph_detail chip of the old frames


def sec_in(text, i):
    m = re.search(r'<section id="%s">.*?</section>' % re.escape(i), text, re.S)
    assert m, i
    return m


# ================================================================ NEW FRAMES
NEW = []  # (id, title, html); `frames` belongs to the helpers of the first kit (add, minis)


def addf(fid, html):
    assert html.startswith('<section id="%s">' % fid) and html.endswith('</section>') and html.count('<section') == 1, fid
    NEW.append((fid, re.search(r'<h2>(.*?)</h2>', html).group(1), html))


def minis_new(fid, title, desc, cards, cols, h):
    assert not frames
    minis(fid, title, desc, cards, cols=cols, h=h)
    return frames.pop()


# ---- engine picker
def mpc(names, on='All'):
    return ('<div class="mpc" role="tablist" aria-label="Provider">' + ''.join('<span class="mc%s" role="tab">%s</span>' % (' on' if n == on else '', n) for n in ['All'] + names) + '</div>')


def mph(name):
    return '<div class="mph">%s</div>' % name


def mpr(title, small, right='', on=False):
    return '<div class="mpr%s"><span class="mtx"><b>%s</b><small style="white-space:normal;overflow:visible;text-overflow:clip">%s</small></span>%s</div>' % (' on' if on else '', title, small, right)


def picker_frame(base, fid, title, desc, chips, body, mpl_h, app_h):
    t = sec(base)
    k = t.index('<div class="mpl top"')
    c = t.index('<div class="mpc"')
    e = t.index('</main>')
    st = t.index('<div class="stage">')
    head = t[st:c] + mpc(chips) + body_open(mpl_h) + body + '</div></div></div>' + t[e:]
    if base.endswith('narrow'):
        head = sub(head, 'height:700px', 'height:%dpx' % app_h, 1)
    else:
        head = sub(head, '<div class="app uni has-side">', '<div class="app uni has-side" style="height:%dpx">' % app_h, 1)
    return '<section id="%s"><h2>%s</h2><p>%s</p>' % (fid, title, desc) + head


def body_open(h):
    return '<div class="mpl top" style="height:%dpx">' % h


CHECK = '<svg class="ic sm" aria-hidden="true"><use href="#i-check"/></svg>'
PICK_NOTE = 'Planned. '

P1 = (mph('Claude Code') + mpr('Opus 5.5', 'Ready · engine host running', CHECK, on=True) +
      mph('Codex') + mpr('Starting the engine host', 'Its models appear when it is ready. It has 10 seconds; the first start after an update has 30.', chip('info', 'Starting', True)) +
      mph('Cursor') + mpr('Restarting the engine host', 'Restart 3 of 5 · next try in 4 s. Your work in the project is kept.', chip('info', 'Restarting', True)) +
      mph('OpenCode') + mpr('Can’t start', 'The engine host stopped 5 times in 5 minutes. Last error: the engine host closed its output.', ghost('Try again')) +
      mph('Pi') + mpr('Version mismatch', 'The engine host does not match this app version.', ghost('Update Orbyn')))
addf('enginehost-picker-states', picker_frame(
    'provider-picker', 'enginehost-picker-states', 'Engine picker: the engine host states (Planned)',
    'Planned. The engine picker (the model picker) when engines run through an engine host. An engine whose host is not ready shows one state row in place of its models, in the same slot and words as Signed out for Grok: '
    'Starting (10 s, 30 s the first time after an update), Restarting with the try and the next try, Can’t start with the last error and Try again (only after five restarts in five minutes), Version mismatch with Update Orbyn. '
    'A running host shows the models as today with Ready. The rows are not models, so nothing in them can be picked; Try again and Update Orbyn are the only live parts. Drawn on an idle thread: the pickers are disabled while a turn runs. '
    'Sources: engine host protocol (Handshake and version, Crash and recovery); Eng 3 for Update Orbyn.',
    ['Claude Code', 'Codex', 'Cursor', 'OpenCode', 'Pi'], P1, 410, 900))

P2 = (mph('Claude Code · Work') + mpr('SDK missing in this build', 'This build does not include the Claude SDK. Claude Code runs through its claude program.', chip('', 'SDK missing')) +
      mph('Claude Code · Personal') + mpr('Sign in again', 'Your sign-in expired. Sign in with claude.', ghost('Sign in again')) +
      mph('Cursor') + mpr('Not installed', 'cursor isn’t installed on this computer.', chip('', 'Not found')) +
      mph('OpenCode') + mpr('Not installed', 'opencode isn’t installed on this computer.', chip('', 'Not found')) +
      mph('Muse Code') + mpr('Not installed', 'muse isn’t installed on this computer.', chip('', 'Not found')) +
      mph('Claude Code · Team') + mpr('Not installed', 'claude isn’t installed on this computer.', chip('', 'Not found')))
addf('enginehost-picker-missing', picker_frame(
    'provider-picker', 'enginehost-picker-missing', 'Engine picker: SDK missing, not installed, sign in again (Planned)',
    'Planned. The other reasons an engine has no models in the picker. SDK missing in this build: the build does not carry the engine’s SDK; the engine still runs through its own program where the app has a driver for it. '
    'Not installed, once for each program the person installs themselves (claude, opencode, muse, cursor): the app’s own Not found chip, and the program named in the sentence. '
    'Sign in again: the host reported an error of kind auth; the row says so and names the engine’s own sign-in command (a sample: Planned until the command is confirmed). '
    'No row says Ready and none offers a model, so nothing is picked by mistake.',
    ['Claude Code', 'Cursor', 'OpenCode', 'Muse Code'], P2, 470, 900))

P3 = (mph('Cursor') + mpr('Restarting the engine host', 'Restart 3 of 5 · next try in 4 s.', chip('info', 'Restarting', True)) +
      mph('OpenCode') + mpr('Can’t start', 'The engine host stopped 5 times in 5 minutes.', ghost('Try again')) +
      mph('Pi') + mpr('Version mismatch', 'The engine host does not match this app version.', ghost('Update Orbyn')) +
      mph('Claude Code · Work') + mpr('SDK missing in this build', 'Runs through its claude program.', chip('', 'SDK missing')) +
      mph('Muse Code') + mpr('Not installed', 'muse isn’t installed on this computer.', chip('', 'Not found')) +
      mph('Claude Code · Personal') + mpr('Sign in again', 'Your sign-in expired. Sign in with claude.', ghost('Sign in again')))
addf('enginehost-picker-narrow', picker_frame(
    'provider-picker-narrow', 'enginehost-picker-narrow', 'Engine picker: the engine host states in a narrow window (Planned)',
    'Planned. The same state rows in the 320 px picker of a 640 px window: the sentence wraps under the title and the action stays on the row; one row of each kind is drawn.',
    ['Cursor', 'OpenCode', 'Pi', 'Claude Code'], P3, 500, 940))


# ---- Settings > Providers: the gaps
def gaps_inner():
    rows = [
        ('C', 'Claude Code · Work', 'SDK missing in this build. Runs through its claude program.', chip('', 'SDK missing'), ghost('Open')),
        ('Cu', 'Cursor', 'The Cursor SDK is not included in this build. Cursor can’t run here.', chip('err', 'Unavailable'), ''),
        ('C', 'Claude Code · Personal', 'Your sign-in expired. Sign in with claude.', chip('err', 'Expired'), ghost('Sign in again')),
        ('C', 'Claude Code · Team', 'claude isn’t installed on this computer.', chip('', 'Not found'), ghost('Check again')),
        ('Cu', 'Cursor (own program)', 'cursor isn’t installed on this computer.', chip('', 'Not found'), ghost('Check again')),
        ('O', 'OpenCode', 'opencode isn’t installed on this computer.', chip('', 'Not found'), ghost('Check again')),
        ('M', 'Muse Code', 'muse isn’t installed on this computer.', chip('', 'Not found'), ghost('Check again')),
    ]
    return (ph_list() + pad(
        grp('Needs attention ' + PLANNED_INLINE) + '<div class="pa-cap" style="padding:0 0 6px">Engines that can’t run yet, and why. Each row says one thing and offers the one action that can change it.</div>' +
        '<div class="tbl">' + ''.join(hrow(l, n, s, c, a) for l, n, s, c, a in rows) + '</div>' +
        '<div class="pa-cap" style="padding-top:10px">' + PLANNED + ' SDK missing, Unavailable and Expired are not shown today. Not found and Check again are built.</div>'))


GAPS_DESC = ('Planned. The Providers list for the states the first engine host frames did not draw. '
             'SDK missing in this build: the build does not carry that engine’s SDK. Where the app has a Rust driver for the engine it keeps running through its own program (Claude Code here); where it has none the row is Unavailable and Send is off '
             '(see enginehost-thread-send-disabled). Expired: the host reported kind auth; the action is Sign in again and the line names the engine’s own sign-in command (a sample until confirmed). '
             'Not found, once for each program the person installs themselves: the app’s own chip, and the program is named in the sentence.')
addf('enginehost-gaps-list', settings_frame('provider-list', 'enginehost-gaps-list', 'Settings · Providers: SDK missing, not installed, sign in again (Planned)', GAPS_DESC, gaps_inner(), height=900))
addf('enginehost-gaps-list-narrow', settings_frame('provider-list-narrow', 'enginehost-gaps-list-narrow', 'Settings · Providers: SDK missing, not installed, sign in again in a narrow window (Planned)',
                                                  'Planned. The same rows in a 560 px window: the sentence wraps, the chip and the action stay on the row.', gaps_inner(), height=780))

GC = [
    ('SDK missing, with a Rust driver', srow('Claude Code', 'SDK missing in this build', chip('', 'SDK missing')) + srow('What runs', 'Claude Code runs through its claude program. Each run says “Running without the engine host”.')),
    ('SDK missing, no other way to run', srow('Cursor', 'The Cursor SDK is not included in this build.', chip('err', 'Unavailable')) + srow('Send', 'Off for Cursor threads. Cursor can’t run here.')),
    ('claude not installed', srow('Claude Code', 'claude isn’t installed on this computer.', chip('', 'Not found')) + '<div style="padding:8px 0">' + ghost('Check again') + '</div>'),
    ('cursor not installed', srow('Cursor', 'cursor isn’t installed on this computer.', chip('', 'Not found')) + '<div style="padding:8px 0">' + ghost('Check again') + '</div>'),
    ('opencode not installed', srow('OpenCode', 'opencode isn’t installed on this computer.', chip('', 'Not found')) + '<div style="padding:8px 0">' + ghost('Check again') + '</div>'),
    ('muse not installed', srow('Muse Code', 'muse isn’t installed on this computer.', chip('', 'Not found')) + '<div style="padding:8px 0">' + ghost('Check again') + '</div>'),
    ('Login expired (kind auth)', srow('Login', 'Your sign-in expired. Sign in with claude.', chip('err', 'Expired')) + '<div style="padding:8px 0">' + btn('Sign in again') + '</div>'),
    ('Login expired, the run', notice('Run failed', 'Sign in again. Your Claude Code sign-in expired.', '', quiet('Sign in again')) ),
]
_gc = minis_new('enginehost-gaps-cards', 'Settings · Providers: the detail card for each gap (Planned)',
      'Planned. The row of a provider detail page for each state the list shows: SDK missing (with and without a Rust driver), not installed for each of the four programs, and login expired, once on the Login row and once as the failed-run notice that offers Sign in again. '
      'Each card says one thing. Not found offers Check again (built); the install page stays where the app already keeps it. “Sign in with claude” is the engine’s own command, a sample until it is confirmed.',
      GC, 2, 210)
NEW.append(_gc)

# ---- thread: Send while a family is unavailable
def thread_you2():
    return '<div class="you">Now run the redirect tests.</div>'


UNAV_C = 'Claude Code can’t start: its engine host stopped 5 times in 5 minutes. Last error: the engine host closed its output.'
UNAV_K = 'Cursor can’t send: its engine host is unavailable and Cursor has no other way to run here. Last error: the engine host closed its output.'
SEND_OFF_OLD = '<span class="send" role="button" aria-label="Send message">'
SEND_OFF = '<span class="send" role="button" aria-disabled="true" aria-label="Send message" style="opacity:.35">'
STEPS_OK = '<div class="steps">' + step('term', 'Ran <span class="t2">npm test</span>') + '</div><div class="say">The redirect tests pass.</div>'
FALL = status_line(ic('info', 'ic sm') + 'Running without the engine host ' + PLANNED)


NAV_FAILED = '<div class="nav sub on"><span class="nm">Fix login redirect</span><span class="n" style="color:var(--red)">failed</span></div>'
NAV_NOW = '<div class="nav sub on"><span class="nm">Fix login redirect</span><span class="n">now</span></div>'


def unfail(t, narrow):
    if narrow:
        assert NAV_FAILED not in t
        return t
    return sub(t, NAV_FAILED, NAV_NOW, 1)


def fallback(narrow):
    fid = 'enginehost-thread-fallback' + ('-narrow' if narrow else '')
    desc = ('Planned. The family is unavailable (five restarts in five minutes) and Claude has a Rust driver, so Send still works: the run falls back to that driver and says so in one small line under the message, “Running without the engine host”. '
            'Nothing is asked of the person. The red line above the composer stays, with Try again, until the host is back; a run that started this way is not moved to the host half way.')
    if narrow:
        desc = 'Planned. The same fallback in an 800 px window: the red line wraps to three lines and keeps Try again at its right.'
    t = thread_frame(narrow, fid, 'Thread: sending while the engine host is unavailable, with a Rust driver%s (Planned)' % (' in a narrow window' if narrow else ''), desc,
                     thread_you2() + FALL + STEPS_OK, redline(UNAV_C, ghost('Try again')), failed_two=False, height=(900 if narrow else None))
    return unfail(t, narrow)


def nodriver(narrow):
    fid = 'enginehost-thread-send-disabled' + ('-narrow' if narrow else '')
    desc = ('Planned. The family is unavailable and the engine has no Rust driver, so there is nothing to fall back to: Send is off and the red line above the composer says why. '
            'It carries Restart engine host, which starts the host by hand (the same effect as Try again on the Providers row; see the open question on the two names). The message the person typed stays in the box.')
    if narrow:
        desc = 'Planned. The same state in an 800 px window: the reason wraps to four lines and Restart engine host stays at its right; Send is dimmed and not pressable.'
    t = thread_frame(narrow, fid, 'Thread: sending while the engine host is unavailable, no driver%s (Planned)' % (' in a narrow window' if narrow else ''), desc,
                     thread_you2() + status_line(ic('alert', 'ic sm', 'color:var(--red)') + 'Cursor’s engine host is unavailable. ' + PLANNED),
                     redline(UNAV_K, ghost('Restart engine host')), failed_two=False, height=(900 if narrow else None))
    t = sub(t, SEND_OFF_OLD, SEND_OFF, 1)
    t = sub(t, 'Opus 5.5<svg', 'Auto<svg', 1)
    return unfail(t, narrow)


_fb = [(fallback(False)), (fallback(True)), nodriver(False), nodriver(True)]
for html, fid in zip(_fb, ['enginehost-thread-fallback', 'enginehost-thread-fallback-narrow', 'enginehost-thread-send-disabled', 'enginehost-thread-send-disabled-narrow']):
    addf(fid, html)

# ---- Maintenance > Processes
def proc_row(name, small, acts):
    return srow(name, small, '<span style="display:flex;gap:16px">' + acts + '</span>')


RESTART_A = '<span>Restart</span>'
STOP_A = '<span style="color:var(--red)">Stop</span>'
PROC = (grp('Processes') +
        proc_row('Claude Code engine host', 'Running 3 h 4 min · ' + mono('orbyn-engine-host 0.1.0'), RESTART_A + STOP_A) +
        proc_row('Cursor engine host', 'Running 1 h 12 min · shared by every Cursor thread', RESTART_A + STOP_A) +
        proc_row('Codex engine host', 'Restarting · try 3 of 5 · next try in 4 s', STOP_A) +
        proc_row('OpenCode engine host', 'Can’t start · stopped 5 times in 5 minutes', RESTART_A) +
        '<div class="srow"><div class="lab2"><b>Codex</b><small>Running 1 h 12 min</small></div><span style="color:var(--red)">Stop</span></div>'
        '<div class="srow"><div class="lab2"><b>localhost:5173</b><small>Running 38 min</small></div><span style="color:var(--red)">Stop</span></div>')
PROC_INNER = (ph_list('Maintenance') + pad('<div class="scope">' + ic('info') + 'Applies to this computer</div>' + PROC +
                                           '<div class="pa-cap" style="padding-top:10px">' + PLANNED + ' Engine hosts are not listed here today. The last two rows are built.</div>'))
addf('enginehost-maint-processes', settings_frame(
    's-x-maint-diagnostics', 'enginehost-maint-processes', 'Settings · Maintenance: engine hosts under Processes (Planned)',
    'Planned. Each engine host that is running, restarting or stuck is a row under Processes, above the ordinary processes, with the same running time line and the same red Stop. '
    'Restart is new and plain: it stops the host and starts it again (running: both; restarting: only Stop, the restart is already on its way; can’t start: only Restart, which is Try again by another name). '
    'A host that is stopped because it was idle or never started is not listed: it is not a process. Stop asks first (enginehost-maint-processes-stop).',
    PROC_INNER, height=900))
addf('enginehost-maint-processes-stop', settings_frame(
    's-x-maint-diagnostics', 'enginehost-maint-processes-stop', 'Settings · Maintenance: stop an engine host (Planned)',
    'Planned. Stop on a host asks first, like Stop on any process, and says what it costs: the threads running on it fail with the host’s own sentence and can be sent again, and the host starts again with the next thread. '
    'Cancel has focus.',
    PROC_INNER, height=900,
    scrim=dlg('Stop the Claude Code engine host?', 'It stops now. The 2 threads running on it end with “The engine host stopped. Your work in the project is kept; send your message again.” It starts again with the next message.',
              '<span class="ghost" style="outline:2px solid var(--t1);outline-offset:2px">Cancel</span><span class="danger" role="button">Stop</span>', 460)))


# ---- keychain: the API key, behind a setting
def kfield(label, value_html, hint, err=False):
    return ('<div class="fld%s"><label>%s</label><div class="inp">%s</div><small class="%s">%s</small></div>' % (' error' if err else '', label, value_html, 'err' if err else 'hint', hint))


MASK = '<span class="v mono">••••••••••••••••••••</span>'
EMPTY = '<span class="fph">Paste the key</span>'


def kdlg(h, p, body, acts, width=440):
    return '<div class="scrim"><div class="dlg" style="width:%dpx"><h4>%s</h4><p>%s</p>%s<div class="acts">%s</div></div></div>' % (width, h, p, body, acts)


def kdetail(fid, title, desc, rows, scrim=None):
    return settings_frame('provider-cursor', fid, title, desc, ph_detail('Cursor · Personal', BEHIND_CHIP) + pad(rows), scrim=scrim)


KEYROW_ON = srow('API key', 'Saved in your keychain', chip('ok', 'Saved') + ghost('Replace…') + ghost('Remove…'))
LOGIN = srow('Login', 'Signed in as sam@example.com')
CAP = '<div class="pa-cap" style="padding-top:10px">' + BEHIND + ' Built behind a setting, off until you turn it on. Today Orbyn never stores a key.</div>'

ASK = kdlg('Let Orbyn keep Cursor’s API key in your keychain?',
           'Orbyn would keep the key in the system keychain only: never in a file, never shown again and never written to a log. It goes only to Cursor. '
           'If you don’t, Orbyn stores nothing and Cursor uses its own sign-in. You can remove the key at any time.',
           '', ghost('Not now', sm=False) + ghost('Don’t store', sm=False) + btn('Continue'), 440)
KEY_ASK = kdetail('enginehost-keychain-ask', 'Settings · Providers: let Orbyn keep an API key, the question (Behind a setting)',
                  'Behind a setting. The first step of the opt-in, once per engine, Cursor first: the question says where the key would live (the system keychain) and where it never goes (a file, the screen after saving, a log, any service but Cursor’s). '
                  'Three answers: Continue (goes to enter the key), Don’t store (a decision, kept; the row says Not saved) and Not now (no decision, asked again next time). Closing the dialog is Not now. Nothing is stored by this step. '
                  'Wording is plain and proposed; the rule, the keychain only and never shown, is Eng 3’s.',
                  LOGIN + srow('API key', 'Not asked yet. Orbyn stores nothing until you choose.', chip('', 'Not asked') + ghost('Choose…')) + CAP,
                  scrim=ASK)

ENTER = kdlg('Cursor API key', 'Paste the key. Orbyn saves it in your keychain and does not show it again.',
             kfield('API key', MASK, 'Hidden while you type. Never written to a file or a log.'),
             ghost('Cancel', sm=False) + btn('Save key'), 440)
KEY_ENTER = kdetail('enginehost-keychain-enter', 'Settings · Providers: enter the API key (Behind a setting)',
                    'Behind a setting. The second step, after Continue: one hidden field and two buttons. The key is masked as it is typed and pasted; Save key saves it to the keychain and closes the dialog. '
                    'There is no Show button and no copy: after saving, the key is not shown anywhere again. An empty field leaves Save key dimmed.',
                    LOGIN + srow('API key', 'Allowed. Waiting for the key.', chip('info', 'Allowed')) + CAP, scrim=ENTER)

KEY_SAVED = kdetail('enginehost-keychain-saved', 'Settings · Providers: the API key is saved (Behind a setting)',
                    'Behind a setting. After saving, the row says only “Saved in your keychain”. It does not show the key, a part of it, its last four characters or when it was last used. Two quiet actions: Replace… and Remove…. '
                    'The engine uses the key for its own requests; the key reaches no other service.',
                    LOGIN + KEYROW_ON + CAP)

REPL = kdlg('Replace Cursor’s API key', 'Paste the new key. The saved key stays until the new one is saved; then Orbyn keeps only the new one.',
            kfield('New API key', MASK, 'Hidden while you type. Never written to a file or a log.'),
            ghost('Cancel', sm=False) + btn('Save key'), 440)
KEY_REPL = kdetail('enginehost-keychain-replace', 'Settings · Providers: replace the API key (Behind a setting)',
                   'Behind a setting. Replace… opens the same field as the first entry, with its own sentence. The old key is not shown in the field. Cancel keeps the saved key; saving swaps it.',
                   LOGIN + KEYROW_ON + CAP, scrim=REPL)

REMOVE = dlg('Remove Cursor’s API key from the keychain?', 'Orbyn deletes the key it saved. Cursor uses its own sign-in again, or asks you to sign in. Threads already running keep going.',
             ghost('Cancel', sm=False) + '<span class="danger" role="button">Remove key</span>', 440)
KEY_REMOVE = kdetail('enginehost-keychain-revoke', 'Settings · Providers: remove the API key (Behind a setting)',
                     'Behind a setting. Remove… asks first and uses the red button, like Sign out. Removing deletes only what Orbyn saved; Cursor’s own sign-in is not touched. '
                     'What happens to a thread that is already running is not decided: this wording is proposed.',
                     LOGIN + KEYROW_ON + CAP, scrim=REMOVE)

KEY_REJ = kdetail('enginehost-keychain-rejected', 'Settings · Providers: Cursor rejected the saved key (Behind a setting)',
                  'Behind a setting. The engine reported an auth error while using the saved key, so the key is no good. The banner says what happened and what to do, in two actions: Replace… and Remove…. '
                  'The key itself is never shown. A run that hits this shows the failed-run notice with Sign in again (enginehost-gaps-cards); the row here is the state that stays.',
                  banner('err', 'alert', 'Cursor didn’t accept the saved key. Replace it or remove it.') +
                  LOGIN + srow('API key', 'Saved in your keychain. Cursor rejected it.', chip('err', 'Rejected') + ghost('Replace…') + ghost('Remove…')) + CAP)

for h in (KEY_ENTER, KEY_SAVED, KEY_REPL, KEY_REJ):
    addf(re.match(r'<section id="([^"]+)"', h).group(1), h)

# rebuilt in place (same ids): the list, its narrow twin and the card states
CRED_NEW = [
    ('Cu', 'Cursor', 'Saved in your keychain. It goes only to Cursor.', chip('ok', 'Saved'), ghost('Replace…')),
    ('X', 'Codex', 'Not saved. Orbyn stores nothing; Codex keeps its own sign-in.', chip('', 'Declined'), ghost('Use keychain…')),
    ('A', 'Antigravity', 'Not asked yet. Orbyn stores nothing until you choose.', chip('', 'Not asked'), ghost('Choose…')),
]


def cred_group_new():
    return (grp('API key storage ' + BEHIND_INLINE) + '<div class="pa-cap" style="padding:0 0 6px">Your choice, one engine at a time, Cursor first. Orbyn only ever uses the system keychain: never a file, never shown again, never in a log, and nothing leaves it except to the engine’s own service.</div>' +
            '<div class="tbl">' + ''.join(hrow(l, n, s, c, a) for l, n, s, c, a in CRED_NEW) + '</div>')


def cred_inner_new():
    return ph_list() + pad(
        banner('info', 'info', 'Orbyn lists an engine when it finds its program on this computer. A label says what Orbyn has seen work on a real install and what it has not; “Not verified” is not a promise that a feature works.') +
        grp('In use') + '<div class="tbl">' + hrow('C', 'Claude Code · Personal', '2.1.318', chip('ok', 'Ready'), ghost('Open')) + hrow('X', 'Codex', '0.166.0', chip('ok', 'Ready'), ghost('Open')) + '</div>' + cred_group_new())


REBUILT = {}
REBUILT['enginehost-keychain-list'] = settings_frame(
    'provider-list', 'enginehost-keychain-list', 'Settings · Providers: API key storage per engine (Behind a setting)',
    'Behind a setting: approved to build behind a setting that is off until the person turns it on. The rule “Orbyn never reads, stores or forwards tokens” changes only for an API key the person chooses to give, one engine at a time, Cursor first, '
    'with the system keychain as the only store. One row each, in three states (Saved, Declined, Not asked). Nothing is stored until you choose, and declining keeps today’s behaviour, where the engine keeps its own sign-in. '
    'The group sits at the end of the Providers page, after the engine host group. Locked, denied and rejected are drawn in the card frame.',
    cred_inner_new())
REBUILT['enginehost-keychain-list-narrow'] = settings_frame(
    'provider-list-narrow', 'enginehost-keychain-list-narrow', 'Settings · Providers: API key storage in a narrow window (Behind a setting)',
    'Behind a setting. The same group in a 560 px window: the line under each engine wraps, the chip and the button stay on the row.', cred_inner_new(), height=840)
REBUILT['enginehost-keychain-ask'] = KEY_ASK  # same id as the new question frame below: built once
REBUILT['enginehost-keychain-revoke'] = KEY_REMOVE

KC_NEW = [
    ('Not asked', srow('API key', 'Orbyn stores nothing until you choose.', chip('', 'Not asked')) + '<div style="padding:8px 0">' + ghost('Choose…') + '</div>'),
    ('Saving', srow('API key', 'Saving it in your keychain…', chip('info', 'Saving', True))),
    ('Saved', srow('API key', 'Saved in your keychain', chip('ok', 'Saved')) + '<div style="display:flex;gap:8px;padding:8px 0">' + ghost('Replace…') + ghost('Remove…') + '</div>'),
    ('Declined', srow('API key', 'Orbyn stores nothing; Cursor keeps its own sign-in.', chip('', 'Declined')) + '<div style="padding:8px 0">' + ghost('Use keychain…') + '</div>'),
    ('Removing', srow('API key', 'Removing it from the keychain…', chip('info', 'Removing', True))),
    ('Keychain locked', banner('err', 'lock', 'The keychain is locked. Unlock it, then try again.', ghost('Try again')) + srow('API key', 'Not saved. Orbyn stores nothing.', chip('err', 'Locked'))),
    ('Keychain denied', banner('err', 'lock', 'The system didn’t let Orbyn use the keychain. Allow it in the system’s keychain settings, then try again.', ghost('Try again')) + srow('API key', 'Not saved. Orbyn stores nothing.', chip('err', 'Denied'))),
    ('Key rejected by Cursor', banner('err', 'alert', 'Cursor didn’t accept the saved key. Replace it or remove it.') + srow('API key', 'Saved in your keychain. Cursor rejected it.', chip('err', 'Rejected'))),
    ('Removing failed', banner('err', 'lock', 'Orbyn couldn’t remove the key from the keychain. Try again.', ghost('Try again')) + srow('API key', 'Still saved in your keychain', chip('ok', 'Saved'))),
]
_kc = minis_new('enginehost-keychain-card-states', 'Settings · Providers: the API key row, every state (Behind a setting)',
      'Behind a setting. The row on a provider detail page in each state: Not asked, Saving, Saved, Declined, Removing, and the four ways it can fail: the keychain is locked, the system denied access, Cursor rejected the saved key, and the removal failed. '
      'Saved never shows any part of the key. A locked keychain asks the person to unlock it; a denied one says where to allow it; neither falls back to a file: Orbyn stores nothing. Banners are red because the choice could not be carried out. Try again repeats the same request.',
      KC_NEW, 3, 210)
MINI_PILL = '<span class="st planned" style="margin-left:auto">Planned</span>'
assert _kc[2].count(MINI_PILL) == 9
REBUILT['enginehost-keychain-card-states'] = _kc[2].replace(MINI_PILL, MINI_PILL.replace('Planned', 'Behind a setting'))

# ================================================================ EDITS to existing frames
out = src
title_changes = {}  # id -> (old h2, new h2): the TOC link text follows


def edit(fid, pairs, regex=()):
    """Apply exact, counted substitutions inside one section only."""
    global out
    m = sec_in(out, fid)
    t = m.group(0)
    for o, n, c in pairs:
        if t.count(o) != c:
            sys.exit('%s: expected %d of %r, found %d' % (fid, c, o[:100], t.count(o)))
        t = t.replace(o, n)
    for pat, n in regex:
        t, k = re.subn(pat, n, t, flags=re.S)
        if k != 1:
            sys.exit('%s: regex %r matched %d times' % (fid, pat[:80], k))
    h_old = re.search(r'<h2>(.*?)</h2>', m.group(0)).group(1)
    h_new = re.search(r'<h2>(.*?)</h2>', t).group(1)
    if h_old != h_new:
        title_changes[fid] = (h_old, h_new)
    out = out[:m.start()] + t + out[m.end():]


def strrow(k, d):
    return '<div class="tr" style="grid-template-columns:200px minmax(0,1fr);align-items:start;padding:8px 4px"><span>' + hchip(k) + '</span><span>' + d + '</span></div>'


# ---- engine host states table
E_STATES = [
    ('notused', 'This engine runs through its own program on this computer, so no host is needed here.',
     'The engine keeps working through its own program. The row says why: the Claude SDK path is off, or this build has no engine host for this platform (an Intel Mac, or a Windows or Linux build with no host).'),
    ('mismatch', 'The host speaks a different protocol number than this app. Orbyn refuses it and runs nothing on it. The app and the host ship together.',
     'The host speaks a different protocol number than this app. Orbyn refuses it and runs nothing on it. The app and the host ship together, so the action is Update Orbyn (a development build says Rebuild the engine host). Nothing is retried.'),
    ('crashed', 'The host exited. Every thread running on it failed with a message, and Orbyn is about to restart it.',
     'The host exited. Every thread running on it failed with a message, and Orbyn is about to restart it. The exit code or signal is in the details, never in the sentence.'),
    ('cantstart', 'It would not start, or stopped five times in five minutes. Orbyn stopped trying and keeps the last error. Try again starts it by hand.',
     'It would not start, or stopped five times in five minutes (a failed start and a missed hello both count). Orbyn stopped trying and keeps the last error. Try again starts it by hand.'),
]
edit('enginehost-states', [(strrow(k, o), strrow(k, n), 1) for k, o, n in E_STATES])

# ---- card states: reasons, the Update Orbyn action, three variants
edit('enginehost-card-states', [
    (srow('Engine host', 'Claude Code runs through its own program here.', hchip('notused')),
     srow('Engine host', 'Not used. Claude Code keeps running through its own program.', hchip('notused')) + srow('Reason', 'The Claude SDK path is off.'), 1),
    (srow('Engine host', 'The engine host does not match this app version.', hchip('mismatch')) + srow('Protocol', 'Host 2 · app 1'),
     srow('Engine host', 'The engine host does not match this app version.', hchip('mismatch')) + srow('Protocol', 'Host 2 · app 1') + srow('Action', 'The host ships inside the app.', ghost('Update Orbyn')), 1),
    ('Not used is the state with the Claude Agent SDK path off, and on Intel Macs, which keep the Rust drivers. ',
     'Not used says why: the Claude SDK path is off, or this build has no engine host for this platform (Intel Macs, Windows and Linux builds); the engine keeps working through its Rust driver. ', 1),
    ('Wording the protocol gives: “The engine host does not match this app version”; the rest is plain wording for Eng 1 to confirm.',
     'Wording the protocol gives: “The engine host does not match this app version”; Update Orbyn is Eng 3’s. The last three cards are variants: Not used on a platform without a host, a mismatch in a development build (Rebuild the engine host, no retry) '
     'and a crash with its details open (the exit code or signal appears only there).', 1),
    ('Planned. The Engine host group of a provider detail page in each of its nine states, side by side.', 'Planned. The Engine host group of a provider detail page in each of its nine states, side by side, then three variants.', 1),
])
_extra = ''.join(mini(l, c, 230) for l, c in [
    ('Not used, no host for this platform', srow('Engine host', 'Not used. Codex keeps running through its Rust driver.', hchip('notused')) + srow('Reason', 'This build has no engine host for this platform.')),
    ('Version mismatch, development build', srow('Engine host', 'The engine host does not match this app version.', hchip('mismatch')) + srow('Action', 'This is a development build.', ghost('Rebuild the engine host'))),
    ('Crashed, details open', srow('Engine host', 'Stopped at 09:41. Restarting next.', hchip('crashed')) + srow('Details', 'Exited with code 3 (or: stopped by signal SIGKILL)')),
])
_m = sec_in(out, 'enginehost-card-states')
_t = _m.group(0)
assert _t.endswith('</div></div></section>')
out = out[:_m.start()] + _t[:-len('</div></div></section>')] + _extra + '</div></div></section>' + out[_m.end():]

# ---- list: Update Orbyn on the mismatch row
PI_OLD = hrow('Pi', 'Pi', 'The engine host does not match this app version. Host protocol 2, app protocol 1.', hchip('mismatch'), '')
PI_NEW = hrow('Pi', 'Pi', 'The engine host does not match this app version. Host protocol 2, app protocol 1.', hchip('mismatch'), ghost('Update Orbyn'))
edit('enginehost-list', [(PI_OLD, PI_NEW, 1),
                         ('Try again is the only action: the protocol restarts crashed hosts by itself and stops idle ones, and only a family marked unavailable waits for the person.',
                          'Try again and Update Orbyn are the only actions: the protocol restarts crashed hosts by itself and stops idle ones, only a family marked unavailable waits for the person, and only a version mismatch needs a new install.', 1)])
edit('enginehost-list-narrow', [(PI_OLD, PI_NEW, 1), ('height:1010px', 'height:1040px', 1)])

# ---- version mismatch detail
MM_TXT = 'The engine host does not match this app version. The host speaks protocol 2; this app speaks protocol 1.'
edit('enginehost-detail-mismatch', [
    (banner('err', 'alert', MM_TXT), banner('err', 'alert', MM_TXT, ghost('Update Orbyn')), 1),
    ('There is no downgrade: the app and the host ship together, so the way out is a matching install. The page shows no button for that because the protocol names none; see the open question in the pull request.',
     'There is no downgrade and no retry: the app and the host ship together, so the way out is Update Orbyn. In a development build the button reads Rebuild the engine host.', 1)])

# ---- exit code or signal only in the details
edit('enginehost-detail-restarting', [
    ('<div class="t3" style="font-size:12px;padding-bottom:2px">Kind: host</div>', '<div class="t3" style="font-size:12px;padding-bottom:2px">Kind: host · exited with code 3</div>', 1),
    ('(up to 8 causes; the stack is never shown here, only in Maintenance diagnostics).',
     '(up to 8 causes; the stack is never shown here, only in Maintenance diagnostics). The exit code (“exited with code 3”) or signal (“stopped by signal SIGKILL”) is in these details only, never in the sentence.', 1)])
edit('enginehost-maint-problems', [
    ('Kind: host · restart 3 of 5 · 2 threads failed', 'Kind: host · exited with code 3 · restart 3 of 5 · 2 threads failed', 1),
    ('Whether engine hosts also appear under Processes with a Stop is an open question; they are left out here.',
     'Engine hosts also appear under Processes (enginehost-maint-processes). The exit code or signal is in these details only.', 1)])
edit('enginehost-thread-unavailable', [
    ('What Send does while the family is unavailable is an open question for Eng 2.',
     'What Send does meanwhile: with a Rust driver the run falls back (enginehost-thread-fallback); without one Send is off and the line offers Restart engine host (enginehost-thread-send-disabled).', 1)])

# ---- error wording from Eng 3
def krow(k, s, a, w):
    return ('<div class="tr" style="grid-template-columns:120px minmax(0,1.2fr) minmax(0,1fr) 190px;align-items:start;padding:8px 4px;gap:14px"><span>' + mono(k) + '</span><span>' + s +
            '</span><span class="t3" style="font-size:12px">' + a + '</span><span class="t3" style="font-size:12px">' + w + '</span></div>')


EQ = [
    (('auth', 'Sign in again.', 'A Sign in button for that engine opens its Login row.', 'protocol (“Sign in again”)'),
     ('auth', 'Sign in again. The engine’s own sign-in hint follows, such as “Sign in with claude”.', 'A Sign in again button opens that engine’s Login row.', 'protocol (“Sign in again”), Eng 3')),
    (('network', 'The connection to the engine’s service dropped.', 'Retry. If the host sent a retry time it is shown.', 'proposed'),
     ('network', 'Can’t reach {engine}’s service. Check your connection, then send again.', 'Retry. If the host sent a retry time it is shown.', 'Eng 3')),
    (('invalid_request', 'The engine refused that request.', 'The engine’s own message is in Show details.', 'proposed'),
     ('invalid_request', '{engine} refused this request: {the engine’s message}', 'The message is the engine’s own, verbatim after redaction.', 'Eng 3')),
    (('unsupported', 'This engine can’t do that here.', 'Example: a writing Crew worker on a pooled Cursor host is refused.', 'proposed'),
     ('unsupported', '{engine} can’t do that here.', 'Example: a writing Crew worker on a pooled Cursor host is refused.', 'Eng 3')),
    (('engine', 'The engine reported an error.', 'Its message follows.', 'proposed'),
     ('engine', '{engine} reported an error: {the message}', 'The message is verbatim after redaction.', 'Eng 3')),
]
edit('enginehost-error-kinds', [(krow(*o), krow(*n), 1) for o, n in EQ] + [
    ('Only “Sign in again”, “Limit reached”, the host sentence and the lost-conversation sentence are given by the protocol or the app; the others are proposed wording for Eng 1 and Eng 3 to confirm.',
     'Every sentence is given by the protocol, the app or Eng 3. {engine} is the engine’s name, such as Claude Code.', 1)])
NET_OLD = 'The connection to Claude Code’s service dropped.'
NET_NEW = 'Can’t reach Claude Code’s service. Check your connection, then send again.'
edit('enginehost-error-details', [(NET_OLD, NET_NEW, 3)])
edit('enginehost-error-details-narrow', [(NET_OLD, NET_NEW, 3)])
edit('enginehost-error-deep', [(NET_OLD, NET_NEW, 2)])

# ---- in-app sign-in: Behind a setting; the storage row is the API key
SI_COMMON = [('Sign-in storage', 'API key', None)]
for fid in ('enginehost-signin-cursor', 'enginehost-signin-codex', 'enginehost-signin-antigravity', 'enginehost-signin-states'):
    m = sec_in(out, fid)
    t = m.group(0)
    t = t.replace('Planned, and held for the owner with the credentials rule. Today', 'Behind a setting: approved to build behind a setting that is off until the person turns it on. Today')
    t = t.replace('If you sign in, Orbyn asks before it stores anything.', 'Orbyn stores nothing until you choose.')
    t = t.replace('If you sign in, Orbyn asks about the keychain next.', 'The API key below is a separate choice.')
    t = t.replace('Sign-in storage', 'API key')
    assert 'Planned' in t and t.count('Planned') >= 3, (fid, t.count('Planned'))
    t = t.replace('Planned', 'Behind a setting')
    h_old = re.search(r'<h2>(.*?)</h2>', m.group(0)).group(1)
    title_changes[fid] = (h_old, re.search(r'<h2>(.*?)</h2>', t).group(1))
    out = out[:m.start()] + t + out[m.end():]

# ---- OpenCode serve: managed by Orbyn
ADDR_PW = (r'<div class="srow"><div class="lab2"><b>Address</b>.*?</div><span class="st planned">Planned</span></div>'
           r'<div class="srow"><div class="lab2"><b>Server password</b>.*?</div><span class="st planned">Planned</span></div>')
OWN = ('<div class="srow"><div class="lab2"><b>Use a server you run</b><small>Attaching to a server you started yourself is not supported yet.</small></div><span class="st planned">Planned</span></div>')
SERVER_ROW = r'<div class="srow"><div class="lab2"><b>Server</b><small>[^<]*</small></div>.*?</div>(?=<div class="srow"><div class="lab2"><b>Address)'
edit('engine-new-opencode-serve', [], regex=[
    (SERVER_ROW, '<div class="srow"><div class="lab2"><b>Server</b><small>Managed by Orbyn. It runs on this computer only, on a port and with a password Orbyn makes up and never shows.</small></div>'
                 '<span class="st ok"><i class="sd"></i>Running</span><span class="ghost sm">Restart</span></div>'),
    (ADDR_PW, OWN)])
edit('engine-new-opencode-serve-stopped', [], regex=[
    (SERVER_ROW, '<div class="srow"><div class="lab2"><b>Server</b><small>Managed by Orbyn. Orbyn starts it when a thread needs it, on a port and with a password it makes up and never shows.</small></div>'
                 '<span class="st "><i class="sd"></i>Stopped</span><span class="ghost sm">Start</span></div>'),
    (ADDR_PW, OWN)])
for fid, new_p in [
    ('engine-new-opencode-serve',
     'Planned. OpenCode serve is a server mode of OpenCode, not a second engine to install: it needs the OpenCode program and shares its models and sign-in. Orbyn starts and owns the server itself, on a random local port with a password it generates and never shows, '
     'so the row says Managed by Orbyn and offers Restart: there is no address, no password and no Stop. Attaching to a server you run yourself is not supported yet and is a Planned row. Not verified on a real install.'),
    ('engine-new-opencode-serve-stopped',
     'Planned. The managed server is not running: Orbyn starts it when a thread needs it, and Start does it now. The address and the password are never shown. Attaching to a server you run yourself is not supported yet (Planned). '
     'Whether the button reads Start or Restart when the server is stopped is an open question.')]:
    m = sec_in(out, fid)
    t = m.group(0)
    t, k = re.subn(r'(</h2><p>).*?(</p>)', lambda x: x.group(1) + new_p + x.group(2), t, count=1, flags=re.S)
    assert k == 1
    out = out[:m.start()] + t + out[m.end():]

# ---- Droid, OMP, Mistral Vibe, GLM: program names and the vendor's own sign-in
LOGIN_OLD = '<div class="srow"><div class="lab2"><b>Login</b><small>No login needed</small></div></div>'


def login_new(cmd):
    return ('<div class="srow"><div class="lab2"><b>Login</b><small>Sign in with <span class="pd-ex">%s</span> · the vendor program’s own sign-in; Orbyn does not handle it</small></div><span class="st planned">Planned</span></div>' % cmd)


SAMPLES = {
    'engine-new-droid': ('droid', 'The program name and path are samples: the code does not name Droid’s program.'),
    'engine-new-omp': ('omp', 'The program name and path are samples.'),
    'engine-new-vibe': ('vibe', 'The program name and path are samples.'),
    'engine-new-glm': ('glm', 'The program name and path are samples; the code does not say which program GLM is.'),
}
for fid, (cmd, old_s) in SAMPLES.items():
    edit(fid, [(LOGIN_OLD, login_new(cmd), 1),
               (old_s, 'The program name %s is Products Research’s ruling and the path is a sample. Login reads “Sign in with %s”, the vendor program’s own command: Planned until it is confirmed.' % (cmd, cmd), 1)])
edit('engine-new-droid-error', [
    (LOGIN_OLD, login_new('droid'), 1),
    ('The rows below stay so the person can see the path.', 'The rows below stay so the person can see the path. Login reads “Sign in with droid”, Planned until the command is confirmed.', 1)])

# ---- rebuilt sections (same ids)
for fid, html in REBUILT.items():
    m = sec_in(out, fid)
    h_old = re.search(r'<h2>(.*?)</h2>', m.group(0)).group(1)
    h_new = re.search(r'<h2>(.*?)</h2>', html).group(1)
    if h_old != h_new:
        title_changes[fid] = (h_old, h_new)
    out = out[:m.start()] + html + out[m.end():]

# ================================================================ insert the new frames, TOC, screen count
at = out.index('<section id="acp-label">')
assert out.count('<section id="acp-label">') == 1 and out[:at].rstrip().endswith('</section>')
out = out[:at] + '\n'.join(f[2] for f in NEW) + '\n' + out[at:]
last = re.search(r'<a href="#enginehost-signin-antigravity">[^<]*</a>', out)
assert last
links = ''.join('<a href="#%s">%s</a>' % (f[0], f[1]) for f in NEW)
out = out[:last.end()] + links + out[last.end():]
for fid, (o, n) in title_changes.items():
    old_link = '<a href="#%s">%s</a>' % (fid, o)
    assert out.count(old_link) == 1, (fid, o)
    out = out.replace(old_link, '<a href="#%s">%s</a>' % (fid, n))
m = re.search(r'(\d+) screens, each drawn', out)
n0 = int(m.group(1))
assert src.count('<section id=') == n0 and out.count('<section id=') == n0 + len(NEW) and len(NEW) == 16, (n0, out.count('<section id='))
out = out.replace('%d screens, each drawn' % n0, '%d screens, each drawn' % (n0 + len(NEW)), 1)
ids = re.findall(r'<section id="([^"]+)"', out)
assert len(ids) == len(set(ids))
open(PATH, 'w', encoding='utf-8').write(out)
print('engine host gaps: %d new, %d rebuilt, %d titles changed; %d -> %d screens' % (len(NEW), len(REBUILT), len(title_changes), n0, n0 + len(NEW)))
