#!/usr/bin/env python3
"""T3 gaps rulings (Engineer): revises the 53 t3gap-* frames built by kit/fix_engineer_t3_gaps.py (PR #367) after the lead's rulings of 2026-11-21, and adds the frames the rulings need.

Rulings applied: (1) Issues list, detail, chips, multi-repository and Welcome are Beta, not Planned (a Beta pill, notes, group header; Planned stays only where T3 Code and the code lack it: starting a new thread from an issue,
and the link-a-thread frames of the thread family); (2) where T3 Code has it (9168ca73d, orbyn-references/t3code, MIT, function only) the behaviour and fields match it in our look: issue fields, merged trackers, publish dialog,
repository choice and per-repository sections; (3) tracker sign-in: GitHub uses the gh login, Azure DevOps, Forgejo, GitLab and Linear an API token in the keychain (the flow of the enginehost-keychain frames), no OAuth;
(4) filters are state, label, assignee and search; (5) Closed as not planned is its own state where the tracker reports it, plain Closed otherwise; (6) Git actions are per repository, no all-repositories button;
(7) a folder that is not trusted cannot join a multi-repository project until trusted (the Trust this folder prompt); (8) Welcome replaces the empty home; (9) a linked thread is a side relation, not a fork;
(10) T3 Code at 9168ca73d still has the standalone side chat, so ours is kept as it is: the Planned sentence the first kit added to tc-side-chat and tc-side-needs-you is removed.

The frame sources are kit/t3gap_lib.py and kit/t3gap_frames_a.py, _b.py, _c.py (revised in this change). This script replaces each existing t3gap-* section by its regenerated version (same id), inserts the new
sections after the frame before them, updates the TOC links and the group header, removes the two side chat sentences and updates the screen count. Idempotent: a second run changes nothing. `--out PATH` writes the
result to PATH and leaves the artifact alone (for viewing). Counts are asserted; nothing outside the changed sections, the TOC run, the group header and the screen count is touched.
Note: kit/fix_engineer_t3_gaps.py (the first kit) imports the same frame modules, so it now builds the revised frames; it is only for a page that has none of them.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None
src = open(PATH, encoding='utf-8').read()
assert '<section id="t3gap-issues-list">' in src, 'run kit/fix_engineer_t3_gaps.py first (PR #367)'

from t3gap_lib import Lib  # noqa: E402
import t3gap_frames_a  # noqa: E402
import t3gap_frames_b  # noqa: E402
import t3gap_frames_c  # noqa: E402

FIRST_53 = 53
EXPECT_NEW = ['t3gap-issue-detail-state-menu', 't3gap-issue-in-panel', 't3gap-tracker-token-enter', 't3gap-tracker-token-saved', 't3gap-tracker-token-rejected',
              't3gap-tracker-token-enter-forgejo', 't3gap-tracker-token-enter-azure', 't3gap-tracker-host-unreachable',
              't3gap-repos-publish-provider', 't3gap-repos-publish-done', 't3gap-repos-thread-git-menu',
              't3gap-thread-details-issue-one', 't3gap-thread-details-issues-several', 't3gap-thread-details-issue-none', 't3gap-thread-details-issues-narrow', 't3gap-thread-link-issue-picker',
              't3gap-thread-link-issue-loading', 't3gap-thread-link-issue-no-tracker', 't3gap-thread-link-issue-error', 't3gap-thread-link-issue-narrow']

L = Lib(src)
frames = t3gap_frames_a.frames(L) + t3gap_frames_b.frames(L) + t3gap_frames_c.frames(L)
ids = [f[0] for f in frames]
assert len(ids) == len(set(ids)) and all(i.startswith('t3gap-') for i in ids)
assert len(ids) == FIRST_53 + len(EXPECT_NEW), len(ids)
old_ids = re.findall(r'<section id="(t3gap-[^"]+)">', src)
assert len(old_ids) == len(set(old_ids)) and set(old_ids) <= set(ids), set(old_ids) - set(ids)
NEW = [i for i in ids if i not in old_ids]
assert set(old_ids) | set(NEW) == set(ids)
assert len(old_ids) in (FIRST_53, len(ids)), len(old_ids)  # the 53 frames of PR #367, or all of them after a first run of this script
assert not NEW or sorted(NEW) == sorted(EXPECT_NEW), NEW
for sid in ids:
    assert len(re.findall(r'<section id="%s">' % re.escape(sid), L.src)) == (1 if sid in old_ids else 0), sid

out = src
nav_a, nav_b = out.index('<nav'), out.index('</nav>')
assert out.count('</nav>') == 1
prev_exist = None  # the section after which the next new section is inserted
for f in frames:
    sid, title, label, desc, body = f
    sec = L.section(*f)
    pat = re.compile(r'<section id="%s">.*?</section>' % re.escape(sid), re.S)
    ms = pat.findall(out)
    if sid in old_ids:
        assert len(ms) == 1, sid
        out = pat.sub(lambda m: sec, out, count=1)
        # TOC link text follows the new title
        tp = re.compile(r'<a href="#%s">[^<]*</a>' % re.escape(sid))
        assert len(tp.findall(out)) == 1, sid
        out = tp.sub(lambda m: '<a href="#%s">%s</a>' % (sid, title), out, count=1)
    else:
        assert not ms and prev_exist, sid
        # insert after the previous frame's section and after its TOC link
        m = re.search(r'<section id="%s">.*?</section>' % re.escape(prev_exist), out, re.S)
        out = out[:m.end()] + sec + out[m.end():]
        tp = re.compile(r'(<a href="#%s">[^<]*</a>)' % re.escape(prev_exist))
        assert len(tp.findall(out)) == 1, prev_exist
        out = tp.sub(lambda m: m.group(1) + '<a href="#%s">%s</a>' % (sid, title), out, count=1)
    prev_exist = sid

# ---- the first kit's Planned sentence on the two side chat frames goes away (T3 Code still has the side chat: ours is kept as it is)
NOTE = ' Planned: linked threads replace the side chat, so this frame goes away when they ship (see t3gap-family-panel).'
for sid in ('tc-side-chat', 'tc-side-needs-you'):
    m = re.search(r'<section id="%s"><h2>.*?</h2><p>(.*?)</p>' % sid, out, re.S)
    assert m, sid
    if NOTE in m.group(1):
        assert m.group(1).count(NOTE) == 1 and m.group(1).endswith(NOTE), sid
        out = out[:m.end(1) - len(NOTE)] + out[m.end(1):]

# ---- s-source and s-x-source-more: the lead's wording for tokens replaces "Orbyn holds no forge tokens"
OLD_S = 'Bitbucket has no command line tool, and Orbyn holds no forge tokens.'
NEW_S = 'Bitbucket has no command line tool. GitHub uses your gh sign-in. Tokens you add for other trackers are kept in your keychain and never shown again.'
for sid in ('s-source', 's-x-source-more'):
    m = re.search(r'<section id="%s">.*?</section>' % sid, out, re.S)
    assert m, sid
    if OLD_S in m.group(0):
        assert m.group(0).count(OLD_S) == 1, sid
        out = out[:m.start()] + m.group(0).replace(OLD_S, NEW_S) + out[m.end():]
    assert NEW_S in re.search(r'<section id="%s">.*?</section>' % sid, out, re.S).group(0), sid

# ---- group header
OLD_H, NEW_H = '<p class="group-h">T3 gaps, Planned</p>', '<p class="group-h">T3 gaps (Beta; Planned and Real data frames are marked)</p>'
if OLD_H in out:
    assert out.count(OLD_H) == 1
    out = out.replace(OLD_H, NEW_H, 1)
assert out.count(NEW_H) == 1

# ---- screen count
mm = re.search(r'(\d+) screens, each drawn', out)
n = int(mm.group(1))
assert src.count('<section id=') == n
add_n = out.count('<section id=') - n
assert add_n == len(NEW), (add_n, len(NEW))
out = out.replace('%d screens, each drawn' % n, '%d screens, each drawn' % (n + add_n), 1)
assert out.count('<section id=') == n + add_n
assert len(re.findall(r'<section id="t3gap-', out)) == len(ids)
assert out.count('</nav>') == 1

if out == src:
    print('t3gap rulings already applied: nothing to do')
    sys.exit(0)
if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
    print('wrote %s: %d -> %d screens, %d frames regenerated, %d new' % (OUT, n, n + add_n, len(old_ids), len(NEW)))
else:
    open(PATH, 'w', encoding='utf-8').write(out)
    print('T3 gaps rulings applied: %d frames regenerated, %d new, %d -> %d screens' % (len(old_ids), len(NEW), n, n + add_n))
