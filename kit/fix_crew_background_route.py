"""Crew 'Background crews' frames follow what the app's background route does (2026-11-17). Executed by crew.py (exec in its namespace, after
fix_crew_join_tag_route.py, before build()), so it reuses _tb_get / _tb_put and SECTIONS. Idempotent: crew.py rebuilds the page from its sources; every edit
asserts the text it replaces, and text that is already new is skipped. Run `python3 kit/crew.py`, or alone `python3 kit/fix_crew_background_route.py`
(it then execs crew.py's namespace itself; a second run is a no-op).

Read only comparison with orbyn-dev/orbyn-engineering origin/main: crates/orbyn-core/src/crew/background.rs (name 1 to 80 characters, settings 1 to 100,
every_hours 1 to 720, turns 1 to 1000, minutes 1 to 1440, the exact error texts), crates/orbyn-core/src/store/crew_background.rs (50 crews per project, the
name clash text), crates/orbyn-contracts/src/background.rs (BackgroundState Idle / Running / Stopped / NeedsReview, BackgroundStopReason Budget /
RepeatedFailure / EngineError / Disabled, four trigger kinds, budget = turns and minutes, a crew is created off, budget never changes after creation).

1 background-new: budget is two editable fields (turns, minutes) with the limits as a hint; no tokens per engine in background-new, background-list, background-runs,
  background-budget-stopped, settings-crew.
2 background-new: a Name field (default is the template name) with the clash error in the route's words (the list behind already has a crew with that name).
3 two new frames, background-new-label (issue label trigger, Label field) and background-new-schedule (schedule trigger, Every N hours field); 'Every weekday at 07:00'
  becomes 'Every 24 hours' in background-list, background-triggers and background-narrow-panel; template and list trigger lines name only the four trigger kinds.
4 background-runs: the state cells use the route's state and reason words; no 'Merged'; no 'landed in the Review queue' claim in the frames, descriptions and the two
  Crew text rows that repeated it.
5 no Autopilot column or chip in background-list and background-runs; one description sentence, 'Autopilot mode per crew is Planned.'
6 background-list: the repository name as a plain label (the first git project), no selector.
7 no enable, disable, edit or delete confirmation is drawn.
8 background-narrow-panel and background-budget-stopped: a Planned pill beside the title and a description note.
"""
import os as _os
import re as _re

if 'SECTIONS' not in globals():
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_BG = {}


def _bg_log(item, i):
    _BG.setdefault(item, [])
    if i not in _BG[item]:
        _BG[item].append(i)


def _bg_sub(id_, where, old, new, item=''):
    txt = _tb_get(id_, where)
    if new in txt and old not in txt:
        return
    assert txt.count(old) == 1, ('fix_crew_background_route', id_, where, txt.count(old), old[:110])
    _tb_put(id_, where, txt.replace(old, new))
    if item:
        _bg_log(item, id_)


def _st(kind, word, spin=False):
    dot = '<i class="spin" aria-label="Working"></i>' if spin else '<i class="sd"></i>'
    return '<span class="st %s">%s%s</span>' % (kind, dot, word)


S_IDLE = _st('neutral', 'Idle')
S_RUN = _st('info', 'Running', True)
S_REV = _st('warn', 'Needs review')
S_BUD = _st('neutral', 'Stopped · Budget')
ON = _st('ok', 'On')
OFF = _st('neutral', 'Off')
_FOOT = ' Background crews are kept on this device, in the service’s data folder: not in a repo file and not shared through git. Triggers are not built yet; they come after the beta (4h), and until then only the stored state exists.'
_PLANNED = '<span class="cwpv" title="Planned: not built in the beta">Planned</span>'
_AUTO = 'Autopilot mode per crew is Planned.'
_STATES = 'A crew is Idle, Running, Stopped or Needs review; a Stopped crew says why: Budget, Repeated failure, Engine error or Turned off.'


def _rows(sid, cols, rows):
    out = ''
    for r in rows:
        out += '<div class="apmq" style="grid-template-columns:%s">%s</div>' % (cols, r)
    return out


