"""Crew pass 182: the KC3 frames (needs-one-source-*) in the words the merged service uses, judged against origin/main.

App read at origin/main 8c3d5048f (KC3 service commit fbc73ad5c, "one needs-you field and one working function"; git show only, HEAD of repo/orbyn-engineering never moved; tests read, not run):
  crates/orbyn-contracts/src/crew/flow_board.rs (FlowCard.needs_you, .reason, .working; FlowWorking = running | verifying | retry | fix), crew/flow_map.rs (FlowNode.working),
  crew_dashboard.rs (CrewDashboard.live: needs_you by kind, working by why, truncated; Idle is not served), crew/needs_you.rs (NeedsYouKind: ten kinds, none is a held-command approval, none a review that waits),
  autopilot.rs (waiting_elsewhere), crates/orbyn-core/src/crew/working.rs (the one working function and its truth table), flow/board.rs, flow/map.rs, needs_you.rs (fixed_reason).
  Web at the same commit: nothing outside web/src/generated reads FlowCard.needs_you / .working, FlowNode.working, CrewDashboard.live or waiting_elsewhere; BoardView.tsx draws card.reason as the amber line for a needs_person card, no kind
  sentence and no Working line; MapView.tsx draws quiet, not working; no dashboard "Right now" row; the Inbox reads the shared list only for watch, could-not-stop and stopped-twice items.

What changes (word swaps and Planned pills only; the kit asserts every replacement count):
  needs-one-source-board, -board-narrow-panel   the question card's amber line reads "Asked you a question · <the question>"; the command and review cards carry a Planned pill (no such kind in the field). Captions rewritten.
  needs-one-source-working-board                "Working · checks running" and "Working · retrying after a failed check" (no "2 of 3", no "round 2"). Caption rewritten.
  needs-one-source-working-not-idle             Map rows: no "2 of 3", no "round 2", no "1 of 1"; the subagent line is dropped (FlowWorking has no subagent value; that row reads plain Working);
                                                header "4 working · 0 need you" (no idle count). Caption rewritten.
  needs-one-source-idle                         header "0 working · 0 need you"; the joined member's Idle word carries a Planned pill (the service has no Idle for a worker). Caption rewritten.
  needs-one-source-dashboard                    "A retry, round 2" -> "Retrying after a failed check"; the Idle tile and the two rows with no kind carry a Planned pill; "none is idle" dropped. Caption rewritten.
  needs-one-source-inbox, -review-queue, -cleared   caption only (stage identical, asserted).
Executed by crew.py (exec in its namespace, LAST, after pass 181). Idempotent: a second exec finds the mark "Pass 182 note." and changes nothing.
Alone: python3 kit/fix_crew_pass_182.py
"""
import os as _os
import re as _re
from html.parser import HTMLParser as _HP182

if 'SECTIONS' not in globals():
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_SHA182 = '8c3d5048f'
_SVC182 = 'fbc73ad5c'
_MARK182 = 'Pass 182 note.'
_BOARD182, _NARROW182, _INBOX182, _RQ182, _DASH182 = ('needs-one-source-board', 'needs-one-source-board-narrow-panel', 'needs-one-source-inbox',
                                                       'needs-one-source-review-queue', 'needs-one-source-dashboard')
_MAP182, _IDLE182, _WB182, _CLR182 = ('needs-one-source-working-not-idle', 'needs-one-source-idle', 'needs-one-source-working-board', 'needs-one-source-cleared')
_ALL182 = [_BOARD182, _NARROW182, _INBOX182, _RQ182, _DASH182, _MAP182, _IDLE182, _WB182, _CLR182]
_PRE182 = list(SECTIONS)
_IDS182 = [s[1] for s in _PRE182]


class _Bal182(_HP182):
    VOID = {'br', 'hr', 'img', 'input', 'meta', 'link', 'path', 'circle', 'rect', 'line', 'use', 'polyline', 'polygon', 'ellipse'}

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


def _sub182(s, old, new, count=1):
    n = s.count(old)
    assert n == count, ('pass182: replace count', n, count, old[:100])
    return s.replace(old, new)


def _idx182(i):
    hits = [k for k, s in enumerate(SECTIONS) if s[1] == i]
    assert len(hits) == 1, ('pass182: frame not found once', i, len(hits))
    return hits[0]


