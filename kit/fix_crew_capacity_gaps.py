"""Crew capacity and coverage frames follow the live screens (orbyn-engineering #689, merge ac913ded). Executed by crew.py (exec in its namespace, after
fix_crew_worker_provider.py, before build()), so it reuses _tb_get / _tb_put / _tb_sub and SECTIONS. Idempotent: crew.py rebuilds the page from its sources; a frame
that is already in SECTIONS is not added again, every replacement asserts the text it replaces, and a second run changes nothing. Run `python3 kit/crew.py`, or
alone `python3 kit/fix_crew_capacity_gaps.py` (it then execs crew.py's namespace itself).

Read-only comparison with the app, orbyn-dev/orbyn-engineering origin/main (code decides; what the code lacks carries the Planned pill):
  web/src/features/crew/capacity/live/LiveCapacity.tsx (the screen reads the project list itself; Loading "Reading projects", ErrorState "Can’t read the projects",
    Empty "No project to show"; the first project listed is shown, no picker),
  live/LiveSettings.tsx (h3 "Crew › Review capacity" + Preview; paused banner on the settings sheet; "No limit is set." banner; pause row "Needs a limit" before a limit is saved,
    "Pause new Low-priority starts" when on, "Off" when off; sampling row "Review every batch · default" only before a limit is saved, "Review every batch" after, "Review a sample";
    Loading "Reading review capacity", ErrorState "Can’t read review capacity", Empty "No sampling plan to show"; no editor and no button that writes),
  live/LiveCoverage.tsx (header, "This device only", the project chip without a dropdown, one segment; Loading "Reading review coverage"; the gaps banner "N of M merges
    aren’t in the map." when not_measured_merges > 0, with no list and no button; the error banner with Copy the error / Try again, the raw error line and ONE "—" tile;
    the empty state in two wordings; the engine label "<engine> · <model>" as the service gives them, "<engine> · model not measured" when it has none),
  live/model.ts, live/api.ts (saveSettings sends {project, limit, sampling "off" | "one_in_four", pause_enabled}; no screen calls it), product/ui/states.tsx and
  styles/base.css (Loading skeleton bars after 400 ms, ErrorState, Empty).
The backtest screens are not touched (not wired). capacity-over (the Review queue page) is not redrawn: the Review queue is not in the beta.

New frames (16), listed in _CG_NEW. Changed frames (7): capacity-settings, capacity-settings-unset, capacity-coverage, capacity-coverage-gaps, capacity-coverage-empty,
capacity-coverage-error, capacity-coverage-low.
"""
import os as _os
import re as _re

if 'SECTIONS' not in globals():
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_CG = {'new': [], 'changed': []}
_CG_NEW = ('capacity-settings-saved-off', 'capacity-settings-editor', 'capacity-settings-editor-narrow', 'capacity-settings-editor-error',
           'capacity-settings-paused-banner', 'capacity-settings-loading', 'capacity-settings-error', 'capacity-settings-no-plan',
           'capacity-coverage-picker', 'capacity-coverage-picker-narrow', 'capacity-coverage-gaps-narrow', 'capacity-coverage-loading',
           'capacity-coverage-not-begun', 'capacity-projects-loading', 'capacity-projects-error', 'capacity-coverage-no-project')
_CG_CHANGED = ('capacity-settings', 'capacity-settings-unset', 'capacity-coverage', 'capacity-coverage-gaps', 'capacity-coverage-empty',
               'capacity-coverage-error', 'capacity-coverage-low')


def _cg_idx(id_):
    for _k, _s in enumerate(SECTIONS):
        if _s[1] == id_:
            return _k
    raise AssertionError(('fix_crew_capacity_gaps: no section', id_))


def _cg_has(id_):
    return any(_s[1] == id_ for _s in SECTIONS)


def _ic(n):
    return '<svg class="ic sm" aria-hidden="true"><use href="#i-%s"/></svg>' % n


def _pl(why='Planned: the app does not build this'):
    return '<span class="cwpv" style="height:16px;margin-left:6px" title="%s">Planned</span>' % why


_PL_EDIT = 'Planned: the app draws no editor for the limit, the sampling or the pause switch; nothing here is sent'
_PL_PICK = 'Planned: the app shows the first project and has no project picker'
_PL_LISTS = 'Planned: the app draws the banner only, no list of the merges that are not measured'
_PL_CHROME = 'Planned: the app draws the page alone, with no page head, tabs or breadcrumb'

_BASE_TAIL = ' Sample: project, areas, engines, merges, lines, dates and counts are examples.'
_OLD_TAIL_START = ' Sample: engines, areas, merges, lines, dates and counts are examples.'
_BUILT = ('Built: orbyn-engineering #689 reads the capacity and coverage routes and draws this page read only on a Preview build (hash #/preview/crew/capacity-live-settings and '
          '#/preview/crew/capacity-live-coverage, only while Crew Preview is on); nothing on it sends a write.')
_CUTOFF = (' Open product question: below how many merges or lines should the page call a map thin? The app has no cutoff: it always draws the exact counts and shows the Not measured '
           'banner whenever any merge is not measured. This frame draws no cutoff and no number, and none should be invented before the question is answered.')


def _cg_retell(id_, new_desc, title=None):
    """Replace a changed frame's description (its boilerplate tail included) and drop the page-level Planned from its title."""
    _k = _cg_idx(id_)
    _g, _i, _t, _d, _s = SECTIONS[_k]
    if _OLD_TAIL_START not in _d:
        return                                   # already retold in this process
    assert 'Planned: review capacity is not built in v1' in _d, id_
    if title is None:
        assert _t.endswith(' (Planned)'), (id_, _t)
        _t = _t[:-len(' (Planned)')]
    else:
        _t = title
    SECTIONS[_k] = (_g, _i, _t, new_desc, _s)


def _cg_set_s(id_, s):
    _k = _cg_idx(id_)
    _g, _i, _t, _d, _s = SECTIONS[_k]
    SECTIONS[_k] = (_g, _i, _t, _d, s)


