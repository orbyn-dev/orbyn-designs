"""Crew reviewer backtest: the lane set and the per-engine budgets the service now serves (read-only against orbyn-dev/orbyn-engineering origin/main 47d8963a; the code decides, the frames decide the look).
Executed by crew.py (exec in its namespace, after fix_crew_background_range_message.py, before build()), so it reuses SECTIONS. Idempotent: crew.py rebuilds the page from its sources, every replacement asserts
the text it replaces and how often it occurs, a frame already in SECTIONS is not added twice, and a second run changes nothing. Alone: `python3 kit/fix_crew_backtest_lanes.py` (it then execs crew.py's namespace itself).

Code read:
  #1041 (crates/orbyn-core/src/crew/backtest/api.rs `crew_backtest_start_view`, crates/orbyn-contracts/src/crew_backtest.rs, docs/crew.md "As built (#760 ...)"): GET /api/crew/backtest/start-view?project=
    serves `{project, run: null | {id, state, lanes: [{lane, engine, model, kind: review|check|null}], budgets: [{engine, tokens}]}}`: the project's most recent run, nothing defaulted. A project that never ran a backtest gets
    run null; a lane recorded before the kind column has kind null (unknown, never a review); budgets are one entry per engine, never summed, and a budget the run does not hold reads unset. GET .../{id}/report serves the lane kind too.
  0522908d3 (#1103): the web fixtures and web/src/features/crew/backtest/live/support.tsx supply `kind`; web/src/features/crew/backtest/live/*: LivePage.tsx, LiveEstimate.tsx, LiveReport.tsx, api.ts, model.ts, useBacktest.ts.
What the code does NOT have (so these stay Planned or are not drawn): the web reads estimate and report only, no screen calls start-view (LivePage still prints "Not shown" and its Planned pills); nothing stores a lane set or a budget before a first
  run, and no route sets or edits a budget; budgets are per engine, not per lane, so there is no per-lane budget to edit and no refusal to draw; the report does not serve how many pull requests a lane replayed; the live lane runner is NOT approved
  and a start is refused, so no frame starts or stops a live run; Run again on a report is composed from start-view in the docs but is not wired in the web.

Changes in place (the Which lanes, Run budget and Last backtest rows and the description of entry-crew-backtest-page, -not-measured, -no-history, -running, -last-finished, -last-stopped, -narrow-window; -loading and -error keep their pictures, the description
follows) and adds 7 frames after entry-crew-backtest-page-narrow-window (group 30): backtest-lanes-reading, backtest-lanes-error, backtest-lanes-kind-not-recorded, backtest-lanes-budget-not-set, backtest-lanes-last-failed,
backtest-lanes-narrow-window, backtest-lanes-data-map.
"""
import os as _os
import re as _re

if 'SECTIONS' not in globals():
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_BL = {'new': [], 'changed': []}
_BL_PAGE = 'entry-crew-backtest-page'
_BL_END = '</div></div></main></div></div></div>'


def _bl_idx(id_):
    for _k, _s in enumerate(SECTIONS):
        if _s[1] == id_:
            return _k
    raise AssertionError(('fix_crew_backtest_lanes: no section', id_))


def _bl_sub(s, old, new, count=1):
    assert s.count(old) == count, ('fix_crew_backtest_lanes: replace', s.count(old), count, old[:100])
    return s.replace(old, new)


def _bl_set(id_, html=None, desc=None):
    k = _bl_idx(id_)
    g, i, t, d, s = SECTIONS[k]
    SECTIONS[k] = (g, i, t, d if desc is None else desc, s if html is None else html)
    _BL['changed'].append(id_)


# ------------------------------------------------------------------------------------------------ pieces
def _bl_pill(why):
    return '<span class="cwpv" style="height:16px;margin-left:6px;vertical-align:middle;white-space:nowrap" title="%s">Planned</span>' % why


_P_FIRST = _bl_pill('Planned: choosing lanes before a first backtest. The service stores a lane set only with a run, and no settings write for lanes is designed yet')
_P_FIRST_B = _bl_pill('Planned: setting a budget before a first backtest. The service stores budgets only with a run, and no route sets or edits one yet')
_GHOST_BTN = '<span class="ghost" style="height:26px;font-size:12px;padding:0 10px">%s</span>'
_DIS = 'height:26px;font-size:12px;padding:0 10px;opacity:.6'
_RO = '<span class="sv ro">%s</span>'
_RED_ICON = '<svg class="ic sm" aria-hidden="true"><use href="#i-alert"/></svg>'

