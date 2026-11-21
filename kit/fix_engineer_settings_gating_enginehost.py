#!/usr/bin/env python3
"""Settings gating, the row ring, Settings > Browser narrow, the API key row opted in with no key, and the engine host status as the app reads it (Engineer): 26 new frames.

Frames come from kit/sg_frames.py and are inserted after the frame named in PLACE (and after its TOC link); nothing else on the page is regenerated. Idempotent: a second run changes
nothing. `--out PATH` writes the result to PATH and leaves the artifact alone."""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None
src = open(PATH, encoding='utf-8').read()

from pb_lib import PB  # noqa: E402
import sg_frames  # noqa: E402

PLACE = [('pb-k55-deep-link', ['pb-k55-row-anchor', 'pb-k55-row-anchor-still', 'pb-k55-row-anchor-narrow']),
         ('pb-k55-unknown', ['pb-k55-gated', 'pb-k55-gated-narrow']),
         ('pb-h10-list', ['pb-h10-list-narrow']),
         ('enginehost-keychain-rejected', ['enginehost-keychain-nokey', 'enginehost-keychain-nokey-narrow', 'enginehost-keychain-nokey-detail', 'enginehost-keychain-nokey-remove-failed', 'enginehost-keychain-row-states']),
         ('enginehost-maint-processes-stop', ['enginehost-unknown-list', 'enginehost-unknown-detail', 'enginehost-unknown-narrow', 'enginehost-crash-stderr', 'enginehost-crash-stderr-long',
                                              'enginehost-crash-stderr-narrow', 'enginehost-exit-lines', 'enginehost-error-phrases', 'enginehost-actions', 'enginehost-actions-processes',
                                              'enginehost-actions-restart-ask', 'enginehost-restart-count', 'enginehost-restart-count-narrow', 'enginehost-maint-processes-readonly',
                                              'enginehost-maint-processes-readonly-narrow'])]
NEW = [i for _, l in PLACE for i in l]
assert len(NEW) == 26 and len(set(NEW)) == 26
L = PB(src)
frames = {f[0]: f for f in sg_frames.frames(L)}
assert sorted(frames) == sorted(NEW), set(frames) ^ set(NEW)

out = src
n0 = src.count('<section id=')
added = 0
for anchor, ids in PLACE:
    prev = anchor
    for sid in ids:
        sec = L.section(*frames[sid])
        assert sec.count('<section') == 1 and sec.count('<div') == sec.count('</div>'), sid
        pat = re.compile(r'<section id="%s">.*?</section>' % re.escape(sid), re.S)
        if pat.search(out):
            assert len(pat.findall(out)) == 1
            out = pat.sub(lambda m: sec, out, count=1)
            tp = re.compile(r'<a href="#%s">[^<]*</a>' % re.escape(sid))
            assert len(tp.findall(out)) == 1, sid
            out = tp.sub(lambda m: '<a href="#%s">%s</a>' % (sid, frames[sid][1]), out, count=1)
        else:
            m = re.search(r'<section id="%s">.*?</section>' % re.escape(prev), out, re.S)
            assert m, prev
            out = out[:m.end()] + sec + out[m.end():]
            tp = re.compile(r'(<a href="#%s">[^<]*</a>)' % re.escape(prev))
            assert len(tp.findall(out)) == 1, prev
            out = tp.sub(lambda m: m.group(1) + '<a href="#%s">%s</a>' % (sid, frames[sid][1]), out, count=1)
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
    print('Settings gating and engine host frames already applied: nothing to do')
    sys.exit(0)
if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
    print('wrote %s: %d -> %d screens, %d new' % (OUT, n0, n0 + added, added))
else:
    open(PATH, 'w', encoding='utf-8').write(out)
    print('applied: %d new, %d -> %d screens' % (added, n0, n0 + added))
