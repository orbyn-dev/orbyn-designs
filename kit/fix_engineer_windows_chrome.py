#!/usr/bin/env python3
"""Engineer page: Windows chrome and folder browsing, redrawn from the code (replaces PR #391).

Read against the app (read only): desktop/src-tauri/src/{chrome.rs,menu.rs,window_actions.rs,main.rs,folder_picker.rs}, web/src/app/TitleBar.tsx,
web/src/features/workspace/app-chrome/EnvironmentIdentity.tsx, web/src/features/workspace/palette/{AddProjectPalette.tsx,pathInput.ts}, web/src/product/ui/{FolderBrowser.tsx,states.tsx},
web/src/features/repos/{Dialogs.tsx,Scan.tsx,folder.ts}, web/src/ui/Dialog.tsx, web/src/styles/{shell.css,base.css,pages.css}, crates/orbynd/src/routes/projects.rs (browse), crates/orbyn-core/src/util.rs (canonicalize).

What the code says:
- Windows and Linux keep the system's own frame (chrome.rs: Frame::Native; TitleBar.tsx: "Windows and Linux keep their native frame"). The web bar is 44 px and floats over the page: sidebar button, Back, Forward,
  then at its right end the environment pill (EnvironmentIdentity) and, in the Ledger layout only, "N waiting on you". No centred brand, no location text, no window controls, no Menu button.
- The menu bar is native (menu.rs): File = New Thread, Settings... (Ctrl+,), Check for Updates... (the last two sit in File off macOS), Close Window; Edit = Undo, Redo, Cut, Copy, Paste, Paste as Text (Ctrl+Shift+V), Select All;
  View = Toggle Sidebar, Command Palette, Reload, Force Reload, (Toggle Developer Tools: debug or devtools builds only), Actual Size, Zoom In, Zoom Out, Toggle Full Screen; Window = Minimize, Maximize.
  Close Window closes the main window, which only hides it (hide_on_close("main")); the tray and the service keep running.
- The integrated toolbar (window controls in the web bar, a Menu button) is not built: Planned. "F10 or Alt reaches Menu" and "native popup" have no code and are not drawn.
- Browse this computer in the add-project palette always opens the web FolderBrowser (a Dialog with a Close button, an Up button, the read-only path in a code element, the folder rows, "Add this folder"). The native folder dialog
  (pick_folder, titled "Choose a repository folder") is only behind Browse... in Add a folder and Scan a folder (canPickFolder: desktop app only) and only fills the path field; a failure says "Type the path instead."
- The browse route takes any absolute path std accepts, so a Windows path (C:\\ drive, UNC share) works; a drive root and a UNC share root have no parent (Up is disabled), and there is no drive list, so another drive is reached by
  typing its path or through the native dialog.

17 frames added; no existing frame is touched. Idempotent: does nothing when windows-native-frame exists. `--out PATH` writes to PATH and leaves the artifact alone. All counts asserted."""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None
src = open(PATH, encoding='utf-8').read()
out = src

CHROME = ['windows-native-frame', 'windows-integrated-toolbar', 'windows-integrated-toolbar-compact', 'windows-integrated-toolbar-menu', 'windows-integrated-toolbar-menu-edit',
          'windows-integrated-toolbar-menu-view', 'windows-integrated-toolbar-menu-window']
FOLDER = ['win-folder-native-return', 'win-folder-native-failed', 'win-folder-web-fallback', 'win-folder-root', 'win-folder-unc', 'win-folder-loading', 'win-folder-error', 'win-folder-empty',
          'win-folder-long', 'win-folder-narrow']
NEW = CHROME + FOLDER
assert len(NEW) == 17

if 'id="windows-native-frame"' in out:
    assert all(('id="%s"' % n) in out for n in NEW)
    print('already applied: nothing to do')
    sys.exit(0)
assert not any(('id="%s"' % n) in out for n in NEW)


def sec(text, sid):
    ms = list(re.finditer(r'<section id="%s">.*?</section>' % re.escape(sid), text, re.S))
    assert len(ms) == 1, (sid, len(ms))
    return ms[0]


def once(text, old, new, count=1):
    assert text.count(old) == count, (old[:90], text.count(old))
    return text.replace(old, new)


