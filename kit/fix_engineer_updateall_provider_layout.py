#!/usr/bin/env python3
"""Engineer page: the Update all frames that draw the Providers list draw it in the current ProviderTable layout (audit/pass-130-updateall-provider-layout.md).

App read only (`git show origin/main:<path>`, clone HEAD never moved), origin/main f7bb43533: web/src/features/settings/providers/{ProviderTable.tsx,ClaudePathRows.tsx,Providers.tsx,UpdateAll.tsx}.
What the code does: Providers.tsx draws a `section-bar` with the Update all button first (only when two or more engines want an update, disabled offline), then the offline banner, the info banner, the
ProviderTable (header row, In use group, the one Claude engine as two rows, Claude (SDK) with the host chip and Claude (CLI) with Not selected and the "Choose in Claude path" link; both rows read the one
engine's version and status, so both show the same Update pill). The confirm dialog counts engines (`updatable.length`), not rows. Update all itself opens UpdateAllView, a separate page (title "Updating engines")
whose list has one row per engine (UpdateAll.tsx Row): that page is not the Providers table, so updateall-running and updateall-partial are left as they are.

Changed (4 sections, picture + caption): updateall-confirm, updateall-offline, updateall-none, updateall-narrow.
Left as they are: updateall-running, updateall-partial (the Updating engines page, one row per engine as the code draws it).
The rows come from the frame provider-list-narrow's own markup (header without Version, group headings, rows, Ready check pill, Update pill, switch), with each frame's own states. Idempotent. `--out PATH` writes to PATH."""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None
src = open(PATH, encoding='utf-8').read()
out = src


def sec(text, sid):
    ms = list(re.finditer(r'<section id="%s">.*?</section>' % re.escape(sid), text, re.S))
    assert len(ms) == 1, (sid, len(ms))
    return ms[0]


def set_section(sid, new):
    global out
    m = sec(out, sid)
    out = out[:m.start()] + new + out[m.end():]


def div_end(t, start):
    """Index just after the </div> that closes the <div at `start`."""
    depth = 0
    for m in re.finditer(r'<div[\s>]|</div>', t[start:]):
        depth += 1 if m.group(0).startswith('<div') else -1
        if depth == 0:
            return start + m.end()
    raise AssertionError('unbalanced')


ALL_IDS = re.findall(r'<section id="([^"]+)">', src)
TOC_BEFORE = re.findall(r'<a href="#([^"]+)"', src)
n_before = len(ALL_IDS)
# id: (narrow window, old height, new height)
FRAMES = {
    'updateall-confirm': (False, 784, int(os.environ.get('H_CONFIRM', '820'))),
    'updateall-offline': (False, 784, int(os.environ.get('H_OFFLINE', '784'))),
    'updateall-none': (False, 784, int(os.environ.get('H_NONE', '784'))),
    'updateall-narrow': (True, 840, int(os.environ.get('H_NARROW', '990'))),
}
CHANGED = list(FRAMES)
UNTOUCHED = ['updateall-running', 'updateall-partial']

if 'Claude (SDK)' in sec(src, 'updateall-confirm').group(0):
    print('already applied: nothing to do')
    sys.exit(0)

# ---- the template: provider-list-narrow's pad (Update all bar, info banner, table without the Version column)
T = sec(src, 'provider-list-narrow').group(0)
a = T.index('<div class="pad" style="gap:0px;padding:6px 16px 32px">')
TPL_PAD = T[a:div_end(T, a)]
bar_end = TPL_PAD.index('<div class="banner info"')
BAR = TPL_PAD[TPL_PAD.index('<div style="display:flex;justify-content:flex-end'):bar_end]
assert BAR.count('Update all') == 1
INFO = TPL_PAD[bar_end:TPL_PAD.index('<div class="tbl">')]
assert INFO.startswith('<div class="banner info"') and INFO.endswith('</div></div>')
TBL = TPL_PAD[TPL_PAD.index('<div class="tbl">'):-len('</div>')]  # without the pad's closing div
assert TBL.endswith('</div></div>') and 'Version' not in TBL
head_end = TBL.index('<div><div class="grp" style="padding:18px 0 4px">In use</div>')
HEAD = TBL[:head_end]
g1 = head_end
g2 = TBL.index('<div><div class="grp" style="padding:18px 0 4px">Found on this computer</div>')
INUSE = TBL[g1:g2]
FOUND = TBL[g2:-len('</div>')]  # the group, without the table's closing div
def rows_of(group):
    return ['<div class="tr"' + r for r in group.split('<div class="tr"')[1:]]