def _cg_sub(s, old, new, n=1):
    assert s.count(old) == n, ('fix_crew_capacity_gaps', n, s.count(old), old[:120])
    return s.replace(old, new)


# ======================================================================= copy as the app has it (LiveSettings.tsx)
_INTRO = ('Agents can merge faster than a person can read. Say how many changes you can review, and Crew slows the work it starts on its own before the queue gets ahead of you. '
          'It never stops a merge, and nothing here changes what you can review.')
_LIMIT_SAVED = 'Crew counts the High and Medium changes that merged and are waiting for you. Low-risk changes are batched, have no deadline and don’t count.'
_PAUSE_SMALL = ('Crew doesn’t begin new Low-priority tasks it started itself. Tasks you start, High-priority work and everything already running carry on. '
                'Paused starts begin by themselves when the queue is back at the limit or under it.')
_LOW_SMALL = 'Review every low-risk batch (the default), or review a sample. A sample is sized to the batch. The changes not sampled are listed in the digest.'
_COV_SMALL = 'When Crew merges it records which lines an agent wrote as a git note on the merge commit. The map counts the lines no person has reviewed.'
_PLAN_ROWS = (('1 to 4', 1, '0 to 3'), ('5 to 8', 2, '3 to 6'), ('9 to 12', 3, '6 to 9'), ('13 to 16', 4, '9 to 12'))
_DOES = ('<div class="fbx"><h6>What the limit does and doesn’t do</h6><div class="fkv"><span>Does</span><b>Pauses new Low-priority starts while the queue is over the limit, and says so on the Crew page</b>'
         '<span>Doesn’t</span><b>Stop running work, stop a merge, or pause a task you started or any High-priority task</b></div></div>')
_WORKERS = ('<p class="t11n" style="margin:2px 0 0;display:flex;gap:6px;align-items:flex-start;color:var(--t3);font-size:12px;line-height:1.45">' + _ic('info') +
            '<span>Workers run as you, with your machine’s permissions.</span></p>')
_SAMPLE_ROW = '<div class="t13row"><span class="t13mk">Sample data</span></div>'


def _plan_box():
    _c = ''.join('<div>%s</div><div>%d</div><div>%s</div>' % r for r in _PLAN_ROWS)
    return ('<div class="fbx"><h6>The sampling plan</h6><p>One in four, rounded up, of the low-risk merges in a batch. Which ones is decided after they merge and is not given to the worker.</p>'
            '<div class="t15plan"><div class="h">Changes in the batch</div><div class="h">Sampled for review</div><div class="h">Not sampled</div>' + _c + '</div></div>')


# ======================================================================= the settings shell
_SET0 = _tb_get('capacity-settings', 's')
_SET_CUT = _SET0.index('<div class="cwsheet"')
_SET_PRE = _SET0[:_SET_CUT]
_SET_SUF = '</div></div></main></div></div></div>'
assert _SET0.endswith(_SET_SUF) and _SET_PRE.count('height:985px') == 1


def _row(title, small, val, narrow=False, pill=''):
    _g = ' style="grid-template-columns:minmax(0,1fr)"' if narrow else ''
    return '<div class="setrow"%s><div><b>%s%s</b><small>%s</small></div>%s</div>' % (_g, title, pill, small, val)


def _sv(txt, ro=False, narrow=False):
    return '<span class="sv%s"%s>%s</span>' % (' ro' if ro else '', ' style="justify-self:start"' if narrow else '', txt)


def _with_btn(val_html, label, kind='ghost', narrow=False, why=_PL_EDIT):
    return ('<span style="display:flex;gap:14px;align-items:center;flex-wrap:wrap%s">%s<span style="display:inline-flex;gap:6px;align-items:center"><span class="cwpv" style="height:16px" title="%s">Planned</span>'
            '<span class="%s" style="height:26px;font-size:12px;padding:0 10px">%s</span></span></span>' % (';justify-self:start' if narrow else '', val_html, why, kind, label))


def _banner(inner, red=False, acts=''):
    return '<div class="cwbn%s" style="margin:0" role="%s">%s<span>%s</span>%s</div>' % (' red' if red else '', 'alert' if red else 'status', _ic('alert' if red else 'info'), inner, acts)


def _sheet(parts, h, narrow=False, planned_h3=''):
    _x = _SET_PRE.replace('height:985px', 'height:%dpx' % h)
    _h3 = ('<h3 style="margin:0;font-size:16px;font-weight:500;color:var(--t1)">Crew › Review capacity<span class="cwpv">Preview</span>%s</h3>' % planned_h3)
    _intro = '<p style="margin:0;color:var(--t3);font-size:12.5px;line-height:1.5">%s</p>' % _INTRO
    _x += ('<div class="cwsheet" style="max-width:760px;margin-top:44px">' if not narrow else '<div class="cwsheet" style="margin-top:44px;padding:14px">') + _h3 + _intro + ''.join(parts) + _SET_SUF
    if narrow:
        _x = _x.replace('height:%dpx' % h, 'width:640px;height:%dpx' % h, 1)
        _a = _x.index('<div class="split"><div class="l">')
        _b = _x.index('<div class="cwsheet"')
        _x = _x[:_a] + '<div class="split" style="grid-template-columns:minmax(0,1fr)">' + _x[_b:]
        assert 'width:640px' in _x and 'class="l"' not in _x
    return _x


def _skel(rows):
    _w = ('62%', '88%', '74%', '40%')
    return ('<div role="status" aria-label="%s" style="display:flex;flex-direction:column;gap:8px;padding:4px 0">%s</div>'
           % ('{label}', ''.join('<span aria-hidden="true" style="display:block;height:14px;width:%s;border-radius:6px;background:var(--raise)"></span>' % _w[i % 4] for i in range(rows))))


def _loading(label, rows):
    return _skel(rows).replace('{label}', label)


def _error_state(title, detail, retry='Retry'):
    return ('<div role="alert" style="display:flex;align-items:flex-start;gap:10px;padding:12px 14px;border-radius:12px;background:var(--red-bg);color:var(--t1);font-size:12.5px;line-height:1.45">'
            '<span style="flex:none;margin-top:1px;color:var(--red)">' + _ic('alert') + '</span><span style="display:flex;flex-direction:column;flex:1;min-width:0"><b style="font-weight:500">%s</b>'
            '<span style="color:var(--t2)">%s</span></span><span class="ghost" style="height:26px;font-size:12px;padding:0 10px;flex:none">%s</span></div>' % (title, detail, retry))


