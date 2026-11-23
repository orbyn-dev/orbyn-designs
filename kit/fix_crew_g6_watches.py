"""Crew, KC6 "Watches" (docs/crew.md "Kiro Crew features" row KC6, docs/parity.md row M26; plan: harness-crew/crew-kiro-gaps.md, called G6 there).
Ideas only from Kiro Crew's docs (Apache-2.0); nothing copied. All frames are Planned: the `watch` kind is not built.
App read only through `git show origin/main:<path>` on repo/orbyn-engineering (origin/main 3323e1e50); every file named in a caption is a path in that tree.

Executed by crew.py (exec in its namespace, last), so it edits SECTIONS. Idempotent: crew.py rebuilds the page from its sources on every run; frames already in SECTIONS are not added twice;
every replacement asserts the text it replaces and how often it occurs; no existing section is changed (asserted: the old sections are equal before and after). Alone: python3 kit/fix_crew_g6_watches.py

Adds 16 frames: 15 after background-budget-stopped (group 22) and watch-needsyou after needsyou-background (group 9).
"""
import os as _os

if 'SECTIONS' not in globals():
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_W_BEFORE = list(SECTIONS)


def _w_idx(i):
    for _k, _s in enumerate(SECTIONS):
        if _s[1] == i:
            return _k
    raise AssertionError(('kc6: no section', i))


def _w_sub(s, old, new, count=1):
    assert s.count(old) == count, ('kc6 replace', s.count(old), count, old[:100])
    return s.replace(old, new)


_CORE = 'crates/orbyn-core/src/crew/'
_SRC = ('Source: Kiro Crew docs, reviewed for ideas, nothing copied; plan row KC6 (docs/crew.md “Kiro Crew features”) and parity row M26 (docs/parity.md). '
        'App read: ' + _CORE + 'background.rs (the trigger kinds, SETTING_MAX 100 characters, every_hours 1 to 720, the daily budget), ' + _CORE + 'background_listeners.rs (the schedule timer, claims that dedupe a firing, '
        'event text never reaches a prompt), ' + _CORE + 'autopilot/screen.rs (the command screen: N1 to N10, the blast-radius guard, “unreadable”) and web/src/features/crew/autopilot/approvals/BackgroundCreate.tsx (the form).')
_PLANNED = ('Planned, not built: the `watch` kind. Today a background crew has four trigger kinds (CI fails, an issue gets a label, a schedule, a dependency update); the schedule timer, the claim that dedupes a firing and the command screen exist '
            'and a watch is meant to reuse them, but no code runs a command on a schedule without a model, keeps a last result or raises a change. “Once per change” is what a watch is meant to do; no test proves it yet. ')
_NOTE = ' Sample data: names, commands, times and results are examples.'

# ---------------------------------------------------------------- pieces
_CMD = 'npm test web/nav/redirect'


def _chip(kind):
    return {'passing': '<span class="st ok"><i class="sd"></i>Passing</span>',
            'failing': '<span class="st err"><i class="sd"></i>Failing</span>',
            'error': '<span class="st warn">Could not run</span>',
            'paused': '<span class="st planned" style="margin-left:0">Paused</span>',
            'notyet': '<span class="st planned" style="margin-left:0">Not checked yet</span>',
            'review': '<span class="st warn">Needs review</span>',
            'on': '<span class="st ok"><i class="sd"></i>On</span>',
            'off': '<span class="st neutral"><i class="sd"></i>Off</span>'}[kind]


_PL = '<span class="cwpv" title="Planned: not built in the beta">Planned</span>'
_HEAD_OLD = '<h3>Crew<span class="cwpv">Preview</span></h3>'
_BODY_OLD = '<div style="padding:12px 20px;display:flex;flex-direction:column;gap:12px">'
_TAIL = '</div></div></main></div></div></div>'


