"""Crew, the background crew create form with its daily budget, drawn as the app builds it (orbyn-dev/orbyn-engineering origin/main 47d8963ab; the code decides, the frames decide the look).
Executed by crew.py (exec in its namespace, after fix_crew_copy_857_856.py, before build()), so it reuses SECTIONS. Idempotent: crew.py rebuilds the page from its sources, every replacement
asserts the text it replaces and how often it occurs, a frame already in SECTIONS is not added twice, and a second run changes nothing. Alone: `python3 kit/fix_crew_background_daily_budget.py`.

Code read:
  web/src/features/crew/autopilot/approvals/BackgroundCreate.tsx: the form (fields bg-daily-runs "Runs a day" and bg-daily-turns "Turns a day", one pair, one shared hint under both; the pair is
    always two columns; the Segmented wraps; a field refusal shows under its field, any other refusal as one line under the hints; Create is disabled until every number is a whole number in range);
    backgroundModel.ts (DEFAULT_BUDGET 40 and 60, DEFAULT_DAILY runs 2 and turns 80, LIMITS turns 1000, minutes 1440, dailyRuns 1000, dailyTurns 10000, hours 720); fieldOf (a message matching
    /daily budget.*runs/ is the Runs field, /daily budget.*turns/ the Turns field, checked before the per-run budget's words).
  crates/orbyn-core/src/crew/background.rs (background_create): the refusals "the daily budget is 1 to 1000 runs" and "the daily budget is 1 to 10000 turns", "utc_offset_minutes is -840 to 840";
    background_daily.rs: "daily budget spent: <engine>. It resets at <time>." is the refusal of a run START, never of the form.
  docs/crew/background-engine-start.md (PR 2): the daily budget is per engine, fixed at creation, never defaulted by the service, resets at the person's midnight (their clock goes with the create body).

Changes background-new, background-new-label and background-new-schedule in place (two fields and a hint, description). Adds 6 frames after background-new-schedule (same group):
  background-create-daily-max, -min, -invalid, -refused-runs, -refused-turns, -narrow.
"""
import os as _os

if 'SECTIONS' not in globals():
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_BD = {'new': [], 'changed': []}


def _bd_idx(id_):
    for _k, _s in enumerate(SECTIONS):
        if _s[1] == id_:
            return _k
    raise AssertionError(('fix_crew_background_daily_budget: no section', id_))


def _bd_has(id_):
    return any(_s[1] == id_ for _s in SECTIONS)


def _bd_sub(s, old, new, count=1):
    assert s.count(old) == count, ('fix_crew_background_daily_budget: replace', s.count(old), count, old[:110])
    return s.replace(old, new)


_TURNS_PAIR = '<div style="display:flex;gap:12px"><div style="flex:1;min-width:0"><div class="fld2"><span style="color:var(--t3)">Turns</span>'
_TAIL = '<div class="ra"><span class="ghost">Cancel</span><span class="btn">Create background crew</span></div>'
_RUN_HINT = 'Budget for each run. Turns 1 to 1000, minutes 1 to 1440. It is set now and does not change after.'
_DAILY_HINT = 'Daily budget for each engine. Runs 1 to 1000, turns 1 to 10000. It is set now and does not change after, and it resets at your midnight.'
_NAME_ERR = ('<span class="inp" style="font-family:var(--sans);font-size:12px;box-shadow:inset 0 0 0 1px var(--red)">Fix failing CI</span>'
             '<span style="color:var(--red);font-size:12px">this project already has a background crew with that name</span>')
_NAME_OK = ('<span class="inp" style="font-family:var(--sans);font-size:12px">Fix failing CI on main</span>'
            '<span style="color:var(--t3);font-size:11.5px">1 to 80 characters</span>')


def _bd_field(label, val, err=None):
    return ('<div style="flex:1;min-width:0"><div class="fld2"><span style="color:var(--t3)">%s</span><span class="inp" style="font-family:var(--sans);font-size:12px">%s</span>%s</div></div>'
            % (label, val, ('<span style="color:var(--red);font-size:12px">%s</span>' % err) if err else ''))


def _bd_budget(turns='40', minutes='60', runs='2', dturns='80', e_runs=None, e_turns=None, disabled=False):
    """Per-run pair and hint, daily pair and hint, the buttons: the form from Turns to Create."""
    return ('<div style="display:flex;gap:12px">%s%s</div><span style="color:var(--t3);font-size:11.5px;margin-top:-6px">%s</span>'
            '<div style="display:flex;gap:12px">%s%s</div><span style="color:var(--t3);font-size:11.5px;margin-top:-6px">%s</span>'
            '<div class="ra"><span class="ghost">Cancel</span><span class="btn"%s>Create background crew</span></div>'
            % (_bd_field('Turns', turns), _bd_field('Minutes', minutes), _RUN_HINT,
               _bd_field('Runs a day', runs, e_runs), _bd_field('Turns a day', dturns, e_turns), _DAILY_HINT,
               ' aria-disabled="true" style="opacity:.4"' if disabled else ''))


