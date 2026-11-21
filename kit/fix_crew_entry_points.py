"""Crew entry points: the ways into the escape log, the coverage map and the reviewer backtest (Engineering asked; read-only against orbyn-dev/orbyn-engineering origin/main 2758381b).
Executed by crew.py (exec in its namespace, after fix_crew_coverage_wording.py, before build()), so it reuses SECTIONS. Idempotent: crew.py rebuilds the page from its sources, every
replacement asserts the text it replaces and how often it occurs, a frame already in SECTIONS is not added twice, and a second run changes nothing. Alone:
`python3 kit/fix_crew_entry_points.py` (it then execs crew.py's namespace itself).

Code read (the code decides, the frames decide the look):
  web/src/product/state/route.ts: CREW_TABS has no Review tab; CREW_SETTINGS_PAGES is areas, thresholds, capacity.
  web/src/features/crew/autopilot/approvals/CrewSettings.tsx and capacity/live/CapacityEntry.tsx (#874): the Review capacity row has a title, one sentence and an Open button, no value.
  docs/crew/escapes.md "As built" and web/src/features/crew/escape/live/*: the log, the possible list, the escape page and the thresholds page read the routes; no tab or Settings row opens them.
  web/src/features/crew/capacity/live/LiveCapacity.tsx, LiveCoverage.tsx: the coverage map has no entry from the app.
  web/src/features/crew/backtest/live/*, crates/orbynd/src/routes/crew_backtest.rs, docs/crew/backtest-live-lane-runner.md: two reads (estimate by project, report by run id), no read of lanes,
  budgets or past runs, and a start the service refuses until a live replay engine is connected (the runner is not approved).

What this adds (24 frames, group 30, ids entry-crew-*) and changes (settings-crew, in place):
  Review tab with an Escapes section (counts, nothing waiting, empty, loading, error, 640 px window, 320 px panel); Settings > Crew with an Escapes row, the Independent oracle row Planned
  and the Reviewer backtest row without its invented value; the Coverage link on the Review capacity sheet and in the escape log header (wide and narrow); the Reviewer backtest page.
Planned stays Planned: the Review queue, the lane list and the budgets of a backtest, the last backtest, the Independent oracle page, a way to edit the escape constants.
"""
import os as _os
import re as _re

if 'SECTIONS' not in globals():
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_EN = {'new': [], 'changed': []}
_GROUP = '30. Crew entry points'


def _en_idx(id_):
    for _k, _s in enumerate(SECTIONS):
        if _s[1] == id_:
            return _k
    raise AssertionError(('fix_crew_entry_points: no section', id_))


def _en_html(id_):
    return SECTIONS[_en_idx(id_)][4]


def _en_sub(s, old, new, count=1):
    assert s.count(old) == count, ('fix_crew_entry_points: replace', s.count(old), count, old[:100])
    return s.replace(old, new)


def _en_add(id_, title, desc, html):
    if any(_s[1] == id_ for _s in SECTIONS):
        return
    assert html.count('<div') == html.count('</div>'), ('unbalanced div', id_, html.count('<div'), html.count('</div>'))
    SECTIONS.append((_GROUP, id_, title, desc, html))
    _EN['new'].append(id_)


# ---------------------------------------------------------------- pieces taken from frames that already exist
_ESC_LOG = _en_html('escape-log')
_ESC_NW = _en_html('escape-narrow-window')
_ESC_NP = _en_html('escape-narrow-panel')
_ESC_ERR = _en_html('escape-error')
_COV_LOAD = _en_html('capacity-coverage-loading')
_CAP_SAVED = _en_html('capacity-settings-saved-off')
_CAP_NARROW = _en_html('capacity-settings-editor-narrow')
_BT_SET = _en_html('backtest-settings')
_SET_CREW = _en_html('settings-crew')

_RIGHT = '<svg class="ic sm" aria-hidden="true"><use href="#i-right"/></svg>'
_DOWN = '<svg class="ic sm" aria-hidden="true"><use href="#i-down"/></svg>'
_INFO = '<svg class="ic sm" aria-hidden="true"><use href="#i-info"/></svg>'
_ALERT = '<svg class="ic sm" aria-hidden="true"><use href="#i-alert"/></svg>'
_FOLDER = '<svg class="ic sm" aria-hidden="true"><use href="#i-folder"/></svg>'
_END = '</div></main></div></div></div>'          # closes cwpg, main, ebody, app, stage
_END_SHEET = '</div></div></main></div></div></div>'  # closes cwsheet, split, main, ebody, app, stage

# the Review tab, drawn as a tab of the app (no Planned pill: this entry is what Engineering builds; the queue is the Planned part, drawn on its own box)
_REVIEW_PILL = ('<span class="cwpv" style="height:16px;margin-left:6px;vertical-align:middle" title="Planned: the beta has no Review tab; this view is drawn here and is reached another way">Planned</span>')
_PRE_WIDE = _ESC_LOG[:_ESC_LOG.index('<div class="flcr"')]
_PRE_WIDE = _en_sub(_PRE_WIDE, _REVIEW_PILL, '')
_PRE_WIDE = _re.sub(r'<div class="app uni has-side collapsed" style="height:\d+px">', '<div class="app uni has-side collapsed" style="height:@H@px">', _PRE_WIDE)
assert _PRE_WIDE.count('@H@') == 1

_NW_MARK = '<div style="padding:10px 14px;display:flex;flex-direction:column;gap:10px;overflow:hidden;min-height:0">'
_PRE_NW = _ESC_NW[:_ESC_NW.index(_NW_MARK)]
_PRE_NW = _en_sub(_PRE_NW, _REVIEW_PILL, '')
_PRE_NW = _re.sub(r'style="width:640px;height:\d+px"', 'style="width:640px;height:@H@px"', _PRE_NW)
assert _PRE_NW.count('@H@') == 1

