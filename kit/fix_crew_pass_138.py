"""Crew pass 138: KC6 watches updated to Eng 4's ten decisions and Eng 1's "Starts when" ruling; KC3 caption and one picture fixes.
Plan: docs/crew.md "Kiro Crew features" rows KC6 and KC3 (parity rows M26 and M23); decisions in harness-crew/parked-designer.md ("KC6 label fix", "KC6 Eng 4 decisions", "KC3 Eng 1 answers").
App read only through `git show origin/main:<path>` on repo/orbyn-engineering (origin/main 88ef30b57; HEAD never moved): BackgroundCreate.tsx line 164 still draws `Starts when` + a "Not built yet" chip, Background.tsx still draws
"Triggers not built yet" and the Triggers header chip, so the frames keep that chip (the existing background-* frames are left alone).

Executed by crew.py (exec in its namespace, after fix_crew_g6_watches.py, fix_crew_g3_needs_you_one_source.py and fix_crew_g5_lessons.py). It CHANGES existing sections only (16 watch-* and 5 needs-one-source-*), adds none:
ids, titles, order and the section count are asserted unchanged. Idempotent: a second exec in the same namespace finds its marker and does nothing. Alone: python3 kit/fix_crew_pass_138.py

The watch frames are redrawn with the helpers of fix_crew_g6_watches.py, executed here in a private namespace (_P_NS) up to its first frame, so nothing leaks into the shared one.
"""
import os as _os

if 'SECTIONS' not in globals():
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_P_MARK = 'Live count. Ignores the 30, 60 and 90 day range.'


def _p138_idx(i):
    for _k, _s in enumerate(SECTIONS):
        if _s[1] == i:
            return _k
    raise AssertionError(('pass138: no section', i))


def _p138_sub(s, old, new, count=1):
    assert s.count(old) == count, ('pass138 replace', s.count(old), count, old[:110])
    return s.replace(old, new)


if _P_MARK in SECTIONS[_p138_idx('needs-one-source-dashboard')][4]:
    print('crew pass 138: already applied, nothing to do')
