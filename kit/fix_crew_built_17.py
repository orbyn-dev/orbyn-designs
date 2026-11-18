"""Crew frames follow the built code (Products Research rulings, 2026-11-19; app PRs #691 and #692, read-only against orbyn-dev/orbyn-engineering origin/main).
Executed by crew.py (exec in its namespace, after fix_crew_worker_provider.py, before build()), so it reuses _tb_get / _tb_put and SECTIONS. Idempotent: crew.py rebuilds the
page from its sources, every replacement asserts the text it replaces, and a frame already in SECTIONS is not added twice. Run `python3 kit/crew.py`, or alone
`python3 kit/fix_crew_built_17.py` (it then execs crew.py's namespace itself; a second run is a no-op).

Code read:
  web/src/features/crew/autopilot/approvals/WorkerProvider.tsx and autopilot.css (.wp-row, .wp-seg, .wp-error), CrewSettings.tsx (order: Autopilot rows, Worker provider, Engine tiers,
    Production targets, Path classes), WorkerProvider.test.tsx;
  web/src/features/crew/needsyou/NeedsYou.tsx (NeedsRow: bold kind label; NeedsCard: kind, title, no engine line, reason), assemble.ts (couldNotStartItems: title is the task's name or
    its id, from "Task <name> · <engine>", cost is the service's reason or "The worker never ran."), NeedsYouInbox.tsx (the off reasons and ConfirmWrite), writes/TaskWrite.tsx (COPY).

Changed frames (5): settings-crew-worker-provider, -any, -narrow (the row is Built: no Planned pill, a wrapper that carries aria-busy), needsyou-could-not-start (description),
needsyou-could-not-start-narrow (3-line card: kind, the task's name, the reason; no engine line).
New frames (3): settings-crew-worker-provider-saving, -error, -error-narrow.
"""
import os as _os
import re as _re

if 'SECTIONS' not in globals():
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_B17 = {}


def _b_idx(id_):
    for _k, _s in enumerate(SECTIONS):
        if _s[1] == id_:
            return _k
    raise AssertionError(('fix_crew_built_17: no section', id_))


def _b_has(id_):
    return any(_s[1] == id_ for _s in SECTIONS)


# ======================================================================= Settings > Crew > Worker provider (built, #691)
_B_HELP = ('Same as lead keeps workers and scouts on the lead’s provider. Any provider lets Crew pick among the engines that can run workers. '
           'Review lanes always use another provider; this row does not change that.')
_B_ERR = 'This action is only available in the desktop app.'
_B_ROW_RE = _re.compile(r'<div class="setrow"[^>]*><div><b>Worker provider.*?(?=<div class="setrow"[^>]*><div><b>Engine tiers)', _re.S)


def _b_row(any_on, busy, err, narrow):
    _on = ' class="on"'
    _seg = ('<span class="segx" role="radiogroup" aria-label="Worker provider">'
            '<span role="radio" aria-checked="%s"%s>Same as lead</span><span role="radio" aria-checked="%s"%s>Any provider</span></span>'
            % ('false' if any_on else 'true', '' if any_on else _on, 'true' if any_on else 'false', _on if any_on else ''))
    _ws = ';'.join(x for x in ('justify-self:start' if narrow else '', 'opacity:.6' if busy else '') if x)
    _wrap = '<div class="wp-seg" aria-busy="%s"%s>%s</div>' % ('true' if busy else 'false', (' style="%s"' % _ws) if _ws else '', _seg)
    _e = ('<p class="wp-error" role="alert" style="grid-column:1/-1;margin:0;color:var(--red);font-size:12px;line-height:1.4">%s</p>' % err) if err else ''
    _st = ' style="grid-template-columns:minmax(0,1fr)"' if narrow else ''
    return '<div class="setrow"%s><div><b>Worker provider</b><small>%s</small></div>%s%s</div>' % (_st, _B_HELP, _wrap, _e)