_NP_MARK = '<div style="padding:0 10px 6px;display:flex;align-items:center;gap:6px;flex:none;font-size:11.5px'
_PRE_NP = _ESC_NP[:_ESC_NP.index(_NP_MARK)]
_PRE_NP = _re.sub(r'<div class="app uni has-side" style="height:\d+px">', '<div class="app uni has-side" style="height:@H@px">', _PRE_NP)
assert _PRE_NP.count('@H@') == 1
# Review is the active tab, so it takes the last visible slot and Inbox goes behind the ⋯ (the strip keeps the active tab visible: crew-tabs-overflow-menu)
_PRE_NP = _en_sub(_PRE_NP, '<span role="tab" aria-selected="false" class="">Inbox</span>', '<span role="tab" aria-selected="true" class="on">Review</span>')
_NP_TAIL = '</aside></main></div></div></div>'

_PROJ = _FOLDER


def _pill(why, label='Planned', margin='margin-left:6px;'):
    return '<span class="cwpv" style="height:16px;%svertical-align:middle;white-space:nowrap" title="%s">%s</span>' % (margin, why, label)


def _chip(name='orbyn-engineering'):
    return '<span class="t10sel">%s%s%s</span>' % (_PROJ, name, _DOWN)


def _fbx(h6, inner):
    return '<div class="fbx">%s%s</div>' % ('<h6>%s</h6>' % h6 if h6 else '', inner)


def _bn(txt, acts='', kind='', ic=_INFO):
    return '<div class="cwbn %s" style="margin:0">%s<span>%s</span>%s</div>' % (kind, ic, txt, ('<span class="acts">%s</span>' % acts) if acts else '')


_LINK_TXT = '<span style="text-decoration:underline;text-underline-offset:2px">Coverage</span>'
_GHOST = '<span class="ghost">%s</span>'
_BTN = '<span class="btn">%s</span>'
_LINK = '<span class="t10r" style="margin-left:0;white-space:nowrap;display:inline-flex;align-items:center;gap:2px">%s</span>'


def _t10(label, big, sub, foot):
    return '<div class="t10c"><span class="t10l">%s</span><span class="t10b">%s</span><span class="t10s">%s</span><span class="t10f">%s</span></div>' % (label, big, sub, foot)


# ======================================================================= 1. the Review tab
_P_QUEUE = _pill('Planned: the Review queue is not in the beta, so no merge is listed here')
_QUEUE_BOX = _fbx('Review queue' + _P_QUEUE, '<p>What reached main, ranked by risk, each with the time you have left to review it. The Review queue is not in the beta, so nothing is listed here.</p>')
_ASOF = '<span class="t10f" style="margin:0;color:var(--t3);font-size:11.5px">As of Sat 7 Nov 2026, 17:00 · last 60 days · 38 merges</span>'
_HEAD = ('<div class="t10hd"><b>Review</b><span class="rtag lo">Sample data</span><span class="rtag lo">This device only</span>'
         '<span class="t10sp">%s</span></div>')
_TILES3 = ('<div class="t10g" style="grid-template-columns:repeat(3,minmax(0,1fr))">'
           + _t10('Confirmed', '3', 'You confirmed them, or you marked the merge', 'Counted · of 38 merges')
           + _t10('Possible', '%s', 'Waiting for you. Not counted until you confirm', 'Found by Crew: a revert, a later fix, a failed check')
           + _t10('Dismissed', '1', 'You said it is not an escape. Final', 'Not counted and not offered again')
           + '</div>')
_TILES3_DASH = ('<div class="t10g" style="grid-template-columns:repeat(3,minmax(0,1fr))">'
                + ''.join('<div class="t10c"><span class="t10l">%s</span><span class="t10b">—</span><span class="t10f">Not shown while the log can’t be read</span></div>' % _l
                          for _l in ('Confirmed', 'Possible', 'Dismissed'))
                + '</div>')
_BN_WAIT = _bn('<b>2 possible escapes wait for you.</b> Crew is not sure. They aren’t counted unless you confirm them.',
               (_GHOST % 'Review possible escapes') + (_BTN % 'Open the escape log'))
_BN_CLEAR = _bn('<b>Nothing waits for you.</b> Every escape Crew found has been decided.', _BTN % 'Open the escape log')
_ERR_BN = _ESC_ERR[_ESC_ERR.index('<div class="cwbn red'):_ESC_ERR.index('Try again</span></span></div>') + len('Try again</span></span></div>')]
_SKEL = _COV_LOAD[_COV_LOAD.index('<div role="status"'):_COV_LOAD.index('</div></div></main>')]
_SKEL = _en_sub(_SKEL, 'Reading review coverage', 'Reading escapes')
_EMPTY = ('<div class="cwstate" style="margin:28px auto 0"><b>No escapes in the last 60 days</b><p>14 merges, and no possible, confirmed or dismissed escape. A revert appears here at once as a possible '
          'escape; so can a later fix or a failed check Crew notices. A merge you mark is confirmed at once.</p><span class="ghost" style="height:28px">Open the escape log</span></div>')


def _review_page(state, narrow=''):
    proj = _chip('orbyn-docs' if state == 'empty' else 'orbyn-engineering')
    head = _HEAD % proj
    sec = '<h5 class="t10h5">Escapes</h5>'
    if state == 'counts':
        body = _ASOF + _TILES3 % '2' + _BN_WAIT
    elif state == 'clear':
        body = _ASOF + _TILES3 % '0' + _BN_CLEAR
    elif state == 'empty':
        body = _EMPTY
    elif state == 'loading':
        body = _SKEL
    else:
        body = _ERR_BN + '<small style="color:var(--t3)">unreadable: the escape log on this device can’t be read</small>' + _TILES3_DASH
    return '<div class="t14pg">' + head + _QUEUE_BOX + sec + body + '</div>'


def _review_wide(state, h):
    return _PRE_WIDE.replace('@H@', str(h)) + _review_page(state) + _END


_R_BUILT = ('Built: the reads it uses, GET /api/crew/escapes (the counts, the window, the as-of time) and GET /api/crew/escapes/possible, and the three pages it opens: the escape log (escape-log), '
            'the possible list (escape-possible) and an escape’s own page (escape-detail), all read the routes in orbyn-engineering #874 (merge ca6379a4). '
            'Not built, and what Engineering builds from this frame: the Review tab (the app’s Crew tabs are Approvals, Trust, Background, Inbox, Flow, Board, Map and Lanes) and this Escapes section, '
            'which is the one way into the log, the possible list and the escape page: nothing opens them in the app today. ')