def balanced_div(t, start):
    assert t.startswith('<div', start)
    depth = 0
    for m in re.finditer(r'<div\b|</div>', t[start:]):
        depth += 1 if m.group(0) != '</div>' else -1
        if depth == 0:
            return start + m.end()
    raise AssertionError('unbalanced')


def app_of(sid):
    s = sec(src, sid).group(0)
    a = s.index('<div class="stage">') + len('<div class="stage">')
    return s[a:balanced_div(s, a)]


n_before = len(re.findall(r'<section id=', src))

# ---------------------------------------------------------------- pieces
def svg(i, cls='ic sm'):
    return '<svg class="%s" aria-hidden="true"><use href="#%s"/></svg>' % (cls, i)


STAGE = '<div class="stage">%s</div>'
CSS = '''<style id="win-chrome-css">
.app.wnw{display:flex;flex-direction:column;border-radius:8px}
.wnw>.wn-cap{height:32px;flex:none;display:flex;align-items:center;gap:8px;padding-left:10px;background:var(--bg);color:var(--t1);font-size:12px}
.wnw>.wn-cap .wn-cbs{margin-left:auto;display:flex;height:32px}
.wnw>.wn-cap .wn-cbs span{width:46px;height:32px;display:inline-grid;place-items:center;color:var(--t1)}
.wnw>.wn-mbar{height:26px;flex:none;display:flex;align-items:center;padding:0 4px;background:var(--main);border-bottom:1px solid var(--line);font-size:12px;color:var(--t1)}
.wnw>.wn-mbar span{padding:3px 9px}
.wnw>.app.uni{flex:1 1 auto;min-height:0;width:auto;height:auto;border:0;border-radius:0}
.app.uni>.tbr.wnr{right:146px;height:28px;gap:8px}
.wn-menu{display:inline-flex;align-items:center;gap:6px;height:28px;padding:0 9px;border-radius:8px;color:var(--t2);font-size:12px}
.wn-menu.on{background:var(--sel);color:var(--t1)}
.wn-int .ph.bar .acts{margin-right:96px}
.wn-int .panel{padding-top:54px!important}
.wn-cmp .ph.bar .acts{margin-right:280px}
.wn-pop{right:148px;top:40px;width:176px}
.wn-sub{top:40px;width:236px}
.wn-pop .mi svg,.wn-sub .mi svg{margin-left:auto}
.wn-sub .mi.dis{opacity:.5}
.wn-dlg{padding:0;gap:0;max-width:calc(100% - 32px)}
.wn-dh{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:20px 22px 0}
.wn-db{display:flex;flex-direction:column;gap:12px;padding:12px 22px 20px;min-width:0}
.wn-df{display:flex;justify-content:flex-end;gap:6px;padding:0 22px 20px}
.wn-br{border-radius:12px;background:var(--raise);overflow:hidden;min-width:0}
.wn-bb{display:flex;align-items:center;gap:8px;padding:8px;background:var(--sel);border-bottom:1px solid var(--line)}
.wn-bb .mono{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;color:var(--t1)}
.wn-bl{padding:4px;display:flex;flex-direction:column}
.wn-bl>div{display:flex;align-items:center;gap:8px;min-height:36px;padding:4px 8px;border-radius:8px;font-size:12.5px;color:var(--t1)}
.wn-bl>div>span:first-of-type{flex:1;min-width:0;overflow-wrap:anywhere}
.wn-bl .t3{font-size:11.5px;color:var(--t3)}
.wn-bl svg{color:var(--t3)}
.wn-bf{display:flex;justify-content:flex-end;padding:8px;border-top:1px solid var(--line)}
.wn-sk{display:flex;flex-direction:column;gap:8px;padding:12px 8px}
.wn-sk i{display:block;height:14px;border-radius:7px;background:var(--sel)}
.wn-es{margin:8px;padding:8px 8px 8px;display:flex;flex-direction:column;gap:6px;color:var(--t3);font-size:12.5px}
.wn-es b{font-weight:500;font-size:14px;color:var(--t1)}
.wn-er{margin:8px;display:flex;align-items:flex-start;gap:10px;padding:8px;border-radius:12px;background:var(--red-bg);font-size:12.5px;color:var(--t1)}
.wn-er>svg{color:var(--red);margin-top:2px}
.wn-er>div{flex:1;min-width:0;overflow-wrap:anywhere;display:flex;flex-direction:column;gap:2px}
.wn-er details,.wn-er summary{color:var(--t3);font-size:12px;list-style:none}
.dlg p.wn-fe{margin:0;color:var(--red);font-size:12.5px}
.dlg p.wn-fh{margin:0;color:var(--t3);font-size:12px}
.wn-in{display:flex;align-items:center;gap:8px}
.wn-in .field{flex:1;min-width:0;height:36px}
.wn-in .field .v{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;color:var(--t1)}
.wn-in .field .wn-ph{color:var(--t3)}
</style>'''

