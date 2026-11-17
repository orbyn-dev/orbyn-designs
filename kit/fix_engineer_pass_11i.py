#!/usr/bin/env python3
"""Engineer pass 11i (2026-11-17): by-eye pass over the next 40 unseen frames of the worst-first ranking (rank-engineer-10), Light, Dark and Dim.
Compared with the real app (read only, orbyn-dev/orbyn-engineering origin/main 1002f06a: CommandPalette.tsx, BrowserPanel.tsx, BrowserRecording.tsx,
threadMenu.tsx, PanelHost.tsx, useFileTabMenu.tsx, listRows.tsx, ProviderTable.tsx, UpdateAll.tsx, Providers.tsx).

A  palette (by eye): drew Toggle side panel, Toggle terminal, key hints, a "needs you" ranking, a Settings row and an "esc" key the code lacks; placeholder
   "Search or ask" (code: "Search threads and commands"); groups Threads/Actions/Projects (code: Actions, Settings, Threads; Projects only after "New thread in...").
   Rebuilt from CommandPalette.tsx: Actions (Toggle theme, New thread, New thread in..., Add project, Restart agent session), Settings sections, Threads with their
   age, and the footer hints.
B  panel-tab-menu (by eye): the description said Duplicate tab is added for file tabs; the code has no Duplicate tab.
C  shell-project-controls (by eye): the description's tooltip "New thread in <project>" lost its placeholder (raw tag swallowed). Same class: thread-details-limit-near
   "<window> N% left" and s-x-task-webhook-created "/hooks/<id>" (scripted, 2 extra).
D  Browser family (by eye: panel-browser, preview-more-appearance, -clear-confirm, -clear-done, -menu, -window, -zoom, -moved; scripted: preview-more-narrow):
   - status bar said "Recording · 0:14" and "2 console messages" and a floating "Agent is typing" label hung beside the cursor; BrowserRecording.tsx draws a dot and
     "Recording…"; the code has no console count or typing label. All 9 frames.
   - the More menu: BrowserPanel.tsx moreItems is Hard reload, Zoom in, Zoom out, Actual size, Appearance (System, Light, Dark), Hide device toolbar, Float over chat,
     Move to another panel, Open in separate window, Clear cookies, Clear cache; no icons, no key hints. Drawn: "Open in a separate window", "Move to the other panel",
     "Device toolbar ✓", one "Zoom 100%" row (while the pill said 125%), "Clear cookies…", Light/Dark/System, a Hard reload key. 4 frames (menu, appearance, zoom, narrow).
   - Clear cookies and Clear cache run at once (clear()); the confirmation dialog, the "Cookies cleared · the page reloaded" toast, the "Open in a window" placeholder
     with Bring back and Focus window, the zoom level pill and the −/+/Reset control, and "Moved here" are not in the code: Planned pills (or removed: "Moved here").
E  thread-menu (by eye): drew Rename F2, Pin to top, Fork from here, Move to a new worktree, Copy link, Open in terminal, Archive, Delete…; threadMenu.tsx has
   Pin thread, Settle thread, Snooze, Find in thread, Rename thread, Regenerate title, Mark unread, Filter by project, Auto-settle behavior, Copy, Project settings,
   Archive thread, Delete (no key hints).
F  The four items pass 11g left: (1) provider list frames drew "Update available"; ProviderTable.tsx draws "Update <latest version>" (6 frames);
   (2) updateall-partial and updateall-running lacked the Providers back button UpdateAllView draws (+ "Updating engines" title, as the other sub-pages);
   (3) updateall-none: the "Every engine is up to date" banner is not in the app: Planned pill; (4) Planned pills touching their label in Account frames: 8 px gap
   (38 frames, scripted).

Idempotent: python3 kit/fix_engineer_pass_11i.py edits artifacts/engineer-designs.html in place; a second run changes nothing.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
src = open(PATH, encoding='utf-8').read()
N_SECTIONS = src.count('<section id="')
CHANGED = {}
PLANNED = '<span class="st planned" style="margin-left:8px;vertical-align:middle"><i class="sd"></i>Planned</span>'


def span(sid):
    marker = '<section id="%s"' % sid
    if src.count(marker) != 1:
        sys.exit('section %s found %d times' % (sid, src.count(marker)))
    a = src.index(marker)
    return a, src.index('</section>', a) + len('</section>')


def edit(item, sid, fn):
    global src
    a, b = span(sid)
    sec = src[a:b]
    new = fn(sec)
    if new != sec:
        src = src[:a] + new + src[b:]
        CHANGED.setdefault(item, set()).add(sid)


def rep(sec, old, new, count=1):
    """Exact replacement, asserted; text that is already new is left alone."""
    if old in sec:
        if sec.count(old) != count:
            sys.exit('expected %d copy of %r, found %d' % (count, old[:60], sec.count(old)))
        return sec.replace(old, new)
    return sec


def all_ids():
    return re.findall(r'<section id="([^"]+)"', src)


# ---------------------------------------------------------------- A palette
def fix_palette(sec):
    a = sec.find('<div class="menu" style="left:50%;top:64px;transform:translateX(-50%);width:600px;padding:8px">')
    if a < 0 or 'Search threads and commands' in sec:
        return sec  # already rebuilt
    b = sec.index('</div></div></div>', sec.index('4 threads', a)) + len('</div>')
    def row(icon, label, meta='', on=False):
        return '<div class="mi%s"><svg class="ic sm"><use href="#i-%s"/></svg>%s<span class="k">%s</span></div>' % (' on' if on else '', icon, label, meta)
    menu = ('<div class="menu" style="left:50%;top:64px;transform:translateX(-50%);width:600px;padding:8px">'
            '<div class="search" style="height:40px;background:var(--main);box-shadow:0 0 0 1px var(--line2);color:var(--t1)"><svg class="ic sm"><use href="#i-search"/></svg>'
            '<span style="color:var(--t3)">Search threads and commands</span></div>'
            '<div class="mh2">Actions</div>'
            + row('sun', 'Toggle theme') + row('edit', 'New thread', '', True) + row('edit', 'New thread in...') + row('folder', 'Add project') + row('refresh', 'Restart agent session')
            + '<div class="mh2">Settings</div>'
            + row('gear', 'General') + row('gear', 'Appearance') + row('gear', 'Chat')
            + '<div class="mh2">Threads</div>'
            + row('chat', 'Calendar feed token', '3h') + row('chat', 'Usage cost filters', '1d') + row('chat', 'Settings scoped rows', '2d')
            + '<div style="display:flex;gap:14px;padding:8px 9px 2px;margin-top:6px;border-top:1px solid var(--line);font-size:11.5px;color:var(--t3)">'
              '<span><kbd>↑</kbd><kbd>↓</kbd> Navigate</span><span><kbd>Enter</kbd> Select</span><span><kbd>Esc</kbd> Close</span></div>'
            '</div>')
    sec = sec[:a] + menu + sec[b:]
    return rep(sec, '<p>⌘K finds threads, projects, settings and actions in one list; whatever needs you ranks first.</p>',
               '<p>⌘K finds actions, settings sections and threads in one list, and typing narrows it. “New thread in...” lists the projects, and whole messages from '
               'other threads match too. The list is the app’s: Toggle theme, New thread, New thread in..., Add project and, in a thread, Restart agent session; then one '
               'row per settings section; then threads, newest first, with their age. The footer names ↑↓, Enter and Esc.</p>')


edit('A palette', 'palette', fix_palette)

# ---------------------------------------------------------------- B panel-tab-menu
edit('B Duplicate tab', 'panel-tab-menu', lambda sec: rep(
    sec, 'Duplicate tab is added for file tabs only.',
    'The app has no Duplicate tab; a file tab puts its own items (Open in an outside editor, Copy path, Add file to message) before these.'))

# ---------------------------------------------------------------- C raw placeholders swallowed as tags
edit('C <project> placeholder', 'shell-project-controls', lambda sec: rep(sec, '“New thread in <project>”', '“New thread in &lt;project&gt;”'))
edit('C <window> placeholder (scripted)', 'thread-details-limit-near', lambda sec: rep(sec, '“<window> N% left”', '“&lt;window&gt; N% left”'))
edit('C <id> placeholder (scripted)', 's-x-task-webhook-created', lambda sec: rep(sec, '/hooks/<id>…', '/hooks/&lt;id&gt;…'))

# ---------------------------------------------------------------- D Browser family
DOCK_OLD = '<div class="dock"><span class="recdot"></span>Recording · 0:14<span style="margin-left:auto">2 console messages</span></div>'
DOCK_NEW = '<div class="dock"><span class="recdot"></span>Recording…</div>'
TYPING = re.compile(r'<span class="pillx" style="position:absolute;left:\d+px;top:\d+px">Agent is typing</span>')


def dock(sec):
    sec = rep(sec, DOCK_OLD, DOCK_NEW)
    return TYPING.sub('', sec)


BROWSER = ['panel-browser', 'preview-more-appearance', 'preview-more-clear-confirm', 'preview-more-clear-done', 'preview-more-menu', 'preview-more-window',
           'preview-more-zoom', 'preview-more-moved', 'preview-more-narrow']
for sid in BROWSER:
    edit('D dock text and typing label' + (' (scripted)' if sid == 'preview-more-narrow' else ''), sid, dock)

MENU_OLD_RE = re.compile(r'<div class="mi" role="menuitem" tabindex="0"><svg class="ic sm" aria-hidden="true"><use href="#i-refresh"/></svg>Hard reload<span class="k">⌘⇧R</span></div>.*?'
                         r'Clear cache…<span class="k"></span></div>', re.S)


def item(label, k='', dim=False):
    return '<div class="mi" role="menuitem" tabindex="0"%s>%s<span class="k">%s</span></div>' % (' style="opacity:.45"' if dim else '', label, k)


def menu_rows(zoomed):
    return (item('Hard reload') + item('Zoom in') + item('Zoom out') + item('Actual size', '', not zoomed)
            + '<div class="msep"></div>' + item('Appearance', '›')
            + '<div class="msep"></div>' + item('Hide device toolbar') + item('Float over chat') + item('Move to another panel') + item('Open in separate window')
            + '<div class="msep"></div>' + item('Clear cookies') + item('Clear cache'))


def more_menu(zoomed):
    def fn(sec):
        if not MENU_OLD_RE.search(sec):
            return sec
        return MENU_OLD_RE.sub(lambda m: menu_rows(zoomed), sec, count=1)
    return fn


for sid in ['preview-more-menu', 'preview-more-appearance', 'preview-more-narrow']:
    edit('D More menu rows' + (' (scripted)' if sid == 'preview-more-narrow' else ''), sid, more_menu(False))
edit('D More menu rows', 'preview-more-zoom', more_menu(True))

SUB_OLD = ('<div class="mi" role="menuitem">Light</div><div class="mi" role="menuitem">Dark</div>'
           '<div class="mi on" role="menuitem"><svg class="ic sm" aria-hidden="true"><use href="#i-check"/></svg>System</div>')
SUB_NEW = ('<div class="mi on" role="menuitem"><svg class="ic sm" aria-hidden="true"><use href="#i-check"/></svg>System</div>'
           '<div class="mi" role="menuitem">Light</div><div class="mi" role="menuitem">Dark</div>')
edit('D Appearance submenu anchor', 'preview-more-appearance', lambda sec: rep(
    sec, 'aria-label="Appearance" style="right:270px;top:290px"', 'aria-label="Appearance" style="right:270px;top:298px"'))
edit('D Appearance order', 'preview-more-appearance', lambda sec: rep(sec, SUB_OLD, SUB_NEW))

edit('D menu description', 'preview-more-menu', lambda sec: rep(
    sec, 'Hard reload, Open in a separate window, Move to the other panel, Device toolbar, Appearance, Zoom, Clear cookies and Clear cache are the menu’s items (H35).',
    'Hard reload, Zoom in, Zoom out, Actual size, Appearance, Hide device toolbar, Float over chat, Move to another panel, Open in separate window, Clear cookies and '
    'Clear cache are the menu’s items (H35); the app draws them without icons or key hints.'))

ZOOM_FLY_OLD = 'aria-label="Zoom" style="right:270px;top:322px;width:200px;flex-direction:row;align-items:center;justify-content:space-between;padding:6px 8px"'
ZOOM_FLY_NEW = 'aria-label="Zoom" style="right:270px;top:167px;width:300px;flex-direction:row;align-items:center;justify-content:space-between;padding:6px 8px"'


def zoom(sec):
    sec = rep(sec, ZOOM_FLY_OLD, ZOOM_FLY_NEW)
    sec = rep(sec, '<span class="ghost" style="height:26px">Reset</span></div></main>',
              '<span class="ghost" style="height:26px">Reset</span><span class="st planned"><i class="sd"></i>Planned</span></div></main>')
    return rep(sec, '<p>Zoom shows the current level with',
               '<p>In the app today the menu has Zoom in, Zoom out and Actual size (the commands ⌘+, ⌘− and ⌘0 run the same); the level pill in the address row and the −, + '
               'and Reset control drawn here are Planned. Zoom shows the current level with')


edit('D zoom flyout Planned', 'preview-more-zoom', zoom)

edit('D confirm dialog Planned', 'preview-more-clear-confirm', lambda sec: rep(
    rep(sec, '>Clear cookies for this preview?</h3>', '>Clear cookies for this preview?' + PLANNED + '</h3>'),
    '<p>Clear cookies and Clear cache each ask once,',
    '<p>In the app today Clear cookies and Clear cache run at once with no dialog; this confirmation is Planned. Clear cookies and Clear cache each ask once,'))

edit('D toast Planned', 'preview-more-clear-done', lambda sec: rep(
    rep(sec, '<span>Cookies cleared · the page reloaded</span></div>', '<span>Cookies cleared · the page reloaded</span>'
        '<span class="st planned" style="margin-left:8px"><i class="sd"></i>Planned</span></div>'),
    '<p>After clearing, a toast says', '<p>In the app today a clear shows no toast on success (only a “Couldn’t …” toast on failure); this toast is Planned. After clearing, a toast says'))

edit('D window placeholder Planned', 'preview-more-window', lambda sec: rep(
    rep(sec, '<h4>Open in a window</h4>', '<h4>Open in a window' + PLANNED + '</h4>'),
    '<p>Open in a separate window moves',
    '<p>In the app today the item is “Open in separate window” (also an icon button on the strip) and the app has no placeholder tab; the placeholder with Bring back and '
    'Focus window is Planned. Open in a separate window moves'))

edit('D Moved here / names', 'preview-more-moved', lambda sec: rep(
    rep(rep(sec, '<span class="t3" style="margin-left:8px">Moved here</span>', ''),
        '<p>Move to the other panel puts', '<p>Move to another panel puts'),
    'moves it back, under the same name.', 'moves it back, as “Move to Browser panel”.'))

# ---------------------------------------------------------------- E thread-menu
def thread_menu(sec):
    a = sec.find('<div class="menu" style="left:200px;top:150px;width:240px">')
    if a < 0:
        return sec
    b = sec.index('<div class="mi red">', a)
    b = sec.index('</div>', b) + len('</div>')
    def row(icon, label, k='', red=False):
        return '<div class="mi %s"><svg class="ic sm"><use href="#i-%s"/></svg>%s<span class="k">%s</span></div>' % ('red' if red else '', icon, label, k)
    sep = '<div class="msep"></div>'
    menu = ('<div class="menu" style="left:200px;top:100px;width:260px">'
            + row('pin', 'Pin thread') + row('check2', 'Settle thread') + row('clock', 'Snooze', '›') + sep
            + row('search', 'Find in thread') + sep
            + row('edit', 'Rename thread') + row('refresh', 'Regenerate title') + row('inbox', 'Mark unread') + row('tree', 'Filter by orbyn-engineering')
            + row('sliders', 'Auto-settle behavior', '›') + sep
            + row('copy', 'Copy', '›') + row('gear', 'Project settings') + sep
            + row('archive', 'Archive thread') + row('trash', 'Delete', '', True) + '</div>')
    return sec[:a] + menu + sec[b:]


edit('E thread menu', 'thread-menu', thread_menu)
edit('E thread menu description', 'thread-menu', lambda sec: rep(
    sec, 'Right-click or the ⋯ on a row. Archive is instant, with Undo in a notice at the foot of the sidebar; Delete asks first and is the only red item. The same actions, '
         'plus Copy folder path, are in the … menu in the thread header (thread-header-menu).',
    'Right-click or the ⋯ on a row. The menu is the app’s (threadMenu.tsx): Pin thread, Settle thread, Snooze, Find in thread, Rename thread, Regenerate title, Mark unread, '
    'Filter by project, Auto-settle behavior, Copy, Project settings, Archive thread and Delete; Snooze, Auto-settle behavior and Copy open submenus, and no row shows a key. '
    'Archive is instant, with Undo in a notice at the foot of the sidebar; Delete asks first and is the only red item.'))

# ---------------------------------------------------------------- F the four items
# (1) Update <latest version>
UPD = re.compile(r'(\d[\d.]*) · (\d[\d.]*) (is|was) available(.*?)<span class="st info"><i class="sd"></i>Update available</span>', re.S)
for sid in ['provider-list', 'provider-list-narrow', 'updateall-confirm', 'updateall-narrow', 'updateall-offline']:
    edit('F1 Update <latest version>', sid, lambda sec: UPD.sub(
        lambda m: '%s · %s %s available%s<span class="st info"><i class="sd"></i>Update %s</span>' % (m.group(1), m.group(2), m.group(3), m.group(4), m.group(2)), sec))
edit('F1 Update <latest version> (legend)', 'provider-states', lambda sec: rep(
    sec, '<span class="st info"><i class="sd"></i>Update available</span></span><span class="t2">A newer version exists',
    '<span class="st info"><i class="sd"></i>Update 2.1.319</span></span><span class="t2">A newer version exists'))

# (2) Providers back button on the Updating engines page
BACK = ('<span class="t3" style="font-size:12.5px;display:inline-flex;align-items:center;gap:4px"><svg class="ic sm" aria-hidden="true"><use href="#i-left"/></svg>Providers</span>')
for sid in [s for s in all_ids() if '<h3 style="font-size:18px">Updating engines</h3>' in src[span(s)[0]:span(s)[1]]]:
    edit('F2 Providers back button', sid, lambda sec: rep(
        sec, '<div class="ph"><h3 style="font-size:18px">Updating engines</h3>', '<div class="ph">' + BACK + '<h3 style="font-size:18px">Updating engines</h3>'))

# (3) updateall-none banner
edit('F3 up-to-date banner Planned', 'updateall-none', lambda sec: rep(
    sec, '<div>Every engine is up to date. Checked a minute ago.</div>',
    '<div>Every engine is up to date. Checked a minute ago.<span class="st planned" style="margin-left:8px"><i class="sd"></i>Planned</span></div>'))

# (4) Planned pills touching their label (Account frames)
GAPS = [('Security<span class="st planned">', 'Security<span class="st planned" style="margin-left:8px">'),
        ('Forgot your password?</span><span class="st planned">', 'Forgot your password?</span><span class="st planned" style="margin-left:8px">'),
        ('Nothing was deleted.<span class="st planned">', 'Nothing was deleted.<span class="st planned" style="margin-left:8px">')]
for sid in all_ids():
    a, b = span(sid)
    if any(old in src[a:b] for old, _ in GAPS):
        def gap(sec):
            for old, new in GAPS:
                sec = sec.replace(old, new)
            return sec
        edit('F4 Planned pill gap (scripted)', sid, gap)

if src.count('<section id="') != N_SECTIONS:
    sys.exit('section count changed')
open(PATH, 'w', encoding='utf-8').write(src)
changed_all = sorted(set().union(*CHANGED.values())) if CHANGED else []
for k, v in sorted(CHANGED.items()):
    print('%-44s %3d  %s' % (k, len(v), ' '.join(sorted(v)) if len(v) <= 8 else ''))
print('engineer sections changed this run: %d of %d' % (len(changed_all), N_SECTIONS))
