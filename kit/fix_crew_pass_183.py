"""Crew pass 183: the 13 kc4-low-disk-* frames re-judged against the merged disk guard (origin/main 7bf761bcb; git show only, HEAD of repo/orbyn-engineering never moved; tests read, not run).

App read:
  service  crates/orbyn-core/src/crew/start.rs (low_disk_reason, free_text, refuse_low_disk before anything is stored), crew/tests/disk.rs, crew/tests/starts.rs, settings/preferences.rs (crew_min_free_gb, tests),
           crew/background_start.rs + crew/tests/background_start.rs, crew/tests/background_watch.rs, routes/crew_background_tests.rs, crew/watch.rs (the generic disk_low sentence),
           crates/orbyn-contracts crew/common.rs (CrewError: code, free_bytes, floor_gb), crew/flow_board.rs (FlowCard), crew/needs_you.rs (NeedsYouItem).
  web      features/crew/autopilot/approvals/CrewDiskFloor.tsx + .test.tsx + crewDiskFloor.css, CrewSettings.tsx, backgroundModel.ts + background.test.tsx, Background.tsx,
           features/crew/needsyou/{assemble.ts, NeedsYou.tsx, couldNotStart.test.tsx}, features/crew/{tool.ts, tool.test.ts, thread/CrewToolBlock.tsx, thread/crewTool.css},
           features/thread/trail/{ToolTrail.tsx, ToolTrail.test.tsx, blocks/Block.tsx}, web/mock/board.ts.

Judgement (Beta only where the web draws it and a named web test covers it; else Planned with a pill on the unbuilt part):
  Beta (10): kc4-low-disk-lead-thread, -background-run, -floor-setting, -floor-error-empty, -floor-error-text, -floor-error-zero, -floor-error-large, -floor-saved, -floor-save-failed, -floor-narrow.
  Planned (3): kc4-low-disk-task-row, -task-row-mb, -task-row-narrow. The web draws the row and tests it, but only from three optional board-card fields (code, free_bytes, floor_gb) that no service type
       carries: the guard refuses before a task is stored, so no card exists, and FlowCard and NeedsYouItem have no such fields. Only web/mock/board.ts puts them on a card.
Pictures: the Planned pill of a Beta frame goes (page header, Recent runs header, tool row, floor title); the floor field is drawn as CrewDiskFloor.css draws it (64 px, sunken, no border, no invalid border,
  no check icon on Saved); the three Planned frames move the pill from the Crew page header to the row (the Crew page and the Inbox are built). Their titles gain " (Planned)".
Executed by crew.py (exec in its namespace, LAST, after pass 182). Idempotent: a second exec finds the mark "Pass 183 note." and changes nothing.
Alone: python3 kit/fix_crew_pass_183.py
"""
import os as _os
import re as _re
from html.parser import HTMLParser as _HP183

if 'SECTIONS' not in globals():
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_SHA183 = '7bf761bcb'
_MARK183 = 'Pass 183 note.'
_ROW183, _MB183, _NARROW183 = 'kc4-low-disk-task-row', 'kc4-low-disk-task-row-mb', 'kc4-low-disk-task-row-narrow'
_THREAD183, _BG183 = 'kc4-low-disk-lead-thread', 'kc4-low-disk-background-run'
_F_SET183, _F_EMPTY183, _F_TEXT183, _F_ZERO183, _F_LARGE183, _F_SAVED183, _F_FAILED183, _F_NARROW183 = (
    'kc4-low-disk-floor-setting', 'kc4-low-disk-floor-error-empty', 'kc4-low-disk-floor-error-text', 'kc4-low-disk-floor-error-zero',
    'kc4-low-disk-floor-error-large', 'kc4-low-disk-floor-saved', 'kc4-low-disk-floor-save-failed', 'kc4-low-disk-floor-narrow')
_PLANNED183 = [_ROW183, _MB183, _NARROW183]
_FLOORS183 = [_F_SET183, _F_EMPTY183, _F_TEXT183, _F_ZERO183, _F_LARGE183, _F_SAVED183, _F_FAILED183, _F_NARROW183]
_BETA183 = [_THREAD183, _BG183] + _FLOORS183
_ALL183 = _PLANNED183 + _BETA183
_PRE183 = list(SECTIONS)
_IDS183 = [s[1] for s in _PRE183]