LOGO = '<svg class="ic sm" aria-hidden="true" style="width:16px;height:16px"><use href="#m-eng-16"/></svg>'
CBS = ('<div class="wn-cbs" aria-label="Window controls"><span aria-label="Minimize">%s</span><span aria-label="Maximize">%s</span><span aria-label="Close">%s</span></div>'
       % (svg('i-minus'), svg('i-max'), svg('i-x')))


def native_chrome(menu_on=None):
    """The system's title bar and menu bar, plain: Windows draws them, the app does not."""
    bar = ''.join('<span%s>%s</span>' % (' style="background:var(--sel)"' if n == menu_on else '', n) for n in ['File', 'Edit', 'View', 'Window'])
    return ('<div class="wn-cap">%s<span>Orbyn Engineering</span>%s</div><div class="wn-mbar" role="menubar" aria-label="Application menu">%s</div>' % (LOGO, CBS, bar))


PILL = '<span class="st" style="height:22px">v0.1.0</span>'
WAITING = '<span style="display:inline-flex;align-items:center;gap:7px;color:var(--amber-text)"><span class="dot amber"></span>2 waiting on you</span>'
WINC = ('<div class="winc" aria-label="Window controls"><span class="wcb" aria-label="Minimize">%s</span><span class="wcb" aria-label="Maximize">%s</span><span class="wcb" aria-label="Close">%s</span></div>'
        % (svg('i-minus'), svg('i-max'), svg('i-x')))


def menu_button(on=False):
    return '<span class="wn-menu%s" role="button" aria-haspopup="menu" aria-expanded="%s" aria-label="Menu">Menu%s</span>' % (' on' if on else '', 'true' if on else 'false', svg('i-down'))


def tbr(end_extra='', wnr=False, waiting=True):
    return '<div class="tbr%s">%s%s%s</div>' % (' wnr' if wnr else '', PILL, WAITING if waiting else '', end_extra)


LEDGER = app_of('shell-ledger')
LIGHTS = '<div class="lights"><i></i><i></i><i></i></div>'
TBR_OLD = re.search(r'<div class="tbr">.*?</div>', LEDGER, re.S).group(0)
assert LEDGER.count('<div class="tbr">') == 1 and LEDGER.count(LIGHTS) == 1 and LEDGER.count('⌘K') == 1 and LEDGER.startswith('<div class="app uni has-side">')


def ledger_app(extra_cls, new_tbr, winc, style=''):
    a = LEDGER.replace('<div class="app uni has-side">', '<div class="app uni has-side win %s"%s>' % (extra_cls, (' style="%s"' % style) if style else ''), 1)
    a = a.replace(LIGHTS, '', 1).replace(TBR_OLD, new_tbr, 1).replace('⌘K', 'Ctrl K', 1)
    if winc:
        i = a.index('<div class="ebody"')
        a = a[:i] + WINC + a[i:]
    return a


SMALL = app_of('layout-small')
assert SMALL.count(LIGHTS) == 1 and SMALL.count('width:800px;height:700px') == 1


def small_app(new_tbr, winc, width=880):
    a = SMALL.replace('width:800px;height:700px', 'width:%dpx;height:700px' % width, 1).replace('class="app uni has-side collapsed"', 'class="app uni has-side collapsed win wn-cmp"', 1)
    a = a.replace(LIGHTS, '', 1)
    i = a.index('<div class="ebody"')
    return a[:i] + new_tbr + (WINC if winc else '') + a[i:]


ASIDE = re.search(r'<aside class="side">.*?</aside>', sec(src, 'add-project').group(0), re.S).group(0)
assert ASIDE.count('⌘K') == 1
ASIDE = ASIDE.replace('⌘K', 'Ctrl K')
TB3 = ('<div class="tb"><span class="tbi" aria-label="Hide sidebar">%s</span><span class="tbi" aria-label="Back">%s</span><span class="tbi dim" aria-label="Forward">%s</span></div>'
       % (svg('i-sidebar', 'ic'), svg('i-left', 'ic'), svg('i-right', 'ic')))


