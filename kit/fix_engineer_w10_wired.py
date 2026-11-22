#!/usr/bin/env python3
"""Engineer page: the 16 attention-* frames (W10) re-checked against app main after PR #1199 (the web wires terminal attention to the service), one frame added.

Read against the app (read only, origin/main 9bf683476, merge of #1199): docs/cli-agent-attention.md, docs/parity.md (G19),
web/src/features/panels/terminal/attention/{client,contract,store,text,types,useAttention}.ts, TerminalAttention.tsx, styles/terminalAttention.css,
web/src/features/panels/terminal/TerminalDrawerBody.tsx, styles/panelTabs.css, web/src/features/workspace/sidebar/ThreadRow.tsx, product/state/waitingThreads.ts,
web/src/features/settings/sections/GeneralSection.tsx, settings/settingsSearch.ts, settings/rows/ScopedPreferenceRows.tsx, web/src/app/shell/events.ts, api/shell.ts.

What the code says now:
- Wired: the shell stream's `thread_event` notice makes the window follow that thread's log from `seq - 1` (at most 32 threads), the item, the toast, the system
  notification, the cleared lines, the amber dot on the terminal's tab (before the title) and on the thread's sidebar row (a dot and the word "Terminal", beside the
  title, in place of the age or run status; an approval wins), and the two Settings rows. `since` is an RFC 3339 string, parsed in the store.
- Settings › General, under the notification group: "Terminal agents waiting for you" (switch; description "Tell you when an agent in a terminal stops and waits for an
  answer"; on by default) and "Quiet time before it counts as waiting" (number field, unit "seconds", min 10, max 120, kept to the range and saved on blur; description
  "How long a terminal stays quiet before it counts as waiting"; hidden while the switch is off).
- Not built: Answer here / Yes / No (no answer route), the silence strip, a header mark, and an item for a terminal that began waiting before the window opened
  (only a new event is announced; there is no read of the current state). Windows never reports `secret`.

Changes: 13 frames become Beta (thread, password, hostile, cleared, cleared-more, many, many-narrow, narrow, toast, toast-password, notification,
notification-password, settings) and attention-badge becomes Beta with its strip tagged Planned; attention-answer and -answer-yesno stay Planned. Every caption says
what is built and what stays Planned. Pictures: the thread's sidebar row shows the amber dot and "Terminal" while its terminal waits (11 frames), the tab dot moves before
the title and the strip carries a Planned tag (attention-badge), the two Settings rows draw the code's text and the number field (no Planned tags). One frame is added:
attention-settings-off (the quiet-time row is hidden while the switch is off).

Idempotent: does nothing when the attention-thread caption already carries the new text. `--out PATH` writes to PATH and leaves the artifact alone. All counts asserted;
bytes outside the changed sections, their TOC labels and the screen count are identical; the stage of the three caption-only frames is byte-identical."""
import re
import sys

HERE = __import__('os').path.dirname(__import__('os').path.abspath(__file__))
PATH = __import__('os').path.join(__import__('os').path.dirname(HERE), 'artifacts', 'engineer-designs.html')
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None
src = open(PATH, encoding='utf-8').read()
out = src

IDS = ['attention-thread', 'attention-answer', 'attention-answer-yesno', 'attention-password', 'attention-cleared', 'attention-badge', 'attention-many', 'attention-toast',
       'attention-toast-password', 'attention-notification', 'attention-notification-password', 'attention-narrow', 'attention-settings', 'attention-hostile',
       'attention-cleared-more', 'attention-many-narrow']
assert len(IDS) == 16 and len(set(IDS)) == 16
PLANNED = ['attention-answer', 'attention-answer-yesno']
BETA = [i for i in IDS if i not in PLANNED]
CAPTION_ONLY = ['attention-cleared', 'attention-narrow', 'attention-many-narrow']
NEW_ID = 'attention-settings-off'
NEW_TITLE = 'Settings · General: terminal agents waiting, switched off'

