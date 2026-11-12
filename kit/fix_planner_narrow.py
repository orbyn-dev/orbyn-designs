"""Planner at narrow content widths (Anh via Engineering 1, 2026-11-12).

With the resizable sidebar (180 to 420) and the 900 px window minimum, the content sheet can be about 480 px wide.
This draws it. Decisions:
  1 Task and event panel on a sheet narrower than 880 px covers the page like the phone panel (back arrow, same actions);
    from 880 it stays the 420 px side panel.
  2 Calendar week below 760 px shows 3 days (today and the next two); from 760 the full week with its 540 px minimum grid.
  3 Month below a 90 px cell shows up to 3 colour dots and +n; a tap opens the day's agenda in the panel.
  4 Tasks and Projects below 640 px drop List, Priority and Next; the list or next task shows under the title in muted text.
  5 Board lanes keep 260 px, scroll sideways with snap, lane header sticky; the page never scrolls sideways.
  Headings and buttons never wrap; header actions drop to the next line when there is no room.

Idempotent. Run from the repo root. Adds a scoped CSS block (.nw), thirteen Planner frames after p-sidebar-max, their nav
links, a Components section "Narrow content widths" and the screen count.
"""
import re

MARK = '/* Narrow content widths (2026-11-12)'
CSS = MARK + ''': scoped to .nw so no designed size changes. */
.nw .ph{flex-wrap:wrap;row-gap:8px;padding:18px 20px 6px}
.nw .ph h3,.nw .ph .sub{white-space:nowrap}
.nw .ph .acts{margin-left:auto}
.nw .btn,.nw .ghost,.nw .pill,.nw .pillx{white-space:nowrap}
.nw .filters{padding:4px 20px 10px;flex-wrap:nowrap;overflow:hidden}
.nw .pad{padding:6px 20px 20px}
.nw .pill.sm{height:26px;padding:0 9px}
.nw .nwbar{display:flex;align-items:center;gap:6px;padding:2px 20px 8px}
.nw .nwbar .rng{font-size:13px;color:var(--t2);white-space:nowrap}
.nw .nwbar .sp{flex:1}
.nw .nwhint{padding:0 20px 6px;font-size:11.5px;color:var(--t3)}
.nw .tbl{padding:0 20px}
.nw .tr{min-height:46px}
.nw .tr.h{min-height:26px}
.nw .tcell{display:flex;flex-direction:column;min-width:0;gap:1px}
.nw .tcell .ttl{overflow:hidden;text-overflow:ellipsis;white-space:nowrap;color:var(--t1)}
.nw .tcell .lst{display:flex;align-items:center;gap:5px;font-size:11.5px;color:var(--t3);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.nw .tr .due,.nw .tr .own{white-space:nowrap}
.nw .cols{grid-template-columns:minmax(0,1fr);gap:18px;padding:10px 20px 24px}
.nw .grid4.two{grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;padding:4px 20px 0}
.nw .month{padding:6px 20px 16px}
.nw .month .md{min-height:62px;padding:5px;gap:4px}
.nw .month .md.sel{box-shadow:inset 0 0 0 1.5px var(--t3)}
.nw .dots{display:flex;flex-wrap:wrap;gap:3px;align-items:center}
.nw .dots i{width:6px;height:6px;border-radius:50%;display:inline-block}
.nw .dots em{font-style:normal;font-size:10.5px;color:var(--t3);margin-left:1px}
.nw .nwboard{display:flex;gap:12px;overflow-x:auto;scroll-snap-type:x mandatory;scroll-padding-left:20px;padding:6px 20px 8px;flex:1;min-height:0}
.nw .nwboard .lane{flex:0 0 260px;scroll-snap-align:start;max-height:100%;overflow:hidden;align-self:flex-start}
.nw .nwboard .lane h5{position:sticky;top:0;background:linear-gradient(var(--raise),var(--raise)),var(--main)}
.nw .nwtrack{height:4px;margin:0 20px 14px;border-radius:999px;background:var(--line)}
.nw .nwtrack i{display:block;height:4px;border-radius:999px;background:var(--line2)}
.nw .catrow{justify-content:space-between;color:var(--t1);margin:2px 0 4px}
.nw .catrow .t3{color:var(--t3)}
.nw .catlist .nav{height:40px}
.nw .pnltop{display:flex;align-items:center;gap:8px;height:44px;padding:0 14px;border-bottom:1px solid var(--line)}
.nw .pnlbody{padding:14px 20px;display:flex;flex-direction:column;gap:5px;min-height:0;flex:1}
.nw .pnlbar{display:flex;gap:6px;justify-content:flex-end;padding:12px 20px;border-top:1px solid var(--line)}
.nw .pnlbody .kv{height:34px}
.nw .skip{display:none}
'''