def _check_caption182(i, c):
    assert '<' not in c and '>' not in c, ('pass182: raw angle bracket in the caption', i)
    assert '—' not in c, ('pass182: em dash in the caption', i)
    assert c.count(_MARK182) == 1, ('pass182: the mark', i)


def _pill182(title, inline=False):
    # inline: inside a dashboard tile row (.t10e span is display:flex), so the pill stays on the row's line
    return '<span class="cwpv" title="%s" style="%sflex:none;white-space:nowrap">Planned</span>' % (title, 'display:inline-flex;margin-left:8px;' if inline else 'margin-left:0;')


# ------------------------------------------------------------------ the words
_QUESTION182 = 'Ignore a next outside the app, or refuse it?'
_AMB_Q_OLD = '<div class="ln amb">Asked you a question</div>'
_AMB_Q_NEW = '<div class="ln amb">Asked you a question · ' + _QUESTION182 + '</div>'
_T_CMD182 = 'Planned: the needs-you field has no kind for a held command, so no service read names this card'
_T_REV182 = 'Planned: a review that waits is not a kind of the needs-you field; the Review queue owns it (waiting_elsewhere never counts it)'
_AMB_A_OLD = '<div class="ln amb">A command needs your approval</div>'
_AMB_A_NEW = '<div class="ln amb">A command needs your approval ' + _pill182(_T_CMD182) + '</div>'
_AMB_R_OLD = '<div class="ln amb">The review waits for you</div>'
_AMB_R_NEW = '<div class="ln amb">The review waits for you ' + _pill182(_T_REV182) + '</div>'

# ------------------------------------------------------------------ shared sentences of the notes
_APP182 = ('App read at origin/main ' + _SHA182 + ' (the KC3 service commit is ' + _SVC182 + '; git show only, the app checkout never moved; tests read, not run). ')
_WEB182 = ('The web draws none of it: at ' + _SHA182 + ' nothing in web/src outside web/src/generated reads FlowCard.needs_you or FlowCard.working, FlowNode.working, CrewDashboard.live or the review queue’s waiting_elsewhere, '
           'so the label stays Planned (Beta needs the web to draw it and a named web test to cover it). The web board half is Eng 1’s and is not merged at that commit. ')
_KINDS182 = ('task_needs_person, could_not_start, manual_check, merge_waiting, background_review, watch_failing, watch_could_not_run, tripwire_stop, worker_stopped_twice and could_not_stop')
_WORKING182 = ('Working comes from one function (crates/orbyn-core/src/crew/working.rs, test a_worker_is_working_only_while_it_owns_live_work) that answers one of four reasons: running (a live turn), verifying (the checks are running), '
               'retry (a retry is queued after a failed check) or fix (a fix of a review finding has not finished). It sends the reason only: no round, no count of checks and no subagent, so the page draws none. ')

# ------------------------------------------------------------------ captions
_BOARD_D = (
    'Service built and tested, web not drawn, so Planned. The Taskboard’s Needs you column lists every task, run or merge that waits for the person, and nothing else, because the service builds it from the one needs-you field and not from the task’s run state '
    '(crates/orbyn-core/src/crew/flow/board.rs; tests in crates/orbyn-core/src/crew/tests/flow_board.rs: the_needs_you_column_is_the_one_field_and_a_live_card_is_working, a_dismissed_could_not_start_card_keeps_its_place_without_a_sentence, '
    'a_cancelled_task_whose_worker_could_not_be_stopped_is_a_needs_you_card_until_a_stop_holds, the_board_names_every_wait_of_its_crew_past_the_inboxs_two_hundred). '
    'A card carries needs_you (the kind), reason (the field’s one redacted line, at most 160 characters) and working. '
    'Two of the four waits drawn here are built in the service. A task that needs an answer ends with the amber sentence “Asked you a question · ” and the question itself, inside the one amber line and not on a line of its own. '
    'A merge that waits ends with “The merge waits for you”: the card is a task that passed, but its merge waits, so it sits in Needs you and not in Passed (asserted in the first test above, kind merge_waiting). '
    'The service’s own line on that card is “A merge needs your decision.”; the sentence per kind is the page’s, the web’s part. '
    'The other two are Planned and carry a Planned pill, because the field has no such kind: a command that needs approval, and a merged change whose review waits (that wait belongs to the Review queue). '
    'The field’s kinds are ' + _KINDS182 + '. One built kind is not drawn, to keep the four-card layout: manual_check, “A check only a person can make is waiting.” (the core’s own words, needs_you.rs fixed_reason), which would be a fifth card. '
    'The counts here, and the sidebar’s 4, are sample data. The Running and Verifying cards wait for nothing, so they are not amber. '
    'Opening a card or a row goes to the place that already answers it, and no frame adds an Answer screen: the task’s thread for a question and a held command, the merge’s own place in the Merge queue for a merge, the Review queue for a review. '
    'The web today: BoardView.tsx draws a needs_person card’s reason as the one amber line, with no kind sentence and no “Asked you a question · ” prefix, and reads no needs_you or working; no web test covers the prefix or the kinds. ' + _WEB182 +
    _MARK182 + ' ' + _APP182 + 'Source: plan row KC3 (parity row M23). Sample data: tasks, engines and times are examples.')

