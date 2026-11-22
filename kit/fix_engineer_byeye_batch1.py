#!/usr/bin/env python3
"""Engineer page: by-eye pass, batch 1 (2026-11-22). Seven edits found by looking at the first 40 picture frames of the two sweeps
(claims sweep 2 #419, after-the-beta vocabulary #432) that nobody had viewed; audit/byeye-batch-1.md has every verdict.

Each edit is (section id, old text, new text, places) and runs only inside that section. Counts are asserted. Idempotent: does nothing once every new text is
present and no old text is left. Bytes outside the changed sections are asserted identical, and so are the section ids (in order), the TOC and the section count.
`--out PATH` writes to PATH and leaves the artifact alone. Run from anywhere: python3 kit/fix_engineer_byeye_batch1.py
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None

EDITS = [
    # runpage-copied: the same sentence stood twice in the caption (the claims sweep left both), and "nothing can be posted to the wrong place" promised
    # what only the person's own paste decides.
    ('runpage-copied',
     'When a file was saved it says “Run page saved on this device”, with no path. The PR comment carries no local file path',
     'The PR comment carries no local file path', 1),
    ('runpage-copied',
     'so nothing is sent and nothing can be posted to the wrong place.',
     'so Orbyn sends nothing and posts nothing to the wrong place.', 1),
    # runpage-publish-menu: the picture says "Included." (the sweep took "Always" out); the caption still promised "always".
    ('runpage-publish-menu',
     'The result is always included.',
     'The result is included and locked.', 1),
    # enginehost-keychain-saved: the picture says "It goes to Cursor." (the sweep took "only" out); the caption still said no other service sees the key.
    ('enginehost-keychain-saved',
     'The engine uses the key for its own requests; the key reaches no other service.',
     'The engine uses the key for its own requests.', 1),
    # the two narrow frames are drawn in a 560 px window; their captions said 640 px (a copy of the 640 px frames' sentence).
    ('updateall-narrow',
     'At 640 px the dialog is 360 px wide,',
     'In a 560 px window the dialog is 360 px wide,', 1),
    ('update-tracks-narrow',
     'In a 640 px window the left bar is folded',
     'In a 560 px window the left bar is folded', 1),
    # update-tracks-narrow: the app says "Tested releases. Recommended." (Maintenance.tsx:478, MaintenanceStates.test.tsx:150) and the wide frame draws it;
    # the narrow one had lost "Recommended."
    ('update-tracks-narrow',
     '<b>Stable</b><small>Tested releases.</small>',
     '<b>Stable</b><small>Tested releases. Recommended.</small>', 1),
]

SPLIT = re.compile(r'(?=<section id=")')
ID = re.compile(r'<section id="([^"]+)"')

src = open(PATH, encoding='utf-8').read()
parts = SPLIT.split(src)
ids = [ID.match(p).group(1) for p in parts[1:]]
assert len(ids) == len(set(ids)), 'duplicate section ids'
index = {i: n + 1 for n, i in enumerate(ids)}
for sid, old, new, count in EDITS:
    assert sid in index, 'no section ' + sid

# already applied: every old text gone from its section and every new text there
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
    assert found == count, 'byeye batch 1: %d found, %d expected in %s: %s' % (found, count, sid, old[:80])
    out_parts[index[sid]] = p.replace(old, new)
out = ''.join(out_parts)

# stability: same ids in order, same TOC, same screen count, bytes outside the changed sections identical
changed = sorted({sid for sid, o, n, c in EDITS})
new_parts = SPLIT.split(out)
assert len(new_parts) == len(parts)
assert [ID.match(p).group(1) for p in new_parts[1:]] == ids
assert new_parts[0] == parts[0]
toc = lambda s: re.findall(r'<nav class="toc".*?</nav>', s, re.S)
assert toc(out) == toc(src) and len(toc(src)) == 1
for n, (a, b) in enumerate(zip(parts, new_parts)):
    if n and ids[n - 1] in changed:
        assert a != b
    else:
        assert a == b, 'bytes changed outside the edited sections at part %d' % n
assert out.count('<section id="') == src.count('<section id="') == len(ids)

if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
    print('wrote', OUT, '(%d edits in %d sections)' % (len(EDITS), len(changed)))
else:
    open(PATH, 'w', encoding='utf-8').write(out)
    print('ok: %d edits in %d sections' % (len(EDITS), len(changed)))
