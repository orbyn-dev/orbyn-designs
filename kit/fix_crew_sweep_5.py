"""Crew page: sweep 5 (2026-11-22). The lead's rulings after sweep 4, applied to artifacts/crew-designs.html; audit/pass-123-crew-sweep-5.md has before and after per id and the citations.
(a) the whole Medium-risk sample moves off auth/redirect.ts (risk.rs scores an auth path High) onto web/nav/redirect.ts (Medium), in every frame that pairs the file with a Medium risk chip (and crew-board, named by the lead);
(b) "The ledger keeps every event" becomes "is meant to keep" (no test proves it); (c) the "1 not checked yet" chip no longer wraps in the 7 Flow frames that still had the old chip.
App read only through `git show origin/main:<path>` on repo/orbyn-engineering (origin/main f659f5b2f); every file:line named in a caption is a line of that tree.

Executed by crew.py (exec in its namespace, last, after fix_crew_sweep_4.py), so it edits SECTIONS: the caption (field 'd') and/or the stage (field 's') of the sections below. crew.py rebuilds the page from its
sources on every run, so this is idempotent by construction; every edit asserts how many places it changes, and the section ids (in order), every group, every title, every field that is not edited and the section
count are asserted unchanged.
Run alone: python3 kit/fix_crew_sweep_5.py
"""
import os as _s5_os
import re as _s5_re

