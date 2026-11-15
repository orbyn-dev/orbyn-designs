"""Planner narrow frames, part 2 (Anh via Engineering 1, 2026-11-12).

Draws what v69 left open:
  1 Tasks below 640 px: the Filters pill opens a bottom sheet (Status, List, Priority, Due, Tags as chip groups, Clear and
    Done), the pill shows a count, an active-filter chip row, and the search icon expands an inline field that replaces the
    title row (results and an empty-results state).
  2 Calendar month below 600 px: a tap rings the day (2 px, main text colour) and opens its agenda over the page (below 880 px):
    back arrow, date, events and tasks, an Add menu (Event, Task), and an empty day.
  3 The narrow Today, Tasks and Projects frames keep the page header where the full-width frames have it (28 px across, 22 px
    down); the week frames say the grid opens scrolled to 07:00.
Also makes the month data agree with the Today frame (Sat 7 has seven items, Tue 10 has three) and updates the Components section
"Narrow content widths".

Idempotent. Run from the repo root. Reuses the helpers of kit/fix_planner_narrow.py.
"""
import re

BASE = open('kit/fix_planner_narrow.py').read()
BASE = BASE[:BASE.index('\n\nfor p, fn in [')]
ns = {}
exec(compile(BASE, 'kit/fix_planner_narrow.py', 'exec'), ns)
ic, span, section, window, parts, ph, sheet = (ns[k] for k in ['ic', 'span', 'section', 'window', 'parts', 'ph', 'sheet'])
tr, SW, BTN, GH, add_nav, dots, cal_head = (ns[k] for k in ['tr', 'SW', 'BTN', 'GH', 'add_nav', 'dots', 'cal_head'])

MARK = '/* Narrow filters and day agenda (2026-11-12)'
CSS = MARK + ''': scoped to .nw. */
.nw.n28 .ph{padding:22px 28px 6px}
.nw.n28 .filters{padding:4px 28px 10px}
.nw.n28 .tbl{padding:0 28px}
.nw.n28 .cols{padding:10px 28px 24px}
.nw.n28 .grid4.two{padding:4px 28px 0}
.nw .month .md.sel{box-shadow:inset 0 0 0 2px var(--t1)}
.nw .actv{display:flex;align-items:center;gap:6px;padding:0 28px 10px;flex-wrap:wrap}
.nw .actv .pill svg{width:12px;height:12px;color:var(--t3)}
.nw .sheetp{position:static;display:flex;flex-direction:column;background:var(--main);border-radius:22px 22px 0 0;padding:10px 28px 22px;gap:4px;max-height:100%;box-sizing:border-box;box-shadow:0 -10px 40px rgba(0,0,0,.18),0 0 0 1px var(--line2)}
.nw .sheetp .grab{width:36px;height:4px;border-radius:2px;background:var(--line2);margin:0 auto 6px}
.nw .sheetp .fh{display:flex;align-items:baseline;justify-content:space-between;padding:2px 0 0}
.nw .sheetp .fh b{font-weight:500;font-size:16px;color:var(--t1)}
.nw .sheetp .fh span{font-size:12px;color:var(--t3)}
.nw .sheetp .bh{padding:10px 0 6px}
.nw .cg{display:flex;flex-wrap:wrap;gap:6px}
.nw .fbar{display:flex;gap:8px;justify-content:flex-end;padding-top:14px}
.nw .srow{display:flex;align-items:center;gap:8px;padding:22px 28px 10px}
.nw .srow .field{flex:1;min-width:0;height:36px;gap:8px;color:var(--t1)}
.nw .srow .field .x{margin-left:auto;color:var(--t3);display:inline-flex}
.nw .hl{background:var(--sel);border-radius:3px;padding:0 2px;font-weight:500}
.nw .nores{display:flex;flex-direction:column;align-items:center;gap:8px;padding:64px 28px;text-align:center;color:var(--t3)}
.nw .nores b{font-weight:500;color:var(--t1);font-size:14px}
.nw .agttl{display:flex;align-items:baseline;gap:10px;padding:2px 0 6px}
.nw .agttl b{font-weight:500;font-size:20px;color:var(--t1)}
.nw .agttl span{font-size:12.5px;color:var(--t3)}
.nw .agempty{display:flex;flex-direction:column;align-items:center;gap:8px;padding:56px 0;text-align:center;color:var(--t3)}
.nw .agempty b{font-weight:500;color:var(--t1);font-size:14px}
.nw .menu .mi svg{width:15px;height:15px}
'''

