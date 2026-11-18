"""Crew Background frames follow the app after orbyn-dev/orbyn-engineering PR #650 (feat/crew-background-v66), 2026-11-18. Executed by crew.py (exec in its namespace, after
fix_crew_pass_11f.py, before build()), so it reuses _tb_get / _tb_put. Idempotent: crew.py rebuilds the page from its sources; every edit asserts the text it replaces and how many
copies of it there are, and text that is already new is skipped. Run `python3 kit/crew.py`, or alone `python3 kit/fix_crew_background_12.py` (it then execs crew.py itself;
a second run is a no-op).

Read only comparison, `git show origin/feat/crew-background-v66:<path>` of the app:
  web/src/features/crew/autopilot/approvals/Background.tsx (State chip beside a Switch column; statusTone: Needs review and Stopped are the amber chip, every other state, Running
    included, is the dim chip with no spinner; header count; repo as a plain label; "Showing N of TOTAL background crews."; "Per-crew Autopilot is Planned." under the list;
    the Recent runs chip: Stopped amber, Needs review plain, Running dim; the No git project empty state)
  web/src/features/crew/autopilot/approvals/backgroundModel.ts (last run "Sat 7 Nov, 15:11 · 12 turns, 9 min"; run result "Finished 15:49 · 12 turns, 9 min", "Running · 6 min",
    "40 of 40 turns · 31 of 60 min"; a run row is the crew's name and its template, no commit or subject; "1 turn" singular; dependency trigger configured as
    "Dependabot or Renovate PRs", with " · <ecosystem>" when one is set; an unused trigger reads "Not set")
  web/src/features/crew/autopilot/approvals/BackgroundCreate.tsx (Name hint "1 to 80 characters", shown unless there is an error; CI workflow and Branch are placeholders)
  web/src/features/crew/autopilot/approvals/StoppedItem.tsx (Stopped · Budget, a Planned chip, one action Open)
  web/src/features/crew/settings/crew.tsx (no default-budget row for background crews: already absent from settings-crew, so nothing to change there)

Not touched: background-templates (its four route lines already match), settings-crew, needsyou-budget (that frame is the inbox ranking, "The attention budget"; it has no
background run row).
"""
import os as _os

if 'SECTIONS' not in globals():
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_B12 = {}


def _b12(item, i):
    _B12.setdefault(item, [])
    if i not in _B12[item]:
        _B12[item].append(i)


def _s12(id_, where, old, new, count=1, item=''):
    txt = _tb_get(id_, where)
    if new in txt and old not in txt:
        return
    assert txt.count(old) == count, ('fix_crew_background_12', id_, where, txt.count(old), count, old[:110])
    _tb_put(id_, where, txt.replace(old, new))
    if item:
        _b12(item, id_)


# The app's chips (autopilot.css): am is the amber chip, dim is transparent with a hairline and muted ink, plain is the soft chip. None has a dot or a spinner.
def _am(w):
    return '<span class="st warn">%s</span>' % w


def _dim(w):
    return '<span class="st planned" style="margin-left:0">%s</span>' % w


def _plain(w):
    return '<span class="st neutral">%s</span>' % w


_OLD_REV = '<span class="st warn"><i class="sd"></i>Needs review</span>'
_OLD_IDLE = '<span class="st neutral"><i class="sd"></i>Idle</span>'
_OLD_RUN = '<span class="st info"><i class="spin" aria-label="Working"></i>Running</span>'
_OLD_STOP = '<span class="st neutral"><i class="sd"></i>Stopped · Budget</span>'

_PLAN_OLD = 'Autopilot mode per crew is Planned.'
_PLAN_NEW = 'Per-crew Autopilot is Planned.'
_CHIPS = 'The state is a chip: Needs review and Stopped are amber; Idle and Running are the plain outline chip, and Running has no spinner.'

# ---------------------------------------------------------------- crew-row frames: list, three dialogs over it, the narrow panel
for _id, _n_rev, _n_idle, _n_run in (('background-list', 1, 2, 1), ('background-new', 1, 2, 1), ('background-new-label', 1, 2, 1),
                                     ('background-new-schedule', 1, 2, 1), ('background-narrow-panel', 1, 2, 1)):
    _s12(_id, 's', _OLD_REV, _am('Needs review'), _n_rev, 'state chips as the app draws them')
    _s12(_id, 's', _OLD_IDLE, _dim('Idle'), _n_idle, 'state chips as the app draws them')
    _s12(_id, 's', _OLD_RUN, _dim('Running'), _n_run, 'state chips as the app draws them')

# ---------------------------------------------------------------- background-list
_s12('background-list', 's', '<b>Background crews</b><span style="color:var(--t3);font-size:12px">orbyn-engineering</span>',
     '<b>Background crews<span style="color:var(--t3);font-weight:400"> 6</span></b><span style="color:var(--t3);font-size:12px">orbyn-engineering</span>',
     item='list: header count')
