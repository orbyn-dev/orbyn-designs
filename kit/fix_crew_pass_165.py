"""Crew pass 165: label sweep. Beta only where the web draws it AND a named web test covers it; otherwise Planned.
Executed by crew.py (exec in its namespace, LAST, after pass 164). Changes captions, and the TOC titles of the kc10 frames; ids, order and count are stable (no frame is removed).
The one picture change is a Planned chip on kc10-notify-what-notifies (asserted below); every other stage is byte-identical.

1. kc10-notify-* (18 frames): caption Planned, chip on 17, but no " (Planned)" in the TOC title on any. The web has no caller of POST /api/crew/needs-you/notify
   (git grep over web/ and desktop/ at the pin: none; the route and its service tests exist: crates/orbynd/src/routes/crew.rs, crew_notify_tests.rs). All 18 titles gain
   " (Planned)", the one frame without a chip (what-notifies) gets one, and each caption says what is and is not built. They stay Planned.
2. background-* with no label (list, templates, triggers, runs, new, new-label, new-schedule, create-daily-min and -max, -refused-runs, -refused-turns) now say Beta and
   name the test that covers them. Found while checking: create-daily-invalid and the four non-narrow range frames (per-run, empty, hours, name-label) carried a stale
   "Beta. The wording is proposed: the app turns Create off and says nothing"; the app now draws those sentences and tests assert them (background.test.tsx), so the
   sentence is replaced with the built behaviour. background-empty is covered too (pages.test.tsx and background.test.tsx “lists nothing without a git project...”), so it is Beta.
   The two narrow variants (create-daily-narrow, create-daily-range-narrow) have no test that names a 520 px window: Planned for the layout, Beta for the fields, said in
   a sentence, no pill. background-narrow-panel and background-budget-stopped stay Planned: BackgroundCards and StoppedBudgetItem are exported and unit-tested but no
   screen mounts them at the pin; each caption now says so.
3. watch-setup-narrow: pass 159 called the missing 520 px evidence "a limit of the evidence, not a Planned label". Made consistent with item 2: Planned for the layout.
4. watch-asks stays Planned (a full screen); its caption now names the one part that is built, the Needs you row (assemble.ts mainItems, frames.test.ts, inbox.test.tsx).
5. watch-setup-saved, watch-list, watch-command-error, watch-still-failing, watch-failing-template, watch-paused-could-not-run: each caption now opens by naming what its
   Planned pill(s) mark. watch-failing-template was also stale: the app no longer draws “Open the run” (WatchPanel.tsx; watch.test.tsx “draws no Open the run button ...”).
6. Every KC6 caption that cited origin/main a74e23b7e now cites the pin below (the 20 watch frames and the 14 background frames); the cited test names and Rust test
   names were all found again at the pin (audit/pass-165-label-sweep.md). lessons-card-hidden-by-cap also cites a74e23b7e; it is not a KC6 frame and is left alone.

App read only through `git show 83b5c345eb3a:<path>` / `git grep ... 83b5c345eb3a` on repo/orbyn-engineering (HEAD never moved).
Asserts: every frame is found once and every replacement matches once; captions-only frames keep their stage byte for byte; kc10-notify-what-notifies differs by the chip
only; ids, order, groups and count are stable; no other section changes; no changed section keeps a74e23b7e; no raw angle bracket in a caption; pictures are tag-balanced.
Idempotent: a second exec finds the new kc10 title and does nothing. Alone: python3 kit/fix_crew_pass_165.py
"""
import os as _os
from html.parser import HTMLParser as _HP165

if 'SECTIONS' not in globals():
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_SHA165 = '83b5c345e'
_OLD165 = 'a74e23b7e'
_BG165 = 'background.test.tsx'
_PG165 = 'pages.test.tsx'

_PRE165 = list(SECTIONS)
_ids165 = [s[1] for s in SECTIONS]

if SECTIONS[_ids165.index('kc10-notify-question')][2].endswith('(Planned)'):
    print('crew pass 165: already applied, nothing to do')
