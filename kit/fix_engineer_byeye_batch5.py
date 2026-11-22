#!/usr/bin/env python3
"""Engineer page: by-eye pass, batch 5 (2026-11-22). Edits found by looking at the last 35 non-deferred picture frames nobody had viewed
(sync-paused-reason-protection to pb-k26-unavailable, the list at the end of audit/byeye-batch-4.md); audit/byeye-batch-5.md has every verdict.

Each edit is (section id, old text, new text, places) and runs only inside that section. Counts are asserted. Idempotent: does nothing once every new text is
present and no old text is left. Bytes outside the changed sections are asserted identical, the section ids (in order), the TOC and the section count too.
Five sections change a picture (PICTURE below: Sign out buttons drawn red as the app draws them, one button no longer dimmed); every other edit is caption-only and the
.stage of its section is asserted byte-identical. `--out PATH` writes to PATH and leaves the artifact alone.
Run from anywhere: python3 kit/fix_engineer_byeye_batch5.py
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None

# sections whose picture changes (stage must differ); every other edited section keeps its stage byte for byte
PICTURE = {'signout-everywhere', 'signout-offline', 'signout-with-unsynced', 'signout-sync-failed', 'signout-everywhere-blocked'}

EDITS = [
    # ---- pictures: the app's destructive buttons are tone="danger" (SignOutDialogs.tsx), drawn red like signout-confirm already does ----
    ('signout-everywhere', '<span class="btn">Sign out everywhere</span>', '<span class="danger">Sign out everywhere</span>', 1),
    ('signout-offline', '<span class="btn">Sign out</span>', '<span class="danger">Sign out</span>', 1),
    ('signout-with-unsynced', '<span class="btn">Sign out</span>', '<span class="danger">Sign out</span>', 1),
    ('signout-sync-failed', '<span class="btn">Sign out, keep changes</span>', '<span class="danger">Sign out, keep changes</span>', 1),
    # the app only disables the row's button while the account read is stale (SignedInPage.tsx: disabled={stale}), so it is pressable while deletion is scheduled
    ('signout-everywhere-blocked', '<span class="ghost dis">Sign out everywhere…</span>', '<span class="ghost">Sign out everywhere…</span>', 1),
    ('signout-everywhere-blocked', 'The row is off and says why, and the dialog explains', 'The row says why, stays pressable as in the app, and the dialog explains', 1),
    # ---- label: the mark on the About update card, the update pill and the dialog row is built (AboutSection.tsx LogoTile 40, Updates.tsx LogoTile 28 and Logo 16) ----
    ('logo-cards', '<span class="sbb-label">Planned</span>', '<span class="sbb-label">Beta</span>', 1),
    # ---- caption vs picture: the waiting line fits beside the call at 640 px ----
    ('codemode-paused-narrow', 'The waiting line wraps under the call number.', 'The waiting line still fits beside the call number at this width.', 1),
    # ---- Planned, no UI in web/src: absolute behaviour words softened to design intent (lead ruling) ----
    ('sync-conflict', 'A conflict is shown only when', 'A conflict is meant to be shown only when', 1),
    ('sync-conflict-resolved', 'Undo puts the other value back.', 'Undo is meant to put the other value back.', 1),
    ('pair-phone', 'both screens show the same six digits before anything is trusted', 'both screens are meant to show the same six digits before anything is trusted', 1),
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
    assert found == count, 'byeye batch 5: %d found, %d expected in %s: %s' % (found, count, sid, old[:80])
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