def _empty(title):
    return '<div style="padding:12px 0;color:var(--t3);font-size:12.5px">%s</div>' % title


_NETDETAIL = 'Check that the Orbyn service is running.'


def _stepper(n, narrow=False):
    return ('<span class="stepper" role="spinbutton" aria-label="How many changes you can review" aria-valuenow="%d"%s><span class="ghost" style="width:28px;height:28px;padding:0;justify-content:center">%s</span>'
            '<span class="sv" style="min-width:36px;text-align:center">%d</span><span class="ghost" style="width:28px;height:28px;padding:0;justify-content:center">%s</span>'
            '<span style="color:var(--t3);font-size:12px">changes</span></span>' % (n, ' style="justify-self:start"' if narrow else '', _ic('minus'), n, _ic('plus')))


def _switch(on, narrow=False):
    return ('<span style="display:flex;align-items:center;gap:8px;white-space:nowrap%s"><span class="tgl%s" role="switch" aria-checked="%s" aria-label="Pause new Low-priority starts"></span>'
            '<span style="font-size:12px;color:var(--t2)">Pause new Low-priority starts</span></span>' % (';justify-self:start' if narrow else '', ' on' if on else '', 'true' if on else 'false'))


def _radios(sample, narrow=False):
    _o = lambda on, t: '<span style="display:flex;align-items:center;gap:8px;font-size:12px;color:var(--t1);white-space:nowrap" role="radio" aria-checked="%s"><i class="radio%s"></i>%s</span>' % ('true' if on else 'false', ' on' if on else '', t)
    return '<span role="radiogroup" aria-label="Low-risk changes" style="display:flex;flex-direction:column;gap:8px%s">%s%s</span>' % (';justify-self:start' if narrow else '', _o(not sample, 'Review every batch'), _o(sample, 'Review a sample'))


def _editor_rows(narrow, n=8, pause=True, sample=False):
    return ('<div>' + _row('How many changes you can review', _LIMIT_SAVED, _stepper(n, narrow), narrow) + _row('When the queue passes it', _PAUSE_SMALL, _switch(pause, narrow), narrow)
            + _row('Low-risk changes', _LOW_SMALL, _radios(sample, narrow), narrow) + _row('Review coverage', _COV_SMALL, _sv('Recorded at merge', True, narrow), narrow) + '</div>')


def _editor_foot():
    return ('<div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap"><span class="cwpv" style="height:16px" title="%s">Planned</span>'
            '<span style="color:var(--t3);font-size:12px">Nothing is sent until you press Save.</span><span style="margin-left:auto;display:flex;gap:8px"><span class="ghost">Cancel</span><span class="btn">Save</span></span></div>' % _PL_EDIT)


_COMMON_EDIT = (' Planned: the editor (every control on this page) and its Save and Cancel; the app has no control that writes these settings. Its client already sends '
                '{project, limit, sampling, pause_enabled} to the Person-only settings route, and a load, a refresh or a Try again of a read never sends it. The pause switch is off until a person turns it on. '
                'Built: the page, its rows and their wording.')

# ======================================================================= settings frames
def _cg_add(after, group_from, id_, title, desc, s):
    if _cg_has(id_):
        return
    _k = _cg_idx(after) + 1
    SECTIONS.insert(_k, (SECTIONS[_cg_idx(group_from)][0], id_, title, desc, s))
    _CG['new'].append(id_)


# capacity-settings: rows in the app's words, Change the limit (Planned), no page-level Planned
_s = _tb_get('capacity-settings', 's')
if 'Change the limit' not in _s:
    _s = _cg_sub(_s, '<span class="cwpv" style="margin-left:6px;height:16px" title="Planned: review capacity is not built in v1">Planned</span></h3>', '</h3>')
    _s = _cg_sub(_s, ' Set the number you are comfortable having waiting.</small></div><span class="sv">8 changes · Proposed</span>',
                 '</small></div>' + _with_btn('<span class="sv">8 changes</span>', 'Change the limit') )
    _s = _cg_sub(_s, ': background crews, cleanups and checks from escapes.', '.')
    _s = _cg_sub(_s, ' A sample is sized to the batch (see the plan below). The changes not sampled are listed in the digest, and you can add any of them to your queue.', ' A sample is sized to the batch. The changes not sampled are listed in the digest.')
    _s = _cg_sub(_s, '<span class="sv">Review a sample · Proposed</span>', '<span class="sv">Review a sample</span>')
    _s = _cg_sub(_s, ' as a git note on the merge commit, in a form tools that use Agent Trace can read. ', ' as a git note on the merge commit. ')
    _s = _cg_sub(_s, '<span class="t13mk">Sample data</span><span class="t13mk">Proposed: Engineering sets the real values</span>', '<span class="t13mk">Sample data</span>')
    _cg_set_s('capacity-settings', _s)
    _CG['changed'].append('capacity-settings')
_cg_retell('capacity-settings',
           'Settings › Crew › Review capacity with a limit saved (8 changes), pausing on, and low-risk batches sampled: the sampling plan as a table, and what the limit does and doesn’t do. '
           'Every row is a label, its help text and a read-only value, as the app draws it. The limit row has a Change the limit button, which is Planned (the Planned pill). ' + _BUILT +
           ' Planned: the Change the limit button and the editor behind it (capacity-settings-editor). The row wording, the pause value and the sampling values are the app’s own.' + _BASE_TAIL)

