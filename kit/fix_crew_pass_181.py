"""Crew pass 181: the run read and the refused-start sentences judged against the merged service (app PR 1478, KC6).

App read at origin/main 68db9759a (PR 1478, feature commit caa6a953a; git show only, HEAD of repo/orbyn-engineering never moved; tests read, not run):
  crates/orbyn-core/src/crew/watch.rs (refusal_sentence: the seven fixed sentences; change_wire: reason, reason_code),
  crates/orbyn-core/src/crew/background_listeners.rs (refusal_reason: which refusal gets which code), crates/orbyn-core/src/crew/background.rs
  (background_run_detail), crates/orbynd/src/routes/crew.rs (GET /api/crew/background/runs/{run_id}), crates/orbyn-contracts/src/background.rs
  (BackgroundRunDetail { run, crew_id, name, template }, BackgroundRun, BackgroundWatchChange.reason / reason_code), migration 87.
  Web at the same commit: nothing calls the run read or draws reason / reason_code (watchModel.ts writes "Raised in Needs you." for every needs_you change).

What changes:
  watch-could-not-start-reasons  picture: the disk_low row reads the service's generic sentence (no figures: a change row stores only the code); the pill title and
                                 the "How to read this" sentence say what the service does. Caption rewritten: service built and tested, web not drawn, Planned.
  background-run-detail          picture: the first row is "Crew" (the read carries the crew's name, not that it is a watch) and the last "Crew id". Caption rewritten.
  watch-failing-template         picture: two Planned pill titles only (no pixel changes). Caption: stale "route not built" / "no reason" sentences corrected, note replaced.
  kc4-low-disk-task-row, -mb, -narrow, lead-thread, background-run: caption only (stage identical, asserted): where the figures are and are not.
Executed by crew.py (exec in its namespace, LAST, after pass 177). Idempotent: a second exec finds the mark "Pass 181 note." and changes nothing.
Alone: python3 kit/fix_crew_pass_181.py
"""
import os as _os
import re as _re
from html.parser import HTMLParser as _HP181

if 'SECTIONS' not in globals():
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_SHA181 = '68db9759a'
_MARK181 = 'Pass 181 note.'
_W181, _A181, _B181 = 'watch-failing-template', 'background-run-detail', 'watch-could-not-start-reasons'
_KC4181 = ['kc4-low-disk-task-row', 'kc4-low-disk-task-row-mb', 'kc4-low-disk-task-row-narrow', 'kc4-low-disk-lead-thread', 'kc4-low-disk-background-run']
_ALL181 = [_W181, _A181, _B181] + _KC4181

# The service's words, copied from crates/orbyn-core/src/crew/watch.rs refusal_sentence at 68db9759a (asserted against the picture below).
_SVC181 = (
    ('disk_low', 'Not started: not enough free space. Free space and try again.'),
    ('no_engine', 'No engine is set up for this template. Choose one in Settings.'),
    ('folder_untrusted', 'This folder is not trusted yet. Trust it in Settings.'),
    ('run_in_progress', 'A run of this crew is already running.'),
    ('not_allowed', 'Your settings do not allow this start.'),
    ('crew_gone', 'This watch no longer exists.'),
    ('refused', 'The start was refused. Open the run list for details.'),
)
assert len(_SVC181) == 7

_PRE181 = list(SECTIONS)
_IDS181 = [s[1] for s in _PRE181]


class _Bal181(_HP181):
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


def _sub181(s, old, new, count=1):
    n = s.count(old)
    assert n == count, ('pass181: replace count', n, count, old[:100])
    return s.replace(old, new)


def _idx181(i):
    hits = [k for k, s in enumerate(SECTIONS) if s[1] == i]
    assert len(hits) == 1, ('pass181: frame not found once', i, len(hits))
    return hits[0]


def _check_caption181(i, c):
    assert '<' not in c and '>' not in c, ('pass181: raw angle bracket in the caption', i)
    assert '—' not in c, ('pass181: em dash in the caption', i)
    assert c.count(_MARK181) == 1, ('pass181: the mark', i)


