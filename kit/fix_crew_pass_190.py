"""Crew pass 190: stale Planned / "not built" captions re-judged against the merged web (app origin/main 8eff3a58b, git show only, HEAD of repo/orbyn-engineering never moved; tests read, not run).

The rule: Beta only where the web draws it AND a named web test covers it, else Planned. Every item of the read-only audit was checked against the code.

App read at origin/main 8eff3a58b:
  M28 resume    web/src/features/crew/board/BoardView.tsx (wasResumed line), flow/live/FlowZoom.tsx (resumedNote), flow/live/model.ts + model.test.ts
                ("is resumed only when the service says so", "names the round it resumed from, ..."), needsyou/assemble.ts + workerStoppedTwice.test.tsx,
                board/layout.test.tsx (320 px); service crates/orbyn-core/src/store/crew_resume.rs, crew/tests/resume.rs, needs_you.rs (WorkerStoppedTwice).
  M30 notify    web/src/features/crew/notify/{text.ts,text.test.ts,notify.test.tsx,useCrewNotifications.ts,DeviceNotifications.tsx,DeviceNotifications.test.tsx};
                service crew/needs_you.rs (CommandApproval, MergeGateWaiting, WorkerStoppedTwice; TripwireStop keeps the fixed reason), crew/tests/needs_you.rs.
  M29 skills    web/src/features/crew/lessons/{LessonsList.tsx,list.skill.test.tsx,proposals/ProposalsSection.tsx,proposals/SkillProposalPage.tsx,proposals/section.test.tsx,
                proposals/review.test.tsx,proposals/model.ts}, web/src/features/skills/{SkillsPage.tsx,SkillsPage.crew.test.tsx}.
  capacity      web/src/features/crew/capacity/live/{LiveCoverage.tsx,live.test.tsx}, web/src/features/crew/entry.test.tsx, route.ts (#/settings/crew/capacity/coverage).
  run read      web/src/features/crew/autopilot/approvals/{RunPanel.tsx,run.test.tsx} (background-run-detail is Beta since pass 185).

What changes (per frame, with the chip, the TOC suffix, the caption and, where the picture contradicted the app, the picture):
  kc8-resumed-card, -detail, -inbox                    Planned -> Beta. detail: the paragraph the web does not draw is removed from the note box. Header Planned pill gone on all three.
  kc8-resumed-card-narrow                              stays Planned for the layout (title gains the suffix): the picture draws Needs you closed, the app opens it at 320 px.
  kc8-resumed-stopped-again, -timeline, -stopped-again-timeline   stay Planned (title gains the suffix); stale "does not resume" sentences replaced.
  kc10-notify-approval                                 Planned -> Beta; redrawn to text.ts (title "A command waits for your approval", one line, click opens Approvals).
  kc10-notify-task-lost                                Planned -> Beta (the service now writes the stop detail that makes the item); pill gone.
  kc10-notify-task-stopped, -digest                    stay Planned; re-read and re-pinned.
  kc10-notify-merge, -review, -watch-failing           stay Beta; re-read, noted.
  kc10-notify-settings* (6 frames)                     picture redrawn to the app's words (row sentence, Off and blocked lines: no "toasts"); captions fixed.
  kc10-notify-what-notifies                            sentence about toasts fixed.
  kc9-skill-proposal-* (task ids, Now a skill chip)    the stale "web does not read them yet" sentence replaced; the Planned pills on task ids and on the Now a skill chip removed;
                                                       the ids come first in a lesson row and in the review's Based on row, as the app draws them.
  kc9-skills-added-group, -narrow                      the group note is the app's ADDED_GROUP_NOTE.
  kc4-low-disk-background-run                          "background-run-detail (Planned)" -> Beta, with the run page's test.
  capacity-coverage* (11 frames)                       the 19 Nov pin (1a38c75b) replaced by a re-read; the stale preview-hash route replaced by the real address.

Executed by crew.py (exec in its namespace, LAST, after the other writers' exec lines). Idempotent: a second exec finds the mark "Pass 190 note." and changes nothing.
Alone: python3 kit/fix_crew_pass_190.py
"""
import os as _os
import re as _re
from html.parser import HTMLParser as _HP190

if 'SECTIONS' not in globals():
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_SHA190 = '8eff3a58b'
_MARK190 = 'Pass 190 note.'
_PRE190 = list(SECTIONS)
_IDS190 = [s[1] for s in _PRE190]


class _Bal190(_HP190):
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


def _bal190(html):
    p = _Bal190()
    p.feed(html)
    return p.bad, len(p.stack)


def _sub190(s, old, new, count=1):
    n = s.count(old)
    assert n == count, ('pass190: replace count', n, count, old[:120])
    return s.replace(old, new)


def _rsub190(s, pattern, new, count=1, flags=_re.S):
    found = _re.findall(pattern, s, flags)
    assert len(found) == count, ('pass190: regex count', len(found), count, pattern[:120])
    return _re.sub(pattern, lambda m: new if isinstance(new, str) else new(m), s, flags=flags)


def _idx190(i):
    hits = [k for k, s in enumerate(SECTIONS) if s[1] == i]
    assert len(hits) == 1, ('pass190: frame not found once', i, len(hits))
    return hits[0]


_PLANNED_PILL190 = '<span class="cwpv" title="Planned: not built in the beta">Planned</span>'
_STATE190 = {}  # id -> (title, desc, stage) before


def _edit190(i, title=None, desc=None, stage=None):
    k = _idx190(i)
    g, kid, t, d, s = SECTIONS[k]
    _STATE190.setdefault(i, (t, d, s))
    SECTIONS[k] = (g, kid, t if title is None else title, d if desc is None else desc, s if stage is None else stage)


def _cap190(i):
    return SECTIONS[_idx190(i)][3]


def _stage190(i):
    return SECTIONS[_idx190(i)][4]


def _title190(i):
    return SECTIONS[_idx190(i)][2]


def _note190(i, text):
    """Append the pass note to the caption (once)."""
    d = _cap190(i)
    _edit190(i, desc=d + ' ' + (text if _MARK190 in d else _MARK190 + ' ' + text))


