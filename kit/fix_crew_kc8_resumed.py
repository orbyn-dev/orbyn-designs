"""Crew, KC8 "Resume after restart" (docs/crew.md "Kiro Crew features" row KC8, docs/parity.md row M28; plan: harness-crew/crew-kiro-gaps.md).
Ideas only from Kiro Crew's docs (Apache-2.0); nothing copied. All frames are Planned: nothing resumes a task after a restart today.
App read only through `git show origin/main:<path>` on repo/orbyn-engineering; every file named in a caption is a path in that tree.

Executed by crew.py (exec in its namespace, after the other Crew scripts), so it edits SECTIONS. Idempotent: crew.py rebuilds the page from its sources on every run; frames already in SECTIONS
are not added twice; every replacement asserts the text it replaces and how often it occurs; no existing section is changed (asserted). Alone: python3 kit/fix_crew_kc8_resumed.py

Adds 7 frames: 2 after crew-budget-exhausted (the board: resumed, and stopped again), 1 after crew-board-narrow-panel, 1 after flow-narrow-window (the task's zoom),
2 after crew-ledger-redaction-locked (the ledger), 1 after needsyou-stop (the inbox).
"""
import os as _os
import re

if 'SECTIONS' not in globals():
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_K_BEFORE = list(SECTIONS)


def _k_idx(i):
    for _k, _s in enumerate(SECTIONS):
        if _s[1] == i:
            return _k
    raise AssertionError(('kc8: no section', i))


def _k_sub(s, old, new, count=1):
    assert s.count(old) == count, ('kc8 replace', s.count(old), count, old[:100])
    return s.replace(old, new)


_CORE = 'crates/orbyn-core/src/crew/'
_SRC = ('Source: Kiro Crew docs, reviewed for ideas, nothing copied; plan row KC8 (docs/crew.md “Kiro Crew features”) and parity row M28 (docs/parity.md). '
        'App read: ' + _CORE + 'recover.rs (after a restart a task left verifying is verified again; a running task whose worker has no run and nothing queued is stopped with engine_error and no resume exists; '
        'the budget timer is set again from the minutes left since the task started), ' + _CORE + 'settle.rs (end_for_run writes “The worker’s engine stopped with an error.” with the stop reason engine_error), '
        + _CORE + 'flow/board.rs (column_of: a stopped task sits in the Stopped · Cancelled column, only needs_person is Needs you), '
        'web/src/features/crew/flow/live/FlowZoom.tsx (the task’s zoom and its Rounds line) and web/src/features/crew/needsyou/ (the inbox’s stop rows).')
_PLANNED = ('Planned, not built: resume after a restart. Today a restart that finds a running task whose worker has no run stops the task with the reason engine_error, and the task does not resume. '
            'The plan is that such a task resumes once from its last verified round with the same key and budget; the screens below draw that. ')
_NOTE = ' Sample data: names, times and counts are examples.'
_PL = '<span class="cwpv" title="Planned: not built in the beta">Planned</span>'
_ICR = '<svg class="ic sm" aria-hidden="true"><use href="#i-refresh"/></svg>'

_RESUMED = 'Resumed after a restart from round 3. Same key and budget.'
_RESUMED_SHORT = 'Resumed after a restart from round 3.'
_LOST = 'Orbyn restarted. The worker’s run was lost.'
_STOP_TODAY = 'The worker’s engine stopped with an error.'
_STOP_NEW = 'It had already resumed once, so it did not resume again.'
_HEAD = 'claude 412k of 1M tokens · codex 62% of its weekly limit · 2h 14m'

_FRAMES = []
_ANCHOR = {}


def _fr(id_, title, desc, html, group, anchor):
    assert html.count('<div') == html.count('</div>'), ('kc8 div balance', id_)
    assert html.count('<span') == html.count('</span>'), ('kc8 span balance', id_)
    assert html.count('<section') == html.count('</section>'), ('kc8 section balance', id_)
    _ANCHOR[id_] = anchor
    _FRAMES.append((group, id_, title, _PLANNED + desc + _NOTE + ' ' + _SRC, html))


