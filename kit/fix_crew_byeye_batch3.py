"""Crew page: by-eye pass, batch 3 (2026-11-22). Edits found by looking at the last 52 picture frames (fork-compare to backtest-lane-picker, rows 81-132) in Light, Dark and Dim, with the whole frame in view
because the sweep (#474) changed 135 captions, labels and pills; audit/byeye-crew-batch-3.md has the list, every verdict, what was checked against the app and what could not be verified.

Executed by crew.py (exec in its namespace, last, after fix_crew_sweep_3.py), so it edits SECTIONS and only the sections below. crew.py rebuilds the page from its sources on every run, so this is
idempotent by construction; each edit asserts how many places it changes, a field that already carries the new text is left alone, and the section ids (in order), every title, every group, every
description or stage that is not edited and the section count are asserted unchanged. Caption-only sections keep their stage byte for byte; picture-only sections keep their caption.
Run alone: python3 kit/fix_crew_byeye_batch3.py
"""
import os as _b3_os

if 'SECTIONS' not in globals():
    import runpy as _b3_runpy
    _b3_runpy.run_path(_b3_os.path.join(_b3_os.path.dirname(_b3_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)


# needsyou-demoted: the app ranks the autonomy row below every item that waits on the person, whatever its age (web/src/features/crew/needsyou/assemble.test.ts, "ranks an autonomy row below every
# item that waits on the person (needsyou-demoted)"), and the row is built (autonomyItems), so the picture puts it last, renumbers the ranks and drops the Planned pill the row never had.
def _b3_nyi(rank, title, meta, pill, cost, actions):
    return ('<div class="nyi"><span class="rk">%s</span><div class="tt"><b>%s</b><div class="m"><span>%s</span>%s</div><div class="cost">%s</div></div><div class="ac">%s</div></div>'
            % (rank, title, meta, pill, cost, actions))


_B3_PILL = '<span class="cwpv" style="margin-left:0">Planned</span>'
_B3_AUTONOMY = dict(
    title='web/auth moved from Full to On: 2 reverts in 14 days. Review or override.',
    meta='Autopilot by area · circuit breaker · 9 merges in the window',
    cost='Nothing is blocked. A High risk diff in web/auth now waits for you at the merge gate; Low and Medium still merge by themselves. Dismiss is remembered on this browser.',
    actions='<span class="btn">Review</span><span class="ghost">Override…</span><span class="ghost">Dismiss</span>')
_B3_DENIED = dict(
    title='A request only you can approve was denied: publish the package',
    meta='claude · Sonnet 5.5 · person-only', cost='The task went on without it. Nothing is blocked; do it yourself when you choose.',
    actions='<span class="btn">Open the request</span><span class="ghost">Dismiss</span>')
_B3_CONFLICT = dict(
    title='Two workers disagree about the redirect rule', meta='codex · opencode · conflicting board writes',
    cost='The choice is yours; the evidence is side by side.', actions='<span class="btn">Decide</span><span class="ghost">Open both</span>')
_B3_QUESTIONS = dict(
    title='3 questions from opencode, batched', meta='opencode · DeepSeek V4 · questions', cost='Answer all three together.',
    actions='<span class="btn">Answer 3</span><span class="cwpv">Planned</span><span class="ghost">Open thread</span>')
_B3_NY_OLD = (_b3_nyi(1, pill=_B3_PILL, **_B3_AUTONOMY) + _b3_nyi(2, pill=_B3_PILL, **_B3_DENIED)
              + _b3_nyi(3, pill=_B3_PILL, **_B3_CONFLICT) + _b3_nyi(4, pill=_B3_PILL, **_B3_QUESTIONS))
_B3_NY_NEW = (_b3_nyi(1, pill=_B3_PILL, **_B3_DENIED) + _b3_nyi(2, pill=_B3_PILL, **_B3_CONFLICT)
              + _b3_nyi(3, pill=_B3_PILL, **_B3_QUESTIONS) + _b3_nyi(4, pill='', **_B3_AUTONOMY))

# background-budget-stopped: the body is the Review queue, so the top strip carries the Review tab (Planned: the beta has no Review tab), as review-reverted and review-promoted draw it, not Background
_B3_TABS_OLD = ('<span class="">Trust</span><span class="on">Background</span><span class="">Inbox</span><span class="">Flow</span><span class="">Board</span><span class="">Map</span>'
                '<span class="">Lanes</span></span><span class="end">')
_B3_TABS_NEW = ('<span class="">Trust</span><span class="">Background</span><span class="">Inbox</span><span class="">Flow</span><span class="">Board</span><span class="">Map</span>'
                '<span class="">Lanes</span><span class="on">Review<span class="cwpv" style="height:16px;margin-left:6px;vertical-align:middle" '
                'title="Planned: the beta has no Review tab; this view is drawn here and is reached another way">Planned</span></span></span><span class="end">')

# risk: crates/orbyn-core/src/crew/autopilot/merge/risk.rs scores a CI, migration, dependency, .orbyn/ or auth, key and crypto path High at once, and only docs or tests, when small, Low; a test path does not raise it
_B3_PATHS_OLD = 'the paths changed (CI, test and sensitive paths raise it)'
_B3_PATHS_NEW = ('the paths changed (a CI, migration, dependency, .orbyn/ or auth, key and crypto path makes it High on its own; only docs or tests, when small, make it Low)')
_B3_AUTH_NOTE = (' Sample note: in the app a task that touches an auth, key or crypto path is High on its own (risk.rs, “it touches auth, keys or crypto”), so the auth path on a Medium task is a sample '
                 'that the code would score High; whether to redraw it is open.')

# (section id, field, old, new, how many times old occurs); field 'd' is the caption, 's' the stage
_B3_EDITS = [
    # crew-ledger-masked: the app has no Reveal anywhere (web/src, crates, docs/crew), so neither the footer nor the caption may offer it
    ('crew-ledger-masked', 's',
     'Secret values are masked before an entry is written, so there is nothing to reveal here. Reveal exists where a value was shown on your own computer, in the terminal block, and it stays local. The ledger keeps every event.',
     'Secret values are masked before an entry is written, so there is nothing to reveal here. The ledger keeps every event.', 1),
    ('crew-ledger-masked', 'd',
     'Reveal is not offered here: it exists only on your own computer, in the terminal block where the value was shown, and it is local only.',
     'There is no Reveal here: the value is masked before the entry is written, so the ledger has nothing to show. The app has no Reveal control anywhere.', 1),
    # risk-reasons, risk-popover: the paths rule is the code's (risk.rs); the Medium task on an auth path is a sample the code would score High
    ('risk-reasons', 's', _B3_PATHS_OLD, _B3_PATHS_NEW, 1),
    ('risk-reasons', 'd', _B3_PATHS_OLD, _B3_PATHS_NEW, 1),
    ('risk-reasons', 'd', 'Sample: area counts are examples.', 'Sample: area counts are examples.' + _B3_AUTH_NOTE, 1),
    ('risk-popover', 'd', _B3_PATHS_OLD, _B3_PATHS_NEW, 1),
    ('risk-popover', 'd', 'Sample: area counts are examples.', 'Sample: area counts are examples.' + _B3_AUTH_NOTE, 1),
    # risk-popover: the popover sat on the task title and the Medium chip that opens it; it opens below the chip (chip bottom 164 px, popover top 172 px)
    ('risk-popover', 's',
     '<div class="fpop" style="width:380px;position:absolute;left:230px;top:128px;z-index:40">',
     '<div class="fpop" style="width:380px;position:absolute;left:230px;top:172px;z-index:40">', 1),
    ('tag-same-engine-security', 'd', 'A same-engine code review is badged the same way.',
     'A same-engine code review is badged the same way.' + _B3_AUTH_NOTE.replace('on a Medium task', 'here'), 1),
    # background-budget-stopped: the body is the Review queue, so the Review tab is the one that is on
    ('background-budget-stopped', 's', _B3_TABS_OLD, _B3_TABS_NEW, 1),
    # needsyou-demoted: built, and ranked last
    ('needsyou-demoted', 's', _B3_NY_OLD, _B3_NY_NEW, 1),
    ('needsyou-demoted', 'd',
     'It does not block anything, so it is ranked below what waits on you, and Dismiss clears it',
     'It does not block anything, so the app ranks it below every item that waits on you, whatever its age, and it is last here (web/src/features/crew/needsyou/assemble.test.ts); '
     'the row is built, with Review, Override… and Dismiss, and Dismiss clears it', 1),
    # oracle: no code reads or writes the independent oracle (CrewEntries.tsx draws its Settings button disabled, entry.test.tsx), so the page is Planned, not Preview
    ('oracle-settings', 's', 'Crew › Independent oracle<span class="cwpv">Preview</span></h3>', 'Crew › Independent oracle<span class="cwpv">Planned</span></h3>', 1),
    ('oracle-settings', 'd', 'Engineering sets the real ones.',
     'Engineering sets the real ones. The page is Planned: no code reads or writes the independent oracle, and its row in Settings › Crew is a disabled button '
     '(web/src/features/crew/autopilot/approvals/CrewEntries.tsx; web/src/features/crew/entry.test.tsx).', 1),
    ('oracle-report', 'd', 'Run all again (Re-run a check) is Planned:',
     'The oracle card is Planned: no code reads or writes an independent oracle (web/src/features/crew/autopilot/approvals/CrewEntries.tsx). Run all again (Re-run a check) is Planned:', 1),
    # escape-log: LogHead.tsx draws the Settings link and the two-tab strip (head.test.tsx, entry.test.tsx), so they are built
    ('escape-log', 'd',
     'Not built yet, and what Engineering builds: the Settings link and the tab strip; the log, the list and the settings page are built or drawn already.',
     'Built: the Settings link and the tab strip (web/src/features/crew/escape/live/LogHead.tsx; head.test.tsx, entry.test.tsx), with the log and the possible-escapes list; the escape settings are drawn already.', 1),
]

_B3_BEFORE = list(SECTIONS)
_B3_IDS = [r[1] for r in SECTIONS]
_B3_INDEX = {i: n for n, i in enumerate(_B3_IDS)}
assert len(_B3_IDS) == len(set(_B3_IDS)), 'duplicate section ids'
_B3_FIELD = {'d': 3, 's': 4}
_B3_DONE = set()
for _sid, _fld, _old, _new, _count in _B3_EDITS:
    assert _sid in _B3_INDEX, ('no section', _sid)
    _row = list(SECTIONS[_B3_INDEX[_sid]])
    _k = _B3_FIELD[_fld]
    _text = _row[_k]
    if _new in _text and _old not in _text.replace(_new, ''):
        continue  # already applied
    assert _text.count(_old) == _count, ('byeye crew batch 3', _sid, _fld, _text.count(_old), _old[:80])
    _row[_k] = _text.replace(_old, _new)
    if _fld == 's':
        assert _row[_k].count('<div') == _row[_k].count('</div>'), _sid
        assert _row[_k].count('<span') == _row[_k].count('</span>'), _sid
    SECTIONS[_B3_INDEX[_sid]] = tuple(_row)
    _B3_DONE.add((_sid, _fld))

# the section ids (in order), every title, description and group, and every field that is not edited are untouched
assert [r[1] for r in SECTIONS] == _B3_IDS and len(SECTIONS) == len(_B3_BEFORE)
_B3_EDITED = {(e[0], e[1]) for e in _B3_EDITS}
for _a, _b in zip(_B3_BEFORE, SECTIONS):
    assert _a[0] == _b[0] and _a[1] == _b[1] and _a[2] == _b[2], ('group, id or title changed', _a[1])
    for _fld, _k in _B3_FIELD.items():
        if (_a[1], _fld) in _B3_EDITED:
            if (_a[1], _fld) in _B3_DONE:
                assert _a[_k] != _b[_k], ('field did not change', _a[1], _fld)
        else:
            assert _a[_k] == _b[_k], ('a field changed outside the edits', _a[1], _fld)
print('crew by-eye batch 3: changed %d fields in %d sections' % (len(_B3_DONE), len({s for s, f in _B3_DONE})) if _B3_DONE else 'crew by-eye batch 3: already applied')
