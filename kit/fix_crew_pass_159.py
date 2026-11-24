"""Crew pass 159: which watch frames are Beta, and the Starts when picker draws five choices (lead ruling, 2026-11-24).
Executed by crew.py (exec in its namespace, LAST, after pass 158). It CHANGES existing sections only and adds and removes none.

App read only through `git show origin/main:<path>` on repo/orbyn-engineering (origin/main a74e23b7e; HEAD never moved).

Rule: a part is Beta only where the web draws it AND a test covers it; otherwise it is Planned. The service side is covered by
crates/orbyn-core/src/crew/tests/background_watch.rs and tests/background.rs. The run route (#1354) is not built, so "Open the run" stays Planned.

(A) WATCH LABELS. The 20 watch-* frames of groups 9 and 22 drop "Planned, not built: the `watch` kind", the header Planned pill, the
    "Watch is Planned" and "Watches are Planned" pills. Where a frame draws something the web does not draw, or draws in other words, or
    draws without a test, that one element carries its own small Planned pill (title says which test or file) and the caption names it.
    Whole-frame Beta: watch-needsyou, watch-setup, -setup-template, -setup-error, -setup-narrow, watch-passing, -failing, -recovered.
    Beta with Planned parts: watch-setup-refused (the refusal sentence), watch-setup-saved and watch-list (the count line and the baseline/no-model notes:
    drawn, no test), watch-failing-baseline, watch-failing-template, watch-still-failing, watch-paused, -paused-passing, -paused-failing,
    -paused-could-not-run, watch-command-error, watch-history (the not-listed line) (banner words and other elements the app words differently or does not draw).
    No watch-* title carries " (Planned)", so the TOC has no suffix to change.
(B) STARTS WHEN. 14 dialog frames (background-new, -new-label, -new-schedule and the 11 background-create-daily-*) drew four choices; the app draws
    five (STARTS in BackgroundCreate.tsx, Eng 1 confirmed the fifth is intended): CI fails, An issue gets a label, On a schedule,
    A dependency update opens, Watch. Each gets `<span>Watch</span>` as the fifth.

Every replacement asserts its number of occurrences; sections not named are asserted equal before and after; ids, groups, titles and order are
asserted stable. Idempotent: a second exec finds its marker and does nothing. Alone: python3 kit/fix_crew_pass_159.py
"""
import os as _os
from html.parser import HTMLParser as _HP159

if 'SECTIONS' not in globals():
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_APP159 = 'origin/main a74e23b7e'
_P159_MARK = 'Beta, except where a pill on this frame says Planned (pass 159'

_HP = '<span class="cwpv" title="Planned: not built in the beta">Planned</span>'
_P159_STARTS_OLD = '<span>A dependency update opens</span></div></div>'
_P159_STARTS_NEW = '<span>A dependency update opens</span><span>Watch</span></div></div>'
_P159_PICKER = ['background-new', 'background-new-label', 'background-new-schedule', 'background-create-daily-max', 'background-create-daily-min',
                'background-create-daily-invalid', 'background-create-daily-range-per-run', 'background-create-daily-range-empty',
                'background-create-daily-range-hours', 'background-create-daily-range-name-label', 'background-create-daily-range-narrow',
                'background-create-daily-refused-runs', 'background-create-daily-refused-turns', 'background-create-daily-narrow']


def _p159_pill(why):
    return '<span class="cwpv" style="height:16px;margin-left:6px;vertical-align:middle" title="' + why + '">Planned</span>'


