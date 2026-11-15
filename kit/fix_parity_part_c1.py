"""Engineer Designs, Part C PR 1: Products Research's Part B decisions (devices, Snap Shot, Preview more menu) and the Part A badge
decisions (compact Preview badge in provider rows and pickers; vendor install URLs marked Example).
Rebuilds the device-*, snapshot-* and preview-more-* frames from kit/parity_b_*.py (which carry the decisions) in place of the old ones.
Idempotent: does nothing once device-launcher-disabled exists. Run from the repo root."""
import re
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parity_b_lib import Base  # noqa: E402
import parity_b_device  # noqa: E402
import parity_b_snap  # noqa: E402

P = 'artifacts/engineer-designs.html'
s = open(P).read()
if 'id="device-launcher-disabled"' in s:
    sys.exit(0)

SEC = re.compile(r'<section id="((?:device|snapshot|preview-more)-[a-z0-9-]+)"')


def remove_section(s, sid):
    a = s.index('<section id="%s"' % sid)
    b = s.index('</section>', a) + 10
    return s[:a] + s[b:]


# ---- 1. drop the old Part B sections and their nav links
old_ids = SEC.findall(s)
assert len(old_ids) == 66, len(old_ids)
for sid in old_ids:
    s = remove_section(s, sid)
    s, n = re.subn(r'<a href="#%s">.*?</a>' % re.escape(sid), '', s, count=1)
    assert n == 1, sid

# ---- 2. rebuild from the updated generators
B = Base(s)
dev = parity_b_device.build(B, s)
snap = parity_b_snap.build(B, s)
ids = [i for i, _, _ in dev + snap]
assert len(ids) == len(set(ids)), [i for i in ids if ids.count(i) > 1]
assert 'device-3d' not in ids and 'device-fold' not in ids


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

# ---- 3. Part A: compact Preview badge, Example on vendor URLs
def section_span(s, sid):
    a = s.index('<section id="%s"' % sid)
    return a, s.index('</section>', a) + 10


def edit(s, sid, fn):
    a, b = section_span(s, sid)
    new = fn(s[a:b])
    return s[:a] + new + s[b:]


BADGE = '<span class="st beta">Preview</span>'


def list_row(t):
    # the OpenCode row: add the compact badge beside its Ready state
    old = '<b style="font-weight:400;color:var(--t1)">OpenCode</b><br><small class="t3" style="font-size:12px">2.2.5 · over ACP</small></span><span style="display:flex;gap:6px;flex-wrap:wrap;justify-content:flex-end"><span class="st ok"><i class="sd"></i>Ready</span></span>'
    assert t.count(old) == 1, t.count(old)
    return t.replace(old, old.replace('<span class="st ok"><i class="sd"></i>Ready</span></span>', '<span class="st ok"><i class="sd"></i>Ready</span>' + BADGE + '</span>'))


for sid in ('provider-list', 'provider-list-narrow'):
    s = edit(s, sid, list_row)
s = edit(s, 'provider-list-more', lambda t: t)  # lists Kimi Code, Antigravity, Pi, Muse Code: none is on the Preview protocol


def picker(t):
    t = t.replace('<small>Ready · Preview protocol</small>', '<small>Ready</small>')
    t = t.replace('Not verified, Unmanaged, Preview protocol.', 'Not verified, Unmanaged, Preview.')
    t = t.replace('<h2>Engine picker: every engine with its state</h2><p>', '<h2>Engine picker: every engine with its state</h2><p>', 1)
    return t


for sid in ('provider-picker', 'provider-picker-narrow'):
    s = edit(s, sid, picker)

for sid in ('model-picker', 'model-picker-scroll-end', 'model-picker-narrow'):
    s = edit(s, sid, lambda t: t.replace('<div class="mph">OpenCode</div>', '<div class="mph">OpenCode ' + BADGE + '</div>'))

EX = '<span class="st"><i class="sd"></i>Example</span>'
s = edit(s, 'install-vendor', lambda t: t.replace('Open Cursor’s instructions · cursor.com</span>', 'Open Cursor’s instructions · cursor.com</span>' + EX, 1).replace(
    'official install page, cursor.com. Orbyn installs nothing itself.', 'official install page, cursor.com (the exact address is an example that Engineering confirms). Orbyn installs nothing itself.', 1))
s = edit(s, 'provider-grok', lambda t: t.replace('Open xAI’s instructions · x.ai</span>', 'Open xAI’s instructions · x.ai</span>' + EX, 1).replace(
    'official page, x.ai, then check again.', 'official page, x.ai (the exact address is an example that Engineering confirms), then check again.', 1))

n = s.count('<section id=')
s = re.sub(r'\b\d+ screens, each drawn', '%d screens, each drawn' % n, s)
open(P, 'w').write(s)
print('sections', n, 'new frames', len(ids))
