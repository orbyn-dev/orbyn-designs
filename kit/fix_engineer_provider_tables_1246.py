#!/usr/bin/env python3
"""Engineer page: every Providers-table frame drawn to the In use track of 88 px (orbyn-engineering #1246, audit/pass-116-provider-tables-1246.md; code decides).

App read only (`git show origin/main:<path>`, clone HEAD never moved), origin/main 17b32844d (#1246 merge; feature commit 2b6fbc859):
web/src/features/settings/settingsDesign.css and web/src/styles/providerTable.test.ts. `.set-tbl.prov` is `28px minmax(120px, 1fr) 90px minmax(130px, auto) 60px 88px` (In use was 72);
below 800 px of table width Version is hidden and the grid is `28px minmax(120px, 1fr) minmax(130px, auto) 60px 88px`. Fixed tracks with Version 28 + 90 + 60 + 88 = 266, Status min 130, five 12 px gaps
= 60, 8 px padding = 464, so the name is 336 px at 800 px (was 352). Without Version: 28 + 60 + 88 = 176 + four gaps 48 + 8 = 232, so at 528 px the name is 166 px beside a Status of 130 px (was 182).
The 800 px threshold is unchanged (the settings body caps the table at 864 px).

Picture (16 sections, every one that draws the table with `minmax(130px,auto) 60px 72px`): the In use track 72 -> 88 px in every row template (header row included). Nothing else in a stage changes:
the Not selected pill was already 85.09 px wide in the frame (the design's .st at 11.5px), which is what the app measures (85.1 px), so it now sits inside its 88 px cell (2.9 px spare) and no longer runs
past the row edge. Frame heights are unchanged: rows wrap a little more at the narrower name column, and every frame keeps at least 20 px below its last line (measured in headless Chrome).
Captions: the tracks sentence (In use 88, name 379 px in the 843 px wide frames, 336 px at exactly 800 px), the narrow budget and measured name/Status widths, and the sentence about the pill running
about 9 px past the row edge (replaced by the fit). Beta/Planned labels and h2 unchanged. Other stages with a provider list in another layout (s-providers, enginehost-*, engine-new-*, updateall-*) are untouched.

Idempotent: does nothing once applied. `--out PATH` writes to PATH and leaves the artifact alone. Counts asserted; bytes outside the changed sections identical; ids, section count and TOC stable.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None

WIDE = ['provider-list', 'provider-list-more', 'provider-extras', 'engine-acp-list-ready', 'engine-acp-list-only-ready', 'engine-acp-list-signed-out',
        'engine-acp-list-not-installed', 'engine-acp-list-failed', 'acp-status-list-mixed', 'claude-path-providers-list']
NARROW = ['provider-list-narrow', 'engine-acp-list-ready-narrow', 'engine-acp-list-failed-narrow', 'acp-status-list-not-installed-narrow', 'acp-status-list-signed-out-narrow',
          'claude-path-providers-list-narrow']
ALL = WIDE + NARROW
# rows per section whose template carries the In use track (header row included): asserted
ROWS = {'provider-list': 8, 'provider-list-more': 6, 'provider-extras': 7, 'engine-acp-list-ready': 8, 'engine-acp-list-only-ready': 7, 'engine-acp-list-signed-out': 8,
        'engine-acp-list-not-installed': 8, 'engine-acp-list-failed': 8, 'acp-status-list-mixed': 7, 'claude-path-providers-list': 8,
        'provider-list-narrow': 8, 'engine-acp-list-ready-narrow': 8, 'engine-acp-list-failed-narrow': 4, 'acp-status-list-not-installed-narrow': 7,
        'acp-status-list-signed-out-narrow': 7, 'claude-path-providers-list-narrow': 8}
OLD_T, NEW_T = 'minmax(130px,auto) 60px 72px', 'minmax(130px,auto) 60px 88px'

# captions: (sections, old, new); every pair must match exactly once in each section's caption
TRACKS_OLD = 'Edit 60, In use 72, five 12 px gaps and 8 px of row padding, which leaves the name 395 px here (352 px at exactly 800 px).'
TRACKS_NEW = ('Edit 60, In use 88 (orbyn-engineering #1246: the track holds the Not selected pill), five 12 px gaps and 8 px of row padding, '
              'which leaves the name 379 px here (336 px at exactly 800 px).')
TRACKS_IN = ['provider-list', 'provider-list-more', 'provider-extras', 'engine-acp-list-ready', 'engine-acp-list-only-ready', 'engine-acp-list-signed-out',
             'engine-acp-list-not-installed', 'engine-acp-list-failed', 'acp-status-list-mixed']

PILL_OLD = 'The pill is drawn at its own width (the app gives it no more), wider than the 72 px In use track, so it runs about 9 px past the row’s edge, inside the frame.'
PILL_NEW = 'The pill is 85 px wide (measured in the running app) in the 88 px In use cell (orbyn-engineering #1246), so it sits inside the cell.'
PILL_IN = ['provider-list', 'provider-list-narrow', 'claude-path-providers-list', 'claude-path-providers-list-narrow']

LEFT_OLD = 'Edit (60 px) and In use (72 px), with 12 px gaps.'
LEFT_NEW = 'Edit (60 px) and In use (88 px; orbyn-engineering #1246), with 12 px gaps.'
MEAS_OLD = ('so the table is 528 px, and measured with the app’s own CSS in headless Chrome the name column is 182 px beside one pill, 142 px beside Ready and Not verified (Status 170 px) '
            'and 120 px beside three pills (Status 192 px); a row is 38 px tall with one short line and about 75 to 95 px with three pills and a sentence under the name.')
MEAS_NEW = ('so the table is 528 px in the app (527 px measured in the frame). The fixed tracks are 28 + 60 + 88 = 176 px, with four 12 px gaps and 8 px of row padding, so the name gets 166 px '
            'beside a Status at its 130 px minimum. Measured in the frame: the name column is 165 px beside one pill, 128 px beside Ready and Not verified (Status 167 px) and 120 px beside three pills '
            '(Status 175 px); a row is 44 to 67 px tall with a short line and 85 to 119 px where a sentence or the Claude path link sits under the name.')
NARROW_IN = ['provider-list-narrow', 'engine-acp-list-ready-narrow', 'engine-acp-list-failed-narrow', 'acp-status-list-not-installed-narrow', 'acp-status-list-signed-out-narrow']

CAPS = [(TRACKS_IN, TRACKS_OLD, TRACKS_NEW), (PILL_IN, PILL_OLD, PILL_NEW), (NARROW_IN, LEFT_OLD, LEFT_NEW), (NARROW_IN, MEAS_OLD, MEAS_NEW)]

SPLIT = re.compile(r'(?=<section id=")')
ID = re.compile(r'<section id="([^"]+)"')
TOC = re.compile(r'<a href="#([^"]+)"')


def split_stage(p):
    k = p.find('<div class="stage"')
    assert k >= 0
    return p[:k], p[k:]


def h2(p):
    return re.search(r'<h2>.*?</h2>', p, re.S).group(0)


src = open(PATH, encoding='utf-8').read()
parts = SPLIT.split(src)
ids = [ID.match(p).group(1) for p in parts[1:]]
assert len(ids) == len(set(ids)), 'duplicate section ids'
index = {i: n + 1 for n, i in enumerate(ids)}
for sid in ALL:
    assert sid in index, 'no section ' + sid

if all(split_stage(parts[index[s]])[1].count(OLD_T) == 0 and split_stage(parts[index[s]])[1].count(NEW_T) == ROWS[s] for s in ALL):
    for sections, old, new in CAPS:
        for s in sections:
            cap = split_stage(parts[index[s]])[0]
            assert cap.count(new) == 1 and old not in cap, 'half applied: ' + s
    print('already applied: nothing to do')
    sys.exit(0)

out_parts = list(parts)
for sid in ALL:
    cap, stage = split_stage(parts[index[sid]])
    assert stage.count(OLD_T) == ROWS[sid], '%s: %d templates, expected %d' % (sid, stage.count(OLD_T), ROWS[sid])
    assert stage.count('60px 72px') == ROWS[sid] and NEW_T not in stage
    assert stage.count('Not selected') == (1 if sid in PILL_IN else 0)
    new_stage = stage.replace(OLD_T, NEW_T)
    assert new_stage.replace(NEW_T, OLD_T) == stage, 'stage edit is not reversible: ' + sid
    out_parts[index[sid]] = cap + new_stage
for sections, old, new in CAPS:
    for sid in sections:
        cap, stage = split_stage(out_parts[index[sid]])
        assert cap.count(old) == 1, '%s: %d of %r' % (sid, cap.count(old), old[:60])
        out_parts[index[sid]] = cap.replace(old, new) + stage

out = ''.join(out_parts)
new_parts = SPLIT.split(out)
assert len(new_parts) == len(parts) and [ID.match(p).group(1) for p in new_parts[1:]] == ids
assert new_parts[0] == parts[0]
for n, (a, b) in enumerate(zip(parts, new_parts)):
    if not n:
        continue
    sid = ids[n - 1]
    if sid in ALL:
        assert a != b and h2(a) == h2(b), 'h2 or no change: ' + sid
        assert re.search(r'<app|class="app[^"]*" style="[^"]*"', a).group(0) == re.search(r'<app|class="app[^"]*" style="[^"]*"', b).group(0), 'frame size changed: ' + sid
    else:
        assert a == b, 'bytes changed outside the edited sections at ' + sid
assert out.count('<section id="') == src.count('<section id="') == len(ids)
assert TOC.findall(out) == TOC.findall(src)
for sid in ALL:
    cap, stage = split_stage(out_parts[index[sid]])
    assert '60px 72px' not in stage and 'past the row' not in cap and '395 px' not in cap and '182 px beside' not in cap and 'In use (72 px)' not in cap

if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
    print('wrote', OUT, '(%d sections)' % len(ALL))
else:
    open(PATH, 'w', encoding='utf-8').write(out)
    print('ok: %d sections, %d row templates' % (len(ALL), sum(ROWS.values())))
