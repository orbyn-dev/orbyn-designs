"""Resizable sidebar (Anh via Engineering 1, 2026-11-12).

One rail on the sidebar's right edge in every desktop app: 16 px hit area, a 2 px line in the focus colour at 60 %
on hover, keyboard focus and while dragging, col-resize cursor. Width 180 to 420, default 224, double click resets,
Left/Right move 16 px, role=separator with aria-valuemin/max/now, live while dragging, kept on this device, hidden on
a phone and below the width where the sidebar collapses; the toggle hides and shows it and Show restores the last width.

Idempotent. Run from the repo root. Adds:
- one CSS block (marker below) to Components, Planner, Notes, Studio and Engineer;
- Components: the rail piece inside the window-title-row section (rest, hover, focus, dragging, minimum, maximum);
- Planner: p-sidebar-dragging, p-sidebar-min, p-sidebar-max (cloned from Today);
- Notes: sidebar-dragging (from library-list); Studio: sidebar-dragging (from planning);
  Engineer: shell-sidebar-dragging (from shell-console); Account: a note on del-entry-planner.
"""
import re
import sys

MARK = '/* Resizable sidebar rail (2026-11-12)'
CSS = MARK + ''': one rail on the sidebar's right edge. Invisible at rest. */
.app.uni.has-side>.body,.app.uni.has-side>.ebody{position:relative}
.sbrail{position:absolute;top:0;bottom:0;width:16px;z-index:7;cursor:col-resize;touch-action:none;outline:none}
.sbrail::after{content:"";position:absolute;top:0;bottom:0;left:7px;width:2px;border-radius:1px;background:color-mix(in srgb,var(--t1) 60%,transparent);opacity:0;transition:opacity 150ms}
.sbrail:hover::after,.sbrail.hov::after,.sbrail:focus-visible::after,.sbrail.foc::after,.sbrail.drag::after{opacity:1}
.sbpill{position:absolute;top:50%;transform:translate(-50%,-50%);z-index:8;pointer-events:none;font:11px/1 var(--mono);padding:4px 7px;border-radius:7px;background:var(--t1);color:var(--main);white-space:nowrap}
.nav .lbl{min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.nav .n,.nav .st{flex:none}
.sbx-states{display:grid;grid-template-columns:minmax(0,1fr);gap:22px}
.sbx-themes{display:flex;flex-direction:column;gap:18px}
.sbx-facts{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:22px 28px}
.sbx-facts p{margin:0;color:var(--t2);font-size:13px;line-height:1.5}
@media (max-width:900px){.sbx-facts{grid-template-columns:minmax(0,1fr)}}
'''

RULE = ('The sidebar can be resized: a thin rail on its right edge, 180 to 420 px wide, 224 by default, double click resets it, '
        'and the width is kept on this device. The rail is invisible at rest; see Components, Window title row.')


def rail(width, state='', label=''):
    """The rail, and the width pill when a label is given. The rail's left edge is 8 px before the sidebar edge."""
    r = ('<div class="sbrail %s" role="separator" aria-orientation="vertical" aria-label="Resize sidebar" tabindex="0" '
         'aria-valuemin="180" aria-valuemax="420" aria-valuenow="%d" style="left:%dpx"></div>' % (state, width, width - 8)).replace(' "', '"')
    if label:
        r += '<div class="sbpill" style="left:%dpx">%s</div>' % (width, label)
    return r


def balanced_end(t, start):
    """Index just after the </div> that closes the <div> starting at start."""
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


def span(s, sid):
    a = s.index('<section id="%s"' % sid)
    return a, s.index('</section>', a) + len('</section>')


def wrap_labels(app):
    pat = re.compile(r'(<div class="nav[^"]*"[^>]*>)(<svg[^>]*>(?:<use[^>]*/>)?</svg>)([^<]+?)(\s*)(<span|</div>)')
    return pat.sub(lambda m: '%s%s<span class="lbl">%s</span>%s' % (m.group(1), m.group(2), m.group(3).rstrip(), m.group(5)), app)


def clone(s, src, new, title, desc, width, state, label, labels=False):
    a, b = span(s, src)
    sec = s[a:b]
    k = sec.index('<div class="app', sec.index('<div class="stage">'))
    e = balanced_end(sec, k)
    app = sec[k:e]

    def body(m):
        style = m.group(3)
        if style:
            style = re.sub(r'grid-template-columns:\d+px', 'grid-template-columns:%dpx' % width, style, count=1)
            tag = '<div class="%s%s" style="%s">' % (m.group(1), m.group(2), style)
        else:
            tag = '<div class="%s%s" style="grid-template-columns:%dpx minmax(0,1fr)">' % (m.group(1), m.group(2), width)
        return tag + rail(width, state, label)
    app, n = re.subn(r'<div class="(e?body)([^"]*)"(?: style="([^"]*)")?>', body, app, count=1)
    assert n == 1, (src, 'no body')
    if labels:
        app = wrap_labels(app)
    app = re.sub(r' id="[^"]*"', '', app)
    return '<section id="%s"><h2>%s</h2><p>%s</p><div class="stage">%s</div></section>' % (new, title, desc, app)


