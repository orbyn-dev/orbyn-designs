"""Crew reviewer backtest: the 16 original backtest-* frames say what the code does now (read-only against orbyn-dev/orbyn-engineering origin/main 0522908d3; the code decides, the frames decide the look).
Executed by crew.py (exec in its namespace, after fix_crew_backtest_lanes.py, before build()), so it reuses SECTIONS. Idempotent: crew.py rebuilds the page from its sources, every replacement asserts the text it
replaces and how often it occurs, and a second run changes nothing. Alone: `python3 kit/fix_crew_backtest_pass.py` (it then execs crew.py's namespace itself).

Code read:
  docs/crew.md "As built (backlog B3 ...)" and "(#760 ...)", docs/crew/backtest-live-lane-runner.md (status: proposal, nothing built; a start is refused, no LaneRunner is installed),
  web/src/features/crew/backtest/live/{LiveEstimate,LiveReport,LivePage,model,screens}.tsx|ts, web/mock/backtest.ts (the run fixtures), crates/orbyn-contracts/src/crew_backtest.rs, #702 escape source, #1041 start-view, #1103 lane kind.
What is built: the app reads GET /api/crew/backtest/estimate and GET /api/crew/backtest/{id}/report on three frames (backtest-estimate, backtest-report, backtest-stopped; the last two are one screen on two runs). The estimate shows the
  eligible pull requests (180 days, 30 days old or more), whether outcomes are measured and the run in progress; its dialog's Start is a disabled Planned button. The report shows the state chip, the day, three cards (Outcomes, Lanes that
  scored, What it used per engine), a four-column lane table (lane, escapes caught, findings raised, findings that matched), the Planned note that replays per lane are not served and the two boxes. A stopped run reads Partial with a banner.
What is NOT built (Planned, or undrawn): per-lane replays and the token estimate (the estimate route serves no tokens, the report no replay count); Run again (the web does not wire it, so it is undrawn, not drawn disabled); any start or
  stop of a live run (the live lane runner is not approved and a start is refused); Continue or Delete on a stopped run (no route); anything split by the builder's vendor, per escape or by cause; setting a lane or a budget.

Changes: backtest-estimate, backtest-report and backtest-stopped are redrawn as the app draws them (title loses "(Planned)", the Planned pill on the title and the Sample data tag go, Run again, Continue and Delete go); the other
13 frames keep their picture and swap the stale "not built in v1" text and pill for what each one truly lacks, apart from three buttons that start or stop a run (Stop in backtest-running, Run again in backtest-low-history, Continue
codex later and Report without codex in backtest-lane-failed); rates are rounded down as the code does (66% not 67%) in the frames that carry them.
"""
import os as _os
import re as _re

if 'SECTIONS' not in globals():
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_BP = {'changed': []}


def _bp_idx(id_):
    for _k, _s in enumerate(SECTIONS):
        if _s[1] == id_:
            return _k
    raise AssertionError(('fix_crew_backtest_pass: no section', id_))


def _bp_sub(s, old, new, count=1):
    assert s.count(old) == count, ('fix_crew_backtest_pass: replace', s.count(old), count, old[:100])
    return s.replace(old, new)


def _bp_set(id_, title=None, desc=None, html=None):
    k = _bp_idx(id_)
    g, i, t, d, s = SECTIONS[k]
    SECTIONS[k] = (g, i, t if title is None else title, d if desc is None else desc, s if html is None else html)
    _BP['changed'].append(id_)


_OLD_PILL = 'Planned: the reviewer backtest is not built in v1'
_OLD_TAIL = ('Planned: the reviewer backtest is not built in v1. The app draws this screen on sample data with every button disabled (“Crew is not connected to this app yet”); '
             'it has no run, budget, replay or report backend, so nothing here is measured or stored.')
_OLD_WINDOWS = ('The history window (180 days), the outcome window (30 days), the thresholds (a recall rate from 5 confirmed escapes, a precision rate from 10 findings) and the budgets are Proposed: '
                'Engineering sets the real ones. ')
