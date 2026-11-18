#!/usr/bin/env python3
"""Sweep (2026-11-18): the Changes header pair shows the thread branch, not origin/main.

App (read only, orbyn-dev/orbyn-engineering origin/main, web/src/features/panels/diff/ChangesHeader.tsx + DiffPanel.tsx): the pair is
"<base> -> <head>" where head = the branch the thread's worktree is on (branches.data.find(current)), base = the picked base (main). aria-label is
"Compare <base> to <head>". Turn and Commit scopes draw their own pair ("turn 1 -> turn 2", "a3f9c21^ -> a3f9c21"); those frames are already right and are not touched.
The open thread of the Engineer frames is "Fix login redirect" on fix/login, so the head is fix/login; the one exception is attention-toast, whose open thread
is "Project icon picker" on feat/icons (its header says so; the toast is about the other thread), so its pair head is feat/icons. One name per frame.

Idempotent: python3 kit/fix_engineer_pair_head.py edits artifacts/{engineer-designs,components,crew-motion}.html in place; a second run changes nothing.
Writes audit/sweep-ids-pair.json (the changed section ids, per artifact).
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HEAD = 'fix/login'
BY_FRAME = {'attention-toast': 'feat/icons'}  # open thread differs from the default
OLD = 'origin/main'
EXPECT = {  # artifact -> (frames, occurrences) found in the first run
    'engineer-designs': (109, 219),
    'components': (1, 2),
    'crew-motion': (1, 2),
}


def rules(head):  # every rule is an exact string
    return [
        ('aria-label="Compare main to origin/main"', 'aria-label="Compare main to %s"' % head),
        ('<span class="mono">origin/main</span>', '<span class="mono">%s</span>' % head),
        ('\u201cmain \u2192 origin/main\u201d', '\u201cmain \u2192 %s\u201d' % head),
    ]


report = {}
for name, (frames_n, occ_n) in EXPECT.items():
    path = os.path.join(ROOT, 'artifacts', name + '.html')
    src = open(path, encoding='utf-8').read()
    changed = []
    occ = 0
    out = []
    pos = 0
    for m in re.finditer(r'<section id="([^"]+)".*?</section>', src, re.S):
        sec = m.group(0)
        new = sec
        if OLD in sec:
            for old, rep in rules(BY_FRAME.get(m.group(1), HEAD)):
                new = new.replace(old, rep)
            if OLD in new:
                sys.exit('%s: %s still has %s after the rules' % (name, m.group(1), OLD))
            occ += sec.count(OLD)
            changed.append(m.group(1))
        out.append(src[pos:m.start()])
        out.append(new)
        pos = m.end()
    out.append(src[pos:])
    new_src = ''.join(out)
    if OLD in new_src:
        sys.exit('%s: %s left outside the sections' % (name, OLD))
    if changed and (len(changed), occ) != (frames_n, occ_n):
        sys.exit('%s: expected %d frames / %d occurrences, found %d / %d' % (name, frames_n, occ_n, len(changed), occ))
    if changed:
        open(path, 'w', encoding='utf-8').write(new_src)
    report[name] = changed
    print('%-18s frames changed %3d  occurrences %3d' % (name, len(changed), occ))

ids_path = os.path.join(ROOT, 'audit', 'sweep-ids-pair.json')
if any(report.values()) or not os.path.exists(ids_path):
    if any(report.values()):
        json.dump(report, open(ids_path, 'w'), indent=1)
        open(ids_path, 'a').write('\n')
