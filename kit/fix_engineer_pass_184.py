#!/usr/bin/env python3
"""Engineer page, pass 184: the Windows frames' captions say what PR #1481 merged, and what it did not.

Read against the app (origin/main db106fabf, merge of PR #1481, whose head is d48cac9a2):
  built on main, not run on Windows: Frame::Drawn for Windows (chrome.rs), the drawn window controls (WindowControls.tsx), the Menu button and popup
  (WindowMenu.tsx), the drag layer and double-click maximize on Windows (barDrag.ts, capabilities/main-windows.json), the shell's Menu allowlist and the
  Maximize hit-test rectangle (window_frame.rs), a forced-colors rule for the controls and the Menu button (windowFrame.css, no test).
  NOT on main: commit d8d742f71 on origin/feat/windows-toolbar (32 px Windows bar, inset focus ring, the shellGrid test case). It was pushed after #1481
  merged, has no PR. Main still draws the Windows bar at 44 px (--titlebar-h), the focus ring outside (offset 2 px), and shellGrid.test.ts pins 44 px.
So every picture here (a 32 px bar) is not what main builds: all stay Planned, stages are not redrawn. The captions stop saying "nothing is built" and
"today Windows keeps its native frame", which main made false, and say which parts are built, which test covers them, and which commit is open.
Small word swaps inside three pictures (stale notes): controls-states snap-flyout note, drag-regions notes (Built, Meant to Windows, system menu, window permissions), high-contrast "As the code reads today" note; three notes get a small Planned pill.

Idempotent: does nothing once the pin 'Code read (app origin/main db106fabf)' is in windows-native-frame. `--out PATH` writes to PATH and leaves the artifact alone.
All counts asserted; bytes outside the changed sections are asserted identical."""
import os
import re
import sys
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None
src = open(PATH, encoding='utf-8').read()
PIN = 'Code read (app origin/main db106fabf)'
if PIN in src:
    print('already applied: nothing to do')
    sys.exit(0)

NATIVE = 'windows-native-frame'
INT = 'windows-integrated-toolbar'
CMP = 'windows-integrated-toolbar-compact'
MENUS = ['windows-integrated-toolbar-menu', 'windows-integrated-toolbar-menu-edit',
         'windows-integrated-toolbar-menu-view', 'windows-integrated-toolbar-menu-window']
CTRL = 'windows-controls-states'
DRAG = 'windows-drag-regions'
HC = 'windows-high-contrast-dpi'
SETS = ['acct-settings-signed-in-windows', 'devices-list-windows']
CHANGED = [NATIVE, INT, CMP] + MENUS + [CTRL, DRAG, HC] + SETS


def sec(text, sid):
    ms = list(re.finditer(r'<section id="%s">.*?</section>' % re.escape(sid), text, re.S))
    assert len(ms) == 1, (sid, len(ms))
    return ms[0]


def once(text, old, new):
    assert text.count(old) == 1, (old[:100], text.count(old))
    return text.replace(old, new)


PILL = '<span class="st planned" style="margin-left:6px;vertical-align:middle"><i class="sd"></i>Planned</span>'
OLD_SENT = ' The bar is 32 px tall and the window controls 46 × 32 px, per Eng 3 (the Windows caption height; design only, Planned: nothing is built). The built web bar is 44 px on macOS (--titlebar-h).'
NEW_SENT = (' Height: main (PR #1481, merged as db106fabf) draws the Windows bar at 44 px (--titlebar-h) with the controls 46 × 32 px. This picture draws the 32 px bar from Eng 3, '
            'which is commit d8d742f71 on feat/windows-toolbar: pushed after the merge, no PR, not merged. So the picture stays Planned. ' + PIN + '.')
OLD_FIRST = 'Planned design: nothing on this frame is built. Today Windows keeps its native frame (chrome.rs, Frame::Native), so the window controls and the Menu button below do not exist.'
NEW_FIRST = ('Planned design at 32 px. The integrated frame itself is built on main (chrome.rs, Frame::Drawn on Windows), with the drawn window controls (WindowControls.tsx) and the Menu button (WindowMenu.tsx); '
             'tests: WindowControls.test.tsx and WindowMenu.test.tsx. Built, not run on Windows.')
OLD_MENU = 'Planned design (Menu, and the popup, are not built; today these are the system menu bar’s File, Edit, View and Window, see windows-native-frame).'
NEW_MENU = ('Planned design at 32 px. The Menu button and its popup are built on main (WindowMenu.tsx; WindowMenu.test.tsx: opens with the four groups, closes with Escape, sends every shell item’s id, runs the Edit items). '
            'Built, not run on Windows. The built popup lists all four groups in one list with headings; this frame draws one group at a time.')

old = {sid: sec(src, sid).group(0) for sid in CHANGED}
new = {}

# ---- windows-native-frame (Beta): what the shipped beta build draws; main has moved on
s = old[NATIVE]
s = once(s, 'Beta. This is what the Windows build draws now:', 'Beta. This is what Windows builds before PR #1481 draw (the beta build as shipped):')
s = once(s, '(chrome.rs keeps Frame::Native off macOS; TitleBar.tsx says Windows and Linux keep their native frame)',
         '(then chrome.rs kept Frame::Native off macOS)')