# the sample run is the one the app's own fixtures and the report frame hold: three review lanes, a budget per engine
_LANES = [('correctness', 'claude', 'sonnet-5-5', 'Review'), ('correctness', 'codex', 'gpt-5-5', 'Review'), ('security', 'opencode', 'deepseek-v4', 'Review')]
_BUDGETS = [('claude', '1.5M tokens'), ('codex', '1M tokens'), ('opencode', '500k tokens')]
_KIND_NONE = '<b style="font-weight:400;color:var(--t3)">Kind not recorded</b>'

_LANES_SMALL = ('The lanes the last backtest ran, as it recorded them: lane, engine, model and kind. They are read here, not set: no route sets them yet. '
                'The engine and the model show by their ids, because no display name is served.')
_BUDGET_SMALL = ('The token budget each engine had in the last backtest, in its own unit and never added up. It is read here, not set: no route sets or edits a budget yet. '
                 'An engine with no recorded budget reads Not set, never a number.')


def _bl_list(items, style='width:320px;max-width:100%'):
    ln = 'display:flex;gap:10px;justify-content:space-between;min-width:0'
    i = 'font-style:normal;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;min-width:0'
    b = 'white-space:nowrap;flex:none'
    rows = ''.join('<span style="%s"><i style="%s">%s</i>%s</span>' % (ln, i, a, v.replace('<b>', '<b style="%s;font-weight:500;color:var(--t1)">' % b, 1).replace('<b style="font-weight:400;color:var(--t3)">', '<b style="%s;font-weight:400;color:var(--t3)">' % b, 1)) for a, v in items)
    return '<div class="bl-list" style="display:flex;flex-direction:column;gap:3px;font-size:12px;color:var(--t2);%s">%s</div>' % (style, rows)


def _bl_lane_list(kinds=None, none_kind_at=()):
    out = []
    for n, (lane, eng, model, kind) in enumerate(_LANES):
        out.append(('%s · %s · %s' % (lane, eng, model), _KIND_NONE if n in none_kind_at else '<b>%s</b>' % kind))
    return _bl_list(out)


def _bl_budget_list(unset=()):
    return _bl_list([(e, ('<b style="font-weight:400;color:var(--t3)">Not set</b>' if e in unset else '<b>%s</b>' % v)) for e, v in _BUDGETS])


_ROW = r'(<div class="setrow"[^>]*>)<div><b>%s.*?</small></div>(?:<span[^>]*>[^<]*</span>|<div class="bl-list".*?</div></div>|<div role="status".*?</div>|<div style="display:flex;flex-direction:column;gap:6px;grid-column:1/-1">.*?</small></div>)</div>'


def _bl_row_swap(html, title, make):
    """Replace the whole row named `title` (once) with make(opening_tag) and return the page."""
    rx = _re.compile(_ROW % _re.escape(title), _re.S)
    ms = list(rx.finditer(html))
    assert len(ms) == 1, ('fix_crew_backtest_lanes: row', title, len(ms))
    m = ms[0]
    assert m.group(0).count('<div class="setrow"') == 1, ('row runs into the next one', title)
    return html[:m.start()] + make(m.group(1)) + html[m.end():]


def _bl_row(open_tag, title, small, value, pill=''):
    if 'minmax(0,1fr)' in open_tag:     # the narrow window: one column, so the lists and bars take the row
        value = value.replace('width:320px;max-width:100%', 'width:100%')
    return '%s<div><b>%s%s</b><small>%s</small></div>%s</div>' % (open_tag, title, pill, small, value)


