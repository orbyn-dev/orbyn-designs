"""Crew pass 200: M23 re-judged against origin/main bb756aa89 (orbyn-engineering #1902, #1904, #1908 merged), and a frame-by-frame stale-caption sweep.

App read at origin/main bb756aa89 (git show only, the app checkout never moved; tests read, not run).

Part A (M23):
  needs-one-source-inbox                the Merges row for a merge held at the gate is built and tested (mergeGate.test.tsx); row 4 redrawn to the row the app draws
  needs-one-source-merge-gate-waiting   table: Inbox cell built, Review queue cell service-built, Flow cell service-tested
  needs-one-source-review-queue         the service counts held commands and merge-gate waits since #1908; the web still does not read waiting_elsewhere (Planned)
  needs-one-source-cleared              counts and cells follow the same facts
  needs-one-source-board                kept Beta (nothing false)
  needs-one-source-working-board / -idle  the Board's empty line is what the app says now (no sidebar); the sidebar part stays Planned
  needs-one-source-idle / -dashboard    core now sends the crew-level idle flag (aa4cb13a2); the web draws none
Part B: the stale-caption sweep over lanes, contract, join, disagreement, fork, background-create, watch, backtest, Coverage.
  See audit/pass-200-m23-rejudge.md for every frame checked, with its verdict.

Executed by crew.py (exec in its namespace, LAST). Idempotent: a second exec finds the mark "Pass 200 note." and changes nothing.
Alone: python3 kit/fix_crew_pass_200.py
"""
import os as _os
import re as _re
from html.parser import HTMLParser as _HP200

if 'SECTIONS' not in globals():
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_MARK200 = 'Pass 200 note.'
_SHA200 = 'bb756aa89'
_PRE200 = list(SECTIONS)
_IDS200 = [s[1] for s in _PRE200]


class _Bal200(_HP200):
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


def _balance200(html):
    p = _Bal200()
    p.feed(html)
    return p.bad, len(p.stack)


def _idx200(i):
    hits = [k for k, s in enumerate(SECTIONS) if s[1] == i]
    assert len(hits) == 1, ('pass200: frame not found once', i, len(hits))
    return hits[0]


def _sub200(s, old, new, count=1):
    n = s.count(old)
    assert n == count, ('pass200: replace count', n, count, old[:110])
    return s.replace(old, new)


_EDITS200 = {}   # id -> [subs, notes, picture functions]


def _edit200(i, subs, note, pic=None):
    e = _EDITS200.setdefault(i, [[], [], []])
    e[0].extend(subs)
    e[1].append(note)
    if pic is not None:
        e[2].append(pic)


_RE200 = 'Re-read at origin/main ' + _SHA200 + ' (git show only; tests read, not run).'

# ================================================================ Part A
# ---------------------------------------------------------------- needs-one-source-inbox
_MG200 = ('crates/orbyn-core + web: mergeGateItems in web/src/features/crew/needsyou/assemble.ts, read by api.ts sharedWaiting, drawn by NeedsYouInbox.tsx; '
          'web/src/features/crew/needsyou/mergeGate.test.tsx “is a Merges row with the task, the service’s sentence and Open the merge alone, not dismissible”, '
          '“counts in the Merges chip and the inbox total” and “Open the merge goes to the task’s Flow line and sends nothing”')


def _inbox_pic200(s):
    old = ('<span>claude · Opus 5.5 · High risk · keys/rotate.ts · waiting 6 min</span><span class="cwpv" title="Planned: the Inbox draws no row for a merge held at the gate" '
           'style="margin-left:0;flex:none;white-space:nowrap">Planned</span></div><div class="cost">A merge waits for your release</div></div>'
           '<div class="ac"><span class="btn">Open the merge</span><span class="ghost">Open thread</span></div>')
    new = '<span>claude · Opus 5.5</span></div><div class="cost">A merge waits for your release.</div></div><div class="ac"><span class="btn">Open the merge</span></div>'
    return _sub200(s, old, new)