_NARROW_D = (
    'Service built and tested, web not drawn, so Planned: the same four waits as needs-one-source-board, in the panel’s state-group list, with the same words and the same two Planned pills (a command that needs approval, a review that waits; no such kind in the field). '
    'Needs you opens first with its four cards; each keeps its kind, its title, the engine and the one amber sentence, and the question’s sentence carries the question itself (“Asked you a question · ” and the text). '
    'The other groups stay collapsed with their counts. The count beside Needs you (4) is sample data and the sidebar’s 4. Nothing scrolls sideways. '
    'Opening a card or a row goes to the place that already answers it, and no frame adds an Answer screen, as in needs-one-source-board. '
    'The panel list is the built one (web/src/features/crew/board/BoardView.tsx); its Needs you group reads the board route’s needs_you column, which the service now builds from the one needs-you field (tests listed in needs-one-source-board), '
    'and the web draws the card’s reason only, as in that frame. ' + _WEB182 + _MARK182 + ' ' + _APP182 + 'Source: plan row KC3 (parity row M23). Sample data.')

_INBOX_NOTE = (' ' + _MARK182 + ' ' + _APP182 + 'The service’s list (GET /api/crew/needs-you, crates/orbyn-core/src/crew/needs_you.rs) already carries a question item (kind task_needs_person with the question, at most 600 characters) and a merge that waits (merge_waiting); '
               'it has no kind for a held command and none for a review that waits, so the command row and the “Merges” chip stay Planned, as drawn. '
               'The web Inbox does not draw the question or the merge: web/src/features/crew/needsyou/api.ts sharedWaiting reads the shared list for watch, could-not-stop and stopped-twice items only. '
               'The question’s text is this row’s bold title, so the amber line here is the kind’s own words; the Board card has no other place for the question and carries it inside the amber line (needs-one-source-board). '
               'Nothing in the picture changed in pass 182.')

_RQ_NOTE = (' ' + _MARK182 + ' ' + _APP182 + 'The service now sends this queue’s “what waits elsewhere”: waiting_elsewhere, a count per kind read from the one needs-you field, never counting a wait this queue owns '
            '(crates/orbyn-core/src/crew/tests/background_review.rs: what_waits_elsewhere_is_the_one_needs_you_field). The kinds it can name are those of the field, so a command that needs approval cannot be one of them yet: '
            'the line “a question, a command to approve and a merge” stays a sample with its Planned pill. A review that waits is this queue’s own and is not in the field. '
            'The web does not read waiting_elsewhere (nothing outside web/src/generated mentions it), so the line stays Planned. Nothing in the picture changed in pass 182.')

