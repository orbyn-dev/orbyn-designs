"""Crew pass 185: the KC3 and KC6 frames whose web work merged, flipped to Beta (app origin/main 2d54657a7, git show only; tests read, not run).

App read at origin/main 2d54657a7 (PR #1485 web-kc3-board, #1492 web-kc3-dashboard, #1493 web-kc3-map, #1499 web-kc6-open-run, #1500 the map scenario fix):
  board      web/src/features/crew/board/{model.ts workingLine/waitingLine, BoardView.tsx} and kc3.test.tsx; web/mock/board.ts.
  dashboard  web/src/features/crew/dashboard/{Dashboard.tsx RightNow, model.ts waitingKindLabel/workingWhyLabel} and rightNow.test.tsx.
  map        web/src/features/crew/map/{model.ts workerState/whyLine/crewSummary, MapView.tsx} and kc3.test.tsx; web/mock/map.ts.
  run page   web/src/features/crew/autopilot/approvals/{RunPanel.tsx, backgroundModel.ts runDetailView, watchModel.ts watchChangeRow, WatchPanel.tsx,
             watchScreens.tsx} and run.test.tsx / watch.test.tsx; web/mock/background.ts.
  The web preview catalog (web/tools/pr-preview/catalog.mjs) maps exactly the frame ids flipped here: needs-one-source-board, needs-one-source-working-board,
  needs-one-source-dashboard, needs-one-source-working-not-idle, background-run-detail, watch-could-not-start-reasons, watch-failing-template.

What changes:
  needs-one-source-board            Beta; title loses (Planned); caption rewritten. Picture unchanged (asserted): the two cards with no service kind keep their Planned pills, as docs/match-kit.md says the frame draws more than the build.
  needs-one-source-working-board    Beta; title loses (Planned); caption rewritten. Picture unchanged (asserted).
  needs-one-source-dashboard        Beta; title loses Idle; the Right now row redrawn to the built row: Needs you 2 (Asked a question 1, A merge that waits 1) with the line "This repository only. The Inbox may list more.",
                                    Working 2 (Checks running 1, Retrying after a failed check 1) with "None of them waits for you"; the Idle tile and the two waits the field has no kind for are removed (no row without live); grid 3 -> 2 columns.
  needs-one-source-working-not-idle Beta; title loses (Planned); the picture redrawn to the crew-map-working scenario the test asserts: summary "4 workers · 3 working · 1 needs you" above the engines, Working rows for retry, checks and a plain
                                    live turn, a Needs you row with no why line; the Crew picker keeps only the crew name. Caption records the ruling that Working replaces Running and Verifying.
  background-run-detail             Beta; title loses (Planned); the Planned pill goes. Eight-row picture unchanged (asserted). Caption rewritten (running run draws a dash for Ended; a not-started run's Spent row reads the read's own counts).
  watch-could-not-start-reasons     Beta; title loses (Planned); the header Planned pill and the frame's "How to read this" box (not on the page: web/src/features/crew/autopilot/approvals/watchScreens.tsx draws the header and the table only) are removed; height 760 -> 660.
  watch-failing-template            Beta everywhere; the Planned pill on "Open the run" and the muted "The Needs you row stays raised until a check passes." line under the change row are removed (the page adds no words of its own; lead ruling).
  kc4-low-disk-floor-narrow         Beta -> Planned for the layout (no 640 px test; lead ruling this pass): title gains (Planned), caption re-judged; picture unchanged (asserted).
  needs-one-source-idle, -board-narrow-panel, -cleared   caption-only Pass 185 notes: the wide Board/Map now draw from the field; the Idle word, the 320 px panel layout and the cross-view clearing still are not built.
Executed by crew.py (exec in its namespace, LAST, after pass 183). Idempotent: a second exec finds the mark "Pass 185 note." and changes nothing.
Alone: python3 kit/fix_crew_pass_185.py
"""
import os as _os
import re as _re
from html.parser import HTMLParser as _HP185

if 'SECTIONS' not in globals():
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_SHA185 = '2d54657a7'
_MARK185 = 'Pass 185 note.'
_BOARD185, _WB185, _DASH185, _MAP185 = 'needs-one-source-board', 'needs-one-source-working-board', 'needs-one-source-dashboard', 'needs-one-source-working-not-idle'
_RUN185, _CNS185, _WFT185 = 'background-run-detail', 'watch-could-not-start-reasons', 'watch-failing-template'
_FLOOR185 = 'kc4-low-disk-floor-narrow'
_NOTE185 = ['needs-one-source-idle', 'needs-one-source-board-narrow-panel', 'needs-one-source-cleared']
_BETA185 = [_BOARD185, _WB185, _DASH185, _MAP185, _RUN185, _CNS185, _WFT185]
_ALL185 = _BETA185 + [_FLOOR185] + _NOTE185
_PRE185 = list(SECTIONS)
_IDS185 = [s[1] for s in _PRE185]


class _Bal185(_HP185):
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


def _sub185(s, old, new, count=1):
    n = s.count(old)
    assert n == count, ('pass185: replace count', n, count, old[:120])
    return s.replace(old, new)


def _idx185(i):
    hits = [k for k, s in enumerate(SECTIONS) if s[1] == i]
    assert len(hits) == 1, ('pass185: frame not found once', i, len(hits))
    return hits[0]


def _check_caption185(i, c):
    assert '<' not in c and '>' not in c, ('pass185: raw angle bracket in the caption', i)
    assert '—' not in c, ('pass185: em dash in the caption', i)
    assert c.count(_MARK185) == 1, ('pass185: the mark', i)


