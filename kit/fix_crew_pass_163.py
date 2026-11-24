"""Crew pass 163: kc2-close-lead-could-not-stop drawn in the app's words (lead ruling: the app's words win).
Executed by crew.py (exec in its namespace, LAST, after pass 162). It CHANGES one section, kc2-close-lead-could-not-stop (id and position stable): the Board card and
the Needs you row are redrawn exactly as pass 162 drew them in kc2-close-lead-could-not-stop-board (one amber line "Could not stop · The worker could not be stopped.
Stop it again.", primary Stop again, kind, "updated now", card menu, "GPT-5.5 · Medium", "owner Lead"; the row as the app draws it). Removed because the app does not draw them
and none is a deliberate design element: the two-line "Its worker may still be running.", the locked-files line, the ghost button, the row's "cancelled when ... was settled" note
and its Planned pill, and the header Planned pill (nothing in the picture is planned any more: the settle that leads here is built too, see the caption). Caption and title rewritten;
the old caption's absolutes ("it never restarts the task", "Crew has no task transfer today", "Today Settle and Archive only change the thread") are gone.

App read only through `git show origin/main:<path>` on repo/orbyn-engineering (origin/main b5f60561c; HEAD never moved; web/src/features/crew/board and needsyou unchanged since
75cb562e9, the commit pass 162 read): board/BoardView.tsx (Card), needsyou/assemble.ts (couldNotStopItems), lead/closeLead.ts, workspace/sidebar/threadActions.ts (toastClosed),
crates/orbyn-core/src/crew/close_lead.rs; tests board/board.test.tsx, needsyou/couldNotStop.test.tsx, lead/closeLead.test.tsx, crates/orbyn-core/src/crew/tests/close_lead.rs.

Asserts: the section is found once; every replacement matches once; the new picture holds the app's words and none of the old ones; it is byte-equal to the picture of
kc2-close-lead-could-not-stop-board; every other section is equal before and after; ids, order and count are stable; the picture is tag-balanced.
Idempotent: a second exec finds the new title and does nothing. Alone: python3 kit/fix_crew_pass_163.py
"""
import os as _os
import re as _re163
from html.parser import HTMLParser as _HP163

if 'SECTIONS' not in globals():
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_ID163 = 'kc2-close-lead-could-not-stop'
_BOARD163 = 'kc2-close-lead-could-not-stop-board'
_NAME163 = 'Add tests for the redirect, including //evil.com'
_LINE163 = 'The worker could not be stopped. Stop it again.'
_B163 = 'web/src/features/crew/board/board.test.tsx'
_N163 = 'web/src/features/crew/needsyou/couldNotStop.test.tsx'
_L163 = 'web/src/features/crew/lead/closeLead.test.tsx'
_R163 = 'crates/orbyn-core/src/crew/tests/close_lead.rs'
_D163 = 'a card whose worker could not be stopped (kc2-close-lead-could-not-stop)'

_TITLE163 = 'A task whose worker could not be stopped after a settle: the Board and Needs you'
_CAP163 = (
    'Built and merged (read at origin/main b5f60561c). Settling or archiving a lead thread that started live Crew work asks first, then cancels each of those tasks one by one and answers with the ids it closed and the ids it could not '
    '(' + _L163 + ' “cancels on confirm, patches the thread, says how many, and leaves no Undo”; ' + _R163 + ' a_task_that_cannot_be_stopped_is_named_and_the_others_and_the_thread_still_close: '
    'the thread still closes, the others are cancelled, and a failed stop keeps the task’s state). '
    'This frame is what is left when one worker could not be stopped. The settle’s toast names the task, says it “could not be stopped” and offers Open task '
    '(' + _L163 + ' “says a failed task could not be stopped, with a way to open it”). The task is a card in the Board’s Needs you column, on the Needs you amber ground, and a row in the Needs you inbox. '
    'The card draws its kind, “updated now”, the card menu, the name, the engine and the model with its effort, “owner Lead”, then one amber line, “Could not stop · ' + _LINE163 + '”, and one button, Stop again. '
    'The row is headed “Could not stop: ' + _NAME163 + '”, with the engine and model, the same sentence, Stop again and Open task, and no Dismiss. '
    'Covered, web: ' + _B163 + ' ' + _D163 + ' “says Could not stop with the service\'s reason, not a question, and draws Stop again under it” (the amber line word for word, the button), '
    '“sends one POST to the task\'s cancel and says what the service answered” (one click sends one cancel call, so Stop again asks nothing first) and “still draws a needs_person card\'s own amber line, and no Stop again”; '
    + _N163 + ' “is a row with the task\'s name, its engine and model, the service\'s sentence, Stop again and Open task, and no Dismiss” and “Open task opens the task on the Flow view”. '
    'Drawn as the app draws it and asserted by no test on this card: the kind, “updated now”, the card menu, the engine and model lines and “owner Lead” (board.test.tsx asserts “owner Lead” on another card), and the amber ground. '
    'The picture is the one in kc2-close-lead-could-not-stop-board; this frame adds the settle that leads to it. The earlier drawing of this card (two lines, “Its worker may still be running.”, a locked-files line, a ghost button) is gone: the app’s words win. '
    'The other rails are sample data: Stopped · Cancelled holds the two tasks the settle did close, and the app’s own sample cards in Queued, Routed, Running and Passed are not drawn. Sample data: thread, task and engine names and counts are examples.'
)