_TESTS_W181 = ('crates/orbyn-core/src/crew/tests/background_watch.rs at origin/main ' + _SHA181 + ' (PR 1478): '
               'every_refusal_code_has_a_fixed_sentence_that_names_no_path_crew_or_command, '
               'a_refused_start_for_low_disk_records_the_code_and_sentence, '
               'a_refused_start_with_no_engine_records_the_code_and_sentence, '
               'a_refused_start_in_an_untrusted_folder_records_the_code_and_sentence, '
               'a_template_watch_starts_one_run_and_nothing_while_nothing_changes (the run_in_progress case), '
               'a_refused_start_that_settings_do_not_allow_records_not_allowed, '
               'a_refused_start_when_the_project_is_gone_records_crew_gone, '
               'a_refused_start_for_any_other_reason_records_the_catch_all_code; '
               'crates/orbyn-core/src/store/crew_formats_tests.rs: migration_87_adds_a_refusal_code_to_watch_changes')
_TESTS_A181 = ('crates/orbynd/src/routes/crew_background_tests.rs at origin/main ' + _SHA181 + ' (PR 1478): '
               'a_run_read_returns_its_own_run_and_crew_over_http, the_run_read_is_hidden_with_the_crew_flag_off, and for the not-started case '
               'a_not_started_run_reads_its_reason_code_over_http')

# ------------------------------------------------------------------ frame B: the seven sentences
_B_DESC181 = (
    'Service built and tested (' + _TESTS_W181 + '); the web does not draw it yet, so it is Planned. '
    'The web today: watchModel.ts (watchChangeRow) writes “Raised in Needs you.” for every change whose action is needs_you and reads neither reason nor reason_code; '
    'watch.test.tsx and watchModel.test.ts assert that text. '
    'The service: a change row of a refused template start carries reason (the fixed sentence) and reason_code, both absent when nothing was refused, so a row for a start that worked, '
    'a plain needs_you change or any other change has neither (migration 87; an old row keeps NULL). '
    'The row is meant to read “Could not start &lt;template&gt;: &lt;sentence&gt;” (the composing is the web’s part, not the service’s) and the Needs you row stays raised '
    '(assert_refused_start in the tests above). '
    'Seven sentences, exactly as refusal_sentence words them, in the service’s order: disk_low, no_engine, folder_untrusted, run_in_progress, not_allowed, crew_gone and refused, the catch-all. '
    'disk_low is generic on purpose: a change row stores only the code, so this row has no free-space or floor figure (“Not started: not enough free space. Free space and try again.”). '
    'The figures stay where the service keeps them: the lead’s tool answer, the Could-not-start task row and a not-started run (kc4-low-disk-lead-thread, kc4-low-disk-task-row, kc4-low-disk-background-run); '
    'that run keeps reason_code disk_low (a_refused_start_for_low_disk_records_the_code_and_sentence). '
    'Which refusal gets which code (background_listeners.rs, refusal_reason): the disk guard is disk_low, an untrusted folder folder_untrusted, an unavailable engine no_engine, '
    'a run of the crew already running run_in_progress, any other policy denial (for example the crew is turned off) not_allowed, an unknown crew crew_gone, everything else refused. '
    'The earlier line that refused also covers a full review queue and the daily budget is removed: no test names either. '
    'The sentences are words, not a layout: the page adds none of its own. Sample data: names, times and sizes are examples. '
    + _MARK181 + ' App read at origin/main ' + _SHA181 + ': crates/orbyn-core/src/crew/watch.rs, background_listeners.rs and the tests above; web/src/features/crew/autopilot/approvals/watchModel.ts and WatchPanel.tsx.'
)

