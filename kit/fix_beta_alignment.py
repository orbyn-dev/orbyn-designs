"""Planner Designs: align frames with the beta app.
1 amber only when overdue or due within the hour (later today is plain)
2 Settings > Tags (p-set-tags, p-set-tags-empty) + Tags in every Settings sidebar
3 Settings > Planning: Days in the week view + theme are the beta settings; the rest carry Planned
4 Settings > Calendars: Use in other calendar apps is Planned
5 repeating-event dialogs: three rows, no guest lines
Idempotent. Run from the repo root."""
import re, sys
P = 'artifacts/planner-designs.html'
s = open(P).read()
if 'id="p-set-tags-empty"' in s:
    sys.exit(0)

PLN = '<span class="st planned"><i class="sd"></i>Planned</span>'

def span(sid):
    a = s.index('<section id="%s"' % sid)
    return a, s.index('</section>', a) + len('</section>')

def edit(sid, fn):
    global s
    a, b = span(sid)
    t = s[a:b]
    t2 = fn(t)
    assert t2 != t, sid
    s = s[:a] + t2 + s[b:]

# ---------------- 1 amber rule ----------------
RULE = ' Amber on a due time means overdue or due within the hour; a time later today is plain text.'
s, n = re.subn(r'<(span|b)( class="[^"]*")? style="color:var\(--amber-text\)(?:;font-weight:500)?">(Today 12:00|Today 17:00|12:00|17:00|Today)</\1>',
               lambda m: '<%s%s>%s</%s>' % (m.group(1), m.group(2) or '', m.group(3), m.group(1)), s)
print('amber spans plain:', n)
s, n2 = re.subn(r'<b style="color:var\(--amber-text\)">(Today 17:00)</b>', r'<b>\1</b>', s)
s, n3 = re.subn(r'<span class="due amber">(Today 12:00)</span>', r'<span class="due">\1</span>', s)
print('b/due plain:', n2, n3)
for sid in ('work-list', 'work-board', 'task-panel', 'p-row-due', 'calendar-day'):
    edit(sid, lambda t: re.sub(r'(<h2>[^<]*</h2><p>)([^<]*)(</p>)',
                               lambda m: m.group(1) + m.group(2) + RULE + m.group(3), t, count=1))

# ---------------- 2 Tags ----------------
# sidebar: Tags between Calendars and Privacy in every Settings frame
s, n = re.subn(r'(<div class="nav">Calendars</div>)(<div class="nav(?: on)?">Privacy</div>)', r'\1<div class="nav">Tags</div>\2', s)
s, n_on = re.subn(r'(<div class="nav on">Calendars</div>)(<div class="nav(?: on)?">Privacy</div>)', r'\1<div class="nav">Tags</div>\2', s)
print('tags nav inserted:', n, n_on)

a, b = span('settings')
tpl = s[a:b]

def tags_frame(sid, title, desc, r_inner):
    t = tpl.replace('<section id="settings">', '<section id="%s">' % sid, 1)
    t = re.sub(r'<h2>[^<]*</h2><p>[^<]*</p>', '<h2>%s</h2><p>%s</p>' % (title, desc), t, count=1)
    t = t.replace('<div class="nav on">Planning</div>', '<div class="nav">Planning</div>', 1)
    t = t.replace('<div class="nav">Tags</div>', '<div class="nav on">Tags</div>', 1)
    i = t.index('<div class="r">')
    j = t.index('</main>')
    return t[:i] + '<div class="r">' + r_inner + '</div></div>' + t[j:]

def row(col, name, n, last=False):
    bd = '' if last else 'border-bottom:1px solid var(--line)'
    return ('<div class="kv" style="height:44px;%s"><span style="display:flex;align-items:center;gap:8px;color:var(--t1)">'
            '<span class="sw" style="background:var(--%s)"></span>%s</span>'
            '<b style="font-weight:400;display:flex;gap:12px"><span class="t3">%s</span><span class="t2">Rename</span><span class="t2">Delete</span></b></div>') % (bd, col, name, n)

HEAD = '<div class="ph"><h3 style="font-size:18px">Tags</h3></div>'
tags_list = (HEAD + '<div class="pad"><div class="card" style="gap:0;padding:0 14px">'
             + row('c1', 'Work', '14 tasks') + row('c3', 'Home', '5 tasks') + row('c2', 'Personal', '3 tasks')
             + row('c2', 'Family', '2 tasks', True)
             + '</div><span class="t3" style="font-size:12.5px">Deleting a tag takes it off its tasks. The tasks stay.</span></div>')
tags_empty = (HEAD + '<div class="pad"><div class="card" style="gap:6px;padding:18px 14px;align-items:flex-start">'
              '<b style="font-weight:500">No tags yet.</b><span class="t3" style="font-size:12.5px">Add a tag from a task and it appears here, where you can rename it, change its colour or delete it.</span></div></div>')

F1 = tags_frame('p-set-tags', 'Settings · Tags',
    'The only place to rename or delete a tag. Each row has the tag’s colour (click the swatch to choose one of the four content colours), its name, how many tasks use it, Rename and Delete. Rename edits the name in place. Delete removes the tag from its tasks and keeps the tasks; it asks nothing more because nothing is lost.',
    tags_list)
F2 = tags_frame('p-set-tags-empty', 'Settings · Tags · Empty',
    'Before any tag exists the page says so and where tags come from.', tags_empty)