def note(s, sid, text):
    a, b = span(s, sid)
    sec = s[a:b]
    if text in sec:
        return s
    j = sec.index('</p>')
    return s[:a] + sec[:j] + ' ' + text + sec[j:] + s[b:]


def add_nav(s, after, items):
    m = re.search(r'<a href="#%s"[^>]*>[^<]*</a>' % re.escape(after), s)
    assert m, after
    return s[:m.end()] + ''.join('<a href="#%s">%s</a>' % x for x in items) + s[m.end():]


# 1 Components ------------------------------------------------------------------------------------------------------
def ic(n, cls='ic'):
    return '<svg class="%s" aria-hidden="true"><use href="#i-%s"/></svg>' % (cls, n)


def comp_win(width, state, label, w=640, h=190, th=None):
    tbar = ('<div class="tb"><div class="lights"><i></i><i></i><i></i></div>'
            '<span class="tbi" aria-label="Hide sidebar">%s</span><span class="tbi" aria-label="Back">%s</span>'
            '<span class="tbi dim" aria-label="Forward">%s</span></div>' % (ic('sidebar'), ic('left'), ic('right')))
    side = ('<aside class="side"><div class="search">%s Search<kbd>⌘K</kbd></div>'
            '<div class="nav on">%s <span class="lbl">All notes</span></div><div class="nav">%s <span class="lbl">Today</span></div>'
            '<div class="nav">%s <span class="lbl">Study</span><span class="n">3</span></div></aside>'
            % (ic('search', 'ic sm'), ic('note'), ic('sun'), ic('cards')))
    sheet = ('<main class="sheet" style="padding-top:44px"><div class="ph"><h3>All notes</h3><span class="sub">12 notes</span></div>'
             '<div class="pad"><div class="skel" style="width:60%"></div><div class="skel" style="width:40%"></div></div></main>')
    attrs = ' data-th="%s" data-fixed' % th if th else ''
    return ('<div class="app uni has-side"%s style="width:100%%;max-width:%dpx;height:%dpx">%s'
            '<div class="body" style="grid-template-columns:%dpx minmax(0,1fr)">%s%s%s</div></div>'
            % (attrs, w, h, tbar, width, rail(width, state, label), side, sheet))


def cmp(title, spec, inner):
    return '<div class="cmp"><h5>%s</h5><div class="spec">%s</div>%s</div>' % (title, spec, inner)


def components(s):
    if 'id="sidebar-rail"' in s:
        return s
    s = add_css(s)
    states = ''.join([
        cmp('Rest', '224 px, the default; the rail is there but not drawn', comp_win(224, '', '')),
        cmp('Hover', 'the 2 px line appears; the cursor is col-resize', comp_win(224, 'hov', '')),
        cmp('Keyboard focus', 'Tab to the rail: the same line; Left and Right move 16 px', comp_win(224, 'foc', '')),
        cmp('Dragging', 'the line stays on and a small pill shows the width, live', comp_win(280, 'drag', '280')),
        cmp('Minimum', 'stops at 180 px; the pill says so and labels truncate with …', comp_win(180, 'drag', '180 · minimum')),
        cmp('Maximum', 'stops at 420 px; the pill says so', comp_win(420, 'drag', '420 · maximum')),
    ])
    themes = ''.join(comp_win(280, 'drag', '280', th=t) for t in ('light', 'dark', 'dim'))
    facts = ''.join([
        cmp('Rail', 'on the sidebar’s right edge', '<p>16 px hit area, 8 px each side of the edge. The line is 2 px wide, full height, in the focus colour (the app’s focus ring colour, t1) at 60 %. '
            'It shows on hover, on keyboard focus and while dragging, and is invisible otherwise. The cursor over the rail is col-resize. '
            'It sits over the sidebar’s edge and does not push the content.</p>'),
        cmp('Width', 'px', '<p>Minimum 180, maximum 420, default 224. Planner, Notes, Studio, Account and Engineering all default to 224; '
            'frames drawn at 210 or 200 are older, narrower examples inside the range. The width follows the pointer live and stops at the limits. '
            'Double click on the rail resets to the default. The width is kept on this device, per app.</p>'),
        cmp('Keyboard and assistive tech', 'the rail is a separator', '<p>role=separator, vertical, aria-label “Resize sidebar”, aria-valuemin 180, aria-valuemax 420, aria-valuenow the current width. '
            'It takes Tab focus; Left and Right move the width 16 px at a time, clamped to 180 and 420. A drag has no keyboard-only step: the arrows are the keyboard way.</p>'),
        cmp('Labels and badges', 'what happens when it is narrow', '<p>A label truncates with an ellipsis before its badge: the badge, count or Planned pill never shrinks and stays in the right-hand column. '
            'A section title (such as Tools) truncates the same way. Nothing wraps to a second line.</p>'),
        cmp('Hidden and collapsed', 'when there is no rail', '<p>On a phone there is no sidebar rail, and below the window width where the sidebar collapses the sidebar is hidden and so is the rail. '
            'The toggle in the title row still hides and shows the sidebar; Show restores the last width, not the default.</p>'),
        cmp('Light, Dark and Dim', 'all three are drawn', '<p>The six states above follow the page theme. The row of three below fixes Light, Dark and Dim while dragging. '
            'Only the line colour follows the theme (t1 at 60 %); the pill is t1 on the content colour.</p>'),
    ])
    block = ('<div class="stage" style="margin-top:18px"><h3 id="sidebar-rail" style="margin:0 0 6px;font-size:15px">Sidebar resize rail</h3>'
             '<p>A resizable sidebar is part of the window piece: the rail, its states and its limits are the same in Planner, Notes, Studio, Account windows and Engineering.</p>'
             '<div class="sbx-states">' + states + '</div></div>'
             '<div class="stage" style="margin-top:6px"><div class="sbx-themes">' + themes + '</div></div>'
             '<div class="stage" style="margin-top:6px"><div class="sbx-facts">' + facts + '</div></div>')
    a = s.index('<section id="window-title-row"')
    j = s.index('</section>', a)
    return s[:j] + block + s[j:]