_DASH_D = (
    'Service built and tested, web not drawn, so Planned: above the four history tiles, a “Right now” row that is not a figure over the window: Needs you (split by kind) and Working (split by why); the Idle tile is Planned in the service too. '
    'The service sends it as CrewDashboard.live: needs_you (a count per kind, only kinds with an item, narrowed to this repository), working (a count per reason, their sum is the Working count) and truncated '
    '(the read cuts older workers at its bound, so a count is never drawn as complete when it is true). '
    'Needs you is the field the Board and the Inbox read, not necessarily the same count: a background run’s item has no card on the board, and another repository’s items are not here. '
    'In this sample the question and the merge rows are built kinds; “A command to approve” and “A review that waits” carry a Planned pill, because the field has no such kind. '
    'Working reads the one working function: the rows here are the reasons “Checks running” (verifying) and “Retrying after a failed check” (retry); the other two are plain Working (running) and “Fixing a review finding” (fix). No round and no count of checks. '
    'Idle is not served: the store keeps no crew member that holds no task, so a genuine idle worker cannot be told from one that never joined (the Idle tile carries a Planned pill). '
    'The tiles are a live count of now on this device: they ignore the 30, 60 and 90 day range (tests in crates/orbyn-core/src/crew/tests/dashboard.rs: the_live_row_reads_the_one_needs_you_field_and_the_one_working_function, '
    'the_live_row_counts_only_this_projects_workers_and_waits, a_fix_in_flight_reads_working_in_the_live_row; crates/orbynd/src/routes/crew_dashboard_tests.rs reads live over HTTP). '
    'Today the web’s dashboard (web/src/features/crew/dashboard/Tiles.tsx, live.test.tsx) draws the history tiles only and no “Right now” row. ' + _WEB182 + _MARK182 + ' ' + _APP182 +
    'Source: plan row KC3 (parity row M23). Sample data.')

_MAP_D = (
    'Service built and tested, web not drawn, so Planned: a worker row reads Working while it owns live work, and the row says which in the page’s words: nothing more for a plain live turn, “Checks running”, “Retrying after a failed check”, or, on a task that already passed, “fixing a review finding”. '
    + _WORKING182 +
    'The subagent line of the earlier picture is dropped: there is no subagent reason, so that row reads plain Working (the subagent rows are drawn in crew-map-deep, Planned). '
    'None of them reads Idle, none says Quiet and none waits for the person, so the header says “4 working · 0 need you” (no idle count: the service serves none) and the sidebar carries no count. '
    'Working is the worker’s word; the Map’s state is still the task’s run state, and Quiet or May be stuck is the separate silence word (crates/orbyn-core/src/crew/flow/map.rs, unit test quiet_is_not_working; flow_map.rs lists working among a node’s keys but no Map-route test asserts its value). '
    'Open question for the lead: whether the row keeps Running and Verifying and adds only the line. '
    'Today the web’s Map (MapView.tsx) draws the quiet word and the task’s state and reads no working. ' + _WEB182 + _MARK182 + ' ' + _APP182 + 'Source: plan row KC3 (parity row M23). Sample data.')

_IDLE_D = (
    'Planned, not built: when the one field says nothing waits and no worker owns live work, the page says so in every place at once: the header reads “0 working · 0 need you”, the sidebar has no count, the Board’s Needs you column is empty and the Inbox is empty. '
    'The two finished workers read Passed, not Idle (their work is done). The joined member that holds no task reads Idle, and that word is Planned: the service has no Idle for a worker '
    '(CrewDashboard.live serves none, because the store keeps no crew member that holds no task), so the header no longer counts idle workers and the Idle word carries a Planned pill. '
    'Idle exists for a background crew only, derived once on the service (crates/orbyn-core/src/crew/background.rs background_wire: nothing running and nothing waiting for the person; web/src/features/crew/autopilot/approvals/backgroundModel.ts crewStatus); the Map has no Idle word for a worker. '
    + _MARK182 + ' ' + _APP182 + 'The service half that is built: the worker’s Working word and the empty Needs you field (tests named in needs-one-source-working-not-idle and needs-one-source-board); the web draws neither. Source: plan row KC3 (parity row M23). Sample data.')

_WB_D = (
    'Service built and tested, web not drawn, so Planned: two tasks are in progress, a retry in Running and checks in Verifying, and neither waits for the person. Their cards are not amber; each says Working and why in one line, with no number: '
    '“Working · retrying after a failed check” and “Working · checks running”. A plain live turn says just “Working”, and a task that passed whose fix of a review finding is running says “Working · fixing a review finding” (it sits in the Passed rail, not drawn here). '
    + _WORKING182 +
    'Needs you is empty and says so, and that is the same 0 as the Inbox, the Review queue and the sidebar (no count), because all of them read the one field and a worker that owns live work is neither waiting nor idle. '
    'In the service the Running and Verifying columns are the task’s run state and a card’s working is separate (crates/orbyn-core/src/crew/tests/flow_board.rs: the_needs_you_column_is_the_one_field_and_a_live_card_is_working asserts working = running on a live card in Running with no needs_you). '
    'The Running and Verifying columns and their spinners are built in the web (web/src/features/crew/board/model.ts COLUMNS); the Working line and the empty-column sentence are not drawn, and no web test covers them. '
    + _WEB182 + _MARK182 + ' ' + _APP182 + 'Source: plan row KC3 (parity row M23). Sample data.')

