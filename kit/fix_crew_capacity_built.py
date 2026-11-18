"""Crew capacity frames say what orbyn-engineering #707 (merge 1a38c75b, "match the capacity and coverage screens to the v77 frames") built and what is still
Planned. Executed by crew.py (exec in its namespace, after fix_crew_pinned_ref_recovery.py, before build()), so it reuses SECTIONS. Only status text changes: the
descriptions and the Planned pills' titles, plus two titles that lose " (Planned)". No layout, no markup other than the pill titles. Idempotent: crew.py rebuilds
the page from its sources, every replacement asserts the text it replaces and how often it occurs, and a second run changes nothing. Alone: `python3 kit/fix_crew_capacity_built.py`.

Read-only comparison with the app (orbyn-dev/orbyn-engineering origin/main 1a38c75b; the code decides): web/src/features/crew/capacity/live/{LiveCapacity,LiveSettings,
LiveCoverage}.tsx, Planned.tsx (WHY: editor, gaps, files, queue), live/live.test.tsx; audit/live-capacity-diff.md for what was seen on a live service.
  Built: settings capacity states (unset, saved, loading, error, no plan, paused banner), coverage (normal, gaps banner, empty, error with one dash tile, loading, not begun),
         the project picker and its menu, projects loading, projects error, no project.
  Planned: the limit editor (Set a limit and Change the limit are drawn disabled beside a Planned pill), the two Not measured lists, Try the 2 again, the narrow card layouts,
         capacity-over and the other Review queue, Taskboard and digest screens, the Open the Review queue button, the link from an area to its files.
"""
import os as _os

if 'SECTIONS' not in globals():
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_CB = {'desc': {}, 'pill': {}, 'title': {}}


def _cb_idx(id_):
    for _k, _s in enumerate(SECTIONS):
        if _s[1] == id_:
            return _k
    raise AssertionError(('fix_crew_capacity_built: no section', id_))


def _cb_d(id_, old, new):
    _k = _cb_idx(id_)
    _g, _i, _t, _d, _s = SECTIONS[_k]
    assert _d.count(old) == 1, ('fix_crew_capacity_built desc', id_, _d.count(old), old[:90])
    SECTIONS[_k] = (_g, _i, _t, _d.replace(old, new), _s)
    _CB['desc'].setdefault(id_, []).append(old[:50])


def _cb_p(id_, old, new):
    _k = _cb_idx(id_)
    _g, _i, _t, _d, _s = SECTIONS[_k]
    assert _s.count(old) == 1, ('fix_crew_capacity_built pill', id_, _s.count(old), old[:90])
    SECTIONS[_k] = (_g, _i, _t, _d, _s.replace(old, new))
    _CB['pill'].setdefault(id_, []).append(old[:50])


def _cb_t(id_, old, new):
    _k = _cb_idx(id_)
    _g, _i, _t, _d, _s = SECTIONS[_k]
    assert _t.endswith(old), ('fix_crew_capacity_built title', id_, _t)
    SECTIONS[_k] = (_g, _i, _t[:-len(old)] + new, _d, _s)
    _CB['title'][id_] = _t


_ROUTES = ('reads the capacity and coverage routes and draws this page read only on a Preview build (hash #/preview/crew/capacity-live-settings and '
           '#/preview/crew/capacity-live-coverage, only while Crew Preview is on); nothing on it sends a write.')
_BUILT_OLD = 'Built: orbyn-engineering #689 ' + _ROUTES
_BUILT_NEW = 'Built: orbyn-engineering #707 (merge 1a38c75b, after #689) ' + _ROUTES

# ---- 1. Built sentence: #689 -> #707 on the 17 frames that carry it
_BUILT_IDS = ('capacity-settings', 'capacity-settings-unset', 'capacity-settings-saved-off', 'capacity-settings-paused-banner', 'capacity-settings-loading',
              'capacity-settings-error', 'capacity-settings-no-plan', 'capacity-coverage', 'capacity-coverage-gaps', 'capacity-coverage-empty',
              'capacity-coverage-not-begun', 'capacity-coverage-low', 'capacity-coverage-error', 'capacity-coverage-loading', 'capacity-projects-loading',
              'capacity-projects-error', 'capacity-coverage-no-project')
for _id in _BUILT_IDS:
    _cb_d(_id, _BUILT_OLD, _BUILT_NEW)

# ---- 2. the limit editor: the buttons are drawn disabled beside a Planned pill
_DIS = 'The app draws it disabled, beside the Planned pill, and it opens nothing.'
_cb_d('capacity-settings', 'The limit row has a Change the limit button, which is Planned (the Planned pill).',
      'The limit row has a Change the limit button, which is Planned (the Planned pill): ' + _DIS[0].lower() + _DIS[1:])
_cb_d('capacity-settings', 'Planned: the Change the limit button and the editor behind it (capacity-settings-editor).',
      'Planned: the Change the limit button and the editor behind it (capacity-settings-editor). Built: this saved-limit state, with its sampling plan and the box that says what the limit does '
      '(from the code and its tests; the live service had no limit saved, so it was not seen live).')