# ------------------------------------------------------------------ shared caption tails
_APP185 = ('App read at origin/main ' + _SHA185 + ' (git show only, the app checkout never moved; tests read, not run). ')
_SRC_KC3 = 'Source: plan row KC3 (parity row M23). Sample data: tasks, engines, counts and times are examples.'
_SRC_KC6 = 'Source: plan row KC6 (parity row M26). Sample data: crew names, times, turns and sizes are examples.'

# ------------------------------------------------------------------ captions: KC3
_BOARD_D = (
    'Beta: built in the web and the service, and tested (read at origin/main ' + _SHA185 + '). '
    'The Taskboard’s Needs you column lists every task that waits for the person, and nothing else, because the service builds the column from the one needs-you field and not from the task’s run state '
    '(crates/orbyn-core/src/crew/flow/board.rs; tests in crates/orbyn-core/src/crew/tests/flow_board.rs: the_needs_you_column_is_the_one_field_and_a_live_card_is_working, a_dismissed_could_not_start_card_keeps_its_place_without_a_sentence, '
    'a_cancelled_task_whose_worker_could_not_be_stopped_is_a_needs_you_card_until_a_stop_holds, the_board_names_every_wait_of_its_crew_past_the_inboxs_two_hundred). '
    'A card carries needs_you (the kind), reason (the field’s one redacted line, at most 160 characters) and working. '
    'The page’s sentence per kind is waitingLine in web/src/features/crew/board/model.ts, tested in web/src/features/crew/board/kc3.test.tsx: a task that needs an answer ends with the amber sentence “Asked you a question · ” and the question itself, '
    'inside the one amber line and not on a line of its own (test “draws the sentence each needs-you kind gives, with the question in its line”); a merge that waits reads “The merge waits for you” (same test); '
    'a manual check draws the card’s reason, and the core’s own sentence for that kind is “A check only a person can make is waiting.” (test “falls back to the card’s reason for a kind it does not know and for no kind”). '
    'A merge that waits is a task that passed: it sits in Needs you and not in Passed (kind merge_waiting, first test above). '
    'Two cards here carry a Planned pill because the field has no such kind: a command that needs approval, and a merged change whose review waits (that wait belongs to the Review queue); the page draws no such card, so the frame draws more than the build for those two, as docs/match-kit.md says. '
    'The field’s kinds are task_needs_person, could_not_start, manual_check, merge_waiting, background_review, watch_failing, watch_could_not_run, tripwire_stop, worker_stopped_twice and could_not_stop. '
    'One built kind is not drawn, to keep the four-card layout: manual_check, which would be a fifth card. The counts here, and the sidebar’s 4, are sample data. '
    'The Running and Verifying cards wait for nothing, so they are not amber. Opening a card or a row goes to the place that already answers it, and no frame adds an Answer screen. '
    + _MARK185 + ' ' + _APP185 + 'Pass 182 rewrote the words from the service; this pass flips the label. ' + _SRC_KC3)

_WB_D = (
    'Beta: built in the web and the service, and tested (read at origin/main ' + _SHA185 + '). '
    'Two tasks are in progress, a retry in Running and checks in Verifying, and neither waits for the person. Their cards are not amber; each says Working and why in one line, with no number: '
    '“Working · retrying after a failed check” and “Working · checks running” (workingLine in web/src/features/crew/board/model.ts; web/src/features/crew/board/kc3.test.tsx “draws the retry and verifying lines the working frame carries” '
    'and “draws every Working line on its card, and none on a card whose worker owns nothing”, which also tests a plain live turn reading just “Working” and a passed task whose fix reads “Working · fixing a review finding”). '
    'Working comes from one function (crates/orbyn-core/src/crew/working.rs, test a_worker_is_working_only_while_it_owns_live_work) that answers one of four reasons: running, verifying, retry or fix; it sends the reason only, so no round and no count of checks. '
    'Needs you is empty and says so: “Nothing waits for you. The Inbox, the Review queue and the sidebar say the same.” (kc3.test.tsx “says nothing waits for you in an open Needs you column with no card” and “does not say nothing waits for you when a card waits for you”). '
    'That is the same 0 as the Inbox, the Review queue and the sidebar (no count), because all of them read the one field and a worker that owns live work is neither waiting nor idle. '
    'In the service the Running and Verifying columns are the task’s run state and a card’s working is separate (crates/orbyn-core/src/crew/tests/flow_board.rs: the_needs_you_column_is_the_one_field_and_a_live_card_is_working asserts working = running on a live card with no needs_you). '
    'The Running and Verifying columns and their spinners are built in the web (web/src/features/crew/board/model.ts COLUMNS). '
    + _MARK185 + ' ' + _APP185 + 'Pass 182 rewrote the words from the service; this pass flips the label. ' + _SRC_KC3)