def frame(sid, title, label, caption, body):
    return '<section id="%s"><h2>%s<span class="sbb-label">%s</span></h2><p>%s</p><div class="stage">%s</div></section>' % (sid, title, label, caption, body)


def wrapper(inner, w=1160, h=700, menu_on=None):
    return '<div class="app wnw" style="width:%dpx;height:%dpx">%s%s</div>' % (w, h, native_chrome(menu_on), inner)


# ---------------------------------------------------------------- the chrome frames
MENU_FILE = [('New Thread', ''), ('Settings...', 'Ctrl+,'), ('Check for Updates...', ''), None, ('Close Window', '')]
MENU_EDIT = [('Undo', 'Ctrl+Z'), ('Redo', 'Ctrl+Y'), None, ('Cut', 'Ctrl+X'), ('Copy', 'Ctrl+C'), ('Paste', 'Ctrl+V'), ('Paste as Text', 'Ctrl+Shift+V'), None, ('Select All', 'Ctrl+A')]
MENU_VIEW = [('Toggle Sidebar', ''), ('Command Palette', ''), None, ('Reload', 'Ctrl+R'), ('Force Reload', 'Ctrl+Shift+R'), None, ('Actual Size', 'Ctrl+0'), ('Zoom In', 'Ctrl+='), ('Zoom Out', 'Ctrl+-'),
             None, ('Toggle Full Screen', 'off')]
MENU_WINDOW = [('Minimize', 'Ctrl+M'), ('Maximize', '')]
TOP = ['File', 'Edit', 'View', 'Window']


def popup(open_name, items):
    top = ''.join('<div class="mi%s" role="menuitem" aria-haspopup="menu">%s%s</div>' % (' on' if n == open_name else '', n, svg('i-right')) for n in TOP)
    rows = ''
    for it in items:
        if it is None:
            rows += '<div class="msep" role="separator"></div>'
        else:
            off = it[1] == 'off'
            rows += '<div class="mi%s" role="menuitem"%s>%s%s</div>' % (' dis' if off else '', ' aria-disabled="true"' if off else '', it[0], ('<span class="k">%s</span>' % it[1]) if it[1] and not off else '')
    return ('<div class="menu wn-pop" role="menu" aria-label="Menu">%s</div><div class="menu wn-sub" role="menu" aria-label="%s" style="right:332px">%s</div>' % (top, open_name, rows))


def integrated(open_name=None, items=None):
    popup_html = popup(open_name, items) if open_name else ''
    a = ledger_app('wn-int', tbr(menu_button(bool(open_name)), wnr=True), True)
    # the popup goes inside the app, after the bar
    i = a.index('<div class="ebody"')
    return a[:i] + popup_html + a[i:]


NOTE_PLANNED = ('Planned design: nothing on this frame is built. Today Windows keeps its native frame (chrome.rs, Frame::Native), so the window controls and the Menu button below do not exist. ')
NOTE_BAR = ('The bar’s content is the built one (TitleBar.tsx): the sidebar button, Back, Forward, the environment pill and, in the Ledger layout only, “N waiting on you”. ')
NOTE_SAMPLE = 'Sample: the version, the waiting count and the threads are examples.'

new_html = {}
new_html['windows-native-frame'] = CSS + frame(
    'windows-native-frame', 'Windows: the window today', 'Beta',
    'Beta. This is what the Windows build draws now: the system’s own title bar and menu bar, with the web bar under them (chrome.rs keeps Frame::Native off macOS; TitleBar.tsx says Windows and Linux keep their native frame). '
    'The system menu bar holds File, Edit, View and Window (menu.rs). The web bar holds the sidebar button, Back, Forward and, at its right end, the environment pill and, in the Ledger layout only, “N waiting on you”. '
    'It has no traffic lights and does not drag the window. The system title bar is drawn plain here: Windows draws the real one. ' + NOTE_SAMPLE + ' Drawn from the code; not run on Windows for this frame.',
    wrapper(ledger_app('', tbr(), False, 'width:auto;height:auto;flex:1 1 auto;min-height:0;border:0;border-radius:0')))