# ---------------------------------------------------------------- background-list
_LC_OLD = 'minmax(0,1.3fr) minmax(0,1.2fr) minmax(0,1fr) 150px 110px'
_LC_NEW = 'minmax(0,1.3fr) minmax(0,1.2fr) minmax(0,1fr) 190px 70px'
_txt = _tb_get('background-list', 's')
if 'Autopilot' in _txt:
    assert _txt.count(_LC_OLD) == 5
    _txt = _txt.replace(_LC_OLD, _LC_NEW)
    _head_old = '<span>Crew</span><span>Starts when</span><span>Last run</span><span>State</span><span>Autopilot</span>'
    assert _txt.count(_head_old) == 1
    _txt = _txt.replace(_head_old, '<span>Crew</span><span>Starts when</span><span>Last run</span><span>State</span><span>Switch</span>')
    _chip = _re.compile(r'<span><span class="apchip dim">[A-Za-z]+</span></span>')
    assert len(_chip.findall(_txt)) == 4
    _sw = iter([ON, ON, ON, OFF])
    _txt = _txt.replace('<span><span class="st ok"><i class="sd"></i>On</span></span>', '<span>@@STATE@@</span>')
    _txt = _txt.replace('<span><span class="st neutral"><i class="sd"></i>Off</span></span>', '<span>@@STATE@@</span>')
    assert _txt.count('@@STATE@@') == 4
    for _s in (S_REV, S_IDLE, S_RUN, S_IDLE):
        _txt = _txt.replace('@@STATE@@', _s, 1)
    for _sv in (ON, ON, ON, OFF):
        _txt = _chip.sub('<span>%s</span>' % _sv, _txt, count=1)
    for _o, _n in (('Sat 7 Nov, 15:11 · landed in Review', 'Sat 7 Nov, 15:11 · 12 turns, 9 min'),
                   ('Every weekday at 07:00', 'Every 24 hours'),
                   ('Fri 6 Nov, 07:00 · 1 test fixed', 'Fri 6 Nov, 07:00 · 21 turns, 14 min'),
                   ('Sat 7 Nov, 09:30 · waiting for review', 'Sat 7 Nov, 09:30 · running, 6 min'),
                   ('When a security advisory is published', 'When a dependency update opens'),
                   ('<h6>Every run lands in the Review queue</h6><p>A background crew never merges outside the flow: its changes are checked, reviewed and merged like any other, and you review them after the merge. Its budget is set when the crew is created.</p>',
                    '<h6>Each run has a budget</h6><p>A background crew’s budget is set when it is created: a number of turns and a number of minutes for each run. A run that reaches either one is Stopped with the reason Budget.</p>')):
        assert _txt.count(_o) == 1, _o
        _txt = _txt.replace(_o, _n)
    _o = '<b>Background crews</b><span class="cwpv">Preview</span>'
    assert _txt.count(_o) == 1
    _txt = _txt.replace(_o, '<b>Background crews</b><span style="color:var(--t3);font-size:12px">orbyn-engineering</span><span class="cwpv">Preview</span>')
    _tb_put('background-list', 's', _txt)
    _bg_log('list: no Autopilot column, route state words, hours, repo label, no Review queue claim', 'background-list')
_bg_sub('background-list', 'd',
        'Background crews run without a thread: a trigger starts a crew from a template, and every run goes through the full flow and lands in the Review queue. They are kept on this device, not in the repo’s .orbyn/crew.json; this page lists them with their trigger, last run and Autopilot setting. Each can be turned on or off here.',
        'Background crews run without a thread: a trigger starts a crew from a template, and every run goes through the full flow. They are kept on this device, not in the repo’s .orbyn/crew.json. This page lists the crews of one repository, named as a plain label (the first git project, with no repository selector), with their trigger, last run, state and whether each is on or off. ' + _STATES + ' ' + _AUTO)
_bg_sub('background-list', 't', 'Background crews: triggers, templates and runs', 'Background crews: triggers, templates and runs')

# ---------------------------------------------------------------- background-new (+ two sibling frames)
_NEW_P_OLD = 'It starts when the trigger fires, runs the full flow and lands in your Review queue. It is kept on this device.'
_NEW_P_NEW = 'It is created off. Turn it on when you want its trigger to start runs. It is kept on this device.'
_CLASH = 'this project already has a background crew with that name'


