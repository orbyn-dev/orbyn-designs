"""Crew KC3 (one needs-you): the needs-you states drawn from ONE service field, on the board, the inbox, the Review queue, the dashboard and the Map (Planned; read-only against the app).
Plan row KC3 (docs/crew.md "Kiro Crew features", parity row M23): one service field says whether a task, run or merge waits for the person; the board, inbox, Review queue and dashboard read only it;
a worker that owns live work (checks, a retry, a sub-task) reads Working, never Idle. Sources: Kiro Crew docs, reviewed for ideas, nothing copied.
Executed by crew.py (exec in its namespace, last), so it APPENDS nine sections to SECTIONS in the new group below. crew.py rebuilds the page from its sources, so a second run gives the same file.
Every frame is cut from the markup of frames that already exist (crew-board, crew-board-narrow-panel, needsyou-inbox, review-queue, dash-default, crew-map-list), so classes and words are theirs.
Asserts: ids new and unique, divs and spans balanced, every cut found exactly once, existing sections byte-identical, section count +9.
App read only through `git show origin/main:<path>` on repo/orbyn-engineering (origin/main 88ef30b57); every path named in a caption is a path of that tree.
Run alone: python3 kit/fix_crew_g3_needs_you_one_source.py
"""
import os as _os
import re as _re

if 'SECTIONS' not in globals():
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_NS_GROUP = '31. One needs you'
_NS_NEW = []
_NS_BEFORE = list(SECTIONS)

# the four reasons: the same words on every surface, because every surface reads the same field
_R_Q = 'Asked you a question'
_R_A = 'A command needs your approval'
_R_M = 'The merge waits for you'
_R_R = 'The review waits for you'
_PLANNED = '<span class="cwpv" style="margin-left:0;flex:none;white-space:nowrap">Planned</span>'
_LOCK = '<svg class="ic sm" aria-hidden="true"><use href="#i-lock"/></svg>'


def _ns_html(id_):
    for _s in SECTIONS:
        if _s[1] == id_:
            return _s[4]
    raise AssertionError(('kc3: no section', id_))


def _ns_sub(s, old, new, count=1):
    assert s.count(old) == count, ('kc3: replace', s.count(old), count, old[:90])
    return s.replace(old, new)


def _ns_end(s, start):
    """Index just after the div that opens at s[start]."""
    depth = 0
    for m in _re.finditer(r'<div[\s>]|</div>', s[start:]):
        depth += 1 if m.group(0) != '</div>' else -1
        if depth == 0:
            return start + m.end()
    raise AssertionError('kc3: unbalanced div')


def _ns_cut(s, marker, new, nth=0):
    """Replace the whole div that opens with `marker` by `new`."""
    assert s.count(marker) >= 1, ('kc3: marker', marker[:80])
    i = -1
    for _ in range(nth + 1):
        i = s.index(marker, i + 1)
    return s[:i] + new + s[_ns_end(s, i):]


def _ns_add(id_, title, desc, html):
    assert not any(_s[1] == id_ for _s in SECTIONS), ('kc3: id exists', id_)
    assert html.count('<div') == html.count('</div>'), ('kc3: div balance', id_)
    assert html.count('<span') == html.count('</span>'), ('kc3: span balance', id_)
    SECTIONS.append((_NS_GROUP, id_, title, desc, html))
    _NS_NEW.append(id_)


def _ns_count(s, n):
    """The Crew count in the sidebar: n waiting (none when 0)."""
    old = 'Crew<span class="cwpv">Preview</span><span class="n">4</span></div>'
    new = 'Crew<span class="cwpv">Preview</span>' + ('<span class="n">%s</span>' % n if n else '') + '</div>'
    return _ns_sub(s, old, new)


# ---------------------------------------------------------------- board pieces (markup of crew-board)
def _card(kind, ago, title, eng, model, lease, why=None, extra='', small=False):
    amb = '<div class="ln amb">%s</div>' % why if why else ''
    return ('<div class="cwcard %s%s"><div class="k" style="flex-wrap:wrap"><b>%s</b><span>updated %s</span></div><div class="t">%s</div>'
            '<div class="e"><b style="font-weight:500;color:var(--t1)">%s</b><span class="mdl">%s</span></div><div class="ln">%s%s</div>%s%s</div>'
            % ('csm ' if small else '', 'cneeds' if why else '', kind, ago, title, eng, model, _LOCK, lease, extra, amb))


