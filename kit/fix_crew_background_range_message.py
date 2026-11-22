"""Crew, the background create form says why Create is off: the range under a number that is out of range or empty (Beta; proposed wording, the app does not draw it yet).
Executed by crew.py after fix_crew_background_daily_budget.py (it reuses that kit's helpers _bd_*). Idempotent: crew.py rebuilds the page from its sources, every replacement asserts the text it
replaces and how often it occurs, a frame already in SECTIONS is not added twice, and a second run changes nothing. Alone: `python3 kit/fix_crew_background_range_message.py`.

Code read (orbyn-engineering origin/main 640599d0): web/src/features/crew/autopilot/approvals/BackgroundCreate.tsx. `whole()` turns a field into null when it is empty, not a whole number or outside
1..max, and `ready` then keeps Create off; the form says nothing about it, only the hints under the fields name the ranges. Fields that can turn Create off: Name (1 to 80 characters, LIMITS.name), Label
(1 to 100, LIMITS.text, issue label trigger), Every N hours (1 to 720, schedule trigger), Turns (1 to 1000), Minutes (1 to 1440), Runs a day (1 to 1000), Turns a day (1 to 10000). CI workflow and Branch are
optional and never turn it off. The sentence is drawn in the field-error style under its field, the same place as a refusal of the service; where the field has a hint of its own (Name, Label, hours) the sentence
replaces it, as a refusal does (Entry), and the budget's shared hints stay. Wording style: "Use 1 to N ..." (lead's ruling). The refusals of the service are unchanged.

Changes background-create-daily-invalid in place. Adds 5 frames after it: background-create-daily-range-per-run, -empty, -hours, -name-label, -narrow.
"""
import os as _os

if 'SECTIONS' not in globals():
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_RG = {'new': [], 'changed': []}
_ZW = '&#8203;'
_E_RUNS, _E_DTURNS = 'Use 1 to 1000 runs a day', 'Use 1 to 10000 turns a day'
_E_TURNS, _E_MIN, _E_HOURS = 'Use 1 to 1000 turns', 'Use 1 to 1440 minutes', 'Use 1 to 720 hours'
_E_NAME, _E_LABEL = 'Use 1 to 80 characters', 'Use 1 to 100 characters'
_RED = '<span style="color:var(--red);font-size:12px">%s</span>'


def _rg_budget(turns='40', minutes='60', runs='2', dturns='80', e_turns=None, e_min=None, e_runs=None, e_dturns=None):
    return _bd_budget(turns, minutes, runs, dturns, disabled=True).replace(
        _bd_field('Turns', turns) + _bd_field('Minutes', minutes), _bd_field('Turns', turns, e_turns) + _bd_field('Minutes', minutes, e_min)).replace(
        _bd_field('Runs a day', runs) + _bd_field('Turns a day', dturns), _bd_field('Runs a day', runs, e_runs) + _bd_field('Turns a day', dturns, e_dturns))


def _rg_swap(h, budget):
    """Like _bd_swap_tail, for a form whose Create button may already be off."""
    a = h.index(_TURNS_PAIR)
    end = 'Create background crew</span></div>'
    b = h.index(end, a) + len(end)
    assert h.count(_TURNS_PAIR) == 1 and h[a:b].count(_RUN_HINT) == 1
    return h[:a] + budget + h[b:]


def _rg_get(id_):
    return SECTIONS[_bd_idx(id_)]


_BEta = ('Beta. The wording is proposed: the app turns Create off and says nothing, so this is the one change the frames ask the app for (the form checks the same ranges as before; no limit changes). '
         'The sentence sits under the field in the field-error style, appears while the value is empty, not a whole number or outside the range, goes when the value is valid, and Create stays off while any sentence shows. '
         'Sample data: the crews are examples; the limits are the app’s.')

# ---------------------------------------------------------------- 1. background-create-daily-invalid, in place
_k = _bd_idx('background-create-daily-invalid')
_g, _i, _t, _d, _h = SECTIONS[_k]
if _E_RUNS not in _h:
    _h = _rg_swap(_h, _rg_budget(runs='1001', dturns='0', e_runs=_E_RUNS, e_dturns=_E_DTURNS))
    _d = ('Runs a day is 1001 and Turns a day is 0. Each field says what it takes, in the field-error style under it: “Use 1 to 1000 runs a day” and “Use 1 to 10000 turns a day”. The shared hint under the pair keeps the limits '
          'and the rule that it is set now and does not change after. Create is off until both are whole numbers in range. The same sentence shows for an empty field, 0, a negative number, a number with a decimal and a number over the limit '
          '(background-create-daily-range-empty). The service’s own sentences appear only in the two refusal frames after the range frames, and a value the form lets through is never refused for its range. ' + _BEta)
    SECTIONS[_k] = (_g, _i, _t, _d, _h)
    _RG['changed'].append('background-create-daily-invalid')

