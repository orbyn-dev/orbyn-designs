#!/usr/bin/env python3
"""Parity follow-up (Engineer): every frame of an in-scope parity row is Beta, and the batch-2 corrections from Engineering 1.

Does three things to artifacts/engineer-designs.html and nothing else:
1. Regenerates the pb-* sections (63 now: 58 + 5 Welcome frames added) in place from kit/pb_lib.py, pb_frames_a.py and pb_frames_b.py (same ids, same order; new ids go after their group neighbour): all of them Beta now; the Welcome frames (pb-k59-*) follow the ruling on app PR #950 (first run opens the setup wizard; afterwards an empty home shows Welcome; with projects Welcome is reachable from the command palette; Projects section: New project, Clone, Add a folder, Recent); the theme inspector (pb-k15-*) keeps Settings open (its modal layer is hidden and the app dimmed) and uses the
   breadcrumb on a wide window; the breadcrumb replaces the back link on a wide window and the back link stays on a narrow one (pb-k55-*). The group header and the TOC titles follow.
2. Relabels device-fold-* (H24 and H25, 2D) to Beta: section title, opening word, the Device tab pill and the sentence about the Device tab.
3. Relabels the Planned pc-* frames (pc-b8-*, pc-b43-*, pc-k36-*, pc-d27-save-file) to Beta: pill and the "Planned:" sentence.
Frames that stay Planned: none of these falls in an excluded group (A54, P20, H35, I24, the H24 3D model, the Crew Review queue, worker tools in Code Mode).

Run: python3 kit/fix_engineer_parity_beta.py [--out PATH]. Idempotent: the result is a pure function of the page and the kit, a second run changes nothing (and says so).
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

OLD_GROUP = '<p class="group-h">Parity batch 2: browser, devices and settings (Beta and Planned, by the code)</p>'
NEW_GROUP = '<p class="group-h">Parity batch 2: browser, devices and settings (Beta)</p>'
SEC = r'<section id="%s">.*?</section>'

out = src

# ---------------------------------------------------------------- 1. pb-* regenerated in place (new ones inserted after the frame before them)
L = PB(src)
frames = pb_frames_a.frames(L) + pb_frames_b.frames(L)
ids = [f[0] for f in frames]
assert len(ids) == len(set(ids)) and all(i.startswith('pb-') for i in ids)
have = re.findall(r'<section id="(pb-[^"]+)">', src)
assert set(have) <= set(ids) and [i for i in ids if i in have] == have, 'unexpected pb-* sections on the page'
n_new = 0
for k, (sid, title, label, desc, body) in enumerate(frames):
    assert label == 'Beta', sid
    new = L.section(sid, title, label, desc, body)
    assert new.count('<section') == 1 and new.count('<div') == new.count('</div>'), sid
    link = '<a href="#%s">%s</a>' % (sid, re.sub(r'<[^>]+>', '', title))
    m = re.search(SEC % re.escape(sid), out, re.S)
    if m:
        out = out[:m.start()] + new + out[m.end():]
        out, n = re.subn(r'<a href="#%s">[^<]*</a>' % re.escape(sid), lambda _m: link, out)
        assert n == 1, sid
    else:
        assert k > 0
        prev = ids[k - 1]
        pm = re.search(SEC % re.escape(prev), out, re.S)
        out = out[:pm.end()] + '\n' + new + out[pm.end():]
        out, n = re.subn(r'(<a href="#%s">[^<]*</a>)' % re.escape(prev), lambda _m: _m.group(1) + link, out)
        assert n == 1, sid
        n_new += 1
if n_new:
    m = re.search(r'(\d+) screens, each drawn', out)
    n0 = int(m.group(1))
    assert out.count('<section id=') == n0 + n_new, (n0, out.count('<section id='))
    out = out.replace('%d screens, each drawn' % n0, '%d screens, each drawn' % (n0 + n_new), 1)
assert out.count(OLD_GROUP) + out.count(NEW_GROUP) == 1
out = out.replace(OLD_GROUP, NEW_GROUP)

# ---------------------------------------------------------------- 2 and 3. device-fold-* and pc-* to Beta
PILL_STAGE = '<span class="st planned" style="margin-left:8px;vertical-align:middle"><i class="sd"></i>Planned</span>'
PILL_STAGE_B = '<span class="st beta" style="margin-left:8px;vertical-align:middle"><i class="sd"></i>Beta</span>'
PILL_H2 = '<span class="st planned" style="vertical-align:middle;margin-left:8px"><i class="sd"></i>Planned</span>'
PILL_H2_B = '<span class="sbb-label">Beta</span>'
DEV_OLD = 'The Device tab is Planned: the app has no device panel yet (H20 to H27 and H31 are open).'
DEV_NEW = 'The Device tab is Beta: the app has no device panel yet (H20 to H27 and H31 are open), and Engineering 1 builds it this sprint.'
PC = {
    'pc-b8-': ('Planned: nothing converts or shrinks a photo today.', 'Beta, built this sprint: nothing converts or shrinks a photo yet.'),
    'pc-b43-': ('Planned: a transcript file does not exist yet (the export is core work).', 'Beta, built this sprint: a transcript file does not exist yet (the export is core work).'),
    'pc-k36-': ('Planned: an import resumes the agent’s own session in the project and copies no messages, so an imported thread opens empty today.',
                'Beta, built this sprint: an import resumes the agent’s own session in the project and copies no messages, so an imported thread opens empty today.'),
    'pc-d27-save-file': ('Planned: the same toast the lightbox’s Save already shows', 'Beta, built this sprint: the same toast the lightbox’s Save already shows'),
}
all_ids = re.findall(r'<section id="([^"]+)"', out)
fold = [i for i in all_ids if i.startswith('device-fold-')]
pcs = [i for i in all_ids if i.startswith(tuple(PC)) and not i.startswith('pc-d27-save-error')]
assert len(fold) == 10, fold
assert len(pcs) == 12, pcs
changed = 0
for sid in fold + pcs:
    m = re.search(SEC % re.escape(sid), out, re.S)
    s = m.group(0)
    t = s
    if sid in fold:
        t = t.replace(' (Planned)</h2>', '</h2>', 1).replace('<p>Planned. ', '<p>Beta. ', 1).replace(DEV_OLD, DEV_NEW).replace(PILL_STAGE, PILL_STAGE_B)
    else:
        key = [k for k in PC if sid.startswith(k)][0]
        t = t.replace(PILL_H2, PILL_H2_B, 1).replace(PC[key][0], PC[key][1])
    assert 'Planned' not in t, (sid, re.findall(r'.{50}Planned.{50}', t)[:2])
    assert 'Beta' in t, sid
    if t != s:
        out = out[:m.start()] + t + out[m.end():]
        changed += 1
for sid in fold:
    out, n = re.subn(r'(<a href="#%s">[^<]*?) \(Planned\)</a>' % re.escape(sid), r'\1</a>', out)
    assert n in (0, 1)
assert not re.search(r'<a href="#device-fold-[^"]*">[^<]*Planned', out)

assert re.findall(r'<section id="([^"]+)"', out) == all_ids
if out == src:
    print('parity beta follow-up already applied: nothing to do')
    sys.exit(0)
if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
    print('wrote %s (%d pb-* regenerated, %d device-fold and pc relabelled)' % (OUT, len(ids), changed))
else:
    open(PATH, 'w', encoding='utf-8').write(out)
    print('parity beta follow-up: %d pb-* regenerated, %d device-fold and pc sections relabelled' % (len(ids), changed))