def _base(i):
    return SECTIONS[_k_idx(i)][4]


def _group(i):
    return SECTIONS[_k_idx(i)][0]


# ---------------------------------------------------------------- board, wide
_RAIL = '<div class="cwcol crail"><span class="num">%d</span><svg class="ic sm" aria-hidden="true"><use href="#i-down"/></svg><span class="nmv">%s</span></div>'


def _board(running_card, stopped_card, stopped_n):
    b = _base('crew-budget-exhausted')
    b = _k_sub(b, '<h3>Crew<span class="cwpv">Preview</span></h3>', '<h3>Crew<span class="cwpv">Preview</span>' + _PL + '</h3>')
    b = _k_sub(b, 'codex 800k of 800k · opencode 500k of 500k · claude 412k of 1M', _HEAD)
    b = _k_sub(b, 'Crew<span class="cwpv">Preview</span><span class="n">4</span>', 'Crew<span class="cwpv">Preview</span><span class="n">1</span>' if stopped_card else 'Crew<span class="cwpv">Preview</span>')
    # Running column
    a = b.index('<div class="cwcol "><div class="cwch"><span class="st info">')
    z = b.index('<div class="cwcol crail"><span class="num">0</span>', a)   # the Verifying rail
    b = b[:a] + (_running_col(running_card) if running_card else _RAIL % (0, 'Running')) + b[z:]
    # Needs you column becomes a rail of 0: a resume, and the stop of a task that is not Needs you, raise nothing on the board
    a = b.index('<div class="cwcol "><div class="cwch amber">')
    z = b.index('<div class="cwcol crail"><span class="num">3</span>', a)
    b = b[:a] + _RAIL % (0, 'Needs you') + b[z:]
    # Stopped column
    a = b.index('<div class="cwcol" style="flex:0 0 220px')
    z = b.index('</div></div></main>', a)
    b = b[:a] + (stopped_card if stopped_card else '<div class="cwcol crail"><span class="num">%d</span><svg class="ic sm" aria-hidden="true"><use href="#i-down"/></svg><span class="nmv">Stopped · Cancelled</span></div>' % stopped_n) + b[z:]
    return b


def _running_col(card):
    return ('<div class="cwcol "><div class="cwch"><span class="st info"><i class="spin" aria-label="Working"></i>Running</span><span class="n">1</span></div><div class="cwcards">' + card + '</div></div>')


_CARD_BASE = ('<div class="cwcard%s"><div class="k" style="flex-wrap:wrap"><b>implement</b><span>updated now</span></div><div class="t">Use next in the auth redirect</div>'
              '<div class="e"><b style="font-weight:500;color:var(--t1)">claude</b><span class="mdl">Sonnet 5.5</span></div>')
_LINE_FILE = '<div class="ln"><svg class="ic sm" aria-hidden="true"><use href="#i-lock"/></svg>auth/redirect.ts</div>'
_CARD_RESUMED = _CARD_BASE % '' + _LINE_FILE + '<div class="ln t9q">' + _ICR + _RESUMED_SHORT + '</div></div>'
_STOPPED_COL = ('<div class="cwcol" style="flex:0 0 220px;background:var(--raise);border-radius:12px;padding:10px;gap:8px"><div class="cwch"><b>Stopped · Cancelled</b><span class="n">1</span></div>'
                '<div class="cwcard cdim"><div class="k" style="flex-wrap:wrap"><b>implement</b><span>updated now</span></div><div class="t">Use next in the auth redirect</div>'
                '<div class="e"><b style="font-weight:500;color:var(--t1)">claude</b><span class="mdl">Sonnet 5.5</span></div>'
                '<div class="ln t9q">Stopped · engine error: ' + _STOP_TODAY + ' ' + _STOP_NEW + ' Round 3 is the last verified round.</div></div></div>')