_CLR_NOTE = (' ' + _MARK182 + ' ' + _APP182 + 'Corrects the “Today” sentence above: the service now builds the Board’s Needs you column from the one needs-you field, so an answered task leaves the column when the field stops naming it '
             '(crates/orbyn-core/src/crew/tests/flow_board.rs: the_needs_you_column_is_the_one_field_and_a_live_card_is_working shows a card leaving on a dismissal, a_cancelled_task_whose_worker_could_not_be_stopped_is_a_needs_you_card_until_a_stop_holds shows one leaving when a stop holds); '
             'the dashboard’s live row reads the same field (crates/orbyn-core/src/crew/tests/dashboard.rs: the_live_row_reads_the_one_needs_you_field_and_the_one_working_function). '
             'The web redraws none of it from the field (the Inbox keeps its own routes and its browser-stored dismissals), so every row stays Planned. The card “says Working” as the plain Working word, with no number. Nothing in the picture changed in pass 182.')


# ------------------------------------------------------------------ apply
_k182 = {i: _idx182(i) for i in _ALL182}
if _MARK182 in SECTIONS[_k182[_BOARD182]][3]:
    assert all(_MARK182 in SECTIONS[_k182[i]][3] for i in _ALL182), ('pass182: the mark is on some frames only',)
    print('crew pass 182: already applied, nothing to do')
