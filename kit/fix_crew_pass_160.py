"""Crew pass 160: the 12 partly-Planned watch frames drawn in the app's own words (lead ruling, 2026-11-24: the app's words win unless one is wrong).
Executed by crew.py (exec in its namespace, LAST, after pass 159). It CHANGES existing sections only and adds and removes none.

App read only through `git show origin/main:<path>` on repo/orbyn-engineering (origin/main a74e23b7e; HEAD never moved):
web/src/features/crew/autopilot/approvals/ watchModel.ts, WatchPanel.tsx, Background.tsx, BackgroundCreate.tsx and the tests watch.test.tsx,
watchModel.test.ts, background.test.tsx; crates/orbyn-core/src/crew/watch.rs and tests/background_watch.rs.

Pass 159 labelled these frames with small Planned pills where the web draws other words or has no test. Now every element is redrawn to the app's
words and structure; a pill is dropped where the app draws the element and a test covers it, and kept only for "Open the run" (run route #1354,
not built) and for elements the app draws that no test asserts (the count line and the two boxes under the list, the line under a still-failing
table, the Needs you fact of a check that could not run). Anything the app does not draw is removed from the picture (the Latest output box of a
check that could not run, the sentence about a run's state, the "Could not start" row, the note under a passing watch's history).

Every replacement asserts its number of occurrences; sections not named are asserted equal before and after; ids, groups, titles and order are
asserted stable. Idempotent: a second exec finds its marker and does nothing. Alone: python3 kit/fix_crew_pass_160.py
"""
import os as _os
import re as _re160
from html.parser import HTMLParser as _HP160

if 'SECTIONS' not in globals():
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_P160_MARK = 'App words (pass 160).'
_W160, _M160, _T160 = 'watch.test.tsx', 'watchModel.test.ts', 'background.test.tsx'
_PILL160 = r'<span class="cwpv" style="height:16px;margin-left:6px;vertical-align:middle" title="[^"]*">Planned</span>'


def _p160_pill(why):
    return '<span class="cwpv" style="height:16px;margin-left:6px;vertical-align:middle" title="' + why + '">Planned</span>'


_PAUSED_TEXT = ('No check runs while it is off. When you turn it on, the next check is compared with that last result. '
                'A change during the pause is acted on once, on the first check after you turn it on.')
_PAUSED_OLD_MID = ('The banner has the title “Paused” and one line; read together they are “Paused. Last check <time>: <state>. Resume to check again.” '
                   'The chip is Paused and the switch reads Off, with Turn on. The banner is plain, not amber, and has no action: nothing is raised or resolved while it is off.')
_PAUSED_NEW_MID = ('The banner has the title “Paused: it is off” and the app’s sentence (“' + _PAUSED_TEXT + '”); it names no result, so the facts box carries the last check. '
                   'The chip is Paused and the switch reads Off, with Turn on. The banner is plain, not amber, and has no action.')
_PAUSED_EV_TAIL = (' The banner now draws the app’s words. Unverified: the sentence “A change during the pause is acted on once, on the first check after you turn it on.” '
                   'No test asserts it, and a_failing_watch_asks_for_the_person_again_when_it_is_turned_back_on shows a still-failing watch’s row coming back on turn-on; it is flagged to Eng 1 in the pass 160 audit note.')