a, b = span('p-set-calendars-error')
s = s[:b] + F1 + F2 + s[b:]
m = re.search(r'<a href="#p-set-calendars-error">[^<]*</a>', s)
s = s[:m.end()] + '<a href="#p-set-tags">Settings · Tags</a><a href="#p-set-tags-empty">Settings · Tags · Empty</a>' + s[m.end():]

# ---------------- 3 Planning ----------------
def planning(t):
    t = t.replace('<span>Week starts on</span><b>Monday</b></div>',
                  '<span>Week starts on</span><b>Monday</b></div><div class="kv" style="height:44px;border-bottom:1px solid var(--line)"><span>Days in the week view</span><b>7 days</b></div>', 1)
    t = t.replace('<b>Mon to Fri</b>', '<b>Mon to Fri ' + PLN + '</b>', 1)
    t = t.replace('<b>08:00</b>', '<b>08:00 ' + PLN + '</b>', 1)
    t = t.replace('<div class="bh"><b>Defaults</b><span></span></div>', '<div class="bh"><b>Defaults</b><span>' + PLN + '</span></div>', 1)
    t = t.replace('<span>Dark theme</span><b>Dark · Dim</b>', '<span>Dark theme</span><b>Dark · Dim ' + PLN + '</b>', 1)
    t = t.replace('<p>Settings stays a compact modal: categories on the left, grouped rows with dividers on the right.</p>',
                  '<p>Settings stays a compact modal: categories on the left, grouped rows with dividers on the right. The beta app has Week starts on, Days in the week view (5 or 7) and Theme. Working days, Day starts, the Defaults group and the Dark or Dim choice are Planned: drawn here, hidden in the beta app.</p>', 1)
    return t
edit('settings', planning)

def planning_loading(t):
    t = t.replace('<span>Week starts on</span><span class="skel" style="width:110px;height:12px"></span></div>',
                  '<span>Week starts on</span><span class="skel" style="width:110px;height:12px"></span></div><div class="kv" style="height:44px;border-bottom:1px solid var(--line)"><span>Days in the week view</span><span class="skel" style="width:110px;height:12px"></span></div>', 1)
    t = t.replace('<span>Working days</span>', '<span>Working days ' + PLN + '</span>', 1)
    t = t.replace('<span>Day starts</span>', '<span>Day starts ' + PLN + '</span>', 1)
    t = t.replace('<span>New tasks go to</span>', '<span>New tasks go to ' + PLN + '</span>', 1)
    t = t.replace('<span>Default reminder</span>', '<span>Default reminder ' + PLN + '</span>', 1)
    return t
edit('p-set-planning-loading', planning_loading)

# ---------------- 4 Calendars ----------------
def cal(t):
    t = t.replace('so subscriptions, invitations and CalDAV keep working.',
                  'so subscriptions keep working. Use in other calendar apps (a CalDAV address and an app password) and invitations are Planned: drawn here, hidden in the beta app.', 1)
    t = t.replace('<div class="bh"><b>Use in other calendar apps</b><span></span></div>',
                  '<div class="bh"><b>Use in other calendar apps</b><span>' + PLN + '</span></div>', 1)
    return t
edit('settings-calendars', cal)

# ---------------- 5 repeating-event dialogs ----------------
MID = ('<div style="display:flex;gap:10px;align-items:flex-start;padding:10px 12px;border-radius:10px;border:1px solid var(--line2)">'
       '<span style="width:14px;height:14px;border-radius:50%;border:1.5px solid var(--t1);display:inline-grid;place-items:center;flex:none;margin-top:2px"></span>'
       '<span><span style="color:var(--t1)">This and following events</span><small class="t3" style="display:block;font-size:12px;margin-top:2px">Sat 7 Nov and every later one</small></span></div>')
ALL = '<div style="display:flex;gap:10px;align-items:flex-start;padding:10px 12px;border-radius:10px;border:1px solid var(--line2)"><span style="width:14px;height:14px;border-radius:50%;border:1.5px solid var(--t1);display:inline-grid;place-items:center;flex:none;margin-top:2px"></span><span><span style="color:var(--t1)">All events in the series</span>'

def dlg(t, para_old, para_new, h2p_old, h2p_new):
    assert ALL in t
    t = t.replace(ALL, MID + ALL, 1)
    assert para_old in t
    t = t.replace(para_old, para_new, 1)
    assert h2p_old in t
    return t.replace(h2p_old, h2p_new, 1)

edit('p-event-delete', lambda t: dlg(t,
    '<p>Deleted events are kept for 30 days in Completed and deleted. Guests are told it’s cancelled.</p>',
    '<p>Deleted events are kept for 30 days in Completed and deleted.</p>',
    '<p>Choose this event or the series; guests are told.</p>',
    '<p>Choose this event, this and the following events, or the whole series. Telling guests that an event is cancelled returns when guests and invitations exist; the beta app has neither.</p>'))
edit('p-event-recurring', lambda t: dlg(t,
    '<p>Guests get an updated invitation either way.</p>', '',
    '<p>Choose between this event and the whole series before saving.</p>',
    '<p>Choose between this event, this and the following events, or the whole series before saving. The line about guests getting an updated invitation returns when guests and invitations exist.</p>'))

# ---------------- counts ----------------
n = len(re.findall(r'<section id=', s))
s = re.sub(r'\b\d+ screens\b', '%d screens' % n, s, count=1)
open(P, 'w').write(s)
print('sections', n)
