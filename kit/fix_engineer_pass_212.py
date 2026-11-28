#!/usr/bin/env python3
"""Engineer, pass 212: no iOS device frame draws an orientation (pass 211 left 18 frames that still did).

Read against the app (origin/main a2e0b21df, 29 Nov 2026, via git fetch and git show only; see audit/pass-212-ios-portrait.md).
The service sends no orientation for an iOS simulator (crates/orbyn-core/src/devices/parse.rs builds the simctl Device with orientation: None;
devices/tests.rs the_list_reports_both_platforms_with_states_versions_and_orientation asserts ios.orientation == None; rotate on iOS is action_unsupported),
and the web shows an orientation only when the service sends one (DeviceView.tsx, `{orientation ? ... : null}`).

  engineer-designs.html, 18 frames lose the span "Portrait" beside the iPhone's Running:
    device-running, device-tabs, device-menu, device-narrow-panel, device-tools-{appearance, text, accessibility, accessibility-no-screen, location, permissions,
    push, platforms, unavailable}, device-agent-{permission, permission-lead, permission-granted, permission-revoked, off}.
  Only device-running's caption mentioned it ("the orientation the device reported, Portrait"); it now says the bar shows none and why.
  Android frames (Pixel 8) keep their orientation: the service reads it from `dumpsys input`.

Idempotent: does nothing once the pin "Pass 212 (app origin/main a2e0b21df)" is in engineer-designs.html. --out-eng PATH writes there and leaves the artifact alone.
All counts asserted; bytes outside the changed sections identical; ids and order stable."""
import os
import re
import sys
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.join(os.path.dirname(HERE), 'artifacts')
P_ENG = os.path.join(ART, 'engineer-designs.html')


def arg(name):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else None


E = open(P_ENG, encoding='utf-8').read()
PIN = 'Pass 212 (app origin/main a2e0b21df)'
if PIN in E:
    print('already applied: nothing to do')
    sys.exit(0)

SPAN = '<span aria-label="Orientation" style="font-size:12px;color:var(--t1);font-variant-numeric:tabular-nums">Portrait</span>'
IOS = ('device-running device-tabs device-menu device-narrow-panel '
       'device-tools-appearance device-tools-text device-tools-accessibility device-tools-accessibility-no-screen device-tools-location '
       'device-tools-permissions device-tools-push device-tools-platforms device-tools-unavailable '
       'device-agent-permission device-agent-permission-lead device-agent-permission-granted device-agent-permission-revoked device-agent-off').split()
assert len(IOS) == 18 and len(set(IOS)) == 18

OLD_CAP = 'the bar (name, Running and the orientation the device reported, Portrait), the stage'
NEW_CAP = ('the bar (name and Running; the real service sends no orientation for an iOS simulator, devices/tests.rs '
           'the_list_reports_both_platforms_with_states_versions_and_orientation asserts none, so the bar shows none; the picture drew “Portrait” and does not now), the stage')

sections = list(re.finditer(r'<section id="([^"]+)">.*?</section>', E, re.S))
by_id = {m.group(1): m for m in sections}
out, last, changed = [], 0, []
for m in sections:
    sid = m.group(1)
    if sid not in IOS:
        continue
    s = m.group(0)
    assert s.count(SPAN) == 1, (sid, s.count(SPAN))
    assert re.search(r'<b style="color:var\(--t1\)">iPhone[^<]*</b><span class="t3" style="font-size:12px">Running</span>' + re.escape(SPAN), s), sid
    s2 = s.replace(SPAN, '')
    if sid == 'device-running':
        assert s2.count(OLD_CAP) == 1
        s2 = s2.replace(OLD_CAP, NEW_CAP)
        k = s2.index('</p>')
        s2 = s2[:k] + ' ' + PIN + '.' + s2[k:]
    out.append(E[last:m.start()])
    out.append(s2)
    last = m.end()
    changed.append(sid)
out.append(E[last:])
assert sorted(changed) == sorted(IOS), set(IOS) ^ set(changed)
N = ''.join(out)

# checks
assert len(re.findall(r'<section id="', N)) == len(re.findall(r'<section id="', E))
assert [m.group(1) for m in re.finditer(r'<section id="([^"]+)"', N)] == [m.group(1) for m in re.finditer(r'<section id="([^"]+)"', E)]
for m in re.finditer(r'<section id="([^"]+)">.*?</section>', N, re.S):
    sid, s = m.group(1), m.group(0)
    if sid in IOS:
        assert 'aria-label="Orientation"' not in s and 'Portrait' not in re.sub(r'<p>.*?</p>', '', s, flags=re.S), sid
    elif re.search(r'<b style="color:var\(--t1\)">iPhone[^<]*</b><span class="t3" style="font-size:12px">Running</span><span aria-label="Orientation"', s):
        raise AssertionError('iOS orientation remains in ' + sid)
# bytes outside the changed sections identical
for m in re.finditer(r'<section id="([^"]+)">.*?</section>', E, re.S):
    if m.group(1) not in IOS:
        assert m.group(0) in N


class Bal(HTMLParser):
    VOID = {'meta', 'link', 'br', 'hr', 'img', 'input', 'path', 'use', 'circle', 'rect', 'line', 'polyline', 'ellipse', 'stop'}

    def __init__(self):
        super().__init__()
        self.st, self.bad = [], 0

    def handle_starttag(self, t, a):
        if t not in self.VOID:
            self.st.append(t)

    def handle_startendtag(self, t, a):
        pass

    def handle_endtag(self, t):
        if t in self.VOID:
            return
        if self.st and self.st[-1] == t:
            self.st.pop()
        else:
            self.bad += 1


for sid in IOS:
    b = Bal()
    b.feed(re.search(r'<section id="%s">.*?</section>' % sid, N, re.S).group(0))
    assert b.bad == 0 and not b.st, (sid, b.bad, b.st)

dest = arg('--out-eng') or P_ENG
with open(dest, 'w', encoding='utf-8') as f:
    f.write(N)
print('changed %d frames: %s' % (len(changed), ' '.join(changed)))
