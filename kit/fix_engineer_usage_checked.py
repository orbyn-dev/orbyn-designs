#!/usr/bin/env python3
"""Usage limit readouts: "Checked N min ago", checking again, and a failed check that keeps the last answer (Engineer, Beta): 19 new frames, prefix usage-checked-.

Frames come from kit/usage_checked_frames.py and are inserted after the frame named in PLACE (and after its TOC link); nothing else on the page is regenerated. No existing frame is edited.
Idempotent: a second run changes nothing. `--out PATH` writes the result to PATH and leaves the artifact alone."""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None
src = open(PATH, encoding='utf-8').read()

import usage_checked_frames  # noqa: E402

PANEL = ['usage-checked-panel-' + s for s in ('fresh', 'minutes', 'old', 'refreshing', 'failed', 'minutes-narrow', 'failed-narrow')]
ROW = ['usage-checked-row-' + s for s in ('fresh', 'minutes', 'old', 'refreshing', 'failed')]
PAGE = ['usage-checked-page-' + s for s in ('fresh', 'minutes', 'old', 'refreshing', 'failed', 'minutes-narrow', 'failed-narrow')]
PLACE = [('thread-details-limit-reached', ROW + PANEL), ('usage-providers-narrow', PAGE)]
NEW = [i for _, l in PLACE for i in l]
assert len(NEW) == 19 and len(set(NEW)) == 19
frames = {f[0]: f for f in usage_checked_frames.build(src)}
assert sorted(frames) == sorted(NEW), set(frames) ^ set(NEW)

out = src
n0 = src.count('<section id=')
added = 0
for anchor, ids in PLACE:
    prev = anchor
    for sid in ids:
        _, title, label, desc, body = frames[sid]
        sec = '<section id="%s"><h2>%s<span class="sbb-label">%s</span></h2><p>%s</p>%s</section>' % (sid, title, label, desc, body)
        assert sec.count('<section') == 1 and sec.count('<div') == sec.count('</div>'), sid
        pat = re.compile(r'<section id="%s">.*?</section>' % re.escape(sid), re.S)
        if pat.search(out):
            assert len(pat.findall(out)) == 1
            out = pat.sub(lambda m: sec, out, count=1)
            tp = re.compile(r'<a href="#%s">[^<]*</a>' % re.escape(sid))
            assert len(tp.findall(out)) == 1, sid
            out = tp.sub(lambda m: '<a href="#%s">%s</a>' % (sid, title), out, count=1)
        else:
            m = re.search(r'<section id="%s">.*?</section>' % re.escape(prev), out, re.S)
            assert m, prev
            out = out[:m.end()] + sec + out[m.end():]
            tp = re.compile(r'(<a href="#%s">[^<]*</a>)' % re.escape(prev))
            assert len(tp.findall(out)) == 1, prev
            out = tp.sub(lambda m: m.group(1) + '<a href="#%s">%s</a>' % (sid, title), out, count=1)
            added += 1
        prev = sid
mm = re.search(r'(\d+) screens, each drawn', out)
n = int(mm.group(1))
assert n0 == out.count('<section id=') - added
if added:
    assert n == n0, (n, n0)
    out = out.replace('%d screens, each drawn' % n, '%d screens, each drawn' % (n + added), 1)
for sid in NEW:
    assert len(re.findall(r'<section id="%s">' % re.escape(sid), out)) == 1, sid
    assert len(re.findall(r'<a href="#%s">' % re.escape(sid), out)) == 1, sid
if out == src:
    print('Usage checked frames already applied: nothing to do')
    sys.exit(0)
if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
    print('wrote %s: %d -> %d screens, %d new' % (OUT, n0, n0 + added, added))
else:
    open(PATH, 'w', encoding='utf-8').write(out)
    print('applied: %d new, %d -> %d screens' % (added, n0, n0 + added))