_fr('kc8-resumed-card', 'Taskboard: a task resumed after a restart',
    'The task’s card stays in Running and gains one line under its files, with a refresh mark: “' + _RESUMED_SHORT + '” (the round is the last one that was verified). The full sentence, with the budget, is on the task’s zoom (kc8-resumed-detail) and in the ledger (kc8-resumed-timeline). '
    'A resumed task is working, so it raises nothing: Needs you reads 0 and the sidebar has no count. The card, its columns and the Running state are the app’s; the line is Planned. '
    'Round means the round the Flow view numbers (“Round 3” in the task’s header); the card shows only the round the task resumed from.',
    _board(_CARD_RESUMED, None, 0), _group('crew-budget-exhausted'), 'crew-budget-exhausted')

_fr('kc8-resumed-stopped-again', 'Taskboard: a task that died again after resuming stops',
    'A task resumes once. If its worker is lost again (a second restart), it is stopped as today: the card sits in the Stopped · Cancelled column (flow/board.rs column_of: only needs_person is Needs you), with the stop reason in words. '
    'The first sentence is what the app writes today for a lost worker (“' + _STOP_TODAY + '”, reason engine_error); the second sentence and the last-verified-round line are Planned. '
    'The card has no button, like the budget stop (crew-budget-exhausted). The sidebar’s 1 is the inbox row of kc8-resumed-inbox, not a board card. Whether this is “one resume per task” or “one resume per restart” is not settled; this frame draws the plan row’s wording, resumes once and then stops as today (open question for Eng 2 in the audit note).',
    _board(None, _STOPPED_COL, 1), _group('crew-budget-exhausted'), 'crew-budget-exhausted')

# ---------------------------------------------------------------- board, 320 px panel
_N = _base('crew-board-narrow-panel')
_N = _k_sub(_N, '<b>Crew</b><span class="cwpv">Preview</span><span class="pha">', '<b>Crew</b><span class="cwpv">Preview</span>' + _PL + '<span class="pha">')
_N = _k_sub(_N, 'Crew<span class="cwpv">Preview</span><span class="n">4</span>', 'Crew<span class="cwpv">Preview</span>')
_N = _k_sub(_N, '<div class="t">Use next in the auth redirect</div><div class="e">claude · Sonnet 5.5</div></div>',
            '<div class="t">Use next in the auth redirect</div><div class="e">claude · Sonnet 5.5</div><div class="ln t9q">' + _ICR + _RESUMED_SHORT + '</div></div>')
# the Needs you group: a resume adds nothing, so the group is closed at 0 (its question card goes: this frame is about the resume)
_a = _N.index('<div class="cwacc amber">')
_z = _N.index('<div class="cwacc"><svg class="ic sm" aria-hidden="true"><use href="#i-right"/></svg><span class="st ok">', _a)
_N = _N[:_a] + '<div class="cwacc"><svg class="ic sm" aria-hidden="true"><use href="#i-right"/></svg><span class="st warn"><i class="sd"></i>Needs you</span><span class="n">0</span></div>' + _N[_z:]
_fr('kc8-resumed-card-narrow', 'Taskboard in a 320 px panel: a task resumed after a restart',
    'The same line on the card in the panel’s list: Running is open with its one card, and the line wraps to two lines under the engine; nothing is cut. Needs you is closed and reads 0 (the question that sat there in the base frame is left out so this frame holds only the resume). '
    'Under the same rule as the wide board: a resumed task is working and raises nothing. The thread beside the panel is the base frame’s, with its own pending command; that command is not part of this frame.',
    _N, _group('crew-board-narrow-panel'), 'crew-board-narrow-panel')

# ---------------------------------------------------------------- the task's zoom
_Z = _base('flow-narrow-window')
_Z = _k_sub(_Z, '<h3>Crew<span class="cwpv">Preview</span></h3>', '<h3>Crew<span class="cwpv">Preview</span>' + _PL + '</h3>')
_Z = _k_sub(_Z, '<span class="fbadge">Round 1</span><span class="fbadge">verifying</span>', '<span class="fbadge">Round 4</span><span class="fbadge">running</span>')
_Z = _k_sub(_Z, '<span class="ghost" aria-disabled="true" style="height:26px;padding:0 10px;color:var(--t3)">Re-run checks</span>', '<span class="ghost" aria-disabled="true" style="height:26px;padding:0 10px;color:var(--t3)">Re-run checks</span>')