else:
    _P_BEFORE = list(SECTIONS)
    _p_src = open(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'fix_crew_g6_watches.py'), encoding='utf-8').read()
    _p_marker = "_fr('watch-setup', 'Create a watch: raise Needs you',"
    assert _p_src.count(_p_marker) == 1
    _P_NS = {'SECTIONS': SECTIONS, '__name__': 'p138_g6_helpers'}
    exec(compile(_p_src[:_p_src.index(_p_marker)], 'fix_crew_g6_watches.py', 'exec'), _P_NS)
    _N = _P_NS

    _P_CORE = 'crates/orbyn-core/src/crew/'
    _P_PLANNED = (_N['_PLANNED'] + 'The rules drawn here (a baseline, a pause, one row per change, three errors in a row, recovery, the 500-character command, 10 watches a project, at most 24 checks a day, 5 minutes a check, '
                  'the last 20 lines or 2 KiB of the latest output) are Eng 4’s decisions for the service: they are the intended behaviour, and none of it is built. ')
    _P_SRC = _N['_SRC'].replace('SETTING_MAX 100 characters', 'SETTING_MAX 100 characters today, which a watch command is meant to exceed: Eng 4 decided 500')
    assert _P_SRC != _N['_SRC']
    _P_SRC += (' Label read at origin/main 88ef30b57: BackgroundCreate.tsx draws “Starts when” with a “Not built yet” chip and Background.tsx draws the “Not built yet” chip on the Triggers header, so a watch is one more choice in that picker, not a “Kind” picker.')

    def _p138_desc(d):
        return _P_PLANNED + d + _N['_NOTE'] + ' ' + _P_SRC

    # ------------------------------------------------------------ pieces
    _P_CMD = _N['_CMD']
    _P_CHECKOUT = 'the project’s checkout root'
    _P_KEPT = 'Exit code, and the last 20 lines of the latest output (2 KiB at most, secrets hidden). Nothing else.'

    def _p138_f(cmd=_P_CMD, every='1 hour', onfail='Raise Needs you', checked='', nxt='', extra=()):
        rows = [('Command', '<span style="font-family:var(--mono)">%s</span>' % cmd),
                ('Runs in', 'orbyn-engineering · this device · ' + _P_CHECKOUT),
                ('Checks', 'Every ' + every + ' · no network · 5 minutes at most'),
                ('When it turns failing', onfail),
                ('Model', 'None. A check makes no model call.'),
                ('Last checked', checked), ('Next check', nxt)]
        rows += list(extra)
        rows.append(('Kept', _P_KEPT))
        return rows

    def _p138_tail(title, lines):
        return ('<div class="fbx"><h6>%s</h6><div style="font-family:var(--mono);font-size:11.5px;line-height:1.5;color:var(--t2);white-space:pre-wrap;overflow-wrap:anywhere">%s</div></div>'
                % (title, '<br>'.join(lines)))

    _P_FAIL1 = ['> npm test web/nav/redirect', 'FAIL web/nav/redirect.test.ts', '  ● redirect › keeps next when it points inside the app', '    expected "/billing", received "/home"', 'Tests: 1 failed, 11 passed, 12 total']
    _P_FAIL2 = ['> npm test web/nav/redirect', 'Error: Cannot find module "./redirect.helpers"', '    at Object.&lt;anonymous&gt; (web/nav/redirect.test.ts:3:1)', 'Test suite failed to run']
    _P_TITLE = 'Latest output · %s · the last 20 lines, 2 KiB at most, secrets hidden'

    _P_H_REC17 = ('Sat 7 Nov, 17:02', 'Passing again', '0', 'Resolved the Needs you row from 14:02.')
    _P_H_FAIL14 = ('Sat 7 Nov, 14:02', 'Passing → Failing', '1', 'Raised in Needs you.')
    _P_H_REC6 = ('Fri 6 Nov, 09:02', 'Passing again', '0', 'Resolved the Needs you row from 5 Nov, 16:02.')
    _P_H_FAIL5 = ('Thu 5 Nov, 16:02', 'Passing → Failing', '1', 'Raised in Needs you.')
    _P_H_BASE = ('Thu 5 Nov, 09:02', 'Baseline: Passing', '0', 'Recorded. A first check never raises.')

    _P_W_LOCK = _N['_lrow']('Lockfile check', 'Watch · no model · npm run lockfile:check', 'Every 6 hours · raises Needs you', 'Checked 12:02 · could not run: timed out', 'error', 'on')
    _P_W_REDIR_FAIL = _N['_lrow']('Redirect tests', 'Watch · no model · ' + _P_CMD, 'Every 1 hour · raises Needs you', 'Checked 16:02 · exit 2 · failing since 14:02', 'failing', 'on')
    _P_COUNT10 = lambda n: '<span style="color:var(--t3);font-size:12px">%s of 10 watches in this project.</span>' % n

    # ------------------------------------------------------------ the setup dialog
    _P_CMD_HINT = ('1 to 500 characters. Runs in ' + _P_CHECKOUT + ' on this device with no model call and no network, and is cut off after 5 minutes (“could not run: timed out”). '
                   'Exit 0 is passing, any other exit is failing. It goes through the same always-denied and blast-radius screen as a re-run check, and anything that looks like a key or token is hidden before it is saved.')
    _P_BASELINE = 'The first check after you turn it on is a baseline: it is recorded and never raises, even if it fails.'

    def _p138_dialog(name='Redirect tests', cmd=_P_CMD, cmd_err=None, cmd_ph=False, hours='1', hours_err=None, onfail='Raise Needs you', width=600, top=8, name_err=None):
        fld, hint, pair = _N['_fld'], _N['_hint'], _N['_pair']
        s = '<div class="cwdlg" style="width:%dpx;margin-top:%dpx"><h4>New background crew<span class="cwpv">Preview</span></h4>' % (width, top)
        s += '<p>It is created off. Turn it on when you want it to start checking. It is kept on this device. A project can have at most 10 watches.</p>'
        s += fld('Name', name, '1 to 80 characters', name_err)
        kinds = ''.join('<span class="on">%s</span>' % x if x == 'Watch' else '<span>%s</span>' % x for x in _N['_KINDS'])
        s += ('<div class="fld2"><span style="color:var(--t3)">Starts when <span class="cwpv">Not built yet</span><span class="cwpv" title="Planned: not built in the beta">Watch is Planned</span></span>'
              '<div class="cwseg">%s</div></div>' % kinds)
        s += fld('Command', cmd, _P_CMD_HINT, cmd_err, mono=True, ph=cmd_ph)
        s += fld('Every N hours', hours, '1 to 720. The shortest is every 1 hour, so at most 24 checks a day.', hours_err)
        tpl = onfail == 'Start the crew template'
        s += _N['_seg']('When it turns failing', ['Raise Needs you', 'Start the crew template'], onfail)
        s += hint('One row in Needs you each time the result turns failing. Nothing starts.' if not tpl else
                  'Starts one run of the template each time the result turns failing, not while it stays failing.')
        if tpl:
            s += _N['_seg']('Template', _N['_TEMPLATES'], 'Fix failing CI')
            s += pair(fld('Turns', '40'), fld('Minutes', '60')) + hint(_N['_RUN_HINT'])
            s += pair(fld('Runs a day', '2'), fld('Turns a day', '80')) + hint(_N['_DAILY_HINT'])
            s += ('<div class="fbx"><h6>The check has no model budget</h6><p>A check is a command, not a model call: it spends no turns and none of an engine’s daily budget. Only a run it starts spends the budget above. '
                  + _P_BASELINE + '</p></div>')
        else:
            s += ('<div class="fbx"><h6>No model call, no model budget</h6><p>A check is a command, not a model call, so it spends no turns and none of an engine’s daily budget. It does nothing while the result stays the same. '
                  + _P_BASELINE + '</p></div>')
        s += '<div class="ra"><span class="ghost">Cancel</span><span class="btn"%s>Create background crew</span></div></div>' % (
            ' aria-disabled="true" style="opacity:.4"' if (hours_err or name_err or cmd_ph) else '')
        return _N['_PRE'] + _N['_OV'] + '<div>' + s + '</div></div>' + _N['_TAIL'][len('</div>'):]

    def _p138_setup(h, **kw):
        return _p138_dialog(**kw).replace('__H__', str(h))

    # ------------------------------------------------------------ narrow
    _nb = _p138_setup(1100, width=488, top=0)
    _nb = _p138_sub(_nb, '<div class="app uni has-side collapsed" style="height:1100px">', '<div class="app uni has-side collapsed" style="width:520px;height:1100px">')
    _nb = _p138_sub(_nb, _N['_SEG_OPEN'], '<div class="cwseg" style="flex-wrap:wrap;max-width:100%">', 2)
    _nb = _p138_sub(_nb, '<span class="end">claude 412k of 1M tokens · codex 62% of its weekly limit · 2h 14m</span>', '')
    _nb = _p138_sub(_nb, '<span style="margin-left:auto">Main is healthy · watched since 09:00</span>', '')
    _a, _b = _nb.index('<div style="padding:12px 20px"><div class="cllist">'), _nb.index('<div class="cwov">')
    assert _a < _b and _nb[_a:_b].count('class="apmq"') == 4
    _nb = _nb[:_a] + _nb[_b:]
    _nb = _p138_sub(_nb, '<span class="sub">Login redirect crew · Lead: Fix login redirect on claude · 3 workers</span>', '')

    # ------------------------------------------------------------ the frames: id -> (description, html)
    _page, _detail, _hist, _list_body = _N['_page'], _N['_detail'], _N['_hist'], _N['_list_body']
    _NOTE_AP = '<span style="color:var(--t3);font-size:12px;margin-top:-4px">Per-crew Autopilot is Planned.</span>'
    _P_NEW = {}

    _P_NEW['watch-setup'] = (
        'The create form with Watch as one more choice in the built “Starts when” picker, next to CI fails, An issue gets a label, On a schedule and A dependency update opens (the label is “Starts when”, not “Kind”: Watch is one more choice in the built dialog, '
        'and the app still draws its “Not built yet” chip on that label, so the frame does too). A watch has a Command (1 to 500 characters, Eng 4’s decision; every other trigger setting is 1 to 100 today), the existing schedule control '
        '(Every N hours, 1 to 720; the 1 hour floor means at most 24 checks a day, and there is no separate daily cap) and what happens when the result turns failing: Raise Needs you, as drawn, or Start the crew template (watch-setup-template). '
        'Exit 0 is passing and any other exit is failing. Help lines: the command runs in the project’s checkout root on this device, with no network, and each check is cut off after 5 minutes (“could not run: timed out”); '
        'it goes through the same always-denied and blast-radius screen as a re-run check, when you create it and before each check (the code does that today only for re-running a task’s checks, rerun.rs). A project can have at most 10 watches. '
        'The first check after the watch is turned on is a baseline: recorded, never raising. A watch has no model budget, so the budget fields are not asked. The crew is created off, like every background crew.',
        _p138_setup(860))
    _P_NEW['watch-setup-template'] = (
        'When it turns failing the watch starts one run of a template: the Template picker appears with the four templates as the app lists them, and the same per-run and daily budget fields as any background crew. '
        'Only a run the watch starts spends that budget (the daily budget is counted per engine in ' + _P_CORE + 'background_daily.rs); the check itself spends none, and the note says so. The label is “Starts when” and carries the app’s “Not built yet” chip. '
        'The command help is the one of watch-setup: 1 to 500 characters, project checkout root, no network, 5 minutes a check, the same always-denied and blast-radius screen as a re-run check; at most 10 watches a project; the first check is a baseline. '
        'The run is a normal background run: it goes through the full flow and its result waits for a person. If the start is refused, see watch-failing-template.',
        _p138_setup(1170, onfail='Start the crew template'))
    _P_NEW['watch-setup-error'] = (
        'Two fields outside their range, with the sentences the form already uses for ranges (“Use 1 to N …”, the form’s RANGE table): the Command is empty (1 to 500 characters, Eng 4’s limit for a watch command; the other trigger settings stay 1 to 100) and Every N hours is 0 (1 to 720). '
        'Nothing is sent; Create stays off until both are fixed. The empty command is drawn with its placeholder.',
        _p138_setup(890, cmd='npm test', cmd_err='Use 1 to 500 characters', cmd_ph=True, hours='0', hours_err='Use 1 to 720 hours'))
    _P_NEW['watch-setup-refused'] = (
        'The service refused the command and the form shows its sentence under Command (editing the field drops it, and Create is on again for the next try): the command screen’s rule and never the command (screen.rs: “a refusal names the rule and never the command”). Drawn: N5, “force-push, history rewrite or any push to main”, '
        'the rule names being those of hard.rs. It is the same always-denied and blast-radius screen a re-run check gets (Eng 4), and it runs again before every check: a command that is refused later is “could not run: refused” (watch-command-error), not failing. '
        'The other outcomes of the screen use the same place and are not drawn: an empty command or one with a quote left open is “unreadable”, and a command the blast-radius guard holds is “blast”. Open question for the service: the sentences for “unreadable” and “blast” are not written in the app.',
        _p138_setup(850, cmd='git push --force origin main', cmd_err='This command is refused by N5: force-push, history rewrite or any push to main.'))
    _P_NEW['watch-setup-narrow'] = (
        'In a 520 px window the dialog is 488 px wide (the window less 32), as in background-create-daily-narrow: the Starts when choices and the When it turns failing choices wrap onto a second line, and the fields are full width. '
        'The help lines, the 10 watches a project note and the baseline note are the ones of watch-setup. The page behind shows only its header and tabs: the list and the status lines have no room and are left out. Drawn at 520 by 1100.', _nb)
    _P_NEW['watch-setup-saved'] = (
        'After Create the dialog closes and the list is read again: the new watch is a row, Off, with its state “Not checked yet” because no check has run, and the count under the list says 2 of 10 watches (at most 10 a project). The list is by name. Nothing is announced: the form has no toast today. '
        'Turning it on is its own step on the list, as for every background crew. The first check after it is turned on is its baseline: recorded, never raised, even when it fails; the row then reads Passing or Failing (watch-passing).',
        _page(_list_body(_N['_R_FIX'] + _N['_W_BUILD'] + _N['_W_REDIR']('notyet', 'Not checked yet', 'off'), 3,
                         note=_NOTE_AP + _P_COUNT10(2) + '<div class="fbx"><h6>The first check is a baseline</h6><p>When you turn Redirect tests on, its first check is recorded and never raises, even if it fails. The row then reads Passing or Failing.</p></div>'), 640))
    _P_NEW['watch-list'] = (
        'Watches sit in the same list as the other background crews, by name, marked “Watch · no model” under the name with their command (at most 10 a project; the line under the list counts them). Their Starts when line says how often and what they do when they fail; Last run or check says when the last check ran, its exit code and, for a quiet watch, when the next one is due. '
        'States, as chips: Passing (green), Failing (red; raised in Needs you), Could not run (amber; refused, timed out or no checkout: not a failing result, and after 3 in a row one Needs you row), Paused (outline; the switch is Off) and Not checked yet (outline; watch-setup-saved). '
        'Still failing and Recovered are not separate chips: a still-failing watch stays Failing (its latest line updates, watch-still-failing) and a recovered one is Passing (watch-recovered). Per-crew Autopilot is Planned.',
        _page(_list_body(_N['_W_DOCS'] + _N['_R_FIX'] + _P_W_LOCK + _N['_W_BUILD'] + _P_W_REDIR_FAIL, 5,
                         note=_NOTE_AP + _P_COUNT10(4)
                         + '<div class="fbx"><h6>A watch makes no model call</h6><p>A watch runs its command on a schedule and does nothing while the result stays the same. It acts once each time the result changes from passing to failing: it raises a row in Needs you, or starts its crew’s template. '
                           'Three checks in a row that could not run raise one row, not one each.</p></div>'), 740))

    _P_NEW['watch-passing'] = (
        'Passing is quiet: the last check exited 0, nothing is raised and nothing starts. The page says when it last checked and when the next check is due, and lists only changes of result: the baseline and two earlier changes; checks that found the same result are not listed. '
        'The baseline (Thu 5 Nov, 09:02) is the first check after the watch was turned on: it was recorded, never raised, and set the state to Passing (a failing first check would set Failing and still not raise). The state chip is Passing; the switch is On, with Turn off beside it.',
        _detail('Redirect tests', 'passing', True,
                ('Passing', 'The last check exited 0. A watch is quiet while the result stays the same: nothing is raised and no run starts. Its first check, on Thu 5 Nov, was a baseline: recorded, never raised.'), '',
                _p138_f(checked='Fri 6 Nov, 10:02 · exit 0', nxt='Fri 6 Nov, 11:02'), _hist([_P_H_REC6, _P_H_FAIL5, _P_H_BASE]), height=780))
    _P_NEW['watch-failing'] = (
        'The check at 14:02 exited 1 and the check before it exited 0: that is a change, and the watch raises one row in Needs you (watch-needsyou). The banner names the change and when it happened, and has one action, Open in Needs you. '
        'The change list gains its row, “Passing → Failing, exit 1, raised in Needs you”, and the page keeps the exit code and a redacted tail of the latest output: the last 20 lines, 2 KiB at most, secrets hidden, nothing else. '
        'A change that happens while the watch is off is raised the same way, once, on the first check after it is turned on (watch-paused). The row resolves itself when a check passes (watch-recovered).',
        _detail('Redirect tests', 'failing', True,
                ('Failing: raised in Needs you', 'It turned failing on Sat 7 Nov at 14:02: the check exited 1 and the one before it exited 0. That change was raised once, in Needs you, at 14:02. The row resolves itself when a check passes.'), 'amber',
                _p138_f(checked='Sat 7 Nov, 14:02 · exit 1', nxt='Sat 7 Nov, 15:02'),
                _p138_tail(_P_TITLE % 'the check at 14:02 · exit 1', _P_FAIL1) + _hist([_P_H_FAIL14, _P_H_REC6, _P_H_FAIL5, _P_H_BASE]), action='Open in Needs you', height=970))
    _P_NEW['watch-failing-template'] = (
        'The other action. “Main build” is set to Start the crew template (Fix failing CI). The newest change, Sat 7 Nov at 14:02: the check turned failing and one run of that template started (Running · 3 min); the banner says so and has one action, Open the run. '
        'The run is a normal background run with its own budget and daily budget, so a start can be refused (daily budget spent, a run already running, no trusted folder: ' + _P_CORE + 'background_listeners.rs “refused” rows). The earlier change, Fri 6 Nov at 09:02, shows that case: '
        'the change row reads “Could not start Fix failing CI: …” with the plain reason, and the Needs you row stays raised until a check passes (the later “Passing again” resolves it). The change starts one run, however many checks follow it while the result stays failing.',
        _detail('Main build', 'failing', True,
                ('Failing: started Fix failing CI', 'It turned failing on Sat 7 Nov at 14:02: the check exited 1 and the one before it exited 0. That change started one run of the Fix failing CI template at 14:02. The run is Running · 3 min, with its own budget.'), 'amber',
                _p138_f(cmd='npm run build', onfail='Start the crew template: Fix failing CI', checked='Sat 7 Nov, 14:02 · exit 1', nxt='Sat 7 Nov, 15:02'),
                _hist([('Sat 7 Nov, 14:02', 'Passing → Failing', '1', 'Started the Fix failing CI template.'),
                       ('Fri 6 Nov, 18:02', 'Passing again', '0', 'Resolved the Needs you row from 09:02.'),
                       ('Fri 6 Nov, 09:02', 'Passing → Failing', '1', 'Could not start Fix failing CI: its 2 runs for today are used. The Needs you row stays raised.'),
                       ('Thu 5 Nov, 09:05', 'Baseline: Passing', '0', 'Recorded. A first check never starts a run.')]),
                action='Open the run', height=870))
    _P_NEW['watch-still-failing'] = (
        'Two more checks, at 15:02 and 16:02, still failed: the one at 15:02 exited 1 like the one at 14:02, the one at 16:02 exited 2 with a different error. A change is only passing to failing or failing to passing, so neither is a change: the change list has no new row, nothing is raised again '
        'and there is still one row in Needs you. A different failure only updates the latest line: the exit code and the redacted tail of the latest output (the last 20 lines, 2 KiB at most, secrets hidden). '
        'A watch is meant to raise again only after a check passes and a later one fails. The state chip stays Failing.',
        _detail('Redirect tests', 'failing', True,
                ('Still failing: already raised', 'The checks at 14:02, 15:02 and 16:02 all failed. The latest, at 16:02, exited 2 with a different error, so the latest line was updated. It raised once, at 14:02, and is meant not to raise again until a check passes and a later one fails.'), '',
                _p138_f(checked='Sat 7 Nov, 16:02 · exit 2 (the one before: exit 1)', nxt='Sat 7 Nov, 17:02'),
                _p138_tail(_P_TITLE % 'the check at 16:02 · exit 2 · replaces the one from 15:02', _P_FAIL2)
                + _hist([_P_H_FAIL14, _P_H_REC6, _P_H_FAIL5, _P_H_BASE], foot='<span style="color:var(--t3);font-size:12px">The checks at 15:02 and 16:02 did not change pass or fail and are not listed.</span>'), height=960))
    _P_NEW['watch-recovered'] = (
        'The check at 17:02 exited 0 after failing since 14:02: back to Passing. A pass resolves the Needs you row from 14:02 by itself (nobody clears it) and writes a change row, “Passing again”; it raises nothing and starts nothing. '
        'The banner says how long it was failing and that its row is resolved. If it fails again that is a new change and raises again.',
        _detail('Redirect tests', 'passing', True,
                ('Passing again', 'The check at 17:02 exited 0. It was failing from 14:02 to 17:02 and raised once, at 14:02. This pass resolved that Needs you row and wrote the change “Passing again”. If it fails again, that is a new change and raises again.'), '',
                _p138_f(checked='Sat 7 Nov, 17:02 · exit 0', nxt='Sat 7 Nov, 18:02', extra=[('Needs you', 'The row from 14:02 is resolved')]), _hist([_P_H_REC17, _P_H_FAIL14, _P_H_REC6, _P_H_FAIL5, _P_H_BASE]), height=880))
    _P_NEW['watch-paused'] = (
        'Off is Paused: no check runs, no row is raised, and nothing is read from the project. “Docs links” was failing and had raised when it was turned off, so the banner keeps that. '
        'When it is turned on, the next check is compared with that stored last result, not treated as new: if the result changed while it was off, that change is acted on once, on the first check after it is turned on (a pass is “Passing again” and resolves the row); if it is still failing, nothing is raised again. '
        'The change list has the row for the person’s turn-off.',
        _detail('Docs links', 'paused', False,
                ('Paused: it is off', 'No check runs while it is off. Its last result was failing since Fri 6 Nov at 15:04 and it raised then. When you turn it on, the next check is compared with that last result. A change during the pause is acted on once, on the first check after you turn it on.'), '',
                _p138_f(cmd='npm run docs:links', every='24 hours', checked='Fri 6 Nov, 15:04 · exit 1', nxt='None while it is off'),
                _hist([('Sat 7 Nov, 09:30', 'Turned off by you', '—', 'No more checks.'), ('Fri 6 Nov, 15:04', 'Passing → Failing', '1', 'Raised in Needs you.'), ('Thu 5 Nov, 15:04', 'Baseline: Passing', '0', 'Recorded. A first check never raises.')]), height=780))
    _P_NEW['watch-command-error'] = (
        'A command that could not run is not a failing result: the chip is Could not run (amber), and the banner says why in a code-owned word. Here every check since 00:02 was cut off after the 5 minute limit (“could not run: timed out”); '
        'the other reasons are examples (could not start, refused now by the command rules, no checkout). The last result stays what it was, and a run of errors is not a change. After 3 in a row the watch raises one row in Needs you (watch-needsyou); '
        'while the errors go on that row is updated, not repeated. The page keeps the exit code (none here: the check was cut off) and a redacted tail of the latest output, the last 20 lines, 2 KiB at most.',
        _detail('Lockfile check', 'error', True,
                ('Could not run: timed out', 'The checks at 00:02, 06:02 and 12:02 were each cut off after 5 minutes. This is not a failing result: the last result stays Passing. After the third in a row it raised one row in Needs you, at 12:02; later errors update that row and do not add another. The next check is at 18:02.'), '',
                _p138_f(cmd='npm run lockfile:check', every='6 hours', checked='Sat 7 Nov, 12:02 · could not run: timed out · no exit code', nxt='Sat 7 Nov, 18:02',
                        extra=[('Could not run', '3 checks in a row, since Sat 7 Nov, 00:02'), ('Needs you', 'One row, raised at 12:02, updated at each later check')]),
                _p138_tail(_P_TITLE % 'the check at 12:02 · cut off, no exit code', ['> npm run lockfile:check', 'checking npm-shrinkwrap.json …', '(cut off after 5 minutes: could not run: timed out)'])
                + _hist([('Thu 5 Nov, 09:10', 'Baseline: Passing', '0', 'Recorded. A first check never raises.')],
                        foot='<span style="color:var(--t3);font-size:12px">Could not run is not a change of result and has no row here.</span>'), height=850))
    _P_NEW['watch-history'] = (
        'The change list on its own: only changes of result are rows (a baseline, a failure, “Passing again”; a person’s turn-off is a row too, as in watch-paused), newest first, each with the exit code and what the watch did: raised in Needs you, started the template, resolved the Needs you row, or nothing. '
        'A different failure while it stays failing is not a row (it updates the latest line), and neither is a check that could not run. Each change keeps the redacted tail of the check that caused it (the last 20 lines, 2 KiB at most, secrets hidden) with its exit code: the box under the list is the detail of the selected change, Sat 7 Nov at 14:02. '
        'A long quiet stretch is one line, not a row per check. The list is meant to show each change once.',
        _page('<div class="frh"><span style="color:var(--t3);font-size:12px;display:inline-flex;align-items:center;gap:4px"><svg class="ic sm" aria-hidden="true"><use href="#i-left"/></svg>Background crews</span><b>Redirect tests</b>'
              '<span class="cwpv">Watch</span><span class="cwpv">Preview</span></div>'
              + _hist([_P_H_REC17, _P_H_FAIL14, _P_H_REC6, _P_H_FAIL5, _P_H_BASE], foot='<span style="color:var(--t3);font-size:12px">Checks that found the same result as the one before are not listed.</span>')
              + _p138_tail('Change detail · Sat 7 Nov, 14:02 · Passing → Failing · exit 1 · the last 20 lines, 2 KiB at most, secrets hidden', _P_FAIL1), 720))

    # ------------------------------------------------------------ Needs you (edits the existing picture)
    _ny = SECTIONS[_p138_idx('watch-needsyou')][4]
    _ny = _p138_sub(_ny, 'This is raised once for this change and is meant not to repeat while the check keeps failing.', 'This is raised once for this change and is meant not to repeat while the check keeps failing. It resolves itself when a check passes.')
    _ny = _p138_sub(_ny, '<span class="n">2</span></div><div class="nav"><svg class="ic"><use href="#i-chart"/></svg>Usage', '<span class="n">3</span></div><div class="nav"><svg class="ic"><use href="#i-chart"/></svg>Usage')
    _ny = _p138_sub(_ny, '<span class="fil on">Needs you 2</span>', '<span class="fil on">Needs you 3</span>')
    _ny = _p138_sub(_ny, '<div class="nyi"><span class="rk">2</span><div class="tt"><b>Needs approval</b>',
                    '<div class="nyi"><span class="rk">2</span><div class="tt"><b>Watch could not run: Lockfile check</b><div class="m"><span>Watch · Lockfile check · 3 checks in a row, since Sat 7 Nov, 00:02</span></div>'
                    '<div class="cost">The last check was cut off after 5 minutes (could not run: timed out). One row for the whole stretch: it is updated at each later check, not repeated, and it resolves itself when a check passes.</div></div>'
                    '<div class="ac"><span class="btn">Open</span></div></div>'
                    '<div class="nyi"><span class="rk">3</span><div class="tt"><b>Needs approval</b>')
    _P_NEW['watch-needsyou'] = (
        'The rows a watch raises. Row 1: “Watch failing”, its source (“Watch · ” and the watch’s name, no engine), the change in one sentence and one action, Open, which opens the watch (watch-failing); raised once per change. '
        'Row 2: “Watch could not run”, raised once after 3 checks in a row could not run (watch-command-error) and updated, not repeated, while they go on. Both rows resolve themselves when a check passes (watch-recovered): nobody clears them. '
        'None carries a risk or reversibility chip. Row 3 is the existing “Needs approval” row of needsyou-background, so the inbox now counts 3.',
        _ny)

    # ------------------------------------------------------------ apply the watch frames
    assert len(_P_NEW) == 16 and all(i.startswith('watch-') for i in _P_NEW)
    for _i, (_d, _h) in _P_NEW.items():
        _h_ = _h
        assert _h_.count('<div') == _h_.count('</div>') and _h_.count('<span') == _h_.count('</span>'), ('pass138 balance', _i)
        _k = _p138_idx(_i)
        _g, _id, _t, _od, _oh = SECTIONS[_k]
        assert _id == _i and _od != _p138_desc(_d) and _oh != _h
        SECTIONS[_k] = (_g, _id, _t, _p138_desc(_d), _h)

    # ------------------------------------------------------------ KC3: dashboard, inbox, cleared, board, narrow panel, review queue
    def _p138_set(i, f_desc=None, f_html=None):
        k = _p138_idx(i)
        g, id_, t, d, h = SECTIONS[k]
        if f_desc:
            d = f_desc(d)
        if f_html:
            h = f_html(h)
        assert h.count('<div') == h.count('</div>') and h.count('<span') == h.count('</span>'), ('pass138 balance', i)
        SECTIONS[k] = (g, id_, t, d, h)

    _P_ANSWER = ('Opening a card or a row goes to the place that already answers it, and no frame adds an Answer screen. ')
    _p138_set('needs-one-source-dashboard',
              lambda d: _p138_sub(d, 'These tiles are a state of now on this device and ignore the 30, 60 and 90 day range.',
                                  'These tiles are a live count of now on this device, not a figure over the window: they ignore the 30, 60 and 90 day range, so changing the range moves the four history tiles below and never these three.'),
              lambda h: _p138_sub(h, '<h5 class="t10h5">Right now<span class="cwpv" style="margin-left:0;flex:none;white-space:nowrap">Planned</span></h5>',
                                  '<h5 class="t10h5">Right now<span class="cwpv" style="margin-left:0;flex:none;white-space:nowrap">Planned</span><span style="margin-left:8px;color:var(--t3);font-size:12px;font-weight:400">' + _P_MARK + '</span></h5>'))
    _p138_set('needs-one-source-inbox',
              lambda d: _p138_sub(d, 'Answer is Planned (answering a worker’s question has no screen yet).',
                                  'There is no new Answer screen: the question’s action is Open thread to answer, which goes to the thread where the worker asked, the place that already answers it. '
                                  'Approve and Deny are the held-command buttons the Inbox already has, Open the merge goes to that merge’s own place in the Merge queue, and a review that waits is answered in the Review queue.'),
              lambda h: _p138_sub(h, '<div class="ac"><span class="btn">Answer</span><span class="cwpv" style="margin-left:0;flex:none;white-space:nowrap">Planned</span><span class="ghost">Open thread</span></div>',
                                  '<div class="ac"><span class="btn">Open thread to answer</span></div>'))
    _p138_set('needs-one-source-cleared',
              lambda d: _p138_sub(d, 'Answering a question has no screen yet (Planned).',
                                  'The answer is typed in the existing thread; the Inbox row’s action only opens that thread, so there is no Answer screen to build.'))
    _p138_set('needs-one-source-board',
              lambda d: _p138_sub(d, ' Source: plan row KC3', ' ' + _P_ANSWER + 'A card opens the existing place that answers it: the task’s thread for a question and a held command, the merge’s own place in the Merge queue for a merge, the Review queue for a review. Source: plan row KC3'))
    _p138_set('needs-one-source-board-narrow-panel',
              lambda d: _p138_sub(d, ' Source: plan row KC3', ' ' + _P_ANSWER + 'A card opens the existing place that answers it, as in needs-one-source-board. Source: plan row KC3'))
    _p138_set('needs-one-source-review-queue',
              lambda d: _p138_sub(d, ' Source: plan row KC3', ' ' + _P_ANSWER + 'The review is decided here with the queue’s own actions (Looks good, Comment, Revert), which exist today in ReviewQueue.tsx. Source: plan row KC3'))

    # ------------------------------------------------------------ asserts
    _p_changed = {'needs-one-source-dashboard', 'needs-one-source-inbox', 'needs-one-source-cleared', 'needs-one-source-board', 'needs-one-source-board-narrow-panel', 'needs-one-source-review-queue'} | set(_P_NEW)
    assert len(SECTIONS) == len(_P_BEFORE) and [s[1] for s in SECTIONS] == [s[1] for s in _P_BEFORE], 'pass138: ids, order or count moved'
    assert [s[2] for s in SECTIONS] == [s[2] for s in _P_BEFORE] and [s[0] for s in SECTIONS] == [s[0] for s in _P_BEFORE], 'pass138: a title or group moved'
    assert all((a == b) != (a[1] in _p_changed) for a, b in zip(SECTIONS, _P_BEFORE)), 'pass138: a section outside the 22 changed, or one of them did not'
    print('crew pass 138: changed %d sections (%d watch, %d needs-one-source); count %d unchanged' % (len(_p_changed), len(_P_NEW), len(_p_changed) - len(_P_NEW), len(SECTIONS)))