_edit200('needs-one-source-inbox', [
    ('Planned for the rows it adds; the Inbox’s other kinds are built.',
     'Planned for the question row, the merge-that-waits row and the sidebar count; Beta for row 4 (a merge held at the gate) and the Merges chip, which the web draws and mergeGate.test.tsx covers. The Inbox’s other kinds are built.', 1),
    ('Today its shared read of the field serves the watch, could-not-stop and stopped-twice kinds only (web/src/features/crew/needsyou/api.ts sharedWaiting; tests web/src/features/crew/needsyou/couldNotStop.test.tsx, workerStoppedTwice.test.tsx and inbox.test.tsx',
     'Today its shared read of the field serves the watch, could-not-stop, stopped-twice and merge-held-at-the-gate kinds only (web/src/features/crew/needsyou/api.ts sharedWaiting; tests web/src/features/crew/needsyou/couldNotStop.test.tsx, workerStoppedTwice.test.tsx, mergeGate.test.tsx and inbox.test.tsx', 1),
    ('Row 4, a merge held at the gate (merge_gate_waiting, the field’s twelfth kind): see needs-one-source-merge-gate-waiting; the Inbox draws no row for it today (web/src/features/crew/notify/text.ts says so), so the row is Planned. Merges is a new filter chip, Planned.',
     'Row 4, a merge held at the gate (merge_gate_waiting, the field’s twelfth kind; see needs-one-source-merge-gate-waiting), is Beta: the Inbox draws it as a Merges row with the task’s name, “engine · model”, the service’s own sentence “A merge waits for your release.” '
     '(the page’s own copy of it when the item carries none) and one action, Open the merge, which goes to the task’s Flow line and sends nothing. The row is not dismissible and has no Open thread action, no risk and no path, because the item carries none. '
     'Built and tested (' + _MG200 + '). The Merges filter chip is built too (LIVE_KINDS in needsyou/model.ts has merge; the second test above); the 2 drawn here also counts row 3, which is Planned, so with row 4 alone the chip reads 1. '
     'The notification for this kind still opens the task on the Flow line, not the Inbox (notify/text.ts; its comment saying the Inbox draws no row is stale now).', 1),
], 'Row 4 is redrawn to the row the app draws: the “High risk · keys/rotate.ts” part of its line and its Open thread action are removed (the item carries no risk or path, and Open the merge is its only action), '
   'the sentence takes its full stop, and its Planned pill is removed. Rows 1 and 3 and the sidebar count keep their Planned pills. The app draws no waiting time on a row, so row 4 has none (rows 1 and 3 keep theirs as part of the Planned design). '
   'orbyn-engineering #1902 is merged. ' + _RE200 + ' Limit: mergeGate.test.tsx runs the real page on the mock service in jsdom, so the layout is not asserted.', _inbox_pic200)

# ---------------------------------------------------------------- needs-one-source-merge-gate-waiting


def _gate_pic200(s):
    s = _sub200(s, '<div>No row</div><div>Planned (needs-one-source-inbox)</div>',
                '<div>A Merges row: the task, “A merge waits for your release.” and Open the merge</div><div>Built and tested (mergeGate.test.tsx; needs-one-source-inbox)</div>')
    s = _sub200(s, '<div>Service built (cells.rs, from the merge entry that waits). The web words the cell; no test of this cell found</div>',
                '<div>Service built and tested (flow.rs a_merge_waiting_for_the_person_needs_you_and_rises_to_the_top). The web words any cell, Needs you included (flow.test.tsx “Build: Needs you”); no web test draws the Merge cell at Needs you</div>')
    s = _sub200(s, '<div>Counted among “more wait for you in the Inbox” once the Inbox has a row for it</div><div>Planned: the service skips it until then (review_queue.rs, M23 item b); the web does not read that line</div>',
                '<div>Counted among “more wait for you in the Inbox”</div><div>Service built and tested (needs_you.rs: the review queue counts a held command and a merge-gate wait as elsewhere); the web does not read that line, so Planned</div>')
    return _sub200(s, 'class="app uni has-side" style="height:860px"', 'class="app uni has-side" style="height:940px"')