# ---- caption: (old evidence sentence is looked up in _EV; new evidence sentence here), then middle patches (old, new)
_EV160 = {
    'watch-setup-refused': (
        ' ' + _P160_MARK + ' Web, covered: ' + _T160 + ' “shows the service’s refusal of a denied command under Command, and drops it when the command is edited” '
        '(the sentence under Command, the field marked invalid, Create on again once the command is edited). The frame draws that sentence, '
        '“That command is not allowed: force-push, history rewrite or any push to main.”, which the service words (a_watch_command_and_schedule_are_checked_strictly). '
        'No pill remains on this frame.'),
    'watch-setup-saved': (
        ' ' + _P160_MARK + ' Web, covered: ' + _T160 + ' “creates a watch that raises Needs you, with the defaults its body has to carry, and lists it not checked yet” (the row, Off, Not checked yet). '
        'Drawn in the order Background.tsx draws it: the count line, the box “A watch makes no model call”, the box “The first check is a baseline”, then “Per-crew Autopilot is Planned.”. '
        'Planned: the count line “2 of 10 watches in this project.” and the two boxes: the app draws all three and no test asserts any of them. '
        'The app draws no toast after Create (Background.tsx), and no test asserts that either.'),
    'watch-list': (
        ' ' + _P160_MARK + ' Web, covered: ' + _W160 + ' “lists a watch beside the other crews with its command, its schedule and action, and its state, in the same columns”; '
        + _M160 + ' “draws the state chip the design draws, Paused before any state when the switch is off, and Not checked yet before the baseline” and '
        '“draws the list’s check line in each state, with the failing since a later check did not change”. '
        'Drawn in the order Background.tsx draws it: the count line, the box “A watch makes no model call”, then “Per-crew Autopilot is Planned.”. '
        'Planned: the line “4 of 10 watches in this project.” and the box “A watch makes no model call”: the app draws both and no test asserts either.'),
    'watch-failing-baseline': (
        ' ' + _P160_MARK + ' Web, covered: ' + _W160 + ' “a failing baseline reads Failing, says a first failing check never raises, and offers no Needs you action” '
        '(the title, “first failing check never raises”, no Open in Needs you, the tail) and ' + _M160 + ' “a first failing check is the baseline: it reads Failing, never raises, and offers no Needs you action” '
        '(also “no Needs you row opens until a check fails after a pass”); service: the_state_machine_raises_nothing_on_a_baseline_and_only_pass_fail_changes_are_rows and '
        'a_recovery_from_a_failing_baseline_writes_passing_with_no_action. The banner now draws the app’s whole sentence. No pill remains on this frame.'),
    'watch-failing-template': (
        ' ' + _P160_MARK + ' Web, covered: ' + _M160 + ' “a change that started the template names it and offers Open the run” (the title and “started one run of the Fix failing CI template”); '
        + _W160 + ' “opens a watch’s page from its row, with the state, the facts a check keeps, the redacted tail and only the changes of result” and ' + _M160 + ' '
        '“lists only changes of result, says what each did, and names an exit it has no number for as a dash” (“Raised in Needs you.”, “Resolved the Needs you row from …”, “Recorded. A first check never raises.”); '
        'service: a_template_watch_starts_one_run_and_nothing_while_nothing_changes (a refused start is written as needs_you and leaves the row raised). '
        'Planned: “Open the run” (the run route, #1354, is not built: the app’s button only returns to the list, Background.tsx onOpenRun). '
        'Gone because the app draws neither: the sentence about the run’s state and the row “Could not start Fix failing CI: …”.'),
    'watch-still-failing': (
        ' ' + _P160_MARK + ' Web, covered: ' + _M160 + ' “a later failing check is Still failing and raises nothing new” (the title, “It raised once, at 14:02”, no action) and '
        '“keeps the latest output of a failing check and draws none for a quiet pass” (the output title). The banner is the app’s whole sentence and is drawn amber, as the app draws a Failing watch’s banner (WatchPanel.tsx); '
        'the test asserts its “It raised once, at …” part. Planned: the line under the table, “Checks that found the same result as the one before are not listed.”: '
        'the app draws it for a failing watch whose last check is not listed (watchModel.ts) and no test asserts it.'),
    'watch-paused': (
        ' ' + _P160_MARK + ' Web, covered: ' + _W160 + ' “a paused watch says no check runs and what the next check is compared with” (the title “Paused: it is off”, “No check runs while it is off.”, '
        '“compared with that last result”, Turn on, “Turned off by you” in the changes) and ' + _M160 + ' “a paused watch claims nothing about a row: its last result stays in the facts” (the banner text word for word) '
        'and “a watch that is off says no check runs and what the next check is compared with”. No pill remains on this frame.' + _PAUSED_EV_TAIL),
    'watch-paused-passing': (
        ' ' + _P160_MARK + ' Web, covered: ' + _W160 + ' “a paused watch says no check runs and what the next check is compared with” and ' + _M160 + ' “a paused watch claims nothing about a row: its last result stays in the facts” '
        '(the banner text word for word) and “names the row an earlier pass resolved, and for a watch that is off says it checks no more” (Next check: None while it is off). No pill remains on this frame.' + _PAUSED_EV_TAIL),
    'watch-paused-failing': (
        ' ' + _P160_MARK + ' Web, covered: ' + _M160 + ' “a paused watch claims nothing about a row: its last result stays in the facts” (the banner text word for word, no “raised”; Last checked keeps the exit code, Next check: None while it is off) and '
        + _W160 + ' “a paused watch says no check runs and what the next check is compared with”. No pill remains on this frame.' + _PAUSED_EV_TAIL),
    'watch-paused-could-not-run': (
        ' ' + _P160_MARK + ' Web, covered: ' + _M160 + ' “a check that could not run still says when the next one is due” (for a watch that is off: None while it is off) and “a paused watch claims nothing about a row: its last result stays in the facts” '
        '(the banner text word for word); ' + _W160 + ' “a paused watch says no check runs and what the next check is compared with” and “a check that could not run is its own page, with no tail and its own words” (“3 checks in a row”, no Latest output). '
        'Planned: the fact “One row, raised after the third check in a row”: the app draws it and no test asserts it; while the watch is off its Needs you row is hidden (a crew that is off asks for nothing: '
        'turning_a_watch_off_writes_one_turned_off_row_and_hides_its_row, asserted for a failing watch’s row), so the words can mislead; it is flagged to Eng 1 in the pass 160 audit note.' + _PAUSED_EV_TAIL),
    'watch-command-error': (
        ' ' + _P160_MARK + ' Web, covered: ' + _W160 + ' “a check that could not run is its own page, with no tail and its own words” (the title “Could not run: timed out”, “This is not a failing result.”, “3 checks in a row”, Next check, no Latest output) and '
        + _M160 + ' “a check that could not run is its own state, and three in a row raise one row” (the banner’s “one row is in Needs you”); service: three_checks_that_could_not_run_raise_one_row_and_a_check_that_runs_resolves_it. '
        'The banner is the app’s whole sentence and is drawn amber, as the app draws a Could not run watch’s banner (WatchPanel.tsx). '
        'Planned: the fact “One row, raised after the third check in a row”: the app draws it and no test asserts it.'),
    'watch-history': (
        ' ' + _P160_MARK + ' Web, covered: ' + _W160 + ' “draws the newest kept tail as the change detail under the table, where a watch’s page draws no second box” and '
        '“a passing watch carries no note about checks that found the same result: that sentence is the history’s, and only a failing watch’s last check is not listed”; '
        + _M160 + ' “lists only changes of result, says what each did, and names an exit it has no number for as a dash”. '
        'The line “Checks that found the same result as the one before are not listed.” is gone from the picture: the app draws it only for a failing watch whose last check is not listed, '
        'and this frame’s newest change is a pass (the second test asserts none for a passing watch). No pill remains on this frame.'),
}

