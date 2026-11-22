"""Crew reviewer backtest: no stop sentence where no run can be stopped, and the two narrow report frames show only what the report serves (read-only against orbyn-dev/orbyn-engineering origin/main).
Executed by crew.py (exec in its namespace, after fix_crew_backtest_pass.py, before build()). Idempotent: crew.py rebuilds from its sources, every replacement asserts what it replaces and how often. Alone: `python3 kit/fix_crew_backtest_narrow.py`.

Code read: web/src/features/crew/backtest/live/{LiveReport,LivePage,model}.tsx|ts and web/mock/backtest.ts (the run fixture). There is no live lane runner and the web has no Stop, so the running banner must not promise one (Eng fixes the app copy).
The report serves per lane: lane, engine, model, state, tokens used, outcome, findings raised, unresolved escapes (scored lanes), the score (escapes caught n of N with recall from 5, findings matched n of N with precision from 10); per run: state, day,
  the project and the tokens per engine. It does NOT serve: pull requests replayed (run or lane), the window, a vendor, a display name for an engine or model, a Checks lane, the escapes one by one.

Changes: entry-crew-backtest-page-running (banner and description) and backtest-running (box) lose the stop sentence; backtest-narrow-panel and backtest-narrow-window are redrawn from the served fields (ids as the service has them; no PR count, vendor or Checks card).
"""
import os as _os
import re as _re

if 'SECTIONS' not in globals():
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_BN = []


def _bn_idx(id_):
    for _k, _s in enumerate(SECTIONS):
        if _s[1] == id_:
            return _k
    raise AssertionError(('fix_crew_backtest_narrow: no section', id_))


def _bn_sub(s, old, new, count=1):
    assert s.count(old) == count, ('fix_crew_backtest_narrow: replace', s.count(old), count, old[:90])
    return s.replace(old, new)


def _bn_set(id_, desc=None, html=None):
    k = _bn_idx(id_)
    g, i, t, d, s = SECTIONS[k]
    SECTIONS[k] = (g, i, t, d if desc is None else desc, s if html is None else html)
    _BN.append(id_)


# ---------------------------------------------------------------- 1. the stop sentence
_k = _bn_idx('entry-crew-backtest-page-running')
_d, _s = SECTIONS[_k][3], SECTIONS[_k][4]
_d = _bn_sub(_d, 'that it finishes by itself or a person stops it on its report, and', 'and that it finishes by itself, and')
_d = _bn_sub(_d, '(backtest-report, with the run’s id; a person stops it there)', '(backtest-report, with the run’s id; no screen stops a run, and no live runner is approved)')
_s = _bn_sub(_s, 'it finishes by itself, or a person stops it on its report.', 'it finishes by itself.')
_bn_set('entry-crew-backtest-page-running', _d, _s)

_k = _bn_idx('backtest-running')
_s = _bn_sub(SECTIONS[_k][4], 'labelled Partial, if you stop it.', 'labelled Partial.')
_s = _bn_sub(_s, 'Crew shows the report when every lane is done, or the part that was replayed, labelled Partial.', 'Crew shows the report when every lane is done.')
_bn_set('backtest-running', None, _s)

# ---------------------------------------------------------------- 2. the narrow report frames
_NOTE = '<span style="color:var(--t3);font-size:11.5px">%s</span>'
_PLAN = ('<span class="cwpv" style="height:16px;margin-left:0;flex:none;white-space:nowrap" title="Planned: the report route does not serve how many pull requests each lane replayed">Planned</span>')


def _card(title, lines, chips=''):
    return '<div class="t14card"><b>%s</b>%s%s</div>' % (title, chips, ''.join('<small>%s</small>' % l for l in lines))