def _page(body, height=None):
    """The Background page chrome of background-list with `body` as its content."""
    h = SECTIONS[_w_idx('background-list')][4]
    a = h.index(_BODY_OLD)
    assert h.count(_BODY_OLD) == 1 and h.endswith(_TAIL)
    h = h[:a] + _BODY_OLD + body + _TAIL
    h = _w_sub(h, _HEAD_OLD, '<h3>Crew<span class="cwpv">Preview</span>' + _PL + '</h3>')
    if height:
        h = _w_sub(h, '<div class="app uni has-side collapsed">', '<div class="app uni has-side collapsed" style="height:%dpx">' % height)
    return h


def _row(cols, cells, extra=''):
    return '<div class="apmq" style="grid-template-columns:%s"%s>%s</div>' % (cols, extra, cells)


_LC = 'minmax(0,1.3fr) minmax(0,1.3fr) minmax(0,1fr) 150px 70px'


def _lrow(name, sub, when, last, state, on):
    return _row(_LC, '<div style="min-width:0"><b>%s</b><small>%s</small></div><span>%s</span><span>%s</span><span>%s</span><span>%s</span>' % (name, sub, when, last, _chip(state), _chip(on)))


_R_FIX = _lrow('Fix failing CI', 'Template: fix failing CI', 'When CI fails on main', 'Sat 7 Nov, 15:11 · 12 turns, 9 min', 'review', 'on')
_W_REDIR = lambda state, last, on='on': _lrow('Redirect tests', 'Watch · no model · ' + _CMD, 'Every 1 hour · raises Needs you', last, state, on)
_W_BUILD = _lrow('Main build', 'Watch · no model · npm run build', 'Every 1 hour · starts Fix failing CI', 'Checked 16:02 · next 17:02', 'passing', 'on')
_W_LOCK = _lrow('Lockfile check', 'Watch · no model · npm ci --dry-run', 'Every 6 hours · raises Needs you', 'Checked 12:02 · could not run', 'error', 'on')
_W_DOCS = _lrow('Docs links', 'Watch · no model · npm run docs:links', 'Every 24 hours · raises Needs you', 'Last checked Fri 6 Nov, 15:04', 'paused', 'off')


def _list_body(rows, count, chips='<span class="cwpv">Watches are Planned</span>', note=''):
    head = ('<div class="frh"><b>Background crews<span style="color:var(--t3);font-weight:400"> %s</span></b><span style="color:var(--t3);font-size:12px">orbyn-engineering</span>'
            '<span class="cwpv">Preview</span><span class="rtag lo">This device</span>%s<span class="end" style="margin-left:auto"><span class="btn" style="height:26px;font-size:12px">'
            '<svg class="ic sm" aria-hidden="true"><use href="#i-plus"/></svg>New background crew</span></span></div>' % (count, chips))
    lh = ('<div class="lh" style="display:grid;grid-template-columns:%s;gap:0 12px"><span>Crew</span><span>Starts when</span><span>Last run or check</span><span>State</span><span>Switch</span></div>' % _LC)
    return head + '<div class="cllist">' + lh + rows + '</div>' + note


_DC = 'minmax(0,1fr) minmax(0,1.25fr) 60px minmax(0,1.7fr)'


def _hist(rows, foot=''):
    lh = ('<div class="lh" style="display:grid;grid-template-columns:%s;gap:0 12px"><span>When</span><span>Change</span><span>Exit</span><span>What it did</span></div>' % _DC)
    body = ''.join(_row(_DC, '<span>%s</span><span>%s</span><span style="font-family:var(--mono)">%s</span><span>%s</span>' % r) for r in rows)
    return ('<div class="frh"><b style="font-size:13px">Changes</b><span style="color:var(--t3);font-size:12px">Only a change of result is listed.</span></div>'
            '<div class="cllist">' + lh + body + '</div>' + foot)


def _facts(rows):
    return ('<div class="fbx"><div class="fkv" style="grid-template-columns:150px minmax(0,1fr)">'
            + ''.join('<span>%s</span><b>%s</b>' % r for r in rows) + '</div></div>')


