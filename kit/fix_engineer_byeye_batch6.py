#!/usr/bin/env python3
"""Engineer page: by-eye pass, batch 6 (2026-11-22, the last). Edits found by looking at the 10 deferred devices-* frames, devices-rename, devices-this-device-detail and the 18 Device frames of pass 103
that were only seen as panel crops (list in audit/byeye-batch-6.md); that file has every verdict.

Each edit is (section id, old text, new text, places) and runs only inside that section. Counts are asserted. Idempotent: does nothing once every new text is
present and no old text is left. Bytes outside the changed sections are asserted identical, the section ids (in order), the TOC and the section count too.
Four sections change a picture (PICTURE below); every other edit is caption-only and the
.stage of its section is asserted byte-identical. `--out PATH` writes to PATH and leaves the artifact alone.
Run from anywhere: python3 kit/fix_engineer_byeye_batch6.py
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None

# sections whose picture changes (stage must differ); every other edited section keeps its stage byte for byte
PICTURE = {'devices-loading', 'devices-error', 'devices-removed', 'device-tools-permissions'}

SKR = '<div class="ac-skr" style="flex-direction:column;align-items:stretch;gap:6px;padding:10px 0"><i style="width:60%;flex:none"></i><i style="width:35%;flex:none"></i></div>'
MENU = '<span class="icb" role="button" aria-label="Device menu" title="Device menu"><svg class="ic" aria-hidden="true"><use href="#i-more"/></svg></span>'
PROD = ' Production today: three buttons disabled with a Planned pill.'

EDITS = [
    # ---- pictures ----
    # devices-loading: DevicesPage.tsx draws two placeholder rows, each a 60% bar over a 35% bar (account.css .ac-skr), not three rows with an icon square
    ('devices-loading',
     '<div class="ac-skr"><i style="width:28px;height:28px;border-radius:8px;flex:none"></i><i style="width:160px"></i><i style="width:80px;flex:none"></i></div>'
     '<div class="ac-skr"><i style="width:28px;height:28px;border-radius:8px;flex:none"></i><i style="width:190px"></i><i style="width:80px;flex:none"></i></div>'
     '<div class="ac-skr"><i style="width:28px;height:28px;border-radius:8px;flex:none"></i><i style="width:140px"></i><i style="width:80px;flex:none"></i></div></div>',
     SKR + SKR + '</div>', 1),
    # devices-error: the app's failure is a plain row (red Failure line, "Orbyn didn't answer.", Try again; .ac-loadfail), not a red-bordered card;
    # it passes no onRemove while failed, so no Device menu is drawn; and deviceLine adds nothing about sync unless the last sync finished
    ('devices-error',
     '<div class="ac-note" style="margin:0 0 8px;box-shadow:0 0 0 1px color-mix(in srgb,var(--red) 40%,transparent)"><span style="color:var(--red);display:inline-flex"><svg class="ic sm" aria-hidden="true"><use href="#i-alert"/></svg></span><div><b>Couldn’t load your devices.</b> Orbyn didn’t answer.<div style="margin-top:6px"><span class="ghost">Try again</span></div></div></div>',
     '<div role="alert" style="display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin:0 0 12px"><p class="ac-err" style="margin:0"><svg class="ic sm" aria-hidden="true"><use href="#i-alert"/></svg><span>Couldn’t load your devices.</span></p><small class="t3" style="font-size:12px">Orbyn didn’t answer.</small><span class="ghost">Try again</span></div>', 1),
    ('devices-error', MENU, '<span></span>', 4),
    ('devices-error', '4 months ago · Couldn’t sync</small>', '4 months ago</small>', 1),
    # devices-removed: the app's "was removed" message (.ac-done) has no icon
    ('devices-removed',
     '<div class="ac-note" style="margin:0 0 8px"><svg class="ic sm" aria-hidden="true"><use href="#i-check2"/></svg><div><b>Mac mini was removed.</b>',
     '<div class="ac-note" style="margin:0 0 8px"><div><b>Mac mini was removed.</b>', 1),
    # device-tools-permissions: the thread said Waiting for you (count 2, amber dots) with no request in it; every sibling drawer frame shows the running thread
    ('device-tools-permissions', '<span class="n amber">2</span>', '<span class="n amber">1</span>', 1),
    ('device-tools-permissions', 'Fix login redirect</span><span class="n"><span class="dot amber"></span></span>', 'Fix login redirect</span><span class="n"><i class="spin" aria-label="Working"></i></span>', 1),
    ('device-tools-permissions', '<span class="status"><span class="dot amber"></span>Waiting for you</span>', '<span class="status"><i class="spin" aria-label="Running"></i>Running</span>', 1),

    # ---- captions ----
    # picture draws the Planned web-bar controls; say so
    ('devices-list-windows', 'drawing them at the right end of the web bar is Planned.', 'drawing them at the right end of the web bar is Planned, and that is what the picture shows.', 1),
    # DevicesPage.tsx: failed read passes no onRemove, so no Device menu
    ('devices-error', 'with its buttons inactive.', 'with the Device menus gone, so nothing can be removed.', 1),
    # account.css has no narrow rule for .ac-dev: tags stay at the right of the row, the text column wraps
    ('devices-narrow', 'the platform and trust age wrap under the name and the tags sit on their own line.', 'the trust line wraps inside its column and the tags stay at the right of the row.', 1),
    # Planned frames: absolute words the code does not enforce, softened to design intent (lead ruling)
    ('device-tools-text', 'The device re-lays out at once so', 'The device is meant to re-lay out at once so', 1),
    ('device-tools-location', 'the person’s real location is never used.', 'the person’s real location is not meant to be used.', 1),
    ('device-tools-unavailable', 'and Orbyn’s own appearance is never touched.', 'and the drawer is not meant to touch Orbyn’s own appearance.', 1),
    # the app's chip only opens the Devices tab (AgentDevice.tsx AgentDeviceChip): no Revoke is built
    ('device-agent-permission-revoked', 'Turning Agent access off, or choosing Revoke on the chip, takes effect at once:', 'Turning Agent access off, or choosing Revoke on the chip (the app’s chip has no Revoke yet), is meant to take effect at once:', 1),
    ('device-agent-permission-lead', 'and the same chip and revoke as a person’s answer.', 'and the same chip as a person’s answer (Revoke is not in the app yet: the chip only opens the Devices tab).', 1),
    # lead ruling: what production draws today (AgentPermissionCard planned: three disabled buttons and a Planned pill)
    ('device-agent-permission', 'toolbar and Planned pills.</p>', 'toolbar and Planned pills.' + PROD + '</p>', 1),
    ('device-agent-permission-lead', 'toolbar and Planned pills.</p>', 'toolbar and Planned pills.' + PROD + '</p>', 1),
    ('device-agent-permission-granted', 'toolbar and Planned pills.</p>', 'toolbar and Planned pills.' + PROD + '</p>', 1),
    ('device-agent-permission-revoked', 'toolbar and Planned pills.</p>', 'toolbar and Planned pills.' + PROD + '</p>', 1),
    ('device-agent-off', 'toolbar and Planned pills.</p>', 'toolbar and Planned pills.' + PROD + '</p>', 1),
]

SPLIT = re.compile(r'(?=<section id=")')
ID = re.compile(r'<section id="([^"]+)"')


def stage(p):
    k = p.find('<div class="stage"')
    assert k >= 0
    depth = 0
    for m in re.finditer(r'<(/?)div\b', p[k:]):
        depth += -1 if m.group(1) else 1
        if depth == 0:
            return p[k:k + p[k:].index('>', m.start()) + 1]
    raise AssertionError('unbalanced stage')


src = open(PATH, encoding='utf-8').read()
parts = SPLIT.split(src)
ids = [ID.match(p).group(1) for p in parts[1:]]
assert len(ids) == len(set(ids)), 'duplicate section ids'
index = {i: n + 1 for n, i in enumerate(ids)}
for sid, old, new, count in EDITS:
    assert sid in index, 'no section ' + sid

# an edit is applied when its new text is there and no old text is left once the new texts are taken out (a new text may contain its old one)
def applied(sid, old, new):
    p = parts[index[sid]]
    return new in p and old not in p.replace(new, '')


if all(applied(*e[:3]) for e in EDITS):
    print('already applied: nothing to do')
    sys.exit(0)
assert not any(applied(*e[:3]) for e in EDITS), 'half applied'

out_parts = list(parts)
for sid, old, new, count in EDITS:
    p = out_parts[index[sid]]
    found = p.count(old)
    assert found == count, 'byeye batch 5: %d found, %d expected in %s: %s' % (found, count, sid, old[:80])
    out_parts[index[sid]] = p.replace(old, new)
out = ''.join(out_parts)

changed = sorted({sid for sid, o, n, c in EDITS})
new_parts = SPLIT.split(out)
assert len(new_parts) == len(parts)
assert [ID.match(p).group(1) for p in new_parts[1:]] == ids
assert new_parts[0] == parts[0]
toc = lambda s: re.findall(r'<nav class="toc".*?</nav>', s, re.S)
assert toc(out) == toc(src) and len(toc(src)) == 1
for n, (a, b) in enumerate(zip(parts, new_parts)):
    sid = ids[n - 1] if n else None
    if n and sid in changed:
        assert a != b
        if sid in PICTURE:
            assert stage(a) != stage(b), 'stage did not change in ' + sid
        else:
            assert stage(a) == stage(b), 'stage changed in a caption-only section ' + sid
    else:
        assert a == b, 'bytes changed outside the edited sections at part %d' % n
assert PICTURE <= set(changed)
assert out.count('<section id="') == src.count('<section id="') == len(ids)

if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
    print('wrote', OUT, '(%d edits in %d sections)' % (len(EDITS), len(changed)))
else:
    open(PATH, 'w', encoding='utf-8').write(out)
    print('ok: %d edits in %d sections' % (len(EDITS), len(changed)))