_edit200('needs-one-source-merge-gate-waiting', [
    ('and the dashboard’s word for it, “A merge to release” (web/src/features/crew/dashboard/model.test.ts, waitingKindLabel).',
     'the dashboard’s word for it, “A merge to release” (web/src/features/crew/dashboard/model.test.ts, waitingKindLabel), and the Inbox’s Merges row (mergeGate.test.tsx, see needs-one-source-inbox).', 1),
    ('(crates/orbyn-core/src/crew/flow/cells.rs merge; the cell’s word is the web’s STATE_WORD in flow/live/model.ts; no test of this cell was found in this read).',
     '(crates/orbyn-core/src/crew/flow/cells.rs merge; service test crates/orbyn-core/src/crew/tests/flow.rs a_merge_waiting_for_the_person_needs_you_and_rises_to_the_top asserts the Merge cell at NeedsYou for a merge entry that waits; '
     'the cell’s word is the web’s STATE_WORD in flow/live/model.ts and flow.test.tsx “Build: Needs you” asserts the list draws a Needs you cell, but no web test draws the Merge cell itself at Needs you).', 1),
    ('The Inbox draws no row (needs-one-source-inbox) and the Review queue does not count it among the waits elsewhere (review_queue.rs).',
     'The Inbox draws a Merges row for it (needs-one-source-inbox; built and tested, mergeGate.test.tsx) and, since orbyn-engineering #1908, the service counts it among the waits elsewhere that the Review queue reports '
     '(crates/orbyn-core/src/crew/autopilot/merge/review_queue.rs; crates/orbyn-core/src/crew/tests/needs_you.rs the_review_queue_counts_a_held_command_and_a_merge_gate_wait_as_elsewhere), though no web module reads that line.', 1),
], 'The Inbox cell and the Review queue cell of the table are corrected (the Inbox row is built; the service counts the wait elsewhere, the web does not read the count) and the Flow cell names its service test. '
   'The frame stays Planned: the Taskboard card and the Merge queue tab are not built and no web test names the card’s sentence. ' + _RE200, _gate_pic200)

# ---------------------------------------------------------------- needs-one-source-review-queue


def _rq_pic200(s):
    return _sub200(s, '<span class="cwpv" title="Planned: the core counts these two only once the Inbox has rows for a held command and a merge held at the gate (M23 items a and b)" '
                      'style="margin-left:0;flex:none;white-space:nowrap">Planned</span>', '')


_edit200('needs-one-source-review-queue', [
    ('It skips merge_waiting and background_review, which this queue lists itself, and command_approval and merge_gate_waiting, which have no Inbox row yet (crates/orbyn-core/src/crew/autopilot/merge/review_queue.rs; no test names these skips, so this reading is from the code only). '
     'Once the Inbox has rows for a held command and a merge held at the gate (M23 items a and b, Eng 1), the core counts them too. '
     'The line here is drawn for that final state: a question, a refused start and a watch are counted by the service today; “1 command · 1 merge” carries its own Planned pill because it is counted only after those two Inbox rows exist. '
     'The web reads none of it, so the whole line stays Planned. The earlier note called the skips a gap and said a command and a merge “could never be sent”; that framing was wrong, they are the design.',
     'It skips merge_waiting and background_review, which this queue lists itself (crates/orbyn-core/src/crew/autopilot/merge/review_queue.rs; the test what_waits_elsewhere_is_the_one_needs_you_field asserts a background run’s own review is not counted). '
     'Since orbyn-engineering #1908 it counts a held command (command_approval) and a merge held at the gate (merge_gate_waiting) too, because the Inbox draws a row for each: the Approvals row for the command and the Merges row for the gate (#1902, mergeGate.test.tsx). '
     'Test: crates/orbyn-core/src/crew/tests/needs_you.rs the_review_queue_counts_a_held_command_and_a_merge_gate_wait_as_elsewhere asserts one of each is counted; its two assertions that merge_waiting and background_review are not counted are weak, since neither is raised in that test. '
     'So every kind in the line drawn here, a question, a refused start, a watch, a command and a merge, is counted by the service today. '
     'The web reads none of it, so the whole line stays Planned (one pill; the second pill, which said the command and the merge are counted only after Inbox rows exist, is removed because that is no longer true). '
     'The earlier notes called the skips a gap and then the design; the two kinds are counted now.', 1),
    ('Tell Eng 1 when it draws waiting_elsewhere: the Inbox’s count of the same field includes the merge that waits and the held command, so the two numbers differ on purpose.',
     'Tell Eng 1 when it draws waiting_elsewhere: the Inbox’s count of the same field includes the merge that waits (merge_waiting), which waiting_elsewhere leaves out because this queue lists it, so the two numbers differ on purpose; '
     'the held command and the merge held at the gate are in both.', 1),
], 'The sentences that said a held command and a merge held at the gate have no Inbox row, and that the core counts them only after those rows exist, are corrected: the rows are built and the service counts both. '
   'Label unchanged (Planned): the web reads nothing of waiting_elsewhere and the Review tab is not in this app. ' + _RE200, _rq_pic200)