_DASH_D = (
    'Beta: built in the web and the service, and tested (read at origin/main ' + _SHA185 + '). '
    'Above the four history tiles, a “Right now” row that is not a figure over the window: Needs you and Working. '
    'The service sends it as CrewDashboard.live: needs_you (a count per kind, only kinds with an item, narrowed to this repository), working (a count per reason, their sum is the Working count) and truncated '
    '(the read cuts older workers at its bound, so a count is never drawn as complete when it is true) (crates/orbyn-core/src/crew/tests/dashboard.rs: the_live_row_reads_the_one_needs_you_field_and_the_one_working_function, '
    'the_live_row_counts_only_this_projects_workers_and_waits, a_fix_in_flight_reads_working_in_the_live_row; crates/orbynd/src/routes/crew_dashboard_tests.rs reads live over HTTP). '
    'The tiles are a live count of now on this device and ignore the 30, 60 and 90 day range: the row says “Live count. Ignores the 30, 60 and 90 day range.” '
    '(web/src/features/crew/dashboard/Dashboard.tsx RightNow; web/src/features/crew/dashboard/rightNow.test.tsx “draws the two live tiles with their words, rows and samples” asserts the heading, that line, both values, both subs, every row and both lines under the tiles; '
    '“keeps the row, unchanged, when the window changes from 60 to 30 days”). '
    'Needs you is the field the Board and the Inbox read, not necessarily the same count: a background run’s item has no card on the board, and another repository’s items are not here, so the line under the tile says “This repository only. The Inbox may list more.” (same test). '
    'Working reads the one working function: the rows are the reasons, in the page’s words “Checks running” (verifying) and “Retrying after a failed check” (retry); a plain live turn reads “Running” and a fix of a review finding reads “Fixing a review finding” (workingWhyLabel in web/src/features/crew/dashboard/model.ts; '
    '“keeps an unknown kind and an unknown working reason as their raw words”). The line under the tile says “None of them waits for you”. '
    'The zero state has its own lines: “Nothing waits for you.” and “Nothing is running.” (“draws zeroes with no rows and its own lines when nothing waits and no worker works”), and a truncated live read adds “. Showing the newest workers only.” to the Working line and never to Needs you '
    '(“says the working list is cut when the live read is truncated, and not for waits”). '
    'There is no Idle tile: Idle is not served (the store keeps no crew member that holds no task) and the page draws no such tile (the first test asserts no “Idle” word on the page; “draws no row and no error when an older service sends no live block” covers an older service with no live block). '
    'The earlier picture’s Idle tile and its “A command to approve” and “A review that waits” rows are removed, because the field has no such kind and the page draws no row without a live count. '
    + _MARK185 + ' ' + _APP185 + 'Pass 182 rewrote the words from the service; this pass draws the built row. ' + _SRC_KC3)

_MAP_D = (
    'Beta: built in the web and the service, and tested (read at origin/main ' + _SHA185 + '). '
    'The ruling is made and built: a worker that owns live work reads Working, and Working replaces its task’s Running or Verifying words (workerState in web/src/features/crew/map/model.ts; web/src/features/crew/map/MapView.tsx draws it on a tree card and on a list row). '
    'Under the task one muted line says why, with no round and no count: “Checks running” (verifying), “Retrying after a failed check” (retry) and, on a task that passed whose fix of a review finding runs, “Fixing a review finding” (fix); a plain live turn has no why line (whyLine; '
    'web/src/features/crew/map/kc3.test.tsx “says Working with its why under the task, and counts workers, those working and those that need you” asserts this scenario: the retry row reads Working and “Retrying after a failed check” and no Running, the checks row reads Working and “Checks running” and no Verifying, '
    'the plain live turn reads Working with no why line, and the waiting worker keeps Needs you with no why line. '
    'The summary above the engines counts workers, those working and those that need you: “4 workers · 3 working · 1 needs you” (crewSummary; the same test asserts that line; “keeps Running and Verifying when the service sends no working field” asserts “3 workers · 0 working · 0 need you” for an older service that sends no working field; '
    '“uses the singular for one worker” asserts “1 worker · 0 working · 0 need you”; “draws no summary for a crew with no worker”). There is no idle count: the service serves none. '
    'Working comes from one function (crates/orbyn-core/src/crew/working.rs, test a_worker_is_working_only_while_it_owns_live_work) that answers one of those four reasons and sends the reason only. '
    'Quiet or May be stuck is the separate silence word (crates/orbyn-core/src/crew/flow/map.rs, unit test quiet_is_not_working); none of these rows is Quiet. '
    'The picture draws the Map’s nested list, the form the page uses below 640 px and past eight workers; the tests run without layout, so they draw the wide tree, whose cards carry the same words. '
    + _MARK185 + ' ' + _APP185 + 'The open question of pass 182 is answered by this ruling: the row does not keep Running or Verifying. ' + _SRC_KC3)

# ------------------------------------------------------------------ captions: KC6
_RUN_D = (
    'Beta: built in the web and the service, and tested (read at origin/main ' + _SHA185 + '). '
    'The page is reached from “Open the run” on a watch’s banner (web/src/features/crew/autopilot/approvals/watch.test.tsx “offers Open the run for a watch that started a template run, once the read holds that run”) and draws one read: '
    'GET /api/crew/background/runs/{run_id} answers exactly { run, crew_id, name, template } (service: crates/orbynd/src/routes/crew_background_tests.rs at origin/main 68db9759a: a_run_read_returns_its_own_run_and_crew_over_http, the_run_read_is_hidden_with_the_crew_flag_off, a_not_started_run_reads_its_reason_code_over_http). '
    'The web draws exactly eight rows and nothing else: Crew (the crew’s name), Template, Ran at (started_at), Ended (ended_at), State (the Recent runs chip’s words, here “Stopped · Budget”), Spent (“40 of 40 turns · 31 of 60 min”), Review waiting (Yes or No) and Crew id (crew_id, mono), '
    'with the run’s state chip in the header and one way back, “Recent runs” (web/src/features/crew/autopilot/approvals/RunPanel.tsx and backgroundModel.ts runDetailView; web/src/features/crew/autopilot/approvals/run.test.tsx “draws the eight rows of its one read, with no log, tail, cost or action” asserts the eight label-and-value pairs, the chip, the mono crew id, no log, no table, no cost and one button; '
    '“opens the run a change started and Recent runs goes back to the list”; “draws nothing of a run the read does not have, and the list stays”). '
    'A run still going has no end, so Ended draws the app’s own mark for an absent value, a dash, never a sentence; the frame draws the stopped case, and a running-run frame is a later frame, not this pass. '
    'A run that never started reads as state stopped with reason_code disk_low and its review_reason holding the guard’s sentence; the page draws State from the same chip (“Not started · Disk”) and its Spent row reads the read’s own “0 of N turns · 0 of M min”, so the page stays honest to the read. '
    'Pass 181 relabels the first row from Watch to Crew and the last from Crew to Crew id: the read carries the crew’s name and does not say the crew is a watch. The run’s id, updated_at and review_reason are in the read and are not drawn. '
    '“Open the run” opens the crew’s newest run: a change row carries no run id (docs/parity.md M26). '
    + _MARK185 + ' ' + _APP185 + _SRC_KC6)

