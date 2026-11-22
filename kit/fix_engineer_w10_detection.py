#!/usr/bin/env python3
"""Engineer page: the 16 attention-* frames (W10) re-checked against app main after PR #1188 (the service detects a waiting terminal) and #1174.

Read against the app (read only, origin/main 4beb2589f): docs/cli-agent-attention.md, crates/orbyn-core/src/agents/attention/{mod,heuristic,excerpt}.rs,
crates/orbyn-contracts/src/{terminal,shell}.rs, crates/orbyn-core/src/settings/preferences.rs, web/src/features/panels/terminal/attention/*,
web/src/features/thread/ThreadView.tsx, web/src/app/shell/Shell.tsx, web/src/features/settings/sections/GeneralSection.tsx.

What the code says:
- The service detects (built, on by default): device settings `terminal_attention_enabled` (default true) and `terminal_attention_quiet_seconds` (10 to 120, default 20),
  never synced; no environment flag. It sends the `CUSTOM orbyn.terminal_attention` event on the thread log (kinds question, yes_no, secret; clear reasons input,
  output, closed) and a `ShellEvent::ThreadEvent` notice. Windows never reports `secret` (ConPTY has no no-echo mode).
- The web does not show it: `attentionApi()` answers null in production, nothing calls `setAttentionApi` outside tests and the dev-only preview, no Settings row reads
  the two settings, and the terminal tab dot and the sidebar row are not built. So no frame is Beta: every drawn surface stays Planned and says why.
- #1174 changed the secret toast and system notification to "<Engine> is waiting for a password" (no terminal name): the two secret frames now match the code.
- The web item, toast, notification, cleared lines and narrow rule are unchanged since pass 71 (app PR #1019): no picture drift.

Changes: every attention-* caption states the current reason it is Planned (built and on in the service, client not wired; or not built); the two secret frames
and the secret notification say Windows never reports a secret; the two secret toast/notification captions drop "the code differs today"; attention-settings draws the
two device settings as the service has them (on by default; quiet time 10 to 120 s, 20 by default, no "Proposed" tag). No frame is added.

Idempotent: does nothing when the attention-thread caption already carries the new reason. `--out PATH` writes to PATH and leaves the artifact alone. All counts
asserted; bytes outside the 16 changed sections are identical, and the TOC and the screen count are untouched."""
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

OLD_BUILT = ('Planned (W10): built, hidden. The web side exists and is tested against a mock (dev-only page #/preview/attention); the service does not detect a waiting '
             'terminal yet, so the real app draws nothing today. ')
NEW_BUILT = ('Planned (W10): service detects (built, on by default); the app does not show it yet: client not wired. The web side is built and tested against a mock '
             '(dev-only page #/preview/attention), but the app installs no client, so it draws nothing today. ')
OLD_NOT = 'Planned (W10): not built. '
WIN = 'Windows never reports a secret prompt (its terminal has no no-echo mode), so this comes from macOS and Linux terminals. '

if NEW_BUILT in out:
    assert all(NEW_BUILT in re.search(r'<section id="%s">.*?</section>' % s, out, re.S).group(0) for s in ('attention-thread', 'attention-toast-password'))
    print('already applied: nothing to do')
    sys.exit(0)


def sec(text, sid):
    ms = list(re.finditer(r'<section id="%s">.*?</section>' % re.escape(sid), text, re.S))
    assert len(ms) == 1, (sid, len(ms))
    return ms[0]


def once(text, old, new):
    assert text.count(old) == 1, (old[:80], text.count(old))
    return text.replace(old, new)


# (frame id) -> list of (old, new) edits inside that section, each exactly once
EDITS = {}
BUILT = ['attention-thread', 'attention-password', 'attention-hostile', 'attention-cleared', 'attention-cleared-more', 'attention-many', 'attention-many-narrow',
         'attention-toast', 'attention-notification', 'attention-narrow']
for sid in BUILT:
    EDITS[sid] = [(OLD_BUILT, NEW_BUILT)]
EDITS['attention-thread'].append(('stops and its last line reads like a question or a choice, the thread',
                                  'has printed nothing for the quiet time (20 seconds by default, a device setting) and its last line reads like a question or a choice, the thread'))
EDITS['attention-password'].append(('The service tells such a prompt apart by the terminal’s no-echo mode, not from the words. Sample data.',
                                    'The service tells such a prompt apart by the terminal’s no-echo mode, not from the words. ' + WIN + 'Sample data.'))
