#!/usr/bin/env python3
"""T3 gaps, fields and actions the app builds but the first frames did not draw (Engineer): Issues paging (one Load more row and its failure line), a closed issue's closed date, the linked
items (pull requests and threads) on an issue, the Git menu of one repository with the Merge pull request and Review pull request dialogs, and the Changes list grouped by repository.
New frames come from kit/t3gap_frames_d.py and _e.py and are inserted after the frame named in PLACE (and after its TOC link). The existing t3gap frames of kit/t3gap_frames_a/b/c.py are
regenerated in place by id (the issue state is Planned, the Git menu and the Changes list follow the app); the group header and the screen count are updated. Idempotent: a second run
changes nothing. `--out PATH` writes the result to PATH and leaves the artifact alone."""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None
src = open(PATH, encoding='utf-8').read()

from t3gap_lib import Lib  # noqa: E402
import t3gap_frames_a  # noqa: E402
import t3gap_frames_b  # noqa: E402
import t3gap_frames_c  # noqa: E402
import t3gap_frames_d  # noqa: E402
import t3gap_frames_e  # noqa: E402

PLACE = [('t3gap-issues-list-all', ['t3gap-issues-paging-more', 't3gap-issues-paging-loading', 't3gap-issues-paging-last', 't3gap-issues-paging-error', 't3gap-issues-paging-phone']),
         ('t3gap-issue-detail-closed', ['t3gap-issue-closed-date', 't3gap-issue-closed-date-detail', 't3gap-issue-closed-date-not-planned', 't3gap-issue-closed-date-phone']),
         ('t3gap-issue-detail-no-thread', ['t3gap-issue-linked-items', 't3gap-issue-linked-many', 't3gap-issue-linked-empty', 't3gap-issue-linked-error', 't3gap-issue-linked-phone']),
         ('t3gap-repos-thread-git-menu', ['t3gap-repos-git-menu-pr', 't3gap-repos-git-menu-untrusted', 't3gap-repos-merge-dialog', 't3gap-repos-merge-busy', 't3gap-repos-merge-error', 't3gap-repos-merge-done',
                                          't3gap-repos-review-dialog', 't3gap-repos-review-busy', 't3gap-repos-review-error', 't3gap-repos-review-done', 't3gap-repos-git-phone',
                                          't3gap-repos-changes-groups', 't3gap-repos-changes-samename'])]
NEW = [i for _, l in PLACE for i in l]
assert '<section id="t3gap-issues-list-all">' in src

L = Lib(src)
old = t3gap_frames_a.frames(L) + t3gap_frames_b.frames(L) + t3gap_frames_c.frames(L)  # frames_b leaves the repository scene on L for frames_e
frames = {f[0]: f for f in t3gap_frames_d.frames(L) + t3gap_frames_e.frames(L)}
assert sorted(frames) == sorted(NEW), set(frames) ^ set(NEW)
OLD_IDS = [f[0] for f in old]
assert len(OLD_IDS) == 73 and len(set(OLD_IDS)) == 73

out = src
n0 = src.count('<section id=')
added = 0
for f in old:  # regenerate the existing t3gap frames in place (same ids)
    sid, title = f[0], f[1]
    pat = re.compile(r'<section id="%s">.*?</section>' % re.escape(sid), re.S)
    assert len(pat.findall(out)) == 1, sid
    out = pat.sub(lambda m: L.section(*f), out, count=1)
    tp = re.compile(r'<a href="#%s">[^<]*</a>' % re.escape(sid))
    assert len(tp.findall(out)) == 1, sid
    out = tp.sub(lambda m: '<a href="#%s">%s</a>' % (sid, title), out, count=1)
for anchor, ids in PLACE:
    prev = anchor
    for sid in ids:
        sec = L.section(*frames[sid])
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

OLD_H, NEW_H = '<p class="group-h">T3 gaps (Beta; Real data frames are marked)</p>', '<p class="group-h">T3 gaps (Beta; Planned and Real data frames are marked)</p>'
if OLD_H in out:
    assert out.count(OLD_H) == 1
    out = out.replace(OLD_H, NEW_H, 1)
assert out.count(NEW_H) == 1
mm = re.search(r'(\d+) screens, each drawn', out)
n = int(mm.group(1))
assert n0 == out.count('<section id=') - added
if added:
    assert n == n0, (n, n0)
    out = out.replace('%d screens, each drawn' % n, '%d screens, each drawn' % (n + added), 1)
assert out.count('</nav>') == 1
for sid in NEW:
    assert len(re.findall(r'<section id="%s">' % re.escape(sid), out)) == 1, sid
    assert len(re.findall(r'<a href="#%s">' % re.escape(sid), out)) == 1, sid

if out == src:
    print('Issues fields already applied: nothing to do')
    sys.exit(0)
if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
    print('wrote %s: %d -> %d screens, %d new' % (OUT, n0, n0 + added, added))
else:
    open(PATH, 'w', encoding='utf-8').write(out)
    print('Issues fields applied: %d new, %d -> %d screens' % (added, n0, n0 + added))
