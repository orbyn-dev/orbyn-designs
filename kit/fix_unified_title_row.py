"""One shared window title row for every desktop window (Anh, 2026-11-11).

Traffic lights, sidebar toggle, back and forward sit in the sidebar's top row; the content sheet runs to the top edge.
No window title text and no separate title band. Sidebar content starts 56 px from the window top (12 px below the row).
A window with no sidebar shows the lights only, over the sheet, and its content starts below 44 px.

Does three things, idempotently (run from the repo root):
1. Appends one CSS block to every artifact that carries the unified bar CSS.
2. Removes the window title text (<span class="tt">Orbyn · …</span>) from every no-side desktop window.
3. Adds the shared piece, "Window title row" (id window-title-row), to components.html.
Browser frames (tb web) and phone frames are not desktop windows and are left alone.
"""
import glob
import re
import sys

MARK = '/* Window title row (2026-11-11)'
CSS = MARK + ''': one row for every desktop window. Lights, toggle, back, forward; no title text, no band. */
.app.uni.has-side .side,.app.uni.has-side .eside{padding-top:56px}
.app.uni.no-side.wtr{grid-template-rows:minmax(0,1fr)!important}
.app.uni.no-side.wtr>.tb{position:absolute;top:0;left:0;right:0;width:auto;background:transparent;z-index:6}
.app.uni.no-side.wtr>.sheet,.app.uni.no-side.wtr>.body>.sheet{padding-top:44px;box-sizing:border-box}
.app.uni.no-side.wtr.grd>.body>.sheet{background:var(--bg)}
'''

# 1 + 2: every artifact with the unified bar CSS
NOSIDE_TT = re.compile(
    r'<div class="(app[^"]*no-side[^"]*)"([^>]*)>(<div class="tb"><div class="lights"><i></i><i></i><i></i></div>)'
    r'<span class="tt">.*?</span>(</div>)(<div class="body"[^>]*><main class="sheet[^"]*"[^>]*>(<div class="public")?)?', re.S)


def _fix(m):
    cls = m.group(1) + ' wtr'
    if m.group(6):
        cls += ' grd'
    return '<div class="%s"%s>%s%s%s' % (cls, m.group(2), m.group(3), m.group(4), m.group(5) or '')


changed = {}
for p in sorted(glob.glob('artifacts/*.html')):
    s = open(p).read()
    o = s
    if 'Unified title bar (2026-11-07)' in s and MARK not in s and re.search(r'<div class="app[^"]*\buni\b', s):
        i = s.index('Unified title bar (2026-11-07)')
        j = s.index('</style>', i)
        s = s[:j] + CSS + s[j:]
    s, n = NOSIDE_TT.subn(_fix, s)
    if s != o:
        open(p, 'w').write(s)
        changed[p] = n
for p, n in changed.items():
    print(p, 'title text removed from', n, 'windows')

# the sidebar content now starts 10 px lower; this one frame needs the room
P2 = 'artifacts/studio-designs.html'
t = open(P2).read()
a = t.index('<section id="export-done"')
b = t.index('</section>', a)
seg = t[a:b]
if '<div class="app  uni has-side" style="height:480px">' in seg:
    t = t[:a] + seg.replace('style="height:480px"', 'style="height:496px"', 1) + t[b:]
    open(P2, 'w').write(t)
    print(P2, 'export-done 496 px tall')

# 3: the shared piece in components.html
P = 'artifacts/components.html'
s = open(P).read()
if 'id="window-title-row"' in s:
    sys.exit(0)

CSS2 = '''/* Window title row piece (2026-11-11) */
.wt-ann{position:absolute;inset:0;pointer-events:none;z-index:9;font:11px var(--mono)}
.wt-ann i{position:absolute;display:block}
.wt-ann .h{left:0;right:0;border-top:1px dashed var(--blue)}
.wt-ann .hs{left:0;width:200px;border-top:1px dashed var(--blue)}
.wt-ann .v{top:0;height:44px;border-left:1px dashed var(--blue)}
.wt-ann b{position:absolute;font-weight:500;color:var(--blue);background:var(--main);padding:1px 5px;border-radius:5px}
.wt-states{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:22px 28px}
.wt-themes{display:flex;flex-direction:column;gap:18px}
.wt-facts{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:22px 28px}
.wt-facts p{margin:0;color:var(--t2);font-size:13px;line-height:1.5}
@media (max-width:900px){.wt-states,.wt-facts{grid-template-columns:minmax(0,1fr)}}
'''