EDITS['attention-toast-password'] = [
    (OLD_NOT, NEW_BUILT),
    ('The code differs today (its toast text is the same for every kind), and Eng 1 will change it, so this wording is Planned; the question and yes/no toast stays as drawn in attention-toast. ',
     'This is the wording in the code now (app PR #1174); the question and yes/no toast stays as drawn in attention-toast. ' + WIN)]
EDITS['attention-notification-password'] = [
    (OLD_NOT, NEW_BUILT),
    ('The code differs today (it names the terminal), and Eng 1 will change it, so this wording is Planned. ',
     'This is the wording in the code now (app PR #1174). ' + WIN)]
# not built in the web: said as before, plus what the service has
EDITS['attention-answer'] = [(OLD_NOT, 'Planned (W10): not built (no answer route in the service, and the web field is not built). ')]
EDITS['attention-answer-yesno'] = [(OLD_NOT, 'Planned (W10): not built (no answer route in the service, and the web buttons are not built). ')]
EDITS['attention-badge'] = [(OLD_NOT, 'Planned (W10): not built (the service sends the event that would drive the dot and the sidebar mark; the web draws neither). ')]

# settings: caption and the two rows
OLD_SET_P = re.search(r'<p>(Planned \(W10\): not built\. Two rows under the notification settings\..*?)</p>', sec(src, 'attention-settings').group(0), re.S).group(1)
NEW_SET_P = ('Planned (W10): not built in the app; the service already has both settings. Two rows under the notification settings, for this computer only (never synced). '
             'The first turns terminal attention on or off (terminal_attention_enabled); it is on by default because it adds a Needs you item and a notification that already follow Thread '
             'notifications and In-app notifications. The second is the quiet time before a silent terminal counts as waiting (terminal_attention_quiet_seconds): a whole number of seconds '
             'from 10 to 120, 20 by default. The engine’s last line must also read like a question or a choice, so a long-running build that is quiet is not reported as waiting. '
             'The service accepts no value outside 10 to 120. Neither row is read or written by the web yet; Open at launch and Send anonymous crash reports are Planned too, and the other rows are in the app.')
EDITS['attention-settings'] = [
    (OLD_SET_P, NEW_SET_P),
    ('<small>When an engine in a terminal stops and waits for an answer: a Needs you item, a dot on the terminal and a notification as set above. Orbyn does not read passwords or tokens.</small>',
     '<small>When an engine in a terminal stops and waits for an answer: a Needs you item and a notification as set above. On by default. Orbyn does not read passwords or tokens.</small>'),
    ('<small>10 to 120 seconds. Proposed: 20 seconds until it is measured. The last line must also read like a question or a choice.</small></div><span style="display:flex;align-items:center;gap:8px"><span class="ac-tag">Proposed</span><span class="segx"',
     '<small>10 to 120 seconds, 20 by default. The last line must also read like a question or a choice.</small></div><span style="display:flex;align-items:center;gap:8px"><span class="segx"'),
]
assert set(EDITS) == set(IDS), set(IDS) ^ set(EDITS)

for sid in IDS:
    m = sec(out, sid)
    s = m.group(0)
    for old, new in EDITS[sid]:
        s = once(s, old, new)
    out = out[:m.start()] + s + out[m.end():]

# ================================================================ checks
assert len(re.findall(r'<section id=', out)) == len(re.findall(r'<section id=', src))
for sid in IDS:
    s = sec(out, sid).group(0)
    assert s.count('<div') == s.count('</div>'), sid
    assert s.count('<span class="sbb-label">Planned</span>') == 1, sid
    assert 'Beta' not in s[:s.index('<div class="stage">')], sid
    assert 'service does not detect' not in s and 'Proposed' not in s and 'differs today' not in s, sid
for sid in ('attention-password', 'attention-toast-password', 'attention-notification-password'):
    assert 'Windows never reports a secret prompt' in sec(out, sid).group(0), sid
assert out.count(NEW_BUILT) == 12
# bytes outside the 16 sections are identical; the pictures (the stage of each section) are identical except attention-settings
check = out
for sid in IDS:
    m = sec(check, sid)
    check = check[:m.start()] + sec(src, sid).group(0) + check[m.end():]
assert check == src, 'bytes outside the changed frames changed'
for sid in IDS:
    a, b = sec(src, sid).group(0), sec(out, sid).group(0)
    sa, sb = a[a.index('<div class="stage">'):], b[b.index('<div class="stage">'):]
    assert (sa == sb) == (sid != 'attention-settings'), sid
if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
    print('wrote %s: %d frames changed' % (OUT, len(IDS)))
else:
    open(PATH, 'w', encoding='utf-8').write(out)
    print('applied: %d frames changed' % len(IDS))