_CNS_D = (
    'Beta: built in the web and the service, and tested (read at origin/main ' + _SHA185 + '). '
    'A change row of a refused template start carries reason (the fixed sentence) and reason_code, both absent when nothing was refused, so a row for a start that worked, a plain needs_you change or any other change has neither (migration 87; an old row keeps NULL). '
    'The service tests, in crates/orbyn-core/src/crew/tests/background_watch.rs: every_refusal_code_has_a_fixed_sentence_that_names_no_path_crew_or_command, a_refused_start_for_low_disk_records_the_code_and_sentence, a_refused_start_with_no_engine_records_the_code_and_sentence, '
    'a_refused_start_in_an_untrusted_folder_records_the_code_and_sentence, a_template_watch_starts_one_run_and_nothing_while_nothing_changes (the run_in_progress case), a_refused_start_that_settings_do_not_allow_records_not_allowed, a_refused_start_when_the_project_is_gone_records_crew_gone, '
    'a_refused_start_for_any_other_reason_records_the_catch_all_code; crates/orbyn-core/src/store/crew_formats_tests.rs: migration_87_adds_a_refusal_code_to_watch_changes. '
    'The web draws “Could not start &lt;template&gt;: &lt;sentence&gt;” in the What it did cell and adds none of its own words (web/src/features/crew/autopilot/approvals/watchModel.ts watchChangeRow; web/src/features/crew/autopilot/approvals/run.test.tsx '
    '“draws each of the seven codes as core’s own sentence, in the service’s order” asserts the seven rows exactly as core words them, and “keeps Raised in Needs you. for a change that kept no refusal” asserts the fallback for a row that kept no refusal). '
    'This frame is the same change table over the seven sentences, drawn by the web as its own Preview screen (web/src/features/crew/autopilot/approvals/watchScreens.tsx WATCH_SCREENS; watchNames.ts). '
    'Seven sentences, exactly as refusal_sentence words them, in the service’s order: disk_low, no_engine, folder_untrusted, run_in_progress, not_allowed, crew_gone and refused, the catch-all. '
    'disk_low is generic on purpose: a change row stores only the code, so that row has no free-space or floor figure (“Not started: not enough free space. Free space and try again.”). '
    'The behaviour behind them is true and owned by the service, and the page draws no line about it: the Needs you row is raised and stays raised until a check passes (assert_refused_start in the tests above). '
    'The earlier “How to read this” box is removed with the header’s Planned pill: the page draws the header and this table only. '
    'The figures stay where the service keeps them: the lead’s tool answer and a not-started run’s review_reason (background-run-detail). '
    + _MARK185 + ' ' + _APP185 + _SRC_KC6)

_WFT_D = (
    'Beta: built in the web and the service, and tested (read at origin/main ' + _SHA185 + '). '
    'This is a watch that turned failing and started the crew template. The banner says “Failing: started Fix failing CI” and offers one action, “Open the run” (web/src/features/crew/autopilot/approvals/WatchPanel.tsx draws the banner action; web/src/features/crew/autopilot/approvals/watch.test.tsx ' 
    '“offers Open the run for a watch that started a template run, once the read holds that run”; the page it opens is background-run-detail). '
    'The change table’s Fri 6 Nov row reads “Could not start Fix failing CI: No engine is set up for this template. Choose one in Settings.” in core’s own words, with no line of the page’s own under it (web/src/features/crew/autopilot/approvals/run.test.tsx '
    '“draws each of the seven codes as core’s own sentence, in the service’s order”; “keeps Raised in Needs you. for a change that kept no refusal”; watchModel.ts watchChangeRow). '
    + _MARK185 + ' The earlier muted line “The Needs you row stays raised until a check passes.” is removed from the picture: the page adds none of its own words beyond core’s fixed sentence. The behaviour is still true and owned by the service: the Needs you row is raised and a check that passes resolves it '
    '(assert_refused_start in the service tests below); it is just not drawn on this page. '
    'The rest of the page is as before, and its service tests are in crates/orbyn-core/src/crew/tests/background_watch.rs: a failing baseline raises nothing and only pass and fail changes are rows (the_state_machine_raises_nothing_on_a_baseline_and_only_pass_fail_changes_are_rows), '
    'one Needs you row per change that a pass resolves (a_failing_watch_raises_one_needs_you_row_and_a_pass_again_resolves_it), three checks in a row that could not run raise one row (three_checks_that_could_not_run_raise_one_row_and_a_check_that_runs_resolves_it), '
    'the 5 minute cut-off (a_command_that_runs_too_long_is_stopped_and_is_could_not_run_timed_out), the redacted tail of 20 lines or 2 KiB (the_kept_tail_is_the_last_twenty_lines_and_two_kib_and_never_splits_a_character, the_runner_runs_in_the_checkout_and_keeps_a_redacted_tail), '
    'one start of the template per change (a_template_watch_starts_one_run_and_nothing_while_nothing_changes), and the watch read, history and turn-off (the_watch_reads_page_the_history_and_refuse_a_crew_that_is_not_a_watch, turning_a_watch_off_writes_one_turned_off_row_and_hides_its_row). '
    'In tests/background.rs: a_watch_command_and_schedule_are_checked_strictly (command 1 to 500 characters, every N hours 1 to 720) and a_project_holds_ten_watches_and_an_update_into_one_counts_too. '
    '“No network” is the app’s own help text; no test I read asserts it, and no test asserts a command’s ecosystem spelling. '
    '“Open the run” opens the crew’s newest run: a change row carries no run id (docs/parity.md M26). '
    + _APP185 + _SRC_KC6)