_NEW_WINDOWS = ('The history window (180 days), the outcome window (30 days) and the thresholds (a recall rate from 5 confirmed escapes, a precision rate from 10 findings) are the values the service uses; '
                'a budget is the person’s, one per engine in its own unit, and nothing stores one before a first backtest. ')
_ESC = ' Escapes in these numbers are confirmed escapes only:'
_SAMPLE = 'Sample: the repo, pull requests, engines, counts and tokens are examples. '
_SERVICE = ('The service is built behind Preview (the estimate, start, stop and report routes, the store and the escape-log scoring), but the live lane runner is not approved, so a start is refused and no run exists '
            'to measure. The app reads only the estimate and the report (backtest-estimate, backtest-report, backtest-stopped). ')
_DRAWN = 'This screen is drawn on sample data with every button disabled (“Crew is not connected to this app yet”), so nothing here is measured or stored.'

_ALL = ['backtest-settings-unset', 'backtest-settings', 'backtest-estimate', 'backtest-over-budget', 'backtest-running', 'backtest-stopped', 'backtest-report', 'backtest-vendors',
        'backtest-escapes', 'backtest-unmatched', 'backtest-lane-failed', 'backtest-empty', 'backtest-low-history', 'backtest-lane-picker', 'backtest-narrow-panel', 'backtest-narrow-window']
_LIVE = ['backtest-estimate', 'backtest-report', 'backtest-stopped']
_REST = [i for i in _ALL if i not in _LIVE]

# what each frame still lacks in the code (the pill title and the description say the same thing)
_LACKS = {
    'backtest-settings-unset': 'setting a run budget or a lane set is not built: no route sets or edits either, and nothing stores them before a first backtest. The page that is built is entry-crew-backtest-page, which only reads.',
    'backtest-settings': 'setting a budget or a lane set is not built: no route sets or edits either. The page that is built is entry-crew-backtest-page, and its last-backtest rows are entry-crew-backtest-page-last-finished and -last-stopped.',
    'backtest-over-budget': 'the estimate route serves no token figures (4n PR 3), and the app has no refusal against a budget, so no lane can be shown against its budget.',
    'backtest-running': 'no run can be running until the live lane runner is approved. The report route serves a running run’s state, tokens and finding counts, and the app shows them as progress (“This backtest is running”); it does not serve replays per lane or a timeline. Stop is not drawn: the service has a stop that only asks, and no screen wires it.',
    'backtest-vendors': 'no route serves the results split by the builder’s vendor.',
    'backtest-escapes': 'the report serves counts per lane, not which lane caught which escape, so no row per escape can be drawn from it.',
    'backtest-unmatched': 'the report serves a lane’s unmatched count, not its split into causes or examples of findings.',
    'backtest-lane-failed': 'the report serves a failed or stopped lane’s state, tokens and counts, but not why that lane stopped, how many pull requests it replayed or any way to continue it. No route continues a lane, so Continue codex later and Report without codex are not drawn.',
    'backtest-empty': 'the estimate says only that none is old enough (zero eligible). It serves no count of merged pull requests and no age for the oldest, and the built estimate page draws that case itself (entry-crew-backtest-page-no-history).',
    'backtest-low-history': 'the report serves each lane’s counts and “too few for a rate”, but not how many pull requests with a known outcome the repo has, a replay count per lane or which pull request each escape was. Run again is not drawn: the web does not wire it, and the live lane runner is not approved.',
    'backtest-lane-picker': 'no code feeds backtest counts into Add a reviewer; this is a proposal for Products Research.',
    'backtest-narrow-panel': 'the app draws the report in one layout and has no narrow panel for it; this layout is drawn on sample data.',
    'backtest-narrow-window': 'the app draws the report in one layout and has no narrow-window layout for it; this layout is drawn on sample data.',
}
assert sorted(_LACKS) == sorted(_REST)