def ic(n, cls='ic'):
    return '<svg class="%s" aria-hidden="true"><use href="#i-%s"/></svg>' % (cls, n)


def span(s, sid):
    a = s.index('<section id="%s"' % sid)
    return a, s.index('</section>', a) + len('</section>')


def balanced_end(t, start):
    depth = 0
    for m in re.finditer(r'<div\b|</div>', t[start:]):
        depth += 1 if m.group(0) != '</div>' else -1
        if depth == 0:
            return start + m.end()
    raise ValueError('unbalanced')


def add_css(s):
    if MARK in s:
        return s
    i = s.index('</style>')
    return s[:i] + CSS + s[i:]


def add_nav(s, after, items):
    m = re.search(r'<a href="#%s"[^>]*>[^<]*</a>' % re.escape(after), s)
    assert m, after
    return s[:m.end()] + ''.join('<a href="#%s">%s</a>' % x for x in items) + s[m.end():]


def rail(width):
    return ('<div class="sbrail" role="separator" aria-orientation="vertical" aria-label="Resize sidebar" tabindex="0" '
            'aria-valuemin="180" aria-valuemax="420" aria-valuenow="%d" style="left:%dpx"></div>' % (width, width - 8))


def wrap_labels(app):
    pat = re.compile(r'(<div class="nav[^"]*"[^>]*>)(<svg[^>]*>(?:<use[^>]*/>)?</svg>)([^<]+?)(\s*)(<span|</div>)')
    return pat.sub(lambda m: '%s%s<span class="lbl">%s</span>%s' % (m.group(1), m.group(2), m.group(3).rstrip(), m.group(5)), app)


def parts(s):
    """The title row and the sidebar of the Today frame, to reuse."""
    a, b = span(s, 'today')
    sec = s[a:b]
    k = sec.index('<div class="app', sec.index('<div class="stage">'))
    app = sec[k:balanced_end(sec, k)]
    t0 = app.index('<div class="tb">')
    tb = app[t0:balanced_end(app, t0)]
    a0 = app.index('<aside class="side">')
    side = app[a0:app.index('</aside>', a0) + 8]
    return tb, wrap_labels(side)


def side_for(side, label):
    side = side.replace('<div class="nav on">', '<div class="nav">')
    return re.sub(r'(<div class="nav)(")([^>]*>(?:<svg[^>]*>(?:<use[^>]*/>)?</svg>)?<span class="lbl">%s</span>)' % re.escape(label),
                  r'\1 on\2\3', side)


def window(tb, side, label, sb, h, sheet, th=''):
    return ('<div class="app uni has-side nw" style="width:902px;height:%dpx">%s<div class="body" style="grid-template-columns:%dpx minmax(0,1fr)">'
            '%s%s%s</div></div>' % (h, tb, sb, rail(sb), side_for(side, label), sheet))


def ph(title, sub='', acts=''):
    return ('<div class="ph"><h3>%s</h3>%s%s</div>' % (title, '<span class="sub">%s</span>' % sub if sub else '',
                                                    '<div class="acts">%s</div>' % acts if acts else ''))


def sheet(inner):
    return '<main class="sheet">%s</main>' % inner


def section(sid, title, text, app):
    return '<section id="%s"><h2>%s</h2><p>%s</p><div class="stage">%s</div></section>' % (sid, title, text, app)