_MID160 = {
    'watch-setup-refused': [
        (' Drawn: “This command is refused by N5: force-push, history rewrite or any push to main.” The app shows the service’s sentence, '
         '“That command is not allowed: force-push, history rewrite or any push to main.”.',
         ' Drawn: the service’s sentence, “That command is not allowed: force-push, history rewrite or any push to main.”, as the app shows it.'),
    ],
    'watch-setup-saved': [
        ('(watch-passing).', '(watch-passing). Under the count the app draws the box “A watch makes no model call” and, while a watch has not been checked, “The first check is a baseline”; “Per-crew Autopilot is Planned.” comes after them.'),
    ],
    'watch-list': [
        (' Per-crew Autopilot is Planned. Sample data: names', ' Under the count the app draws the box “A watch makes no model call”, and “Per-crew Autopilot is Planned.” follows it. Sample data: names'),
    ],
    'watch-failing-baseline': [
        ('The banner drawn reads: “First check failed. It is recorded as the baseline and does not raise. It raises if the check passes and then fails again.” '
         'The title “Failing: baseline” is the app’s own; the sentence is the ruled design and is Planned (the built text is longer).',
         'The banner reads, in the app’s words: “The first check, on Sat 7 Nov at 14:02, exited 1. A first failing check never raises: the watch reads Failing, and no Needs you row opens until a check fails after a pass.” '
         '(watchModel.ts). The shorter sentence of the pass 151 ruling is gone.'),
    ],
    'watch-failing-template': [
        ('one run of that template started (Running · 3 min); the banner says so and has one action, Open the run.',
         'one run of that template started; the banner says so (it does not say how the run is going) and has one action, Open the run.'),
        (' The earlier change, Fri 6 Nov at 09:02, shows that case: the change row reads “Could not start Fix failing CI: …” with the plain reason, and the Needs you row stays raised until a check passes (the later “Passing again” resolves it).',
         ' The earlier change, Fri 6 Nov at 09:02, shows that case: a refused start is written as a raise (a_template_watch_starts_one_run_and_nothing_while_nothing_changes), so its row reads “Raised in Needs you.” with no reason, '
         'and the Needs you row stays raised until a check passes (the later “Passing again” resolves it, naming the row as “6 Nov, 09:02”).'),
        ('The change starts one run, however many checks follow it while the result stays failing.', 'The change starts one run, however many checks follow it while the result stays failing (the same test).'),
    ],
    'watch-still-failing': [
        ('Two more checks, at 15:02 and 16:02, still failed:', 'Two more checks, at 15:02 and 16:02, still failed (the page draws only the latest, the one at 16:02):'),
    ],
    'watch-paused': [
        ('Off is Paused: no check runs, no row is raised, and nothing is read from the project.',
         'Off is Paused: the page says no check runs while it is off (watch.test.tsx), and a crew that is off asks for nothing in Needs you (turning_a_watch_off_writes_one_turned_off_row_and_hides_its_row).'),
        ('so the banner says “Paused. Last check Fri 6 Nov, 15:04: failing. Resume to check again.” (title “Paused”, one line; ruled in pass 151 and drawn here since pass 153).',
         'so the banner says “Paused: it is off” and, in the app’s words, “' + _PAUSED_TEXT + '” It names no result; the facts do.'),
        (' The banner is the same short one as in watch-paused-passing, watch-paused-failing and watch-paused-could-not-run; before pass 153 this frame drew the long “Paused: it is off” banner. '
         'The rules of a pause that the long banner carried are written in this caption, not in the banner. A watch with no last result yet reads “Paused. Not checked yet. Resume to check again.” (not drawn: this sample has a last result).',
         ' The banner is the same in watch-paused-passing, watch-paused-failing and watch-paused-could-not-run. The sentence “A change during the pause is acted on once, on the first check after you turn it on.” is the app’s; '
         'nothing asserts it, and the service test above shows a still-failing watch’s row coming back on turn-on instead, so the pass 160 audit note flags it to Eng 1.'),
    ],
    'watch-paused-passing': [(_PAUSED_OLD_MID, _PAUSED_NEW_MID)],
    'watch-paused-failing': [
        (_PAUSED_OLD_MID, _PAUSED_NEW_MID),
        ('the banner says no more than the state.', 'the banner claims nothing about that row (' + _M160 + ' asserts its text does not contain “raised”).'),
        (' The app says “Paused: it is off” and a longer sentence (watchModel.ts); the ruled words are the design and are Planned.', ''),
    ],
    'watch-paused-could-not-run': [
        (_PAUSED_OLD_MID, _PAUSED_NEW_MID),
        ('that is not a change of result, so the state word is “could not run”. Cut from watch-command-error.',
         'that is not a change of result. Its facts read “3 checks in a row” and “One row, raised after the third check in a row”, and the page draws no Latest output box: a check that could not run keeps no tail. Cut from watch-command-error.'),
    ],
    'watch-command-error': [
        ('Here every check since 00:02 was cut off after the 5 minute limit', 'Here three checks (00:02, 06:02 and 12:02) were cut off after the 5 minute limit'),
        ('while the errors go on that row is meant to be updated, not repeated (the service tests above cover the one row and the resolve). The page keeps the exit code (none here: the check was cut off). '
         'The frame also draws a redacted tail of the latest output; the app draws none for a check that could not run, so that box is Planned.',
         'a fourth check leaves that one row (the same service test). The page keeps the exit code (none here: the check was cut off) and draws no tail: a check that could not run has none to show '
         '(' + _W160 + '; ' + _M160 + ' “keeps the latest output of a failing check and draws none for a quiet pass”).'),
    ],
    'watch-history': [
        ('the box under the list is the detail of the selected change, Sat 7 Nov at 14:02.',
         'the box under the list is the change detail of the newest change that kept a tail, here Sat 7 Nov at 14:02 (nothing is selected).'),
        ('A long quiet stretch is one line, not a row per check. Each change is one row (the table test above).',
         'Checks that found the same result as the one before are not listed, and this watch’s newest change is a pass, so the app draws no note under the table. Each change is one row (the table test above).'),
    ],
}