new_html['windows-integrated-toolbar'] = frame(
    'windows-integrated-toolbar', 'Windows: integrated toolbar', 'Planned',
    NOTE_PLANNED + 'The idea: the web bar becomes the window’s title bar, with Minimize, Maximize and Close at its right end and one Menu button in place of the system menu bar. ' + NOTE_BAR +
    'Menu and the window controls are design-only. The page header’s own actions stop short of the end block, as they do now (--bar-end-w). ' + NOTE_SAMPLE,
    integrated())
new_html['windows-integrated-toolbar-compact'] = frame(
    'windows-integrated-toolbar-compact', 'Windows: integrated toolbar, small window (880 px)', 'Planned',
    NOTE_PLANNED + 'From 720 px (the window’s minimum) to 899 px the layout is Small (drawn at 880 px): the sidebar is a drawer behind the sidebar button, and the bar keeps the sidebar button, Back and Forward at the left, the pill, Menu and the window controls at the right. '
    'The waiting count shows only in the Ledger layout, so this default layout has none. Nothing in the bar truncates: the end block does not wrap or shrink (shell.css, .titlebar-end), and the page header leaves room for it. ' + 'Sample: the version and the thread are examples.',
    small_app(tbr(menu_button(), wnr=True, waiting=False), True))
SUB_NOTE = ('Planned design (Menu, and the popup, are not built; today these are the system menu bar’s File, Edit, View and Window, see windows-native-frame). The items and shortcuts are the ones menu.rs builds. ')
new_html['windows-integrated-toolbar-menu'] = frame(
    'windows-integrated-toolbar-menu', 'Windows: integrated toolbar, Menu, File', 'Planned',
    SUB_NOTE + 'File: New Thread, Settings... (Ctrl+,), Check for Updates... and Close Window. Settings and Check for Updates sit in File off macOS. Close Window closes the main window, which only hides it: the tray and the service keep running (hide_on_close). '
    'No keyboard route into Menu is drawn: the code has none.', integrated('File', MENU_FILE))
new_html['windows-integrated-toolbar-menu-edit'] = frame(
    'windows-integrated-toolbar-menu-edit', 'Windows: integrated toolbar, Menu, Edit', 'Planned',
    SUB_NOTE + 'Edit: Undo, Redo, Cut, Copy, Paste, Paste as Text (Ctrl+Shift+V) and Select All. Paste as Text pastes the clipboard without formatting. The shortcuts of the system items are the ones the menu library gives them on Windows.', integrated('Edit', MENU_EDIT))
new_html['windows-integrated-toolbar-menu-view'] = frame(
    'windows-integrated-toolbar-menu-view', 'Windows: integrated toolbar, Menu, View', 'Planned',
    SUB_NOTE + 'View: Toggle Sidebar, Command Palette, Reload, Force Reload, Actual Size, Zoom In, Zoom Out and Toggle Full Screen. Toggle Developer Tools (Ctrl+Shift+I) is added only in debug and devtools builds, so it is not drawn. '
    'Toggle Full Screen is drawn dimmed: the menu library does not support that system item on Windows, so it is expected to be disabled there (read from its source, not run).', integrated('View', MENU_VIEW))
new_html['windows-integrated-toolbar-menu-window'] = frame(
    'windows-integrated-toolbar-menu-window', 'Windows: integrated toolbar, Menu, Window', 'Planned',
    SUB_NOTE + 'Window: Minimize and Maximize, the two system items. The window controls at the bar’s right end do the same.', integrated('Window', MENU_WINDOW))

# ---------------------------------------------------------------- the folder frames
def folder_row(name, git=False):
    return '<div>%s<span>%s</span>%s</div>' % (svg('i-branch' if git else 'i-folder'), name, '<span class="t3">Git repository</span>' if git else '')


def dlg_browser(path, body, up=True, add=True, width=440):
    return ('<div class="dlg wn-dlg" role="dialog" aria-label="Browse this computer" style="width:%dpx"><div class="wn-dh"><h4>Browse this computer</h4><span class="icb" role="button" aria-label="Close" title="Close">%s</span></div>'
            '<div class="wn-db"><div class="wn-br"><div class="wn-bb"><span class="ghost sm%s" role="button"%s>%s Up</span><code class="mono">%s</code></div>%s'
            '<div class="wn-bf"><span class="btn%s" role="button"%s>Add this folder</span></div></div></div></div>'
            % (width, svg('i-x'), '' if up else ' dis', '' if up else ' aria-disabled="true"', svg('i-up'), path, body, '' if add else ' dis', '' if add else ' aria-disabled="true"'))