def ic(n, cls='ic'):
    return '<svg class="%s" aria-hidden="true"><use href="#i-%s"/></svg>' % (cls, n)


def tb(show='Hide sidebar', back_dim=False):
    return ('<div class="tb"><div class="lights"><i></i><i></i><i></i></div>'
            '<span class="tbi" aria-label="%s">%s</span><span class="tbi%s" aria-label="Back">%s</span>'
            '<span class="tbi dim" aria-label="Forward">%s</span></div>'
            % (show, ic('sidebar'), ' dim' if back_dim else '', ic('left'), ic('right')))


SIDE = ('<aside class="side"><div class="search">%s Search<kbd>⌘K</kbd></div>'
        '<div class="nav on">%s All notes</div><div class="nav">%s Today</div><div class="nav">%s Study</div>'
        '<div style="margin-top:auto"><div class="nav">%s Settings</div></div></aside>'
        % (ic('search', 'ic sm'), ic('note'), ic('sun'), ic('cards'), ic('gear')))
SHEET = ('<main class="sheet" style="padding-top:44px"><div class="ph"><h3>All notes</h3><span class="sub">12 notes</span></div>'
         '<div class="pad"><div class="skel" style="width:60%"></div><div class="skel" style="width:40%"></div></div></main>')


def win(th, w=540, h=250, ann=''):
    return ('<div class="app uni has-side" data-th="%s" data-fixed style="width:%dpx;height:%dpx">%s'
            '<div class="body" style="grid-template-columns:200px minmax(0,1fr)">%s%s</div>%s</div>'
            % (th, w, h, tb(), SIDE, SHEET, ann))


ANN = ('<div class="wt-ann"><i class="h" style="top:44px"></i><b style="right:10px;top:34px">row 44</b>'
       '<i class="hs" style="top:56px"></i><b style="left:112px;top:46px">12</b>'
       '<i class="v" style="left:16px"></i><b style="left:22px;top:2px">16</b></div>')


def small(inner_tb, sidebar=True, th='light'):
    if sidebar:
        body = ('<div class="body" style="grid-template-columns:120px minmax(0,1fr)"><aside class="side"><div class="nav on">%s Notes</div>'
                '</aside><main class="sheet" style="padding-top:44px"><div class="pad"><div class="skel" style="width:60%%"></div></div></main></div>' % ic('note'))
        cls = 'app uni has-side'
    else:
        body = '<main class="sheet"><div class="pad"><div class="skel" style="width:60%"></div></div></main>'
        cls = 'app uni no-side wtr'
    return '<div class="%s" data-th="%s" data-fixed style="width:100%%;max-width:340px;height:130px">%s%s</div>' % (cls, th, inner_tb, body)


def cmp(title, spec, inner):
    return '<div class="cmp"><h5>%s</h5><div class="spec">%s</div>%s</div>' % (title, spec, inner)


NOSIDE_TB = '<div class="tb"><div class="lights"><i></i><i></i><i></i></div></div>'

STATES = ''.join([
    cmp('Default', 'back available, forward dimmed', small(tb())),
    cmp('First screen', 'nothing earlier or later: both dimmed', small(tb(back_dim=True))),
    cmp('Sidebar hidden', 'the toggle reads Show sidebar; the row sits over the sheet', small(tb('Show sidebar'), sidebar=False)),
    cmp('No sidebar', 'sign-in, setup and other single-pane windows: the lights only', small(NOSIDE_TB, sidebar=False)),
])

