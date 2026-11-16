#!/usr/bin/env python3
"""Engineer pass 10a (2026-11-17): by-eye pass over the 40 worst changed-not-re-viewed Engineer frames (rank-engineer-10). Compared with the real app (read only,
orbyn-dev/orbyn-engineering origin/main: web/src/features/settings/secrets/ProjectsOffDialog.tsx and PatternDialog.tsx).

A  Secrets frames: the page is taller since pass 9 added the banner, so the "Add pattern" button at the foot was cut in half by the window edge (found by the overflow scan,
   7 of the 40 frames). The window gets 70px more height. Same class in redact-settings and redact-pattern-add (not in the 40): fixed by script only.
B  redact-off-project: the dialog drew a Project dropdown; the code's confirm dialog has none (the project is already chosen in Manage) and it has the muted line
   "Not applied yet: agents are not protected today in any project. This takes effect when hiding reaches what agents read." The dropdown goes, the line comes in.
C  redact-pattern-broad: the note used the info icon and the result line read "of the sample text above"; the code uses the warning triangle and "Of a sample of ordinary text".
D  redact-pattern-add / -error / -broad: the code opens the Add a pattern dialog with a hint sentence ("Orbyn tests a new pattern on a sample of ordinary text. ..."); drawn now.

Idempotent: python3 kit/fix_engineer_pass_10a.py edits artifacts/engineer-designs.html in place; a second run changes nothing.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
src = open(PATH, encoding='utf-8').read()
N_SECTIONS = src.count('<section id="')
CHANGED = {}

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


def rep(sec, old, new):
    """One exact replacement, asserted; already-new text is left alone."""
    if old in sec:
        if sec.count(old) != 1:
            sys.exit('expected 1 copy of %r, found %d' % (old[:60], sec.count(old)))
        return sec.replace(old, new)
    return sec



HEIGHTS = {'redact-settings': (1160, 1230), 'redact-off-project': (1160, 1230), 'redact-pattern-remove': (1160, 1230), 'redact-pattern-menu': (1160, 1230),
           'redact-manage-projects': (1160, 1230), 'redact-pattern-add': (1100, 1170), 'redact-pattern-error': (1100, 1170), 'redact-pattern-broad': (1145, 1215),
           'redact-builtin-off': (1145, 1215)}


def taller(old, new):
    return lambda sec: rep(sec, '<div class="app uni has-side" style="height:%dpx">' % old, '<div class="app uni has-side" style="height:%dpx">' % new)


for sid, (old, new) in HEIGHTS.items():
    edit('A add-pattern button clipped', sid, taller(old, new))

PROJECT_FIELD = ('<div class="pd-fld"><span>Project</span><span class="sel" style="min-width:100%;justify-content:space-between">orbyn-engine'
                 '<svg class="ic sm" aria-hidden="true"><use href="#i-down"/></svg></span></div>')
NOT_APPLIED = '<p>Not applied yet: agents are not protected today in any project. This takes effect when hiding reaches what agents read.</p>'
ONLY = '<p>Only this project is affected. You can turn it back on at any time.</p>'


def off_project(sec):
    sec = rep(sec, PROJECT_FIELD, '')
    if NOT_APPLIED not in sec:
        sec = rep(sec, ONLY, ONLY + NOT_APPLIED)
    return sec


edit('B off-project dialog', 'redact-off-project', off_project)


def broad(sec):
    sec = rep(sec, '<div class="banner" style="margin:6px 0"><svg class="ic sm" aria-hidden="true"><use href="#i-info"/></svg>',
              '<div class="banner" style="margin:6px 0"><svg class="ic sm" aria-hidden="true"><use href="#i-alert"/></svg>')
    return rep(sec, '<b>Hides 13 of 13 characters</b>of the sample text above', '<b>Hides 13 of 13 characters</b>Of a sample of ordinary text')


edit('C broad note', 'redact-pattern-broad', broad)

HINT = ('<p>Orbyn tests a new pattern on a sample of ordinary text. A pattern that would hide nearly all of it gets a note with the numbers; '
        'you can still add it.</p>')
H4 = '<h4>Add a pattern</h4>'


def hint(sec):
    if HINT in sec:
        return sec
    return rep(sec, H4, H4 + HINT)


for sid in ('redact-pattern-add', 'redact-pattern-error', 'redact-pattern-broad'):
    edit('D hint sentence', sid, hint)

if src.count('<section id="') != N_SECTIONS:
    sys.exit('section count changed')
open(PATH, 'w', encoding='utf-8').write(src)
changed_all = sorted(set().union(*CHANGED.values())) if CHANGED else []
for k, v in sorted(CHANGED.items()):
    print('%-32s %3d  %s' % (k, len(v), ' '.join(sorted(v))))
print('engineer sections changed this run: %d of %d' % (len(changed_all), N_SECTIONS))