in_rows = rows_of(INUSE)
assert in_rows[-1].endswith('</div></div>')
in_rows[-1] = in_rows[-1][:-len('</div>')]  # the group's closing div is added again by table()
names = [re.search(r'<b[^>]*>([^<]*)</b>', r).group(1) for r in in_rows]
assert names == ['Claude (SDK)', 'Claude (CLI)', 'Codex', 'OpenCode', 'Goose'], names
UPD = re.compile(r'<span class="st " style="font-weight:400">Update [0-9.]+</span>')
assert sum(len(UPD.findall(r)) for r in in_rows) == 3
READY = '<span class="st " style="font-weight:400"><svg class="ic sm" viewBox="0 0 24 24" aria-hidden="true" style="color:inherit"><path d="M20 6 9 17l-5-5"/></svg>Ready</span>'
UPDATE = lambda v: '<span class="st " style="font-weight:400">Update %s</span>' % v
sdk, cli, codex = in_rows[:3]
assert 'Running' in sdk and 'Not selected' in cli and 'Choose in Claude path' in cli and 'Signed in' in codex


def table(rows_in_use, found=None):
    body = '<div><div class="grp" style="padding:18px 0 4px">In use</div>' + ''.join(rows_in_use) + '</div>'
    if found:
        body += found
    return HEAD + body + '</div>'


def ready(r):
    r2 = UPD.sub(READY, r)
    assert r2 != r
    return r2


# fx: the list's Ready becomes the update pill the old frame drew
f_rows = rows_of(FOUND)
assert [re.search(r'<b[^>]*>([^<]*)</b>', r).group(1) for r in f_rows] == ['Cursor', 'fx']
fx = f_rows[1].replace(READY, UPDATE('0.9.2'), 1)
assert fx != f_rows[1] and 'Unmanaged' in fx
FOUND_FX = FOUND.replace(f_rows[1], fx)
assert FOUND_FX != FOUND

OFFLINE_BAR = BAR.replace('<span class="ghost sm">Update all</span>', '<span class="ghost sm" style="opacity:.4">Update all</span>')
assert OFFLINE_BAR != BAR

# ---- each frame's pad, taken from the old pad's own banner
def old_pad(st):
    i = st.index('<div class="pad" style="gap:0px">')
    return i, div_end(st, i)


def banner_of(st, cls):
    i = st.index('<div class="banner %s"' % cls)
    return st[i:div_end(st, i)]


PADS = {}
for sid in CHANGED:
    st = sec(src, sid).group(0)
    st = st[st.index('<div class="stage">'):]
    PADS[sid] = st

OFFLINE_BANNER = banner_of(PADS['updateall-offline'], '')
NONE_BANNER = banner_of(PADS['updateall-none'], '')
assert OFFLINE_BANNER.startswith('<div class="banner " style="margin:6px 0">') and 'You’re offline' in OFFLINE_BANNER and 'Every engine is up to date' in NONE_BANNER

NEW_PAD = {
    'updateall-confirm': '<div class="pad" style="gap:0px">' + BAR + INFO + table(in_rows, FOUND_FX) + '</div>',
    'updateall-offline': '<div class="pad" style="gap:0px">' + OFFLINE_BAR + OFFLINE_BANNER + table([sdk, cli, codex]) + '</div>',
    'updateall-none': '<div class="pad" style="gap:0px">' + NONE_BANNER + table([ready(sdk), ready(cli), ready(codex)]) + '</div>',
    'updateall-narrow': '<div class="pad" style="gap:0px;padding:6px 16px 32px">' + BAR + INFO + table(in_rows, FOUND_FX) + '</div>',
}
# the none frame's engines are current: Ready on every row, the Codex line says Signed in as everywhere
assert NEW_PAD['updateall-none'].count('Ready</span>') == 3 and 'Update ' not in NEW_PAD['updateall-none']
assert NEW_PAD['updateall-offline'].count('Update 2.1.319') == 2 and NEW_PAD['updateall-offline'].count('Update 0.167.0') == 1

SHA = 'f7bb43533'
TWO_ROWS = ('Claude (SDK) with the engine host’s chip beside its Update pill (Running here, the sample’s host state; the Engine host group is not drawn in this frame) and Claude (CLI) with Not selected and the “Choose in Claude path” link, '
            'because the SDK is the default path; both rows read the one engine’s version and status, so both show the same %s')