def _fld(label, val, hint='', err='', mono=True):
    sty = 'font-family:var(--%s);font-size:12px' % ('mono' if mono else 'sans')
    if err:
        sty += ';box-shadow:inset 0 0 0 1px var(--red)'
    s = '<div class="fld2"><span style="color:var(--t3)">%s</span><span class="inp" style="%s">%s</span>' % (label, sty, val)
    if err:
        s += '<span style="color:var(--red);font-size:12px">%s</span>' % err
    elif hint:
        s += '<span style="color:var(--t3);font-size:11.5px">%s</span>' % hint
    return s + '</div>'


_BUDGET_OLD = '<div class="fld2"><span style="color:var(--t3)">Budget for each run</span><span class="inp" style="font-family:var(--sans)">claude 300k tokens · codex 250k tokens</span></div>'
_BUDGET = ('<div style="display:flex;gap:12px"><div style="flex:1;min-width:0">%s</div><div style="flex:1;min-width:0">%s</div></div>'
           '<span style="color:var(--t3);font-size:11.5px;margin-top:-6px">Budget for each run. Turns 1 to 1000, minutes 1 to 1440. It is set now and does not change after.</span>'
           % (_fld('Turns', '40', mono=False), _fld('Minutes', '60', mono=False)))
_NAME = _fld('Name', 'Fix failing CI', err=_CLASH, mono=False)
_TPL = '<div class="fld2"><span style="color:var(--t3)">Template</span>'
_trig_old = '<div class="fld2"><span style="color:var(--t3)">CI workflow and branch</span><span class="inp" style="font-family:var(--mono);font-size:12px">ci.yml on main</span></div>'
_trig_new = ('<div style="display:flex;gap:12px"><div style="flex:1;min-width:0">%s</div><div style="flex:1;min-width:0">%s</div></div>'
             % (_fld('CI workflow · optional', 'ci.yml'), _fld('Branch · optional', 'main')))
_ntx = _tb_get('background-new', 's')
if 'Budget for each run</span><span class="inp"' in _ntx:
    # the list behind the dialog follows background-list: no Autopilot chips, the route's state words, hours
    assert _ntx.count(_LC_OLD) == 4
    _ntx = _ntx.replace(_LC_OLD, _LC_NEW)
    _chip2 = _re.compile(r'<span><span class="apchip dim">[A-Za-z]+</span></span>')
    assert len(_chip2.findall(_ntx)) == 4
    for _o in ('<span><span class="st ok"><i class="sd"></i>On</span></span>', '<span><span class="st neutral"><i class="sd"></i>Off</span></span>'):
        _ntx = _ntx.replace(_o, '<span>@@STATE@@</span>')
    assert _ntx.count('@@STATE@@') == 4
    for _s2 in (S_REV, S_IDLE, S_RUN, S_IDLE):
        _ntx = _ntx.replace('@@STATE@@', _s2, 1)
    for _sv in (ON, ON, ON, OFF):
        _ntx = _chip2.sub('<span>%s</span>' % _sv, _ntx, count=1)
    for _o, _n in (('Sat 7 Nov, 15:11 · landed in Review', 'Sat 7 Nov, 15:11 · 12 turns, 9 min'),
                   ('Every weekday at 07:00', 'Every 24 hours'),
                   ('Fri 6 Nov, 07:00 · 1 test fixed', 'Fri 6 Nov, 07:00 · 21 turns, 14 min'),
                   ('Sat 7 Nov, 09:30 · waiting for review', 'Sat 7 Nov, 09:30 · running, 6 min'),
                   ('When a security advisory is published', 'When a dependency update opens')):
        assert _ntx.count(_o) == 1, _o
        _ntx = _ntx.replace(_o, _n)
    for _o, _n in ((_NEW_P_OLD, _NEW_P_NEW), (_BUDGET_OLD, _BUDGET), (_trig_old, _trig_new), (_TPL, _NAME + _TPL)):
        assert _ntx.count(_o) == 1, _o[:80]
        _ntx = _ntx.replace(_o, _n)
    _tb_put('background-new', 's', _ntx)
    _bg_log('new: Name with clash error, Turns and Minutes fields, no tokens', 'background-new')