# ------------------------------------------------------------------ frame A: one run's own page
_A_DESC181 = (
    'Service built and tested (' + _TESTS_A181 + '); the web does not draw it yet, so it is Planned: nothing in the web calls the route or uses the generated BackgroundRunDetail type, '
    'and WatchPanel.tsx draws no Open the run button (watch.test.tsx “draws no Open the run button for a watch that started a template run, until the run route exists”). '
    'The read, GET /api/crew/background/runs/{run_id}, answers exactly { run, crew_id, name, template }. run is the entry the runs list already serves: id, crew_id, state (running, stopped or needs_review), '
    'stop_reason (budget, repeated_failure, engine_error or disabled), reason_code, turns_spent, minutes_spent, budget { turns, minutes }, review_waiting, review_reason, started_at, updated_at and ended_at. '
    'name is the crew’s name and template its template. An unknown run answers not_found, and with the Crew flag off the route is not there (both tested). '
    'The page draws only that: the State row (the state, then the stop reason: “Stopped · Budget”, the table’s words in backgroundModel.ts), Ran at (started_at), Ended (ended_at), '
    'Spent (turns_spent and minutes_spent against the budget: “40 of 40 turns · 31 of 60 min”), Review waiting (review_waiting), Crew (the name), Template and Crew id (crew_id). '
    'Pass 181 relabels the first row from Watch to Crew, and the last from Crew to Crew id: the read carries the crew’s name and does not say the crew is a watch. '
    'Nothing else: no log, no tail, no actions. The run’s id, updated_at and review_reason are in the read and are not drawn. '
    'A run that never started reads as state stopped, no stop_reason, reason_code disk_low, review_reason holding the guard’s sentence with the figures, nothing spent '
    '(a_background_start_refused_for_low_disk_keeps_one_stopped_history_row in crates/orbyn-core/src/crew/tests/background_start.rs); its State row would read “Not started · Disk”, as Recent runs does. That case is not drawn here. '
    'The page is reached by “Open the run” on a watch’s banner (ruled in pass 151); that button and this page are the web’s part and stay Planned. '
    'Sample data: names, times and counts are examples. '
    + _MARK181 + ' App read at origin/main ' + _SHA181 + ': crates/orbyn-core/src/crew/background.rs (background_run_detail), crates/orbynd/src/routes/crew.rs, crates/orbyn-contracts/src/background.rs, '
    'web/src/generated/BackgroundRunDetail.ts (unused by the web) and web/src/features/crew/autopilot/approvals/backgroundModel.ts.'
)

# ------------------------------------------------------------------ frame W: the Fri 6 Nov row, and the stale route sentences
_W_TITLE_ROW_OLD = 'Planned: the change row “Could not start” is not built yet (the service PR)'
_W_TITLE_ROW_NEW = 'Planned: the service keeps this sentence (migration 87) but the web draws “Raised in Needs you.” for it today'
_W_TITLE_BTN_OLD = 'Planned: the run route (#1354) is not built; the app’s button only returns to the list'
_W_TITLE_BTN_NEW = 'Planned: the service route exists (GET /api/crew/background/runs/{run_id}); the web draws no Open the run button and no run page yet'

_W_NOTE_OLD = (' Pass 173: the earlier change, Fri 6 Nov at 09:02, now reads “Could not start Fix failing CI: No engine is set up for this template. Choose one in Settings.” '
               'with a Planned pill: Planned, the change row is not built yet (Eng 2’s service PR); today the app writes “Raised in Needs you.” with no reason. '
               'The Needs you row stays raised until a check passes, as before. The sentence is one of seven fixed ones, owned by core, picked by the refusal’s code; all seven are in watch-could-not-start-reasons.')
_W_NOTE_NEW = (' Pass 173: the earlier change, Fri 6 Nov at 09:02, reads “Could not start Fix failing CI: No engine is set up for this template. Choose one in Settings.” with a Planned pill. '
               + _MARK181 + ' That row: service built and tested (crates/orbyn-core/src/crew/tests/background_watch.rs at origin/main ' + _SHA181 + ': '
               'a_refused_start_with_no_engine_records_the_code_and_sentence, every_refusal_code_has_a_fixed_sentence_that_names_no_path_crew_or_command; '
               'crates/orbyn-core/src/store/crew_formats_tests.rs: migration_87_adds_a_refusal_code_to_watch_changes); the web does not draw it yet, so it is Planned: '
               'watchModel.ts (watchChangeRow) writes “Raised in Needs you.” for every needs_you change and reads neither reason nor reason_code, and watch.test.tsx and watchModel.test.ts assert that text. '
               'The Needs you row stays raised until a check passes (assert_refused_start, same tests). The sentence is one of seven fixed ones, owned by core and picked by the refusal’s code; all seven, as the service words them, are in watch-could-not-start-reasons. '
               '“Open the run”: the service route exists now (GET /api/crew/background/runs/{run_id}; crates/orbynd/src/routes/crew_background_tests.rs: a_run_read_returns_its_own_run_and_crew_over_http), '
               'but the web draws neither the button nor the run page, so the button stays Planned (background-run-detail).')

