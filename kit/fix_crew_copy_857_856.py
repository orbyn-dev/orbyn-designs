"""Crew copy that follows two app PRs (orbyn-dev/orbyn-engineering origin/main; the code decides, the frames decide the look).
Executed by crew.py (exec in its namespace, after fix_crew_cursor_reviewer_only.py, before build()), so it reuses SECTIONS. Idempotent: crew.py rebuilds the page from its
sources, every replacement asserts the text it replaces and how often it occurs, a frame already in SECTIONS is not added twice, and a second run changes nothing. Alone:
`python3 kit/fix_crew_copy_857_856.py` (it then execs crew.py's namespace itself).

Code read:
  #857 (fix(web): the escape limit banner follows retention): web/src/features/crew/escape/live/LiveEscapeLog.tsx `LimitBanner`, model.ts `WHY.retention`, check.test.tsx,
    docs/crew/escapes.md. The banner is drawn only when the log's total is 5,000. Its words: "This project holds 5,000 escapes, the limit. To make room for a new escape, the oldest
    dismissed escapes, then the oldest possible ones, are removed. Confirmed escapes and escapes with a check are kept. If every escape is kept, a new one is refused. How many are
    kept now: Not measured." and a Planned pill ("the log read does not say how many escapes are kept or whether room was made"). The 20,000-event limit is not on the read, so
    the banner no longer names it.
  #856 (fix(web): Needs you shows the core's reason after a daily budget stop): web/src/features/crew/needsyou/assemble.ts `backgroundItems`, NeedsYou.tsx (`NeedsRow`: title, source,
    cost line, hint line in the same muted style as the source, one action Open; `NeedsCard`: kind, title, source, cost, hint in the kind style, Open), assemble.test.ts, and the core's
    sentences in crates/orbyn-core/src/crew/settle.rs and background_daily.rs. A daily stop shows the core's sentence as read and a hint; the reset time is the one the sentence ends with,
    as written; with none (budget could not be read or updated) the hint says "No reset time". The lifetime budget stop (needsyou-background) is unchanged.

Changes escape-limit in place (banner, Planned pill, description). Adds 3 frames beside needsyou-background (group "9. Needs you"):
  needsyou-daily-budget-stop, needsyou-daily-budget-stop-narrow, needsyou-daily-budget-stop-no-reset.
"""
import os as _os

if 'SECTIONS' not in globals():
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_CP = {'new': [], 'changed': []}


def _cp_idx(id_):
    for _k, _s in enumerate(SECTIONS):
        if _s[1] == id_:
            return _k
    raise AssertionError(('fix_crew_copy_857_856: no section', id_))


def _cp_has(id_):
    return any(_s[1] == id_ for _s in SECTIONS)


def _cp_sub(s, old, new, count=1):
    assert s.count(old) == count, ('fix_crew_copy_857_856: replace', s.count(old), count, old[:100])
    return s.replace(old, new)


# ======================================================================= 1. escape-limit: the banner follows retention (#857)
_LIM_OLD_TXT = ('This project has reached the 5,000-escape limit. A new escape is not recorded, and Mark as an escape is refused, until room is made. '
                'The same holds at 20,000 audit events. Confirmed escapes are never dropped.')
_LIM_NEW_TXT = ('This project holds 5,000 escapes, the limit. To make room for a new escape, the oldest dismissed escapes, then the oldest possible ones, are removed. '
                'Confirmed escapes and escapes with a check are kept. If every escape is kept, a new one is refused. How many are kept now: Not measured.')
_PL_OLD = 'Planned: pruning the oldest dismissed and possible escapes is not built; the writer refuses instead'
_PL_NEW = 'Planned: the log read does not say how many escapes are kept or whether room was made'
_LIM_D_OLD_END = ' The header has a Settings link beside the project'
_LIM_D_NEW_HEAD = (
    'A project holds at most 5,000 escapes. The banner is drawn only when the log’s total is 5,000, and it follows retention (orbyn-engineering #757), not a plain refusal: '
    'to make room for a new escape the oldest dismissed escapes, then the oldest possible ones, are removed; confirmed escapes and escapes with a check are kept; and if every escape is kept, a new one is refused. '
    'It says so in those words and ends “How many are kept now: Not measured”, with a Planned pill%s: the log read carries the total but no kept count and no retention result, so the number is not measured here. '
    'The 20,000-event limit is not on the read, so the banner does not name it. The counts that are shown are still measured. A read of more than 5,000 escapes for a backtest is the unreadable error, never a shortened list. '
    'Built: the banner and its words (orbyn-engineering #857). Planned: the kept count. Sample data: the repo and the counts are examples.')