class _Bal183(_HP183):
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


def _sub183(s, old, new, count=1):
    n = s.count(old)
    assert n == count, ('pass183: replace count', n, count, old[:110])
    return s.replace(old, new)


def _idx183(i):
    hits = [k for k, s in enumerate(SECTIONS) if s[1] == i]
    assert len(hits) == 1, ('pass183: frame not found once', i, len(hits))
    return hits[0]


def _check_caption183(i, c):
    assert '<' not in c and '>' not in c, ('pass183: raw angle bracket in the caption', i)
    assert '—' not in c, ('pass183: em dash in the caption', i)
    assert c.count(_MARK183) == 1, ('pass183: the mark', i)


# ------------------------------------------------------------------ pictures
_OLD_PILL183 = '<span class="cwpv" title="Planned: not built in the beta">Planned</span>'
_T_ROW183 = ('Planned: no service route sends a disk refusal as a card. The guard refuses before anything is stored, so no task exists to carry it, '
             'and a board card has no code, free_bytes or floor_gb. Only the web mock does.')
_ROWPILL183 = '<span class="cwpv" title="' + _T_ROW183 + '" style="margin-left:0;flex:none;white-space:nowrap">Planned</span>'
_HDR_OLD183 = 'Crew<span class="cwpv">Preview</span>' + _OLD_PILL183 + '</h3>'
_HDR_NEW183 = 'Crew<span class="cwpv">Preview</span></h3>'
_KIND_OLD183 = '<b>Could not start</b>'
_KIND_NEW183 = '<div style="display:flex;align-items:center;gap:8px"><b>Could not start</b>' + _ROWPILL183 + '</div>'

_INP_OLD183 = ('display:inline-flex;align-items:center;height:30px;box-sizing:border-box;width:84px;padding:0 10px;border:1px solid var(--line2);border-radius:9px;'
               'background:var(--main);color:var(--t1);font-family:var(--mono);font-size:12.5px;white-space:nowrap')
# CrewDiskFloor.css: .crew-floor-field is 64 x 28, no border, radius 8, the sunken tone, 12 px, text right-aligned, the placeholder left-aligned.
_INP_NEW183 = ('display:inline-flex;align-items:center;justify-content:flex-end;height:28px;box-sizing:border-box;width:64px;padding:0 8px;border-radius:8px;'
               'background:var(--raise);color:var(--t1);font-size:12px;white-space:nowrap')
_INV_OLD183 = ';border-color:var(--red);box-shadow:inset 0 0 0 1px var(--red)'
_LABEL_OLD183 = 'aria-label="Free disk space Crew needs, in GB"'
_LABEL_NEW183 = 'aria-label="Free disk space Crew needs"'
_PH_OLD183 = '<span style="color:var(--t3)">Enter GB</span>'
_PH_NEW183 = '<span style="color:var(--t3);margin-right:auto">Enter GB</span>'
_SAVED_OLD183 = ('<span role="status" style="display:inline-flex;align-items:center;gap:5px;color:var(--green);font-size:12px">'
                 '<svg class="ic sm" aria-hidden="true"><use href="#i-check"/></svg>Saved</span>')
_SAVED_NEW183 = '<span role="status" style="color:var(--green);font-size:12px">Saved</span>'
_TITLE_PILL183 = '<span class="cwpv" style="margin-left:8px" title="Planned: not built in the beta">Planned</span>'
_TOOL_PILL183 = '<span class="fail" style="font-weight:400">Not started</span>' + _OLD_PILL183
_RECENT_PILL183 = '<span class="cwpv">Preview</span>' + _OLD_PILL183 + '</div><div class="cllist">'

