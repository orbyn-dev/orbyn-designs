#!/usr/bin/env python3
"""Engineer page: by-eye pass, batch 2 (2026-11-22). Seven edits found by looking at 40 more picture frames nobody had viewed
(the next 40 of the list in audit/byeye-batch-1.md) and at two frames batch 1 named; audit/byeye-batch-2.md has every verdict.

Each edit is (section id, old text, new text, places) and runs only inside that section. Counts are asserted. Idempotent: does nothing once every new text is
present and no old text is left. Bytes outside the changed sections are asserted identical, the section ids (in order), the TOC and the section count too.
Six edits are caption-only: the .stage of those sections is asserted byte-identical. `--out PATH` writes to PATH and leaves the artifact alone.
Run from anywhere: python3 kit/fix_engineer_byeye_batch2.py
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None

# the one edit that changes a picture
PICTURE = {'english-engine'}

EDITS = [
    # snapshot-capturing: the caption lost a comma and the sentence did not read ("so for the moment it takes the draft shows a chip").
    ('snapshot-capturing',
     'so for the moment it takes the draft shows a chip that says what is being read.',
     'so for the time it takes, the draft shows a chip that says what is being read.', 1),
    # input-single: the switch above the line has three choices (Shell, Engine, Suggest); the caption named two.
    ('input-single',
     'The Shell / Engine switch above the line',
     'The Shell / Engine / Suggest switch above the line', 1),
    # english-engine: the head named Sonnet 5.5 as "this thread" while the composer of the same thread says Opus 5.5.
    ('english-engine',
     'Claude Code · Sonnet 5.5 · this thread',
     'Claude Code · Opus 5.5 · this thread', 1),
    # english-signedout / english-offline: the captions said Engine shows a lock / is locked; the pictures draw no lock (the switch is unchanged, the head
    # and the note say it) and the app does not lock the switch either (route.ts: the line is "not sent", the switch stays).
    ('english-signedout',
     'If the thread’s engine is not signed in, Engine shows a lock and cannot be chosen.',
     'If the thread’s engine is not signed in, the head says so and the note says Engine is off.', 1),
    ('english-offline',
     'When the engine cannot be reached, Engine is locked for now and says why, with Try again.',
     'When the engine cannot be reached, the head says it is offline and the note says it will not be asked now, with Try again.', 1),
    # the two narrow frames are drawn in a 560 px window; their captions said 640 px (named in audit/byeye-batch-1.md).
    ('host-picker-narrow',
     'In a 640 px window the left bar is folded',
     'In a 560 px window the left bar is folded', 1),
    ('scopes-narrow',
     'In a 640 px window the left bar is folded',
     'In a 560 px window the left bar is folded', 1),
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
    assert found == count, 'byeye batch 2: %d found, %d expected in %s: %s' % (found, count, sid, old[:80])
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
