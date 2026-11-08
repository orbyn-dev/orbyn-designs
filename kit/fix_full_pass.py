"""Engineer Designs: eight decisions from the packaged-app pass (Orbyn Engineering 2, 2026-11-09).
1 Settings nav search starts 12 px below the 44 px bar; 2 sidebar thread rows float snooze and Settle over the right edge
(new frame shell-thread-row-actions); 3 Ledger: title first, project chip hidden when narrow; 4 Usage > Limits: 16 px above
the first group label (new frame usage-limits); 5 PR Status card base branch is read-only text, a select only when it can
change; 6 PR list hides a column with no data (new frame pr-list-no-review-data); 7 Maintenance > Processes lists only
processes running over 2 s, empty text "Nothing is running long."; 8 Usage first visit (new frame usage-first-load).
Idempotent: does nothing if shell-thread-row-actions exists. Run from the repo root."""
import re, sys
P = 'artifacts/engineer-designs.html'
s = open(P).read()
if 'id="shell-thread-row-actions"' in s:
    sys.exit(0)


def section(sid):
    a = s.index('<section id="%s"' % sid)
    return a, s.index('</section>', a) + len('</section>')


def edit_p(sid, add):
    """Append text at the end of the first <p> of a section."""
    global s
    a, b = section(sid)
    i = s.index('</p>', a)
    assert i < b, sid
    s = s[:i] + add + s[i:]


def clone(sid, new_id, title, text):
    a, b = section(sid)
    v = s[a:b].replace('<section id="%s">' % sid, '<section id="%s">' % new_id, 1)
    v = re.sub(r'<h2>.*?</h2>', '<h2>%s</h2>' % title, v, count=1, flags=re.S)
    v = re.sub(r'<p>.*?</p>', '<p>%s</p>' % text, v, count=1, flags=re.S)
    v = re.sub(r' id="(?!%s")[^"]*"' % re.escape(new_id), '', v)
    return v


def children(div):
    """Direct child element strings of the element string `div`."""
    inner_start = div.index('>') + 1
    inner = div[inner_start:div.rindex('</div>')]
    out, depth, start = [], 0, 0
    for m in re.finditer(r'<(/?)([a-zA-Z0-9]+)([^>]*?)(/?)>', inner):
        close, name, _, selfclose = m.groups()
        if name in ('use', 'br', 'img', 'input', 'i') and not close and (selfclose or name != 'i'):
            if depth == 0 and name != 'i':
                out.append(inner[m.start():m.end()]); start = m.end()
            continue
        if selfclose:
            continue
        if not close:
            if depth == 0:
                start = m.start()
            depth += 1
        else:
            depth -= 1
            if depth == 0:
                out.append(inner[start:m.end()])
    return out


# CSS
CSS = """
/* Full pass (2026-11-09) */
.app.uni.has-side .split>.l{padding-top:56px}
.nav.sub{position:relative}
.nav.sub .ra{position:absolute;right:4px;top:0;bottom:0;display:flex;align-items:center;gap:2px;padding-left:22px;color:var(--t2);background:linear-gradient(90deg,transparent,var(--raise) 20px);border-radius:0 8px 8px 0}
.nav.sub.on .ra{background:linear-gradient(90deg,transparent,var(--sel) 20px)}
.nav.sub .ra .rb{display:inline-flex;align-items:center;justify-content:center;width:24px;height:22px;padding:0;border-radius:6px;font-size:11.5px;color:var(--t1)}
.nav.sub .ra .rb:hover{background:var(--sel)}
.ufirst{display:flex;align-items:center;gap:10px;justify-content:center;padding:18px 0 4px;color:var(--t2);font-size:13px}
.ufirst small{color:var(--t3);font-size:12px}
"""
i = s.index('</style>')
s = s[:i] + CSS + s[i:]

# 1 Settings overlay search
for sid in ('s-general', 's-search'):
    edit_p(sid, ' The “Find a setting” field starts 12 px below the 44 px bar, so it never sits under the traffic lights or the sidebar toggle; the nav list follows it.')

# 2 Sidebar thread row actions
ACT = ('<span class="ra"><span class="rb" role="button" aria-label="Snooze" title="Snooze"><svg class="ic sm" aria-hidden="true"><use href="#i-clock"/></svg></span>'
       '<span class="rb" role="button" aria-label="Settle" title="Settle"><svg class="ic sm" aria-hidden="true"><use href="#i-check"/></svg></span></span>')
