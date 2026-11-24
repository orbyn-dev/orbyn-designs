"""Crew pass 162: the KC2 Board card for a task whose worker could not be stopped, drawn as the app does (app PR #1434, merged).
Executed by crew.py (exec in its namespace, LAST, after pass 160). It ADDS one section, kc2-close-lead-could-not-stop-board, right after
kc2-close-lead-could-not-stop (same layout and size: its picture is that frame's picture with the card, the row and the header pill redrawn),
and changes no other section.

App read only through `git show origin/main:<path>` on repo/orbyn-engineering (origin/main 75cb562e9, the merge of #1434; HEAD never moved):
web/src/features/crew/board/BoardView.tsx (Card), board.css, model.ts, CardMenu.tsx; web/src/features/crew/needsyou/NeedsYou.tsx (NeedsRow),
assemble.ts (couldNotStopItems, WORKER_MAY_RUN); tests board.test.tsx and couldNotStop.test.tsx; mock/board.ts and mock/needsyou.ts for the sample.

Asserts the section did not exist, that the source section is found once, that every replacement matches once, that the new picture holds the
app's words and none of the design's old ones, that every other section is equal before and after, that ids and order are stable, and that
the new picture is tag-balanced. Idempotent: a second exec finds the id and does nothing. Alone: python3 kit/fix_crew_pass_162.py
"""
import os as _os
import re as _re162
from html.parser import HTMLParser as _HP162

if 'SECTIONS' not in globals():
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_ID162 = 'kc2-close-lead-could-not-stop-board'
_SRC162 = 'kc2-close-lead-could-not-stop'

_NAME162 = 'Add tests for the redirect, including //evil.com'
_LINE162 = 'The worker could not be stopped. Stop it again.'
_B162 = 'web/src/features/crew/board/board.test.tsx'
_N162 = 'web/src/features/crew/needsyou/couldNotStop.test.tsx'
_D162 = 'a card whose worker could not be stopped (kc2-close-lead-could-not-stop)'

_TITLE162 = 'A task whose worker could not be stopped: the Board card and the Needs you row, as the app draws them'
_CAP162 = (
    'Built and merged (app PR #1434, read at origin/main 75cb562e9). A task whose worker could not be stopped is a cancelled, final card in the Board’s Needs you column, '
    'on the Needs you amber ground. The card draws its kind, “updated now”, the card menu, the name, the engine and the model with its effort, “owner Lead”, then one amber line, '
    '“Could not stop · ' + _LINE162 + '”, and one button, Stop again. The sentence is the service’s own; when the service sends none the card says “Its worker may still be running. Stop it again.” '
    'The same task is a row in the Needs you inbox, headed “Could not stop: ' + _NAME162 + '”, with the engine and model, the same sentence, Stop again and Open task, and no Dismiss. '
    'Web, covered: ' + _B162 + ' ' + _D162 + ' “says Could not stop with the service\'s reason, not a question, and draws Stop again under it” (the amber line word for word, the button), '
    '“sends one POST to the task\'s cancel and says what the service answered” (one click sends one cancel route call, so Stop again asks nothing first), '
    '“keeps Stop again off from another computer, with the reason” (a state not drawn here) and “still draws a needs_person card\'s own amber line, and no Stop again”; '
    + _N162 + ' “is a row with the task\'s name, its engine and model, the service\'s sentence, Stop again and Open task, and no Dismiss” and “Open task opens the task on the Flow view”. '
    'Rulings drawn: a “Could not stop” card plus a Needs you row; no Undo on either; Stop again is the person’s own cancel and has no confirm; no task transfer is drawn. '
    'Drawn as the app draws it and asserted by no test on this card: the kind, “updated now”, the card menu, the engine and model lines and “owner Lead” (the same lines every card draws; '
    'board.test.tsx asserts “owner Lead” on another card), and the amber ground. The columns around it are sample data: the app’s sample also holds cards in Queued, Routed, Running and Passed, '
    'which this crop does not draw. “Files the workers changed stay as they are.” belongs to the settle confirm (CloseLeadDialog.tsx), not to this card. '
    'Where this frame and kc2-close-lead-could-not-stop differ (that frame draws the earlier design words, “Its worker may still be running.”, a locked-files line and a “cancelled when the lead was settled” note), this frame is the app’s. '
    'How a settle leaves a task here is drawn in kc2-close-lead-result-failed. Sample data: names, engine and counts are examples.'
)