def _col(name, cls, cards, n=None, amber=False, spin=False):
    n = len(cards) if n is None else n
    dot = '<i class="spin" aria-label="Working"></i>' if spin else '<i class="sd"></i>'
    return ('<div class="cwcol "><div class="cwch%s"><span class="st %s">%s%s</span><span class="n">%d</span></div><div class="cwcards">%s</div></div>'
            % (' amber' if amber else '', cls, dot, name, n, ''.join(cards)))


def _rail(name, n):
    return '<div class="cwcol crail"><span class="num">%d</span><svg class="ic sm" aria-hidden="true"><use href="#i-down"/></svg><span class="nmv">%s</span></div>' % (n, name)


_C_Q = _card('docs', '1m ago', 'Update the login docs for the new redirect rule', 'Not routed yet.', '', 'docs/login.md')
_C_RUN = _card('ui', 'now', 'Redirect screen copy', 'claude', 'Sonnet 5.5 · Low', 'docs/copy.md')
_C_VER = _card('test', 'now', 'Add tests for the redirect, including //evil.com', 'codex', 'GPT-5.5 · Medium', 'auth/*.test.ts')
_N_Q = _card('research', '1m ago', 'Which target wins when both next and returnTo are set?', 'opencode', 'DeepSeek V4 · Medium', 'read only', _R_Q)
_N_A = _card('implement', '2m ago', 'Rename returnTo to next in the session code', 'claude', 'Sonnet 5.5 · Low', 'auth/session.ts', _R_A,
             extra='<div class="ln">git push origin fix/login</div>')
_N_M = _card('implement', '4m ago', 'Rotate the signing key', 'claude', 'Opus 5.5 · High', 'keys/rotate.ts', _R_M)
_N_R = _card('implement', '9m ago', 'Use next in the auth redirect', 'claude', 'Sonnet 5.5 · Medium', 'web/nav/redirect.ts', _R_R)

_BASE_BOARD = _ns_html('crew-board')
_BOARD_MARK = '<div class="cwboard">'


def _board(cols, height=None, count=4):
    s = _ns_cut(_BASE_BOARD, _BOARD_MARK, '<div class="cwboard">' + cols + '</div>')
    s = _ns_count(s, count)
    if height:
        s = _ns_sub(s, '<div class="app uni has-side">', '<div class="app uni has-side" style="height:%dpx">' % height)
    return s


# ---------------------------------------------------------------- 1. board, wide
_ns_add('needs-one-source-board', 'Taskboard: what waits for you, from one field (Planned)',
        'Planned, not built: the Taskboard’s Needs you column lists every task, run or merge that waits for the person, and nothing else, because it reads the one needs-you field and not the task’s run state. '
        'Four kinds wait here, and each card ends with the same amber sentence on every surface: a task that needs an answer (“' + _R_Q + '”), a run that needs approval (“' + _R_A + '”), a merge that waits (“' + _R_M + '”) '
        'and a merged change whose review waits (“' + _R_R + '”). The merge-waits and review-waits cards come from the Passed rail: their task passed, but the change still waits for the person. '
        'The Running and Verifying cards wait for nothing, so they are not amber. The sidebar count is 4 here, the same four. '
        'Source: plan row KC3 (docs/crew.md “Kiro Crew features”, parity row M23). Today: the card’s column is a function of the task’s run state only (crates/orbyn-core/src/crew/flow/board.rs `column_of`: only needs_person reaches Needs you; the card’s `state` is task.state), '
        'so a task whose merge waits (crates/orbyn-core/src/crew/flow/cells.rs `merge`: entry waiting) or whose review waits (`you`: review_waiting) sits in Passed, while the Flow list does count it (`in_filter` NeedsYou includes ReviewWaiting; test crates/orbyn-core/src/crew/tests/flow.rs::a_merge_waiting_for_the_person_needs_you_and_rises_to_the_top). '
        'The card of a task that needs an answer exists (board.rs `board_card` reason; web/src/features/crew/board/model.ts), the rest of this frame does not. Sample data: tasks, engines and times are examples.',
        _board(_col('Queued', 'neutral', [_C_Q]) + _col('Routed', 'neutral', [], 0) + _col('Running', 'info', [_C_RUN], spin=True)
                                      + _col('Verifying', 'info', [_C_VER], spin=True) + _col('Needs you', 'warn', [_N_Q, _N_A, _N_M, _N_R], amber=True)
                                      + _rail('Passed', 2) + _rail('Stopped · Cancelled', 2), height=990))