# ------------------------------------------------------------------ the five KC4 frames: caption only
_KC4_NOTE181 = (' ' + _MARK181 + ' Where the figures are, and are not: the sentence with the free space and the floor (“Not started: 3.1 GB free, Crew needs 5 GB. Free space and try again.”) is the guard’s own text, '
                'kept where the service keeps the text: the lead’s tool answer, the Could-not-start task row and a not-started run’s review_reason '
                '(crates/orbyn-core/src/crew/tests/background_start.rs at origin/main ' + _SHA181 + ': a_background_start_refused_for_low_disk_keeps_one_stopped_history_row; '
                'crates/orbyn-core/src/crew/tests/disk.rs: a_volume_below_the_floor_is_refused_with_its_free_space). '
                'A watch’s change row is different: it stores only the code disk_low and reads the generic “Not started: not enough free space. Free space and try again.” with no figures (watch-could-not-start-reasons). '
                'This note is about the figures only; whether the guard itself is still Planned is not re-judged here (audit/pass-181-run-detail-1478.md).')
_BG_OLD181 = 'A run’s own page is drawn in background-run-detail (Planned: the page and its read are not built yet); this row carries the whole reason.'
_BG_NEW181 = ('A run’s own page is drawn in background-run-detail (Planned: the read is built in the service, the web does not draw the page yet); '
              'this row carries the whole reason, with the figures.')

# ------------------------------------------------------------------ apply
_k181 = {i: _idx181(i) for i in _ALL181}
if _MARK181 in SECTIONS[_k181[_B181]][3]:
    assert all(_MARK181 in SECTIONS[_k181[i]][3] for i in _ALL181), ('pass181: the mark is on some frames only',)
    print('crew pass 181: already applied, nothing to do')