def _detail(name, state, on, banner, tone, facts, hist, action=None, height=760):
    sw = '<span class="ghost" style="height:26px;font-size:12px">%s</span>' % ('Turn off' if on else 'Turn on')
    top = ('<div class="frh"><span style="color:var(--t3);font-size:12px;display:inline-flex;align-items:center;gap:4px"><svg class="ic sm" aria-hidden="true"><use href="#i-left"/></svg>Background crews</span>'
           '<b>%s</b><span class="cwpv">Watch</span><span class="cwpv">Preview</span>%s<span class="end" style="margin-left:auto;display:flex;gap:8px;align-items:center">%s%s</span></div>'
           % (name, _chip(state), _chip('on' if on else 'off'), sw))
    act = ('<div style="margin-top:6px"><span class="btn" style="height:26px;font-size:12px">%s</span></div>' % action) if action else ''
    ban = '<div class="fbx%s"><h6>%s</h6><p>%s</p>%s</div>' % ((' ' + tone) if tone else '', banner[0], banner[1], act)
    return _page(top + ban + _facts(facts) + hist, height)


def _f(cmd=_CMD, every='1 hour', onfail='Raise Needs you', checked='', nxt='', runin='orbyn-engineering · this device'):
    return [('Command', '<span style="font-family:var(--mono)">%s</span>' % cmd), ('Runs in', runin + ' · the repository’s checkout'), ('Checks', 'Every ' + every),
            ('When it turns failing', onfail), ('Model', 'None. A check makes no model call.'), ('Last checked', checked), ('Next check', nxt)]


_H_RECOVER17 = ('Sat 7 Nov, 17:02', 'Failing → Passing', '0', 'Recovered. Nothing raised.')
_H_FAIL14 = ('Sat 7 Nov, 14:02', 'Passing → Failing', '1', 'Raised in Needs you.')
_H_REC6 = ('Fri 6 Nov, 09:02', 'Failing → Passing', '0', 'Recovered. Nothing raised.')
_H_FAIL5 = ('Thu 5 Nov, 16:02', 'Passing → Failing', '1', 'Raised in Needs you.')
_H_BASE = ('Thu 5 Nov, 09:02', 'First check → Passing', '0', 'Baseline. Nothing raised.')

_FRAMES = []


def _fr(id_, title, desc, html, group='22. Digest, trust and background crews'):
    assert html.count('<div') == html.count('</div>'), ('kc6 div balance', id_)
    assert html.count('<span') == html.count('</span>'), ('kc6 span balance', id_)
    _FRAMES.append((group, id_, title, _PLANNED + desc + _NOTE + ' ' + _SRC, html))


# ---------------------------------------------------------------- the setup dialog
_BASE = SECTIONS[_w_idx('background-new-schedule')][4]
_OV = '<div class="cwov">'
assert _BASE.count(_OV) == 1
_PRE = _BASE[:_BASE.index(_OV)]
_PRE = _w_sub(_PRE, 'style="height:840px"', 'style="height:__H__px"')
_SEG_OPEN = '<div class="cwseg">'


def _fld(label, val, hint=None, err=None, mono=False, ph=False):
    sh = ';box-shadow:inset 0 0 0 1px var(--red)' if err else ''
    v = '<span style="color:var(--t3)">%s</span>' % val if ph else val
    s = '<div class="fld2"><span style="color:var(--t3)">%s</span><span class="inp" style="font-family:var(--%s);font-size:12px%s">%s</span>' % (label, 'mono' if mono else 'sans', sh, v)
    if err:
        s += '<span style="color:var(--red);font-size:12px">%s</span>' % err
    elif hint:
        s += '<span style="color:var(--t3);font-size:11.5px">%s</span>' % hint
    return s + '</div>'


def _seg(label, opts, on, pill=None):
    o = ''
    for x in opts:
        pl = ''
        if x == on:
            o += '<span class="on">%s%s</span>' % (x, pl)
        else:
            o += '<span>%s%s</span>' % (x, pl)
    lab = label + ('<span class="cwpv" title="Planned: not built in the beta">%s is Planned</span>' % pill if pill else '')
    return '<div class="fld2"><span style="color:var(--t3)">%s</span><div class="cwseg">%s</div></div>' % (lab, o)