TASKS = [  # title, list (colour, name), due, owner, extra
    ('Review the Q2 budget', (1, 'Work'), 'Overdue 1d', 'You', dict(amber=True)),
    ('Send the launch brief to Priya', (1, 'Work'), 'Today 12:00', 'You', {}),
    ('Fix the sign-up email bug', (1, 'Work'), 'Today 17:00', 'You', {}),
    ('Book a table for the book club', (3, 'Book club'), 'Today', 'Maya', dict(blocked=True)),
    ('Choose kitchen tiles', (3, 'Home renovation'), 'Mon 9', 'You', {}),
    ('Prepare the launch slides', (1, 'Work'), 'Thu 12', 'You', {}),
    ('Book the dentist', (2, 'Personal'), 'Fri 13', 'You', {}),
]
COLS = '22px minmax(0,1fr) 84px 44px'
HEAD = '<div class="tr h" style="grid-template-columns:%s"><span></span><span>Task</span><span>Due</span><span>Owner</span></div>' % COLS


def rows_for(idx, hl=None):
    out = ''
    for i in idx:
        t, lst, due, own, ex = TASKS[i]
        if hl:
            t = t.replace(hl, '<span class="hl">%s</span>' % hl)
        out += tr(COLS, t, lst, due, own, **ex)
    return out


def filt_bar(label, on):
    return ('<div class="filters"><span class="pill on">List</span><span class="pill">Board</span><span style="flex:1"></span>'
            '<span class="pill%s">%s</span><span class="pill" aria-label="Search tasks">%s</span></div>' % (' on' if on else '', label, ic('search')))


def chips(*items):
    return '<div class="cg">%s</div>' % ''.join('<span class="pill%s">%s</span>' % (' on' if on else '', t) for t, on in items)


def group(title, *items):
    return '<div class="bh"><b>%s</b><span></span></div>%s' % (title, chips(*items))


def tasks_filters_sheet():
    base = (ph('Tasks', '7 open', GH('View options') + BTN('Add a task')) + filt_bar('Filters', False)
            + '<div class="tbl">' + HEAD + rows_for([0, 1, 2, 3, 4, 5, 6]) + '</div>')
    sh = ('<div class="scrim bottom"><div class="sheetp">'
          '<div class="grab"></div><div class="fh"><b>Filters</b><span>2 selected</span></div>'
          + group('Status', ('Open', True), ('Done', False), ('Blocked', False))
          + group('List', ('Work', True), ('Personal', False), ('Home renovation', False), ('Book club', False), ('Errands', False))
          + group('Priority', ('High', False), ('Medium', False), ('Low', False), ('None', False))
          + group('Due', ('Overdue', False), ('Today', True), ('Next 7 days', False), ('No date', False))
          + group('Tags', ('#work', False), ('#home', False), ('#errands', False), ('#urgent', False), ('More…', False))
          + '<div class="fbar"><span class="ghost lg">Clear</span><span class="btn" style="height:40px;padding:0 20px;border-radius:12px;font-size:13.5px">Done</span></div>'
          '</div></div>')
    return '<main class="sheet">%s%s</main>' % (base, sh)


def tasks_active_sheet():
    chip = lambda t: '<span class="pill sm">%s%s</span>' % (t, ic('x'))
    actv = '<div class="actv">%s%s<span class="ghost sm">Clear all</span></div>' % (chip('Work'), chip('Today'))
    return sheet(ph('Tasks', '2 of 7 open', GH('View options') + BTN('Add a task')) + filt_bar('Filters · 2', True) + actv
                 + '<div class="tbl">' + HEAD + rows_for([1, 2]) + '</div>')


