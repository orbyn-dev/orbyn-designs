#!/usr/bin/env python3
"""Engineer page, pass 180: the last two Windows frames with a 44 px bar move to 32 px, and the toolbar focus ring is inset inside the Windows bar.

Pass 179 (#544) drew the Windows integrated frames with a 32 px bar and 46 x 32 controls (Eng 3, design only, Planned). Two frames still drew the 44 px Windows bar:
  acct-settings-signed-in-windows, devices-list-windows
Redrawn to the same 32 px bar. They get one more class, wn-set, on the .app div; the new rules in win-bar32-css are scoped to .wn-set, so the macOS frames and every other frame stay byte-identical.
Offsets move with the bar by the same 12 px as in 179:
  bar .tb 44 -> 32; the controls .winc and .wcb 44 -> 32 (46 x 32); sidebar padding-top 56 -> 44 (bar + 12); settings list (.split>.l) padding-top 56 -> 44;
  the page header .split>.r>.ph padding-top 22 -> 10 (its content keeps the same place under the bar; the page below it moves up 12 with it). There is no end block (.tbr) and no panel in these two frames.
Horizontal offsets (acts margin-right 150, sidebar and list widths) do not depend on the bar's height and stay.

Focus ring (the issue found in 179): the 28 px toolbar buttons keep 2 px above and below in a 32 px bar, so a 2px / offset 2px ring would reach 2 px past the bar at the top edge. Ruling from the Designer:
inside the Windows bar the toolbar buttons (.tbi, and the Menu button .wn-menu) draw an INSET ring, outline-offset -2px, same 2 px and colour, so nothing leaves the bar. Rule added to win-bar32-css for .wn-int, .wn-cmp and .wn-set.
The high-contrast frame draws it the same way (.hc-bt.foc offset 2 -> -2); the frames' captions say it ("Inside the bar the focus ring is inset so it never leaves the bar; design intent, not built").
windows-drag-regions already drew the buttons' ring inset (outline-offset -2px); the other windows-* frames draw no focus ring and are unchanged (the integrated frames, native frame).

Idempotent: does nothing once wn-set exists. `--out PATH` writes to PATH and leaves the artifact alone. All counts asserted; bytes outside the changed sections and the two style blocks are asserted identical."""
import os
import re
import sys
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None
src = open(PATH, encoding='utf-8').read()
out = src

SETS = ['acct-settings-signed-in-windows', 'devices-list-windows']
HC = 'windows-high-contrast-dpi'
CTRL = 'windows-controls-states'
CHANGED = SETS + [HC, CTRL]

if 'wn-set' in out:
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
RING = ' Inside the bar the focus ring is inset so it never leaves the bar; design intent, not built.'
CLOSE_P = '</p><div class="stage">'

old_sec = {sid: sec(src, sid).group(0) for sid in CHANGED}
new_sec = {}

# ---- the two Settings / Devices frames: caption, and the wn-set class on the frame
s = old_sec[SETS[0]]
s = once(s, 'start at the left edge of the 44 px bar and Minimize', 'start at the left edge of the bar and Minimize')
s = once(s, CLOSE_P, SENT + CLOSE_P)
s = once(s, '<div class="app uni has-side win" style="height:1216px">', '<div class="app uni has-side win wn-set" style="height:1216px">')
new_sec[SETS[0]] = s
s = old_sec[SETS[1]]
s = once(s, CLOSE_P, SENT + CLOSE_P)
s = once(s, '<div class="app uni has-side win" style="height:820px">', '<div class="app uni has-side win wn-set" style="height:820px">')
new_sec[SETS[1]] = s

# ---- high contrast: caption, focus-ring note
s = old_sec[HC]
s = once(s, CLOSE_P, RING + CLOSE_P)
s = once(s, 'in high contrast it is meant to take the system’s highlight colour, still 2 px, still outside the button.',
         'in high contrast it is meant to take the system’s highlight colour, still 2 px. Inside the bar the ring is inset (offset −2 px) so it never leaves the bar: the buttons are 28 px in a 32 px bar, and an outside ring would reach 2 px past its top edge. Design intent, not built.')
new_sec[HC] = s

# ---- controls states: caption
s = old_sec[CTRL]
s = once(s, CLOSE_P, RING + CLOSE_P)
new_sec[CTRL] = s

# ---- style block
old_css_m = list(re.finditer(r'<style id="win-bar32-css">.*?</style>', src, re.S))
assert len(old_css_m) == 1
old_css = old_css_m[0].group(0)
ADD = '''/* Pass 180: the Settings and Devices Windows frames (.wn-set) move to the 32 px bar too, and the toolbar focus ring is inset inside the Windows bar (buttons 28 px in a 32 px bar). */
.app.uni.win.wn-set>.tb{height:32px}
.app.uni.win.wn-set>.winc,.app.uni.win.wn-set>.winc .wcb{height:32px}
.app.uni.has-side.wn-set .side,.app.uni.has-side.wn-set .eside{padding-top:44px}
.app.uni.has-side.wn-set .split>.l{padding-top:44px}
.app.uni.wn-set .split>.r>.ph{padding-top:10px}
.app.uni:is(.wn-int,.wn-cmp,.wn-set)>.tb .tbi:is(:focus-visible,.foc,.focusring),.app.uni:is(.wn-int,.wn-cmp)>.tbr.wnr .wn-menu:is(:focus-visible,.foc,.focusring){outline:2px solid var(--t1);outline-offset:-2px}
.hc-bar .hc-bt.foc{outline-offset:-2px}
</style>'''
new_css = once(old_css, '</style>', ADD)

# ---------------------------------------------------------------- apply
for sid in CHANGED:
    out = once(out, old_sec[sid], new_sec[sid])
out = once(out, old_css, new_css)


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
for sid in SETS:
    s = sec(out, sid).group(0)
    assert '32 px' in s and 'per Eng 3' in s and 'design only, Planned: nothing is built' in s and 'wn-set' in s and '44 px bar' not in s, sid
for sid in (HC, CTRL):
    assert 'Inside the bar the focus ring is inset so it never leaves the bar; design intent, not built.' in sec(out, sid).group(0), sid
assert out.count('wn-set') == len(re.findall(r'wn-set', new_css)) + 2
check = out.replace(new_css, old_css, 1)
for sid in CHANGED:
    check = check.replace(new_sec[sid], old_sec[sid], 1)
assert check == src, 'bytes outside the changed sections and style block changed'
if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
    print('wrote %s: %d frames redrawn, %d caption-only' % (OUT, 3, 1))
else:
    open(PATH, 'w', encoding='utf-8').write(out)
    print('applied: %d frames redrawn (2 to 32 px, 1 focus ring), %d caption-only' % (3, 1))