_KINDS = ['CI fails', 'An issue gets a label', 'On a schedule', 'A dependency update opens', 'Watch']
_TEMPLATES = ['Fix failing CI', 'Flaky test', 'Dependency bump', 'Security advisory']
_CMD_HINT = ('Runs in this repository’s checkout on this device, with no model call: exit 0 is passing, any other exit is failing. It is screened like a check command, '
             'and anything that looks like a key or token is hidden before it is saved.')
_RUN_HINT = 'Budget for each run the watch starts. Turns 1 to 1000, minutes 1 to 1440. It is set now and does not change after.'
_DAILY_HINT = 'Daily budget for each engine. Runs 1 to 1000, turns 1 to 10000. It is set now and does not change after, and it resets at your midnight.'


def _pair(a, b):
    return '<div style="display:flex;gap:12px"><div style="flex:1;min-width:0">%s</div><div style="flex:1;min-width:0">%s</div></div>' % (a, b)


def _hint(t):
    return '<span style="color:var(--t3);font-size:11.5px;margin-top:-6px">%s</span>' % t


def _dialog(name='Redirect tests', cmd=_CMD, cmd_err=None, cmd_ph=False, hours='1', hours_err=None, onfail='Raise Needs you', width=600, top=8, name_err=None):
    s = '<div class="cwdlg" style="width:%dpx;margin-top:%dpx"><h4>New background crew<span class="cwpv">Preview</span></h4>' % (width, top)
    s += '<p>It is created off. Turn it on when you want it to start checking. It is kept on this device.</p>'
    s += _fld('Name', name, '1 to 80 characters', name_err)
    s += _seg('Kind', _KINDS, 'Watch', pill='Watch')
    s += _fld('Command', cmd, _CMD_HINT, cmd_err, mono=True, ph=cmd_ph)
    s += _fld('Every N hours', hours, '1 to 720.', hours_err)
    tpl = onfail == 'Start the crew template'
    s += _seg('When it turns failing', ['Raise Needs you', 'Start the crew template'], onfail)
    s += _hint('One row in Needs you each time the result turns failing. Nothing starts.' if not tpl else
               'Starts one run of the template each time the result turns failing, not while it stays failing.')
    if tpl:
        s += _seg('Template', _TEMPLATES, 'Fix failing CI')
        s += _pair(_fld('Turns', '40'), _fld('Minutes', '60')) + _hint(_RUN_HINT)
        s += _pair(_fld('Runs a day', '2'), _fld('Turns a day', '80')) + _hint(_DAILY_HINT)
        s += '<div class="fbx"><h6>The check has no model budget</h6><p>A check is a command, not a model call: it spends no turns and none of an engine’s daily budget. Only a run it starts spends the budget above.</p></div>'
    else:
        s += '<div class="fbx"><h6>No model call, no model budget</h6><p>A check is a command, not a model call, so it spends no turns and none of an engine’s daily budget. It does nothing while the result stays the same.</p></div>'
    s += '<div class="ra"><span class="ghost">Cancel</span><span class="btn"%s>Create background crew</span></div></div>' % (
        ' aria-disabled="true" style="opacity:.4"' if (hours_err or name_err or cmd_ph) else '')
    return _PRE + _OV + '<div>' + s + '</div></div>' + _TAIL[len('</div>'):]


def _setup(h, **kw):
    return _dialog(**kw).replace('__H__', str(h))


_fr('watch-setup', 'Create a watch: raise Needs you',
    'The create form with the Watch kind picked next to CI fails, An issue gets a label, On a schedule and A dependency update opens. A watch has a Command (1 to 100 characters, as every trigger setting is today), '
    'the existing schedule control (Every N hours, 1 to 720) and what happens when the result turns failing: Raise Needs you, as drawn, or Start the crew template (watch-setup-template). '
    'Exit 0 is passing and any other exit is failing. It has no model budget, so the budget fields are not asked; the note says so. The crew is created off, like every background crew. '
    'The command is meant to be screened by the rules the core already applies to a check command before it is saved and before each check; the code does that today only for re-running a task’s checks (rerun.rs).',
    _setup(800))
