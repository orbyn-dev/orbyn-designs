"""Crew page: sweep 4 (2026-11-22). The lead's rulings on what pass 114 left open, applied to artifacts/crew-designs.html; audit/pass-120-crew-sweep-4.md has before and after per id and the citations.
App read only through `git show origin/main:<path>` on repo/orbyn-engineering (origin/main 2ae48c360); every file:line named in a caption is a line of that tree.

Executed by crew.py (exec in its namespace, last, after fix_crew_byeye_batch3.py), so it edits SECTIONS: the caption (field 'd') and/or the stage (field 's') of the sections below. crew.py rebuilds the page from its
sources on every run, so this is idempotent by construction (crew.py hands it the sources afresh, an edit is never applied twice); every edit asserts how many places it changes, and the section ids (in order), every
group, every title (except the ' (Planned)' suffix this script may set), every field that is not edited and the section count are asserted unchanged.
Run alone: python3 kit/fix_crew_sweep_4.py
"""
import os as _s4_os

if 'SECTIONS' not in globals():
    import runpy as _s4_runpy
    _s4_runpy.run_path(_s4_os.path.join(_s4_os.path.dirname(_s4_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_S4_CORE = 'crates/orbyn-core/src/crew/'
_S4_TESTS = _S4_CORE + 'tests/'
_S4_WEB = 'web/src/features/crew/'
_S4_PILL = '<span class="cwpv">Planned</span>'

# ---- (1) lines that said more than the code proves
_S4_DELIVERY = ('The delivery line is what the code is built to do, not something shown end to end: a message to an engine that cannot be steered mid-turn is held and comes with its next prompt ('
                + _S4_CORE + 'bus/deliver.rs:137-165; test ' + _S4_TESTS + 'bus.rs:21-30 and :89-99), but an answer to a worker that is waiting in a crew_ask call is returned to it at once and recorded as live ('
                + _S4_CORE + 'bus/post.rs:299-310), and the app has no screen that sends an answer from here.')
_S4_UNITS_NEW = ('Units are not meant to be mixed into one percentage (docs/crew.md:1488; no code or test of the start dialog enforces it yet; a test proves it only for the dashboard and for the backtest budgets: '
                 + _S4_TESTS + 'dashboard.rs:609-634, ' + _S4_CORE + 'backtest/replay_tests.rs:136).')
_S4_UNITS_SET = 'Units are not meant to be added together (docs/crew.md:1488; no code or test of the start dialog enforces it yet), so there is no single percentage.'

# ---- (3) a Medium task needs a path the code scores Medium: crates/orbyn-core/src/crew/autopilot/merge/risk.rs (score: CI, migration, .orbyn/, dependency files, a sensitive word in a non-docs non-test path, size, revert rate make High; else Medium)
_S4_RISK = _S4_CORE + 'autopilot/merge/risk.rs'
_S4_PATH_OLD_SAMPLE = ('Sample note: in the app a task that touches an auth, key or crypto path is High on its own (risk.rs, “it touches auth, keys or crypto”), so the auth path on a Medium task is a sample '
                       'that the code would score High; whether to redraw it is open. ')
_S4_PATH_OLD_SAMPLE_TAG = ('Sample note: in the app a task that touches an auth, key or crypto path is High on its own (risk.rs, “it touches auth, keys or crypto”), so the auth path here is a sample '
                           'that the code would score High; whether to redraw it is open. ')
_S4_MEDIUM_WHY = ('The Medium task changes web/nav/redirect.ts, a plain source path that no rule makes High (' + _S4_RISK + ': the score has no sensitive word in the path, 2 files and 22 lines are not large, '
                  'and 2 reverts in 14 merges is 14%, under the 20% line), so it is Medium because it is ordinary feature work. ')

# ---- (4) the Open on a card of the capacity frames: the app's card has no Open
_S4_OPEN = '<span class="ghost">Open</span>'
_S4_OPEN_NEW = '<span class="ghost">Open' + _S4_PILL + '</span>'
_S4_NO_OPEN = ('Open on a card is Planned: the app’s card has no Open (' + _S4_WEB + 'board/CardMenu.tsx). ')

# ---- cosmetics
_S4_CHIP_OLD = '<span class="st neutral" style="white-space:normal;height:auto;line-height:1.15;padding:2px 6px;font-size:10px;max-width:82px;box-sizing:border-box">1 not checked yet</span>'
_S4_CHIP_NEW = '<span class="st neutral" style="white-space:nowrap;font-size:10px;padding:0 4px;margin:2px -5px 0;max-width:none">1 not checked yet</span>'
_S4_LONG = ' style="left:0;right:0;top:-12px;font-size:10px;padding:0 4px"'
_S4_SHORT = ' style="right:0;top:-12px"'

# (section id, 'd' caption or 's' stage, old, new, how many places)
_S4_EDITS = []


def _s4(sid, fld, old, new, count=1):
    _S4_EDITS.append((sid, fld, old, new, count))


# ======================================================================================================== (1) soften to "is meant to"
_s4('crew-card-answer', 's', 'Your answer reaches opencode on its next turn, because opencode can’t be steered mid-turn.',
    'Your answer is meant to reach opencode on its next turn, because opencode can’t be steered mid-turn.')
_s4('crew-card-answer', 'd', 'the app’s card has no Open and no Answer.', 'the app’s card has no Open and no Answer. ' + _S4_DELIVERY)
_s4('needsyou-batch', 's', 'Your answers reach opencode on its next turn, because opencode can’t be steered mid-turn.',
    'Your answers are meant to reach opencode on its next turn, because opencode can’t be steered mid-turn.')
_s4('needsyou-batch', 'd', 'Answering a worker’s question (Answer 3) is Planned.', 'Answering a worker’s question (Answer 3) is Planned. ' + _S4_DELIVERY)

_s4('crew-budget-start', 'd', 'Units are never mixed into one percentage.', _S4_UNITS_NEW)
for _sid in ('crew-budget-start', 'crew-start-prefilled', 'crew-budget-from-settings', 'crew-start-redaction-off', 'crew-budget-set-table'):
    _s4(_sid, 's', 'Units are never added together, so there is no single percentage.', 'Units are not meant to be added together, so there is no single percentage.')
_s4('crew-budget-set-table', 'd', 'Units are never added together, so there is no single percentage.', _S4_UNITS_SET)
_s4('fork-compare', 's', 'Cost units differ by engine and aren’t added together.', 'Cost units differ by engine and are not meant to be added together.')
_s4('fork-compare', 'd', 'Nothing is scored by a model.',
    'Nothing is scored by a model. Cost is not meant to be added across units: crates/orbyn-contracts/src/crew/result.rs:62 says a cost is never mixed across engines, and no test covers a fork compare.')

_s4('flow-artifact-pruned', 's', 'Replay keeps every event.', 'Replay is meant to keep every event.')
_s4('flow-artifact-pruned', 'd', 'Replay keeps the full event log for every task; a hash-chained ledger is Planned.',
    'Replay is meant to keep the full event log for every task (the app has no replay yet); a hash-chained ledger is Planned.')

# ======================================================================================================== (2) Planned marks
_s4('flow-you-rule', 's', '<span class="ghost">Edit the rule</span><span class="ghost">Turn the rule off</span>',
    '<span class="ghost">Edit the rule' + _S4_PILL + '</span><span class="ghost">Turn the rule off' + _S4_PILL + '</span>')
for _sid in ('capacity-paused-board', 'capacity-paused-card'):
    _s4(_sid, 's', '<div class="ca"><span class="ghost">Start it now</span><span class="ghost">Open</span></div>',
        '<div class="ca" style="flex-wrap:wrap"><span class="ghost">Start it now</span><span class="ghost">Open' + _S4_PILL + '</span></div>', 2)
    _s4(_sid, 's', _S4_OPEN, _S4_OPEN_NEW, 1)
    # the two paused cards each take a second button row (the pill does not fit beside Start it now): the frame is 60 px taller so the last card is not cut
    _s4(_sid, 's', '<div class="app uni has-side" style="height:800px">', '<div class="app uni has-side" style="height:860px">')
    _s4(_sid, 'd', 'Sample: engines, areas, merges, lines, dates and counts are examples.', _S4_NO_OPEN + 'Sample: engines, areas, merges, lines, dates and counts are examples.')

# ======================================================================================================== (3) the sample task on a path the code scores Medium
_s4('risk-reasons', 's', '<span>auth/redirect.ts (an auth path)</span><span class="rtag">Raises risk</span>', '<span>web/nav/redirect.ts</span><span class="rtag lo">No effect</span>')
_s4('risk-reasons', 's', 'web/auth · 2 of 14 · last 60 days', 'web/nav · 2 of 14 · last 60 days')
_s4('risk-reasons', 'd', _S4_PATH_OLD_SAMPLE, _S4_MEDIUM_WHY)
_s4('risk-popover', 's', 'auth/redirect.ts: auth paths count as higher', 'web/nav/redirect.ts: ordinary source, no effect')
_s4('risk-popover', 's', 'web/auth 2 of 14', 'web/nav 2 of 14')
_s4('risk-popover', 'd', _S4_PATH_OLD_SAMPLE, _S4_MEDIUM_WHY)
_s4('tag-same-engine-security', 's', '(auth/redirect.ts, an auth path)', '(web/nav/redirect.ts, ordinary feature work)')
_s4('tag-same-engine-security', 'd', _S4_PATH_OLD_SAMPLE_TAG, _S4_MEDIUM_WHY.replace('The Medium task changes', 'On its path alone the task is Medium: it changes').replace(' so it is Medium because it is ordinary feature work. ', ' so it is ordinary feature work. '))

# ======================================================================================================== (4) cosmetics: no wrap, no overhang
_s4('fork-offline', 's', _S4_CHIP_OLD, _S4_CHIP_NEW)
_s4('tag-flow', 's', '<span class="rd">@codex</span>', '<span class="rd"' + _S4_SHORT + '>@codex</span>', 2)
_s4('tag-flow', 's', '<span class="rd">@claude review</span>', '<span class="rd"' + _S4_LONG + '>@claude review</span>')
_s4('tag-flow', 's', '<span class="rd">@claude security</span>', '<span class="rd"' + _S4_LONG + '>@claude security</span>')
_s4('tag-same-engine-security', 's', '<span class="rd">Same engine</span>', '<span class="rd"' + _S4_SHORT + '>Same engine</span>')

# ======================================================================================================== apply
_S4_BEFORE = list(SECTIONS)
_S4_IDS = [r[1] for r in SECTIONS]
_S4_POS = {i: n for n, i in enumerate(_S4_IDS)}
assert len(_S4_IDS) == len(set(_S4_IDS)), 'duplicate section ids'
_S4_FIELD = {'d': 3, 's': 4}
_S4_DONE = {}
for _sid, _fld, _old, _new, _count in _S4_EDITS:
    assert _sid in _S4_POS, ('no section', _sid)
    _row = list(SECTIONS[_S4_POS[_sid]])
    _k = _S4_FIELD[_fld]
    _text = _row[_k]
    assert _text.count(_old) == _count, ('sweep 4', _sid, _fld, _text.count(_old), _old[:90])
    _row[_k] = _text.replace(_old, _new)
    if _fld == 's':
        assert _row[_k].count('<div') == _row[_k].count('</div>'), _sid
        assert _row[_k].count('<span') == _row[_k].count('</span>'), _sid
    SECTIONS[_S4_POS[_sid]] = tuple(_row)
    _S4_DONE[(_sid, _fld)] = _S4_DONE.get((_sid, _fld), 0) + _count

_S4_EDITED = {(e[0], e[1]) for e in _S4_EDITS}
assert [r[1] for r in SECTIONS] == _S4_IDS and len(SECTIONS) == len(_S4_BEFORE)
for _a, _b in zip(_S4_BEFORE, SECTIONS):
    assert _a[0] == _b[0] and _a[1] == _b[1] and _a[2] == _b[2], ('group, id or title changed', _a[1])
    for _fld, _k in _S4_FIELD.items():
        if (_a[1], _fld) in _S4_EDITED:
            assert _a[_k] != _b[_k], ('field did not change', _a[1], _fld)
        else:
            assert _a[_k] == _b[_k], ('a field changed outside the edits', _a[1], _fld)
# the retired claims are gone from the sections this pass owns
for _r in SECTIONS:
    for _k in (3, 4):
        assert 'whether to redraw it is open' not in _r[_k], ('sample note left', _r[1])
    if _r[1] in {e[0] for e in _S4_EDITS}:
        assert 'answer reaches opencode' not in _r[4] and 'answers reach opencode' not in _r[4], ('old delivery claim left', _r[1])
        assert 'Units are never added together' not in _r[3] + _r[4], ('old units claim left', _r[1])
print('crew sweep 4: changed %d fields in %d sections (%d stages)' % (len(_S4_DONE), len({s for s, f in _S4_DONE}), len({s for s, f in _S4_DONE if f == 's'})))