SW = lambda c: '<span class="sw" style="background:var(--c%d)"></span>' % c
BTN = lambda t: '<span class="btn">%s%s</span>' % (ic('plus'), t)
GH = lambda t: '<span class="ghost">%s</span>' % t


# ----- Today ----------------------------------------------------------------------------------------------------------
def today_sheet():
    rows = ''.join([
        '<div class="row"><span class="time">09:00</span><span class="sw" style="background:var(--c1)"></span><span class="what">Team planning: spring launch</span><span class="meta">Room 3</span></div>',
        '<div class="row"><span class="time">12:00</span><span class="check"></span><span class="what">Send the launch brief to Priya</span><span class="meta">Work</span></div>',
        '<div class="row"><span class="time">13:00</span><span class="sw" style="background:var(--c2)"></span><span class="what">Lunch with Maya</span><span class="meta">1 h</span></div>',
        '<div class="row"><span class="time">15:00</span><span class="sw" style="background:var(--c3)"></span><span class="what">Book club</span><span class="meta">Library</span></div>',
        '<div class="row"><span class="time">17:00</span><span class="check"></span><span class="what">Fix the sign-up email bug</span><span class="meta">Work</span></div>',
        '<div class="row"><span class="time">Any</span><span class="check"></span><span class="what">Pick up dry cleaning</span><span class="meta">Errands</span></div>',
        '<div class="row"><span class="time">Any</span><span class="check done"></span><span class="what t4" style="text-decoration:line-through">Reply to the school about the trip</span><span class="meta">Done</span></div>',
    ])
    over = ('<div class="bh" style="padding-top:16px"><b style="color:var(--amber-text)">Overdue</b><span>1</span></div>'
            '<div class="row"><span class="time" style="color:var(--amber-text)">Fri</span><span class="check"></span><span class="what">Review the Q2 budget</span>'
            '<span class="meta" style="color:var(--amber-text);font-weight:500">1 day late</span></div>')
    nxt = ('<div class="bh"><b>Next 7 days</b><span></span></div>'
           + ''.join('<div class="kv"><span>%s</span><b>%s</b></div>' % x for x in [
               ('Sun 8', 'Birthday candles'), ('Mon 9', '3 tasks · 1 event'), ('Tue 10', '2 tasks · 1 event'),
               ('Wed 11', 'Send the deposit'), ('Thu 12', 'Prepare the launch slides'), ('Fri 13', 'Dentist 15:00')])
           + '<div class="bh" style="padding-top:16px"><b>Progress</b><span></span></div>'
           '<div class="kv"><span>Spring launch</span><b>70% · goal today</b></div><div class="meter"><i style="width:70%"></i></div>')
    stats = ('<div class="grid4 two"><div class="stat"><small>Today</small><b>6</b></div>'
             '<div class="stat"><small>Overdue</small><b style="color:var(--amber-text)">1</b></div>'
             '<div class="stat"><small>Coming up</small><b>11</b></div><div class="stat"><small>Done today</small><b>1</b></div></div>')
    return sheet(ph('Good morning, Sam', 'Sat 7 Nov · 3 events, 4 tasks',
                    '<span class="pillx">Synced · 3 devices</span>' + BTN('New task'))
                 + stats + '<div class="cols"><div class="blk"><div class="bh"><b>Today</b><span>Sat 7 Nov</span></div>' + rows + over
                 + '</div><div class="blk">' + nxt + '</div></div>')


# ----- Tasks ----------------------------------------------------------------------------------------------------------
def tr(cols, title, lst, due, own, done=False, amber=False, blocked=False):
    check = '<span class="check done"></span>' if done else '<span class="check"></span>'
    tt = '<span class="ttl%s">%s</span>' % (' t4' if done else '', title)
    if done:
        tt = '<span class="ttl t4" style="text-decoration:line-through">%s</span>' % title
    sub = '<span class="lst">%s%s%s</span>' % (SW(lst[0]), lst[1], ' · Blocked' if blocked else '')
    return ('<div class="tr" style="grid-template-columns:%s%s"><span>%s</span><span class="tcell">%s%s</span><span><span class="due%s">%s</span></span>'
            '<span class="own">%s</span></div>' % (cols, ';opacity:.55' if done else '', check, tt, sub, ' amber' if amber else '', due, own))


