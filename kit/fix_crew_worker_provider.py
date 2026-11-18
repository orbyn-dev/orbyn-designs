"""Crew frames for the Worker provider setting and the Could-not-start card (Products Research ruling, 2026-11-18). Executed by crew.py (exec in its namespace,
after fix_crew_composer_labels.py, before build()), so it reuses _tb_get / _tb_put and SECTIONS. Idempotent: crew.py rebuilds the page from its sources; a frame
that is already in SECTIONS is not added again, and every replacement asserts the text it replaces. Run `python3 kit/crew.py`, or alone
`python3 kit/fix_crew_worker_provider.py` (it then execs crew.py's namespace itself; a second run is a no-op).

Read-only comparison with the app, orbyn-dev/orbyn-engineering origin/main:
  web/src/features/crew/settings/crew.tsx (every row is a label, help text and a read-only value `cx-sv`; no row is an editable control; no `worker_provider`
    anywhere in web/, crates/ or mock/, so the Worker provider row is Planned),
  web/src/features/crew/shared/design.css (`cx-segx` is the Crew segmented control: the control this row uses),
  web/src/features/crew/needsyou/assemble.ts (`couldNotStartItems`: title "Could not start", cost = the service's reason or "The worker never ran.", from
    "Task <name> · <engine>", actions "Retry on another engine" (primary) and "Dismiss", no approve or deny), model.ts (kind could_not_start, filter chip "Could not start"),
    NeedsYou.tsx (NeedsRow, NeedsCard), couldNotStart.test.tsx (the confirm "Dismiss this task?", the Retry confirm, the no-engine refusal),
    web/mock/board.ts (the two sample tasks and the reason "Crew workers on Codex are not available yet."), crates/orbyn-core/src/crew/retry_start.rs.
  The Could-not-start card is BUILT; nothing on it is Planned. The Worker provider row is Planned.

New frames (5), 2 next to settings-crew and 2 next to needsyou-background (the first of each has its narrow variant):
  settings-crew-worker-provider, settings-crew-worker-provider-any, settings-crew-worker-provider-narrow,
  needsyou-could-not-start, needsyou-could-not-start-narrow.
"""
import os as _os
import re as _re

if 'SECTIONS' not in globals():
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_WP = {}
_WP_PLANNED = '<span class="cwpv" title="Planned: not built in the beta">Planned</span>'
_WP_NEW = ('settings-crew-worker-provider', 'settings-crew-worker-provider-any', 'settings-crew-worker-provider-narrow',
           'needsyou-could-not-start', 'needsyou-could-not-start-narrow')


def _wp_idx(id_):
    for _k, _s in enumerate(SECTIONS):
        if _s[1] == id_:
            return _k
    raise AssertionError(('fix_crew_worker_provider: no section', id_))


def _wp_has(id_):
    return any(_s[1] == id_ for _s in SECTIONS)


# ======================================================================= settings-crew: the Worker provider row
_WP_HELP = ('Same as lead keeps workers and scouts on the lead’s provider. Any provider lets Crew pick among the engines that can run workers. '
            'Review lanes always use another provider; this row does not change that.')


def _wp_row(any_on, narrow):
    _on = ' class="on"'
    _seg = ('<span class="segx" role="radiogroup" aria-label="Worker provider">'
            '<span role="radio" aria-checked="%s"%s>Same as lead</span><span role="radio" aria-checked="%s"%s>Any provider</span></span>'
            % ('false' if any_on else 'true', '' if any_on else _on, 'true' if any_on else 'false', _on if any_on else ''))
    return '<div class="setrow"><div><b>Worker provider%s</b><small>%s</small></div>%s</div>' % (_WP_PLANNED, _WP_HELP, _seg)


_SC_ANCHOR = '<div class="setrow"><div><b>Engine tiers</b>'
_SC = _tb_get('settings-crew', 's')
assert _SC.count(_SC_ANCHOR) == 1 and _SC.count('height:1510px') == 1 and 'Worker provider' not in _SC
_SC_DESC = _tb_get('settings-crew', 'd')

_WP_COMMON = (' The control is the Crew segmented control (the one the Crew views use), because the page’s rows are read-only values today: none of its rows is an editable control, '
              'so this row and its two choices are Planned (the Planned pill). The config seam is worker_provider; the app has no such setting, field or route yet, so nothing here is '
              'stored or sent. Built: the page and every other row. Planned: the Worker provider row. Sample: engine and provider names are examples.')