_fr('watch-setup-template', 'Create a watch: start the crew template',
    'When it turns failing the watch starts one run of a template: the Template picker appears with the four templates as the app lists them, and the same per-run and daily budget fields as any background crew. '
    'Only a run the watch starts spends that budget (the daily budget is counted per engine in ' + _CORE + 'background_daily.rs); the check itself spends none, and the note says so. The run is a normal background run: it goes through the full flow and its result waits for a person.',
    _setup(1130, onfail='Start the crew template'))
_fr('watch-setup-error', 'Create a watch: empty command and a bad schedule',
    'Two fields outside their range, with the sentences the form already uses for ranges (“Use 1 to N …”, the form’s RANGE table): the Command is empty (1 to 100 characters, SETTING_MAX) and Every N hours is 0 (1 to 720). '
    'Nothing is sent; Create stays off until both are fixed. The empty command is drawn with its placeholder.',
    _setup(830, cmd='npm test', cmd_ph=True, cmd_err='Use 1 to 100 characters', hours='0', hours_err='Use 1 to 720 hours'))
_fr('watch-setup-refused', 'Create a watch: the command rules refuse the command',
    'The service refused the command and the form shows its sentence under Command (editing the field drops it, and Create is on again for the next try): the command screen’s rule and never the command (screen.rs: “a refusal names the rule and never the command”). Drawn: N5, “force-push, history rewrite or any push to main”, '
    'the rule names being those of hard.rs. The other outcomes of the screen use the same place and are not drawn: an empty command or one with a quote left open is “unreadable”, and a command the blast-radius guard holds is “blast”. '
    'Open question for the service: the sentences for “unreadable” and “blast” are not written in the app.',
    _setup(830, cmd='git push --force origin main', cmd_err='This command is refused by N5: force-push, history rewrite or any push to main.'))

_nb = _setup(1060, width=488, top=0)
_nb = _w_sub(_nb, '<div class="app uni has-side collapsed" style="height:1060px">', '<div class="app uni has-side collapsed" style="width:520px;height:1060px">')
_nb = _w_sub(_nb, _SEG_OPEN, '<div class="cwseg" style="flex-wrap:wrap;max-width:100%">', 2)
_nb = _w_sub(_nb, '<span class="end">claude 412k of 1M tokens · codex 62% of its weekly limit · 2h 14m</span>', '')
_nb = _w_sub(_nb, '<span style="margin-left:auto">Main is healthy · watched since 09:00</span>', '')
_a, _b = _nb.index('<div style="padding:12px 20px"><div class="cllist">'), _nb.index('<div class="cwov">')
assert _a < _b and _nb[_a:_b].count('class="apmq"') == 4
_nb = _nb[:_a] + _nb[_b:]
_nb = _w_sub(_nb, '<span class="sub">Login redirect crew · Lead: Fix login redirect on claude · 3 workers</span>', '')
_fr('watch-setup-narrow', 'Create a watch in a 520 px window',
    'In a 520 px window the dialog is 488 px wide (the window less 32), as in background-create-daily-narrow: the Kind choices and the When it turns failing choices wrap onto a second line, and the fields are full width. '
    'The page behind shows only its header and tabs: the list and the status lines have no room and are left out. Drawn at 520 by 1060.', _nb)

# ---------------------------------------------------------------- saved, list
_fr('watch-setup-saved', 'A watch saved, off',
    'After Create the dialog closes and the list is read again: the new watch is a row, Off, with its state “Not checked yet” because no check has run. The list is by name. Nothing is announced: the form has no toast today. '
    'Turning it on is its own step on the list, as for every background crew. The first check after it is turned on is its baseline: a first result that is failing is meant to raise once (open question for the service, see the audit note).',
    _page(_list_body(_R_FIX + _W_BUILD + _W_REDIR('notyet', 'Not checked yet', 'off'), 3,
                     note='<span style="color:var(--t3);font-size:12px;margin-top:-4px">Per-crew Autopilot is Planned.</span>'), 700))