def tasks_sheet(wide):
    cols = '22px minmax(0,1fr) %dpx %dpx' % (96 if wide else 84, 56 if wide else 44)
    filt = ('<div class="filters"><span class="pill on">List</span><span class="pill">Board</span><span style="flex:1"></span>'
            '<span class="pill">Filters</span>'
            + ('<span class="pill">%s Search tasks</span>' % ic('search') if wide else '<span class="pill" aria-label="Search tasks">%s</span>' % ic('search'))
            + '</div>')
    head = '<div class="tr h" style="grid-template-columns:%s"><span></span><span>Task</span><span>Due</span><span>Owner</span></div>' % cols
    rows = ''.join([
        '<div class="bh" style="padding:8px 4px 4px"><b style="color:var(--amber-text)">Overdue</b><span>1</span></div>',
        tr(cols, 'Review the Q2 budget', (1, 'Work'), 'Overdue 1d', 'You', amber=True),
        '<div class="bh" style="padding:8px 4px 4px"><b>Today (planned or due)</b><span>3</span></div>',
        tr(cols, 'Send the launch brief to Priya', (1, 'Work'), 'Today 12:00', 'You'),
        tr(cols, 'Fix the sign-up email bug', (1, 'Work'), 'Today 17:00', 'You'),
        tr(cols, 'Book a table for the book club', (3, 'Book club'), 'Today', 'Maya', blocked=True),
        tr(cols, 'Reply to the school about the trip', (1, 'Work'), 'Today', 'You', done=True),
        '<div class="bh" style="padding:8px 4px 4px"><b>Next week</b><span>3</span></div>',
        tr(cols, 'Choose kitchen tiles', (3, 'Home renovation'), 'Mon 9', 'You'),
        tr(cols, 'Prepare the launch slides', (1, 'Work'), 'Thu 12', 'You'),
        tr(cols, 'Book the dentist', (2, 'Personal'), 'Fri 13', 'You'),
    ])
    return sheet(ph('Tasks', '7 open', GH('View options') + BTN('Add a task')) + filt
                 + '<div class="tbl">' + head + rows + '</div>'
                 '<div style="padding:10px 20px"><div class="field">Add a task: Call Sam tomorrow 3pm #work !high</div></div>')


# ----- Calendar -------------------------------------------------------------------------------------------------------
def view_pills(on):
    return ''.join('<span class="pill sm%s">%s</span>' % (' on' if v == on else '', v) for v in ['Month', 'Week', 'Day', 'Agenda'])


def cal_head(rng):
    top = ph('November 2026', 'Week 45' if rng else '', '<span class="ghost" aria-label="Calendars" title="Calendars" style="padding:0 9px">%s</span>' % ic('cal') + BTN('New event'))
    bar = ('<div class="nwbar"><span class="icb">%s</span>%s<span class="icb">%s</span><span class="sp"></span>%s</div>'
           % (ic('left'), '<span class="rng">%s</span>' % rng if rng else '', ic('right'), view_pills('Week' if rng else 'Month')))
    return top + bar


def slots():
    return '<div class="slot"></div>' * 11


def dcol(evs, now=None):
    return '<div class="dcol">%s%s%s</div>' % (slots(), evs, '<div class="now" style="top:%dpx"></div>' % now if now else '')


def ev(top, h, title, t, cls=''):
    st = 'top:%dpx;height:%dpx;white-space:nowrap;text-overflow:ellipsis' % (top, h)
    return '<div class="ev%s" style="%s">%s<small>%s</small></div>' % (' ' + cls if cls else '', st, title, t)


