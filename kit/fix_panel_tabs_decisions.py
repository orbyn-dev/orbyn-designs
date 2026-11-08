"""Engineer Designs: side-panel tab decisions (Orbyn Engineering 2 review of PR #374, 2026-11-09).
1 Details is not a tab: it stays the card above the strip. Order: Diff, Files, Browser, Activity, Side chat, Tools, +.
2 Favourites are dropped for the beta: note on model-picker.
3 Offline: no dot on a tab slot; the panel body banner only (note on panel-tabs-narrow).
4 Panel minimum width is 320 px: the 280 px example goes; minimum stated in the frame text.
5 model-picker-narrow: breakpoint is window width <= 640 px, picker 300 px (note).
6 One tab left: the tab menu has nothing else in it, so Close tab and the ... are hidden (new frame panel-tabs-single).
Idempotent: does nothing if the section panel-tabs-single exists. Run from the repo root."""
import re, sys

P = 'artifacts/engineer-designs.html'
s = open(P).read()
if 'id="panel-tabs-single"' in s:
    sys.exit(0)

ICON = {'Diff': 'i-diff', 'Files': 'i-files', 'Browser': 'i-globe', 'Activity': 'i-activity',
        'Side chat': 'i-side', 'Tools': 'i-wrench'}


def svg(i, cls='ic sm'):
    return '<svg class="%s" aria-hidden="true"><use href="#%s"/></svg>' % (cls, i)


def header(name, menu=True):
    pha = ''
    if menu:
        pha = ('<span class="pha"><span class="icb" role="button" aria-label="Tab menu" title="Tab menu">%s</span></span>'
               % svg('i-more'))
    return '<div class="phd2"><b>%s</b>%s</div>' % (name, pha)


def strip_html(visible, active, more=False, more_on=False):
    h = '<div class="ptabs btabs ico" role="tablist" aria-label="Panel tabs">'
    for n in visible:
        on = n == active
        h += ('<span class="ptab%s" role="tab" tabindex="0" aria-selected="%s" aria-label="%s" title="%s">%s</span>'
              % (' on' if on else '', 'true' if on else 'false', n, n, svg(ICON[n])))
    if more:
        h += ('<span class="tmore%s" role="button" aria-haspopup="menu" aria-expanded="%s" aria-label="More tabs" '
              'title="More tabs">%s</span>' % (' on' if more_on else '', 'true' if more_on else 'false', svg('i-more')))
    h += '<span class="padd" aria-label="Open a tab" title="Open a tab">%s</span>' % svg('i-plus')
    h += ('<span class="end"><span class="icb" role="button" aria-label="Maximise panel" title="Maximise panel">%s</span>'
          '<span class="icb" role="button" aria-label="Close side panel" title="Close side panel">%s</span></span></div>'
          % (svg('i-max'), svg('i-x')))
    return h


def tbody():
    return ('<div class="tbody"><div class="file on">%s<span class="nm">auth/redirect.ts</span></div>'
            '<div class="file">%s<span class="nm">auth/redirect.test.ts</span></div>'
            '<div class="file">%s<span class="nm">auth/session.ts</span></div>'
            '<div class="file">%s<span class="nm">README.md</span></div></div>'
            % (svg('i-diff'), svg('i-diff'), svg('i-diff'), svg('i-diff')))


def panel(width, strip, name, extra='', cap='', menu=True):
    return ('<div class="tcol"><div class="cap">%s</div><div class="tpanel" style="width:%dpx">%s%s%s%s</div></div>'
            % (cap, width, strip, header(name, menu), tbody(), extra))


def section(sid):
    a = s.index('<section id="%s"' % sid)
    return a, s.index('</section>', a) + len('</section>')


ALL = ['Diff', 'Files', 'Browser', 'Activity', 'Side chat', 'Tools']
tip = '<span class="ttip" style="left:50px;top:44px">Files</span>'