_R_PLAN = ('Planned: the Review queue (the Planned pill on its box): it is not in the beta, so the Review tab has the Escapes section alone and opens on it. The other frames that draw a Review tab (review-queue and the '
           'escape frames) keep the Planned pill on the tab because they draw the queue or were drawn before this entry. ')
_R_SAMPLE = 'Sample: the project, merges, dates and counts are examples.'

_en_add('entry-crew-review-escapes', 'Review tab: the Escapes section, with possible escapes waiting',
        'The Review tab is the way into the escape log. Its Escapes section reads the log once and shows the three counts apart and never added: 3 confirmed, 2 possible and 1 dismissed, of the 38 merges in the last 60 days, '
        'with the time they were read. Open the escape log opens the log (escape-log); Review possible escapes opens the list of escapes Crew is not sure of (escape-possible), where Confirm and Dismiss are, and an escape’s page '
        'opens from either list. When possible escapes wait, the line says how many and that they are not counted until you confirm them. There is no rate: the log carries none (it comes with the report, Planned, on the log). '
        'The project chip is the log’s: with several projects it picks one, with one it is a plain label. Nothing here sends a write. ' + _R_BUILT + _R_PLAN + _R_SAMPLE,
        _review_wide('counts', 560))
_en_add('entry-crew-review-escapes-clear', 'Review tab: the Escapes section, nothing waiting',
        'The same section when the log holds no possible escape: the Possible tile reads 0, which is a real zero (the log measured it), and the line says nothing waits for you. Review possible escapes is not drawn, '
        'because there is nothing to open; Open the escape log stays, so the log is still one click away. ' + _R_BUILT + _R_SAMPLE,
        _review_wide('clear', 560))
_en_add('entry-crew-review-escapes-empty', 'Review tab: the Escapes section, no escapes yet',
        'With no escape in the window the section says so in one line with the merges it rests on (14), and what will appear and how. It draws no tiles and no rate for a project with nothing to count (as escape-empty does). '
        'Open the escape log stays, because a person may still want the log’s window and project chip. ' + _R_BUILT + _R_SAMPLE,
        _review_wide('empty', 520))
_en_add('entry-crew-review-escapes-loading', 'Review tab: the Escapes section, reading the log',
        'While the log is read the page head, the project and the Review queue box are drawn at once, and three quiet bars stand where the counts will be. The bars are drawn only if the wait lasts longer than 400 ms; '
        '“Reading escapes” is read out at once. Nothing is sent. ' + _R_BUILT + _R_SAMPLE,
        _review_wide('loading', 420))
_en_add('entry-crew-review-escapes-error', 'Review tab: the Escapes section, can’t read the log',
        'If the log can’t be read on this device the service answers 500 “unreadable” and the section says “Can’t read escapes”, with what did not happen: nothing was changed, nothing counted or removed. It fails closed: the tiles show a dash, '
        'never a zero, and neither entry button is drawn, because there is nothing to open. Red is only for the failure; Copy the error and Try again are its two actions, as on the log (escape-error). '
        + _R_BUILT + _R_SAMPLE, _review_wide('error', 520))


def _review_narrow_window(h):
    inner = ('<div style="padding:10px 14px;display:flex;flex-direction:column;gap:10px;overflow:hidden;min-height:0">'
             '<div class="t10hd"><b>Review</b><span class="rtag lo">Sample data</span></div>'
             '<div style="display:flex;gap:6px;flex-wrap:wrap">%s</div>' % _chip()
             + _fbx('Review queue' + _P_QUEUE, '<p>What reached main, ranked by risk. The Review queue is not in the beta, so nothing is listed here.</p>')
             + '<h5 class="t10h5">Escapes</h5>' + _ASOF
             + '<div class="t10g t10two">'
             + _t10('Confirmed', '3', 'Counted · of 38 merges', 'Last 60 days')
             + _t10('Possible', '2', 'Waiting for you. Not counted', 'Dismissed 1, apart')
             + '</div>'
             + _bn('<b>2 possible escapes wait for you.</b> They aren’t counted unless you confirm them.')
             + '<div style="display:flex;gap:6px;flex-wrap:wrap">' + (_GHOST % 'Review possible escapes') + (_BTN % 'Open the escape log') + '</div>'
             + '</div>')
    return _PRE_NW.replace('@H@', str(h)) + inner + _END


_en_add('entry-crew-review-escapes-narrow-window', 'Review tab: the Escapes section in a narrow window (640 px)',
        'Below 1000 px the Escapes section keeps the same two entries and the counts as two tiles (confirmed, then possible with the dismissed count apart), one column, nothing scrolling sideways. The buttons wrap under the line. '
        'The project chip sits on its own row, as on the log. ' + _R_BUILT + _R_PLAN + _R_SAMPLE,
        _review_narrow_window(620))


def _review_narrow_panel(h):
    inner = ('<div style="padding:6px 10px;display:flex;flex-direction:column;gap:8px;overflow:hidden;min-height:0;flex:1">'
             '<div class="t10hd"><b style="font-size:13px">Review</b><span class="rtag lo">Sample data</span></div>'
             + _fbx('Review queue' + _P_QUEUE, '<p>The Review queue is not in the beta, so nothing is listed here.</p>')
             + '<div class="t14card"><b>Escapes: 3 confirmed</b><small>2 possible · 1 dismissed, counted apart. Of 38 merges · last 60 days.</small>'
             + '<small>2 possible escapes wait for you. They aren’t counted unless you confirm them.</small></div>'
             + '<div class="t14r" style="flex-wrap:wrap">' + (_BTN % 'Open the escape log') + (_GHOST % 'Review possible escapes') + '</div>'
             + '<small style="color:var(--t3);font-size:11.5px">The log, the list and an escape’s page open in the panel. The tables and the timeline are behind Open in Crew.</small>'
             + '</div>')
    return _PRE_NP.replace('@H@', str(h)) + inner + _NP_TAIL