def search_head(q):
    return ('<div class="srow"><span class="icb" aria-label="Back">%s</span><div class="field">%s<span>%s</span><span class="x" aria-label="Clear">%s</span></div>'
            '<span class="ghost">Cancel</span></div>' % (ic('left'), ic('search'), q, ic('x')))


def tasks_search_sheet():
    return sheet(search_head('launch') + '<div class="nwhint" style="padding:0 28px 6px">2 tasks match “launch”</div><div class="tbl" style="padding:0 28px">'
                 + HEAD + rows_for([1, 5], hl='launch') + '</div>')


def tasks_search_empty_sheet():
    return sheet(search_head('invoices') + '<div class="nores"><b>No tasks match “invoices”</b><span>Try a task name, a list or a tag.</span>'
                 '<span class="ghost">Clear search</span></div>')


# ----- Month and the day agenda ------------------------------------------------------------------------------------------
EV = {3: ([1], 0), 4: ([3], 0), 5: ([1, 2], 0), 6: ([3], 0), 7: ([1, 2, 3], 4), 8: ([2], 0), 9: ([1, 2, 3], 1), 10: ([1, 1, 2], 0),
      11: ([2], 0), 12: ([1], 0), 13: ([2], 0), 16: ([1], 0)}


def month_sheet2():
    cells = ''.join('<div class="mh">%s</div>' % d for d in ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'])
    cells += ''.join('<div class="md out"><span class="n">%d</span></div>' % d for d in [26, 27, 28, 29, 30, 31])
    for d in range(1, 31):
        cls = 'md' + (' today' if d == 7 else '') + (' sel' if d == 10 else '')
        cells += '<div class="%s"><span class="n">%d</span>%s</div>' % (cls, d, dots(*EV[d]) if d in EV else '')
    return sheet(cal_head('') + '<div class="month">' + cells + '</div>')


def arow(time, kind, title, meta, done=False):
    mark = '<span class="sw" style="background:var(--c%d)"></span>' % kind if kind else '<span class="check%s"></span>' % (' done' if done else '')
    return ('<div class="row" style="grid-template-columns:44px 16px minmax(0,1fr) auto"><span class="time">%s</span>%s<span class="what">%s</span><span class="meta">%s</span></div>'
            % (time, mark, title, meta))


def agenda_sheet(title, sub, events, tasks, menu=False):
    top = ('<div class="pnltop"><span class="ghost sm">%s Calendar</span><span style="flex:1"></span><span class="btn">%s Add %s</span></div>'
           % (ic('left'), ic('plus'), ic('down')))
    if events or tasks:
        body = ('<div class="agttl"><b>%s</b><span>%s</span></div>' % (title, sub)
                + '<div class="bh"><b>Events</b><span>%d</span></div>' % len(events) + ''.join(events)
                + '<div class="bh"><b>Tasks</b><span>%d</span></div>' % len(tasks) + ''.join(tasks))
    else:
        body = ('<div class="agttl"><b>%s</b><span>%s</span></div><div class="agempty"><b>Nothing on %s.</b><span>Add an event or a task for the day.</span></div>'
                % (title, sub, title))
    mn = ('<div class="menu" style="top:50px;right:28px;width:190px"><div class="mi">%s Event</div><div class="mi">%s Task</div></div>' % (ic('cal'), ic('check'))
          if menu else '')
    return '<main class="sheet">%s<div class="pnlbody">%s</div>%s</main>' % (top, body, mn)


AG_EVENTS = [arow('10:00', 2, 'Vendor call', '30 min')]
AG_TASKS = [arow('Any', 0, 'Order the printer ink', 'Errands'), arow('Any', 0, 'Confirm the venue', 'Work')]


def new_frames(s):
    tb, side = parts(s)
    W = lambda label, sb, h, sh: window(tb, side, label, sb, h, sh).replace('has-side nw"', 'has-side nw n28"', 1)
    Wm = lambda label, sb, h, sh: window(tb, side, label, sb, h, sh)
    tasks = [
        ('p-narrow-tasks-filters-480', 'Narrow · Tasks filters at 480',
         'Below 640 px the filters collapse into one Filters pill. It opens a bottom sheet that rises over the list: Status, List, Priority, Due and Tags as chip groups '
         '(several chips per group can be on; Open is the default status), with Clear and Done at the bottom. Done closes the sheet and the list is already filtered, live. '
         'The pill shows how many filters are not at their default (see p-narrow-tasks-filters-active-480). Esc or a tap on the dimmed list closes the sheet.',
         W('Tasks', 420, 760, tasks_filters_sheet())),
        ('p-narrow-tasks-filters-active-480', 'Narrow · Tasks with filters at 480',
         'Two filters on (List Work, Due Today): the pill reads “Filters · 2” and is filled, a row of chips under it names each filter with a remove icon, and Clear all removes both. '
         'The count in the title row reads “2 of 7 open”. Status Open is the default and is not counted or shown as a chip.',
         W('Tasks', 420, 600, tasks_active_sheet())),
        ('p-narrow-tasks-search-480', 'Narrow · Tasks search at 480',
         'The search icon expands an inline field that replaces the title row: a back arrow, the field with a clear icon, and Cancel. Results appear as you type, the matching text is highlighted, '
         'and a line says how many tasks match. Back or Cancel returns to the list with its filters unchanged. Below 640 px only; from 640 px the search pill keeps its label.',
         W('Tasks', 420, 600, tasks_search_sheet())),
        ('p-narrow-tasks-search-empty-480', 'Narrow · Tasks search, no results at 480',
         'A search with no matches says “No tasks match “…”” with the typed text, a hint, and Clear search. Same pattern as the files search in Orbyn Engineering.',
         W('Tasks', 420, 520, tasks_search_empty_sheet())),
    ]
    month = [
        ('p-narrow-month-agenda-480', 'Narrow · Calendar day agenda at 480',
         'Tapping a day in the month rings it (2 px, main text colour) and opens its agenda over the page, because the page is narrower than 880 px: a back arrow to Calendar, the date, '
         'the day’s events and tasks in the usual row styles, and an Add button. Back returns to the month with the ring still on the day. From 880 px the agenda is the 420 px side panel.',
         Wm('Calendar', 420, 640, agenda_sheet('Tue 10 Nov', '1 event · 2 tasks', AG_EVENTS, AG_TASKS))),
        ('p-narrow-month-agenda-600', 'Narrow · Calendar day agenda at 600',
         'The same agenda at 600 px of content, with the Add menu open: Event and Task. Choosing one opens its panel over the agenda (see p-narrow-task-panel-600).',
         Wm('Calendar', 300, 640, agenda_sheet('Tue 10 Nov', '1 event · 2 tasks', AG_EVENTS, AG_TASKS, menu=True))),
        ('p-narrow-month-agenda-empty-480', 'Narrow · Calendar day agenda, empty day at 480',
         'A day with nothing on it says “Nothing on {date}.” (here Sun 15 Nov) with a line inviting an event or a task; Add stays in the top row.',
         Wm('Calendar', 420, 520, agenda_sheet('Sun 15 Nov', '', [], []))),
    ]
    return tasks, month


def rebuild_stage(s, sid, app):
    a, b = span(s, sid)
    sec = s[a:b]
    k = sec.index('<div class="stage">') + len('<div class="stage">')
    return s[:a] + sec[:k] + app + '</div></section>' + s[b:]


def edit_text(s, sid, old, new, count=1):
    a, b = span(s, sid)
    sec = s[a:b]
    assert old in sec, (sid, old)
    return s[:a] + sec.replace(old, new, count) + s[b:]


def planner(s):
    if 'id="p-narrow-tasks-filters-480"' in s:
        return s
    i = s.index('</style>')
    s = s[:i] + CSS + s[i:]
    # 1 header offset: today, tasks and projects keep the full-width header position
    for sid in ['p-narrow-today-480', 'p-narrow-tasks-480', 'p-narrow-tasks-600', 'p-narrow-projects-480']:
        a, b = span(s, sid)
        sec = s[a:b].replace('has-side nw"', 'has-side nw n28"', 1).replace('<div style="padding:10px 20px">', '<div style="padding:10px 28px">')
        sec = sec.replace('</p><div class="stage">', ' The page header sits 28 px from the sides and 22 px from the top, where the full-width frames have it.</p><div class="stage">', 1)
        s = s[:a] + sec + s[b:]
    # 2 week grid opens at 07:00
    for sid in ['p-narrow-week-480', 'p-narrow-week-600']:
        s = edit_text(s, sid, '</p><div class="stage">', ' The grid opens scrolled to 07:00.</p><div class="stage">')
    # 3 month data, ring, agenda pointer
    tb, side = parts(s)
    for sid, sb in [('p-narrow-month-480', 420), ('p-narrow-month-600', 300)]:
        s = rebuild_stage(s, sid, window(tb, side, 'Calendar', sb, 740, month_sheet2()))
    s = edit_text(s, 'p-narrow-month-480', '(10 Nov has five)', '(Sat 7 has seven items: three dots and “+4”)')
    s = edit_text(s, 'p-narrow-month-480', 'opens its agenda in the panel, which covers the page below 880 px (see p-narrow-task-panel-480)',
                  'opens its agenda over the page, which is narrower than 880 px (see p-narrow-month-agenda-480)')
    s = edit_text(s, 'p-narrow-month-480', 'The selected day has a ring.', 'The selected day has a 2 px ring in the main text colour.')
    # 4 new frames
    tasks, month = new_frames(s)
    html = ''.join(section(*f[:3], f[3]) for f in tasks)
    a, b = span(s, 'p-narrow-tasks-600')
    s = s[:b] + html + s[b:]
    html = ''.join(section(*f[:3], f[3]) for f in month)
    a, b = span(s, 'p-narrow-month-600')
    s = s[:b] + html + s[b:]
    s = add_nav(s, 'p-narrow-tasks-600', [(f[0], f[1]) for f in tasks])
    s = add_nav(s, 'p-narrow-month-600', [(f[0], f[1]) for f in month])
    return s.replace('228 screens', '235 screens', 1)


def cmp(title, spec, inner):
    return '<div class="cmp"><h5>%s</h5><div class="spec">%s</div>%s</div>' % (title, spec, inner)


def components(s):
    if 'Filters and search' in s:
        return s
    old = 'Side padding is 20 px below 560 px and 28 px above.'
    assert old in s
    s = s.replace(old, 'The page header sits 28 px from the sides and 22 px from the top at every width, as in the full-width frames.')
    cards = (cmp('Filters and search', 'breakpoint 640', '<p>Below 640 px the filters collapse into one Filters pill with a count (“Filters · 2”). It opens a bottom sheet with chip groups Status, List, Priority, Due and Tags, and Clear and Done. Active filters show as a chip row under the pill. The search icon expands an inline field that replaces the title row; no results reads “No tasks match “…””.</p>')
             + cmp('Day agenda', 'breakpoint 880', '<p>Below 880 px a tap on a month day rings it (2 px, main text colour) and opens its agenda over the page: back arrow, date, events and tasks, and an Add menu (Event, Task). An empty day reads “Nothing on {date}.” From 880 px it is the 420 px side panel.</p>'))
    a = s.index('id="narrow-content"')
    k = s.index('cmp"><h5>Headers', a)
    k = s.rindex('<div class="', a, k)
    return s[:k] + cards + s[k:]


for p, fn in [('artifacts/planner-designs.html', planner), ('artifacts/components.html', components)]:
    t0 = open(p).read()
    t1 = fn(t0)
    if t1 != t0:
        open(p, 'w').write(t1)
        print(p, 'updated')