def _bl_rows(html, state):
    """The three rows the lane read changes, for one state of the page."""
    if state == 'none':          # start-view says run: null: nothing was ever run, so nothing is stored
        html = _bl_row_swap(html, 'Which lanes', lambda o: _bl_row(o, 'Which lanes',
                            'No backtest has run in this project, so no lane is stored, and the service doesn’t guess a set. Choosing lanes before a first backtest is not built.', _RO % 'Not set', _P_FIRST))
        html = _bl_row_swap(html, 'Run budget', lambda o: _bl_row(o, 'Run budget',
                            'No backtest has run in this project, so no budget is stored. Each engine will have its own, in its own unit and never added up. Setting one before a first backtest is not built.', _RO % 'Not set', _P_FIRST_B))
        html = _bl_row_swap(html, 'Last backtest', lambda o: _bl_row(o, 'Last backtest', 'No backtest has run in this project yet.', _RO % 'None yet'))
        return html
    if state in ('finished', 'stopped', 'running', 'failed', 'kind-none', 'budget-none'):
        html = _bl_row_swap(html, 'Which lanes', lambda o: _bl_row(o, 'Which lanes', _LANES_SMALL + (' A lane recorded before kinds were kept reads Kind not recorded, never Review.' if state == 'kind-none' else ''),
                                                                   _bl_lane_list(none_kind_at=(2,) if state == 'kind-none' else ())))
        html = _bl_row_swap(html, 'Run budget', lambda o: _bl_row(o, 'Run budget', _BUDGET_SMALL, _bl_budget_list(unset=('opencode',) if state == 'budget-none' else ())))
        last = {
            'finished': ('Sat 7 Nov · finished · 2 of 3 lanes scored against 9 confirmed escapes. It used 1.28M tokens of claude, 896k tokens of codex and 396k tokens of opencode.', 'Open the report'),
            'kind-none': ('Sat 7 Nov · finished · 2 of 3 lanes scored against 9 confirmed escapes. It used 1.28M tokens of claude, 896k tokens of codex and 396k tokens of opencode.', 'Open the report'),
            'budget-none': ('Sat 7 Nov · finished · 2 of 3 lanes scored against 9 confirmed escapes. It used 1.28M tokens of claude, 896k tokens of codex and 396k tokens of opencode.', 'Open the report'),
            'stopped': ('Sat 7 Nov · stopped, a partial result: the token budget was spent for claude. It used 1.5M tokens of claude.', 'Open the partial report'),
            'running': ('Sat 7 Nov · running. The counts are progress, and a result shows when it has finished.', 'Open the report'),
            'failed': ('Sat 7 Nov · failed: the service stopped while it was running (interrupted). It used 1.28M tokens of claude before it stopped.', 'Open the report'),
        }[state]
        html = _bl_row_swap(html, 'Last backtest', lambda o: _bl_row(o, 'Last backtest', last[0] + ' The date, state and tokens come from the run’s report.', _GHOST_BTN % last[1]))
        return html
    raise AssertionError(state)


def _bl_bar(w):
    return '<span aria-hidden="true" style="display:block;height:14px;width:%s;border-radius:6px;background:var(--sel)"></span>' % w


def _bl_reading(html):
    skel = lambda w1, w2: '<div role="status" aria-label="Reading the lanes and budgets" style="display:flex;flex-direction:column;gap:8px;padding:4px 0;width:320px;max-width:100%%">%s%s</div>' % (_bl_bar(w1), _bl_bar(w2))
    html = _bl_row_swap(html, 'Which lanes', lambda o: _bl_row(o, 'Which lanes', 'Reading the lanes of the last backtest.', skel('70%', '52%')))
    html = _bl_row_swap(html, 'Run budget', lambda o: _bl_row(o, 'Run budget', 'Reading the budget of each engine.', skel('46%', '60%')))
    html = _bl_row_swap(html, 'Last backtest', lambda o: _bl_row(o, 'Last backtest', 'Reading the last backtest.', skel('64%', '38%')))
    return html


def _bl_error(html):
    banner = ('<div class="cwbn red" style="margin:0">%s<span>Can’t read the lanes and budgets. The last backtest’s lanes and budgets can’t be read, so none is shown and the last backtest can’t be named. '
              'Nothing was changed and no backtest was started.</span><span class="acts"><span class="ghost">Copy the error</span><span class="btn">Try again</span></span></div>'
              '<small style="color:var(--t3)">unreadable: the backtest start input can’t be read on this device</small>') % _RED_ICON
    html = _bl_row_swap(html, 'Which lanes', lambda o: '%s<div style="display:flex;flex-direction:column;gap:6px;grid-column:1/-1">%s</div></div>' % (o, banner))
    html = _bl_row_swap(html, 'Run budget', lambda o: '')
    html = _bl_row_swap(html, 'Last backtest', lambda o: '')
    return html


def _bl_height(html, h):
    html, n = _re.subn(r'(<div class="app uni has-side collapsed" style="(?:width:640px;)?height:)\d+px', lambda m: '%s%dpx' % (m.group(1), h), html)
    assert n == 1, ('height', n)
    return html