_en_add('entry-crew-review-escapes-narrow-panel', 'Review tab: the Escapes section in a 320 px panel',
        'In the side panel the Review view is one column: the Review queue box (Planned), one card with the counts (3 confirmed, then 2 possible and 1 dismissed apart, the merges they rest on, no rate), and the two entries stacked. '
        'Review is the active tab, so it takes a visible slot and Inbox goes behind the ⋯ (the strip always keeps the active tab visible, crew-tabs-overflow-menu). Opening the log shows the panel’s own cards '
        '(escape-narrow-panel); how a person gets back from it to this card is not drawn (an open question for the designer). ' + _R_BUILT + _R_PLAN + _R_SAMPLE,
        _review_narrow_panel(900))


# ======================================================================= 2. Settings > Crew rows
_BTNSTYLE = 'height:26px;font-size:12px;padding:0 10px'
_DISABLED = 'height:26px;font-size:12px;padding:0 10px;opacity:.6'


def _row_open(label):
    return '<span class="ghost" style="%s">%s</span>' % (_BTNSTYLE, label)


_OLD_CAP = ('<div class="setrow"><div><b>Review capacity</b><small>How many High and Medium changes you can have waiting before Crew pauses new Low-priority starts, and whether low-risk batches are sampled. Open Review capacity.</small></div>'
            '<span class="sv">Not set</span></div>')
_OLD_ORA = ('<div class="setrow"><div><b>Independent oracle</b><small>Who writes the answer key (an engine other than the builder) and whether a mutation gate checks that the key can catch a break. Open Independent oracle.</small></div>'
            '<span class="sv">Another engine · gate on</span></div>')
_OLD_BT = ('<div class="setrow"><div><b>Reviewer backtest</b><small>Replay your review lanes and checks on merged pull requests whose outcome is known, to see what each would have caught. Needs a run budget for each engine. Open Reviewer backtest.</small></div>'
           '<span class="sv">Budget not set</span></div>')
_P_ORACLE = _pill('Planned: no code reads or writes the Independent oracle; the Open button is drawn disabled and opens nothing')
_ESC_SMALL = ('Every revert, and every bug found after a merge that you don’t revert, is a possible escape. You confirm it; from a confirmed escape you can ask Crew to propose a check. Nothing runs until you accept it.')


def _esc_row(value):
    return ('<div class="setrow"><div><b>Escapes</b><small>' + _ESC_SMALL + '</small></div>'
            '<span style="display:flex;gap:14px;align-items:center;flex-wrap:wrap">' + value + _row_open('Open Escapes') + '</span></div>')


_V_DEF = '<span class="sv ro">Defaults</span>'
_V_READ = '<span class="sv ro" role="status" style="color:var(--t3)">Reading</span>'
_V_ERR = '<span class="sv ro" role="alert" style="color:var(--red)">Not read</span>'


def _crew_rows(esc_value, narrow=False):
    cap = ('<div class="setrow"><div><b>Review capacity</b><small>How many High and Medium changes you can have waiting before Crew pauses new Low-priority starts, and whether low-risk batches are sampled.</small></div>'
           + _row_open('Open Review capacity') + '</div>')
    ora = ('<div class="setrow"><div><b>Independent oracle</b><small>Who writes the answer key (an engine other than the builder) and whether a mutation gate checks that the key can catch a break.</small></div>'
           '<span style="display:inline-flex;gap:6px;align-items:center">' + _pill('Planned: no code reads or writes the Independent oracle; the Open button is drawn disabled and opens nothing', margin='')
           + '<span class="ghost" style="%s" aria-disabled="true">Open Independent oracle</span></span></div>' % _DISABLED)
    bt = ('<div class="setrow"><div><b>Reviewer backtest</b><small>Replay your review lanes and checks on merged pull requests whose outcome is known, to see what each would have caught. '
          'The live runner is not approved, so a backtest can’t start yet.</small></div>' + _row_open('Open Reviewer backtest') + '</div>')
    rows = cap + _esc_row(esc_value) + ora + bt
    if narrow:
        rows = rows.replace('<div class="setrow">', '<div class="setrow" style="grid-template-columns:minmax(0,1fr)">')
        rows = rows.replace('<span style="display:flex;gap:14px;align-items:center;flex-wrap:wrap">', '<span style="display:flex;gap:14px;align-items:center;flex-wrap:wrap;justify-self:start">')
        rows = rows.replace('<span style="display:inline-flex;gap:6px;align-items:center">', '<span style="display:inline-flex;gap:6px;align-items:center;justify-self:start">')
        rows = rows.replace('<span class="ghost" style="', '<span class="ghost" style="justify-self:start;')
    return rows


# settings-crew, in place: the three rows become the four rows the app has or will have
_k = _en_idx('settings-crew')
_g, _i, _t, _d, _h = SECTIONS[_k]
if 'Open Escapes' not in _h:
    _h = _en_sub(_h, _OLD_CAP + _OLD_ORA + _OLD_BT, _crew_rows(_V_DEF))
    _d = _en_sub(_d, 'A Review capacity row opens Settings › Crew › Review capacity (Not set by default). An Independent oracle row opens Settings › Crew › Independent oracle. '
                     'A Reviewer backtest row opens Settings › Crew › Reviewer backtest (Budget not set by default).',
                 'Four rows open pages of their own, each with an Open button and no value drawn from a project. Review capacity opens Settings › Crew › Review capacity: built (orbyn-engineering #874 draws this row with its Open button '
                 'and no value, because that page picks its own project, so “Not set” is gone). Escapes opens Settings › Crew › Escapes (escape-settings), which reads this device’s thresholds and shows their defaults: '
                 'the row shows “Defaults” and Open Escapes; reading and can’t read are entry-crew-settings-escapes-reading and -error. Independent oracle is Planned: no code reads or writes it, so the Open button is drawn disabled '
                 'beside the Planned pill and its old value (“Another engine · gate on”) is gone, because nothing stores it. Reviewer backtest opens Settings › Crew › Reviewer backtest (entry-crew-backtest-page); its old value '
                 '(“Budget not set”) is gone, because no read gives the budgets, and its line says the live runner is not approved. Not built yet, and what Engineering builds from the entry-crew-* frames: the Escapes row and the '
                 'Reviewer backtest row and its page; with Crew Preview off the Crew category is not drawn at all. In the narrow window the rows stack (entry-crew-settings-narrow-window).')
    SECTIONS[_k] = (_g, _i, _t, _d, _h)
    _EN['changed'].append('settings-crew')


