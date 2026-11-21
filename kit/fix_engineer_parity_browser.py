#!/usr/bin/env python3
"""Parity batch 2 (Engineer): browser, devices and settings frames, prefix pb- (pb-h2-*, pb-h10-*, pb-h16-*, pb-h36-*, pb-j26-*, pb-k15-*, pb-k26-*, pb-k55-*, pb-k59-*).

Code decides (orbyn-engineering origin/main, read only, with docs/parity.md and output/harness-crew/eng1-parity-triage-2026-11-21.md): a frame is Beta where the code has the behaviour and Planned where it lacks it.
Reused, not redrawn: H34 (Windows capture setup) is the existing snapshot-setup-windows frame; K59's one-page Welcome is the merged t3gap-welcome-page* frames (only what they lack is added: pb-k59-*).
Frame sources: kit/pb_lib.py (helpers cloned from existing frames), kit/pb_frames_a.py (H2, H10, H16, H36), kit/pb_frames_b.py (J26, K15, K26, K55, K59).

Run: python3 kit/fix_engineer_parity_browser.py [--out PATH]. Idempotent: does nothing when the pb-* sections are present (all-or-none, counts asserted). The new sections go in a new group at the end of the page, their
TOC links at the end of the TOC, and the screen count is updated; nothing else in the page is touched. `--out PATH` writes the result to PATH and leaves the artifact alone (for viewing).
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None
src = open(PATH, encoding='utf-8').read()

from pb_lib import PB  # noqa: E402
import pb_frames_a  # noqa: E402
import pb_frames_b  # noqa: E402

GROUP = '<p class="group-h">Parity batch 2: browser, devices and settings (Beta and Planned, by the code)</p>'
L = PB(src)
frames = pb_frames_a.frames(L) + pb_frames_b.frames(L)
ids = [f[0] for f in frames]
assert len(ids) == len(set(ids)) and all(i.startswith('pb-') for i in ids)
assert len(ids) == 58, len(ids)

have = re.findall(r'<section id="(pb-[^"]+)">', src)
if have:
    assert sorted(have) == sorted(ids), 'partial pb-* frames on the page: %s' % sorted(set(ids) ^ set(have))
    assert src.count(GROUP) == 1
    print('parity batch 2 frames already present (%d): nothing to do' % len(have))
    sys.exit(0)
assert GROUP not in src

secs = []
for sid, title, label, desc, body in frames:
    s = L.section(sid, title, label, desc, body)
    assert s.count('<section') == 1 and s.count('<div') == s.count('</div>'), sid
    secs.append(s)

anchor = '\n  <p class="note">Sample data, not a real workspace.'
assert src.count(anchor) == 1
k = src.index(anchor)
assert src[:k].rstrip().endswith('</section>')
out = src[:k] + '\n  ' + GROUP + '\n'.join(secs) + src[k:]
assert out.count('</nav>') == 1
links = ''.join('<a href="#%s">%s</a>' % (f[0], re.sub(r'<[^>]+>', '', f[1])) for f in frames)
j = out.index('</nav>')
out = out[:j] + links + out[j:]
m = re.search(r'(\d+) screens, each drawn', out)
n0 = int(m.group(1))
assert src.count('<section id=') == n0 and out.count('<section id=') == n0 + len(frames), (n0, out.count('<section id='))
out = out.replace('%d screens, each drawn' % n0, '%d screens, each drawn' % (n0 + len(frames)), 1)
all_ids = re.findall(r'<section id="([^"]+)"', out)
assert len(all_ids) == len(set(all_ids))
assert out.index('<p class="group-h">Parity batch 2') > out.index('<section id="t3gap-welcome-page-narrow">')
if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
    print('wrote %s: %d -> %d screens (%d new)' % (OUT, n0, n0 + len(frames), len(frames)))
else:
    open(PATH, 'w', encoding='utf-8').write(out)
    print('parity batch 2: %d new frames; %d -> %d screens' % (len(frames), n0, n0 + len(frames)))