def _bd_swap_tail(h, budget):
    a = h.index(_TURNS_PAIR)
    b = h.index(_TAIL) + len(_TAIL)
    assert h.count(_TURNS_PAIR) == 1 and h.count(_TAIL) == 1 and a < b
    assert h[a:b].count(_RUN_HINT) == 1
    return h[:a] + budget + h[b:]


_SIZE = 'style="height:840px"'
_APP = '<div class="app uni has-side collapsed">'


def _bd_tall(h, app_style=_SIZE):
    return _bd_sub(h, _APP, '<div class="app uni has-side collapsed" %s>' % app_style)


_D_ADD = (' The form now has the daily budget: Runs a day and Turns a day, one pair of fields under the per-run budget with its own hint, “Daily budget for each engine. Runs 1 to 1000, turns 1 to 10000. '
          'It is set now and does not change after, and it resets at your midnight.” They start at 2 runs and 80 turns (the form’s defaults; the service never defaults them) and are required: Create stays off until '
          'every number is a whole number in range. The budget is per engine, fixed when the crew is created (it cannot be edited after) and the day turns at the person’s local midnight, because the form sends the '
          'person’s clock with the crew. Built: orbyn-engineering #750 (the service) and the form after it; the Preview pill is the dialog’s own. Drawn at 1160 by 840 so the taller form fits. '
          'The other states are in background-create-daily-max, -min, -invalid, -refused-runs, -refused-turns and -narrow.')
_D_OLD_BUDGET = 'and a budget for each run: turns (1 to 1000) and minutes (1 to 1440).'
_D_NEW_BUDGET = 'a budget for each run: turns (1 to 1000) and minutes (1 to 1440), and a daily budget for each engine: runs (1 to 1000) and turns (1 to 10000).'

# ---------------------------------------------------------------- 1. the three existing form frames
for _id in ('background-new', 'background-new-label', 'background-new-schedule'):
    _k = _bd_idx(_id)
    _g, _i, _t, _d, _h = SECTIONS[_k]
    if 'Runs a day' in _h:
        continue
    _h = _bd_swap_tail(_h, _bd_budget())
    _h = _bd_tall(_h)
    if _id == 'background-new':
        _d = _bd_sub(_d, _D_OLD_BUDGET, _D_NEW_BUDGET)
        _d = _bd_sub(_d, 'the budget starts at 40 turns and 60 minutes, with one hint under both.', 'the budget starts at 40 turns and 60 minutes, with one hint under both.' + _D_ADD)
    else:
        _d = _bd_sub(_d, ' Background crews are kept on this device', ' The budget fields are the same as in background-new, with the daily budget drawn at its defaults (2 runs, 80 turns). Background crews are kept on this device')
    SECTIONS[_k] = (_g, _i, _t, _d, _h)
    _BD['changed'].append(_id)

# ---------------------------------------------------------------- 2. new frames
_G, _, _, _, _BASE_CI = SECTIONS[_bd_idx('background-new')]
_BASE_CI = _bd_sub(_BASE_CI, _NAME_ERR, _NAME_OK)
_BASE_LABEL = SECTIONS[_bd_idx('background-new-label')][4]
_BASE_SCHED = SECTIONS[_bd_idx('background-new-schedule')][4]
_TAIL_NOTE = ' Sample data: the crews are examples; the field names, limits and sentences are the app’s.'

_FRAMES = []


def _bd_frame(id_, title, desc, base, budget):
    """A frame from a form frame already changed above: only the budget block differs."""
    assert 'height:840px' in base
    _FRAMES.append((id_, title, desc + _TAIL_NOTE, _bd_swap_tail(base, budget)))


_bd_frame('background-create-daily-max', 'Create a background crew: every number at its top limit',
          'Every budget field at the highest value the form takes: 1000 turns and 1440 minutes for each run, 1000 runs and 10000 turns a day for each engine. All four are valid, so Create is on. '
          'The service takes the same range (the daily budget is 1 to 1000 runs and 1 to 10000 turns). The daily numbers are not shown with a thousands separator: the form writes them as typed. '
          'The schedule trigger is drawn so its field (every 24 hours) sits beside the budget. Built: orbyn-engineering #750.',
          _BASE_SCHED, _bd_budget('1000', '1440', '1000', '10000'))
_bd_frame('background-create-daily-min', 'Create a background crew: every number at its bottom limit',
          'Every budget field at 1: one turn and one minute for each run, one run and one turn a day for each engine. All four are valid, so Create is on; the form does not ask for more than one. '
          'The crew would stop at its first turn, which is the person’s choice. Drawn with the issue label trigger. Built: orbyn-engineering #750.',
          _BASE_LABEL, _bd_budget('1', '1', '1', '1'))
_bd_frame('background-create-daily-invalid', 'Create a background crew: daily numbers out of range',
          'Runs a day is 1001 and Turns a day is 0. The form shows no sentence of its own: the numbers stay as typed, the hints under the fields keep the limits, and Create is off until both are whole numbers '
          'from 1 to 1000 (runs) and 1 to 10000 (turns). The same holds for an empty field, 0, a negative number, a number with a decimal and a number over the limit. Nothing is sent, so nothing is refused; the service’s '
          'sentences appear only in the two frames after this one. Built: orbyn-engineering form after #750.',
          _BASE_CI, _bd_budget(runs='1001', dturns='0', disabled=True))
