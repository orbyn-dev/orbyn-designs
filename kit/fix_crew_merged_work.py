"""Crew frames follow the app work merged since the pause (2026-11-16): #582 (Taskboard checks line), #588, #587, #585, #586.
Executed by crew.py (exec in its namespace, after fix_crew_approval_card.py, before build()), so it reuses _tb_get / _tb_put (fix_crew_taskboard.py) and SECTIONS.
Idempotent: crew.py rebuilds the page from its sources; every edit asserts the text it replaces, and a card that already has the new line is skipped.

Read from the app, read only (orbyn-dev/orbyn-engineering origin/main): web/src/features/crew/board/model.ts (checksLine: "N of M checks passed", "1 of 1 check passed"),
BoardView.tsx (the line sits under the engine block, as a plain line, only when the card has counts), crates/orbyn-core/src/crew/flow/cells.rs (check_counts: only a passed task has them;
failed, verifying, needs_person, stopped and cancelled have none) and crates/orbyn-contracts/src/crew/flow_board.rs (FlowChecks: two counts, never a check, its id, command or text).

A  #582 Taskboard card: the old frames drew "N of M checks" with a bar on every verifying-or-later card (After first board). Now:
   - a Passed card (and the risk-tier cards, which are passed tasks that merged or wait to merge) says "N of M checks passed", small t3 text, no bar, no pill (it is built);
   - every other state's card (Verifying here) shows no count and no bar. The sentences that said otherwise (crew-board, crew-board-expanded, crew-card, crew-board-narrow-panel, tag-board) say what the code does.
B  #588 (Full access covers the thread only; a worker's approval waits as long as the approval, 30 minutes by default): no Crew frame says a worker approval expires after about a minute or that Full access covers workers. No change here.
C  #587 (the start answer's route also carries tier, role and lane): it is the answer a tool returns to the lead; no Crew frame shows it. The Route card frames are the Flow zoom's route, a different surface. No change.
D  #585 (crew_start schema and brief errors), #586 (a leak refusal names the field; ledger rows carry actor): the web ignores the actor and shows no leak refusal text. No frame shows them. No change.
"""
import re as _re

_MW = {}
_CK = _re.compile(r'<div class="ck"><div class="bar">(?:<i[^>]*></i>)+</div>(\d+) of (\d+) checks?</div>(<div><span class="cwpv" style="margin-left:0">After first board</span></div>)?')
_COL = _re.compile(r'class="cwch[^"]*"><span class="st [a-z]+">(?:<i[^>]*></i>)?([^<]*)<')
_KEEP_COL = _re.compile(r'^(Passed|[A-Za-z]+ · (Full|On))$')


def _mw_log(item, i):
    _MW.setdefault(item, [])
    if i not in _MW[item]:
        _MW[item].append(i)


def _mw_line(passed, of):
    return '<div class="ck">%s of %s %s passed</div>' % (passed, of, 'check' if of == '1' else 'checks')


def _mw_cards(txt):
    out, last, kept, dropped = [], 0, 0, 0
    for m in _CK.finditer(txt):
        cols = [c for c in _COL.finditer(txt[:m.start()])]
        col = cols[-1].group(1) if cols else None
        out.append(txt[last:m.start()])
        if col is None:
            # crew-card: the anatomy card is drawn as a passed task
            out.append(_mw_line('3', '3')); kept += 1
        elif _KEEP_COL.match(col):
            out.append(_mw_line(m.group(1), m.group(2))); kept += 1
        else:
            dropped += 1
        last = m.end()
    out.append(txt[last:])
    return ''.join(out), kept, dropped


for _g, _i, _t, _d, _s in list(SECTIONS):
    _new, _k, _x = _mw_cards(_s)
    if _new != _s:
        _tb_put(_i, 's', _new)
        if _k:
            _mw_log('A passed cards say N of M checks passed', _i)
        if _x:
            _mw_log('A other states show no count', _i)


def _mw_sub(i, where, old, new):
    txt = _tb_get(i, where)
    if new in txt and old not in txt:
        return
    assert txt.count(old) == 1, ('fix_crew_merged_work', i, where, old[:90], txt.count(old))
    _tb_put(i, where, txt.replace(old, new))
    _mw_log('A sentences', i)


_MW_BOARD = ('The checks count (“2 of 3 checks”) shows for a task that is verifying or later, and is After first board.',
             'A passed task’s card says how many checks passed (“3 of 3 checks passed”): two counts and nothing else, never a check’s name, id or command. '
             'A task that is verifying, failed, needs you, stopped or cancelled shows no count.')
_mw_sub('crew-board', 'd', *_MW_BOARD)
_mw_sub('crew-board-expanded', 'd', *_MW_BOARD)
_mw_sub('crew-card', 'd', 'The checks count is After first board; Cancel reads',
        'The checks line shows on a passed task only; Cancel reads')
_mw_sub('crew-card', 's',
        'For a task that is verifying or later: the count, “1 of 3 checks”, and a bar (green passed, red failed, grey not run yet; here one failed). No limit on the number. '
        '<span class="cwpv">After first board</span>',
        'On a passed task only: “3 of 3 checks passed”, two counts and nothing else (never a check’s name, id or command). A task that is verifying, failed, needs you, stopped or cancelled shows no count.')
_mw_sub('crew-board-narrow-panel', 'd', 'the checks count shows for a task that is verifying or later (After first board)',
        'a passed task’s card adds “N of M checks passed”')
_mw_sub('tag-board', 'd', 'under its checks', 'under its lease line')

for _k, _v in sorted(_MW.items()):
    print('crew merged work: %s: %d frames' % (_k, len(_v)))