_PILL = '<span class="cwpv" style="height:16px;margin-left:6px;vertical-align:middle;white-space:nowrap" title="%s">Planned</span>'

_k = _cp_idx('escape-limit')
_g, _i, _t, _d, _h = SECTIONS[_k]
if _LIM_OLD_TXT in _h:
    _h = _cp_sub(_h, _LIM_OLD_TXT, _LIM_NEW_TXT)
    _h = _cp_sub(_h, _PL_OLD, _PL_NEW)
    _a = _d.index(_LIM_D_OLD_END)
    assert _d.count(_LIM_D_OLD_END) == 1 and _d.startswith('A project holds at most 5,000 escapes and 20,000 events.')
    _d = (_LIM_D_NEW_HEAD % (_PILL % _PL_NEW)) + _d[_a:]
    assert 'pruning' not in _d and 'pruning' not in _h and '20,000 audit events' not in _h
    SECTIONS[_k] = (_g, _i, _t, _d, _h)
    _CP['changed'].append('escape-limit')
assert 'This project holds 5,000 escapes, the limit.' in SECTIONS[_cp_idx('escape-limit')][4]

# ======================================================================= 2. Needs you after a daily budget stop (#856)
_G, _, _, _, _BG = SECTIONS[_cp_idx('needsyou-background')]
_SENT_CAP = "Engine claude reached this crew's daily budget: 3 of its 2 turns today. The budget resets at 2026-11-08T00:00:00+01:00."
_SENT_READ = "The crew's daily budget could not be read, so the run stopped instead of going on."
_SENT_UPD = "The crew's daily budget could not be updated, so the run stopped instead of going on."
_HINT_WAIT = 'This run stays stopped. New runs can start after the daily reset: 2026-11-08T00:00:00+01:00. The budget is fixed at creation.'
_HINT_NONE = 'No reset time: the daily budget could not be read or updated, so this is not a wait for the reset. Open the run to review it.'
_LIFETIME = 'The run stopped at its budget. The budget cannot be changed; turn the crew off, or create a new crew with a bigger budget.'


def _cp_row(n, crew, cost, hint=None):
    return ('<div class="nyi"><span class="rk">%d</span><div class="tt"><b>Paused: budget reached</b><div class="m"><span>Background crew · %s</span></div>'
            '<div class="cost">%s</div>%s</div><div class="ac"><span class="btn">Open</span></div></div>'
            % (n, crew, cost, ('<div class="m">%s</div>' % hint) if hint else ''))


def _cp_wide(rows, chips):
    a = _BG.index('<div style="padding:12px 20px;display:flex;flex-direction:column;gap:8px;overflow:hidden;min-height:0">')
    b = _BG.index('</div></div></main>')
    old = _BG[a:b]
    assert old.count('class="nyi"') == 2 and _LIFETIME in old and 'Needs you 2' in _BG and 'Background 2' in _BG
    x = _BG[:a] + '<div style="padding:12px 20px;display:flex;flex-direction:column;gap:8px;overflow:hidden;min-height:0">' + rows + _BG[b:]
    assert x.count('class="nyi"') == 2
    return x


_CREW_A, _CREW_B = 'Check dependencies weekly', 'Update the docs index'

_D_WIDE = ('A background run cancelled at the crew’s daily budget is stopped “Paused: budget reached” and waits for you. The row shows the core’s own sentence as read: it names the engine, its turns today and when the budget resets. '
           'A second line gives the next step: this run stays stopped, new runs can start after the daily reset, and the budget is fixed at creation. The reset time is the one the sentence ends with, shown as written (a time with its offset), never worked out here. '
           'The turns can pass the cap (3 of its 2): a run already going is cancelled at the cap, and what the engine spent is shown, never clamped. The row has one action, Open, which opens the run; no button changes the budget, because it is fixed when the crew is created. '
           'The second row is the lifetime budget stop (needsyou-background), unchanged, so the two can be compared: it keeps its own line, because that budget cannot be raised either and there is no daily reset to wait for. '
           'The web tells a daily stop by the words “daily budget” in the sentence, because the read has no flag for it; a structured field would be the stronger contract. '
           'Built: orbyn-engineering #856 (backgroundItems in assemble.ts); nothing on it is Planned. Sample: crews, engine, turns and times are examples; the sentences are the core’s.')