# ---- picture patches per frame: ('lit', old, new) literal with count 1, or ('re', pattern, new) regex with count 1
_L, _R = 'lit', 're'
_PUB = {  # the Planned pill that stays on an element the app draws and no test asserts
    'count': _p160_pill('Planned: the app draws this line (Background.tsx) but no test asserts it'),
    'box': _p160_pill('Planned: the app draws this box (Background.tsx) but no test asserts it'),
    'row': _p160_pill('Planned: the app draws these words (watchModel.ts) but no test asserts them; while the watch is off its Needs you row is hidden'),
    'row_on': _p160_pill('Planned: the app draws these words (watchModel.ts) but no test asserts them'),
    'note': _p160_pill('Planned: the app draws this line for a failing watch whose last check is not listed (watchModel.ts) but no test asserts it'),
    'run': _p160_pill('Planned: the run route (#1354) is not built; the app’s button only returns to the list'),
}
_NOTE_STYLE = 'color:var(--t3);font-size:12px'
_BOX_P = ('A watch runs its command on a schedule and does nothing while the result stays the same. It acts once each time the result changes from passing to failing: '
          'it raises a row in Needs you, or starts its crew’s template. Three checks in a row that could not run raise one row, not one each.')
_NOMODEL = '<div class="fbx"><h6>A watch makes no model call' + _PUB['box'] + '</h6><p>' + _BOX_P + '</p></div>'
_PERCREW = '<span style="' + _NOTE_STYLE + '">Per-crew Autopilot is Planned.</span>'
_PERCREW_OLD = '<span style="' + _NOTE_STYLE + ';margin-top:-4px">Per-crew Autopilot is Planned.</span>'
_COUNT = lambda n: '<span style="' + _NOTE_STYLE + '">' + str(n) + ' of 10 watches in this project.' + _PUB['count'] + '</span>'
_COUNT_OLD = lambda n: '<span style="' + _NOTE_STYLE + '">' + str(n) + ' of 10 watches in this project.' + _p160_pill('Planned: the app draws this line (Background.tsx) but no test asserts it') + '</span>'
_BASEBOX_OLD = ('<div class="fbx"><h6>The first check is a baseline' + _p160_pill('Planned: the app draws this box (Background.tsx) but no test asserts it') + '</h6>'
                '<p>When you turn Redirect tests on, its first check is recorded and never raises, even if it fails. The row then reads Passing or Failing.</p></div>')
