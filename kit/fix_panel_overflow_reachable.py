"""Engineer Designs: side-panel overflow is only reachable with extra open tabs (Orbyn Engineering 2, PR #374, v69).
1 panel-tabs-narrow: at 380 and 320 px all six default tabs + "+" fit, so no ⋯ is drawn.
2 panel-tabs-overflow: redrawn at 320 px with nine open tabs; capacity rule stated in the frame text.
3 model-picker and composer: sending one draft to several models is not in the beta.
Idempotent: does nothing once panel-tabs-overflow carries the capacity rule. Run from the repo root."""
import sys

P = 'artifacts/engineer-designs.html'
s = open(P).read()
if 'ptabs-capacity-rule' in s:
    sys.exit(0)

ICON = {'Diff': 'i-diff', 'Files': 'i-files', 'Browser': 'i-globe', 'Activity': 'i-activity',
        'Side chat': 'i-side', 'Tools': 'i-wrench'}


def svg(i, cls='ic sm'):
    return '<svg class="%s" aria-hidden="true"><use href="#%s"/></svg>' % (cls, i)


def kind(n):
    return n.rsplit(' ', 1)[0] if n.rsplit(' ', 1)[-1].isdigit() else n


def header(name):
    return ('<div class="phd2"><b>%s</b><span class="pha"><span class="icb" role="button" aria-label="Tab menu" '
            'title="Tab menu">%s</span></span></div>' % (name, svg('i-more')))


def strip_html(visible, active, more=False, more_on=False):
    h = '<div class="ptabs btabs ico" role="tablist" aria-label="Panel tabs">'
    for n in visible:
        on = n == active
        h += ('<span class="ptab%s" role="tab" tabindex="0" aria-selected="%s" aria-label="%s" title="%s">%s</span>'
              % (' on' if on else '', 'true' if on else 'false', n, n, svg(ICON[kind(n)])))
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


def panel(width, strip, name, extra='', cap=''):
    return ('<div class="tcol"><div class="cap">%s</div><div class="tpanel" style="width:%dpx">%s%s%s%s</div></div>'
            % (cap, width, strip, header(name), tbody(), extra))


def section(sid):
    a = s.index('<section id="%s"' % sid)
    return a, s.index('</section>', a) + len('</section>')


ALL = ['Diff', 'Files', 'Browser', 'Activity', 'Side chat', 'Tools']
tip = '<span class="ttip" style="left:50px;top:44px">Files</span>'

narrow = (
    '<section id="panel-tabs-narrow"><h2>Side panel tabs: icon slots at every width</h2>'
    '<p>Every tab is an icon in a fixed 32 px slot, at every width. Activating a tab never moves the icons: the active one gets a filled slot and an underline, and its name is on the line under the strip, with a ⋯ menu for Close tab. '
    'Hover or keyboard focus on a slot shows its name (the tooltip below). Details is not a tab: it is the card above the strip. The order is always Diff, Files, Browser, Activity, Side chat, Tools, then +. '
    'The panel is never narrower than 320 px (the app’s minimum). At 380 px and at 320 px all six default tabs and + fit, so there is no ⋯ in either example. The ⋯ only appears when a thread has more open tabs than fit (for example several Files or Browser tabs): see the next frame. '
    'Offline: a tab slot never shows a dot or badge; the panel body shows the offline banner and nothing else changes.</p>'
    '<div class="stage"><div class="app tstage">'
    + panel(380, strip_html(ALL, 'Diff'), 'Diff', cap='380 px · all six fit')
    + panel(320, strip_html(ALL, 'Files'), 'Files', tip, cap='320 px (the minimum) · all six fit · hover shows the name')
    + '</div></div></section>')

OPEN = ['Diff', 'Files', 'Files 2', 'Browser', 'Browser 2', 'Activity', 'Side chat', 'Tools', 'Diff 2']
VIS, HID = OPEN[:5], OPEN[5:]
menu = ('<div class="menu" role="menu" aria-label="More tabs">'
        + ''.join('<div class="mi" role="menuitem">%s %s</div>' % (svg(ICON[kind(n)]), n) for n in HID)
        + '</div>')
overflow = (
    '<section id="panel-tabs-overflow"><h2>Side panel tabs: the ⋯ menu</h2>'
    '<p class="ptabs-capacity-rule">Overflow only happens when a thread has more open tabs than fit. '
    'Slots = floor((panel width − 2 px border − 16 px padding − 58 px end buttons) ÷ 34 px), where 34 px is a 32 px slot plus its 2 px gap. That is 7 slots at 320 px and 8 at 380 px. '
    'Tabs shown = slots − 1 for the + slot, or slots − 2 when the ⋯ slot is also needed. At 320 px six tabs and + fit with no ⋯; a seventh tab adds the ⋯ slot and the strip then shows five tabs. '
    'The ⋯ appears only when the open tabs exceed that capacity, and then it lists the tabs that do not fit, by name with their icon, in their original order. '
    'The active tab is always visible: choosing a hidden tab puts it in the last visible slot and moves that slot’s tab into the menu, so this is the one time a slot changes. '
    'Here a thread has nine open tabs (Diff, Files, Files 2, Browser, Browser 2, Activity, Side chat, Tools, Diff 2) at 320 px: the strip shows the first five, Browser 2 is active and named on the line under the strip, and the other four are in the menu. '
    'A press on a menu row activates that tab and closes the menu; Esc closes it and returns focus to ⋯.</p>'
    '<div class="stage"><div class="app tstage">'
    + panel(320, strip_html(VIS, 'Browser 2', more=True, more_on=True), 'Browser 2', menu,
            cap='320 px · nine open tabs · five shown, four in ⋯')
    + '</div></div></section>')

a, b = section('panel-tabs-narrow')
s = s[:a] + narrow + s[b:]
a, b = section('panel-tabs-overflow')
s = s[:a] + overflow + s[b:]

NOTE = 'Sending one draft to several models is not in the beta (Planned); the picker chooses one model.'
for sid, anchor in (('model-picker', 'may stay listed in Settings › Keybindings.'),
                    ('composer', 'read as one pill, “Sonnet 5.5 · Medium”.')):
    a, b = section(sid)
    t = s[a:b]
    assert anchor in t, sid
    t = t.replace(anchor, anchor + ' ' + NOTE, 1)
    s = s[:a] + t + s[b:]

open(P, 'w').write(s)
