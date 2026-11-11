"""Engineer Designs, Part B of the unfinished rows: the device panel (device-*), Snap Shot (snapshot-*) and the Preview more menu
(preview-more-*). Idempotent: does nothing if device-launcher is already present. Run from the repo root."""
import re
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parity_b_lib import Base, PB_CSS  # noqa: E402
import parity_b_device  # noqa: E402
import parity_b_snap  # noqa: E402

P = 'artifacts/engineer-designs.html'
s = open(P).read()
if 'id="device-launcher"' in s:
    sys.exit(0)

s = s.replace('</style>', PB_CSS + '</style>', 1)
B = Base(s)
dev = parity_b_device.build(B, s)
snap = parity_b_snap.build(B, s)

ids = [i for i, _, _ in dev + snap]
assert len(ids) == len(set(ids)), [i for i in ids if ids.count(i) > 1]


def title(h):
    return re.search(r'<h2>(.*?)</h2>', h, re.S).group(1)


def strip_tags(t):
    return re.sub(r'<[^>]+>', '', t)


def insert_after(s, anchor_id, htmls):
    a = s.index('<section id="%s"' % anchor_id)
    b = s.index('</section>', a) + 10
    return s[:b] + ''.join(htmls) + s[b:]


def nav_after(s, anchor_id, items):
    m = re.search(r'<a href="#%s">.*?</a>' % re.escape(anchor_id), s)
    links = ''.join('<a href="#%s">%s</a>' % (sid, label) for sid, label, _ in items)
    return s[:m.end()] + links + s[m.end():]


snap_main = [x for x in snap if x[0].startswith('snapshot-') and not x[0].startswith('snapshot-settings')]
snap_set = [x for x in snap if x[0].startswith('snapshot-settings')]
prev = [x for x in snap if x[0].startswith('preview-more-')]

s = insert_after(s, 'x-browser-device', [h for _, _, h in dev])
s = nav_after(s, 'x-browser-device', dev)
s = insert_after(s, 'x-browser-pick', [h for _, _, h in prev + snap_main])
s = nav_after(s, 'x-browser-pick', prev + snap_main)
s = insert_after(s, 's-x-general-desktop', [h for _, _, h in snap_set])
s = nav_after(s, 's-x-general-desktop', snap_set)

n = s.count('<section id=')
s = re.sub(r'\b\d+ screens, each drawn', '%d screens, each drawn' % n, s)
open(P, 'w').write(s)
print('sections', n, 'new', len(dev) + len(snap))