_CARD162 = (
    '<div class="cwcard cneeds"><div class="k" style="flex-wrap:wrap"><b>test</b><span>updated now</span>'
    '<span class="icb" role="button" aria-label="Actions for ' + _NAME162 + '" aria-haspopup="menu" aria-expanded="false" style="margin-left:auto"><svg class="ic sm" aria-hidden="true"><use href="#i-more"/></svg></span></div>'
    '<div class="t">' + _NAME162 + '</div>'
    '<div class="e"><b style="font-weight:500;color:var(--t1)">codex</b><span class="mdl">GPT-5.5 · Medium</span></div>'
    '<div class="ln">owner Lead</div>'
    '<div class="ln amb"><span><b>Could not stop</b> · ' + _LINE162 + '</span></div>'
    '<div class="ln"><span class="btn sm" role="button" aria-label="Stop again: ' + _NAME162 + '">Stop again</span></div></div>'
)
_ROW162 = (
    '<div class="nyi"><span class="rk">1</span><div class="tt"><b>Could not stop: ' + _NAME162 + '</b>'
    '<div class="m"><span>codex · GPT-5.5</span></div><div class="cost">' + _LINE162 + '</div></div>'
    '<div class="ac"><span class="btn">Stop again</span><span class="ghost">Open task</span></div></div>'
)

_PRE162 = list(SECTIONS)
if any(s[1] == _ID162 for s in SECTIONS):
    print('crew pass 162: already applied, nothing to do')
else:
    _hits162 = [k for k, s in enumerate(SECTIONS) if s[1] == _SRC162]
    assert len(_hits162) == 1, ('pass162: source frame not found once', len(_hits162))
    _k162 = _hits162[0]
    _g162, _, _t162, _c162, _p162 = SECTIONS[_k162]

    def _p162_sub(s, pattern, new):
        s2, n = _re162.subn(pattern, lambda m: new, s, flags=_re162.S)
        assert n == 1, ('pass162: pattern matched', n, pattern[:80])
        return s2

    _pic162 = _p162
    _pic162 = _p162_sub(_pic162, r'<div class="cwcard cneeds">.*?<span class="ghost sm" role="button">Stop again</span></div></div>', _CARD162)
    _pic162 = _p162_sub(_pic162, r'<div class="nyi">.*?<span class="ghost">Open task</span></div></div>', _ROW162)
    assert _pic162.count('<span class="cwpv" title="Planned: not built in the beta">Planned</span></h3>') == 1
    _pic162 = _pic162.replace('<span class="cwpv" title="Planned: not built in the beta">Planned</span></h3>', '</h3>')

    for _w in ['Could not stop</b> · ' + _LINE162, 'Could not stop: ' + _NAME162, 'owner Lead', 'GPT-5.5 · Medium', 'updated now', 'Actions for ' + _NAME162]:
        assert _w in _pic162, ('pass162: app words missing', _w)
    for _w in ['Its worker may still be running.', 'auth/*.test.ts', 'cancelled when', '>Planned</span>', 'ln amb">Could not stop</div>']:
        assert _w not in _pic162, ('pass162: design words left', _w)
    assert _pic162.count('Stop again') == 3 and 'Undo' not in _pic162 and 'Dismiss' not in _pic162 and 'Move' not in _pic162
    assert _pic162 != _p162 and len(_pic162) < len(_p162) + 1200

    class _Bal162(_HP162):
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

    _b162 = _Bal162()
    _b162.feed(_pic162)
    assert _b162.bad == 0 and not _b162.stack, ('pass162: unbalanced', _b162.bad, _b162.stack[:3])

    SECTIONS.insert(_k162 + 1, (_g162, _ID162, _TITLE162, _CAP162, _pic162))

    assert len(SECTIONS) == len(_PRE162) + 1
    assert [s[1] for s in SECTIONS if s[1] != _ID162] == [s[1] for s in _PRE162], 'pass162: ids or order changed'
    assert SECTIONS[_k162 + 1][1] == _ID162 and SECTIONS[_k162][1] == _SRC162
    assert [s for s in SECTIONS if s[1] != _ID162] == _PRE162, 'pass162: an existing section changed'
    assert len({s[1] for s in SECTIONS}) == len(SECTIONS), 'pass162: duplicate id'
    print('crew pass 162: added 1 section (%s), changed 0; screens %d' % (_ID162, len(SECTIONS)))
