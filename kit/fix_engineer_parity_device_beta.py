#!/usr/bin/env python3
"""Parity follow-up 2 (Engineer): the Device tab frames are Beta, and the Welcome notes follow the ruling on #950.

Changes artifacts/engineer-designs.html and nothing else:
1. The 46 device-* frames that still carried a Planned Device tab pill (every device-* frame except device-fold-*, done in the last pass) are Beta: the pill in the frame and, where it sits in
   the title, in the heading and the TOC; the sentence "The Device tab is Planned: the app has no device panel yet (H20 ... are open)" now says Beta and that Engineering 1 builds it this sprint.
   Parity rows: H20 to H27 and H31 are in scope (docs/parity.md: open, needs the device tool chain; H24 and H25 only the 2D part). The excluded device rows (H28 SSH hosts, H29 EAS, H30 Simlock,
   H32 mobile viewer) have no device-* frame, so nothing here stays Planned.
2. t3gap-welcome-page* (5 frames): "it goes away as soon as there is a project" is replaced by the ruling: the welcome steps come first; once finished or skipped an empty home shows Welcome; with
   projects the home stays the draft view and Welcome stays in the command palette (pb-k59-palette).
Run: python3 kit/fix_engineer_parity_device_beta.py [--out PATH]. Idempotent.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None
src = open(PATH, encoding='utf-8').read()
out = src
SEC = r'<section id="%s">.*?</section>'

ids = re.findall(r'<section id="(device-[^"]+)"', src)
dev = [i for i in ids if not i.startswith('device-fold-')]
assert len(dev) == 46, len(dev)
SENT = re.compile(r'The Device tab is Planned: the app has no device panel yet \((H20 to H2[67][^)]*?) are open\)\.')
PILL = re.compile(r'<span class="st planned"([^>]*)><i class="sd"></i>Planned</span>')
PILL_H2 = '<span class="st planned" style="vertical-align:middle;margin-left:8px"><i class="sd"></i>Planned</span>'
changed = 0
planned_before = sum(1 for i in dev if 'Planned' in re.search(SEC % re.escape(i), src, re.S).group(0))
assert planned_before in (0, 46), planned_before
for sid in dev:
    m = re.search(SEC % re.escape(sid), out, re.S)
    s = t = m.group(0)
    t = t.replace(PILL_H2, '<span class="sbb-label">Beta</span>', 1)
    t = SENT.sub(lambda x: 'The Device tab is Beta: the app has no device panel yet (%s are open), and Engineering 1 builds it this sprint.' % x.group(1), t)
    t = PILL.sub(lambda x: '<span class="st beta"%s><i class="sd"></i>Beta</span>' % x.group(1), t)
    assert 'Planned' not in t, (sid, re.findall(r'.{60}Planned.{60}', t)[:2])
    if t != s:
        out = out[:m.start()] + t + out[m.end():]
        changed += 1
    out, n = re.subn(r'(<a href="#%s">[^<]*?)\s*(?:\(Planned\)|Planned)</a>' % re.escape(sid), r'\1</a>', out)
    assert n in (0, 1)

# ---- 2. t3gap-welcome-page* regenerated from the t3gap kit (code decides, app PR #950): Recent projects instead of the agent-history row, the app's own subtitle,
#         the first-run frame redrawn as the empty home after the steps, and a note that the app's page has no Issue trackers section yet
sys.path.insert(0, HERE)
from t3gap_lib import Lib  # noqa: E402
import t3gap_frames_a  # noqa: E402
import t3gap_frames_b  # noqa: E402
import t3gap_frames_c  # noqa: E402
wel = re.findall(r'<section id="(t3gap-welcome-page[^"]*)"', src)
assert len(wel) == 5, wel
LL = Lib(src)
t3 = t3gap_frames_a.frames(LL) + t3gap_frames_b.frames(LL) + t3gap_frames_c.frames(LL)
wchanged = 0
for f in t3:
    if f[0] not in wel:
        continue
    sid = f[0]
    pat = re.compile(SEC % re.escape(sid), re.S)
    new = LL.section(*f)
    assert new.count('<section') == 1 and new.count('<div') == new.count('</div>'), sid
    m = pat.search(out)
    if m.group(0) != new:
        out = out[:m.start()] + new + out[m.end():]
        wchanged += 1
    out, n = re.subn(r'<a href="#%s">[^<]*</a>' % re.escape(sid), lambda _m: '<a href="#%s">%s</a>' % (sid, f[1]), out)
    assert n == 1, sid

# ---- 3. palette-prs-loading and -unreadable (A37, in scope, PR search still to build) to Beta
pchanged = 0
for sid in ('palette-prs-loading', 'palette-prs-unreadable'):
    m = re.search(SEC % re.escape(sid), out, re.S)
    s0 = t = m.group(0)
    t = re.sub(r'(<h2>[^<]*?) \(Planned\)</h2>', r'\1<span class="sbb-label">Beta</span></h2>', t, count=1)
    t = t.replace('Planned: the app draws nothing here.', 'Beta, built this sprint (A37: pull request search): the app draws nothing here yet.', 1)
    t = re.sub(r'<span class="st planned"([^>]*)><i class="sd"></i>Planned</span>', r'<span class="st beta"\1><i class="sd"></i>Beta</span>', t)
    assert 'Planned' not in t, sid
    if t != s0:
        out = out[:m.start()] + t + out[m.end():]
        pchanged += 1
    out, n = re.subn(r'(<a href="#%s">[^<]*?) \(Planned\)</a>' % re.escape(sid), r'\1</a>', out)
    assert n in (0, 1)

assert re.findall(r'<section id="([^"]+)"', out) == re.findall(r'<section id="([^"]+)"', src)
assert not re.search(r'<a href="#device-[^"]*">[^<]*Planned', out)
if out == src:
    print('device beta follow-up already applied: nothing to do')
    sys.exit(0)
if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
else:
    open(PATH, 'w', encoding='utf-8').write(out)
print('device beta follow-up: %d device-* sections, %d welcome frames, %d palette frames changed' % (changed, wchanged, pchanged))