# ------------------------------------------------------------------ shared sentences of the captions
_APP183 = ('App read at origin/main ' + _SHA183 + ' (git show only, the app checkout never moved; tests read, not run). ')
_SOURCE183 = (' Source: Kiro Crew docs, reviewed for ideas, nothing copied; plan row KC4 (docs/crew.md “Kiro Crew features”) and parity row M24 (docs/parity.md). Sample data: names, times and sizes are examples.')
_GUARD183 = ('The guard (crates/orbyn-core/src/crew/start.rs refuse_low_disk) reads the free space of the volume that holds the lead thread’s folder before anything is stored, routed or started, and refuses when it is under the floor '
             '(5 GB by default, whole GB from 1 to 500, the preference crew_min_free_gb). It is a refusal only: it deletes, prunes and moves nothing. A volume whose free space cannot be read never blocks a start '
             '(crew/tests/disk.rs an_unreadable_volume_never_blocks), and a volume at exactly the floor starts (a_volume_with_free_space_equal_to_the_floor_starts). ')
_FIGURES183 = ('Where the figures are: the sentence with the free space and the floor is in the lead’s tool answer (code disk_low with free_bytes, floor_gb and the message) and in a not-started run’s review_reason. '
               'No board card or needs-you item carries them, and a watch’s change row keeps only the code disk_low and reads the generic “Not started: not enough free space. Free space and try again.” '
               '(crates/orbyn-core/src/crew/watch.rs; frame watch-could-not-start-reasons). ')
_SENTENCE183 = '“Not started: 3.1 GB free, Crew needs 5 GB. Free space and try again.”'
_MBTESTS183 = ('free space is written in GB to one decimal, rounded down, from 1 GB up, and in whole MB below 1 GB (crates/orbyn-core/src/crew/tests/disk.rs free_space_is_written_as_whole_mebibytes_or_tenths_of_a_gibibyte: '
               '3.1 GB, 1.0 GB, 640 MB, 1023 MB; web/src/features/crew/tool.test.ts “writes GiB to one decimal, rounded down, and whole MiB below a GiB”). ')

# ------------------------------------------------------------------ the three Planned captions
_ROWWHY183 = (
    'Web built and tested, the service does not send it, so Planned. What the web draws: the Needs you row of a task that could not start for low disk, read from three optional fields of a board card (code disk_low, free_bytes, floor_gb): '
    'the bold kind “Could not start”, “Task NAME · engine”, the sentence written from the numbers, the muted line “No worker ran. Nothing was removed to make room.” and Dismiss only, because Retry on another engine does not help a full disk '
    '(web/src/features/crew/needsyou/assemble.ts couldNotStartItems, NeedsYou.tsx NeedsRow and NeedsCard; web/src/features/crew/needsyou/couldNotStart.test.tsx, describe “a task refused for low disk”: “writes the disk sentence from the numbers, not from the reason, '
    'with the muted line and Dismiss only”, “writes free space in whole MB below 1 GB and the floor in whole GB”, “keeps the reason and Retry for every other code”, “draws Dismiss only on the narrow card, and no engine line”, '
    '“writes the disk sentence for a disk_low row in the inbox, with the muted line and Dismiss only”). '
    'Why it is Planned: nothing in the service produces that row. The guard refuses before anything is stored, so a refused start leaves no task, no lease and no worker '
    '(crew/tests/starts.rs a_start_under_the_disk_floor_is_refused_with_the_free_space asserts the code, both numbers, the sentence and that nothing was started), and with no task there is no could-not-start card. '
    'FlowCard (crates/orbyn-contracts/src/crew/flow_board.rs) and NeedsYouItem (crew/needs_you.rs) have no code, free_bytes or floor_gb; only CrewError carries them. The only source of the three fields is the web mock '
    '(web/mock/board.ts, scenario crew-could-not-start-disk), which the tests read. A could-not-start card that does exist (a route refusal after the task is stored, crew/tests/flow_board.rs a_could_not_start_card_carries_its_own_refusal) '
    'carries that refusal’s own scrubbed sentence, never the disk one, and keeps Retry on another engine. The refusal reaches a person in the lead’s tool answer (kc4-low-disk-lead-thread) and in a background run’s row (kc4-low-disk-background-run), both Beta. ')

_ROW_D = (
    _ROWWHY183 + 'This frame: two tasks the lead tried to start on a volume with 3.1 GB free; each row says the same sentence and offers Dismiss only. '
    'The Planned pill moved from the Crew page header to the row: the Crew page and the Inbox are built, the row’s source is not. ' + _GUARD183 + _FIGURES183 +
    'This corrects the pass 181 note, which listed the Could-not-start task row among the places the service keeps the figures. ' + _MARK183 + ' ' + _APP183 + 'Rulings applied in pass 144.' + _SOURCE183)

