#!/usr/bin/env python3
"""Engineer page, pass 179: the Windows integrated bar is 32 px tall (Eng 3, the Windows caption height), not 44 px.

Pass 178 drew the window controls 46 x 32 in windows-controls-states while the older integrated frames drew them 44 px tall. Redrawn to a 32 px bar with 46 x 32 controls:
  windows-integrated-toolbar, windows-integrated-toolbar-compact, windows-integrated-toolbar-menu, -menu-edit, -menu-view, -menu-window   (the shared markup, one new style block)
  windows-drag-regions       the drag strip (::before) 44 -> 32 px, notes say 32 px on Windows
  windows-high-contrast-dpi  .hc-bar 44 -> 32 px, the drag-area note says 32 px (48 / 64 device px at 150 / 200 %)
  windows-controls-states    the caption no longer says the other frames differ
windows-native-frame is not touched: it draws the system caption (32 px, controls 46 x 32) over the web bar that is 44 px today, which is what the app does.

Mechanism: new style block win-bar32-css (after win-controls-css) overrides the shared .app.uni rules only under .wn-int / .wn-cmp, so the macOS frames and the two Settings / Devices Windows
frames (acct-settings-signed-in-windows, devices-list-windows, which draw their own 44 px bar and are not in this task) are byte-identical. Offsets moved with the bar by the same 12 px:
  bar .tb 44 -> 32; end block .tbr.wnr top 8 -> 2 (still 28 px, so it is centred in the bar); .winc and .wcb 44 -> 32; page header .ph.bar 44 -> 32 (its content stays in the bar's band);
  sidebar and thread-list padding-top 56 -> 44 (bar + 12); .wn-int .panel padding-top 54 -> 42 (bar + 10); .wn-pop and .wn-sub top 40 -> 34 (end block's bottom 30 + 4).
Horizontal offsets (--bar-end-w reserve, right:146px, acts margin-right) do not depend on the bar's height and stay.

Read against the app (read only, git show origin/main): web/src/styles/tokens.css --titlebar-h: 44px (and --topbar-h: 44px), shell.css (.titlebar, .titlebar-end height var(--titlebar-h)),
desktop/src-tauri/src/chrome.rs BAR_HEIGHT 44.0 (macOS traffic-light position). The DeepSeek harness was not used (this worker's rules forbid starting CLI inference processes).
Idempotent: does nothing once win-bar32-css exists. `--out PATH` writes to PATH and leaves the artifact alone. All counts asserted; bytes outside the changed sections and the two style
blocks are asserted identical."""
import os
import re
import sys
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None
src = open(PATH, encoding='utf-8').read()
out = src

INT = ['windows-integrated-toolbar', 'windows-integrated-toolbar-compact', 'windows-integrated-toolbar-menu',
       'windows-integrated-toolbar-menu-edit', 'windows-integrated-toolbar-menu-view', 'windows-integrated-toolbar-menu-window']
OTHER = ['windows-drag-regions', 'windows-high-contrast-dpi']
CTRL = 'windows-controls-states'
CHANGED = INT + OTHER + [CTRL]

if 'id="win-bar32-css"' in out:
    print('already applied: nothing to do')
    sys.exit(0)


def sec(text, sid):
    ms = list(re.finditer(r'<section id="%s">.*?</section>' % re.escape(sid), text, re.S))
    assert len(ms) == 1, (sid, len(ms))
    return ms[0]


def once(text, old, new, count=1):
    assert text.count(old) == count, (old[:90], text.count(old))
    return text.replace(old, new)


SENT = ' The bar is 32 px tall and the window controls 46 × 32 px, per Eng 3 (the Windows caption height; design only, Planned: nothing is built). The built web bar is 44 px on macOS (--titlebar-h).'
CLOSE_P = '</p><div class="stage">'

old_sec = {sid: sec(src, sid).group(0) for sid in CHANGED}
new_sec = {}

# ---- the six integrated frames: caption only (the picture moves through the new style block)
for sid in INT:
    s = old_sec[sid]
    assert 'wn-int' in s or 'wn-cmp' in s, sid
    s = once(s, CLOSE_P, SENT + CLOSE_P)
    new_sec[sid] = s