# ------------------------------------------------------------------------------------------------ pieces for the three built frames
_PL_STYLE = 'height:16px;margin-left:6px;vertical-align:middle;white-space:nowrap'
_PL_REPLAYS = 'Planned: the report route does not serve how many pull requests each lane replayed'
_PL_LANES = ('Planned: the app has no read of the reviewer-backtest lanes, their engines or their models, and the estimate route serves no token figures, so no estimate per lane is shown')
_PL_START = ('Planned: a start needs the lane list (lane, engine, model, review or check) and a token budget per engine, and no route serves the lanes or budgets before a run exists, so the app cannot send a start '
             'without inventing them; the service also refuses a start until a live replay engine is connected (A5)')
_INFO = '<svg class="ic sm" aria-hidden="true"><use href="#i-info"/></svg>'
_DIS = 'opacity:.6'
_BAN_STYLE = 'style="margin:0"'


def _bp_pill(why, style=_PL_STYLE):
    return '<span class="cwpv" style="%s" title="%s">Planned</span>' % (style, why)


def _bp_head(chip, day):
    return ('<div class="t10hd"><span style="color:var(--t3);font-size:12.5px">Dashboard ›</span><b>Reviewer backtest</b><span class="rtag lo">This device only</span>%s'
            '<span style="margin:0;font-size:11.5px;color:var(--t3)">%s</span><span class="t10sp"><span class="t10sel">orbyn-engineering</span><span class="ghost">Settings</span></span></div>' % (chip, day))


def _bp_cards(outcome_note, scored, used):
    rows = ''.join('<span><i>%s</i><b>%s</b></span>' % (e, t) for e, t in used)
    return ('<div class="t10g" style="grid-template-columns:repeat(3,minmax(0,1fr))">'
            '<div class="t10c"><span class="t10l">Outcomes</span><span class="t10b">Partly measured</span><span class="t10s">%s</span></div>'
            '<div class="t10c"><span class="t10l">Lanes that scored</span><span class="t10b">%s</span><span class="t10f">Each lane’s own sample decides whether a rate shows</span></div>'
            '<div class="t10c"><span class="t10l">What it used</span><span class="t10b">Per engine</span><span class="t10s">each in its own unit, never added up</span><div class="t10e">%s</div></div></div>' % (outcome_note, scored, rows))


def _bp_table(rows):
    out = ('<h5 class="t10h5">By lane <span class="t10r" style="text-decoration:none">3 in all</span></h5>'
           '<div class="aptb" style="grid-template-columns:minmax(0,1.6fr) minmax(0,1.1fr) minmax(0,.8fr) minmax(0,1.2fr)">'
           '<div class="h">Lane</div><div class="h">Escapes it would have caught</div><div class="h">Findings raised</div><div class="h">Findings that matched an escape</div>')
    for lane, state, esc, fnd, mat in rows:
        cell = lambda t: '<div><b>%s</b>%s</div>' % (t[0], '<small>%s</small>' % t[1] if t[1] else '')
        out += cell((lane, state)) + cell(esc) + cell(fnd) + cell(mat)
    return out + '</div>'


_BP_TAIL = (
    '<p style="margin:6px 0 0;display:flex;align-items:center;gap:6px;font-size:11.5px;color:var(--t3);line-height:1.4">%s<span>The report route does not serve how many pull requests each lane replayed.</span></p>'
    '<div class="t14two"><div class="fbx"><h6>How to read the columns</h6><p>Escapes it would have caught: of the escapes in the window, how many this lane flagged when replayed. A rate shows from 5 escapes. '
    'Findings that matched an escape: of the findings the lane raised, how many pointed at a change that was later reverted or fixed. A rate shows from 10 findings. A finding that matched no escape is unmatched, never wrong.</p></div>'
    '<div class="fbx"><h6>What this tells you, and what it doesn’t</h6><p>It replays the review lanes and the checks on pull requests that already merged, as they were at merge time, and compares them with what happened next. '
    'It never replays the builder: building isn’t repeatable, so a replay of it would measure nothing. A model’s review can differ from one run to the next, so each replay is one sample, not a promise. '
    'Crew makes no claim that one engine, or one vendor, reviews better. This is what happened on this repo, with the sample under every figure.</p></div></div>') % _bp_pill(_PL_REPLAYS, 'height:16px;margin-left:0;white-space:nowrap;flex:none')