_bg_sub('background-new', 'd',
        'Creating one is a short form: pick the template, what starts it (CI fails, an issue gets a label, a schedule, a dependency update), the details of that trigger, and a budget for each run. Saving keeps it on this device; Orbyn never writes .orbyn/crew.json. Autopilot follows the repo unless the crew overrides it.',
        'Creating one is a short form: a name (1 to 80 characters, the template’s name to start with), the template, what starts it (CI fails, an issue gets a label, a schedule, a dependency update), the details of that trigger, and a budget for each run: turns (1 to 1000) and minutes (1 to 1440). A project holds at most 50 background crews. Saving keeps it on this device, off until you turn it on; Orbyn never writes .orbyn/crew.json. The name here clashes with the crew already in the list behind, so the form says “' + _CLASH + '” (the check ignores upper and lower case). The label field and the hours field are drawn in the two frames after this one. ' + _AUTO)

if not any(s[1] == 'background-new-label' for s in SECTIONS):
    _ix = [k for k, s in enumerate(SECTIONS) if s[1] == 'background-new'][0]
    _g, _i, _t, _d, _s = SECTIONS[_ix]
    _v = {}
    for _id, _title, _tpl_i, _trig_i, _fields, _name, _desc in (
        ('background-new-label', 'Create a background crew: an issue label', 1, 1,
         _fld('Label', 'flaky-test', hint='1 to 100 characters. An issue that gets this label starts a run.'), 'Flaky test',
         'The same form for the issue label trigger: the Label field is required, 1 to 100 characters (“label is 1 to 100 characters”; without it the route says “a issue_label trigger needs label”). The name is free, so there is no clash.'),
        ('background-new-schedule', 'Create a background crew: every N hours', 1, 2,
         _fld('Every N hours', '24', hint='1 to 720.', mono=False), 'Flaky test',
         'The same form for the schedule trigger: Every N hours is required, 1 to 720 (“every_hours is 1 to 720”). A schedule is a number of hours, not a clock time or a day of the week.')):
        _x = _s
        _x = _x.replace(_NAME, _fld('Name', _name, mono=False))
        _x = _re.sub(r'<div class="cwseg"><span class="on">Fix failing CI</span><span>Flaky test</span>', '<div class="cwseg"><span>Fix failing CI</span><span class="on">Flaky test</span>', _x, count=1)
        _x = _x.replace('<div class="cwseg"><span class="on">CI fails</span><span>An issue gets a label</span><span>On a schedule</span>',
                        '<div class="cwseg"><span>CI fails</span><span%s>An issue gets a label</span><span%s>On a schedule</span>' % (' class="on"' if _trig_i == 1 else '', ' class="on"' if _trig_i == 2 else ''))
        assert _trig_new in _x and 'class="on">Flaky test' in _x
        _x = _x.replace(_trig_new, _fields)
        SECTIONS.insert(_ix + 1, (_g, _id, _title, _desc + _FOOT, _x))
        _ix += 1
        _bg_log('new frames for the label field and the hours field', _id)
    # keep label before schedule in the page order
    _a = [k for k, s in enumerate(SECTIONS) if s[1] == 'background-new-label'][0]
    _b = [k for k, s in enumerate(SECTIONS) if s[1] == 'background-new-schedule'][0]
    if _b < _a:
        SECTIONS[_a], SECTIONS[_b] = SECTIONS[_b], SECTIONS[_a]

# ---------------------------------------------------------------- background-templates
_bg_sub('background-templates', 's', 'Starts when: A test fails and passes on the same commit', 'Starts when: an issue gets a label, or every N hours', 'templates: starts-when lines name only the four trigger kinds')
_bg_sub('background-templates', 's', 'Starts when: An advisory is published for a dependency', 'Starts when: a dependency update opens, or an issue gets a label', 'templates: starts-when lines name only the four trigger kinds')
_bg_sub('background-templates', 's', 'Starts when: CI fails on main', 'Starts when: CI fails on main')
_bg_sub('background-templates', 's', 'Starts when: A dependency update opens', 'Starts when: a dependency update opens')