_WP_IDS = ('settings-crew-worker-provider', 'settings-crew-worker-provider-any', 'settings-crew-worker-provider-narrow', 'settings-crew-worker-provider-saving',
           'settings-crew-worker-provider-error', 'settings-crew-worker-provider-error-narrow')
_WP_RE = _re.compile(r'<div class="setrow"[^>]*><div><b>Review capacity</b>.*?<b>Reviewer backtest</b>.*?Budget not set</span></div>', _re.S)
for _id in _WP_IDS:
    _k = _en_idx(_id)
    _g, _i, _t, _d, _h = SECTIONS[_k]
    if 'Open Escapes' in _h:
        continue
    _m = _WP_RE.findall(_h)
    assert len(_m) == 1 and 'Daily digest' not in _m[0] and _m[0].count('<div class="setrow"') == 3, (_id, len(_m))
    _nar = 'width:640px' in _h
    _h = _h.replace(_m[0], _crew_rows(_V_DEF, narrow=_nar))
    _h = _re.sub(r'(<div class="app uni has-side collapsed" style="(?:width:640px;)?height:)(\d+)px', lambda m: m.group(1) + str(int(m.group(2)) + (120 if _nar else 64)) + 'px', _h, count=1)
    _d = _d + ' The Review capacity, Escapes, Independent oracle and Reviewer backtest rows are drawn as in settings-crew.'
    SECTIONS[_k] = (_g, _i, _t, _d, _h)
    _EN['changed'].append(_id)


def _settings_state(esc_value):
    h = _en_html('settings-crew')
    return _en_sub(h, _esc_row(_V_DEF), _esc_row(esc_value))


_SET_COMMON = ('Built: nothing in this row yet; Engineering builds the Escapes row (orbyn-engineering #874 built the Review capacity row beside it, which has the same Open button). The page it opens is escape-settings, '
               'already read from GET /api/crew/escapes/thresholds, read only: editing the constants is Planned there. The row reads the same route for its value: “Defaults” while no person’s values are stored '
               '(none can be stored yet, so no other value is drawn). Sample: engines, projects and counts are examples. ')
_en_add('entry-crew-settings-escapes-reading', 'Settings › Crew: the Escapes row while it reads its value',
        'While the thresholds are read the value reads “Reading”, in a quiet colour, and is read out at once as a status. The Open Escapes button works at once: the page it opens reads on its own, and opening sends nothing. '
        + _SET_COMMON, _settings_state(_V_READ))
_en_add('entry-crew-settings-escapes-error', 'Settings › Crew: the Escapes row when its value can’t be read',
        'If the thresholds can’t be read the value reads “Not read”, in red, and is announced as an alert; it never shows a made-up default. The Open Escapes button still works: the page it opens shows its own error and its Try again. '
        'Nothing else on the row changes. ' + _SET_COMMON, _settings_state(_V_ERR))


def _narrow_settings(h):
    full = _en_html('settings-crew')
    rows = full[full.index('<div class="cwdlgx">'):]
    rows = _re.sub(r'<div class="setrow( sub)?">', lambda m: '<div class="setrow%s" style="grid-template-columns:minmax(0,1fr)">' % (m.group(1) or ''), rows)
    rows = rows.replace('<span class="sv">', '<span class="sv" style="justify-self:start">').replace('<span class="sv ro">', '<span class="sv ro" style="justify-self:start">')
    rows = rows.replace('<span style="display:flex;gap:14px;align-items:center;flex-wrap:wrap">', '<span style="display:flex;gap:14px;align-items:center;flex-wrap:wrap;justify-self:start">')
    rows = rows.replace('<span style="display:inline-flex;gap:6px;align-items:center">', '<span style="display:inline-flex;gap:6px;align-items:center;justify-self:start">')
    rows = rows.replace('<span class="ghost" style="', '<span class="ghost" style="justify-self:start;')
    pre = _CAP_NARROW[:_CAP_NARROW.index('<div class="cwsheet"')]
    pre = _re.sub(r'style="width:640px;height:\d+px"', 'style="width:640px;height:%dpx"' % h, pre)
    head = '<div class="cwsheet" style="margin-top:44px;padding:14px"><h3 style="margin:0;font-size:16px;font-weight:500;color:var(--t1)">Crew<span class="cwpv">Preview</span></h3>'
    # rows ends with the closing of cwdlgx, cwsheet, split, main, ebody, app, stage: the same tail as the wide page
    return pre + head + rows


_en_add('entry-crew-settings-narrow-window', 'Settings › Crew in a narrow window (640 px): the four entry rows',
        'Below 640 px the settings list is behind the sidebar toggle and each row is one column: the title and its sentence, then its value and Open button under them, at their own width. The four rows are Review capacity, '
        'Escapes, Independent oracle (Planned, the button drawn disabled) and Reviewer backtest. Nothing scrolls sideways. ' + _SET_COMMON, _narrow_settings(1900))


# ======================================================================= 3. the Coverage links
_COV_LINK_PLAN = ('The coverage map is the existing capacity-coverage frame, not redrawn; it reads GET /api/crew/capacity/coverage and has no entry in the app today (it opens only by its Preview hash). '
                  'Where it was reached from decides its back: from this link its way back is the page the person came from. Not built: this link, which Engineering builds. Sample data: the project, areas and counts are examples. ')
_CAP_ROW_OLD = '<span class="sv ro">Recorded at merge</span></div></div><div class="fbx"><h6>What the limit does and doesn’t do</h6>'
_COV_A = '<span style="display:flex;gap:14px;align-items:center;flex-wrap:wrap"><span class="sv ro">Recorded at merge</span>' + (_LINK % (_LINK_TXT + _RIGHT)) + '</span>'
_cap_wide = _en_sub(_CAP_SAVED, '<span class="sv ro">Recorded at merge</span></div>', _COV_A + '</div>')
_en_add('entry-crew-coverage-link-capacity', 'Settings › Crew › Review capacity: the Coverage link',
        'On the Review coverage row the sentence says what is recorded, the value says it is recorded at merge, and a Coverage link opens the coverage map. The link is on the row because the map counts the lines the row records. '
        'Everything else on the sheet is the saved-limit sheet (capacity-settings-saved-off); the other states of the sheet (unset, paused, loading, error, no plan) carry the same link on the same row. ' + _COV_LINK_PLAN, _cap_wide)