_BASEBOX_NEW = _BASEBOX_OLD.replace(_p160_pill('Planned: the app draws this box (Background.tsx) but no test asserts it'), _PUB['box'])
_PAUSED_H = '<h6>Paused' + _PILL160 + '</h6><p>Last check [^<]*</p>'
_PAUSED_NEW_H = '<h6>Paused: it is off</h6><p>' + _PAUSED_TEXT + '</p>'
_OUT_CNR = (r'<div class="fbx"><h6>Latest output · the check at 12:02 · cut off, no exit code · the last 20 lines, 2 KiB at most, secrets hidden' + _PILL160 +
            r'</h6><div style="[^"]*">> npm run lockfile:check<br>checking npm-shrinkwrap.json …<br>\(cut off after 5 minutes: could not run: timed out\)</div></div>')

_PIC160 = {
    'watch-setup-refused': [
        (_R, r'This command is refused by N5: force-push, history rewrite or any push to main\.' + _PILL160 + '</span>',
         'That command is not allowed: force-push, history rewrite or any push to main.</span>'),
    ],
    'watch-setup-saved': [
        (_L, _PERCREW_OLD + _COUNT_OLD(2) + _BASEBOX_OLD, _COUNT(2) + _NOMODEL + _BASEBOX_NEW + _PERCREW),
        # the added box needs room: 640 px clipped the frame by 21 px
        (_L, '<div class="app uni has-side collapsed" style="height:640px">', '<div class="app uni has-side collapsed" style="height:680px">'),
    ],
    'watch-list': [
        (_L, _PERCREW_OLD + _COUNT_OLD(4) + '<div class="fbx"><h6>A watch makes no model call' + _p160_pill('Planned: the app draws this box (Background.tsx) but no test asserts it') + '</h6><p>' + _BOX_P + '</p></div>',
         _COUNT(4) + _NOMODEL + _PERCREW),
    ],
    'watch-failing-baseline': [
        (_R, r'<h6>Failing: baseline' + _PILL160 + r'</h6><p>First check failed\. It is recorded as the baseline and does not raise\. It raises if the check passes and then fails again\.</p>',
         '<h6>Failing: baseline</h6><p>The first check, on Sat 7 Nov at 14:02, exited 1. A first failing check never raises: the watch reads Failing, and no Needs you row opens until a check fails after a pass.</p>'),
    ],
    'watch-failing-template': [
        (_R, r'<h6>Failing: started Fix failing CI' + _PILL160 + r'</h6><p>It turned failing on Sat 7 Nov at 14:02: the check exited 1 and the one before it exited 0\. '
             r'That change started one run of the Fix failing CI template at 14:02\. The run is Running · 3 min, with its own budget\.</p>',
         '<h6>Failing: started Fix failing CI</h6><p>It turned failing on Sat 7 Nov at 14:02: the check exited 1. That change started one run of the Fix failing CI template at 14:02.</p>'),
        (_R, r'(<span class="btn" style="height:26px;font-size:12px">Open the run</span>)' + _PILL160, r'\1' + _PUB['run'].replace('\\', '\\\\')),
        (_R, r'Could not start Fix failing CI: its 2 runs for today are used\. The Needs you row stays raised\.' + _PILL160 + '</span>', 'Raised in Needs you.</span>'),
        (_L, 'Resolved the Needs you row from 09:02.', 'Resolved the Needs you row from 6 Nov, 09:02.'),
        (_R, r'Recorded\. A first check never starts a run\.' + _PILL160 + '</span>', 'Recorded. A first check never raises.</span>'),
    ],
    'watch-still-failing': [
        (_R, r'<div class="fbx"><h6>Still failing: already raised' + _PILL160 + r'</h6><p>The checks at 14:02, 15:02 and 16:02 all failed\. The latest, at 16:02, exited 2 with a different error, so the latest line was updated\. '
             r'It raised once, at 14:02, and is meant not to raise again until a check passes and a later one fails\.</p>',
         '<div class="fbx amber"><h6>Still failing: already raised</h6><p>The latest check, at 16:02, exited 2. It raised once, at 14:02, and is meant not to raise again until a check passes and a later one fails.</p>'),
        (_L, 'Sat 7 Nov, 16:02 · exit 2 (the one before: exit 1)', 'Sat 7 Nov, 16:02 · exit 2'),
        (_R, r'· exit 2 · replaces the one from 15:02 · the last 20 lines, 2 KiB at most, secrets hidden' + _PILL160 + '</h6>', '· exit 2 · the last 20 lines, 2 KiB at most, secrets hidden</h6>'),
        (_R, r'The checks at 15:02 and 16:02 did not change pass or fail and are not listed\.' + _PILL160 + '</span>', 'Checks that found the same result as the one before are not listed.' + _PUB['note'] + '</span>'),
    ],
    'watch-paused': [(_R, _PAUSED_H, _PAUSED_NEW_H)],
    'watch-paused-passing': [(_R, _PAUSED_H, _PAUSED_NEW_H)],
    'watch-paused-failing': [(_R, _PAUSED_H, _PAUSED_NEW_H)],
    'watch-paused-could-not-run': [
        (_R, _PAUSED_H, _PAUSED_NEW_H),
        (_R, r'<b>3 checks in a row, since Sat 7 Nov, 00:02' + _PILL160 + '</b>', '<b>3 checks in a row</b>'),
        (_R, r'<b>One row, raised at 12:02' + _PILL160 + '</b>', '<b>One row, raised after the third check in a row' + _PUB['row'] + '</b>'),
        (_R, _OUT_CNR, ''),
    ],
    'watch-command-error': [
        (_R, r'<div class="fbx"><h6>Could not run: timed out' + _PILL160 + r'</h6><p>The checks at 00:02, 06:02 and 12:02 were each cut off after 5 minutes\. This is not a failing result: the last result stays Passing\. '
             r'After the third in a row it raised one row in Needs you, at 12:02; later errors update that row and do not add another\. The next check is at 18:02\.</p>',
         '<div class="fbx amber"><h6>Could not run: timed out</h6><p>The last check could not run: timed out. This is not a failing result. Three checks in a row could not run, so one row is in Needs you; '
         'later errors update that row and do not add another.</p>'),
        (_R, r'<b>3 checks in a row, since Sat 7 Nov, 00:02' + _PILL160 + '</b>', '<b>3 checks in a row</b>'),
        (_R, r'<b>One row, raised at 12:02, updated at each later check' + _PILL160 + '</b>', '<b>One row, raised after the third check in a row' + _PUB['row_on'] + '</b>'),
        (_R, _OUT_CNR, ''),
    ],
    'watch-history': [
        (_R, r'<span style="color:var\(--t3\);font-size:12px">Checks that found the same result as the one before are not listed\.' + _PILL160 + '</span>', ''),
    ],
}
_PILLS160 = {'watch-setup-refused': 0, 'watch-setup-saved': 3, 'watch-list': 2, 'watch-failing-baseline': 0, 'watch-failing-template': 1, 'watch-still-failing': 1,
             'watch-paused': 0, 'watch-paused-passing': 0, 'watch-paused-failing': 0, 'watch-paused-could-not-run': 1, 'watch-command-error': 1, 'watch-history': 0}