_CARD163 = (
    '<div class="cwcard cneeds"><div class="k" style="flex-wrap:wrap"><b>test</b><span>updated now</span>'
    '<span class="icb" role="button" aria-label="Actions for ' + _NAME163 + '" aria-haspopup="menu" aria-expanded="false" style="margin-left:auto"><svg class="ic sm" aria-hidden="true"><use href="#i-more"/></svg></span></div>'
    '<div class="t">' + _NAME163 + '</div>'
    '<div class="e"><b style="font-weight:500;color:var(--t1)">codex</b><span class="mdl">GPT-5.5 · Medium</span></div>'
    '<div class="ln">owner Lead</div>'
    '<div class="ln amb"><span><b>Could not stop</b> · ' + _LINE163 + '</span></div>'
    '<div class="ln"><span class="btn sm" role="button" aria-label="Stop again: ' + _NAME163 + '">Stop again</span></div></div>'
)
_ROW163 = (
    '<div class="nyi"><span class="rk">1</span><div class="tt"><b>Could not stop: ' + _NAME163 + '</b>'
    '<div class="m"><span>codex · GPT-5.5</span></div><div class="cost">' + _LINE163 + '</div></div>'
    '<div class="ac"><span class="btn">Stop again</span><span class="ghost">Open task</span></div></div>'
)

_PRE163 = list(SECTIONS)
_hits163 = [k for k, s in enumerate(SECTIONS) if s[1] == _ID163]
assert len(_hits163) == 1, ('pass163: frame not found once', len(_hits163))
_k163 = _hits163[0]
_g163, _, _t163, _c163, _p163 = SECTIONS[_k163]
if _t163 == _TITLE163:
    print('crew pass 163: already applied, nothing to do')
else:
    def _sub163(s, pattern, new):
        s2, n = _re163.subn(pattern, lambda m: new, s, flags=_re163.S)
        assert n == 1, ('pass163: pattern matched', n, pattern[:80])
        return s2

    _pic163 = _p163
    _pic163 = _sub163(_pic163, r'<div class="cwcard cneeds">.*?<span class="ghost sm" role="button">Stop again</span></div></div>', _CARD163)
    _pic163 = _sub163(_pic163, r'<div class="nyi">.*?<span class="ghost">Open task</span></div></div>', _ROW163)
    _pill163 = '<span class="cwpv" title="Planned: not built in the beta">Planned</span></h3>'
    assert _pic163.count(_pill163) == 1
    _pic163 = _pic163.replace(_pill163, '</h3>')

    for _w in ['Could not stop</b> · ' + _LINE163, 'Could not stop: ' + _NAME163, 'owner Lead', 'GPT-5.5 · Medium', 'updated now', 'Actions for ' + _NAME163]:
        assert _w in _pic163, ('pass163: app words missing', _w)
    for _w in ['Its worker may still be running.', 'auth/*.test.ts', 'cancelled when', 'Planned', 'ln amb">Could not stop</div>', 'ghost sm', '#i-lock']:
        assert _w not in _pic163, ('pass163: earlier words left', _w)
    assert _pic163.count('Stop again') == 3 and 'Undo' not in _pic163 and 'Dismiss' not in _pic163
    for _w in ['never', 'no task transfer', 'Planned, not built', 'Its worker may still be running']:
        assert _w not in _CAP163.replace('(two lines, “Its worker may still be running.”, a locked-files line, a ghost button)', ''), ('pass163: caption word', _w)

    _bd163 = [s for s in SECTIONS if s[1] == _BOARD163]
    assert len(_bd163) == 1 and _bd163[0][4] == _pic163, 'pass163: picture differs from the -board frame'

    class _Bal163(_HP163):
        VOID = {'br', 'img', 'input', 'meta', 'link', 'hr', 'use', 'path', 'circle', 'rect', 'line', 'polyline', 'polygon', 'ellipse', 'source'}

        def __init__(self):
            super().__init__(convert_charrefs=True)
            self.stack = []
            self.bad = 0

        def handle_starttag(self, tag, attrs):
            if tag not in self.VOID:
                self.stack.append(tag)

        def handle_startendtag(self, tag, attrs):
            pass

        def handle_endtag(self, tag):
            if tag in self.VOID:
                return
            if self.stack and self.stack[-1] == tag:
                self.stack.pop()
            else:
                self.bad += 1

    _b163 = _Bal163()
    _b163.feed(_pic163)
    assert _b163.bad == 0 and not _b163.stack, ('pass163: unbalanced', _b163.bad, _b163.stack[:3])

    SECTIONS[_k163] = (_g163, _ID163, _TITLE163, _CAP163, _pic163)

    assert len(SECTIONS) == len(_PRE163), 'pass163: count changed'
    assert [s[1] for s in SECTIONS] == [s[1] for s in _PRE163], 'pass163: ids or order changed'
    assert [s for k, s in enumerate(SECTIONS) if k != _k163] == [s for k, s in enumerate(_PRE163) if k != _k163], 'pass163: another section changed'
    print('crew pass 163: changed 1 section (%s), added 0; screens %d' % (_ID163, len(SECTIONS)))