if 'SECTIONS' not in globals():
    import runpy as _s5_runpy
    _s5_runpy.run_path(_s5_os.path.join(_s5_os.path.dirname(_s5_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_S5_CORE = 'crates/orbyn-core/src/crew/'
_S5_RISK = _S5_CORE + 'autopilot/merge/risk.rs'
_S5_NEW = 'web/nav/redirect.ts'
_S5_RX_BARE = _s5_re.compile(r'(?<![\w/])auth/redirect\.ts')    # auth/redirect.ts, not web/auth/redirect.ts
_S5_RX_WEB = _s5_re.compile(r'web/auth/redirect\.ts')

_S5_MEDIUM = ('The Medium sample changes web/nav/redirect.ts, a plain source path: ' + _S5_RISK + ' score() has no rule that fires for it (no sensitive word in the path, small, no hot revert rate), so it is Medium, '
              '“ordinary feature work” (lines 334-338); the old path auth/redirect.ts would have been High (“it touches auth, keys or crypto”).')

_S5_LEDGER = ('The ledger is meant to keep every event, but no test proves it and the code allows exceptions: a hop-reset row that fails the secret or key check is not written (' + _S5_CORE + 'bus/ledger.rs:30), '
              'an approval row that still fails is stored without its free text (' + _S5_CORE + 'autopilot/ledger.rs:4-5), and the test ' + _S5_CORE + 'tests/autopilot.rs::the_ledger_only_grows proves only that an unknown event kind is refused.')

_S5_CHIP_OLD = '<span class="st neutral" style="white-space:normal;height:auto;line-height:1.15;padding:2px 6px;font-size:10px;max-width:82px;box-sizing:border-box">1 not checked yet</span>'
_S5_CHIP_NEW = '<span class="st neutral" style="white-space:nowrap;font-size:10px;padding:0 4px;margin:2px -5px 0;max-width:none">1 not checked yet</span>'

# (section id, field, old, new, count)  or  (section id, field, regex, new, count) with a compiled regex
_S5_EDITS = []


def _s5(sid, fld, old, new, count=1):
    _S5_EDITS.append((sid, fld, old, new, count))


# ======================================================================================================== (a) the sample on a path the code scores Medium
_S5_PATH_COUNT = {
    'risk-board-card': 1, 'mergequeue-narrow-panel': 1, 'review-queue': 1, 'review-item': 1, 'review-comment': 2, 'review-revert': 1, 'review-narrow-panel': 1, 'review-narrow-window': 1,
    'review-revert-dependents': 1, 'capacity-over': 1, 'capacity-resumed': 1, 'crew-board': 1,
}
for _sid, _n in _S5_PATH_COUNT.items():
    _s5(_sid, 's', _S5_RX_BARE, _S5_NEW, _n)
for _sid in ('review-demoted', 'escape-create-check-tooling', 'escape-report'):
    _s5(_sid, 's', _S5_RX_WEB, _S5_NEW, 1)
for _sid in ('escape-create-check-tooling', 'escape-report'):
    _s5(_sid, 's', 'claude · web/auth<span', 'claude · web/nav<span')
for _sid in ('review-item', 'review-comment', 'review-revert', 'review-revert-dependents'):
    _s5(_sid, 's', 'npm test auth/redirect · exit 0', 'npm test web/nav/redirect · exit 0')
    _s5(_sid, 's', 'npm test auth · exit 0', 'npm test web/nav · exit 0')
    _s5(_sid, 's', 'Other callers of redirect() outside auth/', 'Other callers of redirect() outside web/nav/')
_s5('risk-board-card', 'd', 'waiting before the merge.', 'waiting before the merge. ' + _S5_MEDIUM)
_s5('review-queue', 'd', 'Low risk changes can be reviewed together in a batch.', 'Low risk changes can be reviewed together in a batch. ' + _S5_MEDIUM)
_s5('review-item', 'd', 'it already merged.', 'it already merged. ' + _S5_MEDIUM)

# ======================================================================================================== (b) the ledger
for _sid in ('crew-ledger-masked', 'crew-ledger-redaction-locked'):
    _s5(_sid, 's', 'The ledger keeps every event.', 'The ledger is meant to keep every event.')
_s5('crew-ledger-masked', 'd', 'Sample data.', _S5_LEDGER + ' Sample data.')
_s5('crew-ledger-redaction-locked', 'd', 'is not locked.', 'is not locked. ' + _S5_LEDGER)
_s5('approval-many', 'd', 'the ledger keeps every decision.',
    'the ledger is meant to keep every decision (' + _S5_CORE + 'autopilot/ledger.rs:1-2 and docs/crew.md say so; an approval row that fails the secret scan is stored without its free text, :4-5; no test proves every decision is kept).')

# ======================================================================================================== (c) the chip
for _sid in ('flow-task', 'flow-running', 'flow-artifact-diff', 'flow-artifact-pruned', 'lane-add', 'lane-locked', 'fork-menu'):
    _s5(_sid, 's', _S5_CHIP_OLD, _S5_CHIP_NEW)

# ======================================================================================================== apply
_S5_BEFORE = list(SECTIONS)
_S5_IDS = [r[1] for r in SECTIONS]
_S5_POS = {i: n for n, i in enumerate(_S5_IDS)}
assert len(_S5_IDS) == len(set(_S5_IDS)), 'duplicate section ids'
_S5_FIELD = {'d': 3, 's': 4}
_S5_DONE = {}
for _sid, _fld, _old, _new, _count in _S5_EDITS:
    assert _sid in _S5_POS, ('no section', _sid)
    _row = list(SECTIONS[_S5_POS[_sid]])
    _k = _S5_FIELD[_fld]
    _text = _row[_k]
    if isinstance(_old, str):
        assert _text.count(_old) == _count, ('sweep 5', _sid, _fld, _text.count(_old), _old[:90])
        _row[_k] = _text.replace(_old, _new)
    else:
        assert len(_old.findall(_text)) == _count, ('sweep 5 regex', _sid, _fld, len(_old.findall(_text)))
        _row[_k] = _old.sub(_new, _text)
    if _fld == 's':
        assert _row[_k].count('<div') == _row[_k].count('</div>'), _sid
        assert _row[_k].count('<span') == _row[_k].count('</span>'), _sid
    SECTIONS[_S5_POS[_sid]] = tuple(_row)
    _S5_DONE[(_sid, _fld)] = _S5_DONE.get((_sid, _fld), 0) + _count

_S5_EDITED = {(e[0], e[1]) for e in _S5_EDITS}
assert [r[1] for r in SECTIONS] == _S5_IDS and len(SECTIONS) == len(_S5_BEFORE)
for _a, _b in zip(_S5_BEFORE, SECTIONS):
    assert _a[0] == _b[0] and _a[1] == _b[1] and _a[2] == _b[2], ('group, id or title changed', _a[1])
    for _fld, _k in _S5_FIELD.items():
        if (_a[1], _fld) in _S5_EDITED:
            assert _a[_k] != _b[_k], ('field did not change', _a[1], _fld)
        else:
            assert _a[_k] == _b[_k], ('a field changed outside the edits', _a[1], _fld)
# the retired claims are gone from the sections this pass owns
_S5_OWNED = {e[0] for e in _S5_EDITS}
for _r in SECTIONS:
    if _r[1] in _S5_PATH_COUNT or _r[1] in ('review-demoted', 'escape-create-check-tooling', 'escape-report'):
        assert not _S5_RX_BARE.search(_r[4]) and 'web/auth/redirect.ts' not in _r[4], ('old sample path left', _r[1])
    if _r[1] in _S5_OWNED:
        assert 'ledger keeps every event' not in _r[3] + _r[4] and 'ledger keeps every decision' not in _r[3] + _r[4], ('old ledger claim left', _r[1])
        assert _S5_CHIP_OLD not in _r[4], ('old chip left', _r[1])
assert not any(_S5_CHIP_OLD in _r[4] for _r in SECTIONS), 'the old chip is still in a frame'
print('crew sweep 5: changed %d fields in %d sections (%d stages)' % (len(_S5_DONE), len({s for s, f in _S5_DONE}), len({s for s, f in _S5_DONE if f == 's'})))
