"""Crew page: sweep 3 (2026-11-22). Ten items found by the by-eye passes of artifacts/crew-designs.html; audit/pass-114-crew-sweep-3.md has before and after per id, the code citations and what could not be settled.
App read only through `git show origin/main:<path>` on repo/orbyn-engineering (origin/main 17b32844d); every file:line named in a caption is a line of that tree.

Executed by crew.py (exec in its namespace, last, after fix_crew_byeye_batch2.py), so it edits SECTIONS: the caption (field 'd') and/or the stage (field 's') of the sections below. crew.py rebuilds the page from
its sources on every run, so this is idempotent by construction; every edit asserts how many places it changes (crew.py hands it the sources afresh on every run, so an edit is never applied twice), and the section ids (in order), every
title, every group, every field that is not edited and the section count are asserted unchanged.
Run alone: python3 kit/fix_crew_sweep_3.py
"""
import os as _s3_os
import re as _s3_re

if 'SECTIONS' not in globals():
    import runpy as _s3_runpy
    _s3_runpy.run_path(_s3_os.path.join(_s3_os.path.dirname(_s3_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_S3_CORE = 'crates/orbyn-core/src/crew/'
_S3_TESTS = _S3_CORE + 'tests/'
_S3_WEB = 'web/src/features/crew/'
_S3_PILL = '<span class="cwpv">Planned</span>'

# What the app builds now: Cancel and Re-run checks on a task, each behind a confirm (the Board card's menu and the Flow zoom).
_S3_RERUN = ('The re-run the app has is Re-run checks on a task, in the Board card’s menu and in the Flow zoom; it asks you to confirm first ('
             + _S3_WEB + 'board/CardMenu.tsx, ' + _S3_WEB + 'flow/live/FlowZoom.tsx:57-90, ' + _S3_WEB + 'writes/TaskWrite.tsx; ' + _S3_CORE + 'rerun.rs).')
_S3_MAIN = ('Re-run the check is Planned: the app has no screen for a break on main, and its main row has only an Open, disabled (“Crew is not connected to this app yet”: '
            + _S3_WEB + 'needsyou/NeedsYouInbox.tsx, ' + _S3_WEB + 'autopilot/review/Parts.tsx). ' + _S3_RERUN)
_S3_REPORT = 'the app has no Report page. ' + _S3_RERUN
_S3_YOU = ('web/src/features/crew/autopilot/approvals/YouPanel.tsx has the button, but no screen wires its actions, so the live app draws none of them (built, hidden)')

_S3_PLANNED_STAGE_ALL = [
    # the pills "Available when the write route ships" are a label for a button the app does not have: Planned
    'flow-artifacts', 'flow-artifact-pruned', 'needsyou-inbox', 'needsyou-batch', 'needsyou-conflict', 'guard-needsyou',
    'report-main', 'report-proof', 'report-stale', 'report-failed', 'report-unverified', 'report-add-check', 'report-rerun', 'report-after-pass',
    'report-manual', 'report-preview-evidence', 'report-advisory', 'oracle-report', 'watch-asks', 'watch-flaky',
]

_S3_LEGEND_OLD = '“live” means handed to a turn in progress (not for an engine that can’t be steered mid-turn); “next turn” means queued, or sent with the next prompt'
_S3_LEGEND_NEW = '“live” means handed to a turn in progress or to a waiting crew_ask call; “next turn” means queued, or sent with the next prompt'
_S3_BAND_OLD = 'Prove: separate runs, no limit'
_S3_BAND_NEW = 'Prove: separate runs'
_S3_WIRED_D = 'and the beta has a Cancel on each task, when it is wired.'
_S3_WIRED_D_NEW = 'and a task has its own Cancel, which is built and asks you to confirm first.'
_S3_WIRED_S = 'The beta has a Cancel on each task, when it is wired.'
_S3_WIRED_S_NEW = 'A task has its own Cancel, which is built.'
_S3_BOARD_OPEN = '<div class="ca"><span class="ghost">Open</span></div>'
_S3_BOARD_FRAMES = ['crew-board', 'crew-board-expanded', 'crew-card-reassign', 'crew-card-cancel', 'crew-rerun-confirm', 'crew-cancel-busy', 'crew-rerun-busy',
                    'crew-cancel-done', 'crew-rerun-result', 'crew-write-refused', 'crew-write-remote', 'crew-card-addcheck', 'crew-board-many', 'crew-board-drag',
                    'crew-board-moved', 'crew-header-redaction-off-board']

_S3_NARROW_CANCEL_OLD = '<span class="ghost" aria-disabled="true" title="Available when the write route ships" style="height:26px;padding:0 10px;color:var(--t3)">Cancel</span>'
_S3_NARROW_CANCEL_NEW = '<span class="ghost" style="height:26px;padding:0 10px">Cancel</span>'
_S3_NARROW_RERUN_OLD = '<span class="ghost" aria-disabled="true" title="Available when the write route ships" style="height:26px;padding:0 10px;color:var(--t3)">Re-run checks</span>'
_S3_NARROW_RERUN_NEW = '<span class="ghost" aria-disabled="true" style="height:26px;padding:0 10px;color:var(--t3)">Re-run checks</span>'
_S3_NARROW_NOTE = '<div style="padding:6px 14px 0;color:var(--t3);font-size:11.5px;flex:none">Cancel and Re-run checks: Available when the write route ships</div>'

# (section id, 'd' caption or 's' stage, old, new, how many places)
_S3_EDITS = []


def _s3(sid, fld, old, new, count=1):
    _S3_EDITS.append((sid, fld, old, new, count))


_INDEX_STAGE = {r[1]: r[4] for r in SECTIONS}

# ======================================================================================================== (1) the write route is built: Cancel and Re-run checks on a task
_s3('flow-narrow-panel', 's', _S3_NARROW_CANCEL_OLD, _S3_NARROW_CANCEL_NEW)
_s3('flow-narrow-panel', 's', _S3_NARROW_RERUN_OLD, _S3_NARROW_RERUN_NEW)
_s3('flow-narrow-panel', 's', _S3_NARROW_NOTE, '')
_s3('flow-narrow-window', 's', _S3_NARROW_CANCEL_OLD, _S3_NARROW_CANCEL_NEW)
_s3('flow-narrow-window', 's', _S3_NARROW_RERUN_OLD, _S3_NARROW_RERUN_NEW)
_s3('flow-narrow-window', 's', _S3_NARROW_NOTE, '')
_s3('flow-narrow-window', 'd',
    'and Cancel and Re-run checks, which are inert: they read “Available when the write route ships”.',
    'and Cancel and Re-run checks. Cancel is on for a task that has not ended and asks you to confirm before it sends anything; Re-run checks is on for a task that passed, so it is off here, where the task is verifying '
    '(' + _S3_WEB + 'flow/live/FlowZoom.tsx:57-90, ' + _S3_WEB + 'writes/TaskWrite.tsx).')
_s3('flow-narrow-panel', 'd',
    'This list is the zoom at every width: the header and the sections under it',
    'This list is the zoom at every width. In the header Cancel is on for a task that has not ended and asks you to confirm before it sends anything; Re-run checks is on for a task that passed, so it is off here, where the task is verifying '
    '(' + _S3_WEB + 'flow/live/FlowZoom.tsx:57-90). The header and the sections under it')
_s3('flow-narrow-panel', 'd', ') are the ones of flow-narrow-window.', ') are those of flow-narrow-window.')

for _sid in _S3_PLANNED_STAGE_ALL:
    _st = _INDEX_STAGE[_sid]
    for _old, _new in ((': Available when the write route ships<', ': Planned<'), ('>Available when the write route ships<', '>Planned<')):
        if _old in _st:
            _s3(_sid, 's', _old, _new, _st.count(_old))
_s3('flow-artifacts', 'd', 'Re-run all (Re-run a check) reads “Available when the write route ships”.',
    'Re-run all (Re-run a check) is Planned: the app has no artifact view to run it from. ' + _S3_RERUN)
_s3('flow-artifact-pruned', 'd',
    'Re-run the check is one of the beta’s two writes (the other is Cancel): it re-runs the answer key’s checks through the Crew verifier, not the repo’s own checks, and reads “Available when the write route ships”.',
    'Re-run the check is Planned here: the app has no artifact view to run it from. The beta’s re-run is Re-run checks on a task (the Board card’s menu and the Flow zoom; it asks you to confirm first): it re-runs the answer key’s checks '
    'through the Crew verifier, not the repo’s own checks (' + _S3_CORE + 'rerun.rs).')
_s3('crew-board', 'd',
    'The person can open a card or cancel it (Cancel reads “Available when the write route ships”); Reassign, Add check, answering a worker’s question and dragging a card are Planned.',
    'The person can cancel a card, and re-run the checks of a task that can run them again, from the card’s menu: each asks you to confirm before it sends anything. Open, Reassign, Add check, answering a worker’s question and dragging a card are Planned.')
_s3('crew-card', 'd',
    'Cancel reads “Available when the write route ships”; Reassign and Add check are Planned.',
    'Cancel and Re-run checks are built (the card’s menu in the app; each asks you to confirm first); Reassign and Add check are Planned, and so is Open: the app’s card has no Open.')
_s3('crew-card', 's',
    'Open (the worker’s thread) and Cancel, which reads “Available when the write route ships”. Add check and Reassign engine are <span class="cwpv">Planned</span>.',
    'Cancel, which asks you to confirm before it sends anything, and Re-run checks on a task whose checks can run again: both are built. Open (the worker’s thread), Add check and Reassign engine are <span class="cwpv">Planned</span>.')
_s3('crew-card', 's', '<div class="ca"><span class="ghost">Open</span><span class="ghost">Add check</span>', '<div class="ca"><span class="ghost">Add check</span>')
_s3('crew-board-narrow-panel', 'd',
    'Actions are in the card’s ⋯ menu: Open, and Cancel, which asks you to confirm before it sends anything; Reassign and Add check are Planned.',
    'Actions are in the card’s ⋯ menu: Cancel and Re-run checks, which ask you to confirm before they send anything; Open, Reassign and Add check are Planned.')
_s3('tag-board', 'd',
    'The usual card actions still work (Open, and Cancel, which reads “Available when the write route ships”), and Reassign engine, which replaces the tag, is Planned.',
    'The card’s built actions still work (Cancel, and Re-run checks on a task whose checks can run again; each asks you to confirm first), and Open and Reassign engine, which replaces the tag, are Planned.')
for _sid in ('needsyou-inbox', 'needsyou-batch', 'needsyou-conflict', 'guard-needsyou', 'watch-asks', 'watch-flaky'):
    _s3(_sid, 'd', 'Re-run the check reads “Available when the write route ships”.', _S3_MAIN)
for _sid in ('report-main', 'report-failed', 'report-unverified', 'report-rerun', 'report-after-pass', 'report-manual', 'report-advisory', 'oracle-report'):
    _s3(_sid, 'd', 'Run all again (Re-run a check) reads “Available when the write route ships”.', 'Run all again (Re-run a check) is Planned: ' + _S3_REPORT)
for _sid in ('report-proof', 'report-stale', 'report-preview-evidence'):
    _s3(_sid, 'd', 'Run all again and Run it again (Re-run a check) read “Available when the write route ships”.', 'Run all again and Run it again (Re-run a check) are Planned: ' + _S3_REPORT)
_s3('report-add-check', 'd',
    'Run all again (Re-run a check) is one of the beta’s two writes, with Cancel: it re-runs the answer key’s checks through the Crew verifier, not the repo’s own checks, and reads “Available when the write route ships”.',
    'Run all again (Re-run a check) is Planned on this page: ' + _S3_REPORT + ' It re-runs the answer key’s checks through the Crew verifier, not the repo’s own checks.')
# the "Cancel on each task, when it is wired" sentence of 57 Flow-type frames (caption) and the hover text of their two Planned pills (stage): the task's Cancel is built
for _r in SECTIONS:
    if _S3_WIRED_D in _r[3]:
        _s3(_r[1], 'd', _S3_WIRED_D, _S3_WIRED_D_NEW)
    if _S3_WIRED_S in _r[4]:
        _s3(_r[1], 's', _S3_WIRED_S, _S3_WIRED_S_NEW, 2)

# ======================================================================================================== (4) the board card has no Open (button or menu item)
for _sid in _S3_BOARD_FRAMES:
    _s3(_sid, 's', _S3_BOARD_OPEN, '')
_s3('crew-card-answer', 's', '<span class="btn">Answer</span><span class="ghost">Open</span>', '<span class="btn">Answer</span>')
_s3('crew-card-answer', 'd', 'In the beta a task that needs you shows its reason, read-only, with Open.',
    'In the beta a task that needs you shows its reason, read-only; the app’s card has no Open and no Answer.')
_s3('crew-decisions', 's', '<li>Actions: Reassign engine, Cancel, Add check, Answer, Open</li>',
    '<li>Actions: Cancel and Re-run checks (built, each behind a confirm); Reassign engine, Add check, Answer and Open are Planned</li>')

# ======================================================================================================== (3) "live" is recorded for a crew_ask reply on any engine (bus/post.rs:299-310)
for _r in SECTIONS:
    if _S3_LEGEND_OLD in _r[4]:
        _s3(_r[1], 's', _S3_LEGEND_OLD, _S3_LEGEND_NEW)
_s3('lanes-main', 'd',
    'marked “live” (handed to a turn in progress, only for an engine that can be steered mid-turn) or “next turn” (queued, or sent with the next prompt, as for every ACP engine).',
    'marked “live” (handed to a turn in progress, or returned to a crew_ask call that is waiting for it; any other message to an engine that can’t be steered mid-turn is not live) or “next turn” (queued, or sent with the next prompt, as for an ACP engine’s ordinary messages).')
_s3('levels-explain', 's', 'An engine that can’t be steered does not say “live”, and',
    'An engine that can’t be steered does not say “live”, except for an answer returned to a waiting crew_ask call (crew-map-acp), and')
_s3('flow-running', 'd', 'Nothing says “live” for an ACP engine; codex steers mid-turn, opencode would say “next turn”.',
    'A message to an ACP engine says “next turn”, not “live” (the one exception, an answer returned to a waiting crew_ask call, is in crew-map-acp); codex steers mid-turn, opencode would say “next turn”.')
_s3('lane-anatomy', 'd', 'Nothing here claims “live” for an ACP engine.', 'Nothing here claims “live” for an ACP engine’s ordinary messages (the one exception is in crew-map-acp).')

# ======================================================================================================== (6) a same-engine Security review raises the task to High (controls.rs:389, review_controls.rs:143 and :169-229)
_S3_RAISE = _S3_CORE + 'review/controls.rs:389-424'
_s3('tag-same-engine', 'd',
    'A same-engine review, code or Security, is badged and never changes the task’s risk (see the next frame).',
    'A same-engine code review is badged and the code does not raise the task’s risk for it; a same-engine Security review raises the task to High (see the next frame; ' + _S3_RAISE + ').')
_s3('tag-same-engine', 'd', 'A tag never moves a Security review below the lead tier.',
    'A tag is not meant to move a Security review below the lead tier (the Security lane runs at the lead tier: ' + _S3_CORE + 'review/lanes.rs:8 and :35-50).')
_s3('tag-same-engine-security', 'd',
    'It never changes the risk tier; this task is Medium because of its path.',
    'It raises the task to High risk: on its path alone this task is Medium, and a same-engine Security review lifts it to High (code ' + _S3_RAISE + '; test ' + _S3_TESTS + 'review_controls.rs:143 and :169-229).')
_s3('tag-same-engine-security', 'd', 'Crew still never lets a tag move the Security review below the lead tier.',
    'A tag is not meant to move the Security review below the lead tier (' + _S3_CORE + 'review/lanes.rs:8 and :35-50).')
_s3('tag-same-engine-security', 's', '<span class="aprk rmd">Medium</span>', '<span class="aprk rhi">High</span>')
_s3('tag-same-engine-security', 's', '<h6>It does not change the risk</h6>', '<h6>The badge raises the risk to High</h6>')
_s3('tag-same-engine-security', 's',
    'The task is Medium because of its path (auth/redirect.ts, an auth path). The badge stays on the lane and in the PR proof. The tier comes only from the paths, the size and the revert rate.',
    'On its path alone the task is Medium (auth/redirect.ts, an auth path). A same-engine Security review raises it to High, and the badge stays on the lane and in the PR proof. Without it the tier comes from the paths, the size and the revert rate.')
_s3('proof-same-engine', 'd',
    'The badge never changes the task’s risk, and the proof says so. It is never hidden and never shown as an independent review.',
    'The badge goes with a risk change: a same-engine Security review raises the task to High (' + _S3_RAISE + '), and the proof says so. It is meant to be neither hidden nor shown as an independent review.')
_s3('proof-same-engine', 's',
    'weaker evidence than a different vendor’s. The risk tier is unchanged.',
    'weaker evidence than a different vendor’s. The task is treated as High risk.')
_s3('risk-raised', 'd',
    'A same-engine Security review does not enter the tier: it only carries a badge on its lane (see tag-same-engine-security).',
    'A same-engine Security review also raises a task to High (see tag-same-engine-security; ' + _S3_RAISE + '); this change is High without one, so none is listed.')

# ======================================================================================================== (7) lane cap 64 (flow/mod.rs:36, no test); no cap on checks in the key schema (checks: minItems 1, no maxItems)
for _r in SECTIONS:
    if _S3_BAND_OLD in _r[4]:
        _s3(_r[1], 's', _S3_BAND_OLD, _S3_BAND_NEW)
_s3('flow-artifacts', 's', '<b>3 checks, no limit</b>', '<b>3 checks</b>')
_s3('flow-all', 'd', 'Review stages show how many reviewer lanes ran (×3), with no limit.',
    'Review stages show how many reviewer lanes ran (×3); a task shows at most 64 lanes (flow-lanes-many).')
_s3('lane-add', 'd', 'There is no limit on lanes.', 'A task shows at most 64 lanes (flow-lanes-many).')
_s3('crew-card-addcheck', 'd', 'Checks are unlimited and can be added at any time, also after a pass.',
    'The answer-key schema sets no maximum number of checks (docs/crew/protocol/schemas/answer-key.schema.json: checks has minItems 1 and no maxItems), and a check is meant to be addable at any time, also after a pass.')
_s3('report-add-check', 's', 'There is no limit on how many a task has, and you can add one after it passed.',
    'The answer-key schema sets no maximum number of checks a task has, and a check is meant to be addable after the task passed.')

# ======================================================================================================== (8) flow-long-loop: one reviewed task gets at most 3 fix briefs (review/README.md:57-58, tests/review_fix.rs:189-235)
_s3('flow-long-loop', 's', '1 to 5 · 4 findings fixed ▸', '1 to 5 · 2 findings fixed ▸')
_s3('flow-long-loop', 's', '</b> · fix brief from F5 and F6</span>', '</b> · fix brief from F3</span>')
_s3('flow-long-loop', 's', '<span class="num">F1–F4</span><b style="font-weight:400">4 earlier findings, each confirmed and sent back once</b>',
    '<span class="num">F1–F2</span><b style="font-weight:400">2 earlier findings, each confirmed and sent back once</b>')
_s3('flow-long-loop', 's', '<span>found r1–r4 · fixed r2–r5</span>', '<span>found r1–r2 · fixed r2–r3</span>')
_s3('flow-long-loop', 's', '<span class="num">F5</span>', '<span class="num">F3</span>')
_s3('flow-long-loop', 's', '<span class="num">F6</span>', '<span class="num">F4</span>')
_s3('flow-long-loop', 'd', 'Only confirmed findings sent the task back.', 'Of the reviews, only confirmed findings sent the task back.')
_s3('flow-long-loop', 'd',
    ', so the 7 rounds drawn here go past that limit.',
    ', one per lane and file. The history drawn stays inside that limit: F1, F2 and F3 each get one brief, and F4, a return of F1 in the place where F1 already had its brief, gets none and waits for a person; the other loops back to Build came from failed checks.')

# ======================================================================================================== (9) Send back to Build and Switch this repo to Full: the app has YouPanel.tsx (built) but no screen wires it (hidden)
_S3_SEND = '<span class="ghost">Send back to Build</span>'
_S3_SEND_NEW = '<span class="ghost">Send back to Build' + _S3_PILL + '</span>'
_S3_SWITCH = '<span class="ghost">Switch this repo to Full</span>'
_S3_SWITCH_NEW = '<span class="ghost">Switch this repo to Full' + _S3_PILL + '</span>'
for _sid in ('flow-you-blocked', 'flow-you-waiting-on', 'flow-you-off', 'risk-high-on'):
    _s3(_sid, 's', _S3_SEND, _S3_SEND_NEW)
for _sid in ('flow-you-waiting-on', 'risk-high-on'):
    _s3(_sid, 's', _S3_SWITCH, _S3_SWITCH_NEW)
_s3('flow-you-blocked', 'd', 'Pause crew and Stop crew are marked Planned:',
    'Send back to Build is Planned (' + _S3_YOU + '). Pause crew and Stop crew are marked Planned:')
_s3('flow-you-off', 'd', 'Approve, don’t merge is Planned: the app draws only the inert Review button.',
    'Approve, don’t merge is Planned: the app draws only the inert Review button. Send back to Build is Planned too (' + _S3_YOU + ').')
_s3('flow-you-waiting-on', 'd', 'Pause crew and Stop crew are marked Planned:',
    'Send back to Build and Switch this repo to Full are Planned (' + _S3_YOU + '). Pause crew and Stop crew are marked Planned:')
_s3('risk-high-on', 'd', 'Add reviewer, which adds a reviewer lane, is Planned.',
    'Send back to Build and Switch this repo to Full are Planned (' + _S3_YOU + '). Add reviewer, which adds a reviewer lane, is Planned.')

# ======================================================================================================== (10) the absolute words of crew-decisions still unchecked (pass 112 follow-up 4)
_s3('crew-decisions', 's', 'in each engine’s own unit (tokens or cost), and never one mixed percentage.',
    'in each engine’s own unit (tokens or cost), and is meant to show no one mixed percentage (the usage line is Planned).')
_s3('crew-decisions', 's', 'and never swaps engines on its own.', 'and is not meant to swap engines on its own.')
_s3('crew-decisions', 's', 'so the two never collide.', 'so the two are not meant to collide.')
_s3('crew-decisions', 's', '“Run it anyway” stays on every skipped stage.', '“Run it anyway” is meant to stay on every skipped stage (the app’s Flow draws none).')
_s3('crew-decisions', 's', 'replay keeps the full event log for every task: the ledger keeps every event.',
    'replay is meant to keep the full event log for every task: the ledger is meant to keep every event (the app has no replay yet).')
_s3('crew-decisions', 'd', 'The decision of record “Map or list” is Planned:',
    'Checked in pass 114 and softened to “meant to”: “never one mixed percentage” (the usage line is Planned; the dashboard does not add across units: ' + _S3_CORE + 'dashboard.rs:209 and :500-511), “never swaps engines on its own” and “the two never collide” '
    '(no @ tag code in ' + _S3_CORE + 'router), “Run it anyway stays on every skipped stage” (docs/crew.md:582; the app’s Flow draws no such button) and “the ledger keeps every event” (no replay in web/src). '
    'The decision of record “Map or list” is Planned:')

# ======================================================================================================== apply
_S3_BEFORE = list(SECTIONS)
_S3_IDS = [r[1] for r in SECTIONS]
_S3_POS = {i: n for n, i in enumerate(_S3_IDS)}
assert len(_S3_IDS) == len(set(_S3_IDS)), 'duplicate section ids'
_S3_FIELD = {'d': 3, 's': 4}
_S3_DONE = {}     # (id, field) -> number of replacements made in this run
for _sid, _fld, _old, _new, _count in _S3_EDITS:
    assert _sid in _S3_POS, ('no section', _sid)
    _row = list(SECTIONS[_S3_POS[_sid]])
    _k = _S3_FIELD[_fld]
    _text = _row[_k]
    assert _text.count(_old) == _count, ('sweep 3', _sid, _fld, _text.count(_old), _old[:90])
    _row[_k] = _text.replace(_old, _new)
    if _fld == 's':
        assert _row[_k].count('<div') == _row[_k].count('</div>'), _sid
    SECTIONS[_S3_POS[_sid]] = tuple(_row)
    _S3_DONE[(_sid, _fld)] = _S3_DONE.get((_sid, _fld), 0) + _count

_S3_EDITED = {(e[0], e[1]) for e in _S3_EDITS}
assert [r[1] for r in SECTIONS] == _S3_IDS and len(SECTIONS) == len(_S3_BEFORE)
for _a, _b in zip(_S3_BEFORE, SECTIONS):
    assert _a[0] == _b[0] and _a[1] == _b[1] and _a[2] == _b[2], ('group, id or title changed', _a[1])
    for _fld, _k in _S3_FIELD.items():
        if (_a[1], _fld) in _S3_EDITED:
            if (_a[1], _fld) in _S3_DONE:
                assert _a[_k] != _b[_k], ('field did not change', _a[1], _fld)
        else:
            assert _a[_k] == _b[_k], ('a field changed outside the edits', _a[1], _fld)
# the stale phrase is gone from every caption and stage, and the legend and the band carry no old text
for _r in SECTIONS:
    for _k in (3, 4):
        assert 'Available when the write route ships' not in _r[_k], ('stale write-route phrase left', _r[1])
        assert _S3_LEGEND_OLD not in _r[_k] and _S3_BAND_OLD not in _r[_k], ('old legend or band left', _r[1])
_S3_SIDS = sorted({s for s, f in _S3_DONE})
_S3_PIC = sorted({s for s, f in _S3_DONE if f == 's'})
print('crew sweep 3: changed %d fields in %d sections (%d stages)' % (len(_S3_DONE), len(_S3_SIDS), len(_S3_PIC)) if _S3_DONE else 'crew sweep 3: already applied')