# ---------------------------------------------------------------- 2. new frames
_G = _rg_get('background-create-daily-invalid')[0]
_CI = _rg_get('background-create-daily-invalid')[4]
_SCHED = _rg_get('background-create-daily-max')[4]
_LABEL = _rg_get('background-create-daily-min')[4]
_NARROW = _rg_get('background-create-daily-narrow')[4]
_FR = []

_FR.append(('background-create-daily-range-per-run', 'Create a background crew: the range under the per-run numbers',
            'Turns is 0 and Minutes is 1441: “Use 1 to 1000 turns” and “Use 1 to 1440 minutes” under their fields. The shared hint under the pair stays, and the daily numbers are valid and say nothing. Create is off. ' + _BEta,
            _rg_swap(_CI, _rg_budget(turns='0', minutes='1441', e_turns=_E_TURNS, e_min=_E_MIN))))
_FR.append(('background-create-daily-range-empty', 'Create a background crew: an empty number and a decimal',
            'Runs a day is empty and Turns a day is 1.5, so both say what they take: “Use 1 to 1000 runs a day” and “Use 1 to 10000 turns a day”. An empty field shows no value, not a zero. Drawn with the issue label trigger. Create is off. ' + _BEta,
            _rg_swap(_LABEL, _rg_budget(runs=_ZW, dturns='1.5', e_runs=_E_RUNS, e_dturns=_E_DTURNS))))

_hh = _rg_swap(_SCHED, _rg_budget())
_a = '<span class="inp" style="font-family:var(--sans);font-size:12px">24</span><span style="color:var(--t3);font-size:11.5px">1 to 720.</span>'
_hh = _bd_sub(_hh, _a, '<span class="inp" style="font-family:var(--sans);font-size:12px">0</span>' + _RED % _E_HOURS)
_FR.append(('background-create-daily-range-hours', 'Create a background crew: the range under Every N hours',
            'The schedule trigger with Every N hours at 0: “Use 1 to 720 hours” replaces the field’s own hint (“1 to 720.”), as a refusal of the service does. The budget fields are valid. Create is off. ' + _BEta, _hh))

_nl = _rg_swap(_LABEL, _rg_budget())
_nl = _bd_sub(_nl, '<span class="inp" style="font-family:var(--sans);font-size:12px">Flaky test</span><span style="color:var(--t3);font-size:11.5px">1 to 80 characters</span>',
              '<span class="inp" style="font-family:var(--sans);font-size:12px">' + _ZW + '</span>' + _RED % _E_NAME)
_nl = _bd_sub(_nl, '<span class="inp" style="font-family:var(--mono);font-size:12px">flaky-test</span><span style="color:var(--t3);font-size:11.5px">1 to 100 characters. An issue that gets this label starts a run.</span>',
              '<span class="inp" style="font-family:var(--mono);font-size:12px">' + _ZW + '</span>' + _RED % _E_LABEL)
_FR.append(('background-create-daily-range-name-label', 'Create a background crew: an empty name and an empty label',
            'Name and Label are both empty: “Use 1 to 80 characters” and “Use 1 to 100 characters” replace their hints (Name 1 to 80, Label 1 to 100 for the issue label trigger). CI workflow and Branch are optional, so an empty one never says anything. '
            'The Label hint’s second sentence (“An issue that gets this label starts a run.”) goes with it while the label is empty and returns once it is valid. Create is off. ' + _BEta, _nl))

_FR.append(('background-create-daily-range-narrow', 'Create a background crew in a 520 px window: the range under every number',
            'In a 520 px window all four budget numbers are out of range (0, 1441, 1001, 0), each with its sentence under its field: “Use 1 to 1000 turns”, “Use 1 to 1440 minutes”, “Use 1 to 1000 runs a day”, “Use 1 to 10000 turns a day”. '
            'Each fits its column on one line at this width. The window is the one of background-create-daily-narrow. Drawn at 520 by 1010. Create is off. ' + _BEta,
            _bd_sub(_rg_swap(_NARROW, _rg_budget(turns='0', minutes='1441', runs='1001', dturns='0', e_turns=_E_TURNS, e_min=_E_MIN, e_runs=_E_RUNS, e_dturns=_E_DTURNS)), 'height:920px', 'height:1010px')))

_at = _bd_idx('background-create-daily-invalid')
for _n, (_id, _t, _d, _h) in enumerate(_FR):
    if _bd_has(_id):
        continue
    SECTIONS.insert(_at + 1 + _n, (_G, _id, _t, _d, _h))
    _RG['new'].append(_id)
for _kk in ['background-create-daily-invalid'] + [f[0] for f in _FR]:
    _x = SECTIONS[_bd_idx(_kk)][4]
    assert _x.count('<div') == _x.count('</div>') and _x.count('Use 1 to') >= 1 and _x.count('aria-disabled="true"') == 1, _kk
print('crew background range message: %s' % '; '.join('%s: %s' % (k, ', '.join(v)) for k, v in _RG.items() if v))
