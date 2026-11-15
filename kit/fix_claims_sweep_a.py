#!/usr/bin/env python3
"""Claims sweep (A): remove or correct statements that are not true in a release build today.

True today: the account feature is off in this build (gate Off, no sync), the Engine client is debug-only, the
Engine snapshot is in memory only, engines keep their own login and send content to their vendors, settings and
memory are stored on this device, the unsigned build has no update channel.

Idempotent: every edit checks for its new text before replacing the old text and fails loudly if neither is found.
Touches only the named sections. Run from the repository root:  python3 kit/fix_claims_sweep_a.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PATH = os.path.join(ROOT, 'artifacts', 'engineer-designs.html')

src = open(PATH, encoding='utf-8').read()


def span(sid):
    a = src.index('<section id="%s"' % sid)
    b = src.index('</section>', a) + len('</section>')
    return a, b


def edit(sid, old, new, count=1, done=None):
    """Replace `old` with `new` inside section sid; no-op when the new text is already there."""
    global src
    a, b = span(sid)
    sec = src[a:b]
    if done and done in sec:
        return
    if old not in sec:
        if new in sec or new == '':
            return
        sys.exit('MISSING in %s: %r' % (sid, old[:90]))
    if sec.count(old) != count:
        sys.exit('COUNT %d != %d in %s: %r' % (sec.count(old), count, sid, old[:90]))
    src = src[:a] + sec.replace(old, new) + src[b:]


def sections_with_prefix(prefix):
    out = []
    i = 0
    while True:
        j = src.find('<section id="%s' % prefix, i)
        if j < 0:
            return out
        k = src.index('"', j + len('<section id="'))
        out.append(src[j + len('<section id="'):k])
        i = k


# ---- C1 encryption / exclusivity / "never leaves" claims -------------------------------------------------------------
# Library env sets (workflow-env*): what is true now is where the value is kept, and that it is masked.
edit('workflow-env',
     'Secret (this device only) never leaves this computer and is masked with the same grey mask',
     'Secret (this device only) is stored on this computer and is masked with the same grey mask')
edit('workflow-env',
     'hides them again after two minutes or when the tab closes, and sends them nowhere.',
     'hides them again after two minutes or when the tab closes.')
edit('workflow-env-apply',
     'secrets stay hidden in blocks and are never sent to an engine or kept in the ledger.',
     'secrets stay hidden in blocks.')
# C6 the beta runs app-run blocks only (no typed shell)
edit('workflow-env-apply',
     'Applies to commands you run in this terminal until it closes. Values are not written to disk, and secrets stay hidden in blocks.',
     'Applies to commands Orbyn runs. Values are not written to disk, and secrets stay hidden in blocks.')
edit('workflow-env-apply',
     'the variables are set for commands run in that terminal until it closes,',
     'the variables are set for the commands Orbyn runs in that terminal until it closes,')

edit('usage-env-details',
     'Unreadable files are skipped and named in Copy details. Nothing leaves this computer.',
     'Unreadable files are skipped and named in Copy details.')

# Run page: where it lives is true; "private", "nothing leaves", "only ways it leaves" are not claims we can back.
for sid in sections_with_prefix('runpage'):
    a, b = span(sid)
    sec = src[a:b]
    for old, new in (
        (' Private to this device</span>', ' On this device</span>'),
        (' Nothing leaves it unless you save it or copy it.</span>', '</span>'),
        ('from the run’s own records and stays private to this device. Save as file and Copy PR comment are the only ways it leaves; Orbyn uploads nothing',
         'from the run’s own records. Save as file and Copy PR comment put it where you choose; Orbyn uploads nothing'),
        ('<span class="pf-priv"><svg class="ic sm" aria-hidden="true"><use href="#i-lock"/></svg>',
         '<span class="pf-priv"><svg class="ic sm" aria-hidden="true"><use href="#i-info"/></svg>'),
        ('class="pf-note"><svg class="ic sm" aria-hidden="true"><use href="#i-lock"/></svg>',
         'class="pf-note"><svg class="ic sm" aria-hidden="true"><use href="#i-info"/></svg>'),
        ('Nothing has left this device and Orbyn uploads nothing.', 'Orbyn uploads nothing.'),
        ('The page stays private to this device.', 'The page stays on this device.'),
        ('is still only on this device.', 'is still on this device.'),
    ):
        if old in sec:
            edit(sid, old, new, count=sec.count(old))

edit('s-x-maint-otel',
     'Nothing leaves the computer until one is on.',
     'Orbyn exports nothing until a signal is on.')

# Voice dictation is Planned; "Audio stays on this device" is not verified (an engine may do the speech recognition).
edit('x-chat-voice', 'Audio stays on this device', 'Dictation')
edit('x-chat-voice', 'so it is not in the first beta.', 'so it is not in the beta.')

edit('input-completions-path',
     'The list stays on this computer; it reads the folder, not file contents.',
     'The list is built on this computer; it reads the folder, not file contents.')

# Redaction chips: the claim about where the real value stays is not backed (the "What agents read" step is not applied yet)
edit('english-redacted',
     'Claude Code will read [hidden: AWS access key] in its place. The real value stays on this computer.',
     'Claude Code will read [hidden: AWS access key] in its place.')
edit('redact-chip',
     'before the agent reads this. The real values stay on this computer.',
     'before the agent reads this.')

# ---- C3 Memory is not synced across machines in any distributed build -------------------------------------------------
edit('t-memory', '148 entries · synced on 2 machines', '148 entries · stored on this device')
edit('t-memory-states',
     '<b style="font-weight:500">Not synced</b><span class="t3">This machine is offline. Memory works locally; 2 entries will sync later.</span>',
     '<b style="font-weight:500">Working offline</b><span class="t3">Memory is stored on this device and works without a connection.</span>',
     count=1)
edit('t-memory-detail', '<span>Claude on MacBook Air</span>', '<span>Claude Code</span>')
edit('t-memory-detail', '<span>Codex on Mac mini</span>', '<span>Codex</span>')
edit('t-memory-forget', '<p>Removed from every machine, with a short undo.</p>', '<p>Removed from this device, with a short undo.</p>')
edit('t-memory-forget', 'is removed from both machines. Agents won’t find it again.', 'is removed. Agents won’t find it again.')

# Phone frames: remote access needs an account, which is off in this build
edit('conn-remote',
     'With remote access, the phone names the Mac and says it is offline. Threads read from sync; a reply queues for that Mac.',
     'With remote access, the phone names the Mac and says it is offline. Threads read from sync; a reply queues for that Mac. '
     'After the beta: remote access needs an account, which is off in this build.',
     done='After the beta: remote access needs an account')
edit('t-phone', 'Approve a lesson or a commit from anywhere.', 'Approve a lesson or a commit on a phone. After the beta: needs an account.')

# ---- C7 wording ------------------------------------------------------------------------------------------------------
edit('t-audit-finding',
     'Use 22 characters from a secure source, and limit tries per IP.',
     'Use 22 random characters from a cryptographic random generator, and limit tries per IP.')

# ---- account frames: only the false protection words (account behaviour is sweep B) ----------------------------------
for sid in ('acct-signup-password', 'acct-signup-password-weak', 'acct-signup-password-network'):
    edit(sid, 'Your password never leaves this device. Orbyn checks it without ever seeing it. We email a code',
         'We email a code')
edit('devices-this-device-detail',
     'The macOS Keychain on this computer. It is never sent anywhere.',
     'The macOS Keychain on this computer.')

open(PATH, 'w', encoding='utf-8').write(src)
print('ok')