else:
    _old181 = {i: SECTIONS[_k181[i]] for i in _ALL181}

    # ---- B
    _g, _i, _t, _d, _s = _old181[_B181]
    assert 'Planned: the change row is not built yet (Eng 2’s service PR)' in _d, 'pass181: B caption is not the pass-173 one'
    _s2 = _s
    _s2 = _sub181(_s2, 'Not started: 3.1 GB free, Crew needs 5 GB. Free space and try again.', _SVC181[0][1])
    _s2 = _sub181(_s2, _W_TITLE_ROW_OLD, _W_TITLE_ROW_NEW)
    _s2 = _sub181(_s2, 'In every case the run list holds the details and the Needs you row stays raised until a check passes.',
                  'In every case the Needs you row stays raised until a check passes. Only the last sentence sends the person to the run list.')
    for _n, (_code, _sent) in enumerate(_SVC181):
        assert _s2.count('<span>Could not start Fix failing CI: ' + _sent + '</span>') == 1, ('pass181: the picture’s words differ from the service', _code)
    assert _s2.count('class="apmq"') == 7
    _at = -1
    for _code, _sent in _SVC181:  # the picture lists them newest first, in the service's order
        _p = _s2.index('<span>Could not start Fix failing CI: ' + _sent + '</span>')
        assert _p > _at, ('pass181: order', _code)
        _at = _p
    SECTIONS[_k181[_B181]] = (_g, _i, _t, _B_DESC181, _s2)
    _check_caption181(_B181, _B_DESC181)

    # ---- A
    _g, _i, _t, _d, _s = _old181[_A181]
    assert 'Planned until the service PR merges (Eng 2)' in _d, 'pass181: A caption is not the pass-173 one'
    _s2 = _sub181(_s, '<span>Crew</span><b><span style="font-family:var(--mono)">bg-7f3a21</span></b>', '<span>Crew id</span><b><span style="font-family:var(--mono)">bg-7f3a21</span></b>')
    _s2 = _sub181(_s2, '<span>Watch</span><b>Main build</b>', '<span>Crew</span><b>Main build</b>')
    _s2 = _sub181(_s2, 'Planned: the run page and its read are not built until the service PR merges', 'Planned: the service read is built; the web draws no run page yet')
    for _label in ('Crew', 'Template', 'Ran at', 'Ended', 'State', 'Spent', 'Review waiting', 'Crew id'):
        assert _s2.count('<span>%s</span>' % _label) == 1, ('pass181: fact row', _label)
    assert '<span>Watch</span>' not in _s2
    _pg181 = _s2[_s2.index('padding:12px 20px'):]  # the page content, after the shell
    for _bad in ('Open the run', 'class="btn', 'class="ghost', 'class="cost', '>Engine<', '>Log<', '>Tail<'):
        assert _bad not in _pg181, ('pass181: a run page draws only the read', _bad)
    SECTIONS[_k181[_A181]] = (_g, _i, _t, _A_DESC181, _s2)
    _check_caption181(_A181, _A_DESC181)

    # ---- W
    _g, _i, _t, _d, _s = _old181[_W181]
    _d2 = _sub181(_d, _W_NOTE_OLD, _W_NOTE_NEW)
    _d2 = _sub181(_d2, 'the button “Open the run” in the banner. The app no longer draws that button: WatchPanel.tsx leaves it out until the run route exists (#1354) and watch.test.tsx',
                  'two parts: the button “Open the run” in the banner and the change row “Could not start Fix failing CI: …” of Fri 6 Nov (see the Pass 181 note at the end). '
                  'The app does not draw the button: WatchPanel.tsx leaves it out (the service route exists since PR 1478, the web part does not) and watch.test.tsx')
    _d2 = _sub181(_d2, 'Planned: “Open the run” (the run route, #1354, is not built, and the app no longer draws the button:',
                  'Planned: “Open the run” (the service route is built, the web draws neither the button nor the page:')
    _d2 = _sub181(_d2, 'and that needs the run route (#1354, Planned). Until then the app draws no button, and the built “Background crews” back link is the way back to the list.',
                  'and that needs the run page (background-run-detail, Planned; the service route exists). Until the web draws it, the app has no button, and the built “Background crews” back link is the way back to the list.')
    _d2 = _sub181(_d2, 'so its row reads “Raised in Needs you.” with no reason, and the Needs you row stays raised',
                  'so the service keeps its sentence on the change row (reason and reason_code, pass 181) and the web does not draw it yet: today the app’s row reads “Raised in Needs you.” with no reason, and the Needs you row stays raised')
    _s2 = _sub181(_s, _W_TITLE_ROW_OLD, _W_TITLE_ROW_NEW)
    _s2 = _sub181(_s2, _W_TITLE_BTN_OLD, _W_TITLE_BTN_NEW)
    SECTIONS[_k181[_W181]] = (_g, _i, _t, _d2, _s2)
    _check_caption181(_W181, _d2)
    # nothing visible moved: putting the two titles back gives the old stage byte for byte
    assert _sub181(_sub181(_s2, _W_TITLE_ROW_NEW, _W_TITLE_ROW_OLD), _W_TITLE_BTN_NEW, _W_TITLE_BTN_OLD) == _s, 'pass181: W stage differs beyond the two titles'

    # ---- KC4: caption only
    for _id in _KC4181:
        _g, _i, _t, _d, _s = _old181[_id]
        _d2 = _d + _KC4_NOTE181
        if _id == 'kc4-low-disk-background-run':
            _d2 = _sub181(_d2, _BG_OLD181, _BG_NEW181)
        SECTIONS[_k181[_id]] = (_g, _i, _t, _d2, _s)
        _check_caption181(_id, _d2)
        assert SECTIONS[_k181[_id]][4] == _s, ('pass181: a caption-only frame’s stage changed', _id)

    # ---- guards: ids stable, nothing removed, only the eight frames differ, balance of the changed stages
    assert len(SECTIONS) == len(_PRE181)
    assert [s[1] for s in SECTIONS] == _IDS181, 'pass181: ids, count or order changed'
    for _a, _b in zip(_PRE181, SECTIONS):
        if _a[1] in _ALL181:
            assert _a[0] == _b[0] and _a[2] == _b[2], ('pass181: group or title changed', _a[1])
        else:
            assert _a == _b, ('pass181: another section changed', _a[1])
    for _id in (_A181, _B181, _W181):
        _p = _Bal181()
        _p.feed(SECTIONS[_k181[_id]][4])
        _q = _Bal181()
        _q.feed(_old181[_id][4])
        assert (_p.bad, len(_p.stack)) == (_q.bad, len(_q.stack)), ('pass181: html.parser balance moved', _id, (_p.bad, len(_p.stack)), (_q.bad, len(_q.stack)))
    print('crew pass 181: 2 pictures redrawn (%s, %s), 1 picture with two pill titles (%s), 5 KC4 captions; %d screens, ids stable, nothing removed' % (_B181, _A181, _W181, len(SECTIONS)))