# ---------------------------------------------------------------- background-triggers
_bg_sub('background-triggers', 's', 'Every weekday at 07:00', 'Every 24 hours', 'triggers: schedule is a number of hours')
_bg_sub('background-triggers', 'd', 'a schedule and a dependency update.', 'a schedule (every N hours, 1 to 720) and a dependency update.', 'triggers: schedule is a number of hours')

# ---------------------------------------------------------------- background-runs
_txt = _tb_get('background-runs', 's')
if 'Autopilot' in _txt:
    assert _txt.count(_LC_OLD) == 5
    _txt = _txt.replace(_LC_OLD, 'minmax(0,1.3fr) minmax(0,1.2fr) minmax(0,1fr) 190px')
    _o = '<span>Run</span><span>Started by</span><span>Result</span><span>State</span><span>Autopilot</span>'
    assert _txt.count(_o) == 1
    _txt = _txt.replace(_o, '<span>Run</span><span>Started by</span><span>Result</span><span>State</span>')
    _txt, _n = _re.subn(r'<span><span class="apchip dim">[A-Za-z]+</span></span>', '', _txt)
    assert _n == 4
    for _o, _n in (('Landed in Review · 15:49 · Medium</span><span><span class="st ok"><i class="sd"></i>Merged</span></span>', 'Finished 15:49 · 12 turns, 9 min</span><span>%s</span>' % S_REV),
                   ('Waiting for review · Low</span><span><span class="st ok"><i class="sd"></i>Merged</span></span>', 'Finished 09:52 · 7 turns, 4 min</span><span>%s</span>' % S_REV),
                   ('Running · 6 min</span><span><span class="st info"><i class="spin" aria-label="Working"></i>Running</span></span>', 'Running · 6 min</span><span>%s</span>' % S_RUN),
                   ('Stopped · budget</span><span><span class="st neutral"><i class="sd"></i>Stopped</span></span>', '40 of 40 turns · 31 of 60 min</span><span>%s</span>' % S_BUD)):
        assert _txt.count(_o) == 1, _o
        _txt = _txt.replace(_o, _n)
    _tb_put('background-runs', 's', _txt)
    _bg_log('runs: route state words, no Merged, no Autopilot, no Review queue claim', 'background-runs')
_bg_sub('background-runs', 't', 'Background runs: each lands in the Review queue', 'Background runs: state and spend')
_bg_sub('background-runs', 'd',
        'A run is a crew like any other, with a row here: what started it, how it ended and where it landed. A run that finishes lands in the Review queue, tagged with the background crew that made it. A run that hits its budget is Stopped with that reason, not Failed.',
        'A run is a crew like any other, with a row here: what started it, what it spent and its state. A run is Running, Stopped or Needs review, and a Stopped run says why: Budget, Repeated failure, Engine error or Turned off. A run that hits its budget (turns or minutes) is Stopped with the reason Budget, not Failed. ' + _AUTO)

# ---------------------------------------------------------------- background-empty
_bg_sub('background-empty', 's', 'runs the whole flow, and lands its change in your Review queue. Triggers are not built yet.', 'runs the whole flow, and waits for your review. Triggers are not built yet.', 'empty: no Review queue claim')

# ---------------------------------------------------------------- background-narrow-panel
_txt = _tb_get('background-narrow-panel', 's')
if '<b>Crew</b><span class="cwpv">Preview</span><span class="pha">' in _txt and 'Every weekday' in _txt:
    _txt = _txt.replace('<b>Crew</b><span class="cwpv">Preview</span><span class="pha">', '<b>Crew</b><span class="cwpv">Preview</span>%s<span class="pha">' % _PLANNED, 1)
    _txt = _txt.replace('Every weekday at 07:00', 'Every 24 hours').replace('When a security advisory is published', 'When a dependency update opens')
    for _o, _n in (('Fix failing CI</b><span class="st ok"><i class="sd"></i>On</span>', 'Fix failing CI</b>' + S_REV),
                   ('Flaky test finder</b><span class="st ok"><i class="sd"></i>On</span>', 'Flaky test finder</b>' + S_IDLE),
                   ('Dependency bump</b><span class="st ok"><i class="sd"></i>On</span>', 'Dependency bump</b>' + S_RUN),
                   ('Security advisories</b><span class="st neutral"><i class="sd"></i>Off</span>', 'Security advisories</b>' + S_IDLE)):
        assert _txt.count(_o) == 1, _o
        _txt = _txt.replace(_o, _n)
    _tb_put('background-narrow-panel', 's', _txt)
    _bg_log('narrow panel: Planned pill, route state words, hours', 'background-narrow-panel')