s = once(s, 'Drawn from the code; not run on Windows for this frame.',
         'Drawn from the code; not run on Windows for this frame. Main has since changed Windows (PR #1481, merged as db106fabf): it draws the integrated bar (chrome.rs, Frame::Drawn), see windows-integrated-toolbar. '
         'This native frame is now what Linux and other systems keep (Frame::Native). ' + PIN + '.')
new[NATIVE] = s

# ---- integrated, compact
s = old[INT]
s = once(s, OLD_FIRST, NEW_FIRST)
s = once(s, 'Menu and the window controls are design-only.', 'Menu and the window controls are built on main, at 44 px.')
s = once(s, OLD_SENT, NEW_SENT)
new[INT] = s
s = old[CMP]
s = once(s, OLD_FIRST, NEW_FIRST)
s = once(s, OLD_SENT, NEW_SENT)
new[CMP] = s

# ---- menu frames
for sid in MENUS:
    s = old[sid]
    s = once(s, OLD_MENU, NEW_MENU)
    s = once(s, OLD_SENT, NEW_SENT)
    if sid.endswith('-view'):
        s = once(s, 'so it is expected to be disabled there (read from its source, not run).',
                 'so it is expected to be disabled there (read from its source, not run). The built popup labels it Full Screen, a shell item (id fullscreen), and does not dim it.')
    new[sid] = s

# ---- controls states
s = old[CTRL]
s = once(s, 'Planned design: nothing on this frame is built. Today Windows keeps its native frame (chrome.rs, Frame::Native), so the app draws no window controls. The idea:',
         'Planned design at 32 px. The three controls are built on main (WindowControls.tsx; WindowControls.test.tsx: each command goes to the shell, Restore while maximized, inactive window, Maximize rectangle in device pixels). Built, not run on Windows. The idea:')
s = once(s, '; the web bar is 44 px on macOS today (--titlebar-h), and 32 px on Windows is design only, Planned: nothing is built.',
         '; main draws the Windows bar at 44 px (--titlebar-h), and the 32 px bar is commit d8d742f71 on feat/windows-toolbar, pushed after PR #1481 merged (db106fabf): no PR, not merged. ' + PIN + '.')
s = once(s, '(per Eng 3, not yet built or tested)', '(the shell answers the hit test on main, window_frame.rs; the flyout itself is not observed)')
s = once(s, 'Inside the bar the focus ring is inset so it never leaves the bar; design intent, not built.',
         'Inside the bar the focus ring is inset so it never leaves the bar; design intent, not merged (main draws the ring outside, offset 2 px).')
s = once(s, '<b>Per Eng 3, not yet built or tested</b><span>The three buttons are drawn by us: as far as Eng 3 knows Tauri 2 has no Windows title-bar overlay (he confirms when he builds it). The shell is meant to answer the system’s hit test for the Maximize button’s rectangle (WM_NCHITTEST, HTMAXBUTTON) so Windows 11 can show its snap flyout when the pointer rests there.</span>',
         '<b>Snap flyout: built, not observed' + PILL + '</b><span>The three buttons are drawn by us (WindowControls.tsx). The shell answers the system’s hit test for the Maximize button’s rectangle (WM_NCHITTEST, HTMAXBUTTON, window_frame.rs; its rectangle rule is unit-tested), so Windows 11 can show its snap flyout when the pointer rests there. Best effort: WebView2’s child window may take the mouse first, so the flyout is not observed.</span>')
new[CTRL] = s

# ---- drag regions
s = old[DRAG]
s = once(s, 'Planned design: nothing on this frame is built. Today Windows keeps its native frame (chrome.rs, Frame::Native), so there is no web drag area on Windows: the system’s title bar moves the window. The idea:',
         'Planned design at 32 px. On main the web bar drags the Windows window and a double click on the empty bar toggles maximize (barDrag.ts, attached when the frame is drawn; capabilities/main-windows.json; barDrag.test.ts covers the double-click rule). Built, not run on Windows. The system menu and the resize edge are not built (Planned, below). The idea:')
s = once(s, OLD_SENT, NEW_SENT)
s = once(s, 'The window permissions for both are granted to macOS only (capabilities/main-macos.json); Windows has neither, because it keeps its native frame.',
         'The window permissions for both are granted to macOS (capabilities/main-macos.json) and to Windows (capabilities/main-windows.json).')
s = once(s, '<b>Per Eng 3, not yet built or tested</b>', '<b>System menu and resize edge: not built' + PILL + '</b>')
s = once(s, '<b>Built (macOS only)</b><span>The bar is one 44 px strip on macOS (the Windows bar drawn here is 32 px, per Eng 3).',
         '<b>Built on main (macOS and Windows)</b><span>The bar is one 44 px strip on both (the Windows bar drawn here is 32 px, per Eng 3, not merged).')