def _row(caret, icon, name, kind, label, spin=False):
    lead = '<i class="spin" aria-label="Working"></i>' if spin else '<i class="sd"></i>'
    return ('<div class="row"><svg class="ic sm" aria-hidden="true"><use href="#i-%s"/></svg><svg class="ic sm" aria-hidden="true"><use href="#i-%s"/></svg><b>%s</b>'
            '<span class="n"><span class="st %s">%s%s</span></span></div>') % (caret, icon, name, kind, lead, label)


_STAGES = ('<div class="fsm c" style="flex:none">' + _row('right', 'brief', 'Brief', 'ok', 'Written') + _row('right', 'gate', 'Route', 'ok', 'Routed')
           + _row('right', 'wrench', 'Build', 'info', 'Running', True) + _row('right', 'check2', 'Checks', 'neutral', 'Waiting')
           + _row('right', 'eye', 'Code review', 'neutral', 'Waiting') + _row('right', 'shield', 'Security review', 'neutral', 'Waiting')
           + _row('right', 'scan', 'Finding check', 'neutral', 'Waiting') + _row('right', 'branch', 'Merge queue', 'neutral', 'Waiting')
           + _row('right', 'git', 'Main', 'neutral', 'Waiting') + _row('right', 'user', 'You', 'neutral', 'Waiting') + '</div>')
_a = _Z.index('<div class="fsm c" style="flex:none">')
_z = _Z.index('<div style="padding:12px 14px 16px;', _a)
_NOTEBOX = ('<div role="status" style="margin:10px 14px 0;border-radius:10px;background:var(--raise);padding:10px 12px;display:flex;gap:8px;align-items:flex-start;font-size:12.5px;color:var(--t1);line-height:1.45;flex:none">'
            + _ICR + '<span style="min-width:0;overflow-wrap:anywhere"><b style="font-weight:500">' + _RESUMED + '</b> <span style="color:var(--t2)">The worker’s run was lost when Orbyn restarted at 14:21, so the task picked up from the last round that was verified. A task resumes once.</span></span></div>')
_Z = _Z[:_a] + _NOTEBOX + _STAGES + _Z[_z:]
# Brief box: the budget carried over
_BUD = ('<span>Budget</span><span style="color:var(--t1);overflow-wrap:anywhere">40 turns · 30 min</span></div></section>')
assert _Z.count(_BUD) == 1, ('kc8 budget row', _Z.count(_BUD))
_Z = _Z.replace(_BUD, '<span>Budget</span><span style="color:var(--t1);overflow-wrap:anywhere">40 turns · 30 min</span>'
                '<span>Used</span><span style="color:var(--t1);overflow-wrap:anywhere">17 turns · 18 min</span>'
                '<span>Left</span><span style="color:var(--t1);overflow-wrap:anywhere">23 turns · 12 min. Carried over; no new budget.</span></div></section>')
# Gates: the last verified round
_Z = _k_sub(_Z, '<span style="color:var(--t3)">Decided by Code</span><span style="color:var(--t3)">Sat 7 Nov, 14:10</span></div></section>',
            '<span style="color:var(--t3)">Decided by Code</span><span style="color:var(--t3)">Round 3 · Sat 7 Nov, 14:10</span></div></section>')
# Rounds: the timeline of the task
_RD = '<div style="display:flex;flex-wrap:wrap;gap:6px"><span class="fbadge">Round 1 · verifying</span></div>'
_Z = _k_sub(_Z, _RD, '<div style="display:flex;flex-wrap:wrap;gap:6px"><span class="fbadge">Round 1 · verified</span><span class="fbadge">Round 2 · verified</span><span class="fbadge">Round 3 · verified</span>'
            '<span class="fbadge">Round 4 · resumed after a restart</span></div>'
            '<span style="color:var(--t3);font-size:12px">Minutes count from when the task started, so the time Orbyn was closed is part of the 18 min.</span>')