# 2 Planner ---------------------------------------------------------------------------------------------------------
def planner(s):
    if 'id="p-sidebar-dragging"' in s:
        return s
    s = add_css(s)
    drag = clone(s, 'today', 'p-sidebar-dragging', 'Sidebar · dragging',
                 'While the rail is dragged it stays on, the sidebar follows the pointer live and a small pill shows the width (272 here). '
                 'The content sheet takes the rest. The rail is invisible at rest, 180 to 420 px, 224 by default; double click resets it.',
                 272, 'drag', '272')
    mn = clone(s, 'today', 'p-sidebar-min', 'Sidebar · minimum width (180)',
               'The narrowest the sidebar goes: 180 px. Labels truncate with an ellipsis before their badge, and the badge column (the 4 due count, the Planned pill and the Notifications count) '
               'keeps its place on the right and never shrinks. Nothing wraps.', 180, 'hov', '180 · minimum', labels=True)
    mx = clone(s, 'today', 'p-sidebar-max', 'Sidebar · maximum width (420)',
               'The widest the sidebar goes: 420 px. Labels have room, the badge column stays at the right edge, and the content sheet is narrower but keeps its own layout. '
               'The pill says maximum while the pointer is at the limit.', 420, 'hov', '420 · maximum')
    a, b = span(s, 'today')
    s = s[:b] + drag + mn + mx + s[b:]
    s = add_nav(s, 'today', [('p-sidebar-dragging', 'Sidebar · dragging'), ('p-sidebar-min', 'Sidebar · minimum width'), ('p-sidebar-max', 'Sidebar · maximum width')])
    s = note(s, 'today', RULE)
    return s.replace('212 screens', '215 screens', 1)


# 3 Notes, Studio, Engineer, Account --------------------------------------------------------------------------------
def other(s, src, new, name, label_text, count_from=None):
    if 'id="%s"' % new in s:
        return s
    s = add_css(s)
    fr = clone(s, src, new, 'Sidebar · dragging',
               'While the rail is dragged the %s sidebar follows the pointer live and a pill shows the width (272 here). 180 to 420 px, 224 by default, '
               'double click resets, kept on this device. The rail is invisible at rest. Same piece as Planner: see Components, Window title row.' % name, 272, 'drag', '272')
    a, b = span(s, src)
    s = s[:b] + fr + s[b:]
    s = add_nav(s, src, [(new, 'Sidebar · dragging')])
    s = note(s, src, RULE)
    if count_from:
        s = s.replace(count_from[0], count_from[1], 1)
    return s


files = {
    'artifacts/components.html': components,
    'artifacts/planner-designs.html': planner,
    'artifacts/notes-designs.html': lambda s: other(s, 'library-list', 'sidebar-dragging', 'Notes', ''),
    'artifacts/studio-designs.html': lambda s: other(s, 'planning', 'sidebar-dragging', 'Studio', ''),
    'artifacts/engineer-designs.html': lambda s: other(s, 'shell-console', 'shell-sidebar-dragging', 'Engineering', '', ('432 screens', '433 screens')),
}
for p, fn in files.items():
    s = open(p).read()
    t = fn(s)
    if t != s:
        open(p, 'w').write(t)
        print(p, 'updated')

P = 'artifacts/account-designs.html'
s = open(P).read()
t = note(s, 'del-entry-planner', 'The Planner windows shown in Account use Planner’s resizable sidebar (see Planner Designs, p-sidebar-dragging); the Account site itself has no sidebar rail.')
if t != s:
    open(P, 'w').write(t)
    print(P, 'updated')