_NM = ('Not measured', 'the escape log can’t say')
_USED_FIN = [('claude', '1.28M tokens'), ('codex', '896k tokens'), ('opencode', '396k tokens')]
_USED_STOP = [('claude', '800k tokens'), ('codex', '896k tokens'), ('opencode', '396k tokens')]
_ROWS_FIN = [
    ('correctness · claude · sonnet-5-5', 'Done', ('6 of 9', 'recall 66%'), ('21', '2 unresolved'), ('6 of 21', 'precision 28%')),
    ('correctness · codex · gpt-5-5', 'Done', ('5 of 9', 'recall 55%'), ('17', '0 unresolved'), ('5 of 17', 'precision 29%')),
    ('security · opencode · deepseek-v4', 'Done', _NM, ('9', ''), _NM),
]
_ROWS_STOP = [
    ('correctness · claude · sonnet-5-5', 'Stopped · partial', ('Not scored', 'the lane stopped'), ('21', ''), ('Not scored', 'no findings were scored')),
    ('correctness · codex · gpt-5-5', 'Done', ('5 of 9', 'recall 55%'), ('17', '0 unresolved'), ('5 of 17', 'precision 29%')),
    ('security · opencode · deepseek-v4', 'Done', _NM, ('9', ''), _NM),
]
_NOTE_PARTLY = 'the lanes the log could not score show finding counts only'


def _bp_inner(chip, day, banner, scored, used, rows):
    return _bp_head(chip, day) + banner + _bp_cards(_NOTE_PARTLY, scored, used) + _bp_table(rows) + _BP_TAIL


def _bp_page(pre, inner, h):
    """The frame as it was, with the t14pg content replaced and the frame height set."""
    k = pre.index('<div class="t14pg">')
    end = '</div></div></main></div></div></div>'
    assert pre.endswith(end), 'frame tail'
    head = pre[:k]
    head, n = _re.subn(r'(<div class="app uni has-side collapsed" style="height:)\d+px', lambda m: '%s%dpx' % (m.group(1), h), head)
    assert n == 1, ('height', n)
    return head + '<div class="t14pg">' + inner + '</div>' + end[len('</div>'):]


def _bp_estimate_inner():
    head = ('<div class="t10hd"><span style="color:var(--t3);font-size:12.5px">Dashboard ›</span><b>Reviewer backtest</b><span class="rtag lo">This device only</span>'
            '<span class="t10sp"><span class="t10sel">orbyn-engineering</span><span class="ghost">Settings</span><span class="btn">Run a backtest</span></span></div>')
    box = ('<div class="fbx"><h6>The last 180 days</h6><p>64 merged pull requests are 30 days old or more. '
           '<b>Outcomes: Measured from the escape log.</b> Each lane is scored against the escapes it could have caught.</p></div>')
    return head + box


def _bp_estimate_dialog():
    foot = ('<div class="ra" style="align-items:center">%s<span style="flex:1"></span><span class="ghost">Cancel</span>'
            '<span class="btn" aria-disabled="true" style="%s">Start the backtest</span></div>') % (_bp_pill(_PL_START, 'height:16px;margin-left:0;white-space:nowrap'), _DIS)
    return ('<div class="cwov" style="align-items:flex-end;padding-bottom:48px"><div><div class="cwdlg" style="width:640px"><h4>Run a reviewer backtest</h4>'
            '<p>Crew would replay the review lanes and the checks on 64 merged pull requests in orbyn-engineering (the last 180 days, 30 days old or more). '
            'It never replays the builder, and nothing is merged, reverted or changed.</p>'
            '<div class="t14opt">%s<span><b>The lanes and the token estimate per engine are not served yet.</b>'
            '<small> The app has no read of your lanes, their engines and models, or of the per-engine token budgets, so no estimate per lane is shown. %s</small></span></div>'
            '%s</div></div></div>') % (_INFO, _bp_pill(_PL_LANES, 'height:16px;margin-left:2px;vertical-align:middle;white-space:nowrap'), foot)