# capacity-settings-unset: the app's intro, Set a limit (Planned)
_s = _tb_get('capacity-settings-unset', 's')
if 'Planned: the app draws no editor' not in _s:
    _s = _cg_sub(_s, '<span class="cwpv" style="margin-left:6px;height:16px" title="Planned: review capacity is not built in v1">Planned</span></h3>', '</h3>')
    _s = _cg_sub(_s, 'before the queue gets ahead of you.</p>', 'before the queue gets ahead of you. It never stops a merge, and nothing here changes what you can review.</p>')
    _s = _cg_sub(_s, '<span class="acts"><span class="btn">Set a limit</span></span>', '<span class="acts"><span class="cwpv" style="height:16px" title="%s">Planned</span><span class="btn">Set a limit</span></span>' % _PL_EDIT)
    _s = _cg_sub(_s, '<span class="t13mk">Proposed: Engineering sets the real values</span>', '', 1) if '<span class="t13mk">Proposed: Engineering sets the real values</span>' in _s else _s
    _cg_set_s('capacity-settings-unset', _s)
    _CG['changed'].append('capacity-settings-unset')
_cg_retell('capacity-settings-unset',
           'Until a person saves a limit, Crew never pauses a start because of the review queue, and the page says so with how many High and Medium changes are waiting now (3). '
           'The pause row reads Needs a limit, and the low-risk row reads Review every batch · default: only before a limit is saved. ' + _BUILT +
           ' Planned: the Set a limit button in the banner (the Planned pill) and the editor behind it (capacity-settings-editor); the app’s banner has no button.' + _BASE_TAIL)

_SAVED_ROWS = lambda pause_val, samp_val, narrow=False, limit='8 changes', btn=True: (
    '<div>' + _row('How many changes you can review', _LIMIT_SAVED, _with_btn(_sv(limit, False, False), 'Change the limit', 'ghost', narrow) if btn else _sv(limit, False, narrow), narrow)
    + _row('When the queue passes it', _PAUSE_SMALL, _sv(pause_val, True, narrow), narrow) + _row('Low-risk changes', _LOW_SMALL, _sv(samp_val, False, narrow), narrow)
    + _row('Review coverage', _COV_SMALL, _sv('Recorded at merge', True, narrow), narrow) + '</div>')

_cg_add('capacity-settings-unset', 'capacity-settings-unset', 'capacity-settings-saved-off',
        'Settings › Crew › Review capacity: a limit saved, pausing off, every batch reviewed',
        'A limit is saved (8 changes) and the person has not turned pausing on, so the pause row reads Off, and low-risk changes are reviewed in full, so the row reads Review every batch without “· default” '
        '(that suffix is only for the page before a limit is saved). No sampling plan is drawn, because nothing is sampled. No banner, because nothing is paused and a limit is set. ' + _BUILT +
        ' Planned: the Change the limit button and the editor behind it.' + _BASE_TAIL,
        _sheet([_SAVED_ROWS('Off', 'Review every batch'), _DOES, _SAMPLE_ROW, _WORKERS], 820))

_cg_add('capacity-settings-saved-off', 'capacity-settings-unset', 'capacity-settings-editor',
        'Settings › Crew › Review capacity: editing the limit, sampling and pause switch (Planned)',
        'The editor for the three settings, in the page’s own rows: the limit as a stepper (8 changes), the pause switch (Pause new Low-priority starts, on) and the low-risk choice (Review every batch, or Review a sample), '
        'with Cancel and Save under them. It opens from Change the limit, or from Set a limit when no limit is saved. Nothing is sent until Save. After a save the rows return to their read-only values.' + _COMMON_EDIT + _BASE_TAIL,
        _sheet([_editor_rows(False), _editor_foot(), _DOES, _SAMPLE_ROW, _WORKERS], 820))

_cg_add('capacity-settings-editor', 'capacity-settings-unset', 'capacity-settings-editor-narrow',
        'Settings › Crew › Review capacity: the editor in a narrow window (640 px) (Planned)',
        'Below 640 px the settings list is behind the sidebar toggle and the page is one column: each control sits under its row’s text at its own width, and Cancel and Save wrap under the controls.' + _COMMON_EDIT + _BASE_TAIL,
        _sheet([_editor_rows(True), _editor_foot(), _DOES, _SAMPLE_ROW, _WORKERS], 900, True))

_cg_add('capacity-settings-editor-narrow', 'capacity-settings-unset', 'capacity-settings-editor-error',
        'Settings › Crew › Review capacity: the save failed (Planned)',
        'A save that fails keeps what the person entered and says so in one banner at the top of the page: Can’t save review capacity, the reason in words (here the service can’t be reached; a refusal shows the service’s own message, '
        'for example “Only a person can change this.”), and Try again, which sends the same values once more. Nothing was changed. Red is only for the failure.' + _COMMON_EDIT + _BASE_TAIL,
        _sheet([_error_state('Can’t save review capacity', _NETDETAIL + ' Your changes are still here, and nothing was saved.', 'Try again'), _editor_rows(False), _editor_foot(), _DOES, _WORKERS], 860))

_cg_add('capacity-settings-editor-error', 'capacity-settings-unset', 'capacity-settings-paused-banner',
        'Settings › Crew › Review capacity: new Low-priority starts are paused',
        'When pausing is on and the High and Medium changes waiting (9) pass the limit (8), the settings sheet says so in one banner: new Low-priority starts are paused, how many changes wait against the limit, and what carries on '
        '(running work, tasks the person starts, High-priority work). It is neutral: Crew is holding, nothing failed, no merge is blocked. The pause row still reads Pause new Low-priority starts. ' + _BUILT +
        ' The app puts this banner on the settings sheet. The frame that draws it on the Review queue page (capacity-over) is Planned because the Review queue is not in the beta, and it is not redrawn here. '
        'Planned: the Change the limit button.' + _BASE_TAIL,
        _sheet([_banner('<b>New low-priority starts are paused: your review queue is over its limit.</b> 9 changes are waiting for your review and your limit is 8. Running work carries on, and tasks you start and High-priority work are not paused.'),
                _SAVED_ROWS('Pause new Low-priority starts', 'Review every batch'), _DOES, _SAMPLE_ROW, _WORKERS], 820))