_bd_frame('background-create-daily-refused-runs', 'Create a background crew: the service refuses the daily runs',
          'The service refused the request and the form shows its sentence under Runs a day: “the daily budget is 1 to 1000 runs”. The form tells the field from the words (“daily budget” and “runs”, checked before '
          'the per-run budget’s words), so the sentence sits under Runs a day and nowhere else; the shared hint stays. Editing the field drops the sentence, and Create is on again for the next try. '
          'The form checks the same limits before it sends, so this state shows only when the service’s limit differs from the form’s (a service older or newer than this page); the sample sends 1000 for that reason. '
          'It is not the refusal of a run: “daily budget spent: &lt;engine&gt;. It resets at &lt;time&gt;.” belongs to a run that starts after the crew exists, and the web shows that stop in Needs you (needsyou-daily-budget-stop). '
          'Built: orbyn-engineering #750 (the sentence) and the form after it (fieldOf).',
          _BASE_CI, _bd_budget(runs='1000', e_runs='the daily budget is 1 to 1000 runs'))
_bd_frame('background-create-daily-refused-turns', 'Create a background crew: the service refuses the daily turns',
          'The same as background-create-daily-refused-runs for the other field: “the daily budget is 1 to 10000 turns” under Turns a day. Only one field carries a sentence at a time: a new refusal replaces the last. '
          'A sentence that names no field, such as the clock’s (“utc_offset_minutes is -840 to 840”, which the form cannot cause because the browser’s offset is always in range), would show as one line under the hints. '
          'Built: orbyn-engineering #750 and the form after it.',
          _BASE_CI, _bd_budget(dturns='10000', e_turns='the daily budget is 1 to 10000 turns'))

# narrow: a 520 px window; the dialog is min(600, 100vw - 32) wide, the pairs stay two columns, the template and trigger choices wrap
_nb = _bd_swap_tail(_BASE_CI, _bd_budget(dturns='10000', e_turns='the daily budget is 1 to 10000 turns'))
_nb = _bd_sub(_nb, 'height:840px', 'width:520px;height:920px')
_nb = _bd_sub(_nb, '<div class="cwdlg" style="width:600px;margin-top:64px">', '<div class="cwdlg" style="width:488px;margin-top:90px">')
_nb = _bd_sub(_nb, '<div class="cwseg">', '<div class="cwseg" style="flex-wrap:wrap;max-width:100%">', count=2)
# the page behind has no room for its status lines, crew name and list at this width, so they are left out
_nb = _bd_sub(_nb, '<span class="end">claude 412k of 1M tokens · codex 62% of its weekly limit · 2h 14m</span>', '')
_nb = _bd_sub(_nb, '<span style="margin-left:auto">Main is healthy · watched since 09:00</span>', '')
_a = _nb.index('<div style="padding:12px 20px"><div class="cllist">')
_b = _nb.index('<div class="cwov">')
assert _nb.count('<div class="cllist">') == 1 and _nb[_a:_b].count('class="apmq"') == 4 and _a < _b
_nb = _nb[:_a] + _nb[_b:]
_nb = _bd_sub(_nb, '<span class="sub">Login redirect crew · Lead: Fix login redirect on claude · 3 workers</span>', '')
_FRAMES.append(('background-create-daily-narrow', 'Create a background crew in a 520 px window: the daily budget',
                'In a 520 px window the dialog is 488 px wide (the window less 32): the “Starts when” choices wrap onto a second line (the Template choices still fit), and the pairs of fields stay two columns. '
                'The sample refuses Turns a day, as in background-create-daily-refused-turns; the sentence fits its column at this width, and it would wrap inside the column in a narrower one. The shared hints are full width. '
                'The page behind shows only its header, tabs and Crew toolbar: the crew list and the status lines have no room at this width and are left out. Drawn at 520 by 920. '
                'Built: orbyn-engineering form after #750 (.ap-bg-new .segmented wraps; .ap-pair is two columns at any width).' + _TAIL_NOTE, _nb))

_at = _bd_idx('background-new-schedule')
for _n, (_id, _t, _d, _h) in enumerate(_FRAMES):
    if _bd_has(_id):
        continue
    SECTIONS.insert(_at + 1 + _n, (_G, _id, _t, _d, _h))
    _BD['new'].append(_id)

for _kk in ['background-new', 'background-new-label', 'background-new-schedule'] + [f[0] for f in _FRAMES]:
    _hh = SECTIONS[_bd_idx(_kk)][4]
    assert _hh.count('<div') == _hh.count('</div>'), ('unbalanced div', _kk)
    assert _hh.count('Runs a day') == 1 and _hh.count('Turns a day') == 1 and _hh.count(_DAILY_HINT) == 1, ('daily fields', _kk)
print('crew background daily budget: %s' % '; '.join('%s: %s' % (k, ', '.join(v)) for k, v in _BD.items() if v))