# ------------------------------------------------------------------------------------------------ the three built frames
_GRP_NOTE = ' Sample: the repo, the 64 pull requests, the lanes, the engines and the counts are examples.'

_D_ESTIMATE = (
    'The estimate before a backtest starts, as the app reads it from GET /api/crew/backtest/estimate. The page says how many merged pull requests a backtest may replay (the last 180 days, 30 days old or more), whether outcomes can '
    'be measured from the escape log (Measured, or Not measured with finding counts only and never a zero) and the run in progress, if any (a banner then offers its report). Run a backtest opens a dialog that says what would be '
    'replayed: the review lanes and the checks, never the builder, and nothing is merged, reverted or changed. Built: the page and its dialog; they read the estimate and send and store nothing. Planned, each with a pill: the estimate per '
    'lane and the tokens per engine (the route serves no token figures and the app has no read of the lanes or budgets here, so no row per lane is drawn), and Start the backtest, drawn disabled. The live lane runner is not approved: '
    'the service refuses a start, no screen here starts or stops a run, and this one does not try.' + _GRP_NOTE + ' ' + _NEW_WINDOWS.rstrip())

_D_REPORT = (
    'The report of a finished backtest, as the app reads it from GET /api/crew/backtest/{id}/report for the run the page names. The header shows the run’s state (Finished) and day, the project and Settings. Three cards: Outcomes '
    '(Measured when every lane was scored against the escape log, Partly measured when some lane could not be, as here, and Not measured when none could), Lanes that scored (2 of 3) and What it used, per engine in its own unit and never '
    'added up. By lane, one row each: lane · engine · model, as the ids the service has (no display name is served), and its state; the escapes it would have caught as “n of N” with a recall rate from 5 confirmed escapes, rounded down '
    '(6 of 9 reads 66%); the findings raised, with the confirmed escapes it could not match counted beside them (“2 unresolved”); and the findings that matched an escape, with a precision rate from 10 findings. A lane the escape log '
    'cannot score reads Not measured and never a zero. The page says what a backtest does and doesn’t tell you. Built: all of this, read only; nothing is written on load. Planned, with a pill: how many pull requests each lane replayed '
    '(the report does not serve it). Run again is not drawn: the web does not wire it yet, so it stays undrawn until it does. The live lane runner is not approved, so nothing here starts or stops a run.' + _GRP_NOTE + ' ' + _NEW_WINDOWS.rstrip())

_D_STOPPED = (
    'A stopped backtest, from the same report read. The chip says Partial, and a banner says who stopped it: “You stopped this backtest.” for a stop by the person, or “This backtest stopped.” with the service’s own reason (the token '
    'budget was spent for an engine, or interrupted); either way “The counts below are for the pull requests it replayed and no others.” Each lane keeps its own state: the stopped lane reads Stopped · partial and, with no score, '
    'Not scored (the lane stopped); the others keep their score or Not measured, and Outcomes says how many lanes scored. Built: all of this, read only. Not drawn: Continue and Delete the partial result, because no route continues or '
    'deletes a run (a stop only asks: the run ends before its next replay and keeps what it replayed), and Run again, which the web does not wire. Planned, with a pill: how many pull requests each lane replayed. '
    'The live lane runner is not approved, so no screen starts or stops a run.' + _GRP_NOTE + ' ' + _NEW_WINDOWS.rstrip())


