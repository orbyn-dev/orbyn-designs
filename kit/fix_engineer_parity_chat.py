#!/usr/bin/env python3
"""Parity chat (Engineer), batch 1: chat and attachments. Adds the pc-* frames of B8 (photo converting), B43 (transcript dragged into the composer), B61 (marks on mid-turn messages),
C19 (image gallery in a message and its lightbox), D27 (attached file viewer header) and K36 (imported thread with its earlier messages).

Code decides: each frame group's header comment (kit/pc_frames_a.py, _b.py, _c.py) lists what the app (orbyn-engineering origin/main) has and what it lacks; Beta = the code has it or Eng 1 builds it on a finished contract,
Planned = the code lacks it (B8, B43, K36 and the Download started toast).

Appends one group header and the pc-* sections after the last section, one TOC link per frame before </nav>, and bumps the screen count. Idempotent: a second run changes nothing (a frame already in the page is regenerated in
place, so editing the frame sources and rerunning updates it). `--out PATH` writes the result to PATH and leaves the artifact alone. Counts are asserted; nothing outside the pc-* sections, their TOC links,
the group header and the screen count is touched.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None
src = open(PATH, encoding='utf-8').read()

from pc_lib import PC  # noqa: E402
import pc_frames_a  # noqa: E402
import pc_frames_b  # noqa: E402
import pc_frames_c  # noqa: E402

EXPECT = {'pc-b8-': 4, 'pc-b43-': 5, 'pc-b61-': 6, 'pc-c19-': 10, 'pc-d27-': 10, 'pc-k36-': 2}
GROUP = '<p class="group-h">Parity: chat and attachments (batch 1)</p>'

L = PC(src)
frames = pc_frames_a.frames(L) + pc_frames_b.frames(L) + pc_frames_c.frames(L)
ids = [f[0] for f in frames]
assert len(ids) == len(set(ids)), 'duplicate ids'
for pre, n in EXPECT.items():
    assert len([i for i in ids if i.startswith(pre)]) == n, (pre, [i for i in ids if i.startswith(pre)])
assert len(ids) == sum(EXPECT.values()) and all(i.startswith('pc-') for i in ids)


def section(sid, title, label, desc, body):
    pill = '<span class="st planned" style="vertical-align:middle;margin-left:8px"><i class="sd"></i>Planned</span>'
    lab = pill if label == 'Planned' else ('<span class="sbb-label">%s</span>' % label)
    return '<section id="%s"><h2>%s%s</h2><p>%s</p>%s</section>' % (sid, title, lab, desc, body)


old_ids = re.findall(r'<section id="(pc-[^"]+)">', src)
assert len(old_ids) == len(set(old_ids)) and set(old_ids) <= set(ids), set(old_ids) - set(ids)
assert len(old_ids) in (0, len(ids)), len(old_ids)  # none, or all of them after a first run
out = src
assert out.count('</nav>') == 1
if not old_ids:
    secs = ''.join(section(*f) for f in frames)
    last = out.rindex('</section>') + len('</section>')
    out = out[:last] + GROUP + secs + out[last:]
    tocs = ''.join('<a href="#%s">%s</a>' % (f[0], f[1]) for f in frames)
    out = out.replace('</nav>', tocs + '</nav>', 1)
else:
    for f in frames:
        sid = f[0]
        pat = re.compile(r'<section id="%s">.*?</section>' % re.escape(sid), re.S)
        assert len(pat.findall(out)) == 1, sid
        out = pat.sub(lambda m: section(*f), out, count=1)
        tp = re.compile(r'<a href="#%s">[^<]*</a>' % re.escape(sid))
        assert len(tp.findall(out)) == 1, sid
        out = tp.sub(lambda m: '<a href="#%s">%s</a>' % (sid, f[1]), out, count=1)
assert out.count(GROUP) == 1

mm = re.search(r'(\d+) screens, each drawn', out)
n = int(mm.group(1))
assert src.count('<section id=') == n, (n, src.count('<section id='))
add_n = out.count('<section id=') - n
assert add_n == (0 if old_ids else len(ids)), add_n
out = out.replace('%d screens, each drawn' % n, '%d screens, each drawn' % (n + add_n), 1)
assert len(re.findall(r'<section id="pc-', out)) == len(ids) and out.count('</nav>') == 1
assert len(re.findall(r'<a href="#pc-', out)) == len(ids)

if out == src:
    print('parity chat already applied: nothing to do')
    sys.exit(0)
if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
    print('wrote %s: %d -> %d screens' % (OUT, n, n + add_n))
else:
    open(PATH, 'w', encoding='utf-8').write(out)
    print('parity chat applied: %d frames, %d -> %d screens' % (len(ids), n, n + add_n))
