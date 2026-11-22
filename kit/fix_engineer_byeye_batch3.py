#!/usr/bin/env python3
"""Engineer page: by-eye pass, batch 3 (2026-11-22). Six edits found by looking at the next 40 picture frames nobody had viewed
(update to acct-signup-done, the list at the end of audit/byeye-batch-2.md); audit/byeye-batch-3.md has every verdict.

Each edit is (section id, old text, new text, places) and runs only inside that section. Counts are asserted. Idempotent: does nothing once every new text is
present and no old text is left. Bytes outside the changed sections are asserted identical, the section ids (in order), the TOC and the section count too.
All edits are caption-only: the .stage of every changed section is asserted byte-identical. `--out PATH` writes to PATH and leaves the artifact alone.
Run from anywhere: python3 kit/fix_engineer_byeye_batch3.py
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None

# no edit changes a picture
PICTURE = set()

OLD_PN = ('This state is built with the device client (engine v0.2.0): the Engine already asks for proof of work and the client must handle it, '
          'but the app builds against a server without it until then.')

EDITS = [
    # acct-signin-invite-required: the note sits above the Sign in button and the link reads "Create an account with an invite" (picture and
    # SignInCard.tsx); the caption said the note is "beside Create an account".
    ('acct-signin-invite-required',
     'the sign-in card says so beside Create an account, so no one',
     'the sign-in card says so in a note above Sign in, and the link reads \u201cCreate an account with an invite\u201d, so no one', 1),
    # acct-signin-network: the caption quoted a shorter message than the picture and the app (NETWORK_TEXT in problem.ts).
    ('acct-signin-network',
     '\u201cCouldn\u2019t reach Orbyn. Nothing was changed.\u201d with Try again.',
     '\u201cCouldn\u2019t reach Orbyn. Check your connection and try again. Nothing was changed.\u201d with Try again.', 1),
    # acct-signup-password-network: the picture and the app (NOT_SENT_TEXT) end "Nothing was sent."; the caption said the wording is the sign-in one.
    ('acct-signup-password-network',
     'The wording is the one drawn for sign-in (acct-signin-network).',
     'The wording is the one drawn for sign-in (acct-signin-network), ending \u201cNothing was sent.\u201d in place of \u201cNothing was changed.\u201d', 1),
    # acct-signup-check / -check-failed / -too-many: the caption said the state waits for engine v0.2.0 and that the client must handle proof of work.
    # The app pins engine-v0.2.4, whose device client solves the proof of work inside the client (docs/account.md); that client is unselected while sign-in is off.
    ('acct-signup-check',
     OLD_PN,
     'The Engine device client the app pins (engine-v0.2.4) solves the proof of work itself, so the app only shows the wait; that client is not selected while sign-in is off (docs/account.md).', 1),
    ('acct-signup-check-failed',
     OLD_PN,
     'The pinned Engine device client (engine-v0.2.4) solves the proof of work itself and can fail to finish it; that client is not selected while sign-in is off (docs/account.md).', 1),
    ('acct-signup-too-many',
     OLD_PN,
     'The retry time comes from the pinned Engine device client (engine-v0.2.4), which reports a rate limit with a retry time (docs/account.md); that client is not selected while sign-in is off.', 1),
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
if all((not o) and n for o, n in state):
    print('already applied: nothing to do')
    sys.exit(0)

out_parts = list(parts)
for sid, old, new, count in EDITS:
    p = out_parts[index[sid]]
    found = p.count(old)
    assert found == count, 'byeye batch 3: %d found, %d expected in %s: %s' % (found, count, sid, old[:80])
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
