"""Engineer Designs: Account and sync (Phase 1) plus decisions of record on Parts B, C and D.
1. Settings › Account category in every Settings frame (after General); Secrets moves beside Maintenance (one destination, no duplicates); the Settings windows get 28 px more height.
2. New frames: acct-*, sync-*, devices-*, signout-* (kit/acct_frames.py).
3. Decisions (kit/acct_decisions.py): welcome as three steps, scopes Planned (remote access), toolchain wording, Part D items, narrow frames with a hidden panel tab strip.
Idempotent: does nothing once acct-settings-signed-in exists. Run from the repo root."""
import re
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import acct_lib  # noqa: E402
import acct_frames  # noqa: E402
from acct_lib import Base  # noqa: E402

P = os.environ.get('ACCT_TARGET', 'artifacts/engineer-designs.html')
s = open(P).read()
if 'id="acct-settings-signed-in"' in s:
    sys.exit(0)

# ---------------------------------------------------------------- 1. Settings categories
GEN = re.compile(r'(<div class="nav(?: on)?" style="height:28px">General</div>)')
ACC = '<div class="nav" style="height:28px">Account</div>'
SEC = re.compile(r'<div class="nav( on)?" style="height:28px">Secrets</div>')
MAINT = re.compile(r'(<div style="height:8px"></div>)(<div class="nav(?: on)?" style="height:28px">Maintenance</div>)')


def nav_pass(s):
    n_acc = len(GEN.findall(s))
    s = GEN.sub(lambda m: m.group(1) + ACC, s)
    # Secrets moves out of the Agents group and sits above Maintenance
    out, pos, moved = [], 0, 0
    for m in re.finditer(r'<section id="[^"]+">.*?</section>', s, re.S):
        sec = m.group(0)
        sm = SEC.search(sec)
        if sm and MAINT.search(sec):
            on = sm.group(1) or ''
            sec = SEC.sub('', sec, count=1)
            sec = MAINT.sub(lambda mm: mm.group(1) + '<div class="nav%s" style="height:28px">Secrets</div>' % on + mm.group(2), sec, count=1)
            moved += 1
        out.append(s[pos:m.start()]); out.append(sec); pos = m.end()
    out.append(s[pos:])
    return ''.join(out), n_acc, moved


s, n_acc, moved = nav_pass(s)
assert n_acc > 120, n_acc
assert moved == n_acc, (moved, n_acc)

APP_PAT = re.compile(r'<div class="app uni has-side"((?: data-th="[a-z]+")?)(?: style="([^"]*)")?>')
NAV_H = 784
NAV_ANCHOR = re.compile(r'<div class="nav(?: on)?" style="height:28px">Scheduled tasks</div>')


def fit_heights(s):
    out, pos, n = [], 0, 0
    for m in re.finditer(r'<section id="[^"]+">.*?</section>', s, re.S):
        sec = m.group(0)
        if NAV_ANCHOR.search(sec):
            a = APP_PAT.search(sec)
            if a:
                dth, st = a.group(1), a.group(2)
                new = None
                if st is None:
                    new = '<div class="app uni has-side"%s style="height:%dpx">' % (dth, NAV_H)
                else:
                    h = re.search(r'height:(\d+)px', st)
                    if h and int(h.group(1)) < NAV_H:
                        new = '<div class="app uni has-side"%s style="%s">' % (dth, st.replace(h.group(0), 'height:%dpx' % NAV_H))
                    elif not h:
                        new = '<div class="app uni has-side"%s style="%s;height:%dpx">' % (dth, st.rstrip(';'), NAV_H)
                if new:
                    sec = sec[:a.start()] + new + sec[a.end():]
                    n += 1
        out.append(s[pos:m.start()]); out.append(sec); pos = m.end()
    out.append(s[pos:])
    return ''.join(out), n


s, fit_n = fit_heights(s)

# ---------------------------------------------------------------- 2. new frames
s = s.replace('</style>', acct_lib.AC_CSS + '</style>', 1)
B = Base(s)
frames = acct_frames.build(B, s)
ids = [i for i, _, _ in frames]
assert len(ids) == len(set(ids)), [i for i in ids if ids.count(i) > 1]
for i in ids:
    assert 'id="%s"' % i not in s, i


def h2(html):
    return re.search(r'<h2>(.*?)</h2>', html, re.S).group(1)


def insert_after(s, anchor_id, items):
    a = s.index('<section id="%s"' % anchor_id)
    b = s.index('</section>', a) + 10
    s = s[:b] + ''.join(h for _, _, h in items) + s[b:]
    m = re.search(r'<a href="#%s">.*?</a>' % re.escape(anchor_id), s)
    links = ''.join('<a href="#%s">%s</a>' % (i, h2(h)) for i, _, h in items)
    return s[:m.end()] + links + s[m.end():]


s = insert_after(s, 'account', frames)

# ---------------------------------------------------------------- 3. decisions
import acct_decisions  # noqa: E402
s = acct_decisions.apply(s)

n = s.count('<section id=')
s = re.sub(r'\b\d+ screens, each drawn', '%d screens, each drawn' % n, s)
open(P, 'w').write(s)
print('sections', n, 'new account/sync frames', len(ids), 'settings frames with Account', n_acc, 'taller', fit_n)