FACTS = ''.join([
    cmp('Sizes', 'drawn values, in px', '<p>Row height 44. Traffic lights 12 across, 8 apart, 16 from the left edge, centred on the row (22 from the top). '
        'First icon starts 12 after the lights. Icon buttons 28 by 28 with a 16 icon, 2 apart, radius 7. Icons use the secondary ink (t3); '
        'a dimmed arrow is t4 at 55% and does nothing. The row has no background: the sidebar shows through on the left and the sheet on the right.</p>'),
    cmp('Sidebar and sheet', 'the surfaces under the row', '<p>The sidebar is the grey surface and runs the full height. Its search or first control starts 56 below the top of the window, '
        '12 below the row. The sheet is the content surface and runs to the top edge, with no top border and no top radius. '
        'There is no title text and no band: the macOS build draws no window title.</p>'),
    cmp('Window without a sidebar', 'one pane', '<p>The lights sit at the same 16 inset on the sheet; nothing else is on the row. Content starts 44 below the top, '
        'so a centred form sits in the area under the row. A window that hides its sidebar keeps the toggle, back and forward and shows the toggle as Show sidebar.</p>'),
    cmp('Drag and double click', 'macOS and Windows', '<p>The empty part of the row drags the window; a double click zooms it (macOS) or maximises it (Windows). '
        'The buttons do not drag. The row never holds a window title; an app may place its own controls on the right of the row, as Engineering does for the thread title and its actions.</p>'),
    cmp('Toggle, back and forward by app', 'same controls, the app decides what they move through', '<p><b>Planner:</b> the toggle collapses the sidebar; back and forward move between the screens opened in this window, such as Today, Tasks and Calendar, like browser history. '
        '<b>Engineering:</b> the toggle collapses the sidebar; back and forward move between threads and pages (a thread, a pull request, Settings). '
        '<b>Notes:</b> between notes and views such as All notes and Study. <b>Studio:</b> between projects and pages. '
        '<b>Account:</b> the Account site runs in a browser (browser frame, not this row); the Planner windows it shows for removal use the Planner row.</p>'),
    cmp('Light, Dark and Dim', 'all three are drawn below', '<p>Same sizes in each theme. Only the colours change with the tokens: the sidebar uses the app ground, the sheet uses the content colour, the icons use t3 and t4. '
        'The traffic lights keep the system colours in every theme. orbyn.dev has no desktop window, only browser frames.</p>'),
])

SECTION = (
    '<section id="window-title-row"><h2>Window title row</h2>'
    '<p>One row for every desktop window in every app: traffic lights, a sidebar toggle, then back and forward, in the sidebar’s top row. '
    'The sheet runs to the top edge, so there is no title band and no window title text. Planner, Notes, Studio, Engineering and the account windows all use it.</p>'
    '<div class="stage"><div class="wt-themes">'
    + win('light', ann=ANN) + win('dark') + win('dim')
    + '</div></div>'
    '<div class="stage" style="margin-top:6px"><div class="wt-states">' + STATES + '</div></div>'
    '<div class="stage" style="margin-top:6px"><div class="wt-facts">' + FACTS + '</div></div>'
    '</section>')

# CSS: after the unified block's no-side rules, in the page's own style block
i = s.index('Unified title bar (2026-11-07)')
j = s.index('</style>', i)
s = s[:j] + CSS2 + s[j:]

# theme switcher: leave the fixed-theme windows alone
OLD = "apps.forEach(function(a){a.dataset.th=v});"
NEW = "apps.forEach(function(a){if(!a.hasAttribute('data-fixed'))a.dataset.th=v});"
assert OLD in s
s = s.replace(OLD, NEW, 1)

# section before "Desktop and phone shells", plus its contents link
anchor = '<section id="shells">'
assert anchor in s
s = s.replace(anchor, SECTION + anchor, 1)
s = s.replace('<a href="#shells">Desktop and phone shells</a>',
              '<a href="#window-title-row">Window title row</a><a href="#shells">Desktop and phone shells</a>', 1)
open(P, 'w').write(s)
print(P, 'section window-title-row added')