# ------------------------------------------------------------------ the six caption-only / title-only changes
_FLOOR_START_OLD = 'Beta: built in the web and the service, and tested (read at origin/main 7bf761bcb). '
_FLOOR_START_NEW = ('Planned for the layout; the words, the refusal and the saving are built in the web and the service, and tested (read at app origin/main ' + _SHA185 + '; the row and its stylesheet are unchanged since 7bf761bcb). ')
_FLOOR_NARROW_OLD = ('This frame: a window 640 px wide with the refused value 0. The control stays below the text and starts at the left edge: crewDiskFloor.css sets justify-content: flex-start on the control at 640 px and below. '
                     'No test measures that arrangement (the web tests run without layout), so the narrow layout is drawn from the stylesheet and is not asserted; the words, the refusal and the saving are the ones the other floor frames cover. ')
_FLOOR_NARROW_NEW = ('This frame: a window 640 px wide with the refused value 0. The control stays below the text and starts at the left edge: crewDiskFloor.css sets justify-content: flex-start on the control at 640 px and below. '
                     'No test measures that arrangement (the web tests run without layout), so the layout stays Planned (standing decision: a narrow layout with no width test is Planned); the words, the refusal and the saving are the ones the other floor frames cover. ')
_FLOOR_MARK_OLD = 'Pass 183 note. App read at origin/main 7bf761bcb (git show only, the app checkout never moved; tests read, not run). '
_FLOOR_MARK_NEW = 'Pass 185 note. Re-judged from Beta to Planned for the layout, per the standing narrow-layout decision (no 640 px test). App read at app origin/main ' + _SHA185 + ' (git show only, the app checkout never moved; tests read, not run). '

_IDLE_WEB_OLD = ('The service half that is built: the worker’s Working word and the empty Needs you field (tests named in needs-one-source-working-not-idle and needs-one-source-board); the web draws neither. '
                 'Source: plan row KC3 (parity row M23). Sample data.')
_IDLE_WEB_NEW = 'The service half that is built: the worker’s Working word and the empty Needs you field (tests named in needs-one-source-working-not-idle and needs-one-source-board); the web now draws the wide Map’s summary and its worker words, but no Idle word.'
_IDLE_NOTE = (' ' + _MARK185 + ' The wide Map now draws the words this frame is about: a worker that owns live work reads Working, and the summary reads “3 workers · 0 working · 0 need you” when nothing works and nothing waits '
              '(web/src/features/crew/map/kc3.test.tsx: “keeps Running and Verifying when the service sends no working field” asserts that line, and “uses the singular for one worker” asserts “1 worker · 0 working · 0 need you”). '
              'The Idle word stays Planned: the service has no Idle for a worker and the page draws no such word (the same tests assert no “Idle” on the page), so the frame stays Planned. ' + _APP185)

_NARROW_NOTE = (' ' + _MARK185 + ' Corrects the sentence above: the wide Board now draws its Needs you column and its Working line from the one field (needs-one-source-board, needs-one-source-working-board; web/src/features/crew/board/kc3.test.tsx), '
                'but no test measures the 320 px panel arrangement, so this frame stays Planned for the layout. ' + _APP185)

_CLEARED_NOTE = (' ' + _MARK185 + ' Corrects the sentence above: the wide Board now draws its Needs you column and its Working line from the one field (needs-one-source-board, needs-one-source-working-board; web/src/features/crew/board/kc3.test.tsx), '
                 'so a board card leaves the column when the field stops naming it. The Inbox still keeps its own routes and its browser-stored dismissals, so the cross-view clearing this frame draws is not built and the frame stays Planned. ' + _APP185)

# ------------------------------------------------------------------ stage edits
# dashboard: the Right now row as the built page draws it
_D_H5_OLD = '<h5 class="t10h5">Right now<span class="cwpv" title="Planned: the service sends CrewDashboard.live, the web does not draw this row yet" style="margin-left:0;flex:none;white-space:nowrap">Planned</span>'
_D_H5_NEW = '<h5 class="t10h5">Right now'
_D_GRID_OLD = '<div class="t10g" style="grid-template-columns:repeat(3,minmax(0,1fr))">'
_D_GRID_NEW = '<div class="t10g" style="grid-template-columns:repeat(2,minmax(0,1fr))">'
_D_NEEDS_OLD = ('<span class="t10l">Needs you</span><span class="t10b">4</span><span class="t10s">waiting for you now</span><div class="t10e">'
                '<span><i>Asked a question</i><b>1</b></span>'
                '<span><i>A command to approve <span class="cwpv" title="Planned: the needs-you field has no kind for a held command, so no service read names this card" style="display:inline-flex;margin-left:8px;flex:none;white-space:nowrap">Planned</span></i><b>1</b></span>'
                '<span><i>A merge that waits</i><b>1</b></span>'
                '<span><i>A review that waits <span class="cwpv" title="Planned: a review that waits is not a kind of the needs-you field; the Review queue owns it (waiting_elsewhere never counts it)" style="display:inline-flex;margin-left:8px;flex:none;white-space:nowrap">Planned</span></i><b>1</b></span>'
                '</div><span class="t10f">The sidebar’s count. 3 in the Inbox, 1 in the Review queue</span>')
_D_NEEDS_NEW = ('<span class="t10l">Needs you</span><span class="t10b">2</span><span class="t10s">waiting for you now</span><div class="t10e">'
                '<span><i>Asked a question</i><b>1</b></span>'
                '<span><i>A merge that waits</i><b>1</b></span>'
                '</div><span class="t10f">This repository only. The Inbox may list more.</span>')
