#!/usr/bin/env python3
"""Engineer pass 11g (2026-11-17): by-eye pass over the next 40 unseen frames of the worst-first ranking (rank-engineer-10), Light, Dark and Dim.
Compared with the real app (read only, orbyn-dev/orbyn-engineering origin/main: web/src/features/settings/providers/ProviderDetail.tsx,
ProviderModels.test.tsx, Providers.tsx).

A  s-x-provider-detail-update (by eye) and s-x-provider-detail (same text, scripted): the Remove row said "Removes this instance from Orbyn. Its sign-in and
   sessions stay with the CLI."; ProviderDetail.tsx says "Removes this engine from Orbyn. Its sign-in and sessions stay with the engine." (and
   ProviderModels.test.tsx asserts it).
B  updateall-offline (by eye): the offline banner said "Versions are from the last check at 09:12."; Providers.tsx says "Versions and sign-ins are from the last
   check at HH:MM." (s-x-provider-states already has it).

Idempotent: python3 kit/fix_engineer_pass_11g.py edits artifacts/engineer-designs.html in place; a second run changes nothing.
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



REMOVE_OLD = 'Removes this instance from Orbyn. Its sign-in and sessions stay with the CLI.'
REMOVE_NEW = 'Removes this engine from Orbyn. Its sign-in and sessions stay with the engine.'
edit('A Remove row', 's-x-provider-detail-update', lambda sec: rep(sec, REMOVE_OLD, REMOVE_NEW))
edit('A Remove row (scripted)', 's-x-provider-detail', lambda sec: rep(sec, REMOVE_OLD, REMOVE_NEW))

edit('B offline banner', 'updateall-offline',
     lambda sec: rep(sec, 'Versions are from the last check at 09:12.', 'Versions and sign-ins are from the last check at 09:12.'))

if src.count('<section id="') != N_SECTIONS:
    sys.exit('section count changed')
open(PATH, 'w', encoding='utf-8').write(src)
changed_all = sorted(set().union(*CHANGED.values())) if CHANGED else []
for k, v in sorted(CHANGED.items()):
    print('%-32s %3d  %s' % (k, len(v), ' '.join(sorted(v))))
print('engineer sections changed this run: %d of %d' % (len(changed_all), N_SECTIONS))
