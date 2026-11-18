#!/usr/bin/env python3
"""Engineer sweep (2026-11-18): the Changes scope reads "Working tree" in every frame (Products Research ruling, final).
Compared with the real app (read only, orbyn-dev/orbyn-engineering origin/main: web/src/features/panels/diff/ChangesHeader.tsx DIFF_SOURCES
{ id: "worktree", label: "Working tree" }, the scope button aria-label "Scope: Working tree", DiffPanel.tsx empty state "No changes in Working tree.").
The app has the label in exactly those places: the scope button (and its aria-label), the scope menu item, and the empty state. It has no tooltip, header or
count that carries the scope name, and no "Uncommitted" anywhere in web/src.

W1 scope button: 104 frames drew the button "Uncommitted" (aria-label "Scope: Uncommitted"); now "Working tree" (aria-label "Scope: Working tree").
W2 empty state (thread-details-empty): "No uncommitted changes" -> "No changes in Working tree." (changes-empty draws the same line already).
W3 descriptions (changes-default, changes-markdown-rendered, changes-staged): the stale scope names (Changes / Uncommitted / Latest turn) become the code's
   Working tree / Turn / Thread / Branch / Commit.
Left alone on purpose: "uncommitted changes" in the three Settings worktree-cleanup frames (s-worktrees, s-x-worktrees-cleanup, s-x-worktrees-delete): that is
the cleanup rule's own wording ("Has uncommitted work, which Git keeps"), not the scope.

String-targeted only (no frame is rebuilt), so it commutes with the pair-head sweep. Idempotent: python3 kit/fix_engineer_working_tree.py edits
artifacts/engineer-designs.html in place; a second run changes nothing.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PATH = os.path.join(ROOT, 'artifacts', 'engineer-designs.html')
src = open(PATH, encoding='utf-8').read()
N_SECTIONS = src.count('<section id="')
CHANGED = {}
COUNTS = {}

OLD_BTN = 'aria-label="Scope: Uncommitted">Uncommitted<svg'
NEW_BTN = 'aria-label="Scope: Working tree">Working tree<svg'


def span(sid):
    marker = '<section id="%s"' % sid
    if src.count(marker) != 1:
        sys.exit('section %s found %d times' % (sid, src.count(marker)))
    a = src.index(marker)
    return a, src.index('</section>', a) + len('</section>')


def edit(item, sid, fn):
    global src
    a, b = span(sid)
    sec = src[a:b]
    new = fn(sec)
    if new != sec:
        src = src[:a] + new + src[b:]
        CHANGED.setdefault(item, set()).add(sid)


def rep(sec, old, new, count=1):
    """Exact replacement, asserted; text that is already new is left alone."""
    if old in sec:
        if sec.count(old) != count:
            sys.exit('expected %d copy of %r, found %d' % (count, old[:60], sec.count(old)))
        return sec.replace(old, new)
    if new not in sec:
        sys.exit('neither old nor new text found: %r' % old[:70])
    return sec


# ---------------------------------------------------------------- W1 scope buttons
sids = [m.group(1) for m in re.finditer(r'<section id="([^"]*)"', src)]
bounds = []
for sid in sids:
    a, b = span(sid)
    bounds.append((sid, a, b))
btn_frames = [sid for sid, a, b in bounds if OLD_BTN in src[a:b]]
if btn_frames:
    if len(btn_frames) != 104:
        sys.exit('expected 104 frames with the old button, found %d' % len(btn_frames))
    for sid in btn_frames:
        edit('W1 scope button', sid, lambda sec: rep(sec, OLD_BTN, NEW_BTN, sec.count(OLD_BTN)))

# ---------------------------------------------------------------- W2 empty state
edit('W2 empty state', 'thread-details-empty',
     lambda s: rep(s, '<h4>No uncommitted changes</h4>', '<h4>No changes in Working tree.</h4>'))

# ---------------------------------------------------------------- W3 descriptions
edit('W3 descriptions', 'changes-default', lambda s: rep(
    s, '(Changes, Uncommitted, Latest turn, a Turn or a Commit)', '(Working tree, Turn, Thread, Branch or Commit)'))
edit('W3 descriptions', 'changes-markdown-rendered', lambda s: rep(
    s, 'Rendered is offered in the Uncommitted scope only: it reads the working copy, so in Changes, Latest turn, Turn and Commits it could show the wrong content.',
    'Rendered is offered in the Working tree scope only: it reads the working copy, so in Turn, Thread, Branch and Commit it could show the wrong content.'))
edit('W3 descriptions', 'changes-staged', lambda s: rep(
    s, 'In the Uncommitted scope the file list', 'In the Working tree scope the file list'))

# ---------------------------------------------------------------- checks
left = [m.start() for m in re.finditer('Uncommitted', src)]
if left:
    sys.exit('Uncommitted left in %d places' % len(left))
if src.count('<section id="') != N_SECTIONS:
    sys.exit('section count changed')
n_btn = src.count(NEW_BTN)
if n_btn != 107:  # 104 changed here + changes-scope-menu, changes-empty and explorer-default, which already read Working tree
    sys.exit('expected 107 Working tree scope buttons, found %d' % n_btn)

open(PATH, 'w', encoding='utf-8').write(src)
ids = sorted(set().union(*CHANGED.values())) if CHANGED else []
for k in sorted(CHANGED):
    print('%s: %d frames' % (k, len(CHANGED[k])))
print('frames changed this run: %d' % len(ids))
if ids:
    os.makedirs(os.path.join(ROOT, 'audit'), exist_ok=True)
    out = os.path.join(ROOT, 'audit', 'sweep-ids-wt.json')
    json.dump({'page': 'engineer-designs', 'ids': ids}, open(out, 'w'), indent=1)
    open(out, 'a').write('\n')