_D_WORK_OLD = '<span class="t10l">Working</span><span class="t10b">2<small>workers</small></span><span class="t10s">own live work</span>'
_D_WORK_NEW = '<span class="t10l">Working</span><span class="t10b">2</span><span class="t10s">workers own live work</span>'
_D_IDLE_OLD = ('<div class="t10c"><span class="t10l">Idle <span class="cwpv" title="Planned: the service serves no Idle (the store keeps no crew member that holds no task)" style="margin-left:0;flex:none;white-space:nowrap">Planned</span></span>'
               '<span class="t10b">1<small>worker</small></span><span class="t10s">hold no task</span><div class="t10e"><span><i>opencode</i><b>joined, no task</b></span></div><span class="t10f">Nothing is running or waiting for it</span></div>')

# the Map: the crew-map-working scenario the test asserts
_M_HEAD_OLD = ('<div style="display:flex;align-items:center;gap:8px;color:var(--t3);font-size:12px"><span>Crew</span>'
               '<span style="display:inline-flex;align-items:center;height:26px;padding:0 10px;min-width:0;border-radius:8px;background:var(--raise);color:var(--t1);font-size:12px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">Login redirect crew · 4 workers · 4 working · 0 need you</span>'
               '<span class="cwpv" style="margin-left:0;flex:none;white-space:nowrap">Planned</span></div>')
_M_HEAD_NEW = ('<div style="display:flex;flex-direction:column;gap:6px;min-width:0"><div style="display:flex;align-items:center;gap:8px;color:var(--t3);font-size:12px"><span>Crew</span>'
               '<span style="display:inline-flex;align-items:center;height:26px;padding:0 10px;min-width:0;border-radius:8px;background:var(--raise);color:var(--t1);font-size:12px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">Login redirect crew</span></div>'
               '<p style="margin:0;color:var(--t3);font-size:12px">4 workers · 3 working · 1 needs you</p>'
               '<div style="display:flex;flex-wrap:wrap;gap:4px 14px;color:var(--t3);font-size:12px"><span>claude · Ready</span><span>codex · Ready</span><span>opencode · Ready</span></div></div>')
_M_ROW4_OLD = ('<b style="font-weight:500;color:var(--t1)">claude</b><span style="color:var(--t3);font-size:12px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">Haiku 5.5 · Low</span></span>'
               '<span class="st info"><i class="spin" aria-label="Working"></i>Working</span>'
               '<span style="flex-basis:100%;color:var(--t1);font-size:12.5px;line-height:1.35;overflow-wrap:anywhere">Map every use of next in the app</span>'
               '<span style="flex-basis:100%;display:flex;flex-wrap:wrap;gap:2px 12px;color:var(--t3);font-size:11.5px"><span>updated now</span></span>')
_M_ROW4_NEW = ('<b style="font-weight:500;color:var(--t1)">opencode</b><span style="color:var(--t3);font-size:12px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">DeepSeek V4 · Medium</span></span>'
               '<span class="st info"><i class="spin" aria-label="Working"></i>Working</span>'
               '<span style="flex-basis:100%;color:var(--t1);font-size:12.5px;line-height:1.35;overflow-wrap:anywhere">Which target wins when both next and returnTo are set?</span>'
               '<span style="flex-basis:100%;display:flex;flex-wrap:wrap;gap:2px 12px;color:var(--t3);font-size:11.5px"><span>updated 2m ago</span></span>')
_M_ROW5_OLD = ('<b style="font-weight:500;color:var(--t1)">codex</b><span style="color:var(--t3);font-size:12px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">GPT-5.5 · Low</span></span>'
               '<span class="st info"><i class="spin" aria-label="Working"></i>Working</span>'
               '<span style="flex-basis:100%;color:var(--t1);font-size:12.5px;line-height:1.35;overflow-wrap:anywhere">Redirect screen copy</span>'
               '<span style="flex-basis:100%;display:flex;flex-wrap:wrap;gap:2px 12px;color:var(--t3);font-size:11.5px"><span>Passed 14:20 · fixing a review finding</span><span>updated 2m ago</span></span>')
_M_ROW5_NEW = ('<b style="font-weight:500;color:var(--t1)">claude</b><span style="color:var(--t3);font-size:12px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">Sonnet 5.5 · Medium</span></span>'
               '<span class="st warn"><i class="sd"></i>Needs you</span>'
               '<span style="flex-basis:100%;color:var(--t1);font-size:12.5px;line-height:1.35;overflow-wrap:anywhere">Which tone should the guide take?</span>'
               '<span style="flex-basis:100%;display:flex;flex-wrap:wrap;gap:2px 12px;color:var(--t3);font-size:11.5px"><span>updated 2m ago</span></span>')

# the run page: the Planned pill goes
_RUN_PILL_OLD = '<span class="cwpv" style="height:16px;margin-left:6px;vertical-align:middle" title="Planned: the service read is built; the web draws no run page yet">Planned</span>'

# the seven sentences: header pill and the annotation box gone
_CNS_PILL_OLD = '<span class="cwpv" style="height:16px;margin-left:6px;vertical-align:middle" title="Planned: the service keeps this sentence (migration 87) but the web draws “Raised in Needs you.” for it today">Planned</span>'
_CNS_HOWTO_OLD = ('<div class="fbx"><h6>How to read this</h6><p>Seven refusals are drawn one under another so the sentences can be compared. A real watch lists only the ones it has met, each after a Passing again. '
                  'In every case the Needs you row stays raised until a check passes. Only the last sentence sends the person to the run list.</p></div>')