_cg_add('capacity-settings-paused-banner', 'capacity-settings-unset', 'capacity-settings-loading',
        'Settings › Crew › Review capacity: reading the capacity',
        'While the capacity is read, the page shows its title and intro and three quiet bars where the rows will be. The bars are drawn only if the wait lasts longer than 400 ms, so a quick read never flashes them; '
        'the words “Reading review capacity” are read out at once. Nothing is sent. ' + _BUILT + ' Nothing on this frame is Planned.' + _BASE_TAIL,
        _sheet([_loading('Reading review capacity', 3)], 820))

_cg_add('capacity-settings-loading', 'capacity-settings-unset', 'capacity-settings-error',
        'Settings › Crew › Review capacity: can’t read the capacity',
        'If the read fails the page keeps its title and intro and says Can’t read review capacity in one red block, with the reason in words (here the service can’t be reached; a service error shows its own message and a Details line with its code) '
        'and Retry, which reads again. Nothing was changed and no row is drawn from old values. ' + _BUILT + ' Nothing on this frame is Planned.' + _BASE_TAIL,
        _sheet([_error_state('Can’t read review capacity', _NETDETAIL, 'Retry')], 820))

_cg_add('capacity-settings-error', 'capacity-settings-unset', 'capacity-settings-no-plan',
        'Settings › Crew › Review capacity: sampling on, no plan to show',
        'When low-risk changes are sampled but the service sends no sampling plan, the plan box is replaced by one line, No sampling plan to show, and the rest of the page is as usual. ' + _BUILT +
        ' Planned: the Change the limit button.' + _BASE_TAIL,
        _sheet([_SAVED_ROWS('Pause new Low-priority starts', 'Review a sample'), _empty('No sampling plan to show'), _DOES, _SAMPLE_ROW, _WORKERS], 820))

# ======================================================================= coverage frames
_COV0 = _tb_get('capacity-coverage', 's')
_COV_CUT = _COV0.index('<div class="t14pg">')
_COV_PRE = _COV0[:_COV_CUT]
_COV_SUF = '</div></div></main></div></div></div>'
_CHEV = _ic('down') + '</span><span class="cwseg">'
_CHEV_OFF = '</span><span class="cwseg">'


def _crumb_fix(x):
    return x.replace('title="Planned: review capacity is not built in v1"', 'title="%s"' % _PL_CHROME)


def _cov_head(name='orbyn-engineering', chev=False, menu=''):
    _chip = '<span class="t10sel">%s%s%s</span>' % (_ic('folder'), name, _ic('down') if chev else '')
    if menu:
        _chip = '<span style="position:relative;display:inline-flex">%s%s</span>' % (_chip, menu)
    return ('<div class="t10hd"><b>Review coverage</b><span class="rtag lo">Sample data</span><span class="rtag lo">This device only</span><span class="t10sp">%s'
            '<span class="cwseg"><span class="on">Since provenance began</span></span></span></div>' % _chip)


def _cov(inner, h, pre=None):
    _x = (pre or _COV_PRE).replace('height:1140px', 'height:%dpx' % h, 1)
    return _crumb_fix(_x) + '<div class="t14pg">' + inner + _COV_SUF


def _menu(names, sel, narrow=False):
    _it = ''.join('<div style="display:flex;align-items:center;gap:8px;height:28px;padding:0 10px;border-radius:8px;%s">%s<span style="flex:1;min-width:0;white-space:nowrap">%s</span>%s</div>'
                  % ('background:var(--sel);color:var(--t1)' if n == sel else 'color:var(--t2)', _ic('folder'), n, _ic('ok') if n == sel else '') for n in names)
    return '<div class="menu" role="listbox" aria-label="Project" style="top:30px;%s:0;min-width:230px">%s</div>' % ('left' if narrow else 'right', _it)


_MAP_BEHIND = ('<span class="t10f" style="margin:0;color:var(--t3);font-size:11.5px">As of Sat 7 Nov 2026, 17:00 · 3,660 agent-written lines from 24 merges since Mon 12 Oct 2026</span>'
               + _COV0[_COV0.index('<div class="t15map">'):_COV0.index('<h5 class="t10h5">By area')])
_PICKER_NAMES = ('orbyn-engineering', 'orbyn-docs', 'orbyn-site')
_COMMON_PICK = (' Planned: the project picker, its chip chevron and menu (the Planned pill); the app shows the first project the service lists and its chip has no dropdown, so a person with several projects cannot reach the others. '
                'Built: the page, the header and the map for the project shown.')

# capacity-coverage: the app's gaps banner, how-to-read in the app's words, chevron off, chrome pill says what is Planned
_s = _tb_get('capacity-coverage', 's')
if 'aren’t in the map.' not in _s:
    _s = _cg_sub(_s, _CHEV, _CHEV_OFF)
    _s = _crumb_fix(_s)
    _s = _cg_sub(_s, '<span class="t10f" style="margin:0;color:var(--t3);font-size:11.5px">As of Sat 7 Nov 2026, 17:00 · 3,660 agent-written lines from 24 merges since Mon 12 Oct 2026</span>',
                 '<span class="t10f" style="margin:0;color:var(--t3);font-size:11.5px">As of Sat 7 Nov 2026, 17:00 · 3,660 agent-written lines from 24 merges since Mon 12 Oct 2026</span>'
                 '<div class="cwbn" style="margin:0">' + _ic('info') + '<span><b>14 of 38 merges aren’t in the map.</b> They are from before Mon 12 Oct 2026, had no stored hunks or had no note written. '
                 'Their lines are Not measured, not counted as read or unread.</span></div>')
    _s = _cg_sub(_s, '<b>Lines on main today whose last change was merged by an agent, from the note Crew records at merge</b>',
                 '<b>Lines the merges wrote, counted per merge from the note Crew records at merge. Not the lines still on main today</b>')
    _s = _cg_sub(_s, '<b>You pressed Looks good, commented or changed the line, on the change that wrote it</b>',
                 '<b>The merge that wrote the lines was marked Looks good or commented. Review is counted per merge, never per line</b>')
    _s = _cg_sub(_s, '<b>A low-risk change that wasn’t sampled, or one that merged before you turned sampling on</b>',
                 '<b>Lines of a change that is neither reviewed nor waiting in your queue</b>')
    _s = _cg_sub(_s, '<b>Exact counts of lines, so they show for every area. They cover only merges since Mon 12 Oct 2026: 14 merges are not in it (12 earlier, 2 with no note) and are Not measured</b>',
                 '<b>Exact counts of lines. They cover only merges since Mon 12 Oct 2026: 14 merges are Not measured</b>')
    _s = _cg_sub(_s, '<span class="t10r">Open an area for its files</span>', '<span class="t10r">Open an area for its files<span class="cwpv" style="height:16px;margin-left:6px" title="Planned: the app draws no link from an area to its files">Planned</span></span>')
    _s = _cg_sub(_s, 'height:1140px', 'height:1200px')
    _cg_set_s('capacity-coverage', _s)
    _CG['changed'].append('capacity-coverage')