# ---------------------------------------------------------------- 2. board, narrow panel
_BASE_NP = _ns_html('crew-board-narrow-panel')


def _acc(name, cls, n, open_=False, amber=False, spin=False):
    dot = '<i class="spin" aria-label="Working"></i>' if spin else '<i class="sd"></i>'
    return ('<div class="cwacc%s"><svg class="ic sm" aria-hidden="true"><use href="#i-%s"/></svg><span class="st %s">%s%s</span><span class="n">%d</span></div>'
            % (' amber' if amber else '', 'down' if open_ else 'right', cls, dot, name, n))


def _list_np():
    sm = lambda *a, **k: _card(*a, small=True, **k)
    inner = lambda cards: '<div style="display:flex;flex-direction:column;gap:6px;padding:0 0 6px 8px">' + ''.join(cards) + '</div>'
    cards = [sm('research', '1m ago', 'Which target wins when both are set?', 'opencode', 'DeepSeek V4', 'read only', _R_Q).replace('<div class="ln">' + _LOCK + 'read only</div>', ''),
             sm('implement', '2m ago', 'Rename returnTo to next', 'claude', 'Sonnet 5.5', 'auth/session.ts', _R_A).replace('<div class="ln">' + _LOCK + 'auth/session.ts</div>', ''),
             sm('implement', '4m ago', 'Rotate the signing key', 'claude', 'Opus 5.5', 'keys/rotate.ts', _R_M).replace('<div class="ln">' + _LOCK + 'keys/rotate.ts</div>', ''),
             sm('implement', '9m ago', 'Use next in the auth redirect', 'claude', 'Sonnet 5.5', 'web/nav/redirect.ts', _R_R).replace('<div class="ln">' + _LOCK + 'web/nav/redirect.ts</div>', '')]
    return ('<div class="cwlist">' + _acc('Queued', 'neutral', 1) + _acc('Routed', 'neutral', 0) + _acc('Running', 'info', 1, spin=True) + _acc('Verifying', 'info', 1, spin=True)
            + _acc('Needs you', 'warn', 4, open_=True, amber=True) + inner(cards) + _acc('Passed', 'ok', 2) + _acc('Stopped · Cancelled', 'neutral', 2) + '</div>')


_i0 = _BASE_NP.index('<div class="cwlist">')
_np = _BASE_NP[:_i0] + _list_np() + _BASE_NP[_ns_end(_BASE_NP, _i0):]
_np = _ns_sub(_np, '<div class="app uni has-side" style="">', '<div class="app uni has-side" style="height:920px">')
_ns_add('needs-one-source-board-narrow-panel', 'Taskboard in a 320 px panel: what waits for you, from one field (Planned)',
        'Planned, not built: the same four waits as needs-one-source-board, in the panel’s state-group list. Needs you opens first with its four cards; each keeps its kind, its title, the engine and the one amber sentence, '
        'and the other groups stay collapsed with their counts. The count beside Needs you (4) is the sidebar’s 4. Nothing scrolls sideways. Source: plan row KC3 (parity row M23); the panel list is the built one (web/src/features/crew/board/BoardView.tsx), '
        'its Needs you group reads the board route’s needs_you column, which today holds needs_person tasks only (crates/orbyn-core/src/crew/flow/board.rs `column_of`). Sample data.',
        _np)

# ---------------------------------------------------------------- 3. inbox
_BASE_IN = _ns_html('needsyou-inbox')


def _nyi(rk, title, meta, why, acts):
    return ('<div class="nyi"><span class="rk">%d</span><div class="tt"><b>%s</b><div class="m">%s</div><div class="cost">%s</div></div><div class="ac">%s</div></div>' % (rk, title, meta, why, acts))