def listing(rows):
    return '<div class="wn-bl" role="list">%s</div>' % ''.join(rows)


def dlg_add(path, error=None):
    field = ('<span class="v mono">%s</span>' % path) if path else '<span class="v wn-ph mono">~/Documents/Github/orbyn-docs</span>'
    return ('<div class="dlg wn-dlg" role="dialog" aria-label="Add a folder" style="width:440px"><div class="wn-dh"><h4>Add a folder</h4></div><div class="wn-db">'
            '<div style="display:flex;flex-direction:column;gap:6px"><span style="font-size:12px;color:var(--t2)">Folder on this computer</span>'
            '<div class="wn-in"><div class="field">%s</div><span class="ghost" role="button">Browse…</span></div>%s</div>'
            '<p class="wn-fh">The folder is added in place. Nothing is copied. It is not trusted until you trust it.</p></div>'
            '<div class="wn-df"><span class="ghost" role="button">Cancel</span><span class="btn%s" role="button"%s>Add</span></div></div>'
            % (field, ('<p class="wn-fe" role="alert">%s</p>' % error) if error else '', '' if path else ' dis', '' if path else ' aria-disabled="true"'))


def page(dlg, w=1160, h=700, narrow=False):
    if narrow:
        inner = ('<div class="app uni has-side collapsed win wn-n" style="width:auto;height:auto;flex:1 1 auto;min-height:0;border:0;border-radius:0">%s<div class="ebody" style="grid-template-columns:minmax(0,1fr)">'
                 '<main class="emain" style="grid-template-columns:minmax(0,1fr)"><div class="ecol"><div class="empty"></div></div></main></div><div class="scrim">%s</div></div>' % (TB3, dlg))
    else:
        inner = ('<div class="app uni has-side win" style="width:auto;height:auto;flex:1 1 auto;min-height:0;border:0;border-radius:0">%s<div class="tbr">%s</div><div class="ebody" style="grid-template-columns:224px minmax(0,1fr)">%s'
                 '<main class="emain"><div class="ecol"><div class="empty"></div></div></main></div><div class="scrim">%s</div></div>' % (TB3, PILL, ASIDE, dlg))
    return wrapper(inner, w, h)


HOME = r'C:\Users\Sam'
CAP_NATIVE_BAR = 'The system title bar and menu bar are drawn plain: Windows draws the real ones. '
PALETTE_NOTE = ('Browse this computer in the add-project palette (Ctrl O) always opens this picker, in the desktop app too; the native folder dialog is only behind Browse… in Add a folder and Scan a folder. ')
BUILT = ' Drawn from the code; not run on Windows for this frame. Sample: the folders are examples.'

new_html['win-folder-native-return'] = frame(
    'win-folder-native-return', 'Windows: Add a folder, a folder chosen with Browse…', 'Beta',
    'Beta. In the desktop app, Add a folder (and Scan a folder) has a Browse… button beside the path field. It opens the system’s folder dialog, titled “Choose a repository folder”, which Windows draws and which this frame does not repeat. '
    'The chosen path only fills the field as text, here D:\\Projects\\orbyn-docs on another drive; the person can still edit it, and nothing is added or trusted until Add. Cancel in the system dialog leaves the field as it was. ' + CAP_NATIVE_BAR + BUILT,
    page(dlg_add(r'D:\Projects\orbyn-docs')))
new_html['win-folder-native-failed'] = frame(
    'win-folder-native-failed', 'Windows: Add a folder, the system dialog did not open', 'Beta',
    'Beta. When the system folder dialog cannot open, the field is left as it was and the reason shows under it: “This version of the app cannot open the folder dialog. Type the path instead.” '
    'Two other sentences exist for the same place: “The folder dialog did not open. Type the path instead.” and “The folder dialog gave an answer this app cannot use. Type the path instead.” Add stays off until the field has a path. ' + CAP_NATIVE_BAR + BUILT,
    page(dlg_add('', 'This version of the app cannot open the folder dialog. Type the path instead.')))
