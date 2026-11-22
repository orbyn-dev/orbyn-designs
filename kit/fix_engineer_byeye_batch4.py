#!/usr/bin/env python3
"""Engineer page: by-eye pass, batch 4 (2026-11-22). Edits found by looking at the next 40 picture frames nobody had viewed
(acct-2fa-code to sync-paused-reason-deletion, the list at the end of audit/byeye-batch-3.md); audit/byeye-batch-4.md has every verdict.

Each edit is (section id, old text, new text, places) and runs only inside that section. Counts are asserted. Idempotent: does nothing once every new text is
present and no old text is left. Bytes outside the changed sections are asserted identical, the section ids (in order), the TOC and the section count too.
Three edits change a picture (PICTURE below: the new device's wait no longer counts down, as in the app); every other edit is caption-only and the
.stage of its section is asserted byte-identical. `--out PATH` writes to PATH and leaves the artifact alone.
Run from anywhere: python3 kit/fix_engineer_byeye_batch4.py
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None

# sections whose picture changes (stage must differ); every other edited section keeps its stage byte for byte
PICTURE = {'acct-device-waiting', 'acct-device-enter-digits', 'acct-device-codes-mismatch'}

EDITS = [
    # ---- code wins: the new device never shows a time left (ApprovalCard.tsx: "never a time left: the Engine does not expose one") ----
    # picture: waiting card
    ('acct-device-waiting',
     'Waiting for approval · this request expires in 9:32</div>',
     'Waiting for approval · this request expires after ten minutes</div>', 1),
    ('acct-device-waiting',
     'The request expires after ten minutes and says how long is left. It shows no code.',
     'The request expires after ten minutes; the screen says so and does not count the time down, because the Engine gives the new device no time left. It shows no code.', 1),
    # a two-factor code is asked before the approval, not instead of it (flow.rs second_factor: "A new device is still sent to a trusted one")
    ('acct-device-waiting',
     'A person who can’t reach another trusted device can use a two-factor recovery code if the account has two-factor on. ',
     'A two-factor code is asked before this screen, not instead of it: the app still sends a new device on to a trusted one after the code (account::flow, second_factor). ', 1),
    # picture: digits card
    ('acct-device-enter-digits',
     '>This request expires in 8:15</div>',
     '>This request expires after ten minutes.</div>', 1),
    ('acct-device-enter-digits',
     'The remaining time shows under the boxes and Cancel stops the request.',
     'Under the boxes it reads “This request expires after ten minutes.” (the Engine gives the new device no time left) and Cancel stops the request.', 1),
    # picture: wrong digits card
    ('acct-device-codes-mismatch',
     '>This request expires in 7:40</div>',
     '>This request expires after ten minutes.</div>', 1),
    # trusted device: the dialog shows the time left only when the Engine gives one (DigitsDialog)
    ('acct-device-approve-digits',
     'The remaining time shows and Cancel closes the request',
     'The time left shows when the Engine gives one (otherwise “This request expires after ten minutes.”) and Cancel closes the request', 1),
    # Allow asks for the password first (ApprovalRequests.tsx: ConfirmItsYou action approve_device); the trust-age rule has no code
    ('acct-device-approve-prompt',
     'Allow does not finish the sign-in: the dialog then shows six digits',
     'Allow does not finish the sign-in: it first asks for the password again (Confirm it’s you), and the dialog then shows six digits', 1),
    ('acct-device-approve-prompt',
     'the dialog then says how long is left (see devices-remove-too-new for the wording). ',
     'the dialog then says how long is left (see devices-remove-too-new for the wording). That one-hour rule is Planned: the Engine has no trust-age rule yet, so the beta shows no such state. ', 1),
    # Confirm it's you: the app asks before four actions (AccountConfirmAction: remove_device, sign_out_everywhere, approve_device, connect_settings)
    ('acct-reauth',
     'before exactly these actions: removing a device, signing out every session, turning two-factor off (Planned in the app, and it asks the same way), changing protection (Planned) and deleting the account. '
     'Nothing else in Phase 1 asks; signing out of this device only does not.',
     'before exactly these actions: removing a device, signing out every session, allowing a new device to sign in, connecting this computer’s settings to the account, and, Planned, turning two-factor off '
     '(it asks the same way), changing protection and deleting the account. Nothing else in Phase 1 asks; signing out of this device only does not.', 1),
    ('acct-reauth',
     '(and one device when it removes a device)',
     '(and one device when it removes or allows a device)', 1),
    # Review changes is not built (ConnectDialogs.tsx leaves it out; no conflict state in the app)
    ('sync-line',
     'Review changes (neutral: Orbyn already kept the newer change)',
     'Review changes (Planned: the app has no conflict state yet; neutral, because Orbyn already kept the newer change)', 1),
    # the pause is a flag in memory (account::flow `paused`), set false when a sign-in is established; nothing stores it
    ('sync-paused',
     'Pausing survives a restart.',
     'The app keeps the pause in memory only (account::flow), so it does not survive a restart today; surviving one is the design intent.', 1),
    # sample frame: Planned, no UI; the Crew ledger "never syncs by default" (app docs/crew.md D5), so the absolute words are softened
    ('sync-popover-sample-later',
     'and never appear as rows in a real state.',
     'and are not meant to appear as rows in a real state.', 1),
    ('sync-popover-sample-later',
     'stay on each device and never sync, so they are not rows here either.',
     'stay on each device and do not sync by default (D5 in the app’s docs/crew.md), so they are not rows here either.', 1),
    # password frames: Planned, no UI in web/src; lead ruling: soften absolute behaviour words to design intent
    ('acct-password-form',
     'After a successful change this device stays signed in and other devices are asked to sign in again.',
     'After a successful change this device is meant to stay signed in and other devices are meant to be asked to sign in again.', 1),
    ('acct-password-done',
     'The owner is also emailed (',
     'The owner is meant to be emailed too (', 1),
    ('acct-password-too-new',
     'A device trusted less than an hour ago can’t change the password.',
     'A device trusted less than an hour ago is meant not to be able to change the password.', 1),
    ('acct-password-too-new',
     'The account’s very first device is exempt,',
     'The account’s very first device is meant to be exempt,', 1),
    ('acct-password-other-device',
     'Other devices are signed out after a password change.',
     'Other devices are meant to be signed out after a password change.', 1),
    ('acct-password-other-device',
     'No sign-in is attempted with the old password.',
     'No sign-in is meant to be attempted with the old password.', 1),
]

SPLIT = re.compile(r'(?=<section id=")')
ID = re.compile(r'<section id="([^"]+)"')


def stage(p):
    k = p.find('<div class="stage"')
    assert k >= 0
    depth = 0
    for m in re.finditer(r'<(/?)div\b', p[k:]):
        depth += -1 if m.group(1) else 1
        if depth == 0:
            return p[k:k + p[k:].index('>', m.start()) + 1]
    raise AssertionError('unbalanced stage')


src = open(PATH, encoding='utf-8').read()
parts = SPLIT.split(src)
ids = [ID.match(p).group(1) for p in parts[1:]]
assert len(ids) == len(set(ids)), 'duplicate section ids'
index = {i: n + 1 for n, i in enumerate(ids)}
for sid, old, new, count in EDITS:
    assert sid in index, 'no section ' + sid

# an edit is applied when its new text is there and no old text is left once the new texts are taken out (a new text may contain its old one)
def applied(sid, old, new):
    p = parts[index[sid]]
    return new in p and old not in p.replace(new, '')


if all(applied(*e[:3]) for e in EDITS):
    print('already applied: nothing to do')
    sys.exit(0)
assert not any(applied(*e[:3]) for e in EDITS), 'half applied'

out_parts = list(parts)
for sid, old, new, count in EDITS:
    p = out_parts[index[sid]]
    found = p.count(old)
    assert found == count, 'byeye batch 4: %d found, %d expected in %s: %s' % (found, count, sid, old[:80])
    out_parts[index[sid]] = p.replace(old, new)
out = ''.join(out_parts)

changed = sorted({sid for sid, o, n, c in EDITS})
new_parts = SPLIT.split(out)
assert len(new_parts) == len(parts)
assert [ID.match(p).group(1) for p in new_parts[1:]] == ids
assert new_parts[0] == parts[0]
toc = lambda s: re.findall(r'<nav class="toc".*?</nav>', s, re.S)
assert toc(out) == toc(src) and len(toc(src)) == 1
for n, (a, b) in enumerate(zip(parts, new_parts)):
    sid = ids[n - 1] if n else None
    if n and sid in changed:
        assert a != b
        if sid in PICTURE:
            assert stage(a) != stage(b), 'stage did not change in ' + sid
        else:
            assert stage(a) == stage(b), 'stage changed in a caption-only section ' + sid
    else:
        assert a == b, 'bytes changed outside the edited sections at part %d' % n
assert PICTURE <= set(changed)
assert out.count('<section id="') == src.count('<section id="') == len(ids)

if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
    print('wrote', OUT, '(%d edits in %d sections)' % (len(EDITS), len(changed)))
else:
    open(PATH, 'w', encoding='utf-8').write(out)
    print('ok: %d edits in %d sections' % (len(EDITS), len(changed)))