# ---------------------------------------------------------------- needs-one-source-cleared


def _cleared_pic200(s):
    s = _sub200(s, '“2 more wait for you in the Inbox”: the question and the watch', '“3 more wait for you in the Inbox”: the question, the held command and the watch')
    s = _sub200(s, '<div>To review 1. “1 more waits for you in the Inbox”</div>', '<div>To review 1. “2 more wait for you in the Inbox”</div>')
    s = _sub200(s, 'a held command and a merge held at the gate join once the Inbox has rows for them. The web does not read it',
                'a held command and a merge held at the gate are counted since #1908 (needs_you.rs: the review queue counts a held command and a merge-gate wait as elsewhere). The web does not read it')
    s = _sub200(s, 'Planned for the question and the merge: the shared read serves watch, could-not-stop and stopped-twice only. The command row is the Inbox’s own Approvals row, not the field’s',
                'Planned for the question and the merge that waits: the shared read serves watch, could-not-stop, stopped-twice and merge-held-at-the-gate only (a merge held at the gate has a built Merges row, mergeGate.test.tsx; none is in this sample). The command row is the Inbox’s own Approvals row, not the field’s')
    return s


_edit200('needs-one-source-cleared', [
    ('Not built: the Inbox draws no question or merge row, because its shared read serves the watch, could-not-stop and stopped-twice kinds only (web/src/features/crew/needsyou/api.ts sharedWaiting), and the Review queue’s “more wait for you in the Inbox” line is not read by the web (needs-one-source-review-queue).',
     'Not built: the Inbox draws no question row and no row for a merge whose review waits (merge_waiting), because its shared read serves the watch, could-not-stop, stopped-twice and merge-held-at-the-gate kinds only (web/src/features/crew/needsyou/api.ts sharedWaiting; '
     'a merge held at the gate has a built Merges row, mergeGate.test.tsx, but none is in this sample), and the Review queue’s “more wait for you in the Inbox” line is not read by the web (needs-one-source-review-queue). '
     'The service’s count there includes the held command since #1908, so the sample reads 3 before the answer (the question, the command and the watch) and 2 after it.', 1),
], 'The Review queue counts follow the service: it counts the held command since #1908 (3 before, 2 after), and the Inbox cell says the shared read also serves a merge held at the gate. Label unchanged (Planned): no test follows one answer across the surfaces, '
   'the Inbox draws no question or merge-that-waits row, the web does not read the Review queue count and the sidebar count is not drawn. ' + _RE200, _cleared_pic200)

# ---------------------------------------------------------------- needs-one-source-board (kept)
_edit200('needs-one-source-board', [],
         'Re-judged, kept Beta, nothing false found. Every card drawn is one the web draws and a named test covers (kc3.test.tsx), the held-command card stays absent (its id is the hold’s), '
         'and a merge held at the gate still has no card here because no web test names its sentence (the board.rs match is by id; kc3.test.tsx covers only the reason fallback for an unknown kind). '
         'The sidebar’s 3 stays Planned. The Board’s empty line is judged on needs-one-source-working-board. ' + _RE200)

# ---------------------------------------------------------------- the Board's empty line: needs-one-source-working-board, needs-one-source-idle
_LINE_OLD200 = 'Nothing waits for you. The Inbox, the Review queue and the sidebar say the same.'
_LINE_NEW200 = 'Nothing waits for you. The Inbox and the Review queue say the same.'


def _line_pic200(s):
    return _sub200(s, _LINE_OLD200, _LINE_NEW200)


_edit200('needs-one-source-working-board', [
    ('Needs you is empty and says so: “Nothing waits for you. The Inbox, the Review queue and the sidebar say the same.” (kc3.test.tsx',
     'Needs you is empty and says so: “Nothing waits for you. The Inbox and the Review queue say the same.” (kc3.test.tsx', 1),
    ('That sentence is the app’s wording, and the zero is the same on the Inbox, the Review queue and the sidebar: they all read the one field.',
     'That sentence is the app’s wording since orbyn-engineering #1904, which dropped “and the sidebar” because the Crew row draws no count. The design puts “and the sidebar” back together with the sidebar’s count, which Eng 1 restores; that part is Planned. '
     'In the design the zero is the same on the Inbox, the Review queue and the sidebar: they all read the one field.', 1),
], 'The picture now draws the Board’s empty line as the app says it today, without “and the sidebar” (BoardView.tsx; kc3.test.tsx “says nothing waits for you in an open Needs you column with no card” asserts this exact line). '
   'This supersedes the pass 197 note below that restored the sidebar wording: the sidebar part is Planned until Eng 1 draws the count. Label unchanged (Beta, for the board’s sentence and cards). ' + _RE200, _line_pic200)