v = clone('shell-console', 'shell-thread-row-actions', 'Sidebar thread rows: hover and selected actions',
          'On the selected row and the row under the pointer (or with keyboard focus), Snooze and Settle appear as two small icon buttons (tooltips “Snooze” and “Settle”) floating over the right edge with a soft fade, '
          'so the title keeps its full width and never shrinks to a few letters. They cover the age or status at the right while shown. The context menu '
          'keeps the same two actions, so they are also reachable without hovering. Here the selected row and “Usage cost filters” show them.')
old_sel = '<div class="nav sub on"><span class="nm">Fix login redirect</span><span class="n"><i class="spin" aria-label="Working"></i></span></div>'
assert old_sel in v
v = v.replace(old_sel, '<div class="nav sub on"><span class="nm">Fix login redirect</span><span class="n"><i class="spin" aria-label="Working"></i></span>%s</div>' % ACT, 1)
old_hov = '<div class="nav sub"><span class="nm">Usage cost filters</span><span class="n">1d</span></div>'
assert old_hov in v
v = v.replace(old_hov, '<div class="nav sub hov"><span class="nm">Usage cost filters</span><span class="n">1d</span>%s</div>' % ACT, 1)
a, b = section('shell-console')
s = s[:b] + v + s[b:]
edit_p('shell-console', ' On hover and selection a thread row shows Snooze and Settle over its right edge (see Sidebar thread rows: hover and selected actions); the title keeps its width.')

# 3 Ledger
edit_p('shell-ledger', ' In a row, the title has priority. The project chip (planner, site) is hidden when the row is too narrow for both, never moved to a second line; the project name is then in the row’s tooltip and in Details. On hover Snooze and Settle float over the right edge, as in the Console layout.')

# 4 Usage > Limits
a, b = section('usage-limits-unreported')
lim = s[a:b]
lim = lim.replace('<section id="usage-limits-unreported">', '<section id="usage-limits">', 1)
lim = re.sub(r'<h2>.*?</h2>', '<h2>Usage, Limits</h2>', lim, count=1, flags=re.S)
lim = re.sub(r'<p>.*?</p>', '<p>Limits is one page per engine group. The first group label, “Pooled”, sits 16 px below the tab divider and never touches it; later group labels keep the same space above them. Windows close to their cap are amber.</p>', lim, count=1, flags=re.S)
lim = re.sub(r' id="(?!usage-limits")[^"]*"', '', lim)
j = lim.index('<div class="pad"')
k = lim.index('</main>')
lim = (lim[:j] + '<div class="pad" style="padding-top:0"><div class="grp" style="padding:16px 0 4px">Pooled</div><div class="tbl">'
       '<div class="tr h" style="grid-template-columns:150px minmax(0,1fr)"><span>Engine</span><span>Limit</span></div>'
       '<div class="tr" style="grid-template-columns:150px minmax(0,1fr)"><span><span class="pl" style="background:var(--sel);color:var(--t1)">C</span> Claude Code</span><span>5-hour limit 41% used · resets 16:20</span></div>'
       '<div class="tr" style="grid-template-columns:150px minmax(0,1fr)"><span><span class="pl" style="background:var(--sel);color:var(--t1)">C</span> Claude Code</span><span>Weekly limit 38% used · resets Mon 9 Nov</span></div>'
       '<div class="tr" style="grid-template-columns:150px minmax(0,1fr)"><span><span class="pl" style="background:var(--sel);color:var(--t1)">X</span> Codex</span><span>Weekly limit 62% used · resets Mon 9 Nov</span></div>'
       '</div></div></div>' + lim[k:])
s = s[:b] + lim + s[b:]
edit_p('usage', ' On the Limits tab the first group label sits 16 px below the tab divider (see Usage, Limits).')

# 5 PR Status card base branch
BASE = (' The Branch row shows the base branch as plain read-only text. Where the person can change it, the base becomes a select with the same text and a down chevron; '
        'when they cannot, it stays plain text, never an input.')
edit_p('pull-detail', BASE)
edit_p('pr-detail-cards', BASE)

# 6 PR list: hide a column with no data
a, b = section('pr-list-review')
lst = s[a:b]
lst = lst.replace('<section id="pr-list-review">', '<section id="pr-list-no-review-data">', 1)
lst = re.sub(r'<h2>.*?</h2>', '<h2>List: no reviewer data</h2>', lst, count=1, flags=re.S)
lst = re.sub(r'<p>.*?</p>', '<p>When no row has data for Reviewers and Your review (the forge gives none, or the signed-in login is not known yet), both columns are hidden, header and cells, and the title and Checks get the space. A column comes back as soon as one row has a value.</p>', lst, count=1, flags=re.S)
lst = re.sub(r' id="(?!pr-list-no-review-data")[^"]*"', '', lst)
OLD_COLS = 'grid-template-columns:24px minmax(0,1fr) 180px 118px 130px 56px 50px'
NEW_COLS = 'grid-template-columns:24px minmax(0,1fr) 180px 56px 50px'