OLD_BUILT = ('Planned (W10): service detects (built, on by default); the app does not show it yet: client not wired. The web side is built and tested against a mock '
             '(dev-only page #/preview/attention), but the app installs no client, so it draws nothing today. ')
NEW_WIRED = ('Beta (W10): wired to the service in the app (app PR #1199): the window follows a thread’s log after the service announces an event for it. Not yet observed '
             'against the real service or an engine console. ')
WIN = 'Windows never reports a secret prompt (its terminal has no no-echo mode), so this comes from macOS and Linux terminals. '

if NEW_WIRED in out:
    assert all(NEW_WIRED in re.search(r'<section id="%s">.*?</section>' % s, out, re.S).group(0) for s in ('attention-thread', 'attention-toast-password'))
    assert NEW_ID in out
    print('already applied: nothing to do')
    sys.exit(0)


def sec(text, sid):
    ms = list(re.finditer(r'<section id="%s">.*?</section>' % re.escape(sid), text, re.S))
    assert len(ms) == 1, (sid, len(ms))
    return ms[0]


def once(text, old, new):
    assert text.count(old) == 1, (old[:90], text.count(old))
    return text.replace(old, new)


def caption(s):
    m = re.search(r'</h2><p>(.*?)</p>', s, re.S)
    assert m
    return m


n_before = len(re.findall(r'<section id=', src))
assert ('Sample data, not a real workspace. %d screens' % n_before) in src

EDITS = {sid: [] for sid in IDS}   # sid -> [(old, new)] applied once inside the section
for sid in BETA:
    if sid not in ('attention-badge', 'attention-settings'):
        EDITS[sid].append((OLD_BUILT, NEW_WIRED))

# ---- captions
EDITS['attention-thread'].append((
    'In the built item nothing else marks it yet: the terminal tab dot and the thread’s sidebar row are Planned (attention-badge), and the thread header stays about runs only, '
    'because a terminal is not a run. Answer here, Yes and No are Planned (attention-answer, attention-answer-yesno). Sample data.',
    'While the terminal waits and the item is not dismissed on this window, the thread’s row in the sidebar shows an amber dot and the word Terminal after its title (in place of its age '
    'or run status; a thread that waits for an approval shows the approval instead), and the terminal’s tab has a dot (attention-badge). The thread header stays about runs only, because a terminal '
    'is not a run: a header mark is not built. Planned: Answer here, Yes and No (attention-answer, attention-answer-yesno: the service has no answer route) and an item for a terminal that began '
    'waiting before this window opened (only a new event is announced, and the web has no read of the current state). Sample data.'))
EDITS['attention-password'].append(('The service tells such a prompt apart by the terminal’s no-echo mode, not from the words. Windows never reports a secret prompt (its terminal has no no-echo mode), so this comes from macOS and Linux terminals. Sample data.',
                                    'The service tells such a prompt apart by the terminal’s no-echo mode, not from the words. ' + WIN + 'The thread’s sidebar row has the dot and the word Terminal for it too. Sample data.'))
EDITS['attention-cleared'].append(('The line stays in the thread until the window is reloaded. Sample data.',
                                   'The line stays in the thread until the window is reloaded (this window keeps it, the service does not), and the dot on the sidebar row and on the terminal’s tab is gone. '
                                   'Dismiss on a waiting item hides its cleared line too. Sample data.'))
EDITS['attention-cleared-more'].append(('Open terminal belongs to the terminal that waits. Sample data.',
                                        'Open terminal belongs to the terminal that waits, and the sidebar row keeps its dot while that one waits. Sample data.'))
EDITS['attention-many'].append(('The count follows the terminals and a row leaves when its terminal moves on. Sample data.',
                                'The count follows the terminals and a row leaves when its terminal moves on; the sidebar row has one dot for the thread. A terminal that began waiting before this window opened is not listed '
                                '(there is no read of the current state). Sample data.'))