_cg_retell('capacity-coverage',
           'Like test coverage, but for understanding. For every area, how many lines an agent wrote, how many a person reviewed, how many wait in the person’s queue and how many are in no queue (3,660 lines from 24 merges; 2,280 not read, 62%), '
           'and the same by engine. It is counted per merge from the note Crew records at merge: a line is reviewed when the merge that wrote it was marked Looks good or commented, never per line, and it is not the lines still on main today. '
           'The 14 merges with no record (from before Mon 12 Oct 2026, with no stored hunks, or with no note written) are Not measured and the banner says how many: 14 of 38. Engines read “engine · model” as the service gives them '
           '(here claude · Sonnet 5.5), and “engine · model not measured” when a note has no model. ' + _BUILT + ' Neutral throughout: this is information, not a failure.' + _CUTOFF +
           ' Planned: the page head, tabs and breadcrumb around the page (the app draws the page alone), the project picker (capacity-coverage-picker), and the link from an area to its files.' + _BASE_TAIL)

# capacity-coverage-gaps: the app's banner as it is; the lists and the retry are Planned
_s = _tb_get('capacity-coverage-gaps', 's')
if 'had no stored hunks' not in _s:
    _s = _cg_sub(_s, '<div class="cwbn " style=margin:0>', '<div class="cwbn" style="margin:0">')
    _s = _cg_sub(_s, '<b>14 of 38 merges aren’t in the map.<span class="cwpv" style="margin-left:6px;height:16px" title="Planned: review capacity is not built in v1">Planned</span></b> 12 are from before Mon 12 Oct 2026 and 2 had no note written. Their lines are Not measured, not counted as read or unread.</span><span class="acts"><span class="btn">Try the 2 again</span></span>',
                 '<b>14 of 38 merges aren’t in the map.</b> They are from before Mon 12 Oct 2026, had no stored hunks or had no note written. Their lines are Not measured, not counted as read or unread.</span>'
                 '<span class="acts"><span class="cwpv" style="height:16px" title="%s">Planned</span><span class="btn">Try the 2 again</span></span>' % _PL_LISTS)
    _s = _cg_sub(_s, '<div class="hd"><b>Merges with no provenance note</b>', '<div class="hd"><b>Merges with no provenance note%s</b>' % _pl(_PL_LISTS))
    _s = _cg_sub(_s, '<div class="hd"><b>Before provenance began</b>', '<div class="hd"><b>Before provenance began%s</b>' % _pl(_PL_LISTS))
    _s = _crumb_fix(_s)
    _cg_set_s('capacity-coverage-gaps', _s)
    _CG['changed'].append('capacity-coverage-gaps')
_cg_retell('capacity-coverage-gaps',
           'When any merge is not measured the map is headed by one banner: how many of all the merges are not in it (14 of 38), why (from before provenance began, no stored hunks, or no note written), and that their lines are Not measured, not counted as read or unread. '
           'This frame draws the banner as the app does, then the two lists the design adds under it so a gap is never hidden: Merges with no provenance note (2, with why the note couldn’t be written) and Before provenance began (12). '
           'For the 2 whose note couldn’t be written, Try the 2 again retries them. ' + _BUILT + ' The banner is built; it has no button and no list.' + _CUTOFF +
           ' Planned: the two lists and the Try the 2 again button (the Planned pills), and the page head, tabs and breadcrumb around the page.' + _BASE_TAIL)

# capacity-coverage-gaps-narrow
_NARROW_PRE = _tb_get('capacity-coverage-narrow-window', 's')
_NARROW_CUT = _NARROW_PRE.index('<div style="padding:10px 14px;display:flex;flex-direction:column;gap:10px;overflow:hidden;min-height:0">')
_NARROW_PRE = _crumb_fix(_NARROW_PRE[:_NARROW_CUT])
_NARROW_SUF = '</div></div></main></div></div></div>'
_NARROW_BOX = '<div style="padding:10px 14px;display:flex;flex-direction:column;gap:10px;overflow:hidden;min-height:0">'
assert _tb_get('capacity-coverage-narrow-window', 's').endswith(_NARROW_SUF)


def _narrow(inner, h):
    return _NARROW_PRE.replace('height:700px', 'height:%dpx' % h, 1) + _NARROW_BOX + inner + _NARROW_SUF


def _nhead(chev=False, menu=''):
    _chip = '<span class="t10sel">%s%s%s</span>' % (_ic('folder'), 'orbyn-engineering', _ic('down') if chev else '')
    if menu:
        _chip = '<span style="position:relative;display:inline-flex">%s%s</span>' % (_chip, menu)
    return ('<div class="t10hd"><b>Review coverage</b><span class="rtag lo">Sample data</span></div><div style="display:flex;gap:6px;flex-wrap:wrap;align-items:center">%s'
            '<span class="rtag lo">This device only</span></div>' % _chip)


_NARROW_MAP = ('<div class="t14card"><b>3,660 agent-written lines · 62% not read</b><small>2,280 lines no person has read. From 24 merges since Mon 12 Oct 2026.</small></div>'
               '<div class="t14card"><b>web/auth</b><small>510 of 1,420 not read · 36%</small><small>Reviewed 910 · In your queue 310 · Not in a queue 200</small><small>9 merges</small></div>')