new_html['win-folder-web-fallback'] = frame(
    'win-folder-web-fallback', 'Windows: Browse this computer', 'Beta',
    'Beta. ' + PALETTE_NOTE + 'It opens in the person’s home folder and shows only folders; a Git repository gets a branch icon and “Git repository”. The path is read-only text, not a field: Up goes to the parent, a row opens that folder, '
    'and “Add this folder” adds the one shown. Close is the X in the title; there is no Cancel and no editable path. ' + CAP_NATIVE_BAR + BUILT,
    page(dlg_browser(HOME, listing([folder_row('Desktop'), folder_row('Documents'), folder_row('Downloads'), folder_row('Music'), folder_row('orbyn-docs', True), folder_row('Projects')]))))
new_html['win-folder-root'] = frame(
    'win-folder-root', 'Windows: Browse this computer, a drive root', 'Beta',
    'Beta. At C:\\ the folder has no parent, so Up is off. The picker lists no drives: another drive is reached by typing its path in the add-project palette, or with Browse… in Add a folder, not from here. ' + CAP_NATIVE_BAR + BUILT,
    page(dlg_browser('C:\\', listing([folder_row('PerfLogs'), folder_row('Program Files'), folder_row('Program Files (x86)'), folder_row('ProgramData'), folder_row('Users'), folder_row('Windows')]), up=False)))
new_html['win-folder-unc'] = frame(
    'win-folder-unc', 'Windows: Browse this computer, a network share', 'Beta',
    'Beta. A path of the form \\\\server\\share is absolute on Windows, so the service reads it like any other; the share root has no parent, so Up is off. The service reads no network list: a share is reached only by a path the person typed or chose. '
    'This frame is read from the code and was not run against a real share. ' + CAP_NATIVE_BAR + 'Sample: the server, share and folders are examples.',
    page(dlg_browser(r'\\fileserver\projects', listing([folder_row('billing-api', True), folder_row('docs'), folder_row('infra', True), folder_row('website')]), up=False)))
new_html['win-folder-loading'] = frame(
    'win-folder-loading', 'Windows: Browse this computer, loading', 'Beta',
    'Beta. While the first read runs the path shows “Loading…”, Up and “Add this folder” are off, and “Loading folders” is announced. The grey bars are drawn only if the wait passes 400 ms. ' + CAP_NATIVE_BAR + 'Sample: none.',
    page(dlg_browser('Loading…', '<div class="wn-sk" role="status" aria-label="Loading folders"><i style="width:62%"></i><i style="width:62%"></i><i style="width:88%"></i><i style="width:74%"></i></div>', up=False, add=False)))
new_html['win-folder-error'] = frame(
    'win-folder-error', 'Windows: Browse this computer, a folder could not be read', 'Beta',
    'Beta. A folder that cannot be opened or read shows “Couldn’t read this folder”, the service’s sentence (here the path and “cannot be read.”), a collapsed Details with its code, and Retry. The path in the bar is the one asked for. '
    'Up and “Add this folder” are both off after a failed read, so Retry or Close is the way out. ' + CAP_NATIVE_BAR + 'Sample: the folder is an example.',
    page(dlg_browser(r'D:\Backups', '<div class="wn-er" role="alert">%s<div><b style="font-weight:500">Couldn’t read this folder</b><span>D:\\Backups cannot be read.</span><details><summary>Details%s</summary></details></div><span class="ghost sm" role="button">Retry</span></div>' % (svg('i-alert'), ''), up=False, add=False)))
new_html['win-folder-empty'] = frame(
    'win-folder-empty', 'Windows: Browse this computer, no folders', 'Beta',
    'Beta. A readable folder with no folders in it says “No folders here”. “Add this folder” stays on: it adds the folder that is shown, empty or not. ' + CAP_NATIVE_BAR + 'Sample: the folder is an example.',
    page(dlg_browser(r'C:\Users\Sam\Projects\scratch', '<div class="wn-es"><b>No folders here</b></div>')))
LONG = r'C:\Users\Sam\Documents\GitHub\clients\contoso\platform\services\billing-api\src'
new_html['win-folder-long'] = frame(
    'win-folder-long', 'Windows: Browse this computer, a long path', 'Beta',
    'Beta. The path stays on one line and is cut at its end with an ellipsis; the full path is its tooltip. Folder names in the list wrap instead of being cut. The end of the path, the folder being added, is the part that is cut: that is how the code draws it. ' + CAP_NATIVE_BAR + 'Sample: the folders are examples.',
    page(dlg_browser(LONG, listing([folder_row('handlers'), folder_row('models'), folder_row('Contoso.Platform.Billing.IntegrationTests.AcceptanceFixtures.Shared'), folder_row('tests', True)]))))