_NEEDS160 = {  # the app's words that must now be in each picture, and the design words that must be gone
    'watch-setup-refused': (['That command is not allowed: force-push, history rewrite or any push to main.'], ['refused by N5']),
    'watch-failing-baseline': (['A first failing check never raises: the watch reads Failing, and no Needs you row opens until a check fails after a pass.'], ['First check failed']),
    'watch-failing-template': (['Raised in Needs you.', 'from 6 Nov, 09:02.', 'Recorded. A first check never raises.'], ['Could not start', 'Running · 3 min', 'never starts a run']),
    'watch-still-failing': (['The latest check, at 16:02, exited 2.', 'fbx amber'], ['the one before: exit 1', 'replaces the one from']),
    'watch-paused': ([_PAUSED_TEXT, 'Paused: it is off'], ['Resume to check again']),
    'watch-paused-passing': ([_PAUSED_TEXT, 'Paused: it is off'], ['Resume to check again']),
    'watch-paused-failing': ([_PAUSED_TEXT, 'Paused: it is off'], ['Resume to check again']),
    'watch-paused-could-not-run': ([_PAUSED_TEXT, 'One row, raised after the third check in a row'], ['Resume to check again', 'Latest output', 'since Sat 7 Nov, 00:02']),
    'watch-command-error': (['Three checks in a row could not run, so one row is in Needs you;', 'fbx amber', 'One row, raised after the third check in a row'], ['Latest output', 'since Sat 7 Nov, 00:02', 'updated at each later check']),
    'watch-history': ([], ['are not listed']),
    'watch-setup-saved': (['A watch makes no model call'], []),
    'watch-list': (['A watch makes no model call'], []),
}