def _bp_do_live():
    banner_stop = ('<div class="cwbn" %s>%s<span><b>You stopped this backtest.</b> The counts below are for the pull requests it replayed and no others.</span></div>' % (_BAN_STYLE, _INFO))
    chip_fin = '<span class="apchip ">Finished</span>'
    chip_stop = '<span class="apchip ">Partial</span>'
    frames = {
        'backtest-estimate': ('Run a reviewer backtest: the estimate before it starts', _D_ESTIMATE, None),
        'backtest-report': ('Reviewer backtest: the report', _D_REPORT, _bp_inner(chip_fin, 'Sat 7 Nov', '', '2 of 3', _USED_FIN, _ROWS_FIN)),
        'backtest-stopped': ('Reviewer backtest: stopped, a partial result', _D_STOPPED, _bp_inner(chip_stop, 'Sat 7 Nov', banner_stop, '1 of 3', _USED_STOP, _ROWS_STOP)),
    }
    heights = {'backtest-estimate': 640, 'backtest-report': 880, 'backtest-stopped': 940}
    for id_, (title, desc, inner) in frames.items():
        k = _bp_idx(id_)
        g, i, t, d, s = SECTIONS[k]
        assert t.endswith(' (Planned)'), (id_, t)
        esc = d[d.index(_ESC):]
        assert esc.count(_ESC) == 1 and d.count(_OLD_TAIL) == 1
        if id_ == 'backtest-estimate':
            body = _bp_page(s, _bp_estimate_inner(), heights[id_])
            body = _bp_sub(body, '</div></div></main></div></div></div>', '</div>' + _bp_estimate_dialog() + '</div></main></div></div></div>')
        else:
            body = _bp_page(s, inner, heights[id_])
        _bp_set(id_, title, desc + esc, body)


_bp_do_live()


# ------------------------------------------------------------------------------------------------ the other 13: text and pill, and the three live-run buttons
_PICTURE = {
    'backtest-running': [('<span class="ghost">Stop the backtest</span>', '')],
    'backtest-low-history': [('<span class="btn">Run again</span>', '')],
    'backtest-lane-failed': [('<span class="ghost">Report without codex</span><span class="btn">Continue codex later</span>', ''),
                             ('It stays in the report as Partial, with just the pull requests it replayed. Continue codex later replays the rest when its weekly limit has reset, and the row is complete again. '
                              'The other lanes don’t run a second time.',
                              'It stays in the report as Stopped, with just the pull requests it replayed, and nothing is counted as a pass or a miss for the rest. The other lanes don’t run a second time.')],
}
_DESC_EDIT = {
    'backtest-running': [('Stop is available throughout. ', '')],
    'backtest-lane-failed': [('The choices are to continue codex when its limit resets, or to report without it. ', 'No choice is drawn: no route continues a lane or reports without one. ')],
}
# rates are rounded down, as the code does (permille 666 reads 66%): frames that still carried the rounded-up figure
_RATES = {
    'backtest-lane-failed': [('recall 67%', 'recall 66%', 1)],
    'backtest-narrow-panel': [('recall 67%', 'recall 66%', 1), ('recall 56%', 'recall 55%', 1)],
    'backtest-narrow-window': [('recall 67%', 'recall 66%', 1), ('recall 56%', 'recall 55%', 1), ('6 of 21 findings matched an escape · precision 29%', '6 of 21 findings matched an escape · precision 28%', 1)],
}


def _bp_do_rest():
    for id_ in _REST:
        k = _bp_idx(id_)
        g, i, t, d, s = SECTIONS[k]
        lack = _LACKS[id_]
        d = _bp_sub(d, _OLD_TAIL, 'Planned: ' + lack + ' ' + _SERVICE + _DRAWN)
        d = _bp_sub(d, _OLD_WINDOWS, _NEW_WINDOWS)
        for old, new in _DESC_EDIT.get(id_, []):
            d = _bp_sub(d, old, new)
        n = s.count(_OLD_PILL)
        assert n >= 1, (id_, 'no pill')
        s = s.replace(_OLD_PILL, 'Planned: ' + lack.split('. ')[0].rstrip('.') + '. Drawn on sample data; the live lane runner is not approved')
        for old, new in _PICTURE.get(id_, []):
            s = _bp_sub(s, old, new)
        for old, new, c in _RATES.get(id_, []):
            s = _bp_sub(s, old, new, c)
        _bp_set(id_, None, d, s)


_bp_do_rest()

# no section keeps the stale wording
for _s in SECTIONS:
    if _s[1] in _ALL:
        assert 'not built in v1' not in _s[3] + _s[4], ('stale wording left', _s[1])
        assert ' (Planned)' not in _s[2] or _s[1] not in _LIVE, _s[1]

print('crew backtest pass: changed %d: %s' % (len(_BP['changed']), ', '.join(_BP['changed'])))