_h = re.search(r'(<div class="app uni has-side collapsed" style="width:640px;height:)(\d+)(px">)', _Z)
assert _h, 'kc8: app height'
_Z = _Z[:_h.start(2)] + str(int(_h.group(2)) + 60) + _Z[_h.end(2):]
_fr('kc8-resumed-detail', 'Task zoom: a task resumed after a restart (640 px)',
    'The task’s zoom while it runs again. A note under the header says what happened in the app’s words for a ledger line: “' + _RESUMED + '” and that a task resumes once. The header reads Round 4 and running. '
    'The stage list shows round 4 in progress: Build is running, Checks and what follows wait. In the Brief box the budget is the brief’s own, 40 turns and 30 min, with two added rows: what is used (17 turns, 18 min) and what is left (23 turns, 12 min), marked as carried over, no new budget. '
    'The minutes are counted from the task’s start, as recover.rs sets the timer today (budget_left of created_at), so the time Orbyn was closed counts; the line under Rounds says so. Whether it should is an open question for Eng 2. '
    'Rounds lists 1 to 3 as verified and round 4 as resumed after a restart; Gates keeps the last verified round’s check. The rest of the zoom (Route, Findings, Merge and main, You) is unchanged.',
    _Z, _group('flow-narrow-window'), 'flow-narrow-window')

# ---------------------------------------------------------------- the ledger
_LG = _base('crew-ledger-masked')
_LG = _k_sub(_LG, '<h3>Crew<span class="cwpv">Preview</span></h3>', '<h3>Crew<span class="cwpv">Preview</span>' + _PL + '</h3>')


def _led(rows, foot):
    g = _LG
    a = g.index('<div class="t8r"><span class="t">')
    z = g.index('<div class="t8foot">')
    out = ''.join('<div class="t8r"><span class="t">%s</span><span class="w">%s</span><span>%s</span><span class="n">%s</span></div>' % r for r in rows)
    g = g[:a] + out + g[z:]
    g = _k_sub(g, '<span>Secret values are masked before an entry is written, so there is nothing to reveal here. The ledger is meant to keep every event.</span>', '<span>%s</span>' % foot)
    return g


_FOOT = 'Entries about the restart are written by Crew, not by a worker. The ledger is meant to keep every event.'
_fr('kc8-resumed-timeline', 'Ledger: a task resumed after a restart',
    'The task’s story in the ledger, in order: round 3 verified, the restart that lost the worker’s run, the resume (“' + _RESUMED + '”, with what is left of the budget in Notes), and round 4 starting. '
    'The “Who” of the two restart entries is Crew, since no worker wrote them. The Report tab and the ledger page are Planned in the beta, as their own frame says (crew-ledger-masked); only the four entries are new here. '
    'A person finds the same two sentences on the task’s zoom (kc8-resumed-detail) and the card’s short line (kc8-resumed-card).',
    _led([('14:02', 'claude · worker', 'Round 3 verified: <span class="t8mono">3 of 3</span> checks passed', 'Decided by Code'),
          ('14:21', 'Crew', _LOST, 'Task: Use next in the auth redirect'),
          ('14:21', 'Crew', _RESUMED, 'Resume used · 23 turns, 12 min left · no new budget'),
          ('14:22', 'claude · worker', 'Round 4 started', 'Same brief · same key')], _FOOT),
    _group('crew-ledger-redaction-locked'), 'crew-ledger-redaction-locked')

_fr('kc8-resumed-stopped-again-timeline', 'Ledger: a resumed task whose worker was lost again',
    'The same task after a second restart: the resume entry, round 4 starting, the second “' + _LOST + '” and a Stopped entry that says why it did not resume again (“' + _STOP_NEW + '”) with the last verified round in Notes. '
    'The first half of the stop sentence is what the app writes today (“' + _STOP_TODAY + '”, reason engine_error); the rest is Planned. No budget is spent by the stop and none is added. '
    'The ledger keeps every entry, so the resume stays visible after the stop.',
    _led([('14:21', 'Crew', _RESUMED, 'Resume used · 23 turns, 12 min left'),
          ('14:22', 'claude · worker', 'Round 4 started', 'Same brief · same key'),
          ('14:34', 'Crew', _LOST, 'Task: Use next in the auth redirect'),
          ('14:34', 'Crew', 'Stopped · engine error: ' + _STOP_TODAY + ' ' + _STOP_NEW, 'Last verified round: 3')], _FOOT),
    _group('crew-ledger-redaction-locked'), 'crew-ledger-redaction-locked')

