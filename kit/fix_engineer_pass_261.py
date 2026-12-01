#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Crew page, pass 261: the two restart-history frames are the app's task zoom.

Every changed caption takes the pin "Pass 261 (app origin/main fe0cf70fb)",
appended once at the end. A trailing space left by an older pass is trimmed
first so the pin sits after the full stop. Every target frame is read before it
is touched; a missing exact string prints the caption and exits 1, and nothing
is written.

The app built a "Restart history" box on the task zoom (app pull requests #2145,
the route GET /api/crew/tasks/{id}/ledger, and #2147, the UI). The two frames
that used to draw a Report > Ledger table now draw the task zoom, 640 px wide:

  kc8-resumed-timeline
      h2 "Task zoom: Restart history after a resume (640 px)". The stage is
      copied from kc8-resumed-detail (header, resumed note, stage list,
      Brief/Route grid); the Restart history box is inserted after the stage
      list and before the Brief grid. Rows: "14:21 Resumed after a restart from
      round 3." and "14:22 13 min of downtime not counted." (a sample).

  kc8-resumed-stopped-again-timeline
      h2 "Task zoom: Restart history after a second restart (640 px)". The same
      stage, with the header and stage list of a stopped task as FlowZoom.tsx
      and model.ts draw them: badges Round 4 and stopped; Build Failed; Cancel
      and Re-run checks drawn disabled (the task is final and Re-run checks is
      for a passed task); the resumed note still shows because the task read
      carries resumed true. Rows: "14:21 Resumed after a restart from round 3."
      and "14:34 Stopped after a second restart. A task resumes once."

The section is a region "Restart history" with an h3 "Restart history", a
sunken box (radius 10, padding 10px 12px, h3 12px weight 500) and an ordered
list oldest first: a muted 12px time (HH:MM, 24-hour, min-width 38px, tabular
numbers) then the sentence (12.5px, gap 10px). No actor, no "Crew" column, no
worker line, no notes. It is inline-styled like kc8-resumed-detail's Brief box.
The box computes to 89.65 px (20 px padding, the 12 px title, its 6 px gap and
6 px list margin, two 18.125 px rows and their 4 px gap); with the content
wrapper's 12 px gap it adds 101.65 px. The copied top without the box computes
to 873.55 px with a wrapped header and note; with the box it is 975.2 px. Each
stage is therefore 1000 px high, leaving 24.8 px. That is computed from the
page's CSS (app line-height 1.45, .ph 50/6 px, .cwtabs 45 px, a 26 px header
row, the 10 x 34 px stage rows with 4 px gaps and a top/bottom padding of 8/12
px, and the two 300 px Brief and Route boxes whose values wrap to five lines).
No browser is used.

kc8-resumed-detail's caption gains one clause that points to the Restart
history box (it used to say the note alone was what the web draws) and takes
the pin too. That section's picture is not changed.

Captions: the Planned opening and the sentences that said the web draws no
ledger line, that the Report page is what these rows draw, that the "Who" of the
restart entries is Crew, and "Kept Planned, picture unchanged" are replaced.
The service-resume facts, the core's transaction sentence, the once-per-task
rule and the pass-144/190/217 notes that are still true are kept. The sample
data is still marked as a sample. The Report page's ledger (crew-ledger-masked)
is said to be still Planned and not what these frames draw.

The crew page is written; artifacts/engineer-designs.html and
artifacts/engineer-designs-2.html are read and checked but never written, so
they stay byte-identical (their sizes and sha256 are printed). --out-crew PATH
reads and writes that copy instead of the crew artifact. --out-page1 PATH and
--out-page2 PATH read those copies instead of the engineer artifacts for the
byte-identical check (a copy must match its artifact). --dry-run exercises every
assertion and writes nothing. A second run prints "already applied" and writes
nothing. If an exact string is missing, the caption is printed and the exit
status is 1.