def _bl_get(id_):
    return SECTIONS[_bl_idx(id_)][4]


_BASE = _bl_get(_BL_PAGE)           # the page before this script: the idle frame, used as the pattern for every new one
_BASE_ND = _bl_get('entry-crew-backtest-page-narrow-window')
assert _BASE.endswith(_BL_END) and _BASE_ND.endswith(_BL_END)
_PLAN = ('Built, read against orbyn-engineering origin/main: the estimate and the report reads, and since #1041 GET /api/crew/backtest/start-view?project=, which serves the project’s most recent run: its id and state, each lane’s lane, engine, model and kind '
         '(review, check, or null for a lane recorded before kinds were kept) and one token budget per engine, never summed; with no run it serves run: null and nothing is defaulted. The report serves each lane’s kind too (the web fix #1103). '
         'Not built, and what Engineering builds from this frame: the page reading start-view (the web page reads the estimate only today and still prints Not shown for these rows). Still Planned, with a pill: choosing lanes or a budget before a first backtest '
         '(nothing stores them before a run, and no route sets or edits a budget; a budget is per engine, not per lane, so there is no per-lane budget to edit and no refusal to draw). '
         'The live runner is not approved: the service refuses a start, no screen sends one, and the page says so in plain words; nothing here starts, stops or changes a backtest. '
         'Sample: the project, dates, lanes, engines, models, budgets and tokens are examples. ')
_OLD_PLAN_START = 'Built: the two reads the page uses,'


def _bl_desc(id_):
    d = SECTIONS[_bl_idx(id_)][3]
    k = d.index(_OLD_PLAN_START)
    return d[:k] + _PLAN


# ------------------------------------------------------------------------------------------------ the seven frames drawn today, in place
_STATES = {
    'entry-crew-backtest-page': 'none',
    'entry-crew-backtest-page-not-measured': 'none',
    'entry-crew-backtest-page-no-history': 'none',
    'entry-crew-backtest-page-running': 'running',
    'entry-crew-backtest-page-last-finished': 'finished',
    'entry-crew-backtest-page-last-stopped': 'stopped',
    'entry-crew-backtest-page-narrow-window': 'none',
}
_HEIGHT = {'entry-crew-backtest-page': 1030, 'entry-crew-backtest-page-not-measured': 1030, 'entry-crew-backtest-page-no-history': 1030, 'entry-crew-backtest-page-running': 1120,
           'entry-crew-backtest-page-last-finished': 1100, 'entry-crew-backtest-page-last-stopped': 1100, 'entry-crew-backtest-page-narrow-window': 1250}
_HEAD = {
    'entry-crew-backtest-page': ('The page the Reviewer backtest row opens. It says plainly at the top that the live runner is not approved and a backtest can’t start. Below, the rows: what a backtest replays (fixed text), which pull requests it may replay '
                                 '(from the estimate: 64 merged pull requests 30 days old or more, in the last 180 days) and whether outcomes are measured (from the escape log). This project never ran a backtest, so start-view answers run: null: '
                                 'Which lanes and Run budget read Not set, each with a Planned pill (nothing stores a lane set or a budget before a first run, and no route sets one), and Last backtest reads None yet. '
                                 'Open the estimate opens backtest-estimate, which reads and starts nothing. The two limits of what a backtest tells you are the box at the foot. '),
    'entry-crew-backtest-page-not-measured': ('When the project’s escape log can’t say, the Outcomes row reads Not measured and says the report will show finding counts only, never a zero. The project never ran a backtest, so Which lanes and Run budget read Not set. '
                                              'The rest of the page is unchanged. '),
    'entry-crew-backtest-page-no-history': ('When no merged pull request is 30 days old or more yet, the row says none yet and says why, and Open the estimate is drawn disabled with its reason (“No merged pull request is old enough to replay yet”), '
                                            'as the estimate’s own button is. The project never ran a backtest, so Which lanes and Run budget read Not set. '),
    'entry-crew-backtest-page-running': ('When the estimate says a run is in progress, a banner under the intro says so, that only one runs at a time and that it finishes by itself or a person stops it on its report, and Open the running backtest opens that run’s report '
                                         '(backtest-report, with the run’s id; a person stops it there). The not-approved line is not drawn here: a run exists, so a runner does. Which lanes and Run budget list the running backtest’s lanes and budgets as start-view serves them, '
                                         'and Last backtest names it as running. This state can’t occur until a runner is approved; it is drawn because the report already exists and needs its entry. '),
    'entry-crew-backtest-page-last-finished': ('The page for a project whose last backtest finished. Which lanes lists each lane of that run (lane · engine · model, then Review or Check) and Run budget one line per engine in its own unit, never added up, both read from start-view and read-only; '
                                               'no Planned pill is left on them. Last backtest names the run: its date, that it finished, how many lanes scored against how many confirmed escapes, and the tokens each engine used, from the run’s report (the report does not serve how many pull requests a lane replayed, '
                                               'so the row does not say). Open the report opens backtest-report. '),
    'entry-crew-backtest-page-last-stopped': ('The page for a project whose last backtest was stopped. Which lanes and Run budget read as in the finished page. Last backtest says it stopped, a partial result, and why, in the service’s words (“the token budget was spent for claude”), '
                                              'and Open the partial report opens backtest-stopped. '),
    'entry-crew-backtest-page-narrow-window': ('Below 640 px the settings list is behind the sidebar toggle and each row is one column: the title with its Planned pill, the sentence, then the value or button under it. The project chip sits under the title. '
                                               'This project never ran a backtest, so the lane and budget rows read Not set; the same page with lanes is backtest-lanes-narrow-window. '),
}
for _id, _state in _STATES.items():
    _html = _bl_height(_bl_rows(_bl_get(_id), _state), _HEIGHT[_id])
    _bl_set(_id, _html, _HEAD[_id] + _PLAN)