_B_OLD = ('settings-crew-worker-provider', 'settings-crew-worker-provider-any', 'settings-crew-worker-provider-narrow')
_B_COMMON = (' Built (app change #691): the row, its two choices, the saving state and the error. The row sits after the Autopilot rows and before Engine tiers, as the app draws it, with a top divider like the rows around it. '
             'The choice shown is the one the service stored: a choice that fails to save leaves the old one selected. Nothing is drawn while there is no project to save it for. Sample: engine and provider names are examples.')

_B_TITLE = {
    'settings-crew-worker-provider': 'Settings › Crew: Worker provider',
    'settings-crew-worker-provider-any': 'Settings › Crew: Worker provider, Any provider',
    'settings-crew-worker-provider-narrow': 'Settings › Crew: Worker provider in a narrow window (640 px)',
}
_B_DESC = {
    'settings-crew-worker-provider': ('Settings › Crew has a Worker provider row with two choices: Same as lead (the default, selected) and Any provider. Same as lead keeps workers and scouts on the lead’s provider; '
                                      'Any provider lets Crew pick among the engines that can run workers. Review lanes always use another provider, and this row does not change that.'),
    'settings-crew-worker-provider-any': ('The same row with Any provider selected: Crew may pick among the engines that can run workers, not only the lead’s provider. The help text is the same; review lanes still use another provider.'),
    'settings-crew-worker-provider-narrow': ('At 640 px and below the control sits under the row’s text, at its own width, and the help text wraps. Same as lead is selected.'),
}

for _id in _B_OLD:
    _x = _tb_get(_id, 's')
    _m = _B_ROW_RE.findall(_x)
    assert len(_m) == 1 and 'Planned' in _m[0] and _x.count('Worker provider') >= 1, (_id, len(_m))
    _x = _B_ROW_RE.sub(lambda _mm: _b_row(_id.endswith('-any'), False, None, _id.endswith('-narrow')), _x)
    assert 'Planned' not in _x[_x.index('Worker provider') - 200:_x.index('Engine tiers')]
    _tb_put(_id, 's', _x)
    _tb_put(_id, 't', _B_TITLE[_id])
    _tb_put(_id, 'd', _B_DESC[_id] + _B_COMMON)
    _B17.setdefault('changed', []).append(_id)


def _b_new(id_, title, desc, base, any_on, busy, err, narrow, dh):
    if _b_has(id_):
        return
    _x = _tb_get(base, 's')
    assert len(_B_ROW_RE.findall(_x)) == 1
    _x = _B_ROW_RE.sub(lambda _mm: _b_row(any_on, busy, err, narrow), _x)
    if dh:
        _h = {True: 'height:1900px', False: 'height:1590px'}[narrow]
        assert _x.count(_h) == 1, (id_, _h)
        _x = _x.replace(_h, 'height:%dpx' % (int(_h[7:-2]) + dh))
    _k = max(_b_idx(i) for i in _B_OLD + ('settings-crew-worker-provider-saving', 'settings-crew-worker-provider-error', 'settings-crew-worker-provider-error-narrow') if _b_has(i)) + 1
    SECTIONS.insert(_k, ('10. Settings and joining', id_, title, desc + _B_COMMON, _x))
    _B17.setdefault('new', []).append(id_)


_b_new('settings-crew-worker-provider-saving', 'Settings › Crew: Worker provider, saving',
       'After a choice is made and until the service answers, the control is dimmed and marked busy (aria-busy), with no text added, and a second click is ignored. The choice shown is still the old one (Same as lead here, '
       'after a click on Any provider): it changes only when the service has stored the new one.',
       'settings-crew-worker-provider', False, True, None, False, 0)
_b_new('settings-crew-worker-provider-error', 'Settings › Crew: Worker provider, could not save',
       'When saving fails, the service’s own message is shown verbatim as plain text under the row (an alert, in the error colour), here “%s”. The old choice stays selected and no toast appears. '
       'The same line, with the message of the read, is drawn when the row’s value cannot be read and there is nothing to show: the control is then not drawn.' % _B_ERR,
       'settings-crew-worker-provider', False, False, _B_ERR, False, 24)