_btn = lambda t: '<span class="btn">%s</span>' % t
_gh = lambda t: '<span class="ghost">%s</span>' % t
_in_rows = (_nyi(1, 'Which target wins when both next and returnTo are set?', '<span>opencode · DeepSeek V4 · research · waiting 1 min</span>' + _PLANNED, _R_Q, _btn('Answer') + _PLANNED + _gh('Open thread'))
            + _nyi(2, 'Rename returnTo to next in the session code', '<span>claude · Sonnet 5.5 · git push origin fix/login · waiting 2 min</span>' + _PLANNED, _R_A, _btn('Approve') + _gh('Deny'))
            + _nyi(3, 'Rotate the signing key', '<span>claude · Opus 5.5 · High risk · keys/rotate.ts · waiting 4 min</span>' + _PLANNED, _R_M, _btn('Open the merge') + _PLANNED + _gh('Open thread')))
_in = _ns_cut(_BASE_IN, '<div style="padding:12px 20px;display:flex;flex-direction:column;gap:8px;overflow:hidden;min-height:0">',
              '<div style="padding:12px 20px;display:flex;flex-direction:column;gap:8px;overflow:hidden;min-height:0">' + _in_rows + '</div>')
_in = _ns_cut(_in, '<div class="cwtool">', '<div class="cwtool"><span class="fil on">Needs you 3</span><span class="fil">Approvals 1</span><span class="fil">Questions 1</span><span class="fil">Merges 1</span>'
              '<span style="margin-left:auto">Review waits are in the Review queue (1)</span></div>')
_ns_add('needs-one-source-inbox', 'Needs you inbox: the same three waits, from one field (Planned)',
        'Planned, not built: the inbox lists what the one needs-you field says waits for the person, in the kinds the Board uses: a question, a command to approve and a merge that waits. A row keeps its bold title, who and what (the engine, the command, the risk and the path where the data has them), '
        'how long it has waited, and the same sentence as the Board card (“' + _R_Q + '”, “' + _R_A + '”, “' + _R_M + '”). The review that waits after a merge is the fourth wait: it is listed in the Review queue (needs-one-source-review-queue), '
        'and the sidebar counts both lists (3 here and 1 there make the 4). “Merges” is a new filter chip, Planned. Answer is Planned (answering a worker’s question has no screen yet). '
        'Source: plan row KC3 (parity row M23). Today: the inbox builds its rows in the browser from separate routes, held commands, stops, the Review queue, background runs, the demoted areas and the tasks refused at their start '
        '(web/src/features/crew/needsyou/useNeedsYou.ts, assemble.ts, api.ts); its built kinds have no question, no review and no merge that waits (LIVE_KINDS in web/src/features/crew/needsyou/model.ts), '
        'and a dismissed stop is remembered in this browser only. Sample data.',
        _in)

# ---------------------------------------------------------------- 4. Review queue
_BASE_RQ = _ns_html('review-queue')
_ri = _BASE_RQ.index('Use next in the auth redirect</b>')
_rs = _BASE_RQ.rfind('<div class="apq ">', 0, _ri)
_row = _BASE_RQ[_rs:_ns_end(_BASE_RQ, _rs)]
_row = _ns_sub(_row, '<div class="rb">Review by Sun 8 Nov, 14:32 · 22 h left</div>', '<div class="rb"><b style="font-weight:500;color:var(--t1)">' + _R_R + '</b>Review by Sun 8 Nov, 14:32 · 22 h left</div>')
_note = ('<div style="padding:10px 14px;border-radius:12px;background:var(--raise);color:var(--t2);font-size:12.5px;display:flex;gap:10px;align-items:center;flex-wrap:wrap">'
         '<b style="font-weight:500;color:var(--t1)">3 more wait for you in the Inbox</b><span>a question, a command to approve and a merge. The sidebar count, 4, is both lists.</span>' + _PLANNED + '</div>')
_rq = _ns_cut(_BASE_RQ, '<div style="padding:4px 20px 12px;display:flex;flex-direction:column;gap:8px;overflow:hidden;min-height:0">',
              '<div style="padding:4px 20px 12px;display:flex;flex-direction:column;gap:8px;overflow:hidden;min-height:0">' + _row + _note + '</div>')