for _id in ('entry-crew-backtest-page-loading', 'entry-crew-backtest-page-error'):
    _bl_set(_id, None, _bl_desc(_id))

# titles that carried (Planned) for the Last backtest rows
for _k, (_g, _i, _t, _d, _s) in enumerate(list(SECTIONS)):
    if _i in ('entry-crew-backtest-page-last-finished', 'entry-crew-backtest-page-last-stopped'):
        SECTIONS[_k] = (_g, _i, _t.replace(' (Planned)', ''), _d, _s)

# ------------------------------------------------------------------------------------------------ new frames
_NEW_AFTER = 'entry-crew-backtest-page-narrow-window'
_GROUP = SECTIONS[_bl_idx(_NEW_AFTER)][0]
_pos = [_bl_idx(_NEW_AFTER) + 1]


def _bl_add(id_, title, desc, html):
    if any(_s[1] == id_ for _s in SECTIONS):
        return
    assert html.count('<div') == html.count('</div>'), ('unbalanced div', id_)
    SECTIONS.insert(_pos[0], (_GROUP, id_, title, desc, html))
    _pos[0] += 1
    _BL['new'].append(id_)


_bl_add('backtest-lanes-reading', 'Settings › Crew › Reviewer backtest: reading the lanes and budgets',
        'The estimate is read apart from the start input, so the page draws what the estimate says at once (what it replays, which pull requests, outcomes, the not-approved line, Open the estimate) and the three rows that wait for start-view show quiet bars. '
        'The bars are drawn only if the wait lasts longer than 400 ms; “Reading the lanes and budgets” is read out at once. Nothing is sent but the read. ' + _PLAN,
        _bl_height(_bl_reading(_bl_get(_BL_PAGE)), 1000))
_bl_add('backtest-lanes-error', 'Settings › Crew › Reviewer backtest: can’t read the lanes and budgets',
        'If start-view can’t be read, the three rows give way to one red notice: the lanes and budgets can’t be read, so none is shown and the last backtest can’t be named, with what did not happen (nothing was changed and no backtest was started). '
        'It fails closed: no lane, budget or date is drawn from an earlier answer. The rest of the page, which comes from the estimate, stays. Red is only for the failure; Copy the error and Try again are its two actions, and Try again sends only the read. ' + _PLAN,
        _bl_height(_bl_error(_bl_get(_BL_PAGE)), 940))
_bl_add('backtest-lanes-kind-not-recorded', 'Settings › Crew › Reviewer backtest: a lane with no recorded kind',
        'A run recorded before a lane kept its kind serves kind: null for that lane. The row says Kind not recorded for it, in the quiet ink, and never reads it as a Review; the lane’s engine and model are still shown. Last backtest opens the run’s report as usual. ' + _PLAN,
        _bl_height(_bl_rows(_bl_get(_BL_PAGE), 'kind-none'), 1130))
