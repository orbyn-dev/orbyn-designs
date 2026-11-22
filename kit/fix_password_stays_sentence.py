#!/usr/bin/env python3
"""Held pages: "Your password never leaves this device." -> the app's "Your password stays on this computer." (pass 107, 2026-11-22).

App: web/src/features/account/SignUpCard.tsx:239 (orbyn-engineering #1225, origin/main): "Your password stays on this computer. Orbyn checks it without ever seeing it.
We email a code to {email} next to confirm your address." Only the first sentence is changed here (the lead's sentence-only authorization for the held pages); the rest of the hint is untouched.
The sentence sits in the PICTURE (the sign-up card hint) of each frame, never in the caption:
  artifacts/account-designs.html:  su-invite-email (1)
  artifacts/planner-designs.html:  sign-up, p-signup-check-start, p-signup-check-failed, p-signup-check-too-many, p-signup-invite-email (1 each)

Idempotent: does nothing once applied. `--out-dir DIR` writes both pages to DIR and leaves the artifacts alone. Asserts exact counts per frame; every other section and the bytes outside
the six hint sentences are asserted identical; section ids and the section count are stable.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.join(os.path.dirname(HERE), 'artifacts')
OUTDIR = sys.argv[sys.argv.index('--out-dir') + 1] if '--out-dir' in sys.argv else None

OLD = 'Your password never leaves this device.'
NEW = 'Your password stays on this computer.'
PAGES = {
    'account-designs.html': ['su-invite-email'],
    'planner-designs.html': ['sign-up', 'p-signup-check-start', 'p-signup-check-failed', 'p-signup-check-too-many', 'p-signup-invite-email'],
}
SPLIT = re.compile(r'(?=<section id=")')
ID = re.compile(r'<section id="([^"]+)"')

done, results = 0, {}
for name, want in PAGES.items():
    src = open(os.path.join(ART, name), encoding='utf-8').read()
    parts = SPLIT.split(src)
    ids = [ID.match(p).group(1) for p in parts[1:]]
    assert len(ids) == len(set(ids)), 'duplicate ids in ' + name
    index = {i: n + 1 for n, i in enumerate(ids)}
    for sid in want:
        assert sid in index, 'no section %s in %s' % (sid, name)
    if src.count(OLD) == 0 and all(parts[index[s]].count(NEW) == 1 for s in want):
        done += 1
        continue
    assert src.count(OLD) == len(want) and src.count(NEW) == 0, '%s: %d old, %d new in file' % (name, src.count(OLD), src.count(NEW))
    out_parts = list(parts)
    for sid in want:
        p = out_parts[index[sid]]
        assert p.count(OLD) == 1, 'frame %s: %d occurrences' % (sid, p.count(OLD))
        k = p.find('<div class="stage"')
        assert k >= 0 and p.find(OLD) > k, 'sentence not in the picture of ' + sid
        out_parts[index[sid]] = p.replace(OLD, NEW)
    out = ''.join(out_parts)
    new_parts = SPLIT.split(out)
    assert len(new_parts) == len(parts) and [ID.match(p).group(1) for p in new_parts[1:]] == ids
    for n, (a, b) in enumerate(zip(parts, new_parts)):
        if n and ids[n - 1] in want:
            assert a != b and a.replace(OLD, NEW) == b
        else:
            assert a == b, 'bytes changed outside the edited frames at part %d of %s' % (n, name)
    assert out.count(OLD) == 0 and out.count(NEW) == len(want)
    results[name] = out

if not results:
    print('already applied: nothing to do')
    sys.exit(0)
assert not done, 'one page applied, the other not'
for name, out in results.items():
    open(os.path.join(OUTDIR or ART, name), 'w', encoding='utf-8').write(out)
print('ok:', ', '.join('%s (%d)' % (n, len(PAGES[n])) for n in results))