_edit200('needs-one-source-idle', [
    ('Planned. Needs core: the crew-level state (Eng 2), then web (Eng 1).',
     'Planned: the service is built and the web does not draw it. Core now sends the crew-level state as an idle flag on the Map read and on the dashboard’s live row (orbyn-engineering aa4cb13a2; '
     'crates/orbyn-core/src/crew/tests/flow_map.rs a_crew_is_idle_only_when_it_ran_work_and_nothing_waits_and_nothing_works; crates/orbyn-core/src/crew/tests/dashboard.rs the_live_row_is_idle_only_after_work_that_has_finished_with_nothing_waiting). '
     'No web module reads it (git grep finds idle under web/src/features/crew/map and dashboard only in test fixtures and a comment), so the header word and the crew’s Idle chip stay Planned for Eng 1.', 1),
    ('CrewDashboard.live serves no Idle and rightNow.test.tsx asserts no “Idle” on the dashboard)',
     'rightNow.test.tsx asserts no “Idle” on the dashboard; the service sends no count of idle workers, only the crew-level idle flag, which no page draws)', 1),
    ('The crew-level word is Planned: core derives it once on the service (Eng 2), then the Map and the header draw it (Eng 1).',
     'The crew-level word is Planned: core derives it once on the service (built, see above), and the Map and the header do not draw it yet (Eng 1).', 1),
], 'The “needs core” status is corrected: core built the crew-level idle flag. The strip under the list now shows the Board’s empty line as the app says it today, without “and the sidebar” (orbyn-engineering #1904); '
   'the sidebar part is Planned until Eng 1 draws the count. Label unchanged (Planned). ' + _RE200, _line_pic200)

_edit200('needs-one-source-dashboard', [
    ('The earlier picture’s Idle tile is removed because Idle is not served.',
     'The earlier picture’s Idle tile is removed: Idle is not a count of workers, and no page draws it. The service now sends a crew-level idle flag on this row (orbyn-engineering aa4cb13a2; crates/orbyn-core/src/crew/tests/dashboard.rs '
     'the_live_row_is_idle_only_after_work_that_has_finished_with_nothing_waiting), which no web module reads (needs-one-source-idle).', 1),
], 'The sentence that Idle is not served is corrected: the crew-level flag is served and the page does not draw it. Label unchanged (Beta): the row, its counts and its words are as tested. ' + _RE200)

# ================================================================ Part B: the stale-caption sweep
# ---------------------------------------------------------------- lanes: a rule's lane and a locked lane are reported and drawn
_LOCK200 = ('The service reports it: the review controls read lists each required lane with its source (“Repository rule”) and whether it is locked, and a locked lane’s removal is refused '
            '(crates/orbyn-core/src/crew/review/controls.rs crew_review_controls and crew_remove_review_lane; crates/orbyn-core/src/crew/tests/review_controls.rs person_lane_removal_is_reasoned_never_locked_and_uses_pinned_rules), '
            'and the lane read carries the rule that asked for the lane (FlowLaneRule: by_rule, locked and the paths it names; crates/orbyn-core/src/crew/tests/flow.rs a_lane_read_serves_its_rule_and_the_change_it_read_alone). '
            'The web draws the controls read in the Required review lanes list of the task zoom: each lane reads “Required · Repository rule” or “Locked · Repository rule”, with Remove… only on an unlocked one '
            '(web/src/features/crew/flow/live/RemoveLane.tsx; RemoveLane.test.tsx “offers no removal to a remote viewer and never offers one for a locked lane”). '
            'Still Planned in the web: the “Added by a repository rule” note on the lane’s own row, the hover with the rule’s name and file path, and the rule’s paths (nothing under web/src reads by_rule or the lane read’s rule).')