_bg_sub('background-narrow-panel', 'd', 'Runs and settings open in Crew.', 'Runs and settings open in Crew. This panel view is Planned. ' + _AUTO)

# ---------------------------------------------------------------- background-budget-stopped
_txt = _tb_get('background-budget-stopped', 's')
if '300k of 300k tokens' in _txt:
    _o = '<h3>Crew<span class="cwpv">Preview</span></h3>'
    assert _txt.count(_o) == 1
    _txt = _txt.replace(_o, '<h3>Crew<span class="cwpv">Preview</span>%s</h3>' % _PLANNED)
    for _o, _n in (('300k of 300k tokens', '40 of 40 turns · 31 of 60 min'),
                   ('Fix failing CI · e44b01d · Stopped · budget', 'Fix failing CI · e44b01d · Stopped · Budget'),
                   ('<span class="ghost">Raise the budget and continue</span>', ''),
                   ('<span class="rtag">Stopped · budget</span> It reached its budget. What it finished is merged or ready; the rest is listed.',
                    '<span class="rtag">Stopped · Budget</span> It reached its budget. What it finished is ready to review; the rest is listed.')):
        assert _txt.count(_o) == 1, _o
        _txt = _txt.replace(_o, _n)
    _tb_put('background-budget-stopped', 's', _txt)
    _bg_log('budget-stopped: Planned pill, turns and minutes, no merged claim', 'background-budget-stopped')
_bg_sub('background-narrow-panel', 't', 'Background crews in a 320 px panel', 'Background crews in a 320 px panel (Planned)')
_bg_sub('background-budget-stopped', 't', 'A background run that reached its budget', 'A background run that reached its budget (Planned)')
_bg_sub('background-budget-stopped', 'd',
        'A background crew’s budget is set when it is created, with a default in Settings › Crew. A run that reaches it is Stopped with the reason “budget”, not Failed, and it lands in the Review queue with what it finished and what it didn’t, like any other run.',
        'A background crew’s budget is set when it is created: turns and minutes for each run. A run that reaches either one is Stopped with the reason Budget, not Failed, and the crew shows Stopped · Budget. This review row for it is Planned: the beta reports the state, not this row. ' + _AUTO)

# ---------------------------------------------------------------- needsyou-background (wording only)
_bg_sub('needsyou-background', 's', 'Paused: budget reached', 'Stopped · Budget', 'needsyou-background: the route’s state words')
_bg_sub('needsyou-background', 's', 'The run stopped at its budget. Raise the budget, or leave it paused.', 'The run stopped at its budget.', 'needsyou-background: the route’s state words')
_bg_sub('needsyou-background', 'd', '“Paused: budget reached” or “Needs approval”', '“Stopped · Budget” or “Needs approval”', 'needsyou-background: the route’s state words')

# ---------------------------------------------------------------- other Crew frames that repeat the budget or the Review queue claim
_sc = _tb_get('settings-crew', 's')
_row = _re.compile(r'<div class="setrow"><div><b>Default budget for background crews</b>.*?</span></div>', _re.S)
if 'Default budget for background crews' in _sc:
    assert len(_row.findall(_sc)) == 1 and _row.search(_sc).group(0).count('<div class="setrow">') == 1
    _tb_put('settings-crew', 's', _row.sub('', _sc, count=1))
    _bg_log('settings-crew: the background budget row is removed (the route has no Settings default)', 'settings-crew')
_bg_sub('crew-decisions', 's', 'reaching it means Stopped (budget), and the run lands in the Review queue with what it finished.', 'reaching it means Stopped with the reason Budget.', 'crew-decisions: no Review queue claim')

for _k, _v in _BG.items():
    print('crew background route: %s: %s' % (_k, ', '.join(_v)))