_rq = _ns_sub(_rq, '<span class="on">Review queue · 7</span>', '<span class="on">Review queue · 1</span>')
_rq = _ns_sub(_rq, '<span class="fil on">To review 7</span><span class="fil">High 1</span><span class="fil">Overdue 0</span><span class="fil">Reverted 1</span>',
              '<span class="fil on">To review 1</span><span class="fil">High 0</span><span class="fil">Overdue 0</span>')
_rq = _ns_sub(_rq, '<div class="app uni has-side collapsed">', '<div class="app uni has-side collapsed" style="height:560px">')
_ns_add('needs-one-source-review-queue', 'Review queue: a review that waits, from the same field (Planned)',
        'Planned, not built: the Review queue lists the merged changes whose review waits for the person, read from the same field as the Board and the Inbox, so its count and its sentence agree with them: the row says “' + _R_R + '” where the Board card does. '
        'Here one Medium change waits (it merged under a Full or On setting; a High change is at the top while it waits). Under it, one line says that three more waits are in the Inbox and that the sidebar’s 4 counts both lists, so nobody hunts for the fourth. '
        'The Medium chip is on web/nav/redirect.ts, a path the risk rules score Medium (crates/orbyn-core/src/crew/autopilot/merge/risk.rs `score`, lines 334-338). Source: plan row KC3 (parity row M23). '
        'Today: the queue reads its own route, the after-merge review items (web/src/features/crew/needsyou/api.ts `reviewQueue`, web/src/features/crew/autopilot/review/ReviewQueue.tsx); the Review tab itself is Planned in this app, and the Flow list counts a waiting review under Needs you '
        '(crates/orbyn-core/src/crew/flow/cells.rs `you`), while the Board does not. Sample data.',
        _rq)

# ---------------------------------------------------------------- 5. dashboard
_BASE_DB = _ns_html('dash-default')
_g0 = _BASE_DB.index('<div class="t10g">')
_g1 = _ns_end(_BASE_DB, _g0)
_pad0 = _BASE_DB.index('<div class="t10pad">')
_pad1 = _ns_end(_BASE_DB, _pad0)
_tile = lambda label, big, sub, rows, foot: ('<div class="t10c"><span class="t10l">%s</span><span class="t10b">%s</span><span class="t10s">%s</span><div class="t10e">%s</div><span class="t10f">%s</span></div>'
                                              % (label, big, sub, ''.join('<span><i>%s</i><b>%s</b></span>' % r for r in rows), foot))
_strip = ('<h5 class="t10h5">Right now' + _PLANNED + '</h5>'
          '<div class="t10g" style="grid-template-columns:repeat(3,minmax(0,1fr))">'
          + _tile('Needs you', '4', 'waiting for you now', [('Asked a question', '1'), ('A command to approve', '1'), ('A merge that waits', '1'), ('A review that waits', '1')], 'The sidebar’s count. 3 in the Inbox, 1 in the Review queue')
          + _tile('Working', '2<small>workers</small>', 'own live work', [('Checks running', '1'), ('A retry, round 2', '1')], 'None of them is idle, and none waits for you')
          + _tile('Idle', '1<small>worker</small>', 'hold no task', [('opencode', 'joined, no task')], 'Nothing is running or waiting for it') + '</div>')
_db = _BASE_DB[:_g0] + _strip + _BASE_DB[_g0:_g1] + _BASE_DB[_pad1 - len('</div>'):]
_db = _ns_sub(_db, '<span class="">Review queue · 7</span>', '<span class="">Review queue · 1</span>')
_db = _ns_sub(_db, '<div class="app uni has-side collapsed" style="height:820px">', '<div class="app uni has-side collapsed" style="height:720px">')
_ns_add('needs-one-source-dashboard', 'Dashboard: Needs you, Working and Idle right now (Planned)',
        'Planned, not built: above the four history tiles, a “Right now” row of three tiles that is not a figure over the window: Needs you (4, split by the four kinds, the same four as the Board and the Inbox), Working (the workers that own live work, with why) and Idle (the workers that hold no task). '
        'The three read the same field, so Needs you here is the sidebar’s count. A worker that is Working never counts as Idle, and neither counts as waiting. These tiles are a state of now on this device and ignore the 30, 60 and 90 day range. '
        'Source: plan row KC3 (parity row M23). Today: the dashboard route serves history only, with no waiting or working count (crates/orbyn-contracts/src/crew_dashboard.rs `CrewDashboard`; web/src/features/crew/dashboard/Tiles.tsx), so every tile in this row is new. Sample data.',
        _db)