_s12('background-list', 's', '</span></div><div class="cllist"><div class="lh" style="display:grid;grid-template-columns:minmax(0,1.3fr) minmax(0,1.2fr) minmax(0,1fr) 190px 70px;gap:0 12px">',
     '</span></div><span style="color:var(--t3);font-size:12px;margin-top:-4px" role="status">Showing 4 of 6 background crews.</span><div class="cllist"><div class="lh" style="display:grid;grid-template-columns:minmax(0,1.3fr) minmax(0,1.2fr) minmax(0,1fr) 190px 70px;gap:0 12px">',
     item='list: Showing N of TOTAL')
_s12('background-list', 's', '</div></div><div class="fbx"><h6>Each run has a budget</h6>',
     '</div></div><span style="color:var(--t3);font-size:12px;margin-top:-4px">Per-crew Autopilot is Planned.</span><div class="fbx"><h6>Each run has a budget</h6>',
     item='list: Per-crew Autopilot is Planned note')
_s12('background-list', 'd', _PLAN_OLD,
     _PLAN_NEW + ' The page says so in a line under the list. The header carries the number of crews the service holds, and when the page lists fewer, a line says “Showing 4 of 6 background crews.” ' + _CHIPS)
for _id in ('background-new', 'background-new-label', 'background-new-schedule'):
    _s12(_id, 's', '<div class="lh"><b>Background crews</b><span>4</span></div>', '<div class="lh"><b>Background crews</b><span>6</span></div>', item='dialog frames: the list behind holds 6')
for _id in ('background-new', 'background-runs', 'background-narrow-panel', 'background-budget-stopped'):
    _s12(_id, 'd', _PLAN_OLD, _PLAN_NEW)

# ---------------------------------------------------------------- background-empty: the no-git-project state beside the none-yet state
_txt = _tb_get('background-empty', 's')
_NOPROJ_MARK = 'No git project'
if _NOPROJ_MARK not in _txt:
    assert _txt.count('<div class="stage">') == 1 and _txt.endswith('</div></div></div>')
    _o = _txt.index('<div class="stage">')
    _stage = _txt[_o:]
    _empty_old = '<div class="cwstate" style="margin:36px auto 0"><b>No background crews yet</b>'
    assert _stage.count(_empty_old) == 1
    _i0 = _stage.index(_empty_old)
    _noproj = ('<div class="cwstate" style="margin:36px auto 0"><b>No git project</b><p>Background crews belong to a git project, so Create and the templates are off until one is open.</p></div>')
    _stage2 = _stage[:_i0] + _noproj + _stage[_stage.index('</div></div></main>', _i0) + len('</div>'):]
    # _stage2 must hold the same chrome with only the state block changed
    assert _stage2.count('class="cwstate"') == 1 and _stage2.count('No background crews yet') == 0
    _tb_put('background-empty', 's', _txt + '<p style="margin:14px 0 8px;color:var(--t3);font-size:12px">With no git project open:</p>' + _stage2)
    _b12('empty: the no-git-project state', 'background-empty')
_s12('background-empty', 'd', 'There is no empty table.',
     'There is no empty table. With no git project open, nothing is listed: the page says “No git project” and that Create and the templates are off until one is open (the second view).')

# ---------------------------------------------------------------- background-triggers
_NUMSTY = '<span class="num" style="font-family:var(--mono);font-size:11.5px">'
_s12('background-triggers', 's', _NUMSTY + 'Label: crew-fix</span>', '<span style="color:var(--t3);font-size:12px">Not set</span>', item='triggers: Not set for an unused trigger')
_s12('background-triggers', 's', _NUMSTY + 'Dependabot or Renovate PRs</span>', _NUMSTY + 'Dependabot or Renovate PRs · npm</span>', item='triggers: ecosystem suffix')
_s12('background-triggers', 'd', 'Each says how repeats are handled,',
     'Each says how it is configured (a trigger no crew uses reads Not set; a dependency trigger names Dependabot or Renovate PRs, then the ecosystem when one is set) and how repeats are handled,')

# ---------------------------------------------------------------- background-runs
_s12('background-runs', 's', _OLD_REV, _plain('Needs review'), 2, 'runs: chips as the app draws them')
_s12('background-runs', 's', _OLD_RUN, _dim('Running'), 1, 'runs: chips as the app draws them')
_s12('background-runs', 's', _OLD_STOP, _am('Stopped · Budget'), 1, 'runs: chips as the app draws them')
_RA = '<div class="apmq" style="grid-template-columns:minmax(0,1.3fr) minmax(0,1.2fr) minmax(0,1fr) 190px">'
_txt = _tb_get('background-runs', 's')
if 'Dependency bump · zod 3.24' in _txt or 'Dependency bump · eslint 9' in _txt or 'Fix failing CI · 4d9e0b2' in _txt:
    assert _txt.count(_RA) == 4
    _rows = _txt.split(_RA)
    # _rows[0] is the head; 1 = ci, 2 = zod, 3 = eslint, 4 = ci stopped (its tail closes the list)
    _pre, _ci, _zod, _esl, _ci0 = _rows
    _ci = _ci.replace('<b>Fix failing CI · 4d9e0b2</b>', '<b>Fix failing CI</b>')
    _zod = (_zod.replace('<b>Dependency bump · zod 3.24</b>', '<b>Dependency bump</b>').replace('<span>A dependency update opened</span>', '<span>A dependency update opened · Fri 6 Nov</span>')
            .replace('<span>Finished 09:52 · 7 turns, 4 min</span>', '<span>Finished Fri 6 Nov · 7 turns, 4 min</span>'))
    _esl = _esl.replace('<b>Dependency bump · eslint 9</b>', '<b>Dependency bump</b>').replace('<span>A dependency update opened</span>', '<span>A dependency update opened · 09:30</span>')
    _ci0 = _ci0.replace('<b>Fix failing CI · e44b01d</b>', '<b>Fix failing CI</b>')
    # newest first, as the page sorts them: 15:11, 09:30 running, Fri 6 Nov 09:30, Fri 6 Nov 09:20
    # the closing tags of the list sit at the end of _ci0 and stay there; the middle rows only trade places
    _tb_put('background-runs', 's', _RA.join([_pre, _ci, _esl, _zod, _ci0]))
    for _k in ('runs: no commit or subject in a run row', 'runs: newest first, started-by with its time'):
        _b12(_k, 'background-runs')