def week_sheet(wide):
    hours = ''.join('<div class="hr">%d:00</div>' % h for h in range(7, 18))
    cols = (dcol(ev(107, 98, 'Team planning', '9:00') + ev(315, 46, 'Lunch with Maya', '13:00', 'c2') + ev(419, 72, 'Book club', '15:00', 'c3'), now=133)
            + dcol('') + dcol(ev(107, 40, 'Launch stand-up', '9:00')))
    grid = ('<div class="cal" style="grid-template-columns:44px repeat(3,minmax(0,1fr));padding:8px 20px 0 12px">'
            '<div></div><div class="dh today">Sat <b>7</b></div><div class="dh">Sun<b>8</b></div><div class="dh">Mon<b>9</b></div><div>%s</div>%s</div>' % (hours, cols))
    hint = '<div class="nwhint">Showing 3 days. The full week appears when the page is 760 px wide or more.</div>'
    return sheet(cal_head('Sat 7 – Mon 9 Nov') + hint + grid)


def dots(cs, more=0):
    return '<span class="dots">%s%s</span>' % (''.join('<i style="background:var(--c%d)"></i>' % c for c in cs), '<em>+%d</em>' % more if more else '')


def month_sheet():
    ev = {3: ([1], 0), 4: ([3], 0), 5: ([1, 2], 0), 6: ([3], 0), 7: ([1, 3], 0), 10: ([1, 2, 3], 2), 11: ([4], 0), 12: ([1], 0), 16: ([1], 0)}
    cells = ''.join('<div class="mh">%s</div>' % d for d in ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'])
    cells += ''.join('<div class="md out"><span class="n">%d</span></div>' % d for d in [26, 27, 28, 29, 30, 31])
    for d in range(1, 31):
        cls = 'md' + (' today' if d == 7 else '') + (' sel' if d == 10 else '')
        cells += '<div class="%s"><span class="n">%d</span>%s</div>' % (cls, d, dots(*ev[d]) if d in ev else '')
    return sheet(cal_head('') + '<div class="month">' + cells + '</div>')


# ----- Projects, board, settings ---------------------------------------------------------------------------------------
def projects_sheet():
    cols = 'minmax(0,1fr) 84px 72px'
    rows = ''
    for c, name, nxt, due, pct in [(3, 'Home renovation', 'Choose kitchen tiles', 'Jan 30', 40), (1, 'Spring launch', 'Send the launch brief', 'Today', 70), (2, 'Summer trip', 'Book the flights', 'Mar 1', 15)]:
        rows += ('<div class="tr" style="grid-template-columns:%s"><span class="tcell"><span class="ttl">%s%s</span><span class="lst">Next · %s</span></span>'
                 '<span><span class="due">%s</span></span><span><div class="meter"><i style="width:%d%%"></i></div></span></div>'
                 % (cols, SW(c) + ' ', name, nxt, due, pct))
    head = '<div class="tr h" style="grid-template-columns:%s"><span>Project</span><span>Due</span><span>Done</span></div>' % cols
    filt = '<div class="filters"><span class="pill">%s Find a project</span><span class="pill on">Active</span><span class="pill">Done</span></div>' % ic('search')
    return sheet(ph('Projects', '3 active', BTN('New project')) + filt + '<div class="tbl">' + head + rows + '</div>')


def board_sheet():
    def card(t, m, extra=''):
        return '<div class="tcard"><span class="tt">%s</span><span class="m">%s</span>%s</div>' % (t, m, extra)
    lanes = (
        '<div class="lane"><h5>To do<span>3</span></h5>' + card('Prepare the launch slides', SW(1) + 'Work · Thu 12') + card('Renew library books', SW(4) + 'Personal · Fri 13')
        + card('Book the dentist', SW(2) + 'Personal · Fri 13') + '</div>'
        '<div class="lane"><h5>In progress<span>2</span></h5>' + card('Launch brief', SW(1) + 'Work · Today 12:00', '<div class="meter"><i style="width:60%"></i></div>')
        + card('Choose kitchen tiles', SW(3) + 'Home renovation · Mon 9') + '</div>'
        '<div class="lane"><h5>Blocked<span>1</span></h5>' + card('Book a table for the book club', SW(3) + 'Book club · Maya') + '</div>'
        '<div class="lane"><h5>Done<span>1</span></h5>' + card('<span class="t4" style="text-decoration:line-through">Reply to the school</span>', 'Today') + '</div>')
    return sheet(ph('Tasks', 'Board', GH('View options') + BTN('Add a task'))
                 + '<div class="filters"><span class="pill">List</span><span class="pill on">Board</span></div>'
                 + '<div class="nwboard">' + lanes + '</div><div class="nwtrack"><i style="width:38%"></i></div>')


def kvrow(a, b, last=False):
    return '<div class="kv" style="height:44px;%s"><span>%s</span><b>%s</b></div>' % ('' if last else 'border-bottom:1px solid var(--line)', a, b)


PL = '<span class="st planned"><i class="sd"></i>Planned</span>'


def settings_sheet():
    card = lambda *rows: '<div class="card" style="gap:0;padding:0 14px">' + ''.join(rows) + '</div>'
    body = ('<div class="field catrow"><span class="t3">Category</span><span>Planning %s</span></div>' % ic('right')
            + '<div class="bh"><b>Your week</b><span></span></div>'
            + card(kvrow('Week starts on', 'Monday'), kvrow('Days in the week view', '7 days'), kvrow('Working days', 'Mon to Fri ' + PL), kvrow('Day starts', '08:00 ' + PL, True))
            + '<div class="bh"><b>Defaults</b><span>' + PL + '</span></div>'
            + card(kvrow('New tasks go to', 'Inbox'), kvrow('Default reminder', 'At the due time'), kvrow('Show completed tasks', 'For 1 day', True))
            + '<div class="bh"><b>Appearance</b><span></span></div>'
            + card(kvrow('Theme', 'System'), kvrow('Dark theme', 'Dark · Dim', True)))
    return sheet(ph('Planning') .replace('<h3>', '<h3 style="font-size:18px">') + '<div class="pad">' + body + '</div>')


def settings_list_sheet():
    cats = ['Account', 'Planning', 'Notifications', 'Connected apps', 'Calendars', 'Tags', 'Privacy']
    items = ''.join('<div class="nav%s" style="justify-content:space-between"><span>%s</span>%s</div>' % (' on' if c == 'Planning' else '', c, ic('right')) for c in cats)
    return sheet(ph('Settings').replace('<h3>', '<h3 style="font-size:18px">')
                 + '<div class="pad"><div class="search">%s Find a setting</div><div class="catlist">%s</div></div>' % (ic('search'), items))


# ----- Task panel (covers the page) -------------------------------------------------------------------------------------
def panel_sheet():
    chk = lambda done, t: ('<div class="row" style="grid-template-columns:16px minmax(0,1fr) auto"><span class="check%s"></span><span class="what%s"%s>%s</span><span class="meta"></span></div>'
                           % (' done' if done else '', ' t4' if done else '', ' style="text-decoration:line-through"' if done else '', t))
    body = ('<div style="display:flex;align-items:center;gap:10px"><span class="check"></span><b style="font-weight:500;font-size:18px">Fix the sign-up email bug</b></div>'
            '<div class="kv"><span>Due</span><b>Today 17:00</b></div><div class="kv"><span>List</span><b>Work</b></div><div class="kv"><span>Tags</span><b class="t3">Add tag</b></div>'
            '<div class="kv"><span>Priority</span><b>High</b></div><div class="kv"><span>Repeat</span><b>Never</b></div><div class="kv"><span>Reminder</span><b>1 hour before</b></div>'
            '<div class="kv"><span>Status</span><b>To do</b></div>'
            '<div class="bh"><b>Checklist</b><span>1 of 3</span></div>' + chk(True, 'Reproduce it') + chk(False, 'Ship the fix') + chk(False, 'Tell support')
            + '<div class="bh"><b>Linked</b><span></span></div><div class="tcard"><span class="tt">%s Orbyn Engineering · thread “Sign-up email bug”</span>'
              '<span class="m">Created from Orbyn Engineering · opens there</span></div>' % ic('work')
            + '<div class="bh"><b>Notes</b><span></span></div><span class="t2" style="font-size:13px">The welcome email is sent twice when someone signs up with a passkey.</span>')
    return ('<main class="sheet"><div class="pnltop"><span class="ghost sm">%s Tasks</span></div><div class="pnlbody">%s</div>'
            '<div class="pnlbar"><span class="ghost red">Delete</span><span class="btn">Complete</span></div></main>' % (ic('left'), body))


def build(s):
    tb, side = parts(s)
    W = lambda label, sb, h, sh: window(tb, side, label, sb, h, sh)
    f = []
    f.append(('p-narrow-today-480', 'Narrow · Today at 480', 'Today when the content sheet is 480 px wide: the 900 px window minimum with the sidebar at its 420 px maximum. '
              'The four counts sit two by two, the day and the next 7 days stack in one column, the date in the title row shortens to “Sat 7 Nov” so the title never wraps, '
              'and the sync pill and New task drop to a second line because they do not fit beside the title. Below 560 px the content is one column; the frame is 902 px wide because it shows the whole window.',
              W('Today', 420, 980, today_sheet())))
    f.append(('p-narrow-tasks-480', 'Narrow · Tasks at 480', 'Tasks table at 480 px. Below 640 px the List and Priority columns drop, as on the phone, and the list name shows under the task title in muted text (with “Blocked” after it). '
              'Task, Due and Owner stay. The filters collapse to one Filters pill and a search icon. Headings and buttons never wrap.',
              W('Tasks', 420, 740, tasks_sheet(False))))
    f.append(('p-narrow-tasks-600', 'Narrow · Tasks at 600', 'Tasks table at 600 px (window 900, sidebar 300). Same dropped columns as 480, with a wider Due and Owner and the search pill keeping its label. With the default 224 sidebar at the 900 minimum the content is 676 px, so the full table with List and Priority returns from 640 px.',
              W('Tasks', 300, 740, tasks_sheet(True))))
    f.append(('p-narrow-week-480', 'Narrow · Calendar week at 480', 'Calendar week below 760 px shows 3 days (today and the next two), so the grid never scrolls sideways; the arrows move by one day and a quiet line says the full week returns from 760 px. '
              'The “This week” column is hidden below 760 px. From 760 px the full seven days stay as drawn, with the 540 px minimum grid.',
              W('Calendar', 420, 800, week_sheet(False))))
    f.append(('p-narrow-week-600', 'Narrow · Calendar week at 600', 'The same 3-day week at 600 px: wider columns, the same bar. Below 760 px it is always 3 days.',
              W('Calendar', 300, 800, week_sheet(True))))
    f.append(('p-narrow-month-480', 'Narrow · Calendar month at 480', 'Month at 480 px: cells are about 62 px wide, so each day shows up to 3 colour dots and “+n” for the rest (10 Nov has five). A tap on a day opens its agenda in the panel, which covers the page below 880 px (see p-narrow-task-panel-480). '
              'The selected day has a ring. Event text chips come back when a cell is 90 px wide or more (about 670 px of content).',
              W('Calendar', 420, 740, month_sheet())))
    f.append(('p-narrow-month-600', 'Narrow · Calendar month at 600', 'Month at 600 px: cells are about 80 px wide, still below 90 px, so still dots and “+n”. Chips with text appear from 90 px.',
              W('Calendar', 300, 740, month_sheet())))
    f.append(('p-narrow-projects-480', 'Narrow · Projects at 480', 'Projects at 480 px: the Next column drops and the next task shows under the project name in muted text; Due and Done stay.',
              W('Projects', 420, 520, projects_sheet())))
    f.append(('p-narrow-board-480', 'Narrow · Board at 480', 'Board at 480 px: lanes keep a readable 260 px width and scroll sideways with snap, the lane header stays at the top of its lane, and the next lane peeks in. '
              'Only the board scrolls sideways; the page never does.', W('Tasks', 420, 600, board_sheet())))
    f.append(('p-narrow-settings-480', 'Narrow · Settings at 480', 'Settings below 560 px: the category column stacks above the page as one “Category” row with a chevron; it opens the list (see p-narrow-settings-480-list).',
              W('Settings', 420, 760, settings_sheet())))
    f.append(('p-narrow-settings-480-list', 'Narrow · Settings categories at 480', 'The category list the Category row opens below 560 px: search at the top, one 40 px row per category, the current one marked. Choosing one returns to the page.',
              W('Settings', 420, 560, settings_list_sheet())))
    f.append(('p-narrow-task-panel-480', 'Narrow · Task panel at 480', 'Below 880 px the task and event panel covers the page like the phone panel: a back arrow in its top row returns to the list, and it has the same actions (Delete, Complete). '
              'From 880 px it stays the 420 px side panel beside the page. Esc closes it.', W('Tasks', 420, 780, panel_sheet())))
    f.append(('p-narrow-task-panel-600', 'Narrow · Task panel at 600', 'The same covering panel at 600 px of content; still below 880 px, so it covers the page.',
              W('Tasks', 300, 780, panel_sheet())))
    return f


def planner(s):
    if 'id="p-narrow-today-480"' in s:
        return s
    s = add_css(s)
    frames = build(s)
    html = ''.join(section(i, t, d, a) for i, t, d, a in frames)
    a, b = span(s, 'p-sidebar-max')
    s = s[:b] + html + s[b:]
    s = add_nav(s, 'p-sidebar-max', [(i, t) for i, t, _, _ in frames])
    return s.replace('215 screens', '228 screens', 1)


def cmp(title, spec, inner):
    return '<div class="cmp"><h5>%s</h5><div class="spec">%s</div>%s</div>' % (title, spec, inner)


def components(s):
    if 'id="narrow-content"' in s:
        return s
    facts = ''.join([
        cmp('Content width', 'window minus sidebar', '<p>The window minimum is 900 px and the sidebar is 180 to 420 px, so the content sheet is 480 to 720 px at the minimum window. Layouts follow the content width, not the window width.</p>'),
        cmp('Task and event panel', 'breakpoint 880', '<p>From 880 px of content the panel is the 420 px side panel beside the page. Below 880 px it covers the page like the phone panel: a back arrow in its top row and the same actions.</p>'),
        cmp('Calendar week', 'breakpoint 760', '<p>From 760 px: seven days with a 540 px minimum grid. Below 760 px: 3 days (today and the next two), arrows move by one day, no sideways scroll, and the “This week” column is hidden.</p>'),
        cmp('Calendar month', 'cell width 90', '<p>A cell of 90 px or more (about 670 px of content) shows event chips with text. Narrower: up to 3 colour dots and “+n”. A tap on a day opens its agenda in the panel.</p>'),
        cmp('Tasks and Projects tables', 'breakpoint 640', '<p>From 640 px the full table. Below it the List and Priority columns (Tasks) and the Next column (Projects) drop and the list or next task shows under the title in muted text.</p>'),
        cmp('Board', 'lane 260', '<p>Lanes keep 260 px, scroll sideways with snap and a sticky lane header. The page itself never scrolls sideways.</p>'),
        cmp('Settings', 'breakpoint 560', '<p>Below 560 px the category column stacks above the page as a single “Category” row with a chevron that opens the list.</p>'),
        cmp('Headers', 'always', '<p>Headings and buttons never wrap. Title-row actions drop to the next line when there is no room. Side padding is 20 px below 560 px and 28 px above.</p>'),
    ])
    block = ('<section id="narrow-content"><h2>Narrow content widths</h2><p>The rules the Planner narrow frames follow (p-narrow-*). They apply to any app whose content can be narrower than 720 px beside a resizable sidebar.</p>'
             '<div class="stage"><div class="sbx-facts">' + facts + '</div></div></section>')
    a, b = span(s, 'window-title-row')
    s = s[:b] + block + s[b:]
    return add_nav(s, 'window-title-row', [('narrow-content', 'Narrow content widths')])


for p, fn in [('artifacts/planner-designs.html', planner), ('artifacts/components.html', components)]:
    s = open(p).read()
    t = fn(s)
    if t != s:
        open(p, 'w').write(t)
        print(p, 'updated')