_MB_D = (
    _ROWWHY183 + 'This frame: the same row when less than 1 GB is free; ' + _MBTESTS183 +
    'The row’s words do not otherwise change: “Not started: 640 MB free, Crew needs 5 GB. Free space and try again.” (couldNotStart.test.tsx “writes free space in whole MB below 1 GB and the floor in whole GB”), the muted line, Dismiss only. '
    'The Planned pill moved from the Crew page header to the row. ' + _FIGURES183 + 'This corrects the pass 181 note on the task row. ' + _MARK183 + ' ' + _APP183 + _SOURCE183)

_NARROW_D = (
    _ROWWHY183 + 'This frame: the same refusal as a card in the 320 px panel (NeedsCard): the kind line “Could not start” with the Planned pill, the task’s name as the title, the sentence, the muted line and Dismiss, '
    'and no engine line (couldNotStart.test.tsx “reads kind, the task’s name as the title, then the reason, and never the engine in the name’s place”). The app draws the muted line in the kind line’s own type (class ny-k); the frame keeps the muted line style. '
    'The text wraps and nothing is cut. ' + _FIGURES183 + 'This corrects the pass 181 note on the task row. ' + _MARK183 + ' ' + _APP183 + _SOURCE183)

# ------------------------------------------------------------------ the thread and the background run (Beta)
_THREAD_D = (
    'Beta: built in the web and the service, and tested (read at origin/main ' + _SHA183 + '). ' + _GUARD183 +
    'Where the refusal appears: the lead calls crew_start, the service refuses with the code disk_low, free_bytes, floor_gb and the sentence ' + _SENTENCE183 + ' '
    '(crew/tests/starts.rs a_start_under_the_disk_floor_is_refused_with_the_free_space asserts all four, that nothing was started, and the same refusal at 640 MB; crew/tests/disk.rs a_volume_below_the_floor_is_refused_with_its_free_space). '
    'The thread draws the call as the row “Start task: ” and the task’s outcome, with the failed mark and the chip “Not started”, and the sentence under it once the row is opened; the frame draws it opened '
    '(web/src/features/thread/trail/ToolTrail.tsx, blocks/Block.tsx, web/src/features/crew/thread/CrewToolBlock.tsx, crewTool.css). The web writes the sentence from free_bytes and floor_gb and never reads the answer’s message, '
    'so an empty or different message still reads as the disk sentence (tool.ts diskSentence; web/src/features/thread/trail/ToolTrail.test.tsx “draws a refused crew start as Start task, with Not started and the disk sentence from the numbers, never the answer’s sentence” '
    'and “still writes the disk sentence when a refused crew start’s own message is empty”; web/src/features/crew/tool.test.ts “reads the code and the numbers, never the sentence”). ' + _MBTESTS183 +
    'There is no task, no lease and no worker here. The lead’s own reply below it is an example of what a lead may say, not code-owned text; the composer is the ordinary one. '
    'No test passes a real service answer through the thread: the web tests build the answer by hand in the same shape the service test asserts. ' + _FIGURES183 + 'The earlier “Planned” pill on the row is removed. ' + _MARK183 + ' ' + _APP183 + _SOURCE183)