_LANES = [
    ('correctness · claude · sonnet-5-5', 'Done', ['Escapes caught: 6 of 9 · recall 66%', 'Findings raised: 21 · 2 unresolved', 'Matched an escape: 6 of 21 · precision 28%']),
    ('correctness · codex · gpt-5-5', 'Done', ['Escapes caught: 5 of 9 · recall 55%', 'Findings raised: 17 · 0 unresolved', 'Matched an escape: 5 of 17 · precision 29%']),
    ('security · opencode · deepseek-v4', 'Done', ['Escapes caught: Not measured · the escape log can’t say', 'Findings raised: 9', 'Matched an escape: Not measured · the escape log can’t say']),
]
_SUMMARY = ['Outcomes: the lanes the log could not score show finding counts only', 'Lanes that scored: 2 of 3', 'Used: claude 1.28M tokens · codex 896k · opencode 396k']


def _body(summary_extra, tail):
    cards = _card('Partly measured', _SUMMARY + summary_extra, '<div class=t14r><span class="apchip ">Finished</span><span class="apchip ">Sat 7 Nov</span></div>')
    cards += ''.join(_card(t, l, '<div class=t14r><span class="apchip ">%s</span></div>' % st) for t, st, l in _LANES)
    cards += '<p style="margin:0;display:flex;align-items:center;gap:6px;font-size:11.5px;color:var(--t3);line-height:1.4">%s<span>Replays per lane are not served.</span></p>' % _PLAN
    return cards + tail


def _redo(id_, end, extra, tail):
    k = _bn_idx(id_)
    s = SECTIONS[k][4]
    a = s.index('<div class="t14card">')
    b = s.index(end, a)
    s = s[:a] + _body(extra, tail) + s[b:]
    d = SECTIONS[k][3]
    return s, d


def _height(s, h):
    s, n = _re.subn(r'(<div class="app uni has-side(?: collapsed)?" style=")(?:width:640px;)?(?:height:\d+px)?"', lambda m: m.group(1) + ('width:640px;' if 'collapsed' in m.group(0) else '') + 'height:%dpx"' % h, s, count=1)
    assert n == 1
    return s


_s, _d = _redo('backtest-narrow-panel', '</div></aside>', [], _NOTE % 'It replays reviews and checks, never builders. The full table is behind Open in Crew.')
_s = _height(_s, 860)
_d = _d[_d.index(' Sample: '):]
_d = ('In the side panel the report is one card for the run (the state, the day, how far outcomes were measured, how many lanes scored and the tokens each engine used) and one card per lane with the fields the report serves: its state, the escapes it would have caught, '
      'the findings raised with the unresolved escapes beside them, and the findings that matched an escape; “Not measured” where the escape log can’t say, and “too few for a rate” below a sample. Lanes show as the ids the service has, because no display name is served. '
      'Not shown, because the report does not serve them: how many pull requests were replayed, a vendor, a Checks lane and the escapes one by one (Planned: the replay count). The table is behind Open in Crew. Nothing scrolls sideways.') + _d
_bn_set('backtest-narrow-panel', _d, _s)

_s, _d = _redo('backtest-narrow-window', '</div></div></main>', [], _NOTE % 'It replays reviews and checks, never the builder.')
_s = _height(_s, 900)
_d = _d[_d.index(' Sample: '):]
_d = ('Below 640 px the sidebar is behind the toggle and the report is one column: a card for the run (state, day, outcomes, lanes that scored, tokens per engine) and one card per lane with the fields the report serves, then one line that says it replays reviews and checks, never the builder. '
      'Not shown, because the report does not serve them: how many pull requests were replayed, a vendor, a Checks lane (Planned: the replay count). Lanes show as the ids the service has.') + _d
_bn_set('backtest-narrow-window', _d, _s)

for _i in ('backtest-narrow-panel', 'backtest-narrow-window', 'entry-crew-backtest-page-running', 'backtest-running'):
    _sec = SECTIONS[_bn_idx(_i)]
    assert 'stops it' not in _sec[3] + _sec[4] and 'if you stop it' not in _sec[4], _i
    if _i.startswith('backtest-narrow'):
        assert '64 pull requests replayed' not in _sec[4] and 'DeepSeek V4' not in _sec[4] and '<b>Checks</b>' not in _sec[4], _i

print('crew backtest narrow: changed %d: %s' % (len(_BN), ', '.join(_BN)))