# ---------------------------------------------------------------- the inbox
_I = _base('needsyou-stop')
_I = _k_sub(_I, '<h3>Crew<span class="cwpv">Preview</span></h3>', '<h3>Crew<span class="cwpv">Preview</span>' + _PL + '</h3>')
_I = _k_sub(_I, 'Crew<span class="cwpv">Preview</span><span class="n">2</span>', 'Crew<span class="cwpv">Preview</span><span class="n">1</span>')
_I = _k_sub(_I, '<span class="fil on">Needs you 2</span><span class="fil">Stops 2</span>', '<span class="fil on">Needs you 1</span><span class="fil">Stops 1</span>')
_a = _I.index('<div class="nyi">')
_z = _I.index('<div style="padding:0 2px;color:var(--t3);font-size:12px">Dismiss hides this stop on this device.</div>')
_ROW = ('<div class="nyi"><span class="rk">1</span><div class="tt"><b>Stopped · engine error</b><div class="m"><span>Task 7a3e91c</span></div>'
        '<div class="cost">' + _STOP_TODAY + ' ' + _STOP_NEW + ' Round 3 is the last verified round.</div></div><div class="ac"><span class="btn">Open</span><span class="ghost">Dismiss</span></div></div>')
_I = _I[:_a] + _ROW + _I[_z:]
_I = _k_sub(_I, '<div style="padding:0 2px;color:var(--t3);font-size:12px">Dismiss hides this stop on this device.</div>',
            '<div style="padding:0 2px;color:var(--t3);font-size:12px">Dismiss hides this stop on this device.</div>'
            '<div style="padding:0 2px;color:var(--t3);font-size:12px">A task that resumed after a restart is not listed: it is running again. Its card on the Board says so.</div>')
_fr('kc8-resumed-inbox', 'Needs you: a resumed task is not listed, one that stopped again is',
    'The inbox after the second stop: one row, “Stopped · engine error”, in the shape of the existing stop rows (the task by its id, the reason in words, Open and Dismiss, “Dismiss hides this stop on this device.”). '
    'The task that resumed after the first restart raised nothing and has no row; a muted line under the list says so. Counts agree: the sidebar, the tab and the filter all read 1. '
    'Open question for Eng 2 and Eng 3: today only a trip-wire stop (too many denials, possible injected instructions) is an inbox row; a task stopped with engine_error sits in the board’s Stopped · Cancelled column and has no inbox item. '
    'This row is therefore Planned; it follows the plan for KC3’s one needs-you field, if that field is to include a stop the person has not seen. If it is not, delete this row and the stopped card on the board is all there is.',
    _I, _group('needsyou-stop'), 'needsyou-stop')

# ---------------------------------------------------------------- insert
_have = {s[1] for s in SECTIONS}
_added = []
for _g, _i, _t, _d, _h2 in _FRAMES:
    if _i in _have:
        continue
    _an = _ANCHOR[_i]
    _pos = _k_idx(_an) + 1
    while _pos < len(SECTIONS) and SECTIONS[_pos][1].startswith('kc8-resumed-'):
        _pos += 1
    SECTIONS.insert(_pos, (_g, _i, _t, _d, _h2))
    _added.append(_i)
_new_ids = [f[1] for f in _FRAMES]
assert len(_new_ids) == len(set(_new_ids)) == 7
_old = [s for s in SECTIONS if s[1] not in set(_new_ids)]
assert _old == [s for s in _K_BEFORE if s[1] not in set(_new_ids)], 'kc8: an existing section changed'
assert all(any(s[1] == i for s in SECTIONS) for i in _new_ids)
assert len(SECTIONS) - len(_K_BEFORE) == len(_added)
print('crew KC8 resumed: new %d: %s' % (len(_added), ', '.join(_added)))