_CNS_H_OLD = '<div class="app uni has-side collapsed" style="height:760px">'
_CNS_H_NEW = '<div class="app uni has-side collapsed" style="height:660px">'

# the failing template: the button pill and the muted line under the change row go
_WFT_PILL_OLD = '<span class="cwpv" style="height:16px;margin-left:6px;vertical-align:middle" title="Planned: the service route exists (GET /api/crew/background/runs/{run_id}); the web draws no Open the run button and no run page yet">Planned</span>'
_WFT_LINE_OLD = ('<span class="cwpv" style="height:16px;margin-left:6px;vertical-align:middle" title="Planned: the service keeps this sentence (migration 87) but the web draws “Raised in Needs you.” for it today">Planned</span>'
                 '<small style="display:block;color:var(--t3);margin-top:2px;white-space:normal;overflow:visible;text-overflow:clip">The Needs you row stays raised until a check passes.</small>')

# ------------------------------------------------------------------ apply
_k185 = {i: _idx185(i) for i in _ALL185}
if _MARK185 in SECTIONS[_k185[_BOARD185]][3]:
    assert all(_MARK185 in SECTIONS[_k185[i]][3] for i in _ALL185), ('pass185: the mark is on some frames only',)
    print('crew pass 185: already applied, nothing to do')