# ---------------------------------------------------------------- 6-8. the Map list: Working, never Idle; genuinely idle
_BASE_MAP = _ns_html('crew-map-list')
_MAP_MARK = '<div style="padding:12px 20px 20px;display:flex;flex-direction:column;gap:12px;min-width:0;overflow:hidden">'
_ROW = ('<div style="margin-left:%dpx"><div role="button" aria-pressed="false" style="display:flex;flex-wrap:wrap;align-items:center;gap:4px 8px;box-sizing:border-box;width:100%%;padding:9px 10px;border-radius:11px;'
        'background:var(--main);box-shadow:0 0 0 1px var(--line2);color:var(--t2);font-size:12.5px;text-align:left"><span style="display:flex;flex-direction:column;min-width:0;flex:1 1 140px">'
        '<b style="font-weight:500;color:var(--t1)">%s</b><span style="color:var(--t3);font-size:12px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">%s</span></span>%s'
        '<span style="flex-basis:100%%;color:var(--t1);font-size:12.5px;line-height:1.35;overflow-wrap:anywhere">%s</span>'
        '<span style="flex-basis:100%%;display:flex;flex-wrap:wrap;gap:2px 12px;color:var(--t3);font-size:11.5px">%s</span></div></div>')
_WORKING = '<span class="st info"><i class="spin" aria-label="Working"></i>Working</span>'
_IDLE = '<span class="st">Idle</span>'
_PASSED = '<span class="st ok">Passed</span>'
_LEAD = '<span class="st">Lead</span>'


def _mrow(ml, eng, model, chip, outcome, metas):
    return _ROW % (ml, eng, model, chip, outcome, ''.join('<span>%s</span>' % m for m in metas))


def _map(rows, summary, count, height, workers):
    body = (_MAP_MARK + '<div style="display:flex;align-items:center;gap:8px;color:var(--t3);font-size:12px"><span>Crew</span>'
            '<span style="display:inline-flex;align-items:center;height:26px;padding:0 10px;min-width:0;border-radius:8px;background:var(--raise);color:var(--t1);font-size:12px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">'
            + summary + '</span>' + _PLANNED + '</div><div role="list" aria-label="Crew" style="display:flex;flex-direction:column;gap:8px;min-width:0">' + ''.join(rows) + '</div></div>')
    s = _ns_cut(_BASE_MAP, _MAP_MARK, body)
    s = _ns_count(s, count)
    s = _ns_sub(s, 'Lead: Fix login redirect on claude · 3 workers</span>', 'Lead: Fix login redirect on claude · %d workers</span>' % workers)
    return _ns_sub(s, '<div class="app uni has-side" style="height:830px">', '<div class="app uni has-side" style="height:%dpx">' % height)


_lead = _mrow(0, 'claude', 'Opus 5.5 · Medium', _LEAD, 'Fix login redirect', ['updated 1m ago'])
_w_rows = [_lead,
           _mrow(18, 'codex', 'GPT-5.5 · Medium', _WORKING, 'Add tests for the redirect, including //evil.com', ['Checks running, 2 of 3', 'updated now']),
           _mrow(18, 'claude', 'Sonnet 5.5 · Medium', _WORKING, 'Use next in the auth redirect when it points inside the app', ['Retrying after a failed check, round 2', 'updated 1m ago']),
           _mrow(18, 'claude', 'Haiku 5.5 · Low', _WORKING, 'Map every use of next in the app', ['A subagent is running, 1 of 1', 'updated now']),
           _mrow(18, 'codex', 'GPT-5.5 · Low', _WORKING, 'Redirect screen copy', ['Passed 14:20 · fixing a review finding, round 2', 'updated 2m ago'])]