_NG_BANNER = ('<div class="cwbn" style="margin:0;flex-wrap:wrap">' + _ic('info') + '<span style="flex:1;min-width:200px"><b>14 of 38 merges aren’t in the map.</b> They are from before Mon 12 Oct 2026, had no stored hunks or had no note written. '
              'Their lines are Not measured, not counted as read or unread.</span><span class="acts"><span class="cwpv" style="height:16px" title="' + _PL_LISTS + '">Planned</span><span class="btn">Try the 2 again</span></span></div>')
_NG_LISTS = ('<div class="t15list"><div class="hd"><b>Merges with no provenance note' + _pl(_PL_LISTS) + '</b><span>2 merges</span></div>'
             '<div class="t15row t15nc"><div class="m"><b>Add a retry to the calendar feed</b><small>Merged Sat 31 Oct, 10:20 · codex · GPT-5.5 · web/app</small><span class="t15tag" style="align-self:flex-start;margin-top:3px">The notes ref couldn’t be updated</span></div></div>'
             '<div class="t15row t15nc"><div class="m"><b>Update the login docs for returnTo</b><small>Merged Wed 4 Nov, 16:10 · claude · Sonnet 5.5 · docs/guides</small><span class="t15tag" style="align-self:flex-start;margin-top:3px">The notes ref couldn’t be updated</span></div></div></div>'
             '<div class="t15list"><div class="hd"><b>Before provenance began' + _pl(_PL_LISTS) + '</b><span>12 merges</span></div>'
             '<div class="t15row t15nc"><div class="m"><b>Not measured</b><small>Crew started recording which lines an agent wrote on Mon 12 Oct 2026. Earlier merges have no record, and Crew doesn’t guess.</small></div></div></div>')
_cg_add('capacity-coverage-gaps', 'capacity-coverage-gaps', 'capacity-coverage-gaps-narrow',
        'Review coverage: the merges that are Not measured, in a narrow window (640 px)',
        'Below 640 px the sidebar is behind the toggle and the page is one column: the banner wraps and its button drops under the text, and the two lists stack with each merge’s reason under it. Same content and the same Built and Planned split as the wide frame. '
        'Planned: the two lists and the Try the 2 again button, and the page head, tabs and breadcrumb. Built: the banner.' + _CUTOFF + _BASE_TAIL,
        _narrow(_nhead() + _NG_BANNER + _NG_LISTS, 820))

# capacity-coverage-empty: the app's two wordings; recording-not-begun is its own frame; chevron off
_s = _tb_get('capacity-coverage-empty', 's')
_EMPTY_OLD = 'Nothing has merged in orbyn-docs since recording began, so there is nothing to count. The map appears once a merge is recorded.'
if _EMPTY_OLD in _s:
    _s = _cg_sub(_s, _CHEV, _CHEV_OFF)
    _s = _crumb_fix(_s)
    _s = _cg_sub(_s, _EMPTY_OLD, 'No merge in orbyn-docs since recording began has lines to count, so there is nothing to show.')
    _s = _cg_sub(_s, '<span class="ghost" style="height:28px">Open the Review queue</span>', '<span style="display:flex;align-items:center;gap:6px"><span class="cwpv" style="height:16px" title="Planned: the app draws no button here, and the Review queue is not in the beta">Planned</span><span class="ghost" style="height:28px">Open the Review queue</span></span>')
    _cg_set_s('capacity-coverage-empty', _s)
    _CG['changed'].append('capacity-coverage-empty')
_cg_retell('capacity-coverage-empty',
           'When recording has begun but no merge since then has lines to count, the page says so in one line instead of drawing zeros: “No agent-written lines are recorded yet”, and that no merge in the project since recording began has lines to count. '
           'If some merges are not measured, a second line says how many. ' + _BUILT + ' Planned: the Open the Review queue button (the Planned pill): the app draws no button here and the Review queue is not in the beta; the page head, tabs and breadcrumb around the page.' + _BASE_TAIL)

_nb_state = ('<div class="cwstate" style="margin:48px auto 0"><b>No agent-written lines are recorded yet</b><p>Crew records which lines an agent wrote when it merges. Recording has not begun for orbyn-docs on this device, '
             'so every merge is Not measured.</p><p>9 merges are Not measured.</p></div>')
_cg_add('capacity-coverage-empty', 'capacity-coverage-empty', 'capacity-coverage-not-begun',
        'Review coverage: recording has not begun',
        'Before Crew has recorded anything for the project on this device there is no map. The page says recording has not begun, that every merge is therefore Not measured, and how many merges that is (9). It is not drawn as zero. ' + _BUILT +
        ' Nothing on this frame is Planned except the page head, tabs and breadcrumb around the page.' + _BASE_TAIL,
        _cov(_cov_head('orbyn-docs') + _nb_state, 560))

# capacity-coverage-error: ONE tile, the raw error line, no sample tag drift
_s = _tb_get('capacity-coverage-error', 's')
if _s.count('class="t15tile"') == 3:
    _s = _cg_sub(_s, _CHEV, _CHEV_OFF)
    _s = _crumb_fix(_s)
    _ta = _s.index('<div class="t15map">')
    _tb = _s.index('</div></div></div></main>')
    _s = _s[:_ta] + '<small style="color:var(--t3)">Can’t reach the Orbyn service.</small><div class="t15tile"><b class="n">—</b><small>Not shown while the notes can’t be read</small></div>' + _s[_tb + len('</div>'):]
    assert _s.count('class="t15tile"') == 1 and _s.endswith('</div></div></main></div></div></div>'), _s[-200:]
    _cg_set_s('capacity-coverage-error', _s)
    _CG['changed'].append('capacity-coverage-error')
_cg_retell('capacity-coverage-error',
           'If the notes can’t be read on this device the page says so in one red banner in plain words, that nothing was changed and no line was counted or removed, and offers Copy the error and Try again. Under it the raw error is shown as the service gave it '
           '(here “Can’t reach the Orbyn service.”; a service error reads its code, a colon and its message). A failed read gives no areas, so there is ONE tile, a dash with “Not shown while the notes can’t be read”, not one tile per area, '
           'and no old counts. Red is only for the failure. ' + _BUILT + ' Planned: the page head, tabs and breadcrumb around the page.' + _BASE_TAIL)