_PRE_OLD_START = 'Planned, not built: the `watch` kind. Today a background crew has four trigger kinds'
_PRE_OLD_END = 'none of it is built.'
_PRE_NEW = (
    'Beta, except where a pill on this frame says Planned (pass 159, read at ' + _APP159 + '). The rule: a part is Beta only where the web draws it and a test covers it; otherwise it is Planned. '
    'Service, in crates/orbyn-core/src/crew/tests/background_watch.rs: a failing baseline raises nothing and only pass and fail changes are rows '
    '(the_state_machine_raises_nothing_on_a_baseline_and_only_pass_fail_changes_are_rows), one Needs you row per change that a pass resolves '
    '(a_failing_watch_raises_one_needs_you_row_and_a_pass_again_resolves_it), three checks in a row that could not run raise one row '
    '(three_checks_that_could_not_run_raise_one_row_and_a_check_that_runs_resolves_it), the 5 minute cut-off '
    '(a_command_that_runs_too_long_is_stopped_and_is_could_not_run_timed_out), the redacted tail of 20 lines or 2 KiB '
    '(the_kept_tail_is_the_last_twenty_lines_and_two_kib_and_never_splits_a_character, the_runner_runs_in_the_checkout_and_keeps_a_redacted_tail), '
    'one start of the template per change (a_template_watch_starts_one_run_and_nothing_while_nothing_changes), and the watch read, history and turn-off '
    '(the_watch_reads_page_the_history_and_refuse_a_crew_that_is_not_a_watch, turning_a_watch_off_writes_one_turned_off_row_and_hides_its_row). '
    'In tests/background.rs: a_watch_command_and_schedule_are_checked_strictly (command 1 to 500 characters, every N hours 1 to 720) and '
    'a_project_holds_ten_watches_and_an_update_into_one_counts_too. “No network” is the app’s own help text; no test I read asserts it, and no test asserts '
    'a count of 24 checks a day beyond the 1 hour floor.')

_TAIL_OLD_START = ' Sample data: names, commands, times and results are examples.'
_TAIL_NEW = (' Sample data: names, commands, times and results are examples. Source: Kiro Crew docs, reviewed for ideas, nothing copied; plan row KC6 (docs/crew.md “Kiro Crew features”) '
             'and parity row M26 (docs/parity.md). App read at ' + _APP159 + ': crates/orbyn-core/src/crew/background.rs (WATCH_COMMAND_MAX 500, SETTING_MAX 100 for the other settings), '
             'the two Rust test files above and web/src/features/crew/autopilot/approvals/ (BackgroundCreate.tsx, Background.tsx, WatchPanel.tsx, watchModel.ts, watchScreens.tsx and the tests '
             'background.test.tsx, watch.test.tsx and watchModel.test.ts) with web/src/features/crew/needsyou/inbox.test.tsx. BackgroundCreate.tsx draws “Starts when” with no chip, so a watch is one more choice '
             'in that picker, not a “Kind” picker.')