_txt = _tb_get('background-runs', 's')
for _bad in ('4d9e0b2', 'e44b01d', 'zod 3.24', 'eslint 9', '09:52'):
    assert _bad not in _txt, _bad
_s12('background-runs', 'd', 'A run is a crew like any other, with a row here: what started it, what it spent and its state.',
     'A run is a crew like any other, with a row here: the crew’s name and its template (no commit and no subject), what started it and when, what it spent and its state, newest first. ' + _CHIPS.replace('Needs review and Stopped are amber', 'Stopped is amber and Needs review is the soft chip'))

# ---------------------------------------------------------------- background-new / -label / -schedule
_PH_CI = '<span class="inp" style="font-family:var(--mono);font-size:12px">ci.yml</span>'
_PH_BR = '<span class="inp" style="font-family:var(--mono);font-size:12px">main</span>'
_s12('background-new', 's', _PH_CI, '<span class="inp" style="font-family:var(--mono);font-size:12px;color:var(--t3)">ci.yml</span>', item='new: workflow and branch are placeholders')
_s12('background-new', 's', _PH_BR, '<span class="inp" style="font-family:var(--mono);font-size:12px;color:var(--t3)">main</span>', item='new: workflow and branch are placeholders')
_NAME_HINT = '<span style="color:var(--t3);font-size:11.5px">1 to 80 characters</span>'
for _id, _nm in (('background-new-label', 'Flaky test'), ('background-new-schedule', 'Flaky test')):
    _s12(_id, 's', '<span class="inp" style="font-family:var(--sans);font-size:12px">%s</span></div><div class="fld2"><span style="color:var(--t3)">Template</span>' % _nm,
         '<span class="inp" style="font-family:var(--sans);font-size:12px">%s</span>%s</div><div class="fld2"><span style="color:var(--t3)">Template</span>' % (_nm, _NAME_HINT),
         item='new-label and new-schedule: name hint')
_s12('background-new', 'd', 'a name (1 to 80 characters, the template’s name to start with)',
     'a name (1 to 80 characters, the template’s name to start with; the hint shows unless the name has an error), the template')
_s12('background-new', 'd', 'The label field and the hours field are drawn',
     'The workflow and branch fields are optional and show ci.yml and main as placeholders; the budget starts at 40 turns and 60 minutes, with one hint under both. The label field and the hours field are drawn')

# ---------------------------------------------------------------- background-budget-stopped
_s12('background-budget-stopped', 's', '<div class="rt"><span class="aprk rmd">Medium</span></div>',
     '<div class="rt"><span class="aprk rmd">Medium</span><span class="cwpv" title="Planned: not built in the beta">Planned</span></div>', item='budget-stopped: Planned chip')
_s12('background-budget-stopped', 'd', 'This review row for it is Planned: the beta reports the state, not this row.',
     'This review row for it is Planned: the beta reports the state, not this row. The row has one action, Open what it finished: the budget is set when the crew is created and cannot be changed, so the row offers no way to raise it.')

# ---------------------------------------------------------------- background-narrow-panel
_s12('background-narrow-panel', 'd', 'each background crew is a small card with its trigger and state.',
     'each background crew is a small card with its trigger and its state chip (Needs review amber; Idle and Running the plain outline chip).')

# ---------------------------------------------------------------- needsyou-background
_s12('needsyou-background', 's', 'The run stopped at its budget. Raise the budget, or leave it paused.',
     'The run stopped at its budget. The budget cannot be changed; turn the crew off, or create a new crew with a bigger budget.', item='needsyou-background: budget line')
_s12('needsyou-background', 'd', 'A paused run says what to do in its line, “Raise the budget, or leave it paused”: the row has no Raise button.',
     'A paused run says what to do in its line, “The budget cannot be changed; turn the crew off, or create a new crew with a bigger budget”: the budget is fixed when the crew is created, so the row has no button that changes it.')

for _k, _v in _B12.items():
    print('crew background 12: %s: %s' % (_k, ', '.join(_v)))