s = once(s, '<b>Meant to (Windows)</b><span>The same layer over the integrated bar, which is 32 px tall. Menu, a button, is no-drag, and so is the end block that holds the three window controls. A double click on the empty bar is meant to maximize the window, or restore it when it is maximized.',
         '<b>Windows at 32 px (design)</b><span>The same layer over the integrated bar, which is 32 px tall here. Menu, a button, is no-drag, and so is the end block that holds the three window controls. A double click on the empty bar maximizes the window, or restores it when it is maximized (built on main at 44 px).')
new[DRAG] = s

# ---- high contrast
s = old[HC]
s = once(s, 'Planned design: nothing on this frame is built. Today Windows keeps its native frame (chrome.rs, Frame::Native), so the app draws no window controls, and the web has no high-contrast rule at all. The idea:',
         'Planned design at 32 px. The window controls are built on main, and windowFrame.css gives the controls and the Menu button a forced-colors rule (system colours, Highlight focus ring); no test covers that rule and it was not observed in Windows high contrast, so high contrast stays Planned. The rest of the bar has no high-contrast rule, and display scaling is not built or checked. The idea:')
s = once(s, OLD_SENT, NEW_SENT)
s = once(s, 'Inside the bar the focus ring is inset so it never leaves the bar; design intent, not built.</p>',
         'Inside the bar the focus ring is inset so it never leaves the bar; design intent, not merged.</p>')
s = once(s, '<b>As the code reads today</b><span>No rule for high contrast exists in the web or the desktop shell (no forced-colors, prefers-contrast or system-colour rule), and Windows draws no web controls yet. Everything in this frame is intent.</span>',
         '<b>As the code reads today' + PILL + '</b><span>On main only the window controls and the Menu button have a forced-colors rule (windowFrame.css; no test, not observed in Windows high contrast). The rest of the bar has none, and no prefers-contrast rule exists. The ring on main is outside the button (offset 2 px); the inset ring is d8d742f71, not merged. Scaling is intent.</span>')
s = once(s, '(the app uses 44 px on macOS today, --titlebar-h)', '(main uses 44 px on Windows and macOS, --titlebar-h)')
new[HC] = s

# ---- settings, devices
s = old[SETS[0]]
s = once(s, 'in the Planned integrated title bar; today the Windows build keeps the system’s native frame (Frame::Native, desktop/src-tauri/src/chrome.rs:33), which draws them above the web bar.',
         'in the integrated title bar, which main builds (chrome.rs, Frame::Drawn; WindowControls.tsx; not run on Windows); the Windows build before PR #1481 kept the system’s native frame, which drew them above the web bar.')
s = once(s, OLD_SENT, NEW_SENT)
new[SETS[0]] = s
s = old[SETS[1]]
s = once(s, 'Today it keeps the system’s native window frame (Frame::Native), so Minimize, Maximize and Close are in the system title bar above the web bar (windows-native-frame); drawing them at the right end of the web bar is Planned, and that is what the picture shows.',
         'Main draws Minimize, Maximize and Close at the right end of the web bar (chrome.rs, Frame::Drawn; WindowControls.tsx; not run on Windows); the Windows build before PR #1481 kept the system’s native window frame (windows-native-frame). The picture shows the 32 px design.')
s = once(s, OLD_SENT, NEW_SENT)
new[SETS[1]] = s

out = src
for sid in CHANGED:
    out = once(out, old[sid], new[sid])


class Bal(HTMLParser):
    VOID = {'br', 'img', 'input', 'meta', 'link', 'hr', 'path', 'use', 'rect', 'circle', 'line'}

    def __init__(self):
        super().__init__()
        self.stack = []
        self.bad = []

    def handle_starttag(self, tag, attrs):
        if tag not in self.VOID:
            self.stack.append(tag)

    def handle_startendtag(self, tag, attrs):
        pass

    def handle_endtag(self, tag):
        if tag in self.VOID:
            return
        if not self.stack or self.stack[-1] != tag:
            self.bad.append(tag)
        else:
            self.stack.pop()


assert len(re.findall(r'<section id=', out)) == len(re.findall(r'<section id=', src))
for sid in CHANGED:
    s = sec(out, sid).group(0)
    p = Bal()
    p.feed(s)
    assert not p.bad and not p.stack, (sid, p.bad[:3], p.stack[:3])
    assert s.count('<div') == s.count('</div>'), sid
    assert out.count('id="%s"' % sid) == 1, sid
    assert PIN in s, sid
    assert 'nothing is built' not in s and 'nothing on this frame is built' not in s and 'Today Windows keeps' not in s, sid
    if sid == NATIVE:
        assert 'sbb-label">Beta</span>' in s
    else:
        assert 'sbb-label">Planned</span>' in s, sid
check = out
for sid in CHANGED:
    check = check.replace(new[sid], old[sid], 1)
assert check == src, 'bytes outside the changed sections changed'
if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
    print('wrote %s: %d captions, 3 in-picture notes with a pill, 3 in-picture sentence swaps' % (OUT, len(CHANGED)))
else:
    open(PATH, 'w', encoding='utf-8').write(out)
    print('applied: %d captions, 3 in-picture notes with a pill, 3 in-picture sentence swaps' % len(CHANGED))