_T = 'background.test.tsx'
_W = 'watch.test.tsx'
_M = 'watchModel.test.ts'
_EV = {
    'watch-needsyou': ' Web, covered: inbox.test.tsx “lists a failing watch and one whose checks could not run beside a background run, and Open asks the Background tab for that watch” (the two rows, their words, the Needs you 3 and Background 3 chips, Open) and assemble.test.ts “a watch that turned failing and one whose checks could not run are two rows, each opened at its own watch”.',
    'watch-setup': ' Web, covered: ' + _T + ' “offers Watch with its command, schedule and failing action, and asks for no model budget when it only raises Needs you” and “creates a watch that raises Needs you, with the defaults its body has to carry, and lists it not checked yet”.',
    'watch-setup-template': ' Web, covered: ' + _T + ' “asks for the template and its budgets when a failing result should start the crew’s run” (the order, the budgets, “Budget for each run the watch starts.”) and “sends the template and the budgets a watch that starts a run was given”.',
    'watch-setup-error': ' Web, covered: ' + _T + ' “shows the command and schedule ranges, and keeps Create off until both are in range”; the service refuses the same ranges (a_watch_command_and_schedule_are_checked_strictly).',
    'watch-setup-refused': ' Web, covered: ' + _T + ' “shows the service’s refusal of a denied command under Command, and drops it when the command is edited”. Planned: the sentence drawn here. The service and that test say “That command is not allowed: force-push, history rewrite or any push to main.” (a_watch_command_and_schedule_are_checked_strictly), not “This command is refused by N5: …”, so the pill sits on the drawn sentence.',
    'watch-setup-narrow': ' Web, covered: the fields and words are those of watch-setup (same tests). Not covered by a test: the 520 px layout itself, the 488 px dialog and the wrapping of the choices; jsdom has no layout. That is a limit of the evidence, not a Planned label.',
    'watch-setup-saved': ' Web, covered: ' + _T + ' “creates a watch that raises Needs you, with the defaults its body has to carry, and lists it not checked yet” (the row, Off, Not checked yet). Planned: the line “2 of 10 watches in this project.” and the box “The first check is a baseline”: Background.tsx draws both, no test asserts either. The app draws no toast after Create (Background.tsx), and no test asserts that either.',
    'watch-list': ' Web, covered: ' + _W + ' “lists a watch beside the other crews with its command, its schedule and action, and its state, in the same columns”; ' + _M + ' “draws the state chip the design draws, Paused before any state when the switch is off, and Not checked yet before the baseline” and “draws the list’s check line in each state, with the failing since a later check did not change”. Planned: the line “4 of 10 watches in this project.” and the box “A watch makes no model call”: Background.tsx draws both, no test asserts either.',
    'watch-passing': ' Web, covered: ' + _W + ' “a quiet pass says nothing is raised and names the baseline”, “opens a watch’s page from its row, with the state, the facts a check keeps, the redacted tail and only the changes of result” and “turns a watch off from its page through the route, and keeps the page on what the read answered”.',
    'watch-failing': ' Web, covered: ' + _W + ' “opens a watch’s page from its row, with the state, the facts a check keeps, the redacted tail and only the changes of result” (the banner, Open in Needs you, one output box, the change rows) and ' + _M + ' “a change to failing raises once and offers Open in Needs you”. The test asserts the button is there; the inbox side of Open is covered by inbox.test.tsx.',
    'watch-failing-baseline': ' Web, covered: ' + _W + ' “a failing baseline reads Failing, says a first failing check never raises, and offers no Needs you action”; service: the_state_machine_raises_nothing_on_a_baseline_and_only_pass_fail_changes_are_rows and a_recovery_from_a_failing_baseline_writes_passing_with_no_action. Planned: the banner sentence drawn here (the app says “The first check, on <date>, exited 1. A first failing check never raises: the watch reads Failing, and no Needs you row opens until a check fails after a pass.”, watchModel.ts).',
    'watch-failing-template': ' Web, covered: ' + _M + ' “a change that started the template names it and offers Open the run” (the title and the first sentence); service: a_template_watch_starts_one_run_and_nothing_while_nothing_changes. Planned: “Open the run” (the run route, #1354: the app’s button only returns to the list, Background.tsx onOpenRun), the sentence about the run’s state, the change row “Could not start Fix failing CI: …” and the baseline row “Recorded. A first check never starts a run.” (the app says “Recorded. A first check never raises.”).',
    'watch-still-failing': ' Web, covered: ' + _M + ' “a later failing check is Still failing and raises nothing new” (the title, “It raised once, at <time>”, no action). Planned: the rest of the banner sentence, the “(the one before: exit 1)” part of Last checked, the output title “replaces the one from 15:02”, and the line under the table (the app says “Checks that found the same result as the one before are not listed.”, which no test asserts for a failing watch).',
    'watch-recovered': ' Web, covered: ' + _W + ' “a watch that just passed again says so, names the row it resolved, and keeps its changes” and ' + _M + ' “names the row an earlier pass resolved, and for a watch that is off says it checks no more”; service: a_failing_watch_raises_one_needs_you_row_and_a_pass_again_resolves_it.',
    'watch-paused': ' Web, covered: ' + _W + ' “a paused watch says no check runs and what the next check is compared with” (the state, Turn on, “Turned off by you” in the changes) and ' + _M + ' “a watch that is off says no check runs and what the next check is compared with”. Planned: the banner words drawn here (the app says “Paused: it is off” and a longer sentence, watchModel.ts).',
    'watch-paused-passing': ' Web, covered: ' + _W + ' “a paused watch says no check runs and what the next check is compared with” and ' + _M + ' “names the row an earlier pass resolved, and for a watch that is off says it checks no more” (Next check: None while it is off). Planned: the banner words drawn here (the app says “Paused: it is off” and a longer sentence).',
    'watch-paused-failing': ' Web, covered: ' + _M + ' “a paused watch claims nothing about a row: its last result stays in the facts” (Last checked keeps the exit code, Next check: None while it is off) and ' + _W + ' “a paused watch says no check runs and what the next check is compared with”. Planned: the banner words drawn here.',
    'watch-paused-could-not-run': ' Web, covered: ' + _M + ' “a check that could not run still says when the next one is due” (for a watch that is off: None while it is off) and ' + _W + ' “a paused watch says no check runs and what the next check is compared with”. Planned: the banner words; the facts “3 checks in a row, since …” and “One row, raised at 12:02” (the app says “3 checks in a row” and “One row, raised after the third check in a row”); and the Latest output box, which the app does not draw for a check that could not run (' + _W + ' “a check that could not run is its own page, with no tail and its own words” asserts none).',
    'watch-command-error': ' Web, covered: ' + _W + ' “a check that could not run is its own page, with no tail and its own words” (the title “Could not run: timed out”, “This is not a failing result.”, “3 checks in a row”, Next check) and ' + _M + ' “a check that could not run is its own state, and three in a row raise one row”; service: three_checks_that_could_not_run_raise_one_row_and_a_check_that_runs_resolves_it. Planned: the rest of the banner sentence; the facts “3 checks in a row, since …” and “One row, raised at 12:02, updated at each later check”; and the Latest output box, which the app does not draw (the same test asserts none).',
    'watch-history': ' Web, covered: ' + _W + ' “draws the newest kept tail as the change detail under the table, where a watch’s page draws no second box” and “a passing watch carries no note about checks that found the same result: that sentence is the history’s, and only a failing watch’s last check is not listed”; ' + _M + ' “lists only changes of result, says what each did, and names an exit it has no number for as a dash”. Planned: the line “Checks that found the same result as the one before are not listed.” under the table. The app draws it only for a failing watch whose last check is not listed, and watch.test.tsx asserts none for a passing one, which is the watch this frame shows.',
}

