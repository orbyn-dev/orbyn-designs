#!/usr/bin/env python3
"""Light --green #047857 -> #046c4e (app PR #1247, web/src/styles/tokens.css `--color-green`, Light block only).

The app changed one line: Light `--color-green: #047857` -> `#046c4e`. Dark (#34d399), Dim (#6ee7b7), `--color-greenSoft`
(rgb(16 185 129 / 9%), the page's `--green-bg`) and `--color-greenSolid` (#10b981) are untouched, so nothing else moves.

Scope: artifacts/engineer-designs.html, crew-designs.html, components.html, crew-motion.html, plus the three kit sources that
feed them, so a rebuild stays consistent (kit/crew_head_pinned.html is the Crew page head that kit/crew.py reads; kit/extra.css
is the shared head; kit/eng_settings_a.py draws the Light token swatch table of the Engineer theme editor). The Engineer page is
built from a scratch source that is not in the repo, so it gets the same direct, idempotent substitution as the Crew and
Components pages. Held pages (account, notes, planner, studio, orbyn-dev, motion-designs, phase-0, planner-desktop-shell,
platform-plan) are not opened for writing.

Two needle kinds, nothing else:
  A  `.app{--green:#047857;`                       the Light token in the shared head (1 per page, 1 per kit head)
  B  swatch + value text of the Light "Green" row  (7 on the Engineer page: the theme-editor frames)
Asserts: counts before and after; every changed byte lies inside a needle (undoing the substitution gives the original bytes
back exactly); Dark/Dim rules and section ids, screen count and TOC links are identical; a second run changes nothing.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OLD, NEW = '#047857', '#046c4e'

A_OLD = '.app{--green:#047857;'
A_NEW = '.app{--green:#046c4e;'
B_OLD = 'style="background:#047857"></span><span class="tin mono" style="width:132px;">#047857</span>'
B_NEW = 'style="background:#046c4e"></span><span class="tin mono" style="width:132px;">#046c4e</span>'
PY_OLD = '("Green", "#047857")'
PY_NEW = '("Green", "#046c4e")'

# path -> {needle kind: (old, new, expected count)}
TARGETS = {
    'artifacts/engineer-designs.html': [(A_OLD, A_NEW, 1), (B_OLD, B_NEW, 7)],
    'artifacts/crew-designs.html': [(A_OLD, A_NEW, 1)],
    'artifacts/components.html': [(A_OLD, A_NEW, 1)],
    'artifacts/crew-motion.html': [(A_OLD, A_NEW, 1)],
    'kit/crew_head_pinned.html': [(A_OLD, A_NEW, 1)],
    'kit/extra.css': [(A_OLD, A_NEW, 1)],
    'kit/eng_settings_a.py': [(PY_OLD, PY_NEW, 1)],
}
DARK_RULE = re.compile(r'\.app\[data-th="(?:dark|dim)"\]\{[^}]*\}')
SEC_ID = re.compile(r'<section[^>]*\bid="([^"]+)"')
TOC = re.compile(r'<a [^>]*href="#([^"]+)"')


def one(rel, needles):
    path = os.path.join(ROOT, rel)
    with open(path, encoding='utf-8', newline='') as f:
        s = f.read()
    n_old_total, n_new_total = s.count(OLD), s.count(NEW)
    expect = sum(c * o.count(OLD) for o, _, c in needles)   # hex occurrences, not needles
    if n_old_total == 0 and n_new_total == expect:
        return rel, 'already done', 0
    assert n_new_total == 0, (rel, 'new hex already present before the change', n_new_total)
    assert n_old_total == expect, (rel, 'old hex count', n_old_total, 'expected', expect)
    out = s
    for old, new, cnt in needles:
        assert out.count(old) == cnt, (rel, old, out.count(old), cnt)
        out = out.replace(old, new)
    # post conditions
    assert out.count(OLD) == 0 and out.count(NEW) == expect, (rel, 'after counts')
    back = out
    for old, new, cnt in needles:
        back = back.replace(new, old)
    assert back == s, (rel, 'bytes outside the substituted ranges changed')
    assert len(out) == len(s), (rel, 'length changed')   # same-length hex swap
    assert DARK_RULE.findall(out) == DARK_RULE.findall(s), (rel, 'Dark/Dim rules changed')
    assert SEC_ID.findall(out) == SEC_ID.findall(s) and out.count('<section') == s.count('<section'), (rel, 'section ids / screen count')
    assert TOC.findall(out) == TOC.findall(s), (rel, 'TOC links')
    with open(path, 'w', encoding='utf-8', newline='') as f:
        f.write(out)
    return rel, 'changed', expect


def main():
    for rel, needles in TARGETS.items():
        r = one(rel, needles)
        print('%-36s %-13s %d substitution(s)' % r)
    # no write path outside TARGETS; report the page-level count of the hex left anywhere in the four pages
    for rel in [r for r in TARGETS if r.startswith('artifacts/')]:
        with open(os.path.join(ROOT, rel), encoding='utf-8') as f:
            assert f.read().count(OLD) == 0, rel
    print('ok')


if __name__ == '__main__':
    sys.exit(main())