narrow = (
    '<section id="panel-tabs-narrow"><h2>Side panel tabs: icon slots at every width</h2>'
    '<p>Every tab is an icon in a fixed 32 px slot, at every width. Activating a tab never moves the icons: the active one gets a filled slot and an underline, and its name is on the line under the strip, with a ⋯ menu for Close tab. '
    'Hover or keyboard focus on a slot shows its name (the tooltip below). Details is not a tab: it is the card above the strip. The order is always Diff, Files, Browser, Activity, Side chat, Tools, then +. '
    'The panel is never narrower than 320 px (the app’s minimum), so there are two examples: 380 px, where all six fit, and 320 px, where five fit and the rest move into a ⋯ menu at the end of the row (next frame), so the row never scrolls and never shrinks a slot. '
    'Offline: a tab slot never shows a dot or badge; the panel body shows the offline banner and nothing else changes.</p>'
    '<div class="stage"><div class="app tstage">'
    + panel(380, strip_html(ALL, 'Diff'), 'Diff', cap='380 px · all six fit')
    + panel(320, strip_html(ALL[:5], 'Files', more=True), 'Files', tip, cap='320 px (the minimum) · five fit, one in ⋯ · hover shows the name')
    + '</div></div></section>')

overflow = (
    '<section id="panel-tabs-overflow"><h2>Side panel tabs: the ⋯ menu</h2>'
    '<p>The ⋯ menu lists the tabs that do not fit, by name with their icon. The active tab is always visible: choosing a hidden tab puts it in the last visible slot and moves that slot’s tab into the menu, so this is the one time a slot changes. '
    'Here Tools was chosen at 320 px, the minimum width: it took the last visible slot, Side chat is in the menu, and the line under the strip reads Tools. A press on a menu row activates that tab and closes the menu; Esc closes it and returns focus to ⋯.</p>'
    '<div class="stage"><div class="app tstage">'
    + panel(320, strip_html(['Diff', 'Files', 'Browser', 'Activity', 'Tools'], 'Tools', more=True, more_on=True), 'Tools',
            '<div class="menu" role="menu" aria-label="More tabs">'
            '<div class="mi" role="menuitem">%s Side chat</div></div>' % svg('i-side'),
            cap='320 px · Tools chosen from the menu')
    + '</div></div></section>')

single = (
    '<section id="panel-tabs-single"><h2>Side panel tabs: one tab left</h2>'
    '<p>With one tab open the tab menu has nothing else in it, so Close tab is hidden and so is the ⋯ on the line under the strip; the line shows the tab’s name alone. '
    'The last tab is closed by closing the side panel (the × at the end of the strip), which is always there. + still opens another tab.</p>'
    '<div class="stage"><div class="app tstage">'
    + panel(380, strip_html(['Diff'], 'Diff'), 'Diff', cap='380 px · one tab, no ⋯ on the name line', menu=False)
    + '</div></div></section>')

a, b = section('panel-tabs-narrow')
s = s[:a] + narrow + s[b:]
a, b = section('panel-tabs-overflow')
s = s[:a] + overflow + single + s[b:]

# strip description elsewhere
old = 'reopened from +: Details, Diff, Files, Browser, Activity, Side chat and Tools.'
assert old in s
s = s.replace(old, 'reopened from +: Diff, Files, Browser, Activity, Side chat and Tools. Details is the card above the strip, not a tab.', 1)

# nav + count
nav = '<a href="#panel-tabs-overflow">Side panel tabs: the ⋯ menu</a>'
assert nav in s
s = s.replace(nav, nav + '<a href="#panel-tabs-single">Side panel tabs: one tab left</a>', 1)
assert '431 screens' in s
s = s.replace('431 screens', '432 screens', 1)

# model-picker notes
a, b = section('model-picker')
t = s[a:b]
t = t.replace('Model names are examples.</p>',
              'Model names are examples. There is no star, no Favorites chip and no number hint in the picker for the beta; ⌘1–9 may stay listed in Settings › Keybindings.</p>', 1)
assert 'no Favorites chip' in t
s = s[:a] + t + s[b:]

a, b = section('model-picker-narrow')
t = s[a:b]
t = t.replace('In a narrow window the picker is 300 px wide.',
              'When the window is 640 px wide or less the picker is 300 px wide.', 1)
assert '640 px' in t
s = s[:a] + t + s[b:]

open(P, 'w').write(s)