_cap_narrow = _CAP_SAVED
_NAR_PRE = _CAP_NARROW[:_CAP_NARROW.index('<div class="cwsheet"')]
_NAR_PRE = _re.sub(r'style="width:640px;height:\d+px"', 'style="width:640px;height:820px"', _NAR_PRE)
_sheet = _CAP_SAVED[_CAP_SAVED.index('<div class="cwsheet"'):]
_sheet = _sheet.replace('<div class="cwsheet" style="max-width:760px;margin-top:44px">', '<div class="cwsheet" style="margin-top:44px;padding:14px">', 1)
assert 'padding:14px' in _sheet
_sheet = _re.sub(r'<div class="setrow">', '<div class="setrow" style="grid-template-columns:minmax(0,1fr)">', _sheet)
_sheet = _en_sub(_sheet, '<span class="sv ro">Recorded at merge</span></div>', _COV_A + '</div>')
_sheet = _sheet.replace('<span class="sv">', '<span class="sv" style="justify-self:start">').replace('<span class="sv ro">', '<span class="sv ro" style="justify-self:start">')
_sheet = _sheet.replace('<span style="display:flex;gap:14px;align-items:center;flex-wrap:wrap">', '<span style="display:flex;gap:14px;align-items:center;flex-wrap:wrap;justify-self:start">')
_sheet = _sheet.replace('<span style="display:inline-flex;gap:6px;align-items:center">', '<span style="display:inline-flex;gap:6px;align-items:center;justify-self:start">')
_en_add('entry-crew-coverage-link-capacity-narrow', 'Settings › Crew › Review capacity: the Coverage link in a narrow window (640 px)',
        'In a 640 px window the row is one column and the value and the Coverage link sit side by side under its sentence, wrapping if they must. ' + _COV_LINK_PLAN,
        _NAR_PRE + _sheet)


def _log_link(narrow):
    s = _ESC_LOG
    s = _en_sub(s, _REVIEW_PILL, '')
    s = _en_sub(s, '<div class="flcr"><span>Dashboard</span>', '<div class="flcr"><span>Review</span>')
    s = _en_sub(s, '<span class="t10sp"><span class="t10sel">', '<span class="t10sp">' + (_LINK % (_LINK_TXT + _RIGHT)) + '<span class="t10sel">')
    return s


_LOG_LINK_PLAN = ('The log is the existing escape-log frame, with the Coverage link added to its head and its breadcrumb reading Review › Escape log (the frame that opens it from the Dashboard reads Dashboard › Escape log). '
                  'The link sits before the project chip, so it never moves when the window picker changes; it opens the coverage map for the same project (capacity-coverage, not redrawn). '
                  'Not built: this link, which Engineering builds; the log itself is built. Sample data: the project, merges, dates and counts are examples. ')
_en_add('entry-crew-coverage-link-log', 'Escape log: the Coverage link in the header',
        'The escape log’s header gains a Coverage link next to the project chip: the log says which merges got past review, and the coverage map says which lines no person has read, so each is one step from the other. ' + _LOG_LINK_PLAN,
        _log_link(False))


def _log_link_nw():
    s = _ESC_NW
    s = _en_sub(s, _REVIEW_PILL, '')
    s = _en_sub(s, '<div style="display:flex;gap:6px;flex-wrap:wrap"><span class="t10sel">',
                '<div style="display:flex;gap:6px;flex-wrap:wrap;align-items:center"><span class="t10sel">')
    s = _en_sub(s, '<span class="cwseg"><span>30 days</span>', (_LINK % (_LINK_TXT + _RIGHT)) + '<span class="cwseg"><span>30 days</span>')
    return s


_en_add('entry-crew-coverage-link-log-narrow-window', 'Escape log: the Coverage link in a narrow window (640 px)',
        'In a 640 px window the link joins the project chip and the window picker on their row and wraps with them. ' + _LOG_LINK_PLAN.replace('and its breadcrumb reading Review › Escape log (the frame that opens it from the Dashboard reads Dashboard › Escape log)', 'and no breadcrumb (as in escape-narrow-window)'),
        _log_link_nw())


def _log_link_np():
    s = _ESC_NP
    s = _en_sub(s, _NP_MARK, _NP_MARK)  # existing, asserted once
    # the log in the panel: Review is the active tab (no Planned line), the Coverage link sits under the title
    start = s.index(_NP_MARK)
    end = s.index('<div style="padding:6px 10px;display:flex;flex-direction:column;gap:8px;overflow:hidden;min-height:0;flex:1">')
    s = s[:start] + s[end:]
    s = _en_sub(s, '<span role="tab" aria-selected="false" class="">Inbox</span>', '<span role="tab" aria-selected="true" class="on">Review</span>')
    s = _en_sub(s, '<div class="t10hd"><b style="font-size:13px">Escape log</b><span class="rtag lo">Sample data</span></div>',
                '<div class="t10hd"><b style="font-size:13px">Escape log</b><span class="rtag lo">Sample data</span></div><div style="display:flex">' + (_LINK % (_LINK_TXT + _RIGHT)) + '</div>')
    return s


_en_add('entry-crew-coverage-link-log-narrow-panel', 'Escape log: the Coverage link in a 320 px panel',
        'In the side panel the link sits on its own line under the log’s title, above the counts card. Review is the active tab, so it takes a visible slot and Inbox goes behind the ⋯. '
        + _LOG_LINK_PLAN.replace('and its breadcrumb reading Review › Escape log (the frame that opens it from the Dashboard reads Dashboard › Escape log)', 'and no breadcrumb (as in escape-narrow-panel)'),
        _log_link_np())