def _apply190():
    # =========================================================================================== KC8, resume after a restart (M28)
    _KC8_OLD_INTRO = ('Planned, not built: resume after a restart. Today a restart that finds a running task whose worker has no run stops the task with the reason engine_error, '
                      'and the task does not resume. The plan is that such a task resumes once from its last verified round with the same key and budget; the screens below draw that. ')
    _KC8_OLD_RECOVER = 'a running task whose worker has no run and nothing queued is stopped with engine_error and no resume exists;'
    _KC8_NEW_RECOVER = ('a running task whose worker has no run is resumed once with its key and attempt, and a second death stops it with the typed detail worker_stopped_twice '
                        '(crates/orbyn-core/src/store/crew_resume.rs; crates/orbyn-core/src/crew/tests/resume.rs a_running_builder_resumes_once_with_its_key_and_attempt, a_second_restart_stops_the_task_without_another_resume);')
    _KC8_SERVICE = ('The service resumes: after a restart a running task whose worker died is resumed once from its last verified round with the same key and budget, and the task read carries resumed true '
                    '(crates/orbyn-core/src/store/crew_resume.rs; tests in crates/orbyn-core/src/crew/tests/resume.rs: a_running_builder_resumes_once_with_its_key_and_attempt, '
                    'a_second_restart_stops_the_task_without_another_resume, a_reviewer_lane_stops_without_a_resume). ')
    _KC8_BETA = 'Beta: built in the web and tested (read at origin/main ' + _SHA190 + '). ' + _KC8_SERVICE
    _KC8_ALL = ['kc8-resumed-card', 'kc8-resumed-card-narrow', 'kc8-resumed-detail', 'kc8-resumed-inbox', 'kc8-resumed-stopped-again', 'kc8-resumed-timeline', 'kc8-resumed-stopped-again-timeline']
    _KC8_LIMIT = ('Limit: no component test mounts the Board card or the zoom with a resumed task (the mock sends resumed false), so what the tests assert is the flag and the sentences '
                  '(web/src/features/crew/flow/live/model.test.ts “is resumed only when the service says so”, “names the round it resumed from, or its last verified round when the attempt is unknown”); '
                  'the one line that draws them is a plain conditional in BoardView.tsx and FlowZoom.tsx.')


    def _kc8_common(i, intro):
        d = _cap190(i)
        d = _sub190(d, _KC8_OLD_INTRO, intro)
        d = _sub190(d, _KC8_OLD_RECOVER, _KC8_NEW_RECOVER)
        return d


    # card: Beta
    _d = _kc8_common('kc8-resumed-card', _KC8_BETA)
    _d = _sub190(_d, 'The card, its columns and the Running state are the app’s; the line is Planned.',
                 'The card, its columns, the Running state and the line are the app’s: BoardView.tsx draws the refresh mark and “Resumed after a restart from its last verified round.” when the task read says resumed (RESUMED_CARD, wasResumed in web/src/features/crew/flow/live/model.ts). ' + _KC8_LIMIT)
    _edit190('kc8-resumed-card', desc=_d, stage=_sub190(_stage190('kc8-resumed-card'), _PLANNED_PILL190, ''))
    _note190('kc8-resumed-card', 'Flipped to Beta; the picture is unchanged except the Planned pill on the Crew page header, which is gone (the Crew page is built). Read at origin/main ' + _SHA190 + ', git show only.')

    # detail: Beta, only the note
    _d = _kc8_common('kc8-resumed-detail', _KC8_BETA)
    _d = _sub190(_d, 'Rounds lists 1 to 3 as verified and round 4 as resumed after a restart; Gates keeps the last verified round’s check. ',
                 'What the web draws for a resumed task is the note alone: FlowZoom.tsx draws resumedNote under the header (a note with role note), and the Rounds and Gates sections are the zoom’s own for any task and carry no resume mark (a round reads “Round N · ” and its own state). ' + _KC8_LIMIT + ' ')
    _s = _stage190('kc8-resumed-detail')
    _s = _sub190(_s, _PLANNED_PILL190, '')
    _s = _sub190(_s, 'Round 4 · resumed after a restart</span>', 'Round 4 · running</span>')
    _s = _rsub190(_s, r' <span style="color:var\(--t2\)">The worker’s run was lost when Orbyn restarted at 14:21, so the task picked up from the last round that was verified\. A task resumes once in its whole life\.</span>', '')
    _edit190('kc8-resumed-detail', desc=_d, stage=_s)
    _note190('kc8-resumed-detail', 'Flipped to Beta. Redrawn to the app: the note box held a second sentence (“The worker’s run was lost when Orbyn restarted at 14:21, ...”) that the web does not draw; it is removed, so the box says only the note. The Rounds pill “Round 4 · resumed after a restart” is drawn as the app draws a round, “Round 4 · running” (FlowZoom.tsx prints the round’s own state; the service has no resumed state). The Planned pill on the Crew page header is gone.')

    # inbox: Beta
    _d = _kc8_common('kc8-resumed-inbox', _KC8_BETA)
    _d = _sub190(_d, 'Today an engine_error stop is not an inbox row; the row is Planned with the rest of resume.',
                 'The row is the web’s: web/src/features/crew/needsyou/assemble.ts workerStoppedTwiceItems reads the needs-you kind worker_stopped_twice, which the service now writes from the typed stop detail '
                 '(crates/orbyn-core/src/crew/needs_you.rs; crates/orbyn-core/src/crew/tests/needs_you.rs a_stopped_task_whose_worker_stopped_twice_is_worker_stopped_twice). '
                 'Tests: web/src/features/crew/needsyou/workerStoppedTwice.test.tsx “is a Stops row with its task, the service\'s sentence, the hint and Dismiss alone”, “counts in the Stops chip and the inbox total”, '
                 '“says under the list that a task that resumed again is not listed”, “Dismiss hides the row on this device and a remount keeps it hidden”. The sidebar’s 1 is the shell’s and no test of this page asserts it.')
    _edit190('kc8-resumed-inbox', desc=_d, stage=_sub190(_stage190('kc8-resumed-inbox'), _PLANNED_PILL190, ''))
    _note190('kc8-resumed-inbox', 'Flipped to Beta; the picture is unchanged except the Planned pill on the Crew page header, which is gone.')

    # narrow card: Planned for the layout
    _d = _kc8_common('kc8-resumed-card-narrow',
                     'Planned for the layout; the line itself is Beta in kc8-resumed-card. ' + _KC8_SERVICE +
                     'The Board has a 320 px layout and a test that names the width (web/src/features/crew/board/layout.test.tsx “measures the 320 px panel: Needs you and Running open first, and the rest behind their counts”), '
                     'but this picture draws Needs you closed with a 0, and the app opens Needs you at 320 px whatever its count, so the picture is not the built layout and no test names a resumed card at that width. ')
    _edit190('kc8-resumed-card-narrow', title=_title190('kc8-resumed-card-narrow') + ' (Planned)', desc=_d)
    _note190('kc8-resumed-card-narrow', 'Kept Planned, picture unchanged: redrawing the Needs you column open is for a later pass. Tell Eng 1: at 320 px the app opens Needs you and Running first.')

    # stopped again (Board card): Planned
    _d = _kc8_common('kc8-resumed-stopped-again',
                     'Planned in part: the stop sentence on the card. ' + _KC8_SERVICE +
                     'The web draws the inbox row of the second death (kc8-resumed-inbox, Beta), but BoardView.tsx draws no stop sentence on a stopped card and reads no stop detail, so the card in the Stopped · Cancelled column shows neither sentence. ')
    _edit190('kc8-resumed-stopped-again', title=_title190('kc8-resumed-stopped-again') + ' (Planned)', desc=_d)
    _note190('kc8-resumed-stopped-again', 'Kept Planned, picture unchanged. The earlier sentence that the service does not resume is superseded by the one above.')

    # ledger frames: Planned
    _LEDGER = ('Planned: the ledger lines. ' + _KC8_SERVICE + 'The service writes the crew.task.restart_stopped and resumed audit rows, but the web draws no ledger line for them '
               '(no restart_stopped or resumed row is read anywhere under web/src), and the Report page that would carry them is Planned (crew-ledger-masked). ')
    for _i in ('kc8-resumed-timeline', 'kc8-resumed-stopped-again-timeline'):
        _edit190(_i, title=_title190(_i) + ' (Planned)', desc=_kc8_common(_i, _LEDGER))
        _note190(_i, 'Kept Planned, picture unchanged. The earlier sentence that the service does not resume is superseded by the one above.')


    # =========================================================================================== KC10, device notifications (M30)
    _KC10_TAIL_OLD_HELD = ('A held command is the first wait that reaches Needs you for a run: the title is “A command needs your approval”, the first line is the command as the approval shows it (cut at 120 characters; values the secret scan hides are replaced as the approval log replaces them), the second is the engine and the task. '
                           'The card has no Approve or Deny: an approval is never answered from a notification, because the card cannot show the command in full and a click is not a decision. The click opens the task’s thread, where the held command is shown with Approve and Deny (needs-one-source-inbox: the same buttons the inbox already has). '
                           'Pass 175: the card has no second line in the web, so the engine and task line below the command is design only.')
    _KC10_OLD_OPEN = ('Planned, not built: this card and its kind. No needs-you kind is a held command (the service lists ten: task_needs_person, could_not_start, manual_check, merge_waiting, background_review, watch_failing, watch_could_not_run, tripwire_stop, worker_stopped_twice, could_not_stop), '
                      'so nothing in the web or the service produces “A command needs your approval”, and nothing in it is Beta. A kind the web does not know is drawn as “Crew needs you” with its reason. ')
    _KC10_NEW_OPEN = ('Beta: built in the web and the service, and tested (read at origin/main ' + _SHA190 + '). A command Autopilot held for the person is its own needs-you kind, command_approval (the service lists twelve kinds now: task_needs_person, could_not_start, manual_check, merge_waiting, merge_gate_waiting, command_approval, background_review, '
                      'watch_failing, watch_could_not_run, tripwire_stop, worker_stopped_twice, could_not_stop). The service writes it from the held-command book (crates/orbyn-core/src/crew/needs_you.rs; test crates/orbyn-core/src/crew/tests/needs_you.rs a_held_command_is_its_own_wait_and_a_decision_drops_it, with the fixed reason “A command waits for your approval.”). ')
    _KC10_NEW_HELD = ('A held command is a wait of its own: the title is “A command waits for your approval” and the one line is the item’s reason, the service’s fixed sentence “A command waits for your approval.”. The card carries no command text and no second line: web/src/features/crew/notify/text.ts reads only the item’s own fields, and the item has none for the command. '
                      'The card has no Approve or Deny: an approval is never answered from a notification. The click opens the Approvals tab (#/crew/approvals), the one screen where a held command is approved, denied or dismissed, and not the task’s thread. '
                      'Tests: web/src/features/crew/notify/text.test.ts “says what each other kind waits on” asserts the title, the line and the Approvals target for command_approval; the hook that raises the card is the one every kind shares (notify.test.tsx “offers a new question once after the window and raises one card with its text”, “raises two single cards for two items”), and no notify.test.tsx case raises a single command_approval card.')

    # approval
    _d = _cap190('kc10-notify-approval')
    _d = _sub190(_d, _KC10_OLD_OPEN, _KC10_NEW_OPEN)
    _d = _sub190(_d, _KC10_TAIL_OLD_HELD, _KC10_NEW_HELD)
    _s = _stage190('kc10-notify-approval')
    _s = _sub190(_s, '<div class="pe-ot" style="overflow-wrap:anywhere">A command needs your approval</div><div style="overflow-wrap:anywhere">git push origin fix/login</div><div style="color:var(--t3);overflow-wrap:anywhere">claude · Rename returnTo to next in the session code</div>',
                 '<div class="pe-ot" style="overflow-wrap:anywhere">A command waits for your approval</div><div style="overflow-wrap:anywhere">A command waits for your approval.</div>')
    _s = _sub190(_s, '<b style="font-weight:500;color:var(--t1)">A click opens</b> the task’s thread, where the held command waits with Approve and Deny. The card itself cannot approve.',
                 '<b style="font-weight:500;color:var(--t1)">A click opens</b> the Approvals tab, where the held command is approved, denied or dismissed. The card itself cannot approve.')
    _s = _sub190(_s, '<span class="cwpv" title="Planned: not built in the beta" style="margin-left:0;flex:none;white-space:nowrap">Planned</span>', '')
    _edit190('kc10-notify-approval', title=_sub190(_title190('kc10-notify-approval'), ' (Planned)', '').replace('needs your approval', 'waits for your approval'), desc=_d, stage=_s)
    _note190('kc10-notify-approval', 'Flipped to Beta. Redrawn to the app’s words: the title says “waits”, the one line is the service’s sentence (the earlier picture showed the command and an engine and task line the item does not carry), and the click opens the Approvals tab. '
             'Tell Eng 1: the Settings › Crew row sentence does not list a held command (kc10-notify-settings).')

    # task lost
    _KC10_LOST_OPEN = ('Planned, not built: this card has no producer. The web builds the title “Stopped: its worker stopped twice” and the line from the item (text.test.ts “says a stop was a budget only when its reason says budget” asserts the title and target for a worker that stopped twice), '
                       'but nothing in the service writes the stop reason worker_stopped_twice that makes the item (needs_you.rs reads it and says another engineer writes the row; only its tests set it), so no real task raises this card today. Nothing in it is Beta. ')
    _KC10_LOST_NEW = ('Beta: built in the web and the service, and tested (read at origin/main ' + _SHA190 + '). The web builds the title “Stopped: its worker stopped twice” and the line from the item (text.test.ts “says a stop was a budget only when its reason says budget” asserts the title, the line and the target for a worker that stopped twice), '
                      'and the service now writes the item: a second death keeps stop_reason engine_error and sets the typed stop detail worker_stopped_twice (crates/orbyn-core/src/store/crew_resume.rs, crew_task_stop_detail.sql), which crates/orbyn-core/src/crew/needs_you.rs turns into the kind worker_stopped_twice with the fixed reason “The worker stopped twice.” '
                      '(crates/orbyn-core/src/crew/tests/needs_you.rs a_stopped_task_whose_worker_stopped_twice_is_worker_stopped_twice; crates/orbynd/src/routes/crew_tasks_tests.rs reads the detail over HTTP). The hook that raises the card is the one every kind shares (notify.test.tsx “raises two single cards for two items”); no notify.test.tsx case raises a single worker-stopped-twice card. ')
    _KC10_LOST_TODAY = 'Today a worker that dies in a restart stops the task at once with engine_error (recover.rs) and no row exists. '
    _d = _cap190('kc10-notify-task-lost')
    _d = _sub190(_d, _KC10_LOST_OPEN, _KC10_LOST_NEW)
    _d = _sub190(_d, _KC10_LOST_TODAY, 'A worker that dies in a restart is resumed once (kc8-resumed-card); only a second death stops the task, and the row appears then. ')
    _s = _stage190('kc10-notify-task-lost')
    _s = _sub190(_s, '<span class="cwpv" title="Planned: nothing writes the stop reason that makes this item, so no task raises this card yet" style="margin-left:0;flex:none;white-space:nowrap">Planned</span>', '')
    _edit190('kc10-notify-task-lost', title=_sub190(_title190('kc10-notify-task-lost'), ' (Planned)', ''), desc=_d, stage=_s)
    _note190('kc10-notify-task-lost', 'Flipped to Beta; the picture is unchanged except the Planned pill, which is gone (its words already were the app’s).')

    # budget stop: still Planned, re-pinned
    _note190('kc10-notify-task-stopped', 'Re-read at origin/main ' + _SHA190 + ': still Planned. text.ts builds “Stopped · budget” only when the item’s reason says budget, and crates/orbyn-core/src/crew/needs_you.rs gives a trip-wire stop the fixed reason “A trip wire stopped the task.” for every item (fixed_reason, TripwireStop), so a real card says “Stopped” and that line. The drawn line about 500k tokens is design only.')
    _note190('kc10-notify-digest', 'Re-read at origin/main ' + _SHA190 + ': still Planned. web/src/features/crew/notify has no digest card (git grep of digest under it finds only the Settings test that the row sits above the Daily digest row), and useCrewNotifications.ts raises cards for needs-you items only.')
    for _i, _kind in (('kc10-notify-merge', 'merge_waiting'), ('kc10-notify-review', 'background_review'), ('kc10-notify-watch-failing', 'watch_failing')):
        _note190(_i, 'Re-read at origin/main ' + _SHA190 + ': Beta kept. text.ts and text.test.ts (“says what each other kind waits on”' + (', “names a watch only when its own fields carry the name”' if _kind == 'watch_failing' else '') + ') still assert this kind’s title, line and target; the hook is tested for other kinds (notify.test.tsx) and not for ' + _kind + ' alone. '
                    'The service lists twelve kinds now, adding command_approval (kc10-notify-approval) and merge_gate_waiting (a merge held at the gate, answered by a release; its card opens the task’s Flow line and no frame draws it yet).'
                    + (' The service still sends no name for a watch (name is None in crates/orbyn-core/src/crew/needs_you.rs), so a real card reads “Watch failing”.' if _kind == 'watch_failing' else ''))

    # the settings frames: the app's words
    _SET = ['kc10-notify-settings', 'kc10-notify-settings-off', 'kc10-notify-settings-denied', 'kc10-notify-settings-system-off', 'kc10-notify-settings-denied-narrow', 'kc10-notify-settings-not-asked']
    _P177 = ('Pass 177: the app draws the row’s sentence word for word, so the picture keeps it, though it lists “a command to approve”, which no needs-you kind produces (kc10-notify-approval), '
             'and where the off and blocked lines say Crew items show “as toasts in the app” the web raises no Crew toast; both are for the owner of the row to settle, and the app’s words win here.')
    _P190_SET = ('Pass 190: the picture is redrawn to the words of web/src/features/crew/notify/DeviceNotifications.tsx at origin/main ' + _SHA190 + ': the row’s sentence no longer lists “a command to approve” '
                 '(it names a question, a merge or a review that waits, a watch that turned failing, a start that was refused and a task that stopped), and the Off and blocked lines end “on the board” with no promise of a toast '
                 '(the web raises no Crew toast: useCrewNotifications.ts raises only the system card). A held command does raise a card now (kc10-notify-approval), so the row’s sentence is shorter than the cards; that is for the owner of the row to settle, and the app’s words win here.')
    _ROW_OLD = 'a question, a command to approve, a merge or a review that waits'
    _ROW_NEW = 'a question, a merge or a review that waits'
    _OFF_OLD = 'Items still show in Needs you, on the board and as toasts in the app. The digest notification has its own switch below.'
    _OFF_NEW = 'Items still show in Needs you and on the board.'
    _DEN_OLD = 'Until then Crew items show in Needs you and as toasts in the app.'
    _DEN_NEW = 'Until then Crew items show in Needs you and on the board.'
    for _i in _SET:
        _d = _sub190(_cap190(_i), _P177, _P190_SET)
        _s = _sub190(_stage190(_i), _ROW_OLD, _ROW_NEW)
        if _i == 'kc10-notify-settings-off':
            _s = _sub190(_s, _OFF_OLD, _OFF_NEW)
            _d = _rsub190(_d, r'the app says “Off\. Nothing is raised on this computer\. Items still show in Needs you, on the board and as toasts in the app\. The digest notification has its own switch below\.” \(no sidebar number; “as toasts in the app” is a promise the web does not keep for Crew, and “has its own switch below” points at a Digest notification row the app does not draw\)',
                          'the app says “Off. Nothing is raised on this computer. Items still show in Needs you and on the board.” (no sidebar number, no toast and no pointer to a Digest notification row; the earlier picture said “as toasts in the app” and “The digest notification has its own switch below”, both gone in pass 190)')
        if _i in ('kc10-notify-settings-denied', 'kc10-notify-settings-denied-narrow'):
            _s = _sub190(_s, _DEN_OLD, _DEN_NEW)
        _edit190(_i, desc=_d, stage=_s)
        _note190(_i, 'Picture redrawn to the app’s words (above); the chip is unchanged. Test: web/src/features/crew/notify/DeviceNotifications.test.tsx “draws the design\'s label, sentence and switch”' +
                 {'kc10-notify-settings-off': ', “says nothing is raised and what still shows when the switch is off”',
                  'kc10-notify-settings-denied': ', “says how to allow notifications when the computer blocks them, and keeps the switch on”',
                  'kc10-notify-settings-denied-narrow': ', “says how to allow notifications when the computer blocks them, and keeps the switch on”',
                  'kc10-notify-settings-system-off': ', “points at General when Thread notifications is off, and leaves its own switch on”',
                  'kc10-notify-settings-not-asked': ', “says where to allow notifications while the permission is not asked yet, with no button and no prompt”',
                  'kc10-notify-settings': ', “says notifications are allowed when the computer grants them and General is on”'}[_i] + '.')

    _d = _sub190(_cap190('kc10-notify-what-notifies'),
                 'an in-app toast (the row’s off and blocked lines say Crew items show “as toasts in the app”; the web raises none for Crew)',
                 'an in-app toast (the web raises none for Crew, and since pass 190 the row’s off and blocked lines no longer promise one)')
    _edit190('kc10-notify-what-notifies', desc=_d)
    _note190('kc10-notify-what-notifies', 'Only the toast sentence changed; the rule stays Planned in part. Re-read at origin/main ' + _SHA190 + '.')


    # =========================================================================================== KC9, skill proposals (M29)
    _KC9 = [i for i in _IDS190 if i.startswith('kc9-')]
    _S_B_OLD = 'The service has the fields that the task-id links, the “Now a skill” chip and the skill page’s time and evidence rows wait for; the web does not read them yet, so those stay Planned.'
    _S_B_NEW = ('Pass 190, read at origin/main ' + _SHA190 + ': the web now reads the service’s evidence ids and each lesson’s skill name, so the task ids and the Now a skill chip are built and tested. '
                'Task ids are links to the task’s thread in a lesson row of the proposal card (web/src/features/crew/lessons/proposals/section.test.tsx “shows each unfolded row\'s evidence ids: task links, an escape link and a revert as plain text”) '
                'and in the review’s Based on row (web/src/features/crew/lessons/proposals/review.test.tsx “draws the whole text to edit, the proposal\'s facts and the two acts”); in both the ids come first, before the middot. '
                'A lesson that became a skill carries the green Now a skill chip and the skill’s name as a link, and its line reads “… not used now, it is a skill” (web/src/features/crew/lessons/list.skill.test.tsx “draws the Now a skill chip, the skill\'s link and that it is not used now”, “draws no chip and no skill link on a lesson that did not become one”). '
                'Still Planned: the skill page’s approval time and per-lesson evidence rows (PersonalSkill in web/src/features/skills/SkillsPage.tsx draws “Added by you.” and the sentence about the lessons, nothing else; kc9-skill-proposal-skill-added).')
    _S_B_SKILL_NEW = ('The service has the fields the skill page’s time and evidence rows wait for; the web does not read them there yet (PersonalSkill in web/src/features/skills/SkillsPage.tsx draws “Added by you.” and no time or evidence), so those stay Planned. '
                      'Pass 190: the task-id links and the Now a skill chip are built and tested elsewhere (web/src/features/crew/lessons/proposals/section.test.tsx “shows each unfolded row\'s evidence ids: task links, an escape link and a revert as plain text”; '
                      'web/src/features/crew/lessons/list.skill.test.tsx “draws the Now a skill chip, the skill\'s link and that it is not used now”).')
    _S_TYPES = r'The web’s own types still read a proposal’s lessons as an array of ids and a lesson’s skill as \{name\} .*?not what it draws from the service’s answer\.'
    _S_TYPES_NEW = ('Since web commit b88e3e61b the web’s types are the contract’s own generated ones (web/src/features/crew/lessons/proposals/types.ts and web/src/features/crew/lessons/types.ts re-export web/src/generated/SkillProposal.ts and Lesson.ts: '
                    'a proposal’s source lessons are {id, evidence} and a lesson’s skill is its name), so the picture shows what the web draws from the service’s own shape '
                    '(crates/orbynd/src/routes/crew_lessons_tests.rs “the_list_and_the_detail_agree_on_a_lessons_own_evidence_and_skill”).')
    _S_C = r'The task ids \(links to each task’s thread\) are Planned \(ruled in pass 156\): the app draws none, so a small Planned pill sits on them\. The service now carries.*?so the pill stays\.'
    _S_C_NEW = 'The task ids are links to each task’s thread (ruled in pass 156; built since web commit b88e3e61b, so the small Planned pill is gone in pass 190).'
    _PILL_IDS = r'<span class="cwpv"[^>]*title="Planned: the task ids under a lesson[^"]*"[^>]*>Planned</span>'
    _PILL_CHIP = r'<span class="cwpv"[^>]*title="Planned: the app draws the green “Now a skill” chip[^"]*"[^>]*>Planned</span>'
    _ROW = _re.compile(r'Learned ([^<·]*?) · ((?:<u[^>]*>Task [0-9a-f]{7}</u>(?:, )?)+)(' + _PILL_IDS + ')')
    _BASED = _re.compile(r'<b>([^<]*?) <span style="color:var\(--t3\);font-weight:400">· ((?:<u[^>]*>[^<]*</u>(?: · )?)+)</span>(' + _PILL_IDS + ')</b>')

    _n_rows = _n_based = _n_chip = 0
    for _i in _KC9:
        _d = _cap190(_i)
        _s = _stage190(_i)
        if _S_B_OLD in _d:
            _d = _sub190(_d, _S_B_OLD, _S_B_SKILL_NEW if _i == 'kc9-skill-proposal-skill-added' else _S_B_NEW)
        if _re.search(_S_TYPES, _d, _re.S):
            _d = _rsub190(_d, _S_TYPES, _S_TYPES_NEW)
        if _re.search(_S_C, _d, _re.S):
            _d = _rsub190(_d, _S_C, _S_C_NEW)
        # pictures: the ids come first, then the middot and Learned; the Based on row says the ids then the count
        _rows = _ROW.findall(_s)
        _s = _ROW.sub(lambda m: m.group(2) + ' · Learned ' + m.group(1), _s)
        _n_rows += len(_rows)
        _bs = _BASED.findall(_s)
        _s = _BASED.sub(lambda m: '<b><span style="color:var(--t3);font-weight:400">' + m.group(2) + '</span> · ' + m.group(1) + '</b>', _s)
        _n_based += len(_bs)
        _s = _s.replace('· joins the Default selection</span>', '· Default profile</span>')
        _d = _d.replace('joins the Default selection', 'Default profile')
        _chips = len(_re.findall(_PILL_CHIP, _s))
        _s = _re.sub(_PILL_CHIP, '', _s)
        _n_chip += _chips
        assert not _re.search(_PILL_IDS, _s), ('pass190: a task-id pill is left', _i)
        if (_d, _s) != (_cap190(_i), _stage190(_i)):
            _edit190(_i, desc=_d, stage=_s)
    assert (_n_rows, _n_based, _n_chip) == (17, 6, 3), ('pass190: kc9 picture counts', _n_rows, _n_based, _n_chip)
    print('crew pass 190: kc9 pictures: %d lesson rows, %d Based on rows, %d Now a skill pills' % (_n_rows, _n_based, _n_chip))

    # frames that said the web does not read evidence or the chip: a Pass 190 note
    for _i in _KC9:
        if _i in _STATE190 and _MARK190 not in _cap190(_i):
            _what = []
            if _stage190(_i) != _STATE190[_i][2]:
                _what.append('the picture changed only in these places, where it differed from the app: the Planned pills on task ids or on the Now a skill chip are gone, the ids come before “Learned …” and before the lesson count, as the app draws them, and “joins the Default selection” reads “Default profile”')
            _note190(_i, 'Caption re-judged against the built web (above); ' + ('; '.join(_what) + '. ' if _what else 'the picture is unchanged. ') + 'The chip of this frame is unchanged.')

    # the approved frame: its own stale lines about the chip
    _d = _cap190('kc9-skill-proposal-approved')
    _d = _sub190(_d, 'Not asserted by any test: the lessons carry a green “Now a skill” chip with the skill’s name as a link and a line “… not used now, it is a skill”.',
                 'Asserted by web/src/features/crew/lessons/list.skill.test.tsx “draws the Now a skill chip, the skill\'s link and that it is not used now”: the lessons carry a green “Now a skill” chip with the skill’s name as a link and a line “… not used now, it is a skill”.')
    _d = _sub190(_d, 'LessonsList.tsx (LessonRow) draws both, but a search of the web tests for “Now a skill” finds only the Skills page sentence in SkillsPage.crew.test.tsx, so these two are drawn from the code and not claimed by a test.',
                 'LessonsList.tsx (LessonRow) draws both, and that test asserts them on a list row.')
    _d = _sub190(_d, 'LessonRow draws both, no test asserts them on a list row, so a small Planned pill sits beside each skill name.',
                 'LessonRow draws both and list.skill.test.tsx asserts them on a list row, so the small Planned pill that sat beside each skill name is gone (pass 190).')
    _edit190('kc9-skill-proposal-approved', desc=_d)

    # Skills page group note: the app's ADDED_GROUP_NOTE
    _NOTE_OLD = "Available to threads on the Default profile through Orbyn's skills tools. Applies to all your projects on this device. Saved in skills-local on this device, not in your repository."
    _NOTE_NEW = "Available to threads on the Default profile through Orbyn's skills tools. Saved in skills-local on this device, not in your repository."
    for _i in ('kc9-skills-added-group', 'kc9-skills-added-group-narrow'):
        _s = _stage190(_i)
        _n = _s.count(_NOTE_OLD)
        if _n == 0:
            _NOTE_OLD_H = _NOTE_OLD.replace("'", '&#x27;')
            _NOTE_OLD_Q = _NOTE_OLD.replace("'", '’')
            assert _s.count(_NOTE_OLD_H) + _s.count(_NOTE_OLD_Q) == 1, ('pass190: group note not found once', _i)
            _s = _s.replace(_NOTE_OLD_H, _NOTE_NEW.replace("'", '&#x27;')).replace(_NOTE_OLD_Q, _NOTE_NEW.replace("'", '’'))
        else:
            assert _n == 1
            _s = _s.replace(_NOTE_OLD, _NOTE_NEW)
        _d = _cap190(_i)
        _d = _d.replace(_NOTE_OLD, _NOTE_NEW)
        if _re.search(r'Only the Skills-page group note is still older', _d):
            _d = _rsub190(_d, r'Only the Skills-page group note is still older in the app: ADDED_GROUP_NOTE.*?so this picture is ahead of the app until that note changes\.',
                          'The Skills-page group note is the app’s ADDED_GROUP_NOTE (web/src/features/crew/lessons/proposals/model.ts), asserted by web/src/features/skills/SkillsPage.crew.test.tsx “lists a skill approved from lessons under Added from lessons, as Personal”; the picture follows it since pass 190.')
        _d = _d.replace('the app’s own words still read the older sentence in the group note (Pass 177).', 'the app’s group note now reads the same sentence without the “Applies to all your projects” clause, and the picture follows it (pass 190).')
        _edit190(_i, desc=_d, stage=_s)
        if _MARK190 not in _cap190(_i):
            _note190(_i, 'The group note in the picture is the app’s ADDED_GROUP_NOTE: the clause “Applies to all your projects on this device.” is removed from it (the app does not say it there). Re-read at origin/main ' + _SHA190 + '.')

    _note190('kc9-skills-added-group-empty', 'Re-read at origin/main ' + _SHA190 + ': Beta kept. SkillsPage.crew.test.tsx “says where an approved skill will be listed while none is, and draws no Added heading” asserts the line and the absent heading; the Check for updates button stays Planned (SkillsPage.tsx draws none).')


    # =========================================================================================== KC4, the background run frame
    _d = _sub190(_cap190('kc4-low-disk-background-run'),
                 'A run’s own page is drawn in background-run-detail (Planned).',
                 'A run’s own page is drawn in background-run-detail (Beta since pass 185: web/src/features/crew/autopilot/approvals/RunPanel.tsx, tested in run.test.tsx; the page opens from “Open the run” on a watch’s banner, watch.test.tsx “offers Open the run for a watch that started a template run, once the read holds that run”).')
    _edit190('kc4-low-disk-background-run', desc=_d)
    _note190('kc4-low-disk-background-run', 'Only the background-run-detail sentence changed; the picture is unchanged. Re-read at origin/main ' + _SHA190 + ' (RunPanel.tsx last changed in fe13d1590, the commit that opened the run page).')


    # =========================================================================================== capacity coverage, re-pinned
    _COV = ['capacity-coverage', 'capacity-coverage-gaps', 'capacity-coverage-empty', 'capacity-coverage-not-begun', 'capacity-coverage-low', 'capacity-coverage-error', 'capacity-coverage-loading', 'capacity-coverage-no-project']
    _COV_OLD = ('Built: orbyn-engineering #707 (merge 1a38c75b, after #689) reads the capacity and coverage routes and draws this page read only on a Preview build '
                '(hash #/preview/crew/capacity-live-settings and #/preview/crew/capacity-live-coverage, only while Crew Preview is on); nothing on it sends a write.')
    _COV_NEW = ('Built, re-read at origin/main ' + _SHA190 + ' (first merged in orbyn-engineering #707): web/src/features/crew/capacity/live/LiveCoverage.tsx reads GET /api/crew/capacity/coverage and draws this page read only, '
                'at #/settings/crew/capacity/coverage, opened from the Coverage link on Review capacity or on the escape log (web/src/features/crew/entry.test.tsx “the Review coverage row has a Coverage link beside its value that opens the coverage map for the project”, '
                '“opens the live escape log by its address, with a Coverage link before the project chip for the same project”), only while Crew Preview is on; nothing on it sends a write. The Preview hash addresses this caption used to cite are gone from the web.')
    _COV_TESTS = {
        'capacity-coverage': 'web/src/features/crew/capacity/live/live.test.tsx “draws the map from the counts, at merge level, with the share of lines no person has reviewed”',
        'capacity-coverage-gaps': 'live.test.tsx “heads a map with gaps by the banner alone: no button, no list, no Planned pill, no split by reason”, “names the merges that are not in the map, and an area with no lines or an engine with no model says Not measured”',
        'capacity-coverage-empty': 'live.test.tsx “is empty when recording began but no merge has lines”, “with recording begun and no lines, says so once and draws the Open the Review queue button as Planned and disabled”',
        'capacity-coverage-not-begun': 'live.test.tsx “says Not measured when provenance never began, and draws no zero”, “before recording began says every merge is Not measured with their count, and has no Review queue button”',
        'capacity-coverage-low': 'live.test.tsx “a map of a few merges gets the same banner and exact counts as any map: no thin label and no cutoff”',
        'capacity-coverage-error': 'live.test.tsx “a failed read draws the banner, the raw error as the service gave it and one dash tile, never one per area”, “shows the read error, and Try again reads once more”',
        'capacity-coverage-loading': 'live.test.tsx “says it is loading while the read is out”, “draws the header with the project\'s name at once while the coverage is read”',
        'capacity-coverage-no-project': 'live.test.tsx “says only No project to show when the service lists none (settings, coverage)”',
    }
    for _i in _COV:
        _d = _sub190(_cap190(_i), _COV_OLD, _COV_NEW)
        _edit190(_i, desc=_d)
        _note190(_i, 'Re-pinned from the 19 Nov merge 1a38c75b to origin/main ' + _SHA190 + '. The state of this frame is asserted by ' + _COV_TESTS[_i] + '. Chip unchanged, picture unchanged.')
    _PICK_OLD = '(orbyn-engineering #707, merge 1a38c75b; code and tests)'
    _PICK_NEW = ('(orbyn-engineering #707, re-read at origin/main ' + _SHA190 + '; web/src/features/crew/capacity/live/live.test.tsx “with one project the chip is plain text: no menu to open”, “with several projects the chip opens a menu with the shown one checked, and choosing another reads that project\'s coverage”, '
                 '“closes the menu on Escape and leaves the project as it was”, “closes the menu on a click outside and leaves the project as it was”, “a late answer for the project that was left does not replace the chosen project\'s map”)')
    for _i in ('capacity-coverage-picker', 'capacity-coverage-picker-narrow'):
        _d = _sub190(_cap190(_i), _PICK_OLD, _PICK_NEW)
        _edit190(_i, desc=_d)
        _note190(_i, 'Re-pinned from the 19 Nov merge 1a38c75b to origin/main ' + _SHA190 + '. The narrow layout of the menu is not asserted by a test that names a width. Chip unchanged, picture unchanged.')


    # =========================================================================================== guards
    _CHANGED190 = set(_STATE190)
    assert len(SECTIONS) == len(_PRE190)
    assert [s[1] for s in SECTIONS] == _IDS190, 'pass190: ids, count or order changed'
    for _a, _b in zip(_PRE190, SECTIONS):
        if _a[1] in _CHANGED190:
            assert _a[0] == _b[0], ('pass190: group changed', _a[1])
        else:
            assert _a == _b, ('pass190: another section changed', _a[1])
    for _i in _CHANGED190:
        _t, _d, _s = _STATE190[_i]
        _k = _idx190(_i)
        _g, _kid, _t2, _d2, _s2 = SECTIONS[_k]
        assert _d2.count(_MARK190) == 1, ('pass190: the mark', _i)
        assert '—' not in _d2 and '<' not in _d2 and '>' not in _d2, ('pass190: dash or angle bracket in the caption', _i)
        assert _bal190(_s2) == _bal190(_s), ('pass190: html.parser balance moved', _i, _bal190(_s2), _bal190(_s))
    # chip, caption opening and TOC suffix agree on the frames whose chip moved
    _BETA190 = ['kc8-resumed-card', 'kc8-resumed-detail', 'kc8-resumed-inbox', 'kc10-notify-approval', 'kc10-notify-task-lost']
    _PLANNED190 = ['kc8-resumed-card-narrow', 'kc8-resumed-stopped-again', 'kc8-resumed-timeline', 'kc8-resumed-stopped-again-timeline']
    for _i in _BETA190:
        assert '(Planned)' not in _title190(_i) and _cap190(_i).startswith('Beta: built in the web'), ('pass190: a Beta frame', _i)
        assert '>Planned<' not in _stage190(_i).replace('<span class="cwpv">Preview</span>', ''), ('pass190: a Planned pill is left on a Beta frame', _i)
    for _i in _PLANNED190:
        assert _title190(_i).endswith(' (Planned)') and _cap190(_i).startswith('Planned'), ('pass190: a Planned frame', _i)
    # the pictures that changed, and only they
    _PIC190 = {i for i in _CHANGED190 if _STATE190[i][2] != _stage190(i)}
    _WANT_PIC190 = set(_BETA190) | set(_SET) | {'kc9-skills-added-group', 'kc9-skills-added-group-narrow', 'kc9-skill-proposal-approved'} | {i for i in _KC9 if i in _CHANGED190 and (_re.search(_PILL_IDS, _STATE190[i][2]) or 'joins the Default selection' in _STATE190[i][2])}
    assert _PIC190 == _WANT_PIC190, ('pass190: the set of redrawn pictures', sorted(_PIC190 ^ _WANT_PIC190))
    for _i in _KC9:
        assert not _re.search(_PILL_IDS, _stage190(_i)), ('pass190: a task-id pill is left', _i)
    for _i in ('kc8-resumed-card-narrow', 'kc8-resumed-stopped-again', 'kc8-resumed-timeline', 'kc8-resumed-stopped-again-timeline', 'kc10-notify-task-stopped', 'kc10-notify-digest', 'kc10-notify-merge', 'kc10-notify-review', 'kc10-notify-watch-failing', 'kc10-notify-what-notifies', 'kc4-low-disk-background-run') + tuple(_COV) + ('capacity-coverage-picker', 'capacity-coverage-picker-narrow', 'kc9-skills-added-group-empty', 'kc9-skill-proposal-skill-added'):
        assert _STATE190[_i][2] == _stage190(_i), ('pass190: a caption-only frame’s stage changed', _i)
        assert _STATE190[_i][0] == _title190(_i) or _i in _PLANNED190, ('pass190: a caption-only frame’s title changed', _i)
    # the words the redrawn pictures must carry
    _v = _stage190('kc10-notify-approval')
    assert 'A command waits for your approval' in _v and 'git push' not in _v and 'Approvals tab' in _v
    _v = _stage190('kc8-resumed-detail')
    assert 'Resumed after a restart from round 3. Same key and budget. Nothing new is added.' in _v and 'The worker’s run was lost' not in _v and 'Round 4 · running' in _v
    for _i in _SET:
        _v = _stage190(_i)
        assert 'a command to approve' not in _v and 'as toasts' not in _v and 'has its own switch below' not in _v, ('pass190: a stale settings word', _i)
    _v = _stage190('kc9-skill-proposal-review')
    assert _v.index('Task 5b2d8a3 and 1 more') < _v.index(' · 3 lessons'), 'pass190: the review Based on row order'
    print('crew pass 190: %d frames edited (%d pictures redrawn); Beta: %s; Planned kept with the suffix: %s; %d screens, ids stable, nothing removed'
          % (len(_CHANGED190), len(_PIC190), ', '.join(_BETA190), ', '.join(_PLANNED190), len(SECTIONS)))


if any(_MARK190 in _s_[3] for _s_ in SECTIONS):
    print('crew pass 190: already applied, nothing to do')
else:
    _apply190()