_BG_D = (
    'Beta: built in the web and the service, and tested (read at origin/main ' + _SHA183 + '). A background crew’s start was refused for low disk (the frame’s trigger: CI failed on main, 16:20). ' + _GUARD183 +
    'The service keeps the refusal as the crew’s history: one run, stopped, with no stop reason, reason_code disk_low and the sentence ' + _SENTENCE183 + ' as its review_reason, nothing spent, nobody waiting, no thread and no task, '
    'and an audit row crew.background.run.refused with the code (crates/orbyn-core/src/crew/tests/background_start.rs a_background_start_refused_for_low_disk_keeps_one_stopped_history_row, which also starts again with room and keeps both rows; '
    'crew/tests/background_watch.rs a_refused_start_for_low_disk_records_the_code_and_sentence: a watch’s firing keeps the same stopped run beside its change row; '
    'crates/orbynd/src/routes/crew_background_tests.rs a_not_started_run_reads_its_reason_code_over_http: GET /api/crew/background/{id}/runs sends reason_code and review_reason). The crew reads Idle because it never ran. The listener never retries: the next firing is a new event that the guard checks again. '
    'The page draws that run as one row of Recent runs in the same columns as any run: the crew, “Template: …”, what started it, the result and the state (web/src/features/crew/autopilot/approvals/backgroundModel.ts runRow and notStartedWordOf, Background.tsx). '
    'The result is the service’s sentence with the muted line “No worker ran. Nothing was removed to make room.” under it (the muted line is the web’s fixed words, not the service’s); the state is the amber chip “Not started · Disk”, not Failed, and the row has no turns or minutes. '
    'A stopped run with a reason code the page does not know keeps drawing as Stopped. When the service sends no sentence the row reads “Not started: Crew needs more free disk space. Free space and try again.” '
    'Tests: web/src/features/crew/autopilot/approvals/background.test.tsx, describe “A background start the disk guard refused (KC4, frame kc4-low-disk-background-run)”: “draws the refused start as Not started · Disk with the service’s sentence, and no spend”, '
    '“says Not started · Disk in the crew’s last-run cell, not 0 turns, 0 min”, “draws the design’s own sentence when the service sent none, above the muted line”, “keeps a stopped run with a reason code it does not know drawn as a stopped run”, “draws nothing of it until a run carries the code”. '
    'The figures stay here because the service gives them (review_reason). ' + _FIGURES183 + 'A run’s own page is drawn in background-run-detail (Planned). The earlier sentence that a refused firing writes only an audit row and no run row is stale and is removed, '
    'and so is the “Planned” pill on the Recent runs header (the “Preview” chip stays). ' + _MARK183 + ' ' + _APP183 + _SOURCE183)

# ------------------------------------------------------------------ the floor frames (Beta)
_FLOORHEAD183 = (
    'Beta: built in the web and the service, and tested (read at origin/main ' + _SHA183 + '). The row is “Free disk space Crew needs” in Settings › Crew (web/src/features/crew/autopilot/approvals/CrewDiskFloor.tsx, drawn by CrewSettings.tsx immediately before Worker provider; '
    'CrewDiskFloor.test.tsx “is a row of Settings › Crew, before Worker provider”): the help line, a plain text field with the unit GB and Save, no stepper. The value is the preference crew_min_free_gb, a whole number of GB from 1 to 500, default 5, device-only '
    '(crates/orbyn-core/src/settings/preferences.rs: a_crew_disk_floor_defaults_to_five_gigabytes, a_crew_disk_floor_is_whole_gigabytes_from_one_to_five_hundred, a_crew_disk_floor_cannot_be_cleared_and_a_change_is_audited, a_refused_batch_leaves_no_floor_change_in_the_audit_log). '
    'The guard reads it before every worker start (crew/tests/starts.rs a_start_under_the_disk_floor_is_refused_with_the_free_space) and only refuses; it deletes nothing to make room. '
    'A stored 0 from an old install now reads as 5, and the service refuses 0, 501, a fraction and a blank with the same sentence the page shows, so a value that got past the page would still be refused. '
    'As the app draws the field (crewDiskFloor.css): 64 px wide, the value right-aligned, no border, in the sunken tone, and no red border when the value is refused; the earlier bordered 84 px box in mono type is replaced. ')
_FLOORTAIL183 = (' Which Settings rows sit above this one is the page’s own business and is drawn as before; the frame keeps the older Digest and limit rows it always drew. '
                 'Whether a repo rule in .orbyn/crew.json may raise the floor is not decided. ' + _MARK183 + ' ' + _APP183 + 'Rulings applied in pass 144.' + _SOURCE183)
_FLOORREFUSE183 = (' The one sentence sits under the row (role alert), Save is off and nothing is sent: CrewDiskFloor.test.tsx “refuses %s (%s): the one sentence under the row and no write”, which runs the cases empty, five, 0, -2, 600, 5.5 and “5 GB”.')