# toast / notification: only the status prefix (the sentences already match the code)
EDITS['attention-toast-password'].append(('This is the wording in the code now (app PR #1174); the question and yes/no toast stays as drawn in attention-toast. ' + WIN,
                                          'This is the wording in the code (app PR #1174); the question and yes/no toast stays as drawn in attention-toast. ' + WIN))
EDITS['attention-notification-password'].append(('This is the wording in the code now (app PR #1174). ' + WIN, 'This is the wording in the code (app PR #1174). ' + WIN))

# the two Planned frames keep their status; their captions say why and what the built item is
EDITS['attention-answer'].append(('Planned (W10): not built (no answer route in the service, and the web field is not built). ',
                                  'Planned (W10): not built (the service has no answer route, and the web field is not built). The item above the field, its dots and the Settings rows are built (Beta). '))
EDITS['attention-answer-yesno'].append(('Planned (W10): not built (no answer route in the service, and the web buttons are not built). ',
                                        'Planned (W10): not built (the service has no answer route, and the web buttons are not built). The item with Open terminal and Dismiss is built (Beta). '))

# ---- pictures: the thread's sidebar row while its terminal waits
ROW_OLD = '<span class="nm">Fix login redirect</span><span class="n">2m</span>'
ROW_NEW = '<span class="nm">Fix login redirect</span><span class="n amber"><span class="dot amber" style="margin-right:6px;vertical-align:1px"></span>Terminal</span>'
SIDEBAR = ['attention-thread', 'attention-answer', 'attention-answer-yesno', 'attention-password', 'attention-hostile', 'attention-many', 'attention-cleared-more', 'attention-toast',
           'attention-toast-password', 'attention-notification', 'attention-notification-password']
for sid in SIDEBAR:
    EDITS[sid].append((ROW_OLD, ROW_NEW))

# ---- the badge frame: Beta for the two dots, the strip stays Planned
b = sec(src, 'attention-badge').group(0)
OLD_BADGE_P = caption(b).group(1)
assert OLD_BADGE_P.startswith('Planned (W10): not built (the service sends the event that would drive the dot and the sidebar mark; the web draws neither). ')
NEW_BADGE_P = ('Beta (W10) for the two dots, wired to the service in the app (app PR #1199); not yet observed against the real service or an engine console. The terminal that waits has an amber dot '
               'before its title on its tab (read out as “dev, waiting for you”), and the thread’s row in the sidebar has an amber dot and the word Terminal after its title. Both show while the '
               'terminal waits and the item is not dismissed on this window, and go when the event clears (the person typed, the terminal printed, or it closed) or the item is dismissed. '
               'Planned: the strip under the tabs (the engine has been silent for how long, with Answer here), which is not built (the service has no answer route), and a header mark: neither is in the app, '
               'and the header keeps showing run status only (a terminal is not a run). The engine’s own screen stays as it is (an engine console is a full-screen program, so it is not split into blocks). Sample data.')
EDITS['attention-badge'] += [
    (OLD_BADGE_P, NEW_BADGE_P),
    ('<span class="nm">Fix login redirect</span><span class="n"><span class="dot amber"></span></span>',
     '<span class="nm">Fix login redirect</span><span class="n amber"><span class="dot amber" style="margin-right:6px;vertical-align:1px"></span>Terminal</span>'),
    ('<span>dev</span><span class="pe-dot" aria-label="Waiting for you" style="margin-left:2px"></span>', '<span class="pe-dot" aria-label="dev, waiting for you"></span><span>dev</span>'),
    ('Claude Code has been silent for 38 s</span><span class="pe-r">', 'Claude Code has been silent for 38 s</span><span class="st planned">Planned</span><span class="pe-r">'),
]