else:
    _old185 = {i: SECTIONS[_k185[i]] for i in _ALL185}
    for _i in _BETA185:
        assert 'Planned' in _old185[_i][2] or 'Beta' in _old185[_i][3] or _old185[_i][3].startswith('Beta'), ('pass185: not a Planned frame', _i)

    def _put185(i, title=None, desc=None, stage=None):
        g, k, t, d, s = _old185[i]
        SECTIONS[_k185[i]] = (g, k, t if title is None else title, d if desc is None else desc, s if stage is None else stage)
        _check_caption185(i, SECTIONS[_k185[i]][3])

    # ---- KC3 Board: pictures unchanged, label flipped
    _put185(_BOARD185, 'Taskboard: what waits for you, from one field', _BOARD_D)
    _put185(_WB185, 'Taskboard: working, and nothing waits for you', _WB_D)
    assert SECTIONS[_k185[_BOARD185]][4] == _old185[_BOARD185][4] and SECTIONS[_k185[_WB185]][4] == _old185[_WB185][4], 'pass185: a Board picture changed'

    # ---- KC3 dashboard: the built Right now row
    _s = _old185[_DASH185][4]
    _s = _sub185(_s, _D_H5_OLD, _D_H5_NEW)
    _s = _sub185(_s, _D_GRID_OLD, _D_GRID_NEW)
    _s = _sub185(_s, _D_NEEDS_OLD, _D_NEEDS_NEW)
    _s = _sub185(_s, _D_WORK_OLD, _D_WORK_NEW)
    _s = _sub185(_s, _D_IDLE_OLD, '')
    _put185(_DASH185, 'Dashboard: Needs you and Working right now', _DASH_D, _s)

    # ---- KC3 Map: the crew-map-working words and summary
    _s = _old185[_MAP185][4]
    _s = _sub185(_s, _M_HEAD_OLD, _M_HEAD_NEW)
    _s = _sub185(_s, _M_ROW4_OLD, _M_ROW4_NEW)
    _s = _sub185(_s, _M_ROW5_OLD, _M_ROW5_NEW)
    _put185(_MAP185, 'Crew map: a worker that owns live work reads Working', _MAP_D, _s)

    # ---- KC6 run page
    _s = _old185[_RUN185][4]
    _s = _sub185(_s, _RUN_PILL_OLD, '')
    _put185(_RUN185, 'A background run’s own page', _RUN_D, _s)

    # ---- KC6 the seven sentences
    _s = _old185[_CNS185][4]
    _s = _sub185(_s, _CNS_PILL_OLD, '')
    _s = _sub185(_s, _CNS_HOWTO_OLD, '')
    _s = _sub185(_s, _CNS_H_OLD, _CNS_H_NEW)
    _put185(_CNS185, 'A watch’s refused starts: the seven sentences', _CNS_D, _s)

    # ---- KC6 the failing template
    _s = _old185[_WFT185][4]
    _s = _sub185(_s, _WFT_PILL_OLD, '')
    _s = _sub185(_s, _WFT_LINE_OLD, '')
    _put185(_WFT185, None, _WFT_D, _s)

    # ---- KC4 floor narrow: Planned for the layout
    _d = _old185[_FLOOR185][3]
    _d = _sub185(_d, _FLOOR_START_OLD, _FLOOR_START_NEW)
    _d = _sub185(_d, _FLOOR_NARROW_OLD, _FLOOR_NARROW_NEW)
    _d = _sub185(_d, _FLOOR_MARK_OLD, _FLOOR_MARK_NEW)
    _put185(_FLOOR185, 'Settings › Crew: the floor in a narrow window (640 px) (Planned)', _d)
    assert SECTIONS[_k185[_FLOOR185]][4] == _old185[_FLOOR185][4], 'pass185: the floor picture changed'

    # ---- caption-only notes
    _d = _old185['needs-one-source-idle'][3]
    _d = _sub185(_d, _IDLE_WEB_OLD, _IDLE_WEB_NEW) if _IDLE_WEB_OLD in _d else _d
    _put185('needs-one-source-idle', None, _d + _IDLE_NOTE)
    _put185('needs-one-source-board-narrow-panel', None, _old185['needs-one-source-board-narrow-panel'][3] + _NARROW_NOTE)
    _put185('needs-one-source-cleared', None, _old185['needs-one-source-cleared'][3] + _CLEARED_NOTE)
    for _id in _NOTE185:
        assert SECTIONS[_k185[_id]][4] == _old185[_id][4], ('pass185: a caption-only frame’s stage changed', _id)

    # ---- guards: ids stable, nothing removed, only the eleven frames differ, captions and stages checked
    assert len(SECTIONS) == len(_PRE185)
    assert [s[1] for s in SECTIONS] == _IDS185, 'pass185: ids, count or order changed'
    for _a, _b in zip(_PRE185, SECTIONS):
        if _a[1] in _ALL185:
            assert _a[0] == _b[0], ('pass185: group changed', _a[1])
        else:
            assert _a == _b, ('pass185: another section changed', _a[1])
    for _id in _BETA185:
        assert '(Planned)' not in SECTIONS[_k185[_id]][2], ('pass185: a Beta title says Planned', _id)
        assert SECTIONS[_k185[_id]][3].startswith('Beta: built in the web and the service'), ('pass185: a Beta caption must open with Beta', _id)
    assert SECTIONS[_k185[_FLOOR185]][2].endswith(' (Planned)'), 'pass185: the floor narrow title'
    assert SECTIONS[_k185[_FLOOR185]][3].startswith('Planned for the layout;'), 'pass185: the floor narrow caption'
    for _id in _NOTE185:
        assert SECTIONS[_k185[_id]][2] == _old185[_id][2], ('pass185: a caption-only title changed', _id)

    # dashboard: the built row only (the page's own Review tab keeps its Planned pill, outside the row)
    _v = SECTIONS[_k185[_DASH185]][4]
    _rn = _v[_v.index('<h5 class="t10h5">Right now'):_v.index('<div class="t10g"><div class="t10c"><span class="t10l">Autonomy</span>')]
    for _bad in ('Idle', 'A command to approve', 'A review that waits', 'The sidebar’s count', 'Planned', 'cwpv'):
        assert _bad not in _rn, ('pass185: a dashboard row the page cannot draw is left', _bad)
    for _want in ('Right now', 'Live count. Ignores the 30, 60 and 90 day range.', 'This repository only. The Inbox may list more.', 'None of them waits for you',
                  '<i>Asked a question</i>', '<i>A merge that waits</i>', '<i>Checks running</i>', '<i>Retrying after a failed check</i>', 'workers own live work'):
        assert _want in _rn, ('pass185: dashboard word missing', _want)

    # Map: the tested scenario and its summary
    _v = SECTIONS[_k185[_MAP185]][4]
    for _want in ('4 workers · 3 working · 1 needs you', 'Retrying after a failed check', 'Checks running',
                  'Which target wins when both next and returnTo are set?', 'Which tone should the guide take?', 'Needs you', 'claude · Ready', 'opencode · Ready'):
        assert _want in _v, ('pass185: Map word missing', _want)
    for _bad in ('4 working', 'Map every use of next', 'Redirect screen copy', 'Passed 14:20', 'Planned'):
        assert _bad not in _v, ('pass185: Map word left', _bad)
    assert '<span class="st warn"><i class="sd"></i>Needs you</span>' in _v

    # run page: eight rows, no Planned
    _v = SECTIONS[_k185[_RUN185]][4]
    for _want in ('<span>Crew</span><b>Main build</b>', '<span>Template</span><b>Fix failing CI</b>', '<span>Ran at</span>', '<span>Ended</span>', '<span>State</span>', '<span>Spent</span>',
                  '<span>Review waiting</span>', '<span>Crew id</span>'):
        assert _want in _v, ('pass185: run page row missing', _want)
    assert 'Planned' not in _v and _v.count('class="cwpv"') == 2, 'pass185: the run page Planned pill or its two Preview chips'

    # seven sentences: no pill, no annotation box, the seven rows in order
    _v = SECTIONS[_k185[_CNS185]][4]
    assert 'Planned' not in _v and 'How to read this' not in _v, 'pass185: the seven-sentences frame keeps a Planned mark or the annotation box'
    _at = -1
    for _sent in ('Not started: not enough free space. Free space and try again.', 'No engine is set up for this template. Choose one in Settings.', 'This folder is not trusted yet. Trust it in Settings.',
                  'A run of this crew is already running.', 'Your settings do not allow this start.', 'This watch no longer exists.', 'The start was refused. Open the run list for details.'):
        _p = _v.index('<span>Could not start Fix failing CI: ' + _sent + '</span>')
        assert _p > _at, ('pass185: the seven sentences out of order', _sent)
        _at = _p
    assert 'style="height:660px"' in _v

    # failing template: pill and muted line gone, button and core sentence kept
    _v = SECTIONS[_k185[_WFT185]][4]
    assert _v.count('Planned') == 0, 'pass185: a Planned mark is left on the failing template'
    assert 'The Needs you row stays raised' not in _v, 'pass185: the muted line is left on the failing template'
    for _want in ('Open the run', 'Could not start Fix failing CI: No engine is set up for this template. Choose one in Settings.'):
        assert _want in _v, ('pass185: failing-template word missing', _want)

    # balance of the five changed stages
    for _id in (_DASH185, _MAP185, _RUN185, _CNS185, _WFT185):
        _p = _Bal185()
        _p.feed(SECTIONS[_k185[_id]][4])
        _q = _Bal185()
        _q.feed(_old185[_id][4])
        assert (_p.bad, len(_p.stack)) == (_q.bad, len(_q.stack)), ('pass185: html.parser balance moved', _id, (_p.bad, len(_p.stack)), (_q.bad, len(_q.stack)))
    print('crew pass 185: 7 frames to Beta (%s), 1 to Planned for the layout (%s), 3 caption-only notes (%s); %d screens, ids stable, nothing removed'
          % (', '.join(_BETA185), _FLOOR185, ', '.join(_NOTE185), len(SECTIONS)))