_cb_d('capacity-settings-unset',
      'Planned: the Set a limit button in the banner (the Planned pill) and the editor behind it (capacity-settings-editor); the app’s banner has no button.',
      'Planned: the Set a limit button in the banner and the editor behind it (capacity-settings-editor). ' + _DIS + ' This frame draws it as an active button. '
      'Built: the banner, the four rows and their unset values. The live preview route draws the sheet alone: no window bar, no sidebar, no page head and no “Sample data” tag.')
_cb_d('capacity-settings-saved-off', 'Planned: the Change the limit button and the editor behind it.',
      'Planned: the Change the limit button and the editor behind it. ' + _DIS)
_cb_d('capacity-settings-paused-banner', 'Planned: the Change the limit button.', 'Planned: the Change the limit button. ' + _DIS)
_cb_d('capacity-settings-no-plan', 'Planned: the Change the limit button.', 'Planned: the Change the limit button. ' + _DIS)

# ---- 3. coverage: the picker is built; the Review queue button is drawn disabled
_cb_d('capacity-coverage',
      'the project picker (capacity-coverage-picker), and the link from an area to its files.',
      'and the link from an area to its files. Built: the project picker (capacity-coverage-picker). With one visible project the chip is a plain label with no chevron, as drawn here; '
      'with two or more it opens a menu.')
_cb_d('capacity-coverage-empty',
      'the app draws no button here and the Review queue is not in the beta;',
      'the app draws it disabled, beside the Planned pill, and only when recording has begun, because the Review queue is not in the beta;')
_cb_p('capacity-coverage-empty', 'Planned: the app draws no button here, and the Review queue is not in the beta',
      'Planned: the app draws this button disabled, because the Review queue is not in the beta')

# ---- 4. the picker frames are Built
_PICK_BUILT = ('Built: the project picker, its chip chevron and its menu (orbyn-engineering #707, merge 1a38c75b; code and tests). The picker shows only when two or more projects are visible '
               '(a library project is not listed); with one the chip is a plain label with no chevron (capacity-coverage). The menu is titled Project, lists each project with a folder icon, '
               'checks the one shown, and closes on choosing, on Escape and on a click outside; choosing another reads that project’s coverage and sends nothing else. '
               'Not seen live: the service the app was checked against lists one visible project. Planned: the page head, tabs and breadcrumb around the page (the app draws the page alone). ')
_PICK_OLD = ('Planned: the project picker, its chip chevron and menu (the Planned pill); the app shows the first project the service lists and its chip has no dropdown, so a person with several '
             'projects cannot reach the others. Built: the page, the header and the map for the project shown. ')
_cb_d('capacity-coverage-picker', _PICK_OLD, _PICK_BUILT)
_cb_d('capacity-coverage-picker-narrow', _PICK_OLD, _PICK_BUILT)
_cb_t('capacity-coverage-picker', ' (Planned)', '')
_cb_t('capacity-coverage-picker-narrow', ' (Planned)', '')

# ---- 5. what is still Planned: the Review queue, Taskboard, digest, area and narrow screens
_SAMPLE_OLD = ('Planned: review capacity is not built in v1. The app draws this screen on sample data with every button disabled (“Crew is not connected to this app yet”); '
               'it has no review limit, queue count, pause, sampling or coverage backend, so nothing here is measured or stored.')
_SAMPLE_NEW = ('Planned: the app draws this screen on sample data with every button disabled (“Crew is not connected to this app yet”). '
               'The Review capacity settings and Review coverage pages read the capacity routes (orbyn-engineering #707); this screen does not, so nothing on it is measured or stored.')
_PILL_OLD = 'Planned: review capacity is not built in v1'
_PILL_NEW = 'Planned: the app draws this only on sample data; it does not read the capacity routes'
for _id in ('capacity-resumed', 'capacity-paused-board', 'capacity-paused-card', 'capacity-sampling', 'capacity-digest', 'capacity-coverage-area',
            'capacity-narrow-panel', 'capacity-narrow-window', 'capacity-coverage-narrow-panel', 'capacity-coverage-narrow-window'):
    _cb_d(_id, _SAMPLE_OLD, _SAMPLE_NEW)
    _cb_p(_id, _PILL_OLD, _PILL_NEW)
_cb_d('capacity-over', _SAMPLE_OLD,
      'Planned: the Review queue is not in the beta, so the app does not draw this banner there. It draws the same banner on the settings sheet (capacity-settings-paused-banner), read from the '
      'capacity route and with no buttons. The rest of this screen is sample data with every button disabled (“Crew is not connected to this app yet”).')
_cb_p('capacity-over', _PILL_OLD, 'Planned: the Review queue is not in the beta; the app draws this banner on the settings sheet instead')

print('crew capacity built: desc %d frames, pills %d frames, titles %d: %s' % (
    len(_CB['desc']), len(_CB['pill']), len(_CB['title']), ', '.join(sorted(_CB['desc']))))