# ---- caption patches per frame (old, new, count), applied to the middle part of the caption
_MID = {
    'watch-needsyou': [
        ('None carries a risk or reversibility chip.', 'The frame draws no risk or reversibility chip on them; no test asserts that.'),
        ('Both rows resolve themselves when a check passes (watch-recovered): nobody clears them.', 'Both rows resolve themselves when a check passes (watch-recovered; the service test above for the failing row, and the same for the could-not-run row): nobody clears them.'),
    ],
    'watch-setup': [
        ('(1 to 500 characters, Eng 4’s decision; every other trigger setting is 1 to 100 today)', '(1 to 500 characters; every other trigger setting is 1 to 100)'),
        ('(the code does that today only for re-running a task’s checks, rerun.rs)', '(the service refuses a denied command at create, as watch-setup-refused draws, and a command refused at a check is “could not run: refused”)'),
    ],
    'watch-setup-refused': [
        ('Open question for the service: the sentences for “unreadable” and “blast” are not written in the app.', 'The service words the other outcomes too: “That command is empty or has an open quote.” for an unreadable command (a_watch_command_and_schedule_are_checked_strictly); the blast sentence is not asserted by any test I read.'),
        ('(screen.rs: “a refusal names the rule and never the command”)', '(the service sentence names the rule and not the command)'),
        ('Drawn: N5, “force-push, history rewrite or any push to main”, the rule names being those of hard.rs.', 'Drawn: “This command is refused by N5: force-push, history rewrite or any push to main.” The app shows the service’s sentence, “That command is not allowed: force-push, history rewrite or any push to main.”.'),
    ],
    'watch-setup-saved': [
        ('Nothing is announced: the form has no toast today.', 'The form draws no toast (Background.tsx).'),
    ],
    'watch-failing': [
        ('A change that happens while the watch is off is raised the same way, once, on the first check after it is turned on (watch-paused).', 'A change that happens while the watch is off is meant to be acted on once, on the first check after it is turned on (watch-paused); the service test a_failing_watch_asks_for_the_person_again_when_it_is_turned_back_on covers a watch that is still failing when turned back on.'),
    ],
    'watch-failing-baseline': [
        ('Planned, not built: the first check after a watch is turned on failed. Ruled in pass 151.', 'The first check after a watch is turned on failed. Ruled in pass 151.'),
        ('The banner reads: “First check failed. It is recorded as the baseline and does not raise. It raises if the check passes and then fails again.” The title “Failing: baseline” is the built page’s own; the ruled sentence is the design (the built text is longer).', 'The banner drawn reads: “First check failed. It is recorded as the baseline and does not raise. It raises if the check passes and then fails again.” The title “Failing: baseline” is the app’s own; the sentence is the ruled design and is Planned (the built text is longer).'),
    ],
    'watch-paused': [
        ('if it is still failing, nothing is raised again.', 'if it is still failing, the service asks about the unresolved failure again: its Needs you row comes back (a_failing_watch_asks_for_the_person_again_when_it_is_turned_back_on).'),
        ('When it is turned on, the next check is compared with that stored last result, not treated as new: if the result changed while it was off, that change is acted on once, on the first check after it is turned on (a pass is “Passing again” and resolves the row);', 'When it is turned on, the next check is compared with that stored last result, not treated as new (the app says so on the page it draws; no service test asserts a change during the pause being acted on once): a pass after it is turned back on is “Passing again” and resolves the row (the same service test);'),
    ],
    'watch-paused-passing': [
        ('Planned, not built: a watch that is off after a check has already read a result. Ruled in pass 151.', 'A watch that is off after a check has already read a result. Ruled in pass 151.'),
    ],
    'watch-paused-failing': [
        ('Planned, not built: a watch that is off after a check has already read a result. Ruled in pass 151.', 'A watch that is off after a check has already read a result. Ruled in pass 151.'),
        ('The built page says “Paused: it is off” and a longer sentence today (watchModel.ts); the ruled words are the design.', 'The app says “Paused: it is off” and a longer sentence (watchModel.ts); the ruled words are the design and are Planned.'),
    ],
    'watch-paused-could-not-run': [
        ('Planned, not built: a watch that is off after a check has already read a result. Ruled in pass 151.', 'A watch that is off after a check has already read a result. Ruled in pass 151.'),
    ],
    'watch-command-error': [
        ('The page keeps the exit code (none here: the check was cut off) and a redacted tail of the latest output, the last 20 lines, 2 KiB at most.', 'The page keeps the exit code (none here: the check was cut off). The frame also draws a redacted tail of the latest output; the app draws none for a check that could not run, so that box is Planned.'),
        ('After 3 in a row the watch raises one row in Needs you (watch-needsyou); while the errors go on that row is updated, not repeated.', 'After 3 in a row the watch raises one row in Needs you (watch-needsyou); while the errors go on that row is meant to be updated, not repeated (the service tests above cover the one row and the resolve).'),
    ],
    'watch-history': [
        ('The list is meant to show each change once.', 'Each change is one row (the table test above).'),
    ],
}