# ======================================================================= 4. the Reviewer backtest page
_BT_PRE = _BT_SET[:_BT_SET.index('<div class="cwsheet"')]
_BT_PRE = _re.sub(r'<div class="app uni has-side collapsed" style="height:\d+px">', '<div class="app uni has-side collapsed" style="height:@H@px">', _BT_PRE)
assert _BT_PRE.count('@H@') == 1
_BT_NPRE = _CAP_NARROW[:_CAP_NARROW.index('<div class="cwsheet"')]
_BT_NPRE = _re.sub(r'style="width:640px;height:\d+px"', 'style="width:640px;height:@H@px"', _BT_NPRE)
assert _BT_NPRE.count('@H@') == 1
_BT_TELLS = _BT_SET[_BT_SET.index('<div class="fbx"><h6>What this tells you, and what it doesn’t</h6>'):]
_BT_TELLS = _BT_TELLS[:_BT_TELLS.index('</p></div>') + len('</p></div>')]
_BT_NOTE = _BT_SET[_BT_SET.index('<p class="t11n"'):_BT_SET.index('</p>', _BT_SET.index('<p class="t11n"')) + 4]

_P_LANES = _pill('Planned: the app has no read of the reviewer-backtest lanes, their engines or their models')
_P_BUDGET = _pill('Planned: the app has no read of the per-engine token budgets (orbyn-engineering #760 is pending)')
_P_LAST = _pill('Planned: the app has no read of past runs, so it can’t name the last backtest or open its report from here')
_BT_INTRO = ('Which of your review lanes, and which engines, would have caught the changes that later turned out wrong in this repo? A backtest replays them on your own history and shows the counts.')
_NOT_APPROVED = ('<b>The live runner is not approved.</b> A backtest can’t start: the service refuses a start until a live replay engine is connected. You can see what one would replay.')


def _bt_row(title, small, value, narrow, pill=''):
    st = ' style="grid-template-columns:minmax(0,1fr)"' if narrow else ''
    return '<div class="setrow"%s><div><b>%s%s</b><small>%s</small></div>%s</div>' % (st, title, pill, small, value)


def _bt_sheet(state, narrow):
    ro = lambda t: '<span class="sv ro">%s</span>' % t
    est_btn = _row_open('Open the estimate')
    eligible, outcomes_val = '64 pull requests', 'Measured'
    rows = ''
    note = _bn(_NOT_APPROVED, '', '')
    extra = ''
    if state == 'not-measured':
        outcomes_val = 'Not measured'
    if state == 'no-history':
        eligible = 'None yet'
        est_btn = '<span class="ghost" style="%s" aria-disabled="true" title="No merged pull request is old enough to replay yet">Open the estimate</span>' % _DISABLED
    if state == 'running':
        note = ''
        extra = _bn('<b>A backtest is running.</b> Only one runs at a time: it finishes by itself, or a person stops it on its report.', _GHOST % 'Open the running backtest')
    if state in ('loading', 'error'):
        body = _SKEL.replace('Reading escapes', 'Reading the backtest estimate') if state == 'loading' else (
            _ERR_BN.replace('Can’t read escapes. The escape log on this device can’t be read, so nothing is shown. Nothing was changed, and no escape was counted or removed.',
                            'Can’t read the estimate. The estimate for this project can’t be read, so nothing is shown. Nothing was changed and no backtest was started.')
            + '<small style="color:var(--t3)">unreadable: the backtest estimate can’t be read on this device</small>')
        return ('<h3 style="margin:0;font-size:16px;font-weight:500;color:var(--t1)">Crew › Reviewer backtest<span class="cwpv">Preview</span></h3>'
                '<p style="margin:0;color:var(--t3);font-size:12.5px;line-height:1.5">' + _BT_INTRO + '</p>' + note + body)
    outcomes_small = ('Each lane is scored against the escapes it could have caught, from this project’s escape log.' if outcomes_val == 'Measured'
                      else 'This project’s escape log can’t say, so the report shows finding counts only, never a zero.')
    pr_small = ('Merged pull requests from the last 180 days that are 30 days old or more, so a revert or a fix has had time to happen. A pull request counts as escaped only when its escape is confirmed; '
                'a revert alone is a possible escape and is not counted.')
    if state == 'no-history':
        pr_small = 'No merged pull requests are 30 days old or more yet. ' + pr_small
    rows += _bt_row('What it replays', 'The review lanes and the repo’s checks, on merged pull requests whose outcome is known. Never the builder: building isn’t repeatable, so a replay of it would measure nothing.', ro('Reviews and checks'), narrow)
    rows += _bt_row('Which pull requests', pr_small, ro(eligible), narrow)
    rows += _bt_row('Outcomes', outcomes_small, ro(outcomes_val), narrow)
    rows += _bt_row('Which lanes', 'Every review lane in the repo’s lane rules, and the checks. The app has no read of the lanes, their engines or their models, so none is listed.', ro('Not shown'), narrow, _P_LANES)
    rows += _bt_row('Run budget', 'Each engine has a budget in its own unit, never added up. The app has no read of the budgets, so none is shown.', ro('Not shown'), narrow, _P_BUDGET)
    rows += _bt_row('Estimate', 'What a backtest would replay, before anything starts. Reads only: nothing runs and nothing is stored.', est_btn, narrow)
    if state == 'last-finished':
        last = _bt_row('Last backtest', 'Sat 7 Nov · 64 pull requests · 9 confirmed escapes. It used 1.28M tokens of claude and 396k tokens of opencode.', _row_open('Open the report'), narrow, _P_LAST)
    elif state == 'last-stopped':
        last = _bt_row('Last backtest', 'Sat 7 Nov · stopped, a partial result: the token budget was spent for claude. It used 1.5M tokens of claude.', _row_open('Open the partial report'), narrow, _P_LAST)
    else:
        last = _bt_row('Last backtest', 'None is shown. The app can open a backtest it is given by its id: a running one is offered in a banner at the top of this page.', ro('Not shown'), narrow, _P_LAST)
    rows += last
    return ('<h3 style="margin:0;font-size:16px;font-weight:500;color:var(--t1)">Crew › Reviewer backtest<span class="cwpv">Preview</span></h3>'
            '<p style="margin:0;color:var(--t3);font-size:12.5px;line-height:1.5">' + _BT_INTRO + '</p>' + note + extra
            + '<div class="cwdlgx">' + rows + '</div>' + _BT_TELLS + '<div class="t13row"><span class="t13mk">Sample data</span></div>' + _BT_NOTE)