# ---- settings
SET_OLD_P = caption(sec(src, 'attention-settings').group(0)).group(1)
assert SET_OLD_P.startswith('Planned (W10): not built in the app; the service already has both settings.')
SET_NEW_P = ('Beta (W10): wired in the app (app PR #1199), not yet observed against the real service. Two rows in Settings › General, under In-app notifications, for this computer only (never synced). '
             'Terminal agents waiting for you is a switch, on by default (terminal_attention_enabled): it adds a Needs you item and a notification that already follow Thread notifications and In-app notifications. '
             'Quiet time before it counts as waiting (terminal_attention_quiet_seconds) is a number field with the unit seconds: 10 to 120, 20 by default; a typed value outside the range is brought to the nearest end '
             'when the field loses focus, and it is saved then. The row is hidden while the switch is off (attention-settings-off). The engine’s last line must also read like a question or a choice, so a long-running '
             'build that is quiet is not reported as waiting. Open at launch and Send anonymous crash reports are Planned, and the other rows are in the app.')
ROW1_OLD = ('<div class="lab2"><b>Terminal agents waiting for you<span class="st planned" style="margin-left:6px">Planned</span></b><small>When an engine in a terminal stops and waits for an answer: a Needs you item '
            'and a notification as set above. On by default. Orbyn does not read passwords or tokens.</small></div>')
ROW1_NEW = '<div class="lab2"><b>Terminal agents waiting for you</b><small>Tell you when an agent in a terminal stops and waits for an answer</small></div>'
ROW2_OLD = ('<div class="srow"><div class="lab2"><b>Quiet time before it counts as waiting<span class="st planned" style="margin-left:6px">Planned</span></b><small>10 to 120 seconds, 20 by default. '
            'The last line must also read like a question or a choice.</small></div><span style="display:flex;align-items:center;gap:8px"><span class="segx" role="group" aria-label="Quiet time in seconds">'
            '<span aria-label="Shorter">−</span><span class="on">20 s</span><span aria-label="Longer">+</span></span></span></div>')
ROW2_NEW = ('<div class="srow"><div class="lab2"><b>Quiet time before it counts as waiting</b><small>How long a terminal stays quiet before it counts as waiting</small></div>'
            '<span class="numin"><span class="box">20</span><span class="t3">seconds</span></span></div>')
EDITS['attention-settings'] += [(SET_OLD_P, SET_NEW_P), (ROW1_OLD, ROW1_NEW), (ROW2_OLD, ROW2_NEW)]
assert set(EDITS) == set(IDS)

# ---- apply
for sid in IDS:
    m = sec(out, sid)
    s = m.group(0)
    for old, new in EDITS[sid]:
        s = once(s, old, new)
    if sid in BETA:
        s = once(s, '<span class="sbb-label">Planned</span>', '<span class="sbb-label">Beta</span>')
    out = out[:m.start()] + s + out[m.end():]

# ---- the added frame: the switch off, the quiet-time row hidden
base = sec(out, 'attention-settings')
ns = base.group(0)
ns = once(ns, '<section id="attention-settings">', '<section id="%s">' % NEW_ID)
ns = once(ns, '<h2>Settings · General: terminal agents waiting<span', '<h2>%s<span' % NEW_TITLE)
OFF_P = ('Beta (W10): the switch off, in the app (app PR #1199). Terminal agents waiting for you is off, so the service stops detecting (terminal_attention_enabled is false) and the quiet-time row is hidden: '
         'the app draws it only while the switch is on, and turning the switch on shows it again with the saved value. No item, dot, toast or notification follows for a terminal that waits while it is off. '
         'Everything else is as in attention-settings. Not yet observed against the real service.')
m_p = caption(ns)
ns = ns[:m_p.start(1)] + OFF_P + ns[m_p.end(1):]
ns = once(ns, '<b>Terminal agents waiting for you</b><small>Tell you when an agent in a terminal stops and waits for an answer</small></div><span class="tgl on"></span>',
          '<b>Terminal agents waiting for you</b><small>Tell you when an agent in a terminal stops and waits for an answer</small></div><span class="tgl"></span>')