# ---- picture patches per frame: (old, new, count)
_PH = '<h6>'
_PIC = {
    'watch-history': [
        ('Checks that found the same result as the one before are not listed.</span>', 'Checks that found the same result as the one before are not listed.' + _p159_pill('Planned: the app draws this line only for a failing watch; this watch last passed, and watch.test.tsx asserts none for a passing one') + '</span>'),
    ],
    'watch-setup-refused': [
        ('any push to main.</span>', 'any push to main.' + _p159_pill('Planned: the app shows the service’s sentence, “That command is not allowed: force-push, history rewrite or any push to main.” (background.test.tsx, crew::tests::background); this wording is the design’s') + '</span>'),
    ],
    'watch-setup-saved': [
        ('2 of 10 watches in this project.</span>', '2 of 10 watches in this project.' + _p159_pill('Planned: the app draws this line (Background.tsx) but no test asserts it') + '</span>'),
        ('<h6>The first check is a baseline</h6>', '<h6>The first check is a baseline' + _p159_pill('Planned: the app draws this box (Background.tsx) but no test asserts it') + '</h6>'),
    ],
    'watch-list': [
        ('4 of 10 watches in this project.</span>', '4 of 10 watches in this project.' + _p159_pill('Planned: the app draws this line (Background.tsx) but no test asserts it') + '</span>'),
        ('<h6>A watch makes no model call</h6>', '<h6>A watch makes no model call' + _p159_pill('Planned: the app draws this box (Background.tsx) but no test asserts it') + '</h6>'),
    ],
    'watch-failing-baseline': [
        ('<h6>Failing: baseline</h6>', '<h6>Failing: baseline' + _p159_pill('Planned: the banner sentence is the design’s; the app says “The first check, on <date>, exited 1. A first failing check never raises: the watch reads Failing, and no Needs you row opens until a check fails after a pass.” (watchModel.ts)') + '</h6>'),
    ],
    'watch-failing-template': [
        ('<h6>Failing: started Fix failing CI</h6>', '<h6>Failing: started Fix failing CI' + _p159_pill('Planned: the sentence about the run’s state (Running · 3 min, its own budget) is not drawn by the app; the title and the first sentence are covered by watchModel.test.ts') + '</h6>'),
        ('<span class="btn" style="height:26px;font-size:12px">Open the run</span>', '<span class="btn" style="height:26px;font-size:12px">Open the run</span>' + _p159_pill('Planned: the run route (#1354) is not built; the app’s button only returns to the list')),
        ('Could not start Fix failing CI: its 2 runs for today are used. The Needs you row stays raised.</span>', 'Could not start Fix failing CI: its 2 runs for today are used. The Needs you row stays raised.' + _p159_pill('Planned: no test asserts this row in the app') + '</span>'),
        ('Recorded. A first check never starts a run.</span>', 'Recorded. A first check never starts a run.' + _p159_pill('Planned: the app says “Recorded. A first check never raises.”') + '</span>'),
    ],
    'watch-still-failing': [
        ('<h6>Still failing: already raised</h6>', '<h6>Still failing: already raised' + _p159_pill('Planned: the rest of the banner sentence and “(the one before: exit 1)” in Last checked are not drawn by the app; the title and “It raised once, at <time>” are covered by watchModel.test.ts') + '</h6>'),
        ('replaces the one from 15:02 · the last 20 lines, 2 KiB at most, secrets hidden</h6>', 'replaces the one from 15:02 · the last 20 lines, 2 KiB at most, secrets hidden' + _p159_pill('Planned: the app’s title has no “replaces the one from …”') + '</h6>'),
        ('The checks at 15:02 and 16:02 did not change pass or fail and are not listed.', 'The checks at 15:02 and 16:02 did not change pass or fail and are not listed.' + _p159_pill('Planned: the app says “Checks that found the same result as the one before are not listed.” and no test asserts it for a failing watch')),
    ],
    'watch-paused': [('<h6>Paused</h6>', '<h6>Paused' + _p159_pill('Planned: the banner words are the design’s; the app says “Paused: it is off” and a longer sentence (watchModel.ts)') + '</h6>')],
    'watch-paused-passing': [('<h6>Paused</h6>', '<h6>Paused' + _p159_pill('Planned: the banner words are the design’s; the app says “Paused: it is off” and a longer sentence (watchModel.ts)') + '</h6>')],
    'watch-paused-failing': [('<h6>Paused</h6>', '<h6>Paused' + _p159_pill('Planned: the banner words are the design’s; the app says “Paused: it is off” and a longer sentence (watchModel.ts)') + '</h6>')],
    'watch-paused-could-not-run': [
        ('<h6>Paused</h6>', '<h6>Paused' + _p159_pill('Planned: the banner words are the design’s; the app says “Paused: it is off” and a longer sentence (watchModel.ts)') + '</h6>'),
        ('<b>3 checks in a row, since Sat 7 Nov, 00:02</b>', '<b>3 checks in a row, since Sat 7 Nov, 00:02' + _p159_pill('Planned: the app says “3 checks in a row”') + '</b>'),
        ('<b>One row, raised at 12:02</b>', '<b>One row, raised at 12:02' + _p159_pill('Planned: the app says “One row, raised after the third check in a row”') + '</b>'),
        ('cut off, no exit code · the last 20 lines, 2 KiB at most, secrets hidden</h6>', 'cut off, no exit code · the last 20 lines, 2 KiB at most, secrets hidden' + _p159_pill('Planned: the app draws no output box for a check that could not run (watch.test.tsx)') + '</h6>'),
    ],
    'watch-command-error': [
        ('<h6>Could not run: timed out</h6>', '<h6>Could not run: timed out' + _p159_pill('Planned: the rest of the banner sentence is the design’s; the app says “The last check could not run: timed out. This is not a failing result. Three checks in a row could not run, so one row is in Needs you; later errors update that row and do not add another.” The title is covered by watch.test.tsx') + '</h6>'),
        ('<b>3 checks in a row, since Sat 7 Nov, 00:02</b>', '<b>3 checks in a row, since Sat 7 Nov, 00:02' + _p159_pill('Planned: the app says “3 checks in a row”') + '</b>'),
        ('<b>One row, raised at 12:02, updated at each later check</b>', '<b>One row, raised at 12:02, updated at each later check' + _p159_pill('Planned: the app says “One row, raised after the third check in a row”') + '</b>'),
        ('cut off, no exit code · the last 20 lines, 2 KiB at most, secrets hidden</h6>', 'cut off, no exit code · the last 20 lines, 2 KiB at most, secrets hidden' + _p159_pill('Planned: the app draws no output box for a check that could not run (watch.test.tsx)') + '</h6>'),
    ],
}

