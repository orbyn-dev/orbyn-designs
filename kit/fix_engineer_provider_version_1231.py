#!/usr/bin/env python3
"""Engineer page: the Providers table shows Version from 800 px of table width (orbyn-engineering #1231, pass 107, 2026-11-22; code decides).

App (origin/main 48bc9228a, web/src/features/settings/settingsDesign.css): `.set-tbl.prov` is a container; `@container (max-width: 799px)` drops the Version column (grid
28px minmax(120px,1fr) minmax(130px,auto) 60px 72px); above it the grid is 28px minmax(120px,1fr) 90px minmax(130px,auto) 60px 72px. The settings body is at most 864 px (920 px less 28 px of padding on
each side), so the table never exceeds 864 px. With Version: fixed 28+90+60+72 = 250, Status min 130, five 12 px gaps = 60, 8 px row padding = 448, so the name gets 352 px at 800 px.

Wide frames (9, caption only, picture unchanged): the pass-106 note ("the app shows Version at no window width") is replaced by the true one. Measured in headless Chrome on the frame itself:
table 843 px (window 1160, sidebar closed: 260 px settings navigation, 899 px body, 28 px padding each side), columns 28 / 395 / 90 / 130 / 60 / 72, 12 px gaps, 4 px row padding: the app's tracks
(name 844 - 8 - 250 - 60 - 130 = 396) to within 1 px, so no picture change. Narrow frames (5): "900 px" -> 799 px / 800 px (their 527 px table is still below 800 px and stays without Version).
Beta stays on all 14 frames.

Idempotent: does nothing once applied. `--out PATH` writes to PATH and leaves the artifact alone. Counts asserted; bytes outside the changed sections identical; stage of every changed section
asserted byte-identical; ids, section count and TOC stable.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None

OLD_WIDE = ('The six columns, Version included, are the wide arrangement of the table: the app hides Version when the table is 900 px wide or less (orbyn-engineering #1222, settingsDesign.css). '
            'The table is the settings body less 28 px of padding on each side, and the settings body is capped at 920 px (pages.css), so the table is never wider than 864 px, '
            'at a window of 1240 px, 1600 px or 2400 px alike (computed from the CSS and measured with it in headless Chrome). As built, the app shows Version at no window width: '
            'this frame draws the six columns the app does not show today, and provider-list-narrow draws the table as the app draws it.')
NEW_WIDE = ('The six columns, Version included, are what the app draws from 800 px of table width: Version is hidden at 799 px and less (orbyn-engineering #1231, settingsDesign.css). '
            'The frame is the 1160 px window with the sidebar closed: 260 px of settings navigation leave a settings body of about 900 px, less 28 px of padding on each side, so the table is about 844 px '
            '(843 px measured in the frame), above the 800 px threshold. The settings body is capped at 920 px, so the table is never wider than 864 px (a window of 1180 px or more with the sidebar closed), '
            'and Version shows from a window of about 1116 px. The tracks are the app’s: mark 28 px, Version 90, Status at least 130, Edit 60, In use 72, five 12 px gaps and 8 px of row padding, '
            'which leaves the name 395 px here (352 px at exactly 800 px). provider-list-narrow draws the table below 800 px.')
WIDE = ['provider-list', 'provider-list-more', 'provider-extras', 'engine-acp-list-ready', 'engine-acp-list-only-ready', 'engine-acp-list-signed-out',
        'engine-acp-list-not-installed', 'engine-acp-list-failed', 'acp-status-list-mixed']

OLD_NARROW = 'at 900 px or less of its own width the Version column is hidden in the header row and in every row'
NEW_NARROW = 'at 799 px or less of its own width the Version column is hidden in the header row and in every row (it shows again from 800 px; orbyn-engineering #1231)'
NARROW = ['provider-list-narrow', 'engine-acp-list-ready-narrow', 'engine-acp-list-failed-narrow', 'acp-status-list-not-installed-narrow', 'acp-status-list-signed-out-narrow']
OLD_LEAD = 'The Providers table is built and drawn as the app draws it below 900 px.'
NEW_LEAD = 'The Providers table is built and drawn as the app draws it below 800 px.'

EDITS = [(s, OLD_WIDE, NEW_WIDE) for s in WIDE] + [(s, OLD_NARROW, NEW_NARROW) for s in NARROW] + [('engine-acp-list-failed-narrow', OLD_LEAD, NEW_LEAD)]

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
for sid, old, new in EDITS:
    assert sid in index, 'no section ' + sid

if all(parts[index[s]].count(n) == 1 and o not in parts[index[s]] for s, o, n in EDITS):
    print('already applied: nothing to do')
    sys.exit(0)

out_parts = list(parts)
for sid, old, new in EDITS:
    p = out_parts[index[sid]]
    assert p.count(old) == 1, 'provider version 1231: %d found in %s: %s' % (p.count(old), sid, old[:70])
    out_parts[index[sid]] = p.replace(old, new)
out = ''.join(out_parts)
changed = {s for s, o, n in EDITS}
new_parts = SPLIT.split(out)
assert len(new_parts) == len(parts) and [ID.match(p).group(1) for p in new_parts[1:]] == ids
assert new_parts[0] == parts[0]
for n, (a, b) in enumerate(zip(parts, new_parts)):
    if not n:
        continue
    sid = ids[n - 1]
    if sid in changed:
        assert a != b and stage(a) == stage(b), 'stage changed in ' + sid
    else:
        assert a == b, 'bytes changed outside the edited sections at ' + sid
assert out.count('<section id="') == src.count('<section id="') == len(ids)
assert out.count('900 px wide or less') == 0 and out.count('900 px or less of its own width') == 0 and out.count('draws it below 900 px') == 0 and out.count('Version at no window width') == 0

if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
    print('wrote', OUT, '(%d edits in %d sections)' % (len(EDITS), len(changed)))
else:
    open(PATH, 'w', encoding='utf-8').write(out)
    print('ok: %d edits in %d sections' % (len(EDITS), len(changed)))