_fr('watch-list', 'Background crews with watches: every state',
    'Watches sit in the same list as the other background crews, by name, marked “Watch · no model” under the name with their command. Their Starts when line says how often and what they do when they fail; Last run or check says when the last check ran and, for a quiet watch, when the next one is due. '
    'States, as chips: Passing (green), Failing (red; raised in Needs you), Could not run (amber; the command could not run, which is not a failing result), Paused (outline; the switch is Off) and Not checked yet (outline; watch-setup-saved). '
    'Still failing and Recovered are not separate chips: a still-failing watch stays Failing (its detail says it already raised, watch-still-failing) and a recovered one is Passing (watch-recovered). Per-crew Autopilot is Planned.',
    _page(_list_body(_W_DOCS + _R_FIX + _W_LOCK + _W_BUILD + _W_REDIR('failing', 'Checked 16:02 · failing since 14:02'), 5,
                     note='<span style="color:var(--t3);font-size:12px;margin-top:-4px">Per-crew Autopilot is Planned.</span>'
                          '<div class="fbx"><h6>A watch makes no model call</h6><p>A watch runs its command on a schedule and does nothing while the result stays the same. It is meant to act once each time the result turns failing: raise a row in Needs you, or start its crew’s template.</p></div>'), 800))

# ---------------------------------------------------------------- the states
_fr('watch-passing', 'A watch that is passing',
    'Passing is quiet: the last check exited 0, nothing is raised and nothing starts. The page says when it last checked and when the next check is due, and lists only changes of result (a first baseline and two earlier changes); checks that found the same result are not listed. '
    'The state chip is Passing; the switch is On, with Turn off beside it.',
    _detail('Redirect tests', 'passing', True,
            ('Passing', 'The last check exited 0. A watch is quiet while the result stays the same: nothing is raised and no run starts.'), '',
            _f(checked='Fri 6 Nov, 10:02 · exit 0', nxt='Fri 6 Nov, 11:02'), _hist([_H_REC6, _H_FAIL5, _H_BASE])))
_fr('watch-failing', 'A watch that turned failing: raised in Needs you',
    'The check at 14:02 exited 1 and the check before it exited 0: that is a change, and the watch raises one row in Needs you (watch-needsyou). The banner names the change and when it happened, and has one action, Open in Needs you. '
    'The change list gains its row, “Passing → Failing, exit 1, raised in Needs you”. The exit code is all this page shows of the result; the check’s output is not kept here (open question for the service: a short redacted tail?).',
    _detail('Redirect tests', 'failing', True,
            ('Failing: raised in Needs you', 'It turned failing on Sat 7 Nov at 14:02: the check exited 1 and the one before it exited 0. That change was raised once, in Needs you, at 14:02.'), 'amber',
            _f(checked='Sat 7 Nov, 14:02 · exit 1', nxt='Sat 7 Nov, 15:02'), _hist([_H_FAIL14, _H_REC6, _H_FAIL5, _H_BASE]), action='Open in Needs you'))
_fr('watch-failing-template', 'A watch that turned failing: started the crew template',
    'The other action. “Main build” is set to Start the crew template (Fix failing CI): at 14:02 the check turned failing and one run of that template started (Running · 3 min). The banner says so and has one action, Open the run. '
    'The run is a normal background run with its own budget and daily budget, so it can be refused like any start (daily budget spent, a run already running, no trusted folder: ' + _CORE + 'background_listeners.rs “refused” rows); a watch whose start is refused is meant to say so in its change row. '
    'The change is meant to start one run, however many checks follow it while the result stays failing.',
    _detail('Main build', 'failing', True,
            ('Failing: started Fix failing CI', 'It turned failing on Sat 7 Nov at 14:02: the check exited 1 and the one before it exited 0. That change started one run of the Fix failing CI template at 14:02. The run is Running · 3 min, with its own budget.'), 'amber',
            _f(cmd='npm run build', onfail='Start the crew template: Fix failing CI', checked='Sat 7 Nov, 14:02 · exit 1', nxt='Sat 7 Nov, 15:02'),
            _hist([('Sat 7 Nov, 14:02', 'Passing → Failing', '1', 'Started the Fix failing CI template.'), ('Thu 5 Nov, 09:05', 'First check → Passing', '0', 'Baseline. Nothing started.')]),
            action='Open the run'))
