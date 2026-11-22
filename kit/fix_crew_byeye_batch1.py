"""Crew page: by-eye pass, batch 1 (2026-11-22). Edits found by looking at the first 40 picture frames of the Crew frames changed by the claims sweep (#419), the
Cursor reviewer tooltip (#424) and the one-vocabulary change (#432) that no later pass records as viewed; audit/byeye-crew-batch-1.md has the list, every verdict and the rest of the list.

Executed by crew.py (exec in its namespace, last, after fix_crew_after_beta_vocab.py), so it edits SECTIONS and only the stage of the two sections below. crew.py rebuilds the page from its
sources on every run, so this is idempotent by construction; each edit asserts how many places it changes, a stage that already carries the new text is left alone, and the section ids (in order),
every title, every description, every other stage and the section count are asserted unchanged. Run alone: python3 kit/fix_crew_byeye_batch1.py
"""
import os as _be_os

if 'SECTIONS' not in globals():
    import runpy as _be_runpy
    _be_runpy.run_path(_be_os.path.join(_be_os.path.dirname(_be_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_BE_PILL = '<span class="cwpv">Planned</span>'
_BE_BTN = '<span class="btn">Run a second Security lane on another engine</span>'
_BE_EDITS = [
    # flow-long-loop: the graph, the breadcrumb pill and the round chips are round 7, and the round picker in the header said Round 1
    ('flow-long-loop',
     '<use href="#i-down"/></svg>Round 1</span></span></div>',
     '<use href="#i-down"/></svg>Round 7</span></span></div>', 1),
    # lane-same-engine: the Planned pill after the first drawer button wrapped onto the second row and read as a label on "Open the run" (built); the pill now sits under the button it labels
    ('lane-same-engine',
     _BE_BTN + _BE_PILL,
     '<span style="display:flex;flex-direction:column;align-items:flex-start;gap:6px;width:100%">' + _BE_BTN + '<span class="cwpv" style="margin-left:0">Planned</span></span>', 1),
]

_BE_BEFORE = list(SECTIONS)
_BE_IDS = [r[1] for r in SECTIONS]
_BE_INDEX = {i: n for n, i in enumerate(_BE_IDS)}
assert len(_BE_IDS) == len(set(_BE_IDS)), 'duplicate section ids'
_BE_DONE = []
_BE_APPLIED = 0
for _sid, _old, _new, _count in _BE_EDITS:
    assert _sid in _BE_INDEX, ('no section', _sid)
    _g, _i, _t, _d, _s = SECTIONS[_BE_INDEX[_sid]]
    if _new in _s and _old not in _s.replace(_new, ''):
        _BE_APPLIED += 1
        continue  # already applied
    assert _s.count(_old) == _count, ('byeye crew batch 1', _sid, _s.count(_old), _old[:80])
    _s = _s.replace(_old, _new)
    assert _s.count('<div') == _s.count('</div>'), _sid
    SECTIONS[_BE_INDEX[_sid]] = (_g, _i, _t, _d, _s)
    _BE_DONE.append(_sid)

# the section ids (in order), every title, description and group, and every stage outside the edited sections are untouched
assert [r[1] for r in SECTIONS] == _BE_IDS and len(SECTIONS) == len(_BE_BEFORE)
_BE_EDITED = {e[0] for e in _BE_EDITS}
for _n, (_a, _b) in enumerate(zip(_BE_BEFORE, SECTIONS)):
    assert _a[:4] == _b[:4], ('group, id, title or description changed', _a[1])
    if _a[1] in _BE_EDITED and _a[1] in _BE_DONE:
        assert _a[4] != _b[4], ('stage did not change', _a[1])
    else:
        assert _a[4] == _b[4], ('a stage changed outside the edited sections', _a[1])
print('crew by-eye batch 1: changed %d sections%s' % (len(_BE_DONE), (': ' + ', '.join(_BE_DONE)) if _BE_DONE else ' (already applied)'))