# ---- drag regions
s = old_sec['windows-drag-regions']
s = once(s, CLOSE_P, SENT + CLOSE_P)
s = once(s, 'The bar is one 44 px strip. A drag layer', 'The bar is one 44 px strip on macOS (the Windows bar drawn here is 32 px, per Eng 3). A drag layer')
s = once(s, '<b>Meant to (Windows)</b><span>The same layer over the integrated bar.', '<b>Meant to (Windows)</b><span>The same layer over the integrated bar, which is 32 px tall.')
new_sec['windows-drag-regions'] = s

# ---- high contrast
s = old_sec['windows-high-contrast-dpi']
s = once(s, CLOSE_P, SENT + CLOSE_P)
s = once(s, 'The drag strip is the bar’s height in logical px, the 44 px the app uses today (--titlebar-h), so it grows to 66 and 88 device px with it and its shape does not change.',
         'The drag strip is the bar’s height in logical px, 32 px on Windows per Eng 3 (the app uses 44 px on macOS today, --titlebar-h), so it grows to 48 and 64 device px with it and its shape does not change.')
new_sec['windows-high-contrast-dpi'] = s

# ---- controls states
s = old_sec[CTRL]
s = once(s, 'The integrated-toolbar frames above draw the controls 44 px tall, as tall as the web bar (--titlebar-h); this frame draws the 32 px height asked for in app issue #976, so one of the two changes when this is built.',
         'The integrated-toolbar frames above draw the same 32 px bar and 46 × 32 px controls (the Windows caption height, per Eng 3; app issue #976); the web bar is 44 px on macOS today (--titlebar-h), and 32 px on Windows is design only, Planned: nothing is built.')
new_sec[CTRL] = s

# ---- 178's style block: drag strip and high-contrast bar
ctl_m = list(re.finditer(r'<style id="win-controls-css">.*?</style>', src, re.S))
assert len(ctl_m) == 1
old_ctl = ctl_m[0].group(0)
new_ctl = once(old_ctl, '.app.wd::before{content:"";position:absolute;left:0;top:0;right:0;height:44px;', '.app.wd::before{content:"";position:absolute;left:0;top:0;right:0;height:32px;')
new_ctl = once(new_ctl, '.hc-bar{height:44px;', '.hc-bar{height:32px;')
assert '44px' in new_ctl  # .hc-r min-height rows and the 44 px swatches are not the bar

CSS = '''<style id="win-bar32-css">
/* Windows integrated bar: 32 px (Eng 3). Only under .wn-int / .wn-cmp; every offset that followed the 44 px bar moves by the same 12 px. */
.app.uni.wn-int>.tb,.app.uni.wn-cmp>.tb{height:32px}
.app.uni.wn-int>.tbr.wnr,.app.uni.wn-cmp>.tbr.wnr{top:2px}
.app.uni.wn-int>.winc,.app.uni.wn-cmp>.winc{height:32px}
.app.uni.wn-int>.winc .wcb,.app.uni.wn-cmp>.winc .wcb{height:32px}
.app.uni.wn-int .ph.bar,.app.uni.wn-cmp .ph.bar{height:32px}
.app.uni.has-side.wn-int .side,.app.uni.has-side.wn-int .eside,.app.uni.has-side.wn-cmp .side,.app.uni.has-side.wn-cmp .eside{padding-top:44px}
.app.uni.has-side.wn-int .split>.l,.app.uni.has-side.wn-cmp .split>.l{padding-top:44px}
.app.uni.wn-int .panel{padding-top:42px!important}
.app.wn-int .wn-pop,.app.wn-int .wn-sub{top:34px}
</style>'''

# ---------------------------------------------------------------- apply
for sid in CHANGED:
    out = once(out, old_sec[sid], new_sec[sid])
out = once(out, old_ctl, new_ctl + '\n' + CSS)

# ================================================================ checks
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
    assert 'sbb-label">Planned</span>' in s, sid
    assert '32 px' in s, sid
    assert 'per Eng 3' in s, sid
for sid in INT + OTHER:
    assert 'design only, Planned: nothing is built' in sec(out, sid).group(0), sid
assert 'windows-native-frame' not in CHANGED
check = out.replace(new_ctl + '\n' + CSS, old_ctl, 1)
for sid in CHANGED:
    check = check.replace(new_sec[sid], old_sec[sid], 1)
assert check == src, 'bytes outside the changed sections and style blocks changed'
if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
    print('wrote %s: %d frames redrawn' % (OUT, len(INT) + len(OTHER)))
else:
    open(PATH, 'w', encoding='utf-8').write(out)
    print('applied: %d frames redrawn, %d caption-only' % (len(INT) + len(OTHER), 1))