_b_new('settings-crew-worker-provider-error-narrow', 'Settings › Crew: Worker provider, could not save, in a narrow window (640 px)',
       'The same error at 640 px and below: the control stacks under the text and the message runs the full width of the row, under the control. The old choice stays selected.',
       'settings-crew-worker-provider-narrow', False, False, _B_ERR, True, 24)

# ======================================================================= Needs you: a task that could not start (built, #692)
_B_REASON = 'Crew workers on Codex are not available yet.'
_B_TASKS = ('Rename returnTo to next in the session code', 'Use next in the auth redirect when it points inside the app')
_B_CNS = ('A task whose worker never ran, because its start was refused, is its own kind of item in the inbox. The row keeps the bold “Could not start”, then the line “Task <name> · <engine>” (the engine is codex here), '
          'the service’s refusal text as the reason (“The worker never ran.” when it gives none) and the time. Two actions: Retry on another engine (primary) and Dismiss. It is not an approval: there is no Allow, Deny or Approve, no amber, '
          'and the kind has its own filter chip, “Could not start”. Both actions ask first and the confirm names the task: “Task <name> · <engine>”, then “Retry on another engine?” (“This task is cancelled and its lead is asked to start it again on an engine that can run workers.”, buttons Not now and Retry) '
          'or “Dismiss this task?” (“It never started. It ends as cancelled and leaves Needs you.”, a Reason (optional) field, buttons Not now and Dismiss task); those two dialogs are described here, not drawn. '
          'While an answer is awaited both buttons are off with the label “Waiting for the answer”. When the service says no other engine can take the task (code task_busy), Retry is replaced by the service’s message and stays off; Dismiss still works. '
          'Built (app changes #692 and the Could-not-start card before it): the whole item. Sample: tasks, engines and counts are examples; the reason is the one the app’s sample data uses.')
_B_CNN = ('In a 320 px panel the item is a card of three lines: the kind label (“Could not start”, a small line), the task’s name as the title (its id when the task has no name), then the reason, which is the service’s refusal text or “The worker never ran.”. '
          'There is no engine line: the reason names the engine. The two actions sit under the text and wrap onto a second row where they do not fit. The confirms and the off states are the ones the full view has: the confirm names “Task <name> · <engine>”, '
          'both buttons read “Waiting for the answer” while the answer is awaited, and Retry is replaced by the service’s message when no other engine can take the task. It is not an approval: no Allow, Deny or Approve and no amber on it. '
          'Built (app change #692): this card. Sample: tasks, engines and counts are examples.')
_tb_put('needsyou-could-not-start', 'd', _B_CNS)
_tb_put('needsyou-could-not-start-narrow', 'd', _B_CNN)
_x = _tb_get('needsyou-could-not-start-narrow', 's')
_old = '<div class="cwcard csm"><div class="k"><b>Could not start</b></div><div class="t">Could not start</div><div class="e">codex</div><div class="ln">%s</div>' % _B_REASON
assert _x.count(_old) == 2 and 'class="e">codex' in _x
for _n in _B_TASKS:
    _x = _x.replace(_old, '<div class="cwcard csm"><div class="k"><b>Could not start</b></div><div class="t">%s</div><div class="ln">%s</div>' % (_n, _B_REASON), 1)
assert _x.count('class="e">codex') == 0 and _x.count('class="cwcard csm"') == 2
_tb_put('needsyou-could-not-start-narrow', 's', _x)
_x = _tb_get('needsyou-could-not-start', 's')
assert 'Planned' not in _x and _x.count('<b>Could not start</b>') == 2 and _x.count('Task %s · codex' % _B_TASKS[0]) == 1
_B17.setdefault('changed', []).extend(['needsyou-could-not-start', 'needsyou-could-not-start-narrow'])

for _k, _v in _B17.items():
    print('crew built 17: %s: %s' % (_k, ', '.join(_v)))