def _bt_frame(state, h, narrow=False):
    chip = '<div style="display:flex;justify-content:flex-end">' + _chip() + '</div>'
    if narrow:
        pre = _BT_NPRE.replace('@H@', str(h)) + '<div class="cwsheet" style="margin-top:44px;padding:14px">'
    else:
        pre = _BT_PRE.replace('@H@', str(h)) + '<div class="cwsheet" style="max-width:760px;margin-top:44px">'
    sheet = _bt_sheet(state, narrow)
    # the project chip, right under the title line, as the estimate frame has it
    sheet = _en_sub(sheet, '<span class="cwpv">Preview</span></h3>', '<span class="cwpv">Preview</span></h3>' + chip)
    return pre + sheet + _END_SHEET


_BT_PLAN = ('Built: the two reads the page uses, GET /api/crew/backtest/estimate (by project: the merged pull requests a backtest may replay, the window, whether outcomes can be measured, and the run in progress) and, '
            'for a run it has an id for, GET /api/crew/backtest/{id}/report; the estimate (backtest-estimate), the report (backtest-report) and the stopped report (backtest-stopped) are built on them (orbyn-engineering, Preview). '
            'Not built, and what Engineering builds from this frame: this page, which the Reviewer backtest row opens, and the entry from the page to those three. The estimate page’s own Settings button, drawn disabled today, returns here. '
            'Planned (a pill each): the lane list and each lane’s engine and model, the budget of each engine (no read gives them: #760 is pending, so none is drawn), and the last backtest (no read lists past runs). '
            'The live runner is not approved: the service refuses a start, no screen sends one, and the page says so in plain words; nothing here starts, stops or changes a backtest. Sample: the project, pull requests, dates and tokens are examples. ')

_en_add('entry-crew-backtest-page', 'Settings › Crew › Reviewer backtest: the page',
        'The page the Reviewer backtest row opens. It says plainly at the top that the live runner is not approved and a backtest can’t start. Below, the rows: what a backtest replays (fixed text), which pull requests it may replay '
        '(from the estimate: 64 merged pull requests 30 days old or more, in the last 180 days), whether outcomes are measured (from the escape log), the lane list and the run budget (both Planned and not shown), '
        'the estimate (Open the estimate opens backtest-estimate, which reads and starts nothing) and the last backtest (Planned, not shown). The two limits of what a backtest tells you are the box at the foot. '
        + _BT_PLAN, _bt_frame('idle', 1000))
_en_add('entry-crew-backtest-page-not-measured', 'Settings › Crew › Reviewer backtest: outcomes can’t be measured',
        'When the project’s escape log can’t say, the Outcomes row reads Not measured and says the report will show finding counts only, never a zero. The rest of the page is unchanged. ' + _BT_PLAN, _bt_frame('not-measured', 1000))
_en_add('entry-crew-backtest-page-no-history', 'Settings › Crew › Reviewer backtest: no pull request old enough yet',
        'When no merged pull request is 30 days old or more yet, the row says none yet and says why, and Open the estimate is drawn disabled with its reason (“No merged pull request is old enough to replay yet”), '
        'as the estimate’s own button is. ' + _BT_PLAN, _bt_frame('no-history', 1000))
_en_add('entry-crew-backtest-page-running', 'Settings › Crew › Reviewer backtest: a backtest is running',
        'When the estimate says a run is in progress, a banner under the intro says so, that only one runs at a time and that it finishes by itself or a person stops it on its report, and Open the running backtest opens that run’s report '
        '(backtest-report, with the run’s id; a person stops it there). The not-approved line is not drawn here: a run exists, so a runner does. This state can’t occur until a runner is approved; it is drawn because the report already exists '
        'and needs its entry. ' + _BT_PLAN, _bt_frame('running', 1060))
_en_add('entry-crew-backtest-page-last-finished', 'Settings › Crew › Reviewer backtest: the last backtest, finished (Planned)',
        'Where a finished backtest’s report would open from: the Last backtest row names the run (its date, pull requests, confirmed escapes and the tokens it used, each engine in its own unit, never added) and Open the report opens it '
        '(backtest-report). Planned: no read lists past runs, so the app can’t name the last one; this row is drawn so the entry has a place, and shows “Not shown” until the read exists. ' + _BT_PLAN, _bt_frame('last-finished', 1000))
_en_add('entry-crew-backtest-page-last-stopped', 'Settings › Crew › Reviewer backtest: the last backtest, stopped (Planned)',
        'Where a stopped backtest’s partial report would open from: the Last backtest row says it stopped and why, in the service’s words (“the token budget was spent for claude”), and Open the partial report opens it '
        '(backtest-stopped). Planned for the same reason: no read lists past runs. ' + _BT_PLAN, _bt_frame('last-stopped', 1000))
_en_add('entry-crew-backtest-page-loading', 'Settings › Crew › Reviewer backtest: reading the estimate',
        'While the estimate is read the page’s title, intro and the not-approved line are drawn at once, with three quiet bars where the rows will be. The bars are drawn only if the wait lasts longer than 400 ms; '
        '“Reading the backtest estimate” is read out at once. Nothing is sent. ' + _BT_PLAN, _bt_frame('loading', 780))
_en_add('entry-crew-backtest-page-error', 'Settings › Crew › Reviewer backtest: can’t read the estimate',
        'If the estimate can’t be read the page says “Can’t read the estimate”, with what did not happen: nothing was changed and no backtest was started. It fails closed: no row is drawn from old numbers. '
        'Red is only for the failure; Copy the error and Try again are its two actions. ' + _BT_PLAN, _bt_frame('error', 780))
_en_add('entry-crew-backtest-page-narrow-window', 'Settings › Crew › Reviewer backtest in a narrow window (640 px)',
        'Below 640 px the settings list is behind the sidebar toggle and each row is one column: the title with its Planned pill, the sentence, then the value or button under it. The project chip sits under the title. ' + _BT_PLAN,
        _bt_frame('idle', 1260, narrow=True))

print('crew entry points: new %d: %s ; changed %d: %s' % (len(_EN['new']), ', '.join(_EN['new']), len(_EN['changed']), ', '.join(_EN['changed'])))