_edit200('lane-rules', [
    ('“Added by a repository rule” and “Locked” are Planned: no source reports which rule added a lane, or that it is locked, yet.', _LOCK200, 1),
], 'The sentence “no source reports which rule added a lane, or that it is locked” is corrected: both are served and the Required lanes list draws “Locked” and “Repository rule”. Frame labels unchanged. ' + _RE200)
_edit200('lane-locked', [
    ('The rule behind a lane, and “locked”, are Planned: no source reports them yet.', _LOCK200, 1),
], 'The sentence “no source reports them yet” is corrected (see above). The “no Remove for a locked lane” part is built: the list offers no Remove… on a locked lane and the service refuses it. Frame labels unchanged. ' + _RE200)

# ---------------------------------------------------------------- lanes: drifted references replaced by names
_TST200 = 'crates/orbyn-core/src/crew/tests/review_controls.rs'
_REF200 = [
    ('crates/orbyn-core/src/crew/tests/review_controls.rs:33-106', _TST200 + ' same_engine_requires_the_person_once_then_asks_again_for_the_next_round', ['flow-offline', 'lane-same-engine']),
    ('crates/orbyn-core/src/crew/tests/review_controls.rs:232-244', _TST200 + ' on_and_off_ask_for_same_engine_security', ['lane-same-engine-full']),
    ('crates/orbyn-core/src/crew/tests/review_controls.rs:134-166', _TST200 + ' full_security_exception_uses_a_separate_lead_run_badge_and_high_risk', ['lane-same-engine-full']),
    ('crates/orbyn-core/src/crew/tests/review_controls.rs:143 and :169-229',
     _TST200 + ' full_security_exception_uses_a_separate_lead_run_badge_and_high_risk and late_same_engine_security_raises_queued_risk_without_replacing_merge_intent', ['lane-same-engine-full', 'tag-same-engine-security']),
    ('crates/orbyn-core/src/crew/flow/mod.rs:283-285 and :386-392', 'crates/orbyn-core/src/crew/flow/mod.rs (the lane’s same_engine and the task’s same_engine_security_high)', ['lane-same-engine-full']),
    ('crates/orbyn-core/src/crew/tests/review.rs:33-50 and review_controls.rs:134-146',
     'crates/orbyn-core/src/crew/tests/review.rs an_unconfirmed_finding_does_not_block and review_controls.rs full_security_exception_uses_a_separate_lead_run_badge_and_high_risk', ['flow-task']),
    ('crates/orbyn-core/src/crew/tests/review.rs:19-56', 'crates/orbyn-core/src/crew/tests/review.rs an_unconfirmed_finding_does_not_block', ['flow-task-loop']),
]
for _old, _new, _frames in _REF200:
    for _i in _frames:
        _edit200(_i, [(_old, _new, 1)], 'The line reference “' + _old.split('/')[-1] + '” has drifted in the app (the file changed), so it is replaced by the name of the test or function it pointed at. The claim is unchanged and still true. ' + _RE200)

_FZ200 = 'FlowZoom.tsx:57-90'
for _i in ['flow-artifacts', 'flow-narrow-panel', 'flow-narrow-window', 'needsyou-inbox', 'needsyou-batch', 'report-add-check', 'watch-asks']:
    _edit200(_i, [(_FZ200, 'FlowZoom.tsx (the Cancel and Re-run checks buttons)', 1)],
             'The line reference “FlowZoom.tsx:57-90” has drifted (the file changed), so it names the buttons instead. Re-run checks in the zoom still asks you to confirm first. ' + _RE200)

_edit200('flow-lanes-many', [
    ('the app is built to cut the list there and say so (crates/orbyn-core/src/crew/flow/mod.rs:36 and :286-289, the note at web/src/features/crew/flow/live/FlowZoom.tsx:91; no test of the limit).',
     'the service cuts the list there (crates/orbyn-core/src/crew/flow/mod.rs LANES_MAX; no service test cuts at 64) and the web says so in a note, “A list of this task was cut at its cap; the newest are shown.” '
     '(web/src/features/crew/flow/live/FlowZoom.tsx; flow.test.tsx “says the list was cut at the service’s cap when it is truncated” asserts the note for a truncated read, without counting 64).', 1),
], 'The “no test of the limit” sentence is narrowed: the web’s cap note has a test, the 64 itself has none. The line references are replaced by names (the files changed). ' + _RE200)