_fr('watch-still-failing', 'A watch that is still failing: no repeat',
    'Two more checks, at 15:02 and 16:02, exited 1 like the one at 14:02. That is not a change, so the change list has no new row and nothing is raised: the banner says it already raised, and when. '
    'A watch is meant to raise again only after a check passes and a later one fails. The state chip stays Failing; the Needs you row from 14:02 is the one place that still asks for the person.',
    _detail('Redirect tests', 'failing', True,
            ('Still failing: already raised', 'The checks at 14:02, 15:02 and 16:02 all exited 1. It raised once, at 14:02, and is meant not to raise again until a check passes and a later one fails.'), '',
            _f(checked='Sat 7 Nov, 16:02 · exit 1', nxt='Sat 7 Nov, 17:02'), _hist([_H_FAIL14, _H_REC6, _H_FAIL5, _H_BASE],
            foot='<span style="color:var(--t3);font-size:12px">The checks at 15:02 and 16:02 found the same result as the one before and are not listed.</span>')))
_fr('watch-recovered', 'A watch that recovered',
    'The check at 17:02 exited 0 after failing since 14:02: back to Passing. A recovery raises nothing and starts nothing. The banner says how long it was failing and that it raised once; the change list has the row “Failing → Passing”. '
    'If it fails again that is a new change and raises again. Whether the Needs you row from 14:02 clears itself on recovery is an open question for the service; nothing here promises it.',
    _detail('Redirect tests', 'passing', True,
            ('Recovered: passing again', 'The check at 17:02 exited 0. It was failing from 14:02 to 17:02 and raised once, at 14:02. Recovering raises nothing. If it fails again, that is a new change and raises again.'), '',
            _f(checked='Sat 7 Nov, 17:02 · exit 0', nxt='Sat 7 Nov, 18:02'), _hist([_H_RECOVER17, _H_FAIL14, _H_REC6, _H_FAIL5, _H_BASE])))
_fr('watch-paused', 'A watch that is paused',
    'Off is Paused: no check runs, no row is raised, and nothing is read from the project. “Docs links” was failing and had raised when it was turned off, so the banner keeps that. '
    'When it is turned on, the next check is meant to be compared with that last result: still failing raises nothing, passing is a recovery (open question for the service; the listeners today treat a crew turned on later as seeing a new event). The change list has the row for the person’s turn-off.',
    _detail('Docs links', 'paused', False,
            ('Paused: it is off', 'No check runs while it is off. Its last result was failing since Fri 6 Nov at 15:04 and it raised then. When you turn it on, the next check is compared with that last result.'), '',
            _f(cmd='npm run docs:links', every='24 hours', checked='Fri 6 Nov, 15:04 · exit 1', nxt='None while it is off'),
            _hist([('Sat 7 Nov, 09:30', 'Turned off by you', '—', 'No more checks.'), ('Fri 6 Nov, 15:04', 'Passing → Failing', '1', 'Raised in Needs you.'), ('Thu 5 Nov, 15:04', 'First check → Passing', '0', 'Baseline. Nothing raised.')])))
_fr('watch-command-error', 'A watch whose command could not run',
    'A command that could not run is not a failing result: the chip is Could not run (amber), the banner says why in a code-owned word and says nothing was raised, and the last result stays what it was. '
    'The reason words are examples (could not start, did not finish in time, refused now by the command rules, folder not trusted); the service chooses them and the page never prints the command’s output. '
    'Open question for the service: should several errors in a row raise one row in Needs you? As drawn, a watch that cannot run is visible only here and in the list.',
    _detail('Lockfile check', 'error', True,
            ('Could not run', 'The check at 12:02 could not start the command. This is not a failing result: nothing was raised and the last result stays Passing. The next check is at 18:02.'), '',
            _f(cmd='npm ci --dry-run', every='6 hours', checked='Sat 7 Nov, 12:02 · could not start', nxt='Sat 7 Nov, 18:02'),
            _hist([('Sat 7 Nov, 12:02', 'Passing → Could not run', '—', 'Not raised: the result is unchanged.'), ('Thu 5 Nov, 09:10', 'First check → Passing', '0', 'Baseline. Nothing raised.')])))