Checks: page 1 and page 2 are balanced, duplicate-id-free except page 1's
pre-existing merge-strip-hint and pf-plan duplicates (asserted unchanged), and
they keep their exact bytes. The crew page's pre-existing whole-document
imbalance is asserted unchanged; its section ids are unique and keep their
order; no duplicate id is introduced; each edited section is balanced. The
bytes outside the edited sections are proved unchanged by reverting the
replacements in memory.
"""
import glob
import hashlib
import os
import re
import sys
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ARTIFACTS = os.path.join(ROOT, 'artifacts')
PAGE1 = os.path.join(ARTIFACTS, 'engineer-designs.html')
PAGE2 = os.path.join(ARTIFACTS, 'engineer-designs-2.html')
CREW = os.path.join(ARTIFACTS, 'crew-designs.html')

PIN = 'Pass 261 (app origin/main fe0cf70fb)'
PIN_SENTENCE = ' ' + PIN + '.'
LSQ = '\u2018'
RSQ = '\u2019'
LDQ = '\u201c'
RDQ = '\u201d'
MID = '\u00b7'

PAGE1_SIZE_LIMIT = 16_600_000
PAGE1_SIZE_WARN = 16_500_000
PAGE2_LIMIT = 1_000_000
EXPECTED_P1_SECTIONS = 1733
EXPECTED_P2_SECTIONS = 34
EXPECTED_CREW_SECTIONS = 660
PAGE1_DUP_IDS = {'merge-strip-hint': 11, 'pf-plan': 12}

RESUMED_ID = 'kc8-resumed-timeline'
STOPPED_ID = 'kc8-resumed-stopped-again-timeline'
DETAIL_ID = 'kc8-resumed-detail'
TARGET_IDS = (RESUMED_ID, STOPPED_ID)
CHANGED_IDS = TARGET_IDS + (DETAIL_ID,)

H2_RESUMED = 'Task zoom: Restart history after a resume (640 px)'
H2_STOPPED = 'Task zoom: Restart history after a second restart (640 px)'
OLD_H2_RESUMED = (
    '<h2>Ledger: a task resumed after a restart (Planned)</h2>')
OLD_H2_STOPPED = (
    '<h2>Ledger: a resumed task whose worker was lost again (Planned)</h2>')

STAGE_HEIGHT = 1000

SERVICE = (
    'The service resumes: after a restart a running task whose worker died is '
    'resumed once from its last verified round with the same key and budget, '
    'and the task read carries resumed true '
    '(crates/orbyn-core/src/store/crew_resume.rs; tests in '
    'crates/orbyn-core/src/crew/tests/resume.rs: '
    'a_running_builder_resumes_once_with_its_key_and_attempt, '
    'a_second_restart_stops_the_task_without_another_resume, '
    'a_reviewer_lane_stops_without_a_resume).'
)
TEST_ASK = (
    'RestartHistory.test.tsx ' + LSQ + 'asks for the task' + RSQ + 's own '
    'ledger and lists its lines oldest first, with a time and the words' + RSQ)
TEST_BOTH = (
    TEST_ASK + ' and ' + LSQ + 'draws the second-restart stop under the '
    'resume' + RSQ)
BETA_RESUMED = (
    'Beta (jsdom-tested; app pull requests #2145 and #2147, ' + TEST_ASK
    + '; the service is crates/orbyn-core/src/store/crew_resume.rs and the '
    'resume tests named below).'
)
BETA_STOPPED = (
    'Beta (jsdom-tested; app pull requests #2145 and #2147, ' + TEST_BOTH
    + '; the service is crates/orbyn-core/src/store/crew_resume.rs and the '
    'resume tests named below).'
)
WORDS = (
    LDQ + 'Resumed after a restart from round N.' + RDQ + '; '
    + LDQ + 'Stopped after a second restart. A task resumes once.' + RDQ + '; '
    + LDQ + 'Stopped after a restart. A review does not resume.' + RDQ + '; '
    + LDQ + 'Stopped after a restart. This task cannot be resumed.' + RDQ + '; '
    + LDQ + 'Stopped after a restart. The resume could not be sent.' + RDQ
    + '; ' + LDQ + 'Cancelled.' + RDQ + '; ' + LDQ + 'Checks re-run.' + RDQ
    + '; ' + LDQ + 'Stop retried.' + RDQ + '; '
    + LDQ + '13 min of downtime not counted.' + RDQ + ' or '
    + LDQ + 'Under a minute of downtime not counted.' + RDQ
)
READ = (
    'The Restart history section reads GET /api/crew/tasks/{id}/ledger and '
    'lists the service' + RSQ + 's own lines oldest first, each as a time and '
    'a sentence only: no actor, no ' + LDQ + 'Crew' + RDQ + ' column, no worker '
    'line and no notes. It draws nothing while reading, on a failed read, on a '
    '404 or when no line can be worded (an unknown kind or reason), so the box '
    'is simply absent then. The words are exact: ' + WORDS + '. It reads pages '
    'of 100, followed by next_offset.'
)
SAMPLE_RESUMED = (
    'This frame is a sample: the rows read ' + LDQ + '14:21 Resumed after a '
    'restart from round 3.' + RDQ + ' and ' + LDQ + '14:22 13 min of downtime '
    'not counted.' + RDQ + '; the times, the round and the 13 minutes are '
    'examples. Sample data: names, times and counts are examples.'
)
SAMPLE_STOPPED = (
    'This frame is a sample: the rows read ' + LDQ + '14:21 Resumed after a '
    'restart from round 3.' + RDQ + ' and ' + LDQ + '14:34 Stopped after a '
    'second restart. A task resumes once.' + RDQ + '; the times, the round and '
    'the two stops are examples. Sample data: names, times and counts are '
    'examples.'
)
ZOOM_RESUMED = (
    'The zoom is 640 px: the header reads Round 4 and running, the resumed '
    'note, the stage list (Build running, the rest waiting), then the Restart '
    'history box before the Brief and Route boxes; the frame stops after that '
    'grid.'
)
ZOOM_STOPPED = (
    'The zoom is 640 px, copied from kc8-resumed-detail: the header reads '
    'Round 4 and stopped, the resumed note still shows (the task read carries '
    'resumed true after its one resume), and the stage list shows Brief '
    'Written, Route Routed, Build Failed and the rest Waiting. The code does '
    'not settle a stopped task' + RSQ + 's round, so the header keeps '
    'kc8-resumed-detail' + RSQ + 's Round 4; its only changed word is the state '
    'badge (stopped), and Cancel and Re-run checks are drawn disabled because '
    'the task is final and Re-run checks is for a passed task. The round and '
    'the later Waiting stages are sample values; Build Failed is the code' + RSQ
    + 's word for a stopped task. The Restart history box follows the '
    'stage list and precedes the Brief and Route boxes; the frame stops after '
    'that grid.'
)
CORE = (
    'The core writes the restart_stopped and resumed audit rows in the same '
    'transaction as the state change; no one has to do anything.'
)
ONCE = (
    'No turn or minute count is drawn beyond the downtime line: downtime does '
    'not count. A task resumes once in its whole life: a second worker death, '
    'a second restart included, stops it as today. Builders and fix tasks '
    'resume; reviewer lanes do not, because the lead reruns a review.'
)
STOP_EXTRA = 'No budget is added by the stop; no turn count is drawn.'
REPORT = (
    'The Report page' + RSQ + 's ledger (crew-ledger-masked) is still Planned '
    'and is not what these frames draw.'
)
FIND_RESUMED = (
    'A person finds the resume sentence on the task' + RSQ + 's zoom '
    '(kc8-resumed-detail) and the card' + RSQ + 's short line '
    '(kc8-resumed-card).'
)
FIND_STOPPED = (
    'A person finds the resume sentence on the task' + RSQ + 's zoom '
    '(kc8-resumed-detail); the stop is on the board' + RSQ + 's stopped card '
    '(kc8-resumed-stopped-again) and in the inbox (kc8-resumed-inbox).'
)
SOURCE = (
    'Source: Kiro Crew docs, reviewed for ideas, nothing copied; plan row KC8 '
    '(docs/crew.md ' + LDQ + 'Kiro Crew features' + RDQ + ') and parity row '
    'M28 (docs/parity.md).'
)
APP_READ = (
    'App read: crates/orbyn-core/src/crew/recover.rs (after a restart a task '
    'left verifying is verified again; a running task whose worker has no run '
    'is resumed once with its key and attempt, and a second death stops it '
    'with the typed detail worker_stopped_twice '
    '(crates/orbyn-core/src/store/crew_resume.rs; '
    'crates/orbyn-core/src/crew/tests/resume.rs '
    'a_running_builder_resumes_once_with_its_key_and_attempt, '
    'a_second_restart_stops_the_task_without_another_resume); the budget timer '
    'is set again from the minutes left since the task started), '
    'crates/orbyn-core/src/crew/settle.rs (end_for_run writes ' + LDQ + 'The '
    'worker' + RSQ + 's engine stopped with an error.' + RDQ + ' with the stop '
    'reason engine_error), crates/orbyn-core/src/crew/flow/board.rs '
    '(column_of: a stopped task sits in the Stopped ' + MID + ' Cancelled '
    'column, only needs_person is Needs you), '
    'crates/orbyn-core/src/store/crew_resume.rs and '
    'crates/orbyn-core/src/crew/tests/resume.rs (the service resume above), '
    'web/src/features/crew/flow/live/FlowZoom.tsx (the task' + RSQ + 's zoom '
    'and its Rounds line), '
    'web/src/features/crew/flow/live/RestartHistory.tsx (the Restart history '
    'box, after the stage list and before the Brief/Route grid), '
    'web/src/features/crew/flow/live/model.ts (ledgerWords and ledgerTime), '
    'web/src/features/crew/flow/live/flow-live.css (the box, list and time '
    'rules) and web/src/features/crew/needsyou/ (the inbox' + RSQ + 's stop '
    'rows).'
)
PASSES = (
    'Rulings applied in pass 144. Pass 190 note. The earlier sentence that the '
    'service does not resume is superseded by the one above. Pass 261 flips the '
    'frame to Beta and redraws it on the task zoom. Pass 217 note. The Crew '
    'tab strip draws Review between Inbox and Flow, as the app does since #1930 '
    '(web/src/product/state/route.ts CREW_TABS; the tab order is asserted by '
    'web/src/features/crew/autopilot/approvals/pages.test.tsx ' + LDQ + 'Crew '
    'Preview off' + RDQ + ' and web/src/features/crew/needsyou/inbox.test.tsx '
    + LDQ + 'the Inbox tab of the Crew page' + RDQ + '). Re-read at '
    'origin/main fe0cf70fb (git show only, the app checkout never moved; tests '
    'read, not run).'
)
CAP_RESUMED = ' '.join((
    BETA_RESUMED, SERVICE, READ, SAMPLE_RESUMED, ZOOM_RESUMED, CORE, ONCE,
    REPORT, FIND_RESUMED, SOURCE, APP_READ, PASSES))
CAP_STOPPED = ' '.join((
    BETA_STOPPED, SERVICE, READ, SAMPLE_STOPPED, ZOOM_STOPPED, CORE, STOP_EXTRA,
    ONCE, REPORT, FIND_STOPPED, SOURCE, APP_READ, PASSES))

DETAIL_OLD_CLAUSE = (
    'What the web draws for a resumed task is the note alone: FlowZoom.tsx '
    'draws resumedNote under the header (a note with role note), and the '
    'Rounds and Gates sections are the zoom' + RSQ + 's own for any task and '
    'carry no resume mark (a round reads ' + LDQ + 'Round N ' + MID + ' ' + RDQ
    + ' and its own state). Limit: no component test mounts the Board card or '
    'the zoom with a resumed task (the mock sends resumed false), so what the '
    'tests assert is the flag and the sentences '
    '(web/src/features/crew/flow/live/model.test.ts ' + LDQ + 'is resumed only '
    'when the service says so' + RDQ + ', ' + LDQ + 'names the round it '
    'resumed from, or its last verified round when the attempt is unknown' + RDQ
    + '); the one line that draws them is a plain conditional in BoardView.tsx '
    'and FlowZoom.tsx.'
)
DETAIL_NEW_CLAUSE = (
    'What the web draws for a resumed task is the note under the header and '
    'the Restart history box after the stage list: FlowZoom.tsx draws '
    'resumedNote (a note with role note) and mounts RestartHistory, which '
    'reads GET /api/crew/tasks/{id}/ledger and lists the service' + RSQ + 's '
    'lines oldest first, each as a time and a sentence, with no actor '
    '(RestartHistory.test.tsx; kc8-resumed-timeline and '
    'kc8-resumed-stopped-again-timeline). The Rounds and Gates sections are '
    'the zoom' + RSQ + 's own for any task and carry no resume mark (a round '
    'reads ' + LDQ + 'Round N ' + MID + ' ' + RDQ + ' and its own state). '
    'Limit: no component test mounts the Board card or the zoom with a resumed '
    'task (the mock sends resumed false), so what the tests assert is the flag '
    'and the sentences (web/src/features/crew/flow/live/model.test.ts ' + LDQ
    + 'is resumed only when the service says so' + RDQ + ', ' + LDQ + 'names '
    'the round it resumed from, or its last verified round when the attempt is '
    'unknown' + RDQ + '); the note' + RSQ + 's one line is a plain conditional '
    'in BoardView.tsx and FlowZoom.tsx.'
)
DETAIL_OLD_NOTE = 'it is removed, so the box says only the note.'
DETAIL_NEW_NOTE = 'it is removed, so the note box says only the note.'

STALE_WEB = (
    'The service writes the crew.task.restart_stopped and resumed audit rows, '
    'but the web draws no ledger line for them (no restart_stopped or resumed '
    'row is read anywhere under web/src), and the Report page that would carry '
    'them is Planned (crew-ledger-masked).'
)
STALE_INTENT = (
    'These rows are drawn design intent for the Report page, which is Planned '
    'in the beta (crew-ledger-masked).'
)
STALE_WHO = (
    'The ' + LDQ + 'Who' + RDQ + ' of the two restart entries is Crew, since no '
    'worker wrote them.'
)
STALE_KEPT = 'Kept Planned, picture unchanged.'
STALE_LEDGER_KEEPS = (
    'The ledger keeps every entry, so the resume stays visible after the stop.'
)
STALE_STOP_HALF = (
    'The first half of the stop sentence is what the app writes today '
    '(' + LDQ + 'The worker' + RSQ + 's engine stopped with an error.' + RDQ
    + ', reason engine_error); the rest is Planned.'
)
OLD_STAGE_APP = '<div class="app uni has-side collapsed"><div class="tb">'
OLD_STAGE_REPORT = (
    '<div class="flcr"><span style="color:var(--t3)">Report</span>')
OLD_STAGE_TABLE = (
    '<div class="t8r h"><span>Time</span><span>Who</span><span>What happened'
    '</span><span>Notes</span></div>')
CROPPED_TAIL = '</div></div></main></div></div></div>'
GRID_OPEN = (
    '<div style="display:grid;grid-template-columns:repeat(auto-fit,'
    'minmax(260px,1fr));gap:12px;min-width:0">')
WRAPPER_OPEN = (
    '<div style="padding:12px 14px 16px;display:flex;flex-direction:column;'
    'gap:12px;flex:none;min-width:0">')
BUILD_RUNNING = (
    '<b>Build</b><span class="n"><span class="st info"><i class="spin" '
    'aria-label="Working"></i>Running</span></span>')
BUILD_FAILED = (
    '<b>Build</b><span class="n"><span class="st err"><i class="sd"></i>Failed'
    '</span></span>')
CANCEL_ENABLED = (
    '<span class="ghost" style="height:26px;padding:0 10px">Cancel</span>')
CANCEL_DISABLED = (
    '<span class="ghost" aria-disabled="true" style="height:26px;padding:0 '
    '10px;color:var(--t3)">Cancel</span>')
ROW_RESUMED = ('14:21', 'Resumed after a restart from round 3.')
ROW_DOWNTIME = ('14:22', '13 min of downtime not counted.')
ROW_STOPPED = (
    '14:34', 'Stopped after a second restart. A task resumes once.')
ROWS_RESUMED = (ROW_RESUMED, ROW_DOWNTIME)
ROWS_STOPPED = (ROW_RESUMED, ROW_STOPPED)

# Sanity checks on the strings built above.
assert PIN == 'Pass 261 (app origin/main fe0cf70fb)'
assert PIN.count('Pass') == 1 and PIN.count('app origin/main') == 1
assert PIN.endswith(')') and not PIN.endswith('.')
assert PIN_SENTENCE == ' ' + PIN + '.'
assert PIN_SENTENCE.count(PIN) == 1 and PIN_SENTENCE.endswith('.')
assert len(CHANGED_IDS) == 3 and len(set(CHANGED_IDS)) == 3
assert TARGET_IDS == (RESUMED_ID, STOPPED_ID)
assert H2_RESUMED == 'Task zoom: Restart history after a resume (640 px)'
assert H2_STOPPED == (
    'Task zoom: Restart history after a second restart (640 px)')
assert '(Planned)' not in H2_RESUMED and '(Planned)' not in H2_STOPPED
assert BETA_RESUMED.startswith('Beta (jsdom-tested; app pull requests #2145 '
                               'and #2147, ')
assert BETA_STOPPED.count('RestartHistory.test.tsx') == 1
assert BETA_RESUMED.count('RestartHistory.test.tsx') == 1
assert 'draws the second-restart stop under the resume' in BETA_STOPPED
assert 'draws the second-restart stop under the resume' not in BETA_RESUMED
assert SERVICE.startswith('The service resumes:') and SERVICE.endswith(
    'a_reviewer_lane_stops_without_a_resume).')
assert 'crates/orbyn-core/src/store/crew_resume.rs' in SERVICE
assert 'a_second_restart_stops_the_task_without_another_resume' in SERVICE
assert WORDS.count(LDQ) == 10 and WORDS.count(RDQ) == 10
assert 'Under a minute of downtime not counted.' in WORDS
assert '13 min of downtime not counted.' in WORDS
assert READ.startswith('The Restart history section reads '
                       'GET /api/crew/tasks/{id}/ledger')
assert 'no actor' in READ and 'failed read' in READ and 'unknown kind' in READ
assert 'pages of 100' in READ and 'next_offset' in READ
assert 'Resumed after a restart from round 3.' in SAMPLE_RESUMED
assert '13 min of downtime not counted.' in SAMPLE_RESUMED
assert 'Stopped after a second restart. A task resumes once.' in SAMPLE_STOPPED
assert 'Sample data: names, times and counts are examples.' in SAMPLE_RESUMED
assert 'Sample data: names, times and counts are examples.' in SAMPLE_STOPPED
assert 'Build running' in ZOOM_RESUMED
assert 'Build Failed' in ZOOM_STOPPED
assert 'resumed note still shows' in ZOOM_STOPPED
assert 'does not settle a stopped task' in ZOOM_STOPPED
assert 'Report page' in REPORT and 'still Planned' in REPORT
assert 'is not what these frames draw' in REPORT
assert STALE_KEPT not in CAP_RESUMED and STALE_KEPT not in CAP_STOPPED
assert STALE_WEB not in CAP_RESUMED and STALE_WEB not in CAP_STOPPED
assert STALE_INTENT not in CAP_RESUMED and STALE_INTENT not in CAP_STOPPED
assert STALE_WHO not in CAP_RESUMED and STALE_WHO not in CAP_STOPPED
assert 'The ' + LDQ + 'Who' + RDQ + ' of the two restart entries' not in (
    CAP_RESUMED + CAP_STOPPED)
assert 'drawn design intent for the Report page' not in (
    CAP_RESUMED + CAP_STOPPED)
assert 'the web draws no ledger line' not in (CAP_RESUMED + CAP_STOPPED)
assert CAP_RESUMED.count('Planned') == 1, CAP_RESUMED.count('Planned')
assert CAP_STOPPED.count('Planned') == 1, CAP_STOPPED.count('Planned')
assert CAP_RESUMED.startswith('Beta (') and CAP_STOPPED.startswith('Beta (')
assert 'Pass 190 note.' in CAP_RESUMED and 'Pass 217 note.' in CAP_STOPPED
assert 'Rulings applied in pass 144.' in CAP_RESUMED
assert CAP_RESUMED.endswith(
    'origin/main fe0cf70fb (git show only, the app checkout never moved; '
    'tests read, not run).')
assert CAP_STOPPED.endswith(
    'origin/main fe0cf70fb (git show only, the app checkout never moved; '
    'tests read, not run).')
assert DETAIL_OLD_CLAUSE.startswith(
    'What the web draws for a resumed task is the note alone:')
assert DETAIL_OLD_CLAUSE.endswith(
    'plain conditional in BoardView.tsx and FlowZoom.tsx.')
assert 'Restart history box' in DETAIL_NEW_CLAUSE
assert 'GET /api/crew/tasks/{id}/ledger' in DETAIL_NEW_CLAUSE
assert DETAIL_NEW_NOTE.endswith('the note box says only the note.')
assert OLD_STAGE_APP.count('<div class="app uni has-side collapsed">') == 1
assert OLD_STAGE_REPORT.count('Report') == 1
assert OLD_STAGE_TABLE.count('Who') == 1
assert GRID_OPEN.startswith('<div style="display:grid;')
assert WRAPPER_OPEN.startswith('<div style="padding:12px 14px 16px;')
assert BUILD_RUNNING.endswith('Running</span></span>')
assert BUILD_FAILED.endswith('Failed</span></span>')
assert 'spin' in BUILD_RUNNING and 'sd' in BUILD_FAILED
assert CANCEL_ENABLED != CANCEL_DISABLED and 'aria-disabled' in CANCEL_DISABLED
assert len(ROWS_RESUMED) == len(ROWS_STOPPED) == 2
assert [r[0] for r in ROWS_RESUMED] == ['14:21', '14:22']
assert [r[0] for r in ROWS_STOPPED] == ['14:21', '14:34']
assert ROWS_RESUMED[0] == ROWS_STOPPED[0] == ROW_RESUMED

# The computed content height: the copied top plus the box. No browser.
LINE = 1.45
PH = 50 + 22 * LINE + 6                       # .ph, top padding under the bar
TABS = 8 + 28 + 8 + 1                          # .cwtabs and the Flow strip
HEADER = 8 + 26 + 8 + 26                       # two 26 px rows if it wraps
NOTE = 10 + 10 + 12.5 * LINE + 10 + 12.5 * LINE
STAGE_LIST = 8 + 12 + 10 * (22 + 12) + 9 * 4    # ten .fsm.c rows and gaps
HISTORY = 20 + 12 * LINE + 6 + 6 + 2 * (12.5 * LINE) + 4
BRIEF = 20 + 12 * LINE + 6 + 5 * (12 * LINE) + 2 * 4
WRAPPER = 12 + 16 + HISTORY + 12 + BRIEF
CONTENT = 44 + PH + TABS + HEADER + NOTE + STAGE_LIST + WRAPPER
assert abs(HISTORY - 89.65) < 0.001, HISTORY
assert abs(CONTENT - 975.2) < 0.001, CONTENT
assert STAGE_HEIGHT >= CONTENT, (STAGE_HEIGHT, CONTENT)
assert STAGE_HEIGHT - CONTENT >= 20, (STAGE_HEIGHT, CONTENT)


def arg(name):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else None


OUT_CREW = arg('--out-crew')
OUT1 = arg('--out-page1')
OUT2 = arg('--out-page2')
DRY = '--dry-run' in sys.argv
READ_CREW = os.path.abspath(OUT_CREW) if OUT_CREW else CREW
READ1 = os.path.abspath(OUT1) if OUT1 else PAGE1
READ2 = os.path.abspath(OUT2) if OUT2 else PAGE2
assert os.path.realpath(READ_CREW) != os.path.realpath(READ1), (
    'crew and page 1 are the same path')
assert os.path.realpath(READ_CREW) != os.path.realpath(READ2), (
    'crew and page 2 are the same path')
assert os.path.realpath(READ1) != os.path.realpath(READ2), (
    'page 1 and page 2 are the same path')
for _path in (READ_CREW, READ1, READ2):
    assert os.path.exists(_path), _path
if DRY:
    WRITE_CREW = None
else:
    WRITE_CREW = READ_CREW
assert WRITE_CREW is None or (
    os.path.realpath(WRITE_CREW) == os.path.realpath(READ_CREW))


def read_bytes(path):
    with open(path, 'rb') as f:
        return f.read()


def read_text(path):
    with open(path, encoding='utf-8', newline='') as f:
        return f.read()


def write_text(path, text):
    data = text.encode('utf-8')
    with open(path, 'w', encoding='utf-8', newline='') as f:
        f.write(text)
    with open(path, 'rb') as f:
        assert f.read() == data, ('write did not round-trip', path)
    assert os.path.getsize(path) == len(data), (
        path, os.path.getsize(path), len(data))


def sha256(data):
    if isinstance(data, str):
        data = data.encode('utf-8')
    return hashlib.sha256(data).hexdigest()


def blen(text):
    return len(text.encode('utf-8'))


def sub1(s, old, new, what=''):
    assert old, what
    n = s.count(old)
    assert n == 1, '%s: expected exactly 1 occurrence, found %d' % (
        what or old[:120], n)
    out = s.replace(old, new, 1)
    assert out != s, what or old[:120]
    return out


class Balance(HTMLParser):
    VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input',
            'link', 'meta', 'param', 'source', 'track', 'wbr'}

    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.stack, self.bad = [], []

    def handle_starttag(self, tag, attrs):
        if tag not in self.VOID:
            self.stack.append(tag)

    def handle_startendtag(self, tag, attrs):
        pass

    def handle_endtag(self, tag):
        if tag in self.VOID:
            return
        if not self.stack:
            self.bad.append(('extra', tag))
        elif self.stack[-1] != tag:
            self.bad.append(('mismatch', tag, self.stack[-1]))
        else:
            self.stack.pop()


def imbalance(text):
    p = Balance()
    p.feed(text)
    p.close()
    return len(p.bad), len(p.stack)


def section_ids(text):
    return re.findall(r'<section id="([^"]+)">', text)


def id_attributes(text):
    return re.findall(r'\bid="([^"]+)"', text)


def duplicate_ids(text):
    seen, dups = set(), {}
    for value in id_attributes(text):
        if value in seen:
            dups[value] = dups.get(value, 1) + 1
        else:
            seen.add(value)
    return dups


def read_section(text, sid):
    """A top-level section, with its nested style-only <section> boxes."""
    marker = '<section id="%s">' % sid
    n = text.count(marker)
    assert n == 1, (sid, 'section marker count', n)
    start = text.index(marker)
    depth = 0
    for m in re.finditer(r'<section\b[^>]*>|</section>', text[start:]):
        if m.group(0).startswith('</'):
            depth -= 1
        else:
            depth += 1
        if depth == 0:
            end = start + m.end()
            sec = text[start:end]
            assert sec.startswith(marker), sid
            assert sec.endswith('</section>'), sid
            return sec
    raise AssertionError((sid, 'unclosed section'))


def caption_of(sec, sid):
    h2_end = sec.index('</h2>') + len('</h2>')
    assert sec.count('<h2>', 0, h2_end) == 1, (sid, 'h2 count')
    assert sec[h2_end:h2_end + 3] == '<p>', (
        sid, 'caption is not the first paragraph')
    p_end = sec.index('</p>', h2_end)
    cap = sec[h2_end + len('<p>'):p_end]
    assert cap, (sid, 'empty caption')
    return h2_end, p_end, cap


def set_caption(sec, sid, old_cap, new_cap):
    old = '<p>%s</p>' % old_cap
    assert sec.count(old) == 1, (sid, 'old caption count', sec.count(old))
    out = sec.replace(old, '<p>%s</p>' % new_cap, 1)
    assert out.count('<p>%s</p>' % new_cap) == 1, (sid, 'new caption count')
    assert out.count(old) == 0, (sid, 'old caption remains')
    return out


def add_pin(cap, sid):
    assert cap.count(PIN) == 0, (sid, 'pin already in the caption')
    if cap.endswith(' '):
        print('%s: trimming one trailing caption space before the pin' % sid)
        cap = cap[:-1]
    assert not cap.endswith(' '), (sid, 'caption still ends with a space')
    out = cap + PIN_SENTENCE
    assert out.count(PIN) == 1, sid
    assert out.endswith(PIN_SENTENCE), sid
    return out


def first_word(cap):
    m = re.match(r'([A-Za-z]+)', cap)
    return m.group(1) if m else ''


def missing(page, sid, cap, what, wanted, found):
    print('%s: missing exact string in section %s: %s' % (page, sid, what))
    print('wanted: %s' % wanted)
    print('found: %d' % found if isinstance(found, int) else 'found: %s' % found)
    print('caption: %s' % cap)
    sys.exit(1)


def require(text, old, page, sid, cap, what):
    n = text.count(old)
    if n != 1:
        missing(page, sid, cap, what, old, n)


def outside_chunks(text, pieces):
    spans = []
    for label, piece in pieces:
        assert piece, label
        assert text.count(piece) == 1, (label, 'piece count', text.count(piece))
        start = text.index(piece)
        spans.append((start, start + len(piece), label))
    spans.sort()
    out, previous = [], 0
    for start, end, label in spans:
        assert start >= previous, (label, 'overlapping allowed spans')
        out.append(text[previous:start])
        previous = end
    out.append(text[previous:])
    return out


class PadText(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []

    def handle_data(self, data):
        data = re.sub(r'\s+', ' ', data).strip()
        if data:
            self.parts.append(data)


def pad_text(sec):
    start = sec.index('<div class="stage">')
    end = sec.rindex('</section>')
    p = PadText()
    p.feed(sec[start:end])
    return re.sub(r'\s+', ' ', ' '.join(p.parts)).strip()


def stage_text(sec):
    start = sec.index('<div class="stage">')
    end = sec.rindex('</section>')
    return sec[start:end]


def page1_size_guard(size, where):
    """Print the page-1 byte size; warning above 16.5 MB, exit 1 at 16.6 MB."""
    print('page 1 size %s: %d bytes (hard limit: < %d; warning above %d)'
          % (where, size, PAGE1_SIZE_LIMIT, PAGE1_SIZE_WARN))
    if size > PAGE1_SIZE_WARN:
        print('WARNING: page 1 is above the %d-byte warning line (%d bytes)'
              % (PAGE1_SIZE_WARN, size))
    if size >= PAGE1_SIZE_LIMIT:
        print('page 1 is too large: %d bytes, hard limit is < %d bytes'
              % (size, PAGE1_SIZE_LIMIT))
        sys.exit(1)


def iter_sections(text):
    starts = [m.start() for m in re.finditer(r'<section id="[^"]+">', text)]
    ids = section_ids(text)
    assert len(starts) == len(ids), (len(starts), len(ids))
    ends = starts[1:] + [len(text)]
    for sid, start, end in zip(ids, starts, ends):
        yield sid, text[start:end]


def normalize(text):
    text = text.lower()
    text = text.replace(LDQ, '"').replace(RDQ, '"')
    text = text.replace(LSQ, "'").replace(RSQ, "'")
    return re.sub(r'\s+', ' ', text)


STALE_SCAN = (
    'draws no ledger line',
    'no restart_stopped',
    'restart_stopped or resumed',
    'report page that would carry',
    'drawn design intent for the report page',
    'who" of the two restart entries',
    'restart entries appear only in the report ledger',
    'only in the report ledger',
)


def scan_other_frames(text, page, exclude):
    hits = []
    for sid, sec in iter_sections(text):
        if sid in exclude:
            continue
        low = normalize(sec)
        found = [pat for pat in STALE_SCAN if pat in low]
        if found:
            hits.append((sid, found))
    if not hits:
        print('%s: no other frame says the web draws no restart_stopped/resumed '
              'ledger line or that restart entries appear only in the Report '
              'ledger' % page)
        return
    for sid, found in hits:
        print('%s: other frame %s still says %s; printed, not edited'
              % (page, sid, '; '.join(found)))


# ---------------------------------------------------------------------------
# Read all three artifacts.
page1_before = read_text(READ1)
page1_bytes = page1_before.encode('utf-8')
assert read_bytes(READ1) == page1_bytes, 'page 1 did not read back byte for byte'
page1_sha = sha256(page1_bytes)
page1_len = len(page1_bytes)

page2_before = read_text(READ2)
page2_bytes = page2_before.encode('utf-8')
assert read_bytes(READ2) == page2_bytes, 'page 2 did not read back byte for byte'
page2_sha = sha256(page2_bytes)
page2_len = len(page2_bytes)

crew_before = read_text(READ_CREW)
crew_bytes = crew_before.encode('utf-8')
assert read_bytes(READ_CREW) == crew_bytes, (
    'crew page did not read back byte for byte')
crew_sha = sha256(crew_bytes)
crew_len = len(crew_bytes)

if READ1 != os.path.abspath(PAGE1):
    assert read_bytes(READ1) == read_bytes(PAGE1), (
        '--out-page1 is not a byte-identical copy of page 1')
if READ2 != os.path.abspath(PAGE2):
    assert read_bytes(READ2) == read_bytes(PAGE2), (
        '--out-page2 is not a byte-identical copy of page 2')

assert page1_before.startswith('<title>Orbyn Engineer Designs</title>'), (
    'not page 1')
assert page2_before.startswith('<!doctype html>'), 'not page 2'
assert crew_before.startswith('<!doctype html>') or crew_before.startswith(
    '<title>'), 'not the crew page'

ids1_before = section_ids(page1_before)
ids2_before = section_ids(page2_before)
ids_crew_before = section_ids(crew_before)
assert len(ids1_before) == EXPECTED_P1_SECTIONS, len(ids1_before)
assert len(set(ids1_before)) == EXPECTED_P1_SECTIONS, (
    'page 1 section ids are not unique')
assert len(ids2_before) == EXPECTED_P2_SECTIONS, len(ids2_before)
assert len(set(ids2_before)) == EXPECTED_P2_SECTIONS, (
    'page 2 section ids are not unique')
assert len(ids_crew_before) == EXPECTED_CREW_SECTIONS, len(ids_crew_before)
assert len(set(ids_crew_before)) == EXPECTED_CREW_SECTIONS, (
    'crew section ids are not unique')
assert page1_before.count('<section id=') == EXPECTED_P1_SECTIONS
assert page1_before.count('</section>') == EXPECTED_P1_SECTIONS
assert page2_before.count('<section id=') == EXPECTED_P2_SECTIONS
assert page2_before.count('</section>') == EXPECTED_P2_SECTIONS
assert crew_before.count('<section id=') == EXPECTED_CREW_SECTIONS
assert crew_before.count('<section') == crew_before.count('</section>')
assert imbalance(page1_before) == (0, 0), (
    'page 1 is unbalanced before the edit', imbalance(page1_before))
assert imbalance(page2_before) == (0, 0), (
    'page 2 is unbalanced before the edit', imbalance(page2_before))
crew_imbalance_before = imbalance(crew_before)
print('crew page pre-existing imbalance (literal text and existing markup): '
      '%r; the edited sections are checked balanced' % (crew_imbalance_before,))
page1_size_guard(page1_len, 'input')
assert page2_len < PAGE2_LIMIT, (page2_len, PAGE2_LIMIT)

ids1_attrs_before = id_attributes(page1_before)
ids2_attrs_before = id_attributes(page2_before)
ids_crew_attrs_before = id_attributes(crew_before)
dups1_before = duplicate_ids(page1_before)
assert dups1_before == PAGE1_DUP_IDS, dups1_before
assert duplicate_ids(page2_before) == {}, duplicate_ids(page2_before)
assert duplicate_ids(crew_before) == {}, duplicate_ids(crew_before)
assert ids2_attrs_before == list(dict.fromkeys(ids2_attrs_before)), (
    'page 2 has a duplicate id before the edit')
assert ids_crew_attrs_before == list(dict.fromkeys(ids_crew_attrs_before)), (
    'crew page has a duplicate id before the edit')

for _sid in CHANGED_IDS:
    assert ids_crew_before.count(_sid) == 1, _sid
    assert crew_before.count('id="%s"' % _sid) == 1, (_sid, 'id count')
    assert ids1_before.count(_sid) == 0, (_sid, 'target on page 1')
    assert ids2_before.count(_sid) == 0, (_sid, 'target on page 2')

old_crew = {sid: read_section(crew_before, sid) for sid in CHANGED_IDS}
old_caps = {sid: caption_of(old_crew[sid], sid)[2] for sid in CHANGED_IDS}
detail_sec = old_crew[DETAIL_ID]
detail_stage_full = detail_sec[detail_sec.index('<div class="stage">'):]
assert detail_stage_full.endswith('</section>'), detail_stage_full[-40:]
detail_stage = detail_stage_full[:-len('</section>')]

# Split the detail stage into the four copied pieces and the closing tail.
prefix_end = detail_stage.index('<div class="fsm c"')
wrapper_start = detail_stage.index(WRAPPER_OPEN)
assert wrapper_start > prefix_end
prefix = detail_stage[:prefix_end]
fsm = detail_stage[prefix_end:wrapper_start]
wrapper_open = detail_stage[wrapper_start:wrapper_start + len(WRAPPER_OPEN)]
assert wrapper_open == WRAPPER_OPEN
grid_start = detail_stage.index(GRID_OPEN, wrapper_start)
route_idx = detail_stage.index(
    '<b style="font-weight:500;color:var(--t1);font-size:12px">Route</b>',
    grid_start)
route_close = detail_stage.index('</section>', route_idx) + len('</section>')
grid_end = route_close + len('</div>')
assert detail_stage[route_close:grid_end] == '</div>', (
    'the Brief/Route grid does not close once after the Route box')
grid = detail_stage[grid_start:grid_end]
assert grid.startswith(GRID_OPEN) and grid.endswith('</div>')
assert detail_stage[grid_end:].startswith('<section '), (
    'the lower sections follow the Brief/Route grid')
assert detail_stage.endswith(CROPPED_TAIL), detail_stage[-80:]
assert prefix.count('width:640px;height:1260px') == 1
assert prefix.count('<span class="fbadge">running</span>') == 1
assert prefix.count(CANCEL_ENABLED) == 1
assert fsm.count(BUILD_RUNNING) == 1
assert 'Resumed after a restart from round 3. Same key and budget. Nothing ' \
       'new is added.' in prefix
assert wrapper_open == WRAPPER_OPEN
assert 'Brief</b>' in grid and 'Route</b>' in grid
assert 'Findings' not in grid and 'Gates' not in grid


def history_box(rows):
    items = ''.join(
        '<li style="display:flex;gap:10px;align-items:baseline;min-width:0">'
        '<time style="flex:none;min-width:38px;color:var(--t3);'
        'font-variant-numeric:tabular-nums">%s</time>'
        '<span style="min-width:0;overflow-wrap:anywhere">%s</span></li>'
        % row for row in rows)
    return (
        '<section role="region" aria-label="Restart history" '
        'style="border-radius:10px;background:var(--raise);padding:10px 12px;'
        'display:flex;flex-direction:column;gap:6px;min-width:0">'
        '<h3 style="margin:0;font-weight:500;color:var(--t1);font-size:12px">'
        'Restart history</h3>'
        '<ol style="margin:6px 0 0;padding:0;list-style:none;display:flex;'
        'flex-direction:column;gap:4px;font-size:12.5px">' + items + '</ol>'
        '</section>')


def build_stage(rows, stopped):
    pre = prefix
    rows_html = fsm
    if stopped:
        pre = sub1(pre, '<span class="fbadge">running</span>',
                   '<span class="fbadge">stopped</span>',
                   'stopped frame state badge')
        pre = sub1(pre, CANCEL_ENABLED, CANCEL_DISABLED,
                   'stopped frame Cancel')
        rows_html = sub1(rows_html, BUILD_RUNNING, BUILD_FAILED,
                         'stopped frame Build')
    pre = sub1(pre, 'width:640px;height:1260px',
               'width:640px;height:%dpx' % STAGE_HEIGHT,
               'frame height')
    out = pre + rows_html + wrapper_open + history_box(rows) + grid + (
        CROPPED_TAIL)
    assert out.startswith(
        '<div class="stage"><div class="app uni has-side collapsed" '
        'style="width:640px;height:%dpx">' % STAGE_HEIGHT)
    assert out.endswith('</div>')
    assert out.count('<div') == out.count('</div>'), (
        out.count('<div'), out.count('</div>'))
    assert imbalance(out) == (0, 0), imbalance(out)
    assert out.count('Restart history') == 2, out.count('Restart history')
    assert out.count('role="region" aria-label="Restart history"') == 1
    assert out.count('<ol style="margin:6px 0 0;') == 1
    assert 'class="t8r' not in out and '>Report<' not in out
    assert '>Ledger<' not in out and 'What happened' not in out
    return out


STAGES = {
    RESUMED_ID: build_stage(ROWS_RESUMED, stopped=False),
    STOPPED_ID: build_stage(ROWS_STOPPED, stopped=True),
}


def build_section(sid, h2, cap, stage):
    out = ('<section id="%s"><h2>%s</h2><p>%s</p>%s</section>'
           % (sid, h2, cap, stage))
    assert out.count('<section id="%s">' % sid) == 1
    assert out.count('id="%s"' % sid) == 1
    assert out.count(PIN) == 1, (sid, out.count(PIN))
    assert out.count('</h2>') == 1
    assert out.count('</p>') == 1
    assert imbalance(out) == (0, 0), (sid, imbalance(out))
    return out


EXPECTED = {
    RESUMED_ID: build_section(
        RESUMED_ID, H2_RESUMED, add_pin(CAP_RESUMED, RESUMED_ID),
        STAGES[RESUMED_ID]),
    STOPPED_ID: build_section(
        STOPPED_ID, H2_STOPPED, add_pin(CAP_STOPPED, STOPPED_ID),
        STAGES[STOPPED_ID]),
}
EXPECTED_CAPS = {
    sid: caption_of(EXPECTED[sid], sid)[2] for sid in TARGET_IDS}

# The detail caption only gains one clause and the pin; its picture is untouched.
detail_cap = old_caps[DETAIL_ID]
if DETAIL_OLD_CLAUSE in detail_cap:
    detail_expected_cap = sub1(
        detail_cap, DETAIL_OLD_CLAUSE, DETAIL_NEW_CLAUSE,
        'kc8-resumed-detail Restart history clause')
    detail_expected_cap = sub1(
        detail_expected_cap, DETAIL_OLD_NOTE, DETAIL_NEW_NOTE,
        'kc8-resumed-detail note-box wording')
    detail_expected_cap = add_pin(detail_expected_cap, DETAIL_ID)
elif DETAIL_NEW_CLAUSE in detail_cap:
    assert detail_cap.count(PIN) == 1, (
        'kc8-resumed-detail has the new clause but not the pin')
    assert detail_cap.endswith(PIN_SENTENCE), 'detail pin is not last'
    detail_expected_cap = detail_cap
else:
    missing('crew', DETAIL_ID, detail_cap,
            'old or new Restart history clause', DETAIL_NEW_CLAUSE, 0)
if detail_cap == detail_expected_cap:
    DETAIL_EXPECTED = detail_sec
else:
    DETAIL_EXPECTED = set_caption(
        detail_sec, DETAIL_ID, detail_cap, detail_expected_cap)

# Have the three changed frames already been applied?
applied = {
    sid: (old_crew[sid] == EXPECTED[sid]
          and old_caps[sid] == EXPECTED_CAPS[sid])
    for sid in TARGET_IDS}
detail_applied = detail_sec == DETAIL_EXPECTED
APPLIED = all(applied.values()) and detail_applied
PARTIAL = any(applied.values()) or detail_applied

print('Pass 261 state: %d/%d target frames applied; detail caption %s'
      % (sum(applied.values()), len(TARGET_IDS),
         'applied' if detail_applied else 'old'))

if PARTIAL and not APPLIED:
    _sid = next((s for s in TARGET_IDS if not applied[s]), DETAIL_ID)
    missing('crew', _sid, old_caps[_sid],
            'all three frames old or all already applied',
            'fully old or fully applied', 0)

if APPLIED:
    assert crew_before.count(PIN) == len(CHANGED_IDS), (
        crew_before.count(PIN))
    assert crew_before.count(PIN_SENTENCE) == len(CHANGED_IDS)
    assert page1_before.count(PIN) == 0
    assert page2_before.count(PIN) == 0
    assert crew_before.count(OLD_H2_RESUMED) == 0
    assert crew_before.count(OLD_H2_STOPPED) == 0
    assert crew_before.count('<h2>%s</h2>' % H2_RESUMED) == 1
    assert crew_before.count('<h2>%s</h2>' % H2_STOPPED) == 1
    for _sid in TARGET_IDS:
        assert read_section(crew_before, _sid).count(OLD_STAGE_REPORT) == 0
        assert read_section(crew_before, _sid).count(OLD_STAGE_TABLE) == 0
    assert crew_before.count(
        'style="width:640px;height:%dpx">' % STAGE_HEIGHT) == 2
    assert crew_before.count('Restart history</h3>') == 2
    assert crew_before.count('role="region" aria-label="Restart history"') == 2
    assert crew_before.count('14:21</time>') == 2
    assert crew_before.count('14:22</time>') == 1
    assert crew_before.count('14:34</time>') == 1
    for _sid in CHANGED_IDS:
        _sec = read_section(crew_before, _sid)
        _cap = caption_of(_sec, _sid)[2]
        assert _cap == (
            detail_expected_cap if _sid == DETAIL_ID
            else EXPECTED_CAPS[_sid]), _sid
        assert _cap.count(PIN) == 1, _sid
        assert _cap.endswith(PIN_SENTENCE), _sid
    assert DETAIL_OLD_CLAUSE not in crew_before
    assert DETAIL_NEW_CLAUSE in crew_before
    assert DETAIL_OLD_NOTE not in crew_before
    assert 'the note alone' not in read_section(crew_before, DETAIL_ID)
    for _sid in TARGET_IDS:
        _target = read_section(crew_before, _sid)
        for _stale in (STALE_WEB, STALE_INTENT, STALE_WHO, STALE_KEPT,
                       STALE_LEDGER_KEEPS, STALE_STOP_HALF):
            assert _target.count(_stale) == 0, (_sid, _stale[:60])
    assert duplicate_ids(crew_before) == {}
    assert duplicate_ids(page1_before) == dups1_before
    assert duplicate_ids(page2_before) == {}
    assert imbalance(crew_before) == crew_imbalance_before
    assert imbalance(page1_before) == (0, 0)
    assert imbalance(page2_before) == (0, 0)
    assert sha256(page1_bytes) == page1_sha
    assert sha256(page2_bytes) == page2_sha
    print('already applied: crew page carries the pass-261 edits; nothing '
          'written')
    print('changed crew ids already present: %s' % ', '.join(CHANGED_IDS))
    print('pins already present: crew %d, page 1 0, page 2 0'
          % len(CHANGED_IDS))
    print('page 1 bytes: %d (unchanged; sha256 %s)'
          % (page1_len, page1_sha))
    print('page 2 bytes: %d (unchanged; sha256 %s)'
          % (page2_len, page2_sha))
    print('crew bytes: %d (unchanged)' % crew_len)
    print('counts asserted: page 1 sections %d; page 2 sections %d; crew '
          'sections %d; changed ids %d; history boxes 2; restart rows 4; '
          'duplicate ids page 1 %s, page 2 %s, crew %s'
          % (EXPECTED_P1_SECTIONS, EXPECTED_P2_SECTIONS,
             EXPECTED_CREW_SECTIONS, len(CHANGED_IDS), dups1_before,
             duplicate_ids(page2_before), duplicate_ids(crew_before)))
    page1_size_guard(page1_len, 'already applied')
    for _sid in TARGET_IDS:
        _sec = read_section(crew_before, _sid)
        print('%s final caption: %s'
              % (_sid, caption_of(_sec, _sid)[2]))
        print('%s final stage text: %s' % (_sid, pad_text(_sec)))
    scan_other_frames(crew_before, 'crew-designs.html', set(CHANGED_IDS))
    for _path in sorted(glob.glob(os.path.join(
            ARTIFACTS, 'engineer-designs*.html'))):
        scan_other_frames(read_text(_path), os.path.basename(_path), set())
    sys.exit(0)

# ---------------------------------------------------------------------------
# Old state: exact preflight. Every target frame is read; a missing string
# prints that frame's caption and exits 1 without writing.
assert crew_before.count(PIN) == 0, crew_before.count(PIN)
assert page1_before.count(PIN) == 0
assert page2_before.count(PIN) == 0
for _sid in CHANGED_IDS:
    if old_caps[_sid].count(PIN) or old_crew[_sid].count(PIN):
        missing('crew', _sid, old_caps[_sid],
                'pass-261 pin before the edit', 0,
                old_crew[_sid].count(PIN))

for _sid in TARGET_IDS:
    _sec = old_crew[_sid]
    _cap = old_caps[_sid]
    _h2 = OLD_H2_RESUMED if _sid == RESUMED_ID else OLD_H2_STOPPED
    if first_word(_cap) != 'Planned':
        missing('crew', _sid, _cap, 'Planned caption first word', 'Planned',
                first_word(_cap))
    require(_sec, _h2, 'crew', _sid, _cap, 'old h2 title')
    require(_sec, OLD_STAGE_APP, 'crew', _sid, _cap, 'old report stage')
    require(_sec, OLD_STAGE_REPORT, 'crew', _sid, _cap,
            'old Report > Ledger crumb')
    require(_sec, OLD_STAGE_TABLE, 'crew', _sid, _cap,
            'old Time/Who/What/Notes table head')
    require(_cap, SERVICE, 'crew', _sid, _cap, 'service-resume sentence')
    require(_cap, STALE_WEB, 'crew', _sid, _cap, 'stale no-web-ledger sentence')
    require(_cap, STALE_KEPT, 'crew', _sid, _cap,
            'stale Kept Planned sentence')
    if _sid == RESUMED_ID:
        require(_cap, STALE_INTENT, 'crew', _sid, _cap,
                'stale Report-page design-intent sentence')
        require(_cap, STALE_WHO, 'crew', _sid, _cap,
                'stale Crew author sentence')
        require(_cap, 'The task' + RSQ + 's story in the ledger, in order',
                'crew', _sid, _cap, 'old ledger-story sentence')
    else:
        require(_cap, STALE_LEDGER_KEEPS, 'crew', _sid, _cap,
                'stale ledger-keeps sentence')
        require(_cap, STALE_STOP_HALF, 'crew', _sid, _cap,
                'stale stop-sentence Planned clause')
        require(_cap, 'The same task after a second worker death',
                'crew', _sid, _cap, 'old second-death story sentence')
    if _cap.count(PIN):
        missing('crew', _sid, _cap, 'pin before the edit', 0,
                _cap.count(PIN))
    if 'style="width:640px;height:' in _sec:
        missing('crew', _sid, _cap, 'task-zoom stage before the edit', 0,
                _sec.count('style="width:640px;height:'))

# The detail caption has the old clause and no pin.
require(detail_cap, DETAIL_OLD_CLAUSE, 'crew', DETAIL_ID, detail_cap,
        'old note-alone clause')
require(detail_cap, DETAIL_OLD_NOTE, 'crew', DETAIL_ID, detail_cap,
        'old note-box wording')
assert detail_cap.count(PIN) == 0

# ---------------------------------------------------------------------------
# Edits.
new_crew = {
    RESUMED_ID: EXPECTED[RESUMED_ID],
    STOPPED_ID: EXPECTED[STOPPED_ID],
    DETAIL_ID: DETAIL_EXPECTED,
}
for _sid in CHANGED_IDS:
    print('crew %s: %d -> %d bytes (%s)'
          % (_sid, blen(old_crew[_sid]), blen(new_crew[_sid]),
             'stage and caption redrawn' if _sid in TARGET_IDS
             else 'caption clause and pin'))

crew_after = crew_before
for _sid in CHANGED_IDS:
    crew_after = sub1(crew_after, old_crew[_sid], new_crew[_sid],
                      'crew ' + _sid)
assert crew_after != crew_before
assert section_ids(crew_after) == ids_crew_before, (
    'crew section ids or order changed')
assert crew_after.count('<section id=') == EXPECTED_CREW_SECTIONS
assert crew_after.count('<section') == crew_after.count('</section>')
assert id_attributes(crew_after) == ids_crew_attrs_before, (
    'crew id attributes changed or duplicated')
assert duplicate_ids(crew_after) == {}, duplicate_ids(crew_after)
assert imbalance(crew_after) == crew_imbalance_before, (
    'crew page balance changed', crew_imbalance_before,
    imbalance(crew_after))

_crew_pieces = [('crew ' + sid, new_crew[sid]) for sid in CHANGED_IDS]
_crew_old_pieces = [('crew ' + sid, old_crew[sid]) for sid in CHANGED_IDS]
assert outside_chunks(crew_after, _crew_pieces) == outside_chunks(
    crew_before, _crew_old_pieces), (
    'crew bytes outside the target sections changed')
_reverted = crew_after
for _sid in reversed(CHANGED_IDS):
    _reverted = sub1(_reverted, new_crew[_sid], old_crew[_sid],
                     'reverse crew ' + _sid)
assert _reverted == crew_before, 'crew changed outside the target sections'
assert crew_before.count('\n') == crew_after.count('\n'), (
    'crew newline count changed')
assert crew_before.count('\r') == crew_after.count('\r'), (
    'crew carriage-return count changed')
assert crew_before.endswith('\n') == crew_after.endswith('\n'), (
    'crew trailing newline changed')

# Page 1 and page 2 are not edited: prove them byte for byte.
assert page1_before.count(PIN) == 0
assert page2_before.count(PIN) == 0
assert imbalance(page1_before) == (0, 0)
assert imbalance(page2_before) == (0, 0)
assert duplicate_ids(page2_before) == {}
assert duplicate_ids(page1_before) == dups1_before
assert sha256(page1_bytes) == page1_sha
assert sha256(page2_bytes) == page2_sha

# Exact content counts after the edits.
assert crew_after.count(PIN) == len(CHANGED_IDS), crew_after.count(PIN)
assert crew_after.count(PIN_SENTENCE) == len(CHANGED_IDS)
assert crew_after.count(OLD_H2_RESUMED) == 0
assert crew_after.count(OLD_H2_STOPPED) == 0
assert crew_after.count('<h2>%s</h2>' % H2_RESUMED) == 1
assert crew_after.count('<h2>%s</h2>' % H2_STOPPED) == 1
for _sid in TARGET_IDS:
    assert read_section(crew_after, _sid).count(OLD_STAGE_REPORT) == 0
    assert read_section(crew_after, _sid).count(OLD_STAGE_TABLE) == 0
assert crew_after.count(
    'style="width:640px;height:%dpx">' % STAGE_HEIGHT) == 2
assert crew_after.count(
    '<div class="app uni has-side collapsed" style="width:640px;height:1260px">'
) == 1, 'kc8-resumed-detail stage height changed'
assert crew_after.count('role="region" aria-label="Restart history"') == 2
assert crew_after.count('>Restart history</h3>') == 2
assert crew_after.count('14:21</time>') == 2
assert crew_after.count('14:22</time>') == 1
assert crew_after.count('14:34</time>') == 1
assert crew_after.count(
    'Resumed after a restart from round 3.</span>') >= 2
assert crew_after.count(
    '13 min of downtime not counted.</span>') == 1
assert crew_after.count(
    'Stopped after a second restart. A task resumes once.</span>') == 1
assert crew_after.count('aria-label="Restart history"') == 2
assert crew_after.count('class="t8r') == crew_before.count('class="t8r') - (
    sum(old_crew[s].count('class="t8r') for s in TARGET_IDS))
assert DETAIL_OLD_CLAUSE not in crew_after
assert DETAIL_NEW_CLAUSE in crew_after
assert DETAIL_OLD_NOTE not in crew_after
assert 'the note alone' not in read_section(crew_after, DETAIL_ID)
for _sid in TARGET_IDS:
    _target = read_section(crew_after, _sid)
    for _stale in (STALE_WEB, STALE_INTENT, STALE_WHO, STALE_KEPT,
                   STALE_LEDGER_KEEPS, STALE_STOP_HALF):
        assert _target.count(_stale) == 0, (_sid, _stale[:60])
assert CAP_RESUMED.count('Planned') == 1
assert CAP_STOPPED.count('Planned') == 1
for _sid in CHANGED_IDS:
    _sec = read_section(crew_after, _sid)
    _cap = caption_of(_sec, _sid)[2]
    assert _cap.count(PIN) == 1, _sid
    assert _cap.endswith(PIN_SENTENCE), _sid
    assert imbalance(_sec) == (0, 0), (_sid, imbalance(_sec))
    assert _cap == new_crew[_sid][new_crew[_sid].index(
        '<p>') + 3:new_crew[_sid].index('</p>')], _sid

for _sid in TARGET_IDS:
    _sec = read_section(crew_after, _sid)
    _stage = stage_text(_sec)
    assert _stage.count('<div class="fsm c"') == 1
    assert _stage.split('<div class="fsm c"')[1].count('<div class="row"') == 10
    assert _stage.count('Restart history') == 2
    assert _stage.count('Brief</b>') == 2
    assert _stage.count('Route</b>') == 2
    assert 'Findings' not in _stage
    if _sid == RESUMED_ID:
        assert 'Build</b><span class="n"><span class="st info">' in _stage
        assert 'Running</span></span></div>' in _stage
        assert '>Cancel</span>' in _stage
        assert '>stopped</span>' not in _stage
        assert '14:22</time>' in _stage
    else:
        assert 'Build</b><span class="n"><span class="st err">' in _stage
        assert 'Failed</span></span></div>' in _stage
        assert 'aria-disabled="true" style="height:26px;padding:0 10px;' \
               'color:var(--t3)">Cancel</span>' in _stage
        assert '>stopped</span>' in _stage
        assert '14:34</time>' in _stage
    assert _stage.count('Findings') == 0

crew_after_bytes = crew_after.encode('utf-8')
crew_after_len = len(crew_after_bytes)
crew_delta = crew_after_len - crew_len
assert crew_delta == sum(
    blen(new_crew[sid]) - blen(old_crew[sid]) for sid in CHANGED_IDS), (
        crew_delta)
crew_after_sha = sha256(crew_after_bytes)

# ---------------------------------------------------------------------------
# Report before writing (the dry run uses the same numbers).
print()
print('changed crew ids: %s' % ', '.join(CHANGED_IDS))
print('target frames redrawn: %s' % ', '.join(TARGET_IDS))
print('detail frame caption-only: %s' % DETAIL_ID)
print('stage height: %d px; computed worst-case content: %.1f px '
      '(%.1f px spare); the Restart history box is %.2f px and adds '
      '%.2f px with its gap'
      % (STAGE_HEIGHT, CONTENT, STAGE_HEIGHT - CONTENT, HISTORY,
         HISTORY + 12))
print('restart rows: %s; %s'
      % (' / '.join('%s %s' % r for r in ROWS_RESUMED),
         ' / '.join('%s %s' % r for r in ROWS_STOPPED)))
print('pins: crew %d, page 1 0, page 2 0' % len(CHANGED_IDS))
print('page 1 bytes: %d (unchanged; sha256 %s)'
      % (page1_len, page1_sha))
print('page 2 bytes: %d (unchanged; sha256 %s)'
      % (page2_len, page2_sha))
print('crew bytes: %d -> %d (%+d)'
      % (crew_len, crew_after_len, crew_delta))
print('crew sha256: %s -> %s' % (crew_sha, crew_after_sha))
print('counts asserted: page 1 sections %d; page 2 sections %d; crew '
      'sections %d; changed ids %d; pins %d; h2 titles 2; history boxes 2; '
      'restart rows 4; stage rows 20 (10 per frame); duplicate ids page 1 '
      '%s, page 2 %s, crew %s'
      % (EXPECTED_P1_SECTIONS, EXPECTED_P2_SECTIONS,
         EXPECTED_CREW_SECTIONS, len(CHANGED_IDS), len(CHANGED_IDS),
         dups1_before, duplicate_ids(page2_before),
         duplicate_ids(crew_after)))
print('unmatched exact strings: none')

scan_other_frames(crew_after, 'crew-designs.html', set(CHANGED_IDS))
for _path in sorted(glob.glob(os.path.join(
        ARTIFACTS, 'engineer-designs*.html'))):
    scan_other_frames(read_text(_path), os.path.basename(_path), set())

for _sid in TARGET_IDS:
    _sec = read_section(crew_after, _sid)
    print('%s final caption: %s' % (_sid, caption_of(_sec, _sid)[2]))
    print('%s final stage text: %s' % (_sid, pad_text(_sec)))
print('%s final caption: %s'
      % (DETAIL_ID, caption_of(read_section(crew_after, DETAIL_ID),
                               DETAIL_ID)[2]))

# ---------------------------------------------------------------------------
# Write, or prove nothing moved on a dry run.
if DRY:
    print('dry run: nothing written')
    assert read_bytes(READ_CREW) == crew_bytes, 'crew page changed on a dry run'
    assert read_bytes(READ1) == page1_bytes, 'page 1 changed on a dry run'
    assert read_bytes(READ2) == page2_bytes, 'page 2 changed on a dry run'
    page1_size_guard(page1_len, 'dry run (not written)')
else:
    write_text(WRITE_CREW, crew_after)
    _written_size = os.path.getsize(WRITE_CREW)
    assert _written_size == crew_after_len, (_written_size, crew_after_len)
    page1_size_guard(page1_len, 'after write (page 1 not written)')
    print('crew page updated: %s' % WRITE_CREW)
    print('page 1 not written: %s' % READ1)
    print('page 2 not written: %s' % READ2)
    assert read_bytes(WRITE_CREW) == crew_after_bytes, (
        'crew page did not write back')
    assert read_bytes(READ1) == page1_bytes, (
        'page 1 changed although not edited')
    assert read_bytes(READ2) == page2_bytes, (
        'page 2 changed although not edited')
    assert sha256(read_bytes(WRITE_CREW)) == crew_after_sha
    assert sha256(read_bytes(READ1)) == page1_sha
    assert sha256(read_bytes(READ2)) == page2_sha
    print('crew size on disk: %d bytes' % os.path.getsize(WRITE_CREW))
    print('page 1 size on disk: %d bytes (unchanged)'
          % os.path.getsize(READ1))
    print('page 2 size on disk: %d bytes (unchanged)'
          % os.path.getsize(READ2))
    print('second run: the three captions will print "already applied" and '
          'write nothing')