def _wp_settings(id_, title, desc, any_on, narrow):
    if _wp_has(id_):
        return
    _x = _SC.replace(_SC_ANCHOR, _wp_row(any_on, narrow) + _SC_ANCHOR)
    if narrow:
        # a 640 px window: the settings list is behind the sidebar toggle, one column; every row stacks its value under its text
        _h = 1900
        _x = _x.replace('height:1510px', 'width:640px;height:%dpx' % _h)
        _a = _x.index('<div class="split"><div class="l">')
        _b = _x.index('<div class="cwsheet"')
        _x = _x[:_a] + '<div class="split" style="grid-template-columns:minmax(0,1fr)">' + _x[_b:]
        _x = _x.replace('<div class="cwsheet" style="max-width:760px;margin-top:44px">', '<div class="cwsheet" style="margin-top:44px;padding:14px">', 1)
        _x = _x.replace('<div class="setrow">', '<div class="setrow" style="grid-template-columns:minmax(0,1fr)">')
        _x = _x.replace('<div class="setrow sub">', '<div class="setrow sub" style="grid-template-columns:minmax(0,1fr)">')
        _x, _n = _re.subn(r'<span class="(sv[^"]*|segx|ghost)"(?: style="([^"]*)")?', lambda m: '<span class="%s" style="%sjustify-self:start"' % (m.group(1), (m.group(2) + ';') if m.group(2) else ''), _x)
        assert _n == 17, _n
        assert 'width:640px' in _x and 'class="l"' not in _x
    else:
        _x = _x.replace('height:1510px', 'height:1590px')
    _k = max([_wp_idx('settings-crew')] + [_wp_idx(i) for i in _WP_NEW[:3] if _wp_has(i)]) + 1
    SECTIONS.insert(_k, ('10. Settings and joining', id_, title, desc, _x))
    _WP.setdefault('settings', []).append(id_)


_wp_settings('settings-crew-worker-provider', 'Settings › Crew: Worker provider (Planned)',
             'Settings › Crew gets a Worker provider row with two choices: Same as lead (the default, selected) and Any provider. Same as lead keeps workers and scouts on the lead’s provider; '
             'Any provider lets Crew pick among the engines that can run workers. Review lanes always use another provider, and this row does not change that.' + _WP_COMMON,
             False, False)
_wp_settings('settings-crew-worker-provider-any', 'Settings › Crew: Worker provider, Any provider (Planned)',
             'The same row with Any provider selected: Crew may pick among the engines that can run workers, not only the lead’s provider. The help text is the same; review lanes still use another provider.' + _WP_COMMON,
             True, False)
_wp_settings('settings-crew-worker-provider-narrow', 'Settings › Crew: Worker provider in a narrow window (640 px) (Planned)',
             'Below 640 px the settings list is behind the sidebar toggle and the page is one column: each row’s value or control sits under its text, at its own width, and the help text wraps. Same as lead is selected.' + _WP_COMMON,
             False, True)

# ======================================================================= Needs you: a task that could not start
_CNS_REASON = 'Crew workers on Codex are not available yet.'
_CNS_TASKS = (('Rename returnTo to next in the session code', 'codex'), ('Use next in the auth redirect when it points inside the app', 'codex'))
_CNS_DESC = ('A task whose worker never ran, because its start was refused, is its own kind of item in the inbox: “Could not start”, with the service’s reason in words under it and who it is (“Task”, its name, then the engine) '
             'and two actions: Retry on another engine (primary) and Dismiss. It is not an approval: there is no Allow, Deny or Approve, no amber, and the kind has its own filter chip, “Could not start”. '
             'Retry asks first and then cancels the task and asks its lead to start it again on another engine; with no other engine allowed to run crew workers it is off and says why (“No other engine is set up to run crew workers. Turn one on in Settings, or dismiss this task.”), and Dismiss still works. '
             'Dismiss asks first (“Dismiss this task?”) and cancels the task; nothing was started. Those two confirms are not drawn here. When the service gives no reason the line says “The worker never ran.” '
             'Built: this whole card (couldNotStartItems in assemble.ts, NeedsRow and NeedsCard, the filter chip); nothing on it is Planned. Sample: tasks, engines and counts are examples; the reason is the one the app’s sample data uses.')

