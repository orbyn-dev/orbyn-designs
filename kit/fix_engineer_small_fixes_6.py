#!/usr/bin/env python3
"""Engineer page: small fixes 6 (pass 106, 2026-11-22). audit/pass-106-small-fixes-6.md has before/after per id and the width computation.

(1) "Your password never leaves this device." -> the app's "Your password stays on this computer." (SignUpCard.tsx, orbyn-engineering #1225): the Engineer page draws
    that sentence in no frame (0 hits), so there is no edit here; the held pages account-designs.html and planner-designs.html are not touched (the audit note lists their ids).
(2) `account` (PICTURE): the hint under Use a passkey reads the app's sentence "Engineering works without an account." (SignedOutPage.tsx:12, tested in account.test.tsx).
(3) The nine wide provider frames (caption only): the six-column table with Version is not shown by the app at any window width. Computed and measured from the app's CSS:
    Version is hidden at 900 px or less of table width (settingsDesign.css, #1222); the table is the settings body (max-width 920 px, pages.css) less 28 px padding on each side,
    so at most 864 px at 1240, 1600 and 2400 px alike (headless Chrome, the app's tokens/base/pages/settingsDesign CSS: table 864 px, Version display:none).
(4) engine-acp-list-failed-narrow: Beta (label, caption lead, TOC suffix); only the Engine host group is Planned, as in the wide twin.

Idempotent: does nothing once applied. Bytes outside the changed sections are asserted identical (the one TOC line of (4) excepted), section ids, TOC and count stable.
Stage of every caption-only section is asserted byte-identical. `--out PATH` writes to PATH and leaves the artifact alone.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None

PICTURE = {'account'}

OLD_WIDE = ('The app keeps all six columns only while the table is wider than 900 px, which takes a window of about 1210 px or more with the sidebar closed: at 1160 px the table is about 850 px '
            '(measured with the app’s CSS), so at exactly this width the app already hides the Version column, as it does at 560 px and with the sidebar open '
            '(orbyn-engineering #1222, settingsDesign.css; provider-list-narrow draws that arrangement). This frame shows the six-column table of a window about 50 px wider than drawn.')
NEW_WIDE = ('The six columns, Version included, are the wide arrangement of the table: the app hides Version when the table is 900 px wide or less (orbyn-engineering #1222, settingsDesign.css). '
            'The table is the settings body less 28 px of padding on each side, and the settings body is capped at 920 px (pages.css), so the table is never wider than 864 px, '
            'at a window of 1240 px, 1600 px or 2400 px alike (computed from the CSS and measured with it in headless Chrome). As built, the app shows Version at no window width: '
            'this frame draws the six columns the app does not show today, and provider-list-narrow draws the table as the app draws it.')
WIDE = ['provider-list', 'provider-list-more', 'provider-extras', 'engine-acp-list-ready', 'engine-acp-list-only-ready', 'engine-acp-list-signed-out',
        'engine-acp-list-not-installed', 'engine-acp-list-failed', 'acp-status-list-mixed']

NARROW = 'engine-acp-list-failed-narrow'
OLD_LEAD = ('Planned, for the Engine host group only: its ACP-family rows are Planned (the host runs no ACP family yet; see enginehost-list), '
            'and the Providers table above it is built and drawn as the app draws it below 900 px.')
NEW_LEAD = ('Beta. The Providers table is built and drawn as the app draws it below 900 px. The Engine host group below it is Planned (its ACP-family rows are not run by the host yet; '
            'see enginehost-list): its chip says so, and the rest of the frame is built.')
OLD_DUP = ' The Engine host group under the rows is Planned, as its chip says (the host runs no ACP family yet; see enginehost-list).'

EDITS = [('account', 'Optional. Engineering is meant to work without an account.', 'Optional. Engineering works without an account.', 1)]
EDITS += [(sid, OLD_WIDE, NEW_WIDE, 1) for sid in WIDE]
EDITS += [(NARROW, OLD_LEAD, NEW_LEAD, 1),
          (NARROW, OLD_DUP, '', 1),
          (NARROW, 'narrow window<span class="sbb-label">Planned</span></h2>', 'narrow window<span class="sbb-label">Beta</span></h2>', 1)]
TOC_OLD = '<a href="#engine-acp-list-failed-narrow">Settings · Providers: the six ACP engines and Codex, failed to start, in a narrow window (Planned)</a>'
TOC_NEW = TOC_OLD.replace(' (Planned)', '')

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

applied = all(parts[index[sid]].count(new) >= 1 and old not in parts[index[sid]] for sid, old, new, c in EDITS if new) and TOC_NEW in src and TOC_OLD not in src
if applied:
    print('already applied: nothing to do')
    sys.exit(0)

out_parts = list(parts)
for sid, old, new, count in EDITS:
    p = out_parts[index[sid]]
    found = p.count(old)
    assert found == count, 'small fixes 6: %d found, %d expected in %s: %s' % (found, count, sid, old[:80])
    out_parts[index[sid]] = p.replace(old, new)
out = ''.join(out_parts)
assert src.count(TOC_OLD) == 1
out_toc_swapped = out.replace(TOC_OLD, TOC_NEW)
assert out_toc_swapped != out
out = out_toc_swapped

changed = sorted({sid for sid, o, n, c in EDITS})
new_parts = SPLIT.split(out)
assert len(new_parts) == len(parts)
assert [ID.match(p).group(1) for p in new_parts[1:]] == ids
toc = lambda s: re.findall(r'<nav class="toc".*?</nav>', s, re.S)
assert len(toc(src)) == 1 and toc(out)[0] == toc(src)[0].replace(TOC_OLD, TOC_NEW)
assert new_parts[0] == parts[0].replace(TOC_OLD, TOC_NEW)
for n, (a, b) in enumerate(zip(parts, new_parts)):
    sid = ids[n - 1] if n else None
    if n and sid in changed:
        assert a != b
        if sid in PICTURE:
            assert stage(a) != stage(b)
        else:
            assert stage(a) == stage(b), 'stage changed in a caption-only section ' + sid
    elif n:
        assert a == b, 'bytes changed outside the edited sections at part %d' % n
assert out.count('<section id="') == src.count('<section id="') == len(ids)
assert out.count('about 50 px wider') == 0 and out.count('1210 px') == 0

if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
    print('wrote', OUT, '(%d edits in %d sections)' % (len(EDITS), len(changed)))
else:
    open(PATH, 'w', encoding='utf-8').write(out)
    print('ok: %d edits in %d sections' % (len(EDITS), len(changed)))