_ns_add('needs-one-source-working-not-idle', 'Crew map: a worker that owns live work reads Working (Planned)',
        'Planned, not built: a worker row reads Working while it owns live work, and the row says which: checks running (2 of 3), a retry after a failed check (round 2), a subagent that is running, or a fix for a review finding on a task that already passed (round 2). '
        'None of them reads Idle, none says Quiet and none waits for the person, so the header says 4 working, 0 idle, 0 need you and the sidebar carries no count. Idle is kept for a member that holds no task (needs-one-source-idle). '
        'Working is the worker’s word; the Board column still says Running or Verifying, which is the task’s run state. Open question for the lead: whether the row keeps Running and Verifying and adds only the line. '
        'Source: plan row KC3 (parity row M23). Today: a node’s state is the task’s run state (crates/orbyn-core/src/crew/flow/map.rs: `state: task.state`) and Quiet or May be stuck is read from the thread’s last event for a running task only (`quiet_of`; web/src/features/crew/map/model.ts `quietWord`); '
        'the Flow cell for Build follows the latest fix instead (crates/orbyn-core/src/crew/flow/cells.rs `build_state`), so the last row, a passed task being fixed, reads Passed on the Map and Running in Flow today. The app has no Working or Idle word for a worker. Sample data.',
        _map(_w_rows, 'Login redirect crew · 4 workers · 4 working · 0 idle · 0 need you', 0, 760, 4))

_i_rows = [_lead,
           _mrow(18, 'codex', 'GPT-5.5 · Medium', _PASSED, 'Add tests for the redirect, including //evil.com', ['Merged 14:36', 'updated 2h ago']),
           _mrow(18, 'claude', 'Sonnet 5.5 · Medium', _PASSED, 'Use next in the auth redirect when it points inside the app', ['Merged 14:32', 'updated 2h ago']),
           _mrow(18, 'opencode', 'DeepSeek V4 · Medium', _IDLE, 'Holds no task', ['Joined over MCP · L0', 'Subagents not reported', 'idle 2h'])]
_ns_add('needs-one-source-idle', 'Crew map: nothing waits and nothing is working (Planned)',
        'Planned, not built: when the one field says nothing waits and no worker owns live work, the page says so in every place at once: the header reads 0 working, 1 idle, 0 need you, the sidebar has no count, the Board’s Needs you column is empty and the Inbox is empty. '
        'The two finished workers read Passed, not Idle (their work is done), and the joined member that holds no task reads Idle, the only genuine idle here. Source: plan row KC3 (parity row M23). '
        'Today: Idle exists for a background crew only, derived once on the service (crates/orbyn-core/src/crew/background.rs `background_wire`: nothing running and nothing waiting for the person; web/src/features/crew/autopilot/approvals/backgroundModel.ts `crewStatus`); '
        'the Map has no Idle word for a worker. Sample data.',
        _map(_i_rows, 'Login redirect crew · 3 workers · 0 working · 1 idle · 0 need you', 0, 680, 3))

# ---------------------------------------------------------------- 7. working board
_WB_RUN = _card('implement', 'now', 'Use next in the auth redirect when it points inside the app', 'claude', 'Sonnet 5.5 · Medium', 'web/nav/redirect.ts',
                extra='<div class="ln">Working · retrying after a failed check, round 2</div>')
_WB_VER = _card('test', 'now', 'Add tests for the redirect, including //evil.com', 'codex', 'GPT-5.5 · Medium', 'auth/*.test.ts',
                extra='<div class="ln">Working · checks running, 2 of 3</div>')
_empty = ('<div class="cwcap" style="text-align:center;padding:14px 4px;color:var(--t3);font-size:12px">Nothing waits for you. The Inbox, the Review queue and the sidebar say the same.</div>')
_ns_add('needs-one-source-working-board', 'Taskboard: working, and nothing waits for you (Planned)',
        'Planned, not built: two tasks are in progress, a retry in Running and checks in Verifying, and neither waits for the person. Their cards are not amber; each says Working and why in one line. Needs you is empty and says so, '
        'and that is the same 0 as the Inbox, the Review queue and the sidebar (no count), because all four read the one field and a worker that owns live work is neither waiting nor idle. Source: plan row KC3 (parity row M23); '
        'the Running and Verifying columns and their spinners are built (web/src/features/crew/board/model.ts COLUMNS), the Working line and the empty-column sentence are new. Sample data.',
        _board(_col('Queued', 'neutral', [], 0) + _col('Routed', 'neutral', [], 0) + _col('Running', 'info', [_WB_RUN], spin=True)
                                      + _col('Verifying', 'info', [_WB_VER], spin=True)
                                      + '<div class="cwcol "><div class="cwch amber"><span class="st warn"><i class="sd"></i>Needs you</span><span class="n">0</span></div><div class="cwcards">' + _empty + '</div></div>'
                                      + _rail('Passed', 3) + _rail('Stopped · Cancelled', 2), count=0))