# ---------------------------------------------------------------- watch: Open the run opens the run the change started
_OPEN_OLD200 = '“Open the run” opens the crew’s newest run: a change row carries no run id (docs/parity.md M26).'
_OPEN_NEW200 = ('“Open the run” opens the run the change started: a started template’s change row keeps its run id since orbyn-engineering e2d229691 (migration 94), and the crew’s newest run is only the fallback for a row written before it '
                '(web/src/features/crew/autopilot/approvals/run.test.tsx “opens the run the change row names, not the crew’s newest run”; docs/parity.md M26).')
for _i in ['watch-failing-template', 'background-run-detail']:
    _edit200(_i, [(_OPEN_OLD200, _OPEN_NEW200, 1)],
             'The sentence “a change row carries no run id” is corrected: it keeps one for a started template (e2d229691, 29 Nov). Label unchanged (Beta). ' + _RE200)

# ---------------------------------------------------------------- backtest: the page reads the start view too
_BT_OLD200 = 'The app reads only the estimate and the report (backtest-estimate, backtest-report, backtest-stopped).'
_BT_NEW200 = ('The app reads the estimate and the report (backtest-estimate, backtest-report, backtest-stopped) and, on the Reviewer backtest page, the start view: the last run’s lanes, kinds and per-engine budgets, read only '
              '(entry-crew-backtest-page; web/src/features/crew/backtest/live/start-view.test.tsx).')
_APPLIED200 = any(_MARK200 in _s_[3] for _s_ in SECTIONS)
_BT_FRAMES200 = [] if _APPLIED200 else [s[1] for s in _PRE200 if _BT_OLD200 in s[3]]
assert _APPLIED200 or len(_BT_FRAMES200) == 13, _BT_FRAMES200
for _i in _BT_FRAMES200:
    _edit200(_i, [(_BT_OLD200, _BT_NEW200, 1)],
             'The sentence “the app reads only the estimate and the report” is corrected: the page also reads the start view (judged in pass 198 on the page frames). The other claims of this caption were read against the code and left as they are. ' + _RE200)

_EXPECT_NEW200 = {'needs-one-source-inbox', 'needs-one-source-merge-gate-waiting', 'needs-one-source-review-queue', 'needs-one-source-cleared', 'needs-one-source-board',
                  'needs-one-source-working-board', 'needs-one-source-idle', 'needs-one-source-dashboard'}
_ALL200 = set(_EDITS200)
assert _APPLIED200 or _EXPECT_NEW200 <= _ALL200


# ---------------------------------------------------------------- apply
def _apply200():
    for i in _ALL200:
        assert _MARK200 not in SECTIONS[_idx200(i)][3], i
    changed = 0
    pics = 0
    for i, (subs, notes, pfns) in _EDITS200.items():
        k = _idx200(i)
        g, kid, t, d, s = SECTIONS[k]
        for old, new, n in subs:
            d = _sub200(d, old, new, n)
        d = d + ' ' + _MARK200 + ' ' + ' '.join(notes)
        pic = s
        for pfn in pfns:
            before = pic
            pic = pfn(pic)
            assert pic != before, ('pass200: picture unchanged', i)
        if pfns:
            assert _balance200(pic) == _balance200(s), ('pass200: html.parser balance differs', i)
            pics += 1
        SECTIONS[k] = (g, kid, t, d, pic)
        changed += 1
    ids = [s[1] for s in SECTIONS]
    assert ids == _IDS200 and len(SECTIONS) == len(_PRE200), 'pass200: ids or count changed'
    by = {s[1]: s for s in SECTIONS}
    olds = dict((s[1], s) for s in _PRE200)
    for oid, old in olds.items():
        n = by[oid]
        if oid in _ALL200:
            assert n[3].count(_MARK200) == 1 and old[0] == n[0] and old[2] == n[2], ('pass200: mark, group or title', oid)
            added = ' '.join([x[1] for x in _EDITS200[oid][0]] + _EDITS200[oid][1])
            assert '—' not in added, ('pass200: em dash in the added caption text', oid)
            assert '<' not in added and '>' not in added, ('pass200: angle bracket in the added caption text', oid)
        else:
            assert n == old, ('pass200: another section changed', oid)
    print('crew pass 200: %d frames edited (%d pictures); %d screens, ids stable' % (changed, pics, len(SECTIONS)))


if _APPLIED200:
    print('crew pass 200: already applied, nothing to do')
else:
    _apply200()