_FLOOR_D = {
    _F_SET183: _FLOORHEAD183 + 'This frame: the stored default, 5, with Save off until the typed value is valid and differs from the stored one (“shows the stored default 5, the help line and a text field with GB and Save, with Planned gone”: the field is a text input with the placeholder “Enter GB”, and no “Planned” word is in the row).' + _FLOORTAIL183,
    _F_EMPTY183: _FLOORHEAD183 + 'This frame: nothing entered. The placeholder “Enter GB” shows, and the sentence “Enter a number from 1 to 500.” is under the row.' + _FLOORREFUSE183 + _FLOORTAIL183,
    _F_TEXT183: _FLOORHEAD183 + 'This frame: “five”, not a number. The same sentence, Save off, nothing sent. A comma or a unit typed into the box counts as text too (test case “5 GB”).' + _FLOORREFUSE183 + _FLOORTAIL183,
    _F_ZERO183: _FLOORHEAD183 + 'This frame: 0 (a negative value is refused the same way, test case “-2”). The same sentence, Save off, nothing sent. The service refuses 0 too, and an old install’s stored 0 no longer switches the guard off.' + _FLOORREFUSE183 + _FLOORTAIL183,
    _F_LARGE183: _FLOORHEAD183 + 'This frame: 600, above 500. The same sentence, Save off, nothing sent, the saved floor unchanged; a floor above 500 GB is refused, not clamped.' + _FLOORREFUSE183 + _FLOORTAIL183,
    _F_SAVED183: _FLOORHEAD183 + 'This frame: a valid value saved. The page writes one preference, crew_min_free_gb set to 8 (the test reads the PUT body and the person header), keeps 8 in the box, says “Saved” in green beside Save with no icon, and Save goes off; '
                 'the row shows the value, revision and catalog version the service answered. Test: “writes a valid whole number, keeps the typed value and says Saved with Save off”. The saved floor applies to the next start; a worker already running is never stopped by it. Each change is audited by the service (crew.disk_floor.set, with the new GB; a refused batch leaves none).' + _FLOORTAIL183,
    _F_FAILED183: _FLOORHEAD183 + 'This frame: the save could not reach the service. The typed value stays in the box, Save stays on so the person can try again, nothing says Saved and the floor is unchanged; the message under the row is the service’s own, word for word '
                  '(“keeps the typed value and Save on when the save fails, shows the service’s own words, and leaves the floor unchanged”). The sentence drawn, “Couldn’t reach the Orbyn service. The floor was not changed.”, is the one the test’s mocked failure carries; '
                  'the page shows whatever message the failure has.' + _FLOORTAIL183,
    _F_NARROW183: _FLOORHEAD183 + 'This frame: a window 640 px wide with the refused value 0. The control stays below the text and starts at the left edge: crewDiskFloor.css sets justify-content: flex-start on the control at 640 px and below. '
                  'No test measures that arrangement (the web tests run without layout), so the narrow layout is drawn from the stylesheet and is not asserted; the words, the refusal and the saving are the ones the other floor frames cover.' + _FLOORREFUSE183 + _FLOORTAIL183,
}

# ------------------------------------------------------------------ apply
_k183 = {i: _idx183(i) for i in _ALL183}
if _MARK183 in SECTIONS[_k183[_ROW183]][3]:
    assert all(_MARK183 in SECTIONS[_k183[i]][3] for i in _ALL183), ('pass183: the mark is on some frames only',)
    print('crew pass 183: already applied, nothing to do')