CAPS = {
    'updateall-confirm': (
        ' The rows behind read as the Providers list does (Goose “via ACP” and Ready, Cursor Ready and Not verified, fx with its newer version and Unmanaged).',
        ' The rows behind are the Providers table as the app draws it (ProviderTable.tsx, ClaudePathRows.tsx, Providers.tsx; orbyn-engineering origin/main ' + SHA + '): Update all in the bar above the banner, the header row, the In use group with the one Claude engine as two rows, '
        + TWO_ROWS % 'Update 2.1.319' + '; then Codex, OpenCode and Goose (via ACP, Ready); under Found on this computer, Cursor (Ready, Not verified) and fx (its newer version, Unmanaged, Not verified). '
        'The dialog counts engines, not rows, and names the engine as the service does: Claude Code once, so it says 2 engines although three rows show an Update pill. '
        'The table is 619 px wide here (the sidebar is open), under the 800 px where Version has its own column, so Version is hidden and the versions are in the dialog.'),
    'updateall-offline': (
        ' Offline, Update all is disabled and says why. The versions shown are from the last check and say when it was.',
        ' Offline, Update all is disabled (the bar above the banner), and the banner says why and when the last check was. The rows are from that check: the app still draws their Update pills (ProviderTable.tsx; Providers.tsx; orbyn-engineering origin/main ' + SHA + '). '
        'The table is the current Providers table: the header row, the In use group, and the one Claude engine as two rows, ' + TWO_ROWS % 'Update 2.1.319' + '; then Codex. '
        'The table is 619 px wide here (the sidebar is open), under the 800 px where Version has its own column, so Version is hidden and the version is not drawn. The info banner and the rows below Codex are left out of the frame.'),
    'updateall-none': (
        ' When every engine is current the row says so.',
        ' When every engine is current each row says Ready. The frame draws the current Providers table (ProviderTable.tsx, ClaudePathRows.tsx; orbyn-engineering origin/main ' + SHA + '): the header row, the In use group, and the one Claude engine as two rows, '
        + TWO_ROWS % 'Ready' + '; then Codex. The banner “Every engine is up to date” with its Planned chip is a proposal: the app does not draw it today. '
        'The table is 619 px wide here (the sidebar is open), under the 800 px where Version has its own column, so Version is hidden and the version is not drawn. The info banner and the rows below Codex are left out of the frame.'),
    'updateall-narrow': (
        ' The rows behind and the dialog list are those of updateall-confirm.',
        ' The rows behind and the dialog list are those of updateall-confirm. The table is 527 px wide in this frame (528 in the app) with the 16 px side padding of provider-list-narrow, under the 800 px where Version has its own column, so Version is hidden; each note wraps under its name and nothing is cut.'),
}

for sid, (narrow, old_h, new_h) in FRAMES.items():
    t = sec(out, sid).group(0)
    k = t.index('<div class="stage">')
    cap, st = t[:k], t[k:]
    if narrow:
        i = st.index('<div class="pad" style="gap:0px">')
    else:
        i = st.index('<div class="pad" style="gap:0px">')
    j = div_end(st, i)
    st2 = st[:i] + NEW_PAD[sid] + st[j:]
    assert st2.count('height:%dpx' % old_h) == 1, (sid, st2.count('height:%dpx' % old_h))
    st2 = st2.replace('height:%dpx' % old_h, 'height:%dpx' % new_h)
    old_cap, new_cap = CAPS[sid]
    if sid in ('updateall-offline', 'updateall-none'):
        old_cap, new_cap = old_cap[1:], new_cap[1:]  # these sentences open the paragraph
    assert cap.count(old_cap) == 1, (sid, 'caption sentence')
    cap2 = cap.replace(old_cap, new_cap)
    set_section(sid, cap2 + st2)

# ================================================================ asserts
assert re.findall(r'<section id="([^"]+)">', out) == ALL_IDS and len(ALL_IDS) == n_before
assert re.findall(r'<a href="#([^"]+)"', out) == TOC_BEFORE
assert ('Sample data, not a real workspace. %d screens' % n_before) in out
for sid in CHANGED:
    s = sec(out, sid).group(0)
    o = sec(src, sid).group(0)
    assert s.split('</h2>')[0] == o.split('</h2>')[0], 'h2 / label changed ' + sid
    stg = s[s.index('<div class="stage">'):]
    assert s.count('<div') - s.count('</div>') == o.count('<div') - o.count('</div>'), sid
    assert s.count('<span') - s.count('</span>') == o.count('<span') - o.count('</span>'), sid
    assert stg.count('Claude (SDK)') == 1 and stg.count('Claude (CLI)') == 1 and stg.count('Not selected') == 1, sid
    assert '>Claude Code</b>' not in stg.split('<div class="scrim">')[0], sid  # the dialog (after the scrim) names the engine as the service does
    assert '>Open<' not in stg, sid
    assert (stg.count('<div class="scrim">') == 1) == (sid in ('updateall-confirm', 'updateall-narrow')), sid
    # the dialog is byte-identical
    if '<div class="scrim">' in o:
        assert o[o.index('<div class="scrim">'):] == s[s.index('<div class="scrim">'):], sid
check = out
for sid in CHANGED:
    check = check[:sec(check, sid).start()] + sec(src, sid).group(0) + check[sec(check, sid).end():]
assert check == src, 'bytes outside the changed sections changed'
for sid in UNTOUCHED:
    assert sec(src, sid).group(0) == sec(out, sid).group(0), sid
if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
    print('wrote %s: %d sections changed' % (OUT, len(CHANGED)))
else:
    open(PATH, 'w', encoding='utf-8').write(out)
    print('applied: %d sections changed' % len(CHANGED))