else:
    _old182 = {i: SECTIONS[_k182[i]] for i in _ALL182}
    for _i in _ALL182:
        assert _old182[_i][3].startswith('Planned, not built:'), ('pass182: not the pass-138 caption', _i)

    def _put182(i, desc=None, stage=None):
        g, k, t, d, s = _old182[i]
        SECTIONS[_k182[i]] = (g, k, t, d if desc is None else desc, s if stage is None else stage)
        _check_caption182(i, SECTIONS[_k182[i]][3])

    # ---- board and narrow panel
    for _id, _desc in ((_BOARD182, _BOARD_D), (_NARROW182, _NARROW_D)):
        _s = _old182[_id][4]
        _s = _sub182(_s, _AMB_Q_OLD, _AMB_Q_NEW)
        _s = _sub182(_s, _AMB_A_OLD, _AMB_A_NEW)
        _s = _sub182(_s, _AMB_R_OLD, _AMB_R_NEW)
        assert _s.count('<div class="ln amb">The merge waits for you</div>') == 1
        if _id == _BOARD182:  # the two Planned pills and the longer amber line grow the Needs you column: the frame gets the height it needs
            _s = _sub182(_s, 'class="app uni has-side" style="height:990px"', 'class="app uni has-side" style="height:1060px"')
        if _id == _NARROW182:  # the Planned pills wrap the two cards onto more lines: the frame grows so the last group stays inside it
            _s = _sub182(_s, 'class="app uni has-side" style="height:920px"', 'class="app uni has-side" style="height:960px"')
        _put182(_id, _desc, _s)

    # ---- inbox, review queue, cleared: caption only
    _put182(_INBOX182, _old182[_INBOX182][3] + _INBOX_NOTE)
    _put182(_RQ182, _old182[_RQ182][3] + _RQ_NOTE)
    _put182(_CLR182, _old182[_CLR182][3] + _CLR_NOTE)

    # ---- dashboard
    _s = _old182[_DASH182][4]
    _s = _sub182(_s, '<i>A retry, round 2</i>', '<i>Retrying after a failed check</i>')
    _s = _sub182(_s, '<span class="t10f">None of them is idle, and none waits for you</span>', '<span class="t10f">None of them waits for you</span>')
    _s = _sub182(_s, '<span><i>A command to approve</i><b>1</b></span>',
                 '<span><i>A command to approve ' + _pill182(_T_CMD182, True) + '</i><b>1</b></span>')
    _s = _sub182(_s, '<span><i>A review that waits</i><b>1</b></span>',
                 '<span><i>A review that waits ' + _pill182(_T_REV182, True) + '</i><b>1</b></span>')
    _s = _sub182(_s, '<span class="t10l">Idle</span>',
                 '<span class="t10l">Idle ' + _pill182('Planned: the service serves no Idle (the store keeps no crew member that holds no task)') + '</span>')
    _s = _sub182(_s, '<h5 class="t10h5">Right now<span class="cwpv" style="margin-left:0;flex:none;white-space:nowrap">Planned</span>',
                 '<h5 class="t10h5">Right now<span class="cwpv" title="Planned: the service sends CrewDashboard.live, the web does not draw this row yet" style="margin-left:0;flex:none;white-space:nowrap">Planned</span>')
    _put182(_DASH182, _DASH_D, _s)

    # ---- Map: working
    _s = _old182[_MAP182][4]
    _s = _sub182(_s, '4 workers · 4 working · 0 idle · 0 need you', '4 workers · 4 working · 0 need you')
    _s = _sub182(_s, '<span>Checks running, 2 of 3</span>', '<span>Checks running</span>')
    _s = _sub182(_s, '<span>Retrying after a failed check, round 2</span>', '<span>Retrying after a failed check</span>')
    _s = _sub182(_s, '<span>A subagent is running, 1 of 1</span>', '')
    _s = _sub182(_s, 'Passed 14:20 · fixing a review finding, round 2', 'Passed 14:20 · fixing a review finding')
    for _bad in ('of 3', 'of 1', 'round 2', 'idle', 'subagent'):
        assert _bad not in _re.sub(r'<[^>]+>', ' ', _s).replace('Subagents not reported', ''), ('pass182: a number or an idle word is left on the Map', _bad)
    _put182(_MAP182, _MAP_D, _s)

    # ---- Map: idle
    _s = _old182[_IDLE182][4]
    _s = _sub182(_s, '3 workers · 0 working · 1 idle · 0 need you', '3 workers · 0 working · 0 need you')
    _s = _sub182(_s, '<span class="st">Idle</span>', '<span class="st">Idle</span>' + _pill182('Planned: the service has no Idle for a worker'))
    _put182(_IDLE182, _IDLE_D, _s)

    # ---- working board
    _s = _old182[_WB182][4]
    _s = _sub182(_s, 'Working · retrying after a failed check, round 2', 'Working · retrying after a failed check')
    _s = _sub182(_s, 'Working · checks running, 2 of 3', 'Working · checks running')
    _put182(_WB182, _WB_D, _s)

    # ---- guards: ids stable, nothing removed, only the nine frames differ, caption-only stages identical, balance
    assert len(SECTIONS) == len(_PRE182)
    assert [s[1] for s in SECTIONS] == _IDS182, 'pass182: ids, count or order changed'
    for _a, _b in zip(_PRE182, SECTIONS):
        if _a[1] in _ALL182:
            assert _a[0] == _b[0] and _a[2] == _b[2], ('pass182: group or title changed', _a[1])
        else:
            assert _a == _b, ('pass182: another section changed', _a[1])
    for _id in (_INBOX182, _RQ182, _CLR182):
        assert SECTIONS[_k182[_id]][4] == _old182[_id][4], ('pass182: a caption-only frame’s stage changed', _id)
    for _id in (_BOARD182, _NARROW182, _DASH182, _MAP182, _IDLE182, _WB182):
        _p = _Bal182()
        _p.feed(SECTIONS[_k182[_id]][4])
        _q = _Bal182()
        _q.feed(_old182[_id][4])
        assert (_p.bad, len(_p.stack)) == (_q.bad, len(_q.stack)), ('pass182: html.parser balance moved', _id, (_p.bad, len(_p.stack)), (_q.bad, len(_q.stack)))
    # no frame of the set keeps a count or a round on a Working line
    for _id in _ALL182:
        _vis = _re.sub(r'<[^>]+>', ' ', SECTIONS[_k182[_id]][4])
        assert not _re.search(r'Working · [^<]*\d', SECTIONS[_k182[_id]][4]) and 'round 2' not in _vis and not _re.search(r'\b2 of 3\b', _vis) and '1 of 1' not in _vis, ('pass182: a number is left on a Working line', _id)
    print('crew pass 182: 6 pictures redrawn (%s), 3 captions only (%s); %d screens, ids stable, nothing removed'
          % (', '.join(i.replace('needs-one-source-', '') for i in (_BOARD182, _NARROW182, _DASH182, _MAP182, _IDLE182, _WB182)),
             ', '.join(i.replace('needs-one-source-', '') for i in (_INBOX182, _RQ182, _CLR182)), len(SECTIONS)))
