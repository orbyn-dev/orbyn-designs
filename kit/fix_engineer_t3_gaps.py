#!/usr/bin/env python3
"""T3 gaps (Group 4): Issues page and detail, issue chips on threads, multi-repository projects, linked threads and the thread family, and a Welcome page. Frame ids start with t3gap-.

Everything is built from existing frames (app shell, rows, chips, popovers, settings page, dialogs, phones), see kit/t3gap_lib.py; no new component or style, only inline styles made of the page's tokens.
Code decides (audit/t3-gaps-eng1-data.md, read-only app code orbyn-engineering origin/main b3db5f00b, T3 Code MIT 9168ca73d for function only):
  REAL: GET /api/projects/{id}/pulls/{number}/linked-threads (Thread[]), GET .../breakdown (PullChangeBreakdown: files, added, modified, deleted, renamed, additions, deletions),
        GET /api/threads/{id}/family (ThreadFamily: thread_id, root_thread_id, threads; the one stored edge is parent_thread_id, `relation` names fork / side / subagent),
        clone and publish under /api/source-control, a project's trusted flag and is_git, project git init for a folder that is not Git, WelcomeWizard (pref welcomeDone).
  PLANNED (no code): every issues screen and the issue chip, more than one repository in a project, linked-from-issue, removing the side chat in favour of linked threads, T3's Welcome page.
Existing frames are untouched except: the screen count, a run of TOC links, and one Planned sentence appended to the side chat frames.
Run: python3 kit/fix_engineer_t3_gaps.py [--out PATH]. Idempotent: does nothing when t3gap-issues-list is already in the page. --out writes the result to PATH and leaves the artifact alone (for viewing).
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None
src = open(PATH, encoding='utf-8').read()
if '<section id="t3gap-issues-list">' in src:
    print('t3gap-issues-list already present: nothing to do')
    sys.exit(0)

from t3gap_lib import Lib  # noqa: E402
import t3gap_frames_a  # noqa: E402

L = Lib(src)
frames = []
frames += t3gap_frames_a.frames(L)
try:
    import t3gap_frames_b
    frames += t3gap_frames_b.frames(L)
except ImportError:
    pass
try:
    import t3gap_frames_c
    frames += t3gap_frames_c.frames(L)
except ImportError:
    pass

ids = [f[0] for f in frames]
assert len(ids) == len(set(ids)) and all(i.startswith('t3gap-') for i in ids)
assert not any(('id="%s"' % i) in src for i in ids)

secs = ''.join(L.section(*f) for f in frames)
# ---- side chat frames get one Planned sentence (linked threads replace the side chat); nothing else in them changes
NOTE = ' Planned: linked threads replace the side chat, so this frame goes away when they ship (see t3gap-family-panel).'
out = src
for sid in ('tc-side-chat', 'tc-side-needs-you'):
    m = re.search(r'(<section id="%s"><h2>.*?</h2><p>)(.*?)(</p>)' % sid, out, re.S)
    assert m, sid
    out = out[:m.end(2)] + NOTE + out[m.end(2):]

last = out.rindex('</section>') + len('</section>')
out = out[:last] + '<p class="group-h">T3 gaps, Planned</p>' + secs + out[last:]
tocs = ''.join('<a href="#%s">%s</a>' % (f[0], f[1]) for f in frames)
assert out.count('</nav>') == 1
out = out.replace('</nav>', tocs + '</nav>', 1)
mm = re.search(r'(\d+) screens, each drawn', out)
n = int(mm.group(1))
assert src.count('<section id=') == n and out.count('<section id=') == n + len(frames), (n, src.count('<section id='))
out = out.replace('%d screens, each drawn' % n, '%d screens, each drawn' % (n + len(frames)), 1)
if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
    print('wrote %s: %d -> %d screens' % (OUT, n, n + len(frames)))
else:
    open(PATH, 'w', encoding='utf-8').write(out)
    print('T3 gaps added: %d frames, %d -> %d screens' % (len(frames), n, n + len(frames)))