# capacity-coverage-low: the open question, no cutoff
_k = _cg_idx('capacity-coverage-low')
_g, _i, _t, _d, _s2 = SECTIONS[_k]
if 'Open product question' not in _d:
    _s2 = _crumb_fix(_s2)
    _s2 = _cg_sub(_s2, _CHEV, _CHEV_OFF) if _s2.count(_CHEV) else _s2
    _s2 = _cg_sub(_s2, '<div class="cwbn " style=margin:0>', '<div class="cwbn" style="margin:0">')
    _s2 = _cg_sub(_s2, '<b>This map rests on 3 merges.</b> Crew started recording on Wed 4 Nov, so 2 earlier merges are Not measured. The counts below are exact for those 3.',
                  '<b>2 of 5 merges aren’t in the map.</b> They are from before Wed 4 Nov 2026, had no stored hunks or had no note written. Their lines are Not measured, not counted as read or unread.')
    _cg_set_s('capacity-coverage-low', _s2)
    _CG['changed'].append('capacity-coverage-low')
_cg_retell('capacity-coverage-low',
           'A new repo has a small slice of history: 3 merges and 410 lines since Wed 4 Nov 2026, and 2 earlier merges that are Not measured. The page treats it like any other map: the same banner as every map with a gap (2 of 5 merges aren’t in the map) and the exact counts. '
           'It doesn’t describe the repo as covered or uncovered from a slice this small, and draws no “thin” label and no “rests on” line. ' + _BUILT + _CUTOFF + ' Planned: the page head, tabs and breadcrumb around the page.' + _BASE_TAIL)

# new coverage frames
_cg_add('capacity-coverage-error', 'capacity-coverage-error', 'capacity-coverage-picker',
        'Review coverage: choosing the project (Planned)',
        'The project chip opens a short menu of the projects: the one shown is checked, and choosing another reads that project’s coverage. The chip is a button with a chevron; the menu closes on choosing, on Escape or on a click outside.' + _COMMON_PICK + _BASE_TAIL,
        _cov(_cov_head(chev=True, menu=_menu(_PICKER_NAMES, 'orbyn-engineering')) + _MAP_BEHIND, 620))

_cg_add('capacity-coverage-picker', 'capacity-coverage-error', 'capacity-coverage-picker-narrow',
        'Review coverage: choosing the project, in a narrow window (640 px) (Planned)',
        'In a narrow window the chip sits on its own row under the title and its menu opens under it at the chip’s left edge, never wider than the window.' + _COMMON_PICK + _BASE_TAIL,
        _narrow(_nhead(chev=True, menu=_menu(_PICKER_NAMES, 'orbyn-engineering', True)) + _NARROW_MAP, 470))

_cg_add('capacity-coverage-picker-narrow', 'capacity-coverage-error', 'capacity-coverage-loading',
        'Review coverage: reading the coverage',
        'While the coverage is read the header is drawn at once, with the project’s name, and three quiet bars stand where the map will be. The bars are drawn only if the wait lasts longer than 400 ms; “Reading review coverage” is read out at once. '
        'Nothing is sent. ' + _BUILT + ' Planned: the page head, tabs and breadcrumb around the page.' + _BASE_TAIL,
        _cov(_cov_head() + _loading('Reading review coverage', 3), 520))

_cg_add('capacity-coverage-loading', 'capacity-coverage-error', 'capacity-projects-loading',
        'Review coverage and Review capacity: reading the projects',
        'Both screens read the project list themselves before anything else, because a Preview hash opens before the app has loaded its workspace. Until it arrives the page shows two quiet bars, drawn only after 400 ms, and “Reading projects” is read out at once. '
        'The same state stands in front of the settings page. ' + _BUILT + ' Planned: the page head, tabs and breadcrumb around the page.' + _BASE_TAIL,
        _cov(_loading('Reading projects', 2), 460))

_cg_add('capacity-projects-loading', 'capacity-coverage-error', 'capacity-projects-error',
        'Review coverage and Review capacity: can’t read the projects',
        'If the project list can’t be read the page says Can’t read the projects in one red block with the reason in words (here the service can’t be reached; a service error shows its own message and a Details line with its code) and Retry, which reads the list again. '
        'No capacity or coverage route is read until it succeeds. The same state stands in front of the settings page. ' + _BUILT + ' Planned: the page head, tabs and breadcrumb around the page.' + _BASE_TAIL,
        _cov(_error_state('Can’t read the projects', _NETDETAIL, 'Retry'), 460))

_cg_add('capacity-projects-error', 'capacity-coverage-error', 'capacity-coverage-no-project',
        'Review coverage and Review capacity: no project to show',
        'When the service lists no project there is nothing to measure, and the page says only “No project to show”. It does not draw a header, a map or zeros. The same state stands in front of the settings page. ' + _BUILT +
        ' Planned: the page head, tabs and breadcrumb around the page.' + _BASE_TAIL,
        _cov(_empty('No project to show'), 460))

# ---------------------------------------------------------------------------------------------- self-checks
_ids_new = [i for i in _CG_NEW if _cg_has(i)]
assert tuple(_ids_new) == _CG_NEW, ('missing', [i for i in _CG_NEW if not _cg_has(i)])
assert len({s[1] for s in SECTIONS}) == len(SECTIONS), 'duplicate section ids'
for _i in _CG_CHANGED:
    assert _cg_has(_i) and 'Planned: review capacity is not built in v1' not in _tb_get(_i, 'd'), _i
for _i in _CG_NEW:
    for _w in ('d', 's'):
        _txt = _tb_get(_i, _w)
        assert 'Proposed' not in _txt and 'every button disabled' not in _txt, (_i, _w)
assert _tb_get('capacity-coverage-error', 's').count('class="t15tile"') == 1
assert 'capacity-over' in [s[1] for s in SECTIONS] and _tb_get('capacity-over', 'd').count('not built in v1') >= 1
for _k, _v in _CG.items():
    print('crew capacity gaps: %s: %s' % (_k, ', '.join(_v) if _v else '(none: already applied)'))
