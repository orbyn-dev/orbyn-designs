#!/usr/bin/env python3
"""Engineer page: Account wording, pass 105 (2026-11-22). Lead rulings on the held Account frames: wording only, no relabel (Planned pills and
"account is off in this beta build" stay). audit/pass-105-account-wording.md has before/after per id.

Each edit is (section id, old text, new text, places) and runs only inside that section. Counts are asserted. Idempotent: does nothing once every new text is
present and no old text is left. Bytes outside the changed sections are asserted identical, the section ids (in order), the TOC and the section count too.
All edits are caption-only: the .stage of every changed section is asserted byte-identical. `--out PATH` writes to PATH and leaves the artifact alone.
Run from anywhere: python3 kit/fix_engineer_account_wording.py
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None

# one edit changes a picture: the sentence in the account frame's signed-out sign-in card
PICTURE = {'account'}

EDITS = [
    # (1) docs/account.md: check_invite spends nothing; the pending sign-up is not live until the emailed code is verified. The picture says nothing about when the invite is used.
    ('acct-signup-invite',
     'The code is checked here without being spent; it is used when the account is created.',
     'The code is checked here without being spent; it is used when the emailed code is verified.', 1),
    # (2) unverifiable against code: design intent, not a promise
    ('acct-signup-code-resent',
     'The field is empty and the old code no longer works. Resend is available again after a minute, so no one can send codes in a stream.',
     'The field is empty, and the old code is meant to stop working. Resend is meant to be available again only after a minute, so no one can send codes in a stream.', 1),
    # the same absolute line is drawn in the dialog and is the app string (ConnectDialogs.tsx); the picture stays, the caption says what it is
    ('acct-connect-progress',
     'There is no Cancel.',
     'There is no Cancel. The dialog line \u201cNothing on this computer is deleted.\u201d is the design\u2019s intent, not a guarantee checked against the code.', 1),
    # (3) picture of the account frame (Use a passkey line) and the same claim in one caption
    ('account',
     'Optional. Engineering works fully without an account.',
     'Optional. Engineering is meant to work without an account.', 1),
    ('acct-signin-network',
     'Engineering stays fully usable without an account.',
     'Engineering is meant to stay usable without an account.', 1),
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

state = []
for sid, old, new, count in EDITS:
    p = parts[index[sid]]
    state.append((old in p, new in p))
if all(n for o, n in state):
    print('already applied: nothing to do')
    sys.exit(0)

out_parts = list(parts)
for sid, old, new, count in EDITS:
    p = out_parts[index[sid]]
    found = p.count(old)
    assert found == count, 'account wording: %d found, %d expected in %s: %s' % (found, count, sid, old[:80])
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
            assert stage(a) != stage(b)
        else:
            assert stage(a) == stage(b), 'stage changed in a caption-only section ' + sid
    else:
        assert a == b, 'bytes changed outside the edited sections at part %d' % n
assert out.count('<section id="') == src.count('<section id="') == len(ids)

if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
    print('wrote', OUT, '(%d edits in %d sections)' % (len(EDITS), len(changed)))
else:
    open(PATH, 'w', encoding='utf-8').write(out)
    print('ok: %d edits in %d sections' % (len(EDITS), len(changed)))