else:
    _old183 = {i: SECTIONS[_k183[i]] for i in _ALL183}
    for _i in _ALL183:
        assert _old183[_i][3].startswith('Planned, not built: the disk guard'), ('pass183: not the pass-144 caption', _i)

    def _put183(i, desc, stage, title=None):
        g, k, t, d, s = _old183[i]
        SECTIONS[_k183[i]] = (g, k, t if title is None else title, desc, stage)
        _check_caption183(i, SECTIONS[_k183[i]][3])

    # ---- the three Planned frames: the pill moves from the page header to the row
    for _id, _desc in ((_ROW183, _ROW_D), (_MB183, _MB_D)):
        _s = _old183[_id][4]
        _s = _sub183(_s, _HDR_OLD183, _HDR_NEW183)
        _s = _sub183(_s, _KIND_OLD183, _KIND_NEW183, 2)
        _put183(_id, _desc, _s, _old183[_id][2] + ' (Planned)')
    _s = _old183[_NARROW183][4]
    _s = _sub183(_s, _OLD_PILL183, _ROWPILL183, 2)
    _put183(_NARROW183, _NARROW_D, _s, _old183[_NARROW183][2] + ' (Planned)')

    # ---- the lead thread: no Planned pill on the row
    _s = _old183[_THREAD183][4]
    _s = _sub183(_s, _TOOL_PILL183, '<span class="fail" style="font-weight:400">Not started</span>')
    _put183(_THREAD183, _THREAD_D, _s)

    # ---- the background run: no Planned pill on the Recent runs header
    _s = _old183[_BG183][4]
    _s = _sub183(_s, _RECENT_PILL183, '<span class="cwpv">Preview</span></div><div class="cllist">')
    _put183(_BG183, _BG_D, _s)

    # ---- the eight floor frames: no pill on the title, the field as the app draws it
    for _id in _FLOORS183:
        _s = _old183[_id][4]
        _s = _sub183(_s, _TITLE_PILL183, '')
        _s = _sub183(_s, _INP_OLD183, _INP_NEW183)
        _s = _sub183(_s, _LABEL_OLD183, _LABEL_NEW183)
        _has_err = _s.count(_INV_OLD183)
        assert _has_err in (0, 1), ('pass183: invalid border count', _id, _has_err)
        if _has_err:
            _s = _sub183(_s, _INV_OLD183, '')
            _s = _sub183(_s, ' aria-invalid="true"', '')
        if _id == _F_EMPTY183:
            _s = _sub183(_s, _PH_OLD183, _PH_NEW183)
        if _id == _F_SAVED183:
            _s = _sub183(_s, _SAVED_OLD183, _SAVED_NEW183)
        _put183(_id, _FLOOR_D[_id], _s)

    # ---- guards: ids stable, nothing removed, only the 13 frames differ, balance, no leftover Planned on a Beta frame's own part
    assert len(SECTIONS) == len(_PRE183)
    assert [s[1] for s in SECTIONS] == _IDS183, 'pass183: ids, count or order changed'
    for _a, _b in zip(_PRE183, SECTIONS):
        if _a[1] in _ALL183:
            assert _a[0] == _b[0], ('pass183: group changed', _a[1])
            if _a[1] in _PLANNED183:
                assert _b[2] == _a[2] + ' (Planned)', ('pass183: title', _a[1])
            else:
                assert _a[2] == _b[2], ('pass183: a Beta frame’s title changed', _a[1])
        else:
            assert _a == _b, ('pass183: another section changed', _a[1])
    for _id in _ALL183:
        _p = _Bal183()
        _p.feed(SECTIONS[_k183[_id]][4])
        _q = _Bal183()
        _q.feed(_old183[_id][4])
        assert (_p.bad, len(_p.stack)) == (_q.bad, len(_q.stack)), ('pass183: html.parser balance moved', _id, (_p.bad, len(_p.stack)), (_q.bad, len(_q.stack)))
        assert not SECTIONS[_k183[_id]][3].startswith('Planned, not built'), ('pass183: old caption left', _id)
    for _id in _BETA183:
        assert _old183[_id][2] == SECTIONS[_k183[_id]][2] and '(Planned)' not in SECTIONS[_k183[_id]][2], ('pass183: a Beta title says Planned', _id)
        assert SECTIONS[_k183[_id]][3].startswith('Beta: built in the web'), ('pass183: a Beta caption must open with Beta', _id)
    for _id in _FLOORS183:
        assert 'Planned: not built in the beta' not in SECTIONS[_k183[_id]][4], ('pass183: the floor title pill is left', _id)
    for _id in _PLANNED183:
        assert SECTIONS[_k183[_id]][3].startswith('Web built and tested, the service does not send it, so Planned.'), ('pass183: a Planned caption', _id)
        assert SECTIONS[_k183[_id]][4].count('Planned: no service route sends a disk refusal as a card') == (2 if _id == _NARROW183 else 2), ('pass183: row pills', _id)
    print('crew pass 183: 13 kc4 frames re-judged (3 Planned: %s; 10 Beta: %s); %d screens, ids stable, nothing removed'
          % (', '.join(i.replace('kc4-low-disk-', '') for i in _PLANNED183), ', '.join(i.replace('kc4-low-disk-', '') for i in _BETA183), len(SECTIONS)))