_fr('watch-history', 'A watch’s changes over time',
    'The change list on its own: only changes of result are rows (a baseline, a failure, a recovery; a person’s turn-off is a row too, as in watch-paused), newest first, each with the exit code and what the watch did: raised in Needs you, started the template, or nothing. '
    'A long quiet stretch is one line, not a row per check. The list is meant to show each change once; it is the record that “once per change” held.',
    _page('<div class="frh"><span style="color:var(--t3);font-size:12px;display:inline-flex;align-items:center;gap:4px"><svg class="ic sm" aria-hidden="true"><use href="#i-left"/></svg>Background crews</span><b>Redirect tests</b>'
          '<span class="cwpv">Watch</span><span class="cwpv">Preview</span></div>'
          + _hist([_H_RECOVER17, _H_FAIL14, _H_REC6, _H_FAIL5, _H_BASE], foot='<span style="color:var(--t3);font-size:12px">Checks that found the same result as the one before are not listed.</span>'), 720))

# ---------------------------------------------------------------- Needs you
_NY = SECTIONS[_w_idx('needsyou-background')][4]
_a = _NY.index('<div style="padding:12px 20px;display:flex;flex-direction:column;gap:8px;overflow:hidden;min-height:0">')
_b = _NY.index('<div class="nyi"><span class="rk">2</span>')
assert _NY.count('<span class="rk">1</span>') == 1
_NY = _NY[:_a] + ('<div style="padding:12px 20px;display:flex;flex-direction:column;gap:8px;overflow:hidden;min-height:0"><div class="nyi"><span class="rk">1</span><div class="tt"><b>Watch failing: Redirect tests</b>'
                  '<div class="m"><span>Watch · Redirect tests · turned failing Sat 7 Nov, 14:02</span></div>'
                  '<div class="cost">The check exited 1; the one before it exited 0. This is raised once for this change and is meant not to repeat while the check keeps failing.</div></div>'
                  '<div class="ac"><span class="btn">Open</span></div></div>') + _NY[_b:]
_NY = _w_sub(_NY, '<h3>Crew<span class="cwpv">Preview</span></h3>', '<h3>Crew<span class="cwpv">Preview</span>' + _PL + '</h3>')
_fr('watch-needsyou', 'Needs you: a watch turned failing',
    'The row a watch raises when it turns failing with Raise Needs you: “Watch failing”, its source (“Watch · ” and the watch’s name, no engine), the change in one sentence and one action, Open, which opens the watch (watch-failing). '
    'It carries no risk or reversibility chip. The second row is the existing “Needs approval” row of needsyou-background, so the inbox still counts 2. This row is Planned.',
    _NY, group='9. Needs you')

# ---------------------------------------------------------------- insert
_have = {s[1] for s in SECTIONS}
_added = []
for _g, _i, _t, _d, _h in _FRAMES:
    if _i in _have:
        continue
    _anchor = 'needsyou-background' if _g == '9. Needs you' else 'background-budget-stopped'
    _pos = _w_idx(_anchor) + 1
    while _pos < len(SECTIONS) and SECTIONS[_pos][1].startswith('watch-'):
        _pos += 1
    SECTIONS.insert(_pos, (_g, _i, _t, _d, _h))
    _added.append(_i)
_new_ids = [f[1] for f in _FRAMES]
assert len(_new_ids) == len(set(_new_ids)) == 16
_old = [s for s in SECTIONS if s[1] not in set(_new_ids)]
assert _old == _W_BEFORE or all(a == b for a, b in zip(_old, [s for s in _W_BEFORE if s[1] not in set(_new_ids)])), 'kc6: an existing section changed'
assert all(any(s[1] == i for s in SECTIONS) for i in _new_ids)
print('crew KC6 watches: new %d: %s' % (len(_added), ', '.join(_added)))