ns = once(ns, ROW2_NEW, '')
out = out[:base.end()] + '\n' + ns + out[base.end():]

# ---- TOC: Beta frames lose the (Planned) suffix; the added frame is linked after attention-settings
OLD_LABELS = {}
for sid in IDS:
    ms = re.findall(r'<a href="#%s">([^<]*)</a>' % re.escape(sid), out)
    assert len(ms) == 1, sid
    assert ms[0].endswith(' (Planned)'), (sid, ms[0])
    OLD_LABELS[sid] = ms[0][:-len(' (Planned)')]
    if sid in BETA:
        out = once(out, '<a href="#%s">%s</a>' % (sid, ms[0]), '<a href="#%s">%s</a>' % (sid, OLD_LABELS[sid]))
anchor = '<a href="#attention-settings">%s</a>' % OLD_LABELS['attention-settings']
out = once(out, anchor, anchor + '<a href="#%s">%s</a>' % (NEW_ID, NEW_TITLE))
out = once(out, 'Sample data, not a real workspace. %d screens' % n_before, 'Sample data, not a real workspace. %d screens' % (n_before + 1))

# ================================================================ checks
assert len(re.findall(r'<section id=', out)) == n_before + 1
for sid in IDS + [NEW_ID]:
    s = sec(out, sid).group(0)
    assert s.count('<div') == s.count('</div>'), sid
    head = s[:s.index('<div class="stage">')]
    want = 'Planned' if sid in PLANNED else 'Beta'
    assert head.count('<span class="sbb-label">%s</span>' % want) == 1 and head.count('<span class="sbb-label">') == 1, sid
    assert 'client not wired' not in s and 'does not show it yet' not in s and 'Proposed' not in s and 'draws nothing today' not in s, sid
    assert ('href="#%s"' % sid) in out, sid
    if sid in BETA or sid == NEW_ID:
        assert 'PR #1199' in head, sid
for sid in ('attention-password', 'attention-toast-password', 'attention-notification-password'):
    assert 'Windows never reports a secret prompt' in sec(out, sid).group(0), sid
assert out.count(NEW_WIRED) == 12
assert sec(out, 'attention-badge').group(0).count('class="st planned">Planned</span>') == 1
for sid in ('attention-settings', NEW_ID):
    stage = sec(out, sid).group(0)
    stage = stage[stage.index('<div class="stage">'):]
    assert 'st planned' not in stage[stage.index('Thread notifications'):stage.index('Quit confirmation')], sid
assert out.count('<span class="dot amber" style="margin-right:6px;vertical-align:1px"></span>Terminal</span>') == len(SIDEBAR) + 1
# nothing else moved: undo the edits and compare byte for byte
check = out
nm = sec(check, NEW_ID)
check = check[:nm.start() - 1] + check[nm.end():]
for sid in IDS:
    m = sec(check, sid)
    check = check[:m.start()] + sec(src, sid).group(0) + check[m.end():]
    if sid in BETA:
        check = check.replace('<a href="#%s">%s</a>' % (sid, OLD_LABELS[sid]), '<a href="#%s">%s (Planned)</a>' % (sid, OLD_LABELS[sid]), 1)
check = check.replace('<a href="#%s">%s</a>' % (NEW_ID, NEW_TITLE), '', 1).replace('%d screens' % (n_before + 1), '%d screens' % n_before, 1)
assert check == src, 'bytes outside the changed frames changed'
for sid in IDS:
    a, b2 = sec(src, sid).group(0), sec(out, sid).group(0)
    sa, sb = a[a.index('<div class="stage">'):], b2[b2.index('<div class="stage">'):]
    assert (sa == sb) == (sid in CAPTION_ONLY), sid
if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
    print('wrote %s: %d frames changed, 1 added' % (OUT, len(IDS)))
else:
    open(PATH, 'w', encoding='utf-8').write(out)
    print('applied: %d frames changed, 1 added' % len(IDS))