else:
    class _Bal165(_HP165):
        VOID = {'br', 'img', 'input', 'meta', 'link', 'hr', 'use', 'path', 'circle', 'rect', 'line', 'polyline', 'polygon', 'ellipse', 'source'}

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

    def _once165(s, old, new):
        assert s.count(old) == 1, ('pass165: replacement matched', s.count(old), old[:70])
        return s.replace(old, new)

    def _find165(i):
        hits = [k for k, s in enumerate(SECTIONS) if s[1] == i]
        assert len(hits) == 1, ('pass165: frame not found once', i, len(hits))
        return hits[0]

    _changed165 = []

    def _set165(i, fn):
        k = _find165(i)
        g, _i, t, c, p = SECTIONS[k]
        t2, c2, p2 = fn(t, c, p)
        SECTIONS[k] = (g, i, t2, c2, p2)
        assert i not in _changed165, ('pass165: frame changed twice', i)
        _changed165.append(i)

    # ---------------------------------------------------------------- 1. kc10
    _KC10 = ['kc10-notify-question', 'kc10-notify-question-long', 'kc10-notify-question-hidden', 'kc10-notify-approval', 'kc10-notify-merge', 'kc10-notify-review',
             'kc10-notify-watch-failing', 'kc10-notify-start-refused', 'kc10-notify-task-stopped', 'kc10-notify-task-lost', 'kc10-notify-digest', 'kc10-notify-grouped',
             'kc10-notify-what-notifies', 'kc10-notify-settings', 'kc10-notify-settings-off', 'kc10-notify-settings-denied', 'kc10-notify-settings-system-off',
             'kc10-notify-settings-denied-narrow']
    assert len(_KC10) == 18 and [i for i in _ids165 if i.startswith('kc10-notify')] == _KC10
    _CHIP165 = '<span class="cwpv" title="Planned: not built in the beta" style="margin-left:8px;flex:none;white-space:nowrap">Planned</span>'
    _KC10_HEAD = 'Planned, not built: Crew device notifications.'
    _KC10_ADD = (' Planned in the web: nothing under web/ or desktop/ calls POST /api/crew/needs-you/notify (git grep at origin/main ' + _SHA165 + ', pass 165), so no window asks the service whether to show a card. '
                 'The service side exists (crates/orbynd/src/routes/crew.rs and crew_notify_tests.rs: the first window to ask for an item is given it, a later one is not; KC10, migration 83); that is not a screen, and nothing here is Beta.')

    def _kc10(i):
        def fn(t, c, p):
            assert not t.endswith('(Planned)')
            c2 = _once165(c, _KC10_HEAD, _KC10_HEAD + _KC10_ADD)
            p2 = p
            if i == 'kc10-notify-what-notifies':
                assert 'Planned' not in p
                p2 = _once165(p, 'A card is never raised for what changes inside a wait.</div>', 'A card is never raised for what changes inside a wait. ' + _CHIP165 + '</div>')
            else:
                assert '>Planned<' in p
            return t + ' (Planned)', c2, p2
        return fn
    for _i in _KC10:
        _set165(_i, _kc10(_i))

    # ---------------------------------------------------------------- 2. background
    _P6EC = '(origin/main 6ec23a831:'
    _PROPOSED = ('Beta. The wording is proposed: the app turns Create off and says nothing, so this is the one change the frames ask the app for (the form checks the same ranges as before; no limit changes). '
                 'The sentence sits under the field in the field-error style, appears while the value is empty, not a whole number or outside the range, goes when the value is valid, and Create stays off while any sentence shows. ')
    _BUILT_SENT = ('The app draws the sentence under the field in the field-error style while the value is empty, not a whole number or outside the range, puts the shared hint back when the value is valid, and keeps Create off while any sentence shows. ')
    _T_RUNS = _BG165 + ' “shows the range under Runs a day while it is invalid, and restores its shared hint when it is valid”'
    _T_TURNSD = _BG165 + ' “shows the range under Turns a day while it is invalid, and restores its shared hint when it is valid”'
    _T_PERRUN = _BG165 + ' “shows the run budget ranges under Turns and Minutes”'
    _T_HOURS = _BG165 + ' “replaces Every N hours\' own hint with its range, and restores it when the value is valid”'
    _T_NAMELABEL = _BG165 + ' “replaces Name and Label hints with their ranges while either is empty or too long”'
    _T_REFUSE = _BG165 + ' “shows the service\'s refusal under %s and drops it when the field is edited” (%s is Runs a day, then Turns a day)'
    _T_FORM = _BG165 + ' “creates a crew from a template, named for it and off, and lists it”'
    _BETA = 'Beta (pass 165, read at origin/main ' + _SHA165 + '): the web draws this and a named test covers it. '
    _NARROW = 'Planned for the 520 px layout, Beta for the fields and words (pass 165, read at origin/main ' + _SHA165 + '). '
    _NARROW_LIMIT = ('No test names a 520 px window, and jsdom has no layout, so the 488 px dialog, the wrapping of the Starts when choices and the two-column pairs are drawn from the app’s CSS and not asserted: '
                     'that layout is Planned, a limit of the evidence stated in words and with no pill. ')

    _BG_BETA = {
        'background-list': (
            'Covered by ' + _PG165 + ' “lists each crew with its trigger, last run, state and Autopilot setting” and ' + _BG165 + ' “lists the repo\'s crews by name with trigger, state and newest run, and says per-crew Autopilot is Planned”: '
            'the rows, the state chips and their tones, the switch, “Per-crew Autopilot is Planned.”, the heading “Each run has a budget” with its sentence, and the Recent runs table. '
            'Drawn by the app and asserted by no test: the line “Showing 4 of 6 background crews.” and the Crew page around the list. The picture’s column header reads “Last run”; the app’s reads “Last run or check” (asserted in the same test); the picture is not changed in this pass.'),
        'background-templates': (
            'Covered by ' + _PG165 + ' “offers the four templates and the four triggers with how repeats are handled”: the four template names, each “Starts when:” line, “It is High risk by default.” and the Use button of each (its click is asserted). '
            'The one-line description of each template is drawn by the app and asserted by no test.'),
        'background-triggers': (
            'Covered by ' + _PG165 + ' “offers the four templates and the four triggers with how repeats are handled” (the Triggers table and its four “How repeats are handled” sentences) and by ' + _BG165 + ' “says each trigger the way the designs do”, “lists what each trigger is set to across the crews” and '
            '“says a dependency update trigger is configured as the bots\' PRs, with the ecosystem when it has one” (the Starts when words, the CI line and the dependency line). '
            'The words “Not set” for a trigger no crew uses and “Every 24 hours” in the Configured as column are drawn by the app (Background.tsx, backgroundModel.ts) and asserted by no test.'),
        'background-runs': (
            'Covered by ' + _PG165 + ' “lists recent runs, a budget stop as Stopped and not Failed” and ' + _BG165 + ' “lists the repo\'s crews by name with trigger, state and newest run, and says per-crew Autopilot is Planned”: the Recent runs table with “Stopped · Budget”, '
            '“40 of 40 turns · 31 of 60 min”, “Running · 6 min” and “Finished …”, and no “Failed”. The tones of the state chips are asserted for the crew rows, not for the run rows.'),
        'background-new': (
            'Covered by ' + _T_FORM + ' (the template, the trigger, the name, Turns 40 and Minutes 60 with their hint, Runs a day 2 and Turns a day 80 with theirs, the field order, “It is created off.”), ' + _BG165 + ' “sends the form\'s default daily budget of 2 runs and 80 turns”, '
            + _BG165 + ' “shows the route\'s refusal under the name field and keeps the dialog open” (the name clash and the ci.yml and main placeholders) and “offers Watch with its command, schedule and failing action, and asks for no model budget when it only raises Needs you” (the five choices). '
            'The limit of 50 crews a project and the 1160 by 840 drawing are not asserted by a test.'),
        'background-new-label': (
            'Covered by ' + _BG165 + ' “creates an issue-label crew, and keeps Create off until the label is set” and ' + _T_NAMELABEL + ' (the Label hint, 1 to 100 characters, and its second sentence), and by “maps the route\'s refusals to the field they are about” (“a issue_label trigger needs label” and “label is 1 to 100 characters” go under Label).'),
        'background-new-schedule': (
            'Covered by ' + _BG165 + ' “opens the Flaky test template on its schedule, and creates it” (Every N hours 24, its hint “1 to 720.”) and ' + _T_HOURS + ', and by “maps the route\'s refusals to the field they are about” (“every_hours is 1 to 720” goes under Every N hours).'),
        'background-create-daily-max': (
            'Covered one field at a time, not the four together: ' + _T_RUNS + ' (1000 is valid and Create is on), ' + _T_TURNSD + ' (10000), ' + _T_PERRUN + ' (1000 turns, 1440 minutes). The combination drawn here is not one test.'),
        'background-create-daily-min': (
            'Covered one field at a time, not the four together: ' + _T_RUNS + ' (1 is valid and Create is on), ' + _T_TURNSD + ' (1), ' + _T_PERRUN + ' (1 turn, 1 minute). The combination drawn here is not one test.'),
        'background-create-daily-invalid': (
            'Covered by ' + _T_RUNS + ' (1001 shows “Use 1 to 1000 runs a day”, Create is off, aria-invalid is set, the shared hint stays) and ' + _T_TURNSD + ' (0 shows “Use 1 to 10000 turns a day”). The two bad values drawn together are not one test.'),
        'background-create-daily-range-per-run': (
            'Covered by ' + _T_PERRUN + ' (0 turns shows “Use 1 to 1000 turns”, 1441 minutes shows “Use 1 to 1440 minutes”, Create is off, the shared hint stays).'),
        'background-create-daily-range-empty': (
            'Covered by ' + _T_RUNS + ' and ' + _T_TURNSD + ' (an empty value and 1.5 are among the bad values each asserts).'),
        'background-create-daily-range-hours': (
            'Covered by ' + _T_HOURS + ' (0 shows “Use 1 to 720 hours”, the field’s own hint “1 to 720.” is gone, Create is off).'),
        'background-create-daily-range-name-label': (
            'Covered by ' + _T_NAMELABEL + ' (an empty name and an empty label, the replaced hints, and the label hint’s second sentence returning once the label is valid).'),
        'background-create-daily-refused-runs': (
            'Covered by ' + _T_REFUSE + ' with the sentence “the daily budget is 1 to 1000 runs”: it sits under Runs a day with aria-invalid, the shared hint stays, editing drops it and Create is on again; and by “maps the route\'s refusals to the field they are about” (dailyRuns).'),
        'background-create-daily-refused-turns': (
            'Covered by ' + _T_REFUSE + ' with the sentence “the daily budget is 1 to 10000 turns”: it sits under Turns a day, the shared hint stays, editing drops it and Create is on again; and by “maps the route\'s refusals to the field they are about” (dailyTurns).'),
        'background-empty': (
            'Covered by ' + _PG165 + ' “says what a background crew is, and offers the templates, when there are none” (the title, the sentence, “See the templates”, no table and no New background crew button) and, for the second view, ' + _BG165 + ' “lists nothing without a git project, and says why Create is off” '
            '(the title “No git project” and the disabled template button). The second view’s sentence is drawn by the app (Background.tsx) and not asserted.'),
    }
    # per-frame extra replacements on the old text
    _BG_EXTRA = {
        'background-create-daily-invalid': [(_PROPOSED, _BUILT_SENT)],
        'background-create-daily-range-per-run': [(_PROPOSED, _BUILT_SENT)],
        'background-create-daily-range-empty': [(_PROPOSED, _BUILT_SENT)],
        'background-create-daily-range-hours': [(_PROPOSED, _BUILT_SENT)],
        'background-create-daily-range-name-label': [(_PROPOSED, _BUILT_SENT)],
    }
    _BG_NARROW = {
        'background-create-daily-narrow': (
            _NARROW_LIMIT + 'The fields, the limits and the refusal sentence are Beta, covered as in background-create-daily-refused-turns (' + _T_REFUSE + ').',
            []),
        'background-create-daily-range-narrow': (
            _NARROW_LIMIT + 'The sentences are Beta, covered as in background-create-daily-range-per-run, -empty and -invalid (' + _T_PERRUN + ', ' + _T_RUNS + ' and ' + _T_TURNSD + ').',
            [(_PROPOSED, _BUILT_SENT)]),
    }

    def _bg(i, lead, extra):
        def fn(t, c, p):
            for old, new in extra:
                c = _once165(c, old, new)
            if _P6EC in c:
                c = _once165(c, _P6EC, '(origin/main ' + _SHA165 + ':')
            if _OLD165 in c:
                assert c.count('read at origin/main ' + _OLD165 + ';') == 1
                c = c.replace('read at origin/main ' + _OLD165 + ';', 'read at origin/main ' + _SHA165 + ';')
            assert 'Beta. The wording is proposed' not in c
            return t, lead + c, p
        return fn
    for _i, _body in _BG_BETA.items():
        _set165(_i, _bg(_i, _BETA + _body + ' ', _BG_EXTRA.get(_i, [])))
    for _i, (_body, _extra) in _BG_NARROW.items():
        _set165(_i, _bg(_i, _NARROW + _body + ' ', _extra))

    def _plan_keep(i, old, new):
        def fn(t, c, p):
            assert t.endswith('(Planned)')
            c = _once165(c, old, new)
            if _P6EC in c:
                c = _once165(c, _P6EC, '(origin/main ' + _SHA165 + ':')
            return t, c, p
        return fn
    _set165('background-narrow-panel', _plan_keep(
        'background-narrow-panel', 'This panel view is Planned. ',
        'This panel view is Planned: BackgroundCards is exported (index.ts) and unit-tested (' + _PG165 + ' “is a small card per crew in the 320 px panel”), but no screen mounts it at origin/main ' + _SHA165 + ' (git grep, pass 165), so the panel does not draw it. '))
    _set165('background-budget-stopped', _plan_keep(
        'background-budget-stopped', 'This review row for it is Planned: the beta reports the state, not this row. ',
        'This review row for it is Planned: the beta reports the state, not this row. StoppedBudgetItem is exported (index.ts) and unit-tested (' + _PG165 + ' “shows a run that reached its budget as Stopped, with what it finished and no way to raise the budget”), but no screen mounts it at origin/main ' + _SHA165 + ' (git grep, pass 165). '))

    # ---------------------------------------------------------------- 3 to 6. watch
    _LEAD159 = 'Beta, except where a pill on this frame says Planned (pass 159, read at origin/main ' + _OLD165 + ').'
    _RULE = ' The rule: a part is Beta only where the web draws it and a test covers it; otherwise it is Planned.'
    _GENERIC = 'Beta, except where a pill on this frame says Planned (pass 159; read again at origin/main ' + _SHA165 + ' in pass 165).'
    _WATCH_ALL = ['watch-needsyou', 'watch-setup', 'watch-setup-template', 'watch-setup-error', 'watch-setup-refused', 'watch-setup-narrow', 'watch-setup-saved', 'watch-list',
                  'watch-passing', 'watch-failing', 'watch-failing-baseline', 'watch-failing-template', 'watch-still-failing', 'watch-recovered', 'watch-paused',
                  'watch-paused-passing', 'watch-paused-failing', 'watch-paused-could-not-run', 'watch-command-error', 'watch-history']
    assert len(_WATCH_ALL) == 20
    _PILLS = {
        'watch-setup-saved': ('Beta, except what the three Planned pills on this frame mark (pass 159; read again at origin/main ' + _SHA165 + ' in pass 165): the count line “2 of 10 watches in this project.”, the box “A watch makes no model call” and the box “The first check is a baseline”. '
                              'The app draws all three and no test asserts any of them; the rest of the frame (the new row, Off, “Not checked yet”) is covered.'),
        'watch-list': ('Beta, except what the two Planned pills on this frame mark (pass 159; read again at origin/main ' + _SHA165 + ' in pass 165): the count line “4 of 10 watches in this project.” and the box “A watch makes no model call”. '
                       'The app draws both and no test asserts either; the rows and their state chips are covered.'),
        'watch-command-error': ('Beta, except what the Planned pill on this frame marks (pass 159; read again at origin/main ' + _SHA165 + ' in pass 165): the fact “One row, raised after the third check in a row”. '
                                'The app draws it and no test asserts it; the rest of the page is covered.'),
        'watch-still-failing': ('Beta, except what the Planned pill on this frame marks (pass 159; read again at origin/main ' + _SHA165 + ' in pass 165): the line “Checks that found the same result as the one before are not listed.” under the table. '
                                'The app draws it for a failing watch whose last check is not listed and no test asserts it; the rest of the page is covered.'),
        'watch-failing-template': ('Beta, except what the Planned pill on this frame marks (pass 159; read again at origin/main ' + _SHA165 + ' in pass 165): the button “Open the run” in the banner. '
                                   'The app no longer draws that button: WatchPanel.tsx leaves it out until the run route exists (#1354) and watch.test.tsx “draws no Open the run button for a watch that started a template run, until the run route exists” asserts none; the rest of the page is covered.'),
        'watch-paused-could-not-run': ('Beta, except what the Planned pill on this frame marks (pass 159; read again at origin/main ' + _SHA165 + ' in pass 165): the fact “One row, raised after the third check in a row”. '
                                       'The app draws it and no test asserts it, and while the watch is off its row is hidden, so the words can mislead; the rest of the page is covered.'),
    }
    _NARROW_WATCH = ('Planned for the 520 px layout, Beta for the fields and words, with no pill (pass 159; layout re-ruled in pass 165, read at origin/main ' + _SHA165 + ').')
    _OLD_NARROW_SENT = ('Web, covered: the fields and words are those of watch-setup (same tests). Not covered by a test: the 520 px layout itself, the 488 px dialog and the wrapping of the choices; jsdom has no layout. '
                        'That is a limit of the evidence, not a Planned label.')
    _NEW_NARROW_SENT = ('Web, covered: the fields and words are those of watch-setup (same tests), so they are Beta. Not covered by any test: the 520 px layout itself, the 488 px dialog and the wrapping of the choices (jsdom has no layout). '
                        'By the rule of this page that layout is Planned: it is drawn from the app’s CSS and no test names a 520 px window. Pass 159 called this only a limit of the evidence and left the frame Beta; this pass makes it match background-create-daily-narrow.')
    _OLD_OPEN_RUN = [
        ('Planned: “Open the run” (the run route, #1354, is not built: the app’s button only returns to the list, Background.tsx onOpenRun).',
         'Planned: “Open the run” (the run route, #1354, is not built, and the app no longer draws the button: WatchPanel.tsx leaves it out and watch.test.tsx “draws no Open the run button for a watch that started a template run, until the run route exists” asserts none; the model still marks the banner action as run, watchModel.test.ts “a change that started the template names it and offers Open the run”).'),
        ('Until then the app returns to the list (the built “Background crews” back link).',
         'Until then the app draws no button, and the built “Background crews” back link is the way back to the list.'),
    ]

    def _watch(i):
        def fn(t, c, p):
            if i in _PILLS:
                c = _once165(c, _LEAD159, _PILLS[i])
                assert p.count('>Planned<') == (3 if i == 'watch-setup-saved' else 2 if i == 'watch-list' else 1)
            elif i == 'watch-setup-narrow':
                c = _once165(c, _LEAD159, _NARROW_WATCH)
                c = _once165(c, _OLD_NARROW_SENT, _NEW_NARROW_SENT)
                assert '>Planned<' not in p
            else:
                c = _once165(c, _LEAD159, _GENERIC)
            if i == 'watch-failing-template':
                for old, new in _OLD_OPEN_RUN:
                    c = _once165(c, old, new)
            n = c.count('App read at origin/main ' + _OLD165 + ':')
            assert n == 1, ('pass165: app read pin', i, n)
            c = c.replace('App read at origin/main ' + _OLD165 + ':', 'App read at origin/main ' + _SHA165 + ':')
            return t, c, p
        return fn
    for _i in _WATCH_ALL:
        _set165(_i, _watch(_i))

    _ASKS = ('Planned: this full screen is not built. The one part that is built is a row of the Needs you inbox, “Main broke and the cause isn’t certain” (web/src/features/crew/needsyou/assemble.ts mainItems, read at origin/main ' + _SHA165 + '): its title, '
             'its source “Watch on main · <short commit>”, the line “Nothing has been reverted. Main stays as it is until you choose.” and one action, Open, which is disabled. Tests assert the row’s place and title (inbox.test.tsx “lists held commands, the break on main and a background run, ranked, with the one count over all of them”) '
             'and that its only button is a disabled Open (frames.test.ts “a main row has only a disabled Open: the app has no main-break screen to re-run from”; inbox.test.tsx “a background run\'s Open goes to the Background tab; the break on main has no screen to open yet”). '
             'The candidates, the three options, the amber panel and everything else drawn here are not built. ').replace('<short commit>', '&lt;short commit&gt;')

    def _asks(t, c, p):
        assert c.startswith('When Crew can’t be certain')
        return t, _ASKS + c, p
    _set165('watch-asks', _asks)

    # ---------------------------------------------------------------- whole-page checks
    assert len(SECTIONS) == len(_PRE165), 'pass165: count changed'
    assert [s[1] for s in SECTIONS] == [s[1] for s in _PRE165], 'pass165: ids or order changed'
    assert len(_changed165) == 18 + 17 + 2 + 2 + 20 + 1 == 60 and len(set(_changed165)) == 60, len(_changed165)
    for new, old in zip(SECTIONS, _PRE165):
        if new[1] in _changed165:
            assert new[0] == old[0], ('pass165: group changed', new[1])
            if new[1] in _KC10:
                assert new[2] == old[2] + ' (Planned)', ('pass165: kc10 title', new[1])
            else:
                assert new[2] == old[2], ('pass165: title changed', new[1])
            if new[1] == 'kc10-notify-what-notifies':
                assert new[4] == old[4].replace('A card is never raised for what changes inside a wait.</div>', 'A card is never raised for what changes inside a wait. ' + _CHIP165 + '</div>') and new[4] != old[4]
            else:
                assert new[4] == old[4], ('pass165: picture changed', new[1])
            assert new[3] != old[3], ('pass165: caption unchanged', new[1])
            assert '<' not in new[3] and '>' not in new[3].replace('&gt;', ''), ('pass165: raw angle bracket in caption', new[1])
            assert 'Beta. The wording is proposed' not in new[3]
            assert _OLD165 not in new[3], ('pass165: stale pin left', new[1])
        else:
            assert new == old, ('pass165: another section changed', new[1])
    _bal = _Bal165()
    _bal.feed(SECTIONS[_find165('kc10-notify-what-notifies')][4])
    assert _bal.bad == 0 and not _bal.stack, 'pass165: kc10-notify-what-notifies unbalanced'
    # every frame that still cites the old pin is the one non-KC6 frame left alone
    assert [s[1] for s in SECTIONS if _OLD165 in s[3]] == ['lessons-card-hidden-by-cap'], 'pass165: old pin left elsewhere'
    print('crew pass 165: changed %d sections (kc10 titles and captions on 18, one chip; captions on %d), added 0; screens %d' % (len(_changed165), len(_changed165) - 18, len(SECTIONS)))