_BG = _tb_get('needsyou-background', 's')
_BG_ROWS_A = _BG.index('<div class="cwtool">')
_BG_ROWS_B = _BG.index('</div></div></main>')


def _cns_row(n, name, eng):
    return ('<div class="nyi"><span class="rk">%d</span><div class="tt"><b>Could not start</b><div class="m"><span>Task %s · %s</span></div>'
            '<div class="cost">%s</div></div><div class="ac"><span class="btn">Retry on another engine</span><span class="ghost">Dismiss</span></div></div>' % (n, name, eng, _CNS_REASON))


if not _wp_has('needsyou-could-not-start'):
    _x = _BG
    _old = _x[_BG_ROWS_A:_BG_ROWS_B]
    assert _old.count('class="nyi"') == 2 and 'Paused: budget reached' in _old
    _new = ('<div class="cwtool"><span class="fil on">Needs you 2</span><span class="fil">Could not start 2</span><span style="margin-left:auto">Risk and reversibility only where the item’s data has them</span></div>'
            '<div style="padding:12px 20px;display:flex;flex-direction:column;gap:8px;overflow:hidden;min-height:0">'
            + ''.join(_cns_row(_i + 1, _n, _e) for _i, (_n, _e) in enumerate(_CNS_TASKS)))
    _x = _x[:_BG_ROWS_A] + _new + _x[_BG_ROWS_B:]
    assert _x.count('class="nyi"') == 2 and 'Background crew' not in _x
    SECTIONS.insert(_wp_idx('needsyou-background') + 1, ('9. Needs you', 'needsyou-could-not-start', 'Needs you: a task that could not start', _CNS_DESC, _x))
    _WP.setdefault('needsyou', []).append('needsyou-could-not-start')

if not _wp_has('needsyou-could-not-start-narrow'):
    _x = _tb_get('needsyou-narrow-panel', 's')
    _a = _x.index('<div class="ask apv"')
    _e = '<span class="btn">Allow</span></div></div>'
    _b = _x.index(_e, _a) + len(_e)
    _x = _x[:_a] + _x[_b:]                                       # no approval is waiting in this thread
    assert _x.count('Type a reply to decline with feedback') == 1
    _x = _x.replace('Type a reply to decline with feedback', 'Ask anything. @ files, $ skills, / commands')
    assert _x.count('Crew<span class="cwpv">Preview</span><span class="n">4</span>') == 1
    _x = _x.replace('Crew<span class="cwpv">Preview</span><span class="n">4</span>', 'Crew<span class="cwpv">Preview</span><span class="n">2</span>')
    _ca = _x.index('<div class="cwcard csm">')
    _cb = _x.rindex('</div></aside>')
    _card = ('<div class="cwcard csm"><div class="k"><b>Could not start</b></div><div class="t">Could not start</div><div class="e">codex</div>'
             '<div class="ln">%s</div><div class="ca"><span class="btn">Retry on another engine</span><span class="ghost">Dismiss</span></div></div>' % _CNS_REASON)
    _x = _x[:_ca] + _card + _card + _x[_cb:]
    assert _x.count('class="cwcard csm"') == 2 and 'Approve' not in _x[_ca:] and _x.count('</aside>') == 2
    _d = ('In a narrow panel the same item is a compact card: its kind, its title (both read “Could not start”), the engine, the service’s reason in a line, and the two actions, which wrap onto a second row where they do not fit. '
          'The drawing follows the app: the card shows the engine where the task’s name would go, so two tasks on the same engine look alike here. '
          'It is not an approval, so there is no Allow, Deny or Approve and no amber on it. Selecting Retry or Dismiss opens the same confirm as the full view. Built: this card (NeedsCard); nothing on it is Planned. '
          'Sample: tasks, engines and counts are examples.')
    SECTIONS.insert(_wp_idx('needsyou-could-not-start') + 1, ('9. Needs you', 'needsyou-could-not-start-narrow', 'Needs you in a 320 px panel: a task that could not start', _d, _x))
    _WP.setdefault('needsyou', []).append('needsyou-could-not-start-narrow')

for _k, _v in _WP.items():
    print('crew worker provider: %s: %s' % (_k, ', '.join(_v)))