new_html['win-folder-narrow'] = frame(
    'win-folder-narrow', 'Windows: Browse this computer, a narrow window', 'Beta',
    'Beta. The dialog is 440 px wide, or the window less 32 px when that is narrower; here the window is 360 px. The path is cut at its end, names wrap and “Git repository” goes under a long name. The page behind is not repeated. ' + CAP_NATIVE_BAR + 'Sample: the folders are examples.',
    page(dlg_browser(LONG, listing([folder_row('handlers'), folder_row('Contoso.Platform.Billing.IntegrationTests', True), folder_row('tests')]), width=328), 360, 640, narrow=True))

# ---------------------------------------------------------------- place
def place(after_sid, sids):
    global out
    m = sec(out, after_sid)
    out = out[:m.end()] + ''.join('\n' + new_html[s] for s in sids) + out[m.end():]


place('layout-phone', CHROME)
place('add-project-clone', FOLDER)
TOC = {'windows-native-frame': 'Windows: the window today', 'windows-integrated-toolbar': 'Windows: integrated toolbar (Planned)',
       'windows-integrated-toolbar-compact': 'Windows: integrated toolbar, small window, 880 px (Planned)', 'windows-integrated-toolbar-menu': 'Windows: integrated toolbar, Menu, File (Planned)',
       'windows-integrated-toolbar-menu-edit': 'Windows: integrated toolbar, Menu, Edit (Planned)', 'windows-integrated-toolbar-menu-view': 'Windows: integrated toolbar, Menu, View (Planned)',
       'windows-integrated-toolbar-menu-window': 'Windows: integrated toolbar, Menu, Window (Planned)', 'win-folder-native-return': 'Windows: Add a folder, a folder chosen with Browse…',
       'win-folder-native-failed': 'Windows: Add a folder, the system dialog did not open', 'win-folder-web-fallback': 'Windows: Browse this computer',
       'win-folder-root': 'Windows: Browse this computer, a drive root', 'win-folder-unc': 'Windows: Browse this computer, a network share', 'win-folder-loading': 'Windows: Browse this computer, loading',
       'win-folder-error': 'Windows: Browse this computer, a folder could not be read', 'win-folder-empty': 'Windows: Browse this computer, no folders',
       'win-folder-long': 'Windows: Browse this computer, a long path', 'win-folder-narrow': 'Windows: Browse this computer, a narrow window'}
assert set(TOC) == set(NEW)
link = lambda s: '<a href="#%s">%s</a>' % (s, TOC[s])
m = re.search(r'<a href="#layout-phone">[^<]*</a>', out)
assert m and len(re.findall(r'<a href="#layout-phone">', out)) == 1
out = out[:m.end()] + ''.join(link(s) for s in CHROME) + out[m.end():]
anchor = '<a href="#add-project-clone">Add a project: Clone a repository</a>'
out = once(out, anchor, anchor + ''.join(link(s) for s in FOLDER))
out = once(out, 'Sample data, not a real workspace. %d screens' % n_before, 'Sample data, not a real workspace. %d screens' % (n_before + len(NEW)))

# ================================================================ write
assert len(re.findall(r'<section id=', out)) == n_before + len(NEW)
for sid in NEW:
    s = sec(out, sid).group(0)
    assert s.count('<div') == s.count('</div>'), sid
    assert ('href="#%s"' % sid) in out, sid
    assert ('sbb-label">Planned</span>' in s) == (sid.startswith('windows-integrated')), sid
    assert ('sbb-label">Beta</span>' in s) == (not sid.startswith('windows-integrated')), sid
# bytes outside the new sections, the style block, the TOC links and the count are identical
check = out
for sid in NEW:
    check = check.replace('\n' + new_html[sid], '', 1).replace(link(sid), '', 1)
check = check.replace('%d screens' % (n_before + len(NEW)), '%d screens' % n_before, 1)
assert check == src, 'bytes outside the new frames changed'
if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
    print('wrote %s: %d frames added' % (OUT, len(NEW)))
else:
    open(PATH, 'w', encoding='utf-8').write(out)
    print('applied: %d frames added' % len(NEW))