# ---------------------------------------------------------------- 8. cleared
_CB = _ns_sub(_ns_count(_BASE_IN, 3), '<div class="app uni has-side">', '<div class="app uni has-side" style="height:640px">')
_th = lambda t: '<div class="h">%s</div>' % t
_tc = lambda *c: ''.join('<div>%s</div>' % x for x in c)
_tb = ('<div class="cwtbl" style="grid-template-columns:150px minmax(0,1fr) minmax(0,1fr) minmax(0,1.2fr)">'
       + _th('Where') + _th('Before you answered') + _th('After') + _th('Why')
       + _tc('<b>Sidebar</b>', 'Crew 4', 'Crew 3', 'One count of the field')
       + _tc('<b>Inbox</b>', 'Needs you 3, the question is row 1', 'Needs you 2, the row is gone', 'The question no longer waits')
       + _tc('<b>Taskboard</b>', 'Needs you 4, the card says “' + _R_Q + '”', 'Needs you 3; the card is in Running and says Working', 'The worker has its answer and runs on')
       + _tc('<b>Dashboard</b>', 'Needs you 4 · Asked a question 1', 'Needs you 3 · Asked a question 0', 'The tile reads the same field')
       + _tc('<b>Review queue</b>', 'To review 1', 'To review 1', 'It never waited on this question')
       + _tc('<b>Dismiss on a stop</b>', 'Hides the row on this device only', 'Planned: clears it everywhere', 'Today it is kept in this browser (useNeedsYou.ts)') + '</div>')
_cb_body = ('<div style="padding:12px 20px;display:flex;flex-direction:column;gap:12px;overflow:hidden;min-height:0">'
            '<div style="padding:10px 14px;border-radius:12px;background:var(--raise);color:var(--t2);font-size:12.5px;display:flex;gap:10px;align-items:center;flex-wrap:wrap">'
            '<b style="font-weight:500;color:var(--t1)">You answered: Which target wins when both next and returnTo are set?</b><span>One write changed the field. Every place below read it again.</span>' + _PLANNED + '</div>'
            + _tb + '</div>')
_cb = _ns_cut(_CB, '<div style="padding:12px 20px;display:flex;flex-direction:column;gap:8px;overflow:hidden;min-height:0">', _cb_body)
_cb = _ns_cut(_cb, '<div class="cwtool">', '<div class="cwtool"><span class="fil on">Needs you 2</span><span class="fil">Approvals 1</span><span class="fil">Merges 1</span></div>')
_ns_add('needs-one-source-cleared', 'After you answer: the item clears everywhere at once (Planned)',
        'Planned, not built: the person answers the question once. The field changes once, and the sidebar, the Inbox, the Taskboard and the dashboard tile all drop it together, because none of them keeps a copy; the card moves to Running and says Working. '
        'The Review queue does not change, since that question never waited there. A last row marks what today does differently: dismissing a stop hides its row on this device only. '
        'Source: plan row KC3 (parity row M23). Today: the Inbox re-reads its routes every 30 s and keeps dismissed rows in browser storage (web/src/features/crew/needsyou/useNeedsYou.ts `NEEDS_REFRESH_MS`, `DISMISSED_KEY`); '
        'an answered task leaves the Board’s Needs you column once its state changes (crates/orbyn-core/src/crew/flow/board.rs `column_of`). Answering a question has no screen yet (Planned). Sample data.',
        _cb)

# ---------------------------------------------------------------- checks
assert len(_NS_NEW) == 9, _NS_NEW
assert SECTIONS[:len(_NS_BEFORE)] == _NS_BEFORE, 'kc3: an existing section changed'
assert len(SECTIONS) == len(_NS_BEFORE) + 9
assert len({_s[1] for _s in SECTIONS}) == len(SECTIONS)
assert all(i.startswith('needs-one-source-') for i in _NS_NEW)
print('crew kc3 one needs-you: new %d: %s' % (len(_NS_NEW), ', '.join(_NS_NEW)))