if any(_P160_MARK in s[3] for s in SECTIONS):
    print('crew pass 160: already applied, nothing to do')
else:
    _P160_BEFORE = list(SECTIONS)
    _p160_changed = {}

    def _p160_rep(s, old, new, n=1):
        assert s.count(old) == n, ('pass160 rep', s.count(old), n, old[:100])
        return s.replace(old, new)

    assert set(_EV160) == set(_MID160) | set(_EV160) == set(_PIC160) == set(_PILLS160), 'pass160: frame sets differ'
    assert len(_EV160) == 12
    for _k, (_g, _id, _title, _cap, _pic) in enumerate(SECTIONS):
        if _id not in _EV160:
            continue
        _o = (_cap, _pic)
        _cap = _p160_rep(_cap, _EV[_id], _EV160[_id])
        for _old, _new in _MID160.get(_id, []):
            _cap = _p160_rep(_cap, _old, _new)
        for _how, _a, _b in _PIC160[_id]:
            if _how == _L:
                _pic = _p160_rep(_pic, _a, _b)
            else:
                _pic, _n = _re160.subn(_a, _b, _pic)
                assert _n == 1, ('pass160 regex', _id, _n, _a[:100])
        assert _pic.count('>Planned</span>') == _PILLS160[_id], ('pass160: Planned pills', _id, _pic.count('>Planned</span>'), _PILLS160[_id])
        _want, _gone = _NEEDS160.get(_id, ([], []))
        for _w in _want:
            assert _w in _pic, ('pass160: app words missing', _id, _w)
        for _w in _gone:
            assert _w not in _pic, ('pass160: design words left', _id, _w)
        assert _cap != _o[0] and _pic != _o[1], ('pass160: not both changed', _id)
        assert 'Planned, not built' not in _cap
        _p160_changed[_id] = True
        SECTIONS[_k] = (_g, _id, _title, _cap, _pic)

    # ---- checks
    assert [s[1] for s in SECTIONS] == [s[1] for s in _P160_BEFORE] and len(SECTIONS) == len(_P160_BEFORE)
    for _a, _b in zip(_P160_BEFORE, SECTIONS):
        assert _a[:3] == _b[:3], ('pass160: group, id or title changed', _a[1])
        if _a[1] not in _p160_changed:
            assert _a == _b, ('pass160: an unlisted section changed', _a[1])
    assert len(_p160_changed) == 12, len(_p160_changed)
    assert sum(1 for s in SECTIONS if _P160_MARK in s[3]) == 12
    assert all(s[3].count(_P160_MARK) == 1 for s in SECTIONS if s[1] in _p160_changed)

    class _Bal160(_HP160):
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

    for _i in _p160_changed:
        _b = _Bal160()
        _b.feed(next(s[4] for s in SECTIONS if s[1] == _i))
        assert _b.bad == 0 and not _b.stack, ('pass160: unbalanced', _i, _b.bad, _b.stack[:3])
    print('crew pass 160: changed %d sections (all 12 pictures and captions: %s), added 0; screens %d' % (len(_p160_changed), ', '.join(sorted(_p160_changed)), len(SECTIONS)))