_P159_WATCH = [s[1] for s in SECTIONS if s[1].startswith('watch-') and s[3].startswith(_PRE_OLD_START)]
_P159_WHOLE = ['watch-needsyou', 'watch-setup', 'watch-setup-template', 'watch-setup-error', 'watch-setup-narrow', 'watch-passing', 'watch-failing', 'watch-recovered']
_P159_HDR_PILL = '<span class="cwpv">Preview</span>' + _HP + '</h3>'

if any(_P159_MARK in s[3] for s in SECTIONS):
    print('crew pass 159: already applied, nothing to do')
else:
    _P159_BEFORE = list(SECTIONS)
    _p159_changed = {}

    def _p159_rep(s, old, new, n=1):
        assert s.count(old) == n, ('pass159 rep', s.count(old), n, old[:90])
        return s.replace(old, new)

    assert len(_P159_WATCH) == 20, ('pass159 watch frames', len(_P159_WATCH), _P159_WATCH)
    assert set(_EV) == set(_P159_WATCH), set(_EV) ^ set(_P159_WATCH)
    assert len(_P159_PICKER) == 14
    for _k, (_g, _id, _title, _cap, _pic) in enumerate(SECTIONS):
        _o = (_cap, _pic)
        if _id in _P159_PICKER:
            _pic = _p159_rep(_pic, _P159_STARTS_OLD, _P159_STARTS_NEW)
            _five = (' Starts when draws the app’s five choices in its order and words: CI fails, An issue gets a label, On a schedule, A dependency update opens and Watch '
                     '(BackgroundCreate.tsx STARTS, read at ' + _APP159 + '; Eng 1 confirmed the fifth is intended; background.test.tsx “offers Watch with its command, schedule and failing action, and asks for no model budget when it only raises Needs you”). '
                     'Choosing Watch swaps the fields below it for the ones of watch-setup.')
            if _id == 'background-new':
                _cap = _p159_rep(_cap, 'what starts it (CI fails, an issue gets a label, a schedule, a dependency update)', 'what starts it (CI fails, an issue gets a label, a schedule, a dependency update opens, or a watch: five choices)')
            _cap = _cap + _five
        if _id in _P159_WATCH:
            _a = _cap.find(_PRE_OLD_START)
            assert _a == 0
            _b = _cap.find(_PRE_OLD_END) + len(_PRE_OLD_END)
            assert _b > len(_PRE_OLD_END)
            _t = _cap.find(_TAIL_OLD_START)
            assert _t > _b
            _mid = _cap[_b:_t]
            for _old, _new in _MID.get(_id, []):
                _mid = _p159_rep(_mid, _old, _new)
            assert 'Planned, not built' not in _mid, ('pass159: Planned, not built left in', _id, _mid[_mid.find('Planned, not built'):][:80])
            _cap = _PRE_NEW + _EV[_id] + _mid + _TAIL_NEW
            # pictures: the labels come off, and only the named elements carry a pill
            if _id in ('watch-setup', 'watch-setup-template', 'watch-setup-error', 'watch-setup-refused', 'watch-setup-narrow'):
                _pic = _p159_rep(_pic, '<span class="cwpv" title="Planned: not built in the beta">Watch is Planned</span>', '')
            else:
                _pic = _p159_rep(_pic, _P159_HDR_PILL, '<span class="cwpv">Preview</span></h3>')
            if _id in ('watch-setup-saved', 'watch-list'):
                _pic = _p159_rep(_pic, '<span class="cwpv">Watches are Planned</span>', '')
            for _old, _new in _PIC.get(_id, []):
                _pic = _p159_rep(_pic, _old, _new)
            if _id in _P159_WHOLE:
                assert 'Planned' not in _pic.replace('Per-crew Autopilot is Planned.', ''), ('pass159: Planned left in a whole-Beta frame', _id)
        if (_cap, _pic) != _o:
            _p159_changed[_id] = (_cap != _o[0], _pic != _o[1])
            SECTIONS[_k] = (_g, _id, _title, _cap, _pic)

    # ---- checks
    assert [s[1] for s in SECTIONS] == [s[1] for s in _P159_BEFORE] and len(SECTIONS) == len(_P159_BEFORE)
    for _a, _b in zip(_P159_BEFORE, SECTIONS):
        assert _a[:3] == _b[:3], ('pass159: group, id or title changed', _a[1])
        if _a[1] not in _p159_changed:
            assert _a == _b, ('pass159: an unlisted section changed', _a[1])
    assert len(_p159_changed) == len(_P159_WATCH) + len(_P159_PICKER) == 34, len(_p159_changed)
    _pics = sorted(i for i, (c, p) in _p159_changed.items() if p)
    assert len(_pics) == 34 - 0, ('pass159 picture count', len(_pics), _pics)
    for _s in SECTIONS:
        if _s[1] in _P159_PICKER:
            assert _s[4].count('<span>Watch</span>') == 1, _s[1]
        if _s[1].startswith('watch-') and _s[1] in _P159_WATCH:
            assert 'Watch is Planned' not in _s[4] and 'Watches are Planned' not in _s[4], _s[1]
            assert _HP not in _s[4], ('pass159: header pill still there', _s[1])
            assert _s[3].count(_P159_MARK) == 1, _s[1]

    class _Bal159(_HP159):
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

    for _i in _p159_changed:
        _html = next(s[4] for s in SECTIONS if s[1] == _i)
        _b = _Bal159()
        _b.feed(_html)
        assert _b.bad == 0 and not _b.stack, ('pass159: unbalanced', _i, _b.bad, _b.stack[:3])
    print('crew pass 159: changed %d sections (%d pictures: %s), added 0; screens %d' % (len(_p159_changed), len(_pics), ', '.join(_pics), len(SECTIONS)))