_bl_add('backtest-lanes-budget-not-set', 'Settings › Crew › Reviewer backtest: an engine with no recorded budget',
        'A budget the run does not hold reads unset: opencode ran as a lane but has no budget entry, so its line says Not set, never 0 and never a share of the others. Budgets stay one line per engine, each in its own unit, with no total. ' + _PLAN,
        _bl_height(_bl_rows(_bl_get(_BL_PAGE), 'budget-none'), 1100))
_bl_add('backtest-lanes-last-failed', 'Settings › Crew › Reviewer backtest: the last backtest failed',
        'start-view names the most recent run in any state. When it failed, Last backtest says so in the service’s own reason (“interrupted”: the service stopped while it was running) and the tokens it used before it stopped; Open the report opens the failed report, which says what it recorded before it stopped. '
        'The page does not offer to start again: the live runner is not approved. ' + _PLAN,
        _bl_height(_bl_rows(_bl_get(_BL_PAGE), 'failed'), 1110))
_bl_add('backtest-lanes-narrow-window', 'Settings › Crew › Reviewer backtest with lanes in a narrow window (640 px)',
        'At 640 px each row is one column. The lane list and the budget list keep one line per lane and per engine; a long lane name shortens with an ellipsis and the kind stays at the right edge. Nothing scrolls sideways. ' + _PLAN,
        _bl_height(_bl_rows(_bl_get('entry-crew-backtest-page-narrow-window'), 'finished'), 1330))

# the data map: what each field of the read becomes on the page (a drawing of the contract, not a screen of the app)
_DM_PRE = _bl_get(_BL_PAGE)
_DM_PRE = _DM_PRE[:_DM_PRE.index('<div class="cwsheet"')]
_DM_PRE = _bl_height(_DM_PRE, 760)


def _dm_row(name, small, value):
    return '<div class="setrow"><div><b>%s</b><small>%s</small></div>%s</div>' % (name, small, _RO % value)


_DM_ROWS = ''.join([
    _dm_row('run', 'The project’s most recent backtest, in any state. null when the project never ran one: Which lanes and Run budget read Not set, Last backtest reads None yet, and nothing is stored or guessed.', 'run: null'),
    _dm_row('run.lanes[]', 'One line per lane: lane · engine · model, then the kind. The engine and the model show as the ids the service has; no display name is served.', 'lane engine model kind'),
    _dm_row('lane.kind', 'review or check, drawn as Review or Check. null (a lane recorded before kinds were kept) is drawn as Kind not recorded and is never read as a review.', 'review | check | null'),
    _dm_row('run.budgets[]', 'One line per engine, in that engine’s own unit and never added up. An engine with a lane and no entry reads Not set, never 0 and never a total.', 'engine tokens'),
    _dm_row('run.id, run.state', 'The id opens the run’s report; the state sets the Last backtest row: Estimated, Running, Partial (a stopped run), Finished or Failed. The date, the tokens and the scored lanes come from the report.', 'id state'),
    _dm_row('Not served', 'A lane set or a budget before a first run, a way to set or edit a budget (a budget is per engine, not per lane), how many pull requests a lane replayed, and any start or stop of a live run: the live runner is not approved. These stay Planned or are not drawn.', 'Planned'),
])
_DM = (_DM_PRE + '<div class="cwsheet" style="max-width:760px;margin-top:44px"><h3 style="margin:0;font-size:16px;font-weight:500;color:var(--t1)">Reviewer backtest: what start-view serves and how the page draws it</h3>'
       '<p style="margin:0;color:var(--t3);font-size:12.5px;line-height:1.5">GET /api/crew/backtest/start-view?project= answers with the project and its latest run. Each field below becomes one thing on the page, and nothing is defaulted.</p>'
       '<div class="cwdlgx">' + _DM_ROWS + '</div></div></div></main></div></div></div>')
_bl_add('backtest-lanes-data-map', 'Reviewer backtest: what the lane read serves and how the page draws it',
        'Not a screen: the contract of start-view, field by field, and what each becomes on the Reviewer backtest page. Drawn so Engineering and the designs agree on the shapes (run, lanes, kind, budgets, id and state) and on the three states the code has no value for: '
        'no run, a lane with no kind and an engine with no budget. ' + _PLAN, _DM)

print('crew backtest lanes: new %d: %s ; changed %d: %s' % (len(_BL['new']), ', '.join(_BL['new']), len(_BL['changed']), ', '.join(_BL['changed'])))
