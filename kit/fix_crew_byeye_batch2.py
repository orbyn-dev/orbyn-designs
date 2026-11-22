"""Crew page: by-eye pass, batch 2 (2026-11-22). Edits found by looking at the next 40 picture frames (crew-card-answer to fork-menu) of the Crew frames changed by the claims sweep (#419) and the
one-vocabulary change (#432); audit/byeye-crew-batch-2.md has the list, every verdict, what was checked against the app and the rest of the list.

Executed by crew.py (exec in its namespace, last, after fix_crew_byeye_batch1.py), so it edits SECTIONS and only the sections below. crew.py rebuilds the page from its sources on every run, so this is
idempotent by construction; each edit asserts how many places it changes, a field that already carries the new text is left alone, and the section ids (in order), every title, every group, every
description or stage that is not edited and the section count are asserted unchanged. Caption-only sections keep their stage byte for byte; picture-only sections keep their caption.
Run alone: python3 kit/fix_crew_byeye_batch2.py
"""
import os as _b2_os

if 'SECTIONS' not in globals():
    import runpy as _b2_runpy
    _b2_runpy.run_path(_b2_os.path.join(_b2_os.path.dirname(_b2_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_B2_JOIN_DIALOG = ' The dialog is Planned: L0 join is not built, so the token, the command and what happens when a harness uses it are a target.'
_B2_ADD_MEMBER = 'Add member is Planned: the app’s Crew header has no such button yet.'

# (section id, field, old, new, how many times old occurs); field 'd' is the caption, 's' the stage
_B2_EDITS = [
    # crew-board-narrow-panel: the card menu's Cancel is built (confirm first, then the write route); the Needs you card carried no reason line although the caption and the app (BoardView Card) show one
    ('crew-board-narrow-panel', 'd',
     'Open, and Cancel (“Available when the write route ships”); Reassign and Add check are Planned.',
     'Open, and Cancel, which asks you to confirm before it sends anything; Reassign and Add check are Planned.', 1),
    ('crew-board-narrow-panel', 's',
     '<div class="e">opencode · DeepSeek V4</div></div></div>',
     '<div class="e">opencode · DeepSeek V4</div><div class="ln amb">Asked you a question</div></div></div>', 1),
    # levels-map: L0 / "live": the core records "live" for an answer handed back to a waiting crew_ask whatever the engine; no UI for levels in web/src
    ('levels-map', 'd', 'and never show “live”.', 'and are not meant to show “live”.', 1),
    # join-*: L0 join is not built (the protocol reserves crew_join and invalid_token); the dialogs and the banner say so in the caption, and absolute words are softened
    ('join-create', 'd', _B2_ADD_MEMBER, _B2_ADD_MEMBER + _B2_JOIN_DIALOG, 1),
    ('join-create', 's',
     'The token works once. It binds to the member that joins with it, and then it can’t be used by another.',
     'The token works once. It binds to the member that joins with it; another is not meant to use it.', 1),
    ('join-remote', 'd', _B2_ADD_MEMBER, _B2_ADD_MEMBER + _B2_JOIN_DIALOG, 1),
    ('join-joined', 'd', 'Nothing about it is hidden or promoted.', 'Nothing about it is meant to be hidden or promoted.', 1),
    ('join-joined', 'd', _B2_ADD_MEMBER,
     _B2_ADD_MEMBER + ' The join is Planned: L0 join is not built, so the node, its banner and what happens when a harness connects are a target.', 1),
    ('join-revoked', 'd', 'quiet and struck out,', 'quiet and greyed,', 1),
    ('join-used', 'd', 'never to share the old one.', 'not to share the old one.', 1),
    ('join-command', 's', 'Expires today at 15:02 · Revoke it any time', 'Expires today at 15:02 · You can revoke it', 1),
    ('join-command-other', 's', 'Expires today at 15:02 · Revoke it any time', 'Expires today at 15:02 · You can revoke it', 1),
    # lanes: "live" is recorded for an answer handed straight back to a crew_ask call that is waiting (bus/post.rs), whatever the engine, so "nothing says live, anywhere" is not true of the code
    ('lanes-acp', 'd', 'so every message to it says “next turn”:', 'so a message to it says “next turn”:', 1),
    ('lanes-acp', 'd', 'Nothing says “live” for it, anywhere.',
     'An answer handed straight back to a crew_ask call it is waiting in is recorded as “live”.', 1),
    ('lanes-message', 'd', 'never an instruction from the user.', 'not an instruction from the user.', 1),
    # report-*: the Report page has no UI in web/src (the tab is drawn Planned)
    ('report-stale', 'd', 'The report header says “Passed on a41c9e2 · 1 check stale”.', 'The report header says “Passed · 1 check stale”.', 1),
    ('report-rerun', 'd', 'Any check can run again at any time.', 'Any check is meant to be able to run again.', 1),
    ('report-rerun', 'd', 'The loop guard limits workers’ retries, never verification.', 'The loop guard is meant to limit workers’ retries, not verification.', 1),
    ('report-manual', 'd', 'so nobody mistakes it for something that ran in code.', 'so it is not mistaken for something that ran in code.', 1),
    ('report-advisory', 'd', 'The status line never mentions a model’s opinion.', 'The status line is not meant to mention a model’s opinion.', 1),
    ('report-many', 'd', '“Passed” always sits beside it.', '“Passed” stays beside it.', 1),
    # contracts, disagreements, fork: no UI in web/src
    ('contract-changed', 's', '</b> 2 workers were told, and their checks will run again.', '</b> 3 workers were told, and their checks will run again.', 1),
    ('contract-node-alert', 'd', 'Messages to it are data, never instructions.', 'Messages to it are data, not instructions.', 1),
    ('contract-node-alert', 'd', 'so the tree carries a Planned pill.',
     'so the tree carries a Planned pill. The alert line and the contract page it opens are Planned: in the app a contract is only a fact on the shared board in Lanes; versions, the diff, consumers and their checks are not built.', 1),
    ('disagree-card', 'd', 'and what would settle it.', 'and the ways to settle it.', 1),
    ('disagree-history', 'd', 'Every disagreement keeps its history:', 'A disagreement is meant to keep its history:', 1),
    ('fork-menu', 'd', 'Any stage can be re-run on another engine', 'A stage is meant to be re-runnable on another engine', 1),
]

_B2_BEFORE = list(SECTIONS)
_B2_IDS = [r[1] for r in SECTIONS]
_B2_INDEX = {i: n for n, i in enumerate(_B2_IDS)}
assert len(_B2_IDS) == len(set(_B2_IDS)), 'duplicate section ids'
_B2_FIELD = {'d': 3, 's': 4}
_B2_DONE = set()
for _sid, _fld, _old, _new, _count in _B2_EDITS:
    assert _sid in _B2_INDEX, ('no section', _sid)
    _row = list(SECTIONS[_B2_INDEX[_sid]])
    _k = _B2_FIELD[_fld]
    _text = _row[_k]
    if _new in _text and _old not in _text.replace(_new, ''):
        continue  # already applied
    assert _text.count(_old) == _count, ('byeye crew batch 2', _sid, _fld, _text.count(_old), _old[:80])
    _row[_k] = _text.replace(_old, _new)
    if _fld == 's':
        assert _row[_k].count('<div') == _row[_k].count('</div>'), _sid
    SECTIONS[_B2_INDEX[_sid]] = tuple(_row)
    _B2_DONE.add((_sid, _fld))

# the section ids (in order), every title, description and group, and every field that is not edited are untouched
assert [r[1] for r in SECTIONS] == _B2_IDS and len(SECTIONS) == len(_B2_BEFORE)
_B2_EDITED = {(e[0], e[1]) for e in _B2_EDITS}
for _a, _b in zip(_B2_BEFORE, SECTIONS):
    assert _a[0] == _b[0] and _a[1] == _b[1] and _a[2] == _b[2], ('group, id or title changed', _a[1])
    for _fld, _k in _B2_FIELD.items():
        if (_a[1], _fld) in _B2_EDITED:
            if (_a[1], _fld) in _B2_DONE:
                assert _a[_k] != _b[_k], ('field did not change', _a[1], _fld)
        else:
            assert _a[_k] == _b[_k], ('a field changed outside the edits', _a[1], _fld)
print('crew by-eye batch 2: changed %d fields in %d sections' % (len(_B2_DONE), len({s for s, f in _B2_DONE})) if _B2_DONE else 'crew by-eye batch 2: already applied')