def element_end(text, start):
    """Index just after the </div> closing the <div> that opens at `start`."""
    depth = 0
    for m in re.finditer(r'<(/?)div\b[^>]*>', text[start:]):
        depth += -1 if m.group(1) else 1
        if depth == 0:
            return start + m.end()
    raise AssertionError('unbalanced')


ts = lst.index('<div class="tbl">')
te = element_end(lst, ts)
tbl = lst[ts:te]
new_rows = []
for kid in children(tbl):
    cells = children(kid)
    assert len(cells) == 7, len(cells)
    head = kid[:kid.index('>') + 1].replace(OLD_COLS, NEW_COLS)
    assert NEW_COLS in head
    new_rows.append(head + ''.join(cells[:3] + cells[5:]) + '</div>')
lst = lst[:ts] + '<div class="tbl">' + ''.join(new_rows) + '</div>' + lst[te:]
assert 'Your review</span>' not in lst
s = s[:b] + lst + s[b:]
edit_p('pr-list-review', ' A column with no data in any row is hidden (see List: no reviewer data).')

# 7 Maintenance > Processes
assert s.count('No running processes.') == 2
s = s.replace('When the app has started nothing, the Processes list says “No running processes.” and nothing else.',
              'When no process has been running for more than 2 seconds, the Processes list says “Nothing is running long.” and nothing else.')
s = s.replace('No running processes.', 'Nothing is running long.')
s = s.replace('Below the card, Processes lists the engines and dev servers the app started; each row',
              'Below the card, Processes lists the engines and dev servers the app started that have been running for more than 2 seconds (short commands such as git calls are left out); each row')
s = s.replace('Settings · Maintenance: no running processes', 'Settings · Maintenance: nothing running long')

# 8 Usage first visit
a, b = section('usage')
us = s[a:b]
us = us.replace('<section id="usage">', '<section id="usage-first-load">', 1)
us = re.sub(r'<h2>.*?</h2>', '<h2>Usage, first visit</h2>', us, count=1, flags=re.S)
us = re.sub(r'<p>.*?</p>', '<p>The first time Usage opens, the app reads the whole history once, which can take several seconds. For the first 400 ms the page shows quiet skeleton blocks; after that a line says “Reading your history… This happens once.”, with a count such as “2,140 of 5,300 sessions” when the app knows it. Later visits use the normal skeleton and no line. Limits can also take a few seconds and shows “Checking your limits…” the same way.</p>', us, count=1, flags=re.S)
us = re.sub(r' id="(?!usage-first-load")[^"]*"', '', us)
j = us.index('<div class="pad"')
k = us.index('</main>')
sk = ('<div class="pad" style="padding-top:0"><div class="ufirst"><i class="spin" aria-label="Working"></i>Reading your history… This happens once.<small>2,140 of 5,300 sessions</small></div>'
      '<div class="skl" style="padding-top:10px"><div class="skc"><span class="sk" style="width:50px"></span><span class="sk" style="width:90px;height:16px"></span></div>'
      '<div class="skc"><span class="sk" style="width:90px"></span><span class="sk" style="width:70px;height:16px"></span></div>'
      '<div class="skc"><span class="sk" style="width:70px"></span><span class="sk" style="width:60px;height:16px"></span></div></div>'
      '<div class="skelrow"><span class="skel" style="width:30%"></span><span class="skel" style="width:90%"></span></div>'
      '<div class="skelrow"><span class="skel" style="width:24%"></span><span class="skel" style="width:84%"></span></div>'
      '<div class="skelrow"><span class="skel" style="width:28%"></span><span class="skel" style="width:76%"></span></div></div></div>')
us = us[:j] + sk + us[k:]
s = s[:b] + us + s[b:]

# nav links and screen count
s = s.replace('<a href="#shell-console">Console layout</a>', '<a href="#shell-console">Console layout</a><a href="#shell-thread-row-actions">Sidebar thread rows: hover and selected actions</a>', 1)
s = s.replace('<a href="#usage">Usage</a>', '<a href="#usage">Usage</a><a href="#usage-limits">Usage, Limits</a><a href="#usage-first-load">Usage, first visit</a>', 1)
s = s.replace('<a href="#pr-list-review">List: review requested</a>', '<a href="#pr-list-review">List: review requested</a><a href="#pr-list-no-review-data">List: no reviewer data</a>', 1)
m = re.search(r'(\d+) screens', s)
s = s[:m.start()] + '%d screens' % (int(m.group(1)) + 4) + s[m.end():]
open(P, 'w').write(s)