_D_NONE = ('When the crew’s daily budget could not be read, or could not be updated, the run is stopped instead of going on, and the core says so in its sentence (first row: could not be read; second row: could not be updated). '
           'That sentence carries no reset time, so the row does not make one up: the second line says “No reset time”, that this is not a wait for the reset, and to open the run to review it. '
           'The title is still “Paused: budget reached” and the one action is Open. Same row as needsyou-daily-budget-stop, with no date. '
           'Built: orbyn-engineering #856 (backgroundItems in assemble.ts); nothing on it is Planned. Sample: crews and times are examples; the sentences are the core’s.')
_D_NARROW = ('In a 320 px panel the same two stops are compact cards: the kind (“Background”), the title “Paused: budget reached”, the crew, the core’s sentence in a line and the next step under it, with Open. '
             'The first card is the cap reached (with the reset time as the sentence gives it); the second is a daily budget that could not be read (“No reset time”). The drawing follows the app: the next step is drawn in the small kind style, and the card has no button that changes the budget. '
             'Built: orbyn-engineering #856 (NeedsCard); nothing on it is Planned. Sample: crews, engine, turns and times are examples; the sentences are the core’s.')

if not _cp_has('needsyou-daily-budget-stop'):
    _x = _cp_wide(_cp_row(1, _CREW_A, _SENT_CAP, _HINT_WAIT) + _cp_row(2, _CREW_B, _LIFETIME), None)
    SECTIONS.insert(_cp_idx('needsyou-background') + 1, (_G, 'needsyou-daily-budget-stop', 'Needs you: a run stopped at the daily budget', _D_WIDE, _x))
    _CP['new'].append('needsyou-daily-budget-stop')

if not _cp_has('needsyou-daily-budget-stop-narrow'):
    _x = SECTIONS[_cp_idx('needsyou-could-not-start-narrow')][4]
    _a = _x.index('<div class="cwcard csm">')
    _b = _x.rindex('</div></aside>')
    assert _x.count('class="cwcard csm"') == 2 and _x[_b:].startswith('</div></aside></main>')


    def _cp_card(crew, cost, hint):
        return ('<div class="cwcard csm"><div class="k"><b>Background</b></div><div class="t">Paused: budget reached</div><div class="e">Background crew · %s</div>'
                '<div class="ln">%s</div><div class="k">%s</div><div class="ca"><span class="btn">Open</span></div></div>' % (crew, cost, hint))
    _x = _x[:_a] + _cp_card(_CREW_A, _SENT_CAP, _HINT_WAIT) + _cp_card(_CREW_B, _SENT_READ, _HINT_NONE) + _x[_b:]
    assert _x.count('class="cwcard csm"') == 2 and 'Retry' not in _x and 'Could not start' not in _x
    SECTIONS.insert(_cp_idx('needsyou-daily-budget-stop') + 1, (_G, 'needsyou-daily-budget-stop-narrow', 'Needs you in a 320 px panel: a run stopped at the daily budget', _D_NARROW, _x))
    _CP['new'].append('needsyou-daily-budget-stop-narrow')

if not _cp_has('needsyou-daily-budget-stop-no-reset'):
    _x = _cp_wide(_cp_row(1, _CREW_A, _SENT_READ, _HINT_NONE) + _cp_row(2, _CREW_B, _SENT_UPD, _HINT_NONE), None)
    SECTIONS.insert(_cp_idx('needsyou-daily-budget-stop-narrow') + 1, (_G, 'needsyou-daily-budget-stop-no-reset', 'Needs you: a daily budget that could not be read, no reset time', _D_NONE, _x))
    _CP['new'].append('needsyou-daily-budget-stop-no-reset')

for _kk in ('needsyou-daily-budget-stop', 'needsyou-daily-budget-stop-narrow', 'needsyou-daily-budget-stop-no-reset'):
    _hh = SECTIONS[_cp_idx(_kk)][4]
    assert _hh.count('<div') == _hh.count('</div>'), ('unbalanced div', _kk)
print('crew copy 857/856: %s' % '; '.join('%s: %s' % (k, ', '.join(v)) for k, v in _CP.items() if v))
