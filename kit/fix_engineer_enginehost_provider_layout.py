#!/usr/bin/env python3
"""Engineer page: the engine host frames draw their "In use" engine rows in the current Providers table (audit/pass-129-enginehost-provider-layout.md).

App read only (`git show origin/main:<path>`, clone HEAD never moved), origin/main 95a10671c: web/src/features/settings/providers/{ProviderTable.tsx,ClaudePathRows.tsx},
web/src/features/settings/settingsDesign.css, web/src/features/settings/engineHost/{HostGroup.tsx,NeedsAttention.tsx,engineHost.css}.
The code draws the In use engines in ProviderTable: a header row (Provider, Version from 800 px of table width, Status, In use), the group heading, and for the one Claude engine two rows,
Claude (SDK) with the engine host's chip and Claude (CLI) with "Not selected" and the "Choose in Claude path" link when the SDK is the chosen path (the default). The Engine host,
API key storage and Needs attention groups are their own tables (`.set-tbl.eh-table`, four columns, their own buttons) and are not touched.

Changed (6 sections, picture + caption): enginehost-list, enginehost-list-narrow, enginehost-keychain-list, enginehost-keychain-list-narrow, enginehost-keychain-nokey, enginehost-unknown-list.
The rows are made from the frame provider-list / provider-list-narrow's own rows (grid, mark, pill markup), with Ready in place of Update. Frame heights grow to fit (HEIGHTS below).
Left as they are: enginehost-gaps-list(+narrow) (the Needs attention group, drawn by NeedsAttention.tsx with its own table and its Open button), enginehost-unknown-narrow (host group only),
the other enginehost-* frames. Idempotent. `--out PATH` writes to PATH and leaves the artifact alone."""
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


ALL_IDS = re.findall(r'<section id="([^"]+)">', src)
TOC_BEFORE = re.findall(r'<a href="#([^"]+)"', src)
n_before = len(ALL_IDS)
# id: (narrow, old height, new height, host chip drawn from the frame's own host row)
FRAMES = {
    'enginehost-list': (False, 860, int(os.environ.get('H_LIST', '1015')), 'host row Running in the same frame'),
    'enginehost-list-narrow': (True, 1040, int(os.environ.get('H_LIST_N', '1230')), 'host row Running in the same frame'),
    'enginehost-keychain-list': (False, 784, int(os.environ.get('H_KC', '945')), 'no host group in this frame'),
    'enginehost-keychain-list-narrow': (True, 840, int(os.environ.get('H_KC_N', '1030')), 'no host group in this frame'),
    'enginehost-keychain-nokey': (False, 1000, int(os.environ.get('H_NK', '1155')), 'no host group in this frame'),
    'enginehost-unknown-list': (False, 900, int(os.environ.get('H_UK', '1055')), 'host row Running in the same frame'),
}
CHANGED = list(FRAMES)
UNTOUCHED = ['enginehost-gaps-list', 'enginehost-gaps-list-narrow', 'enginehost-unknown-narrow', 'enginehost-keychain-nokey-narrow', 'enginehost-gaps-cards']

if 'Claude (SDK)' in sec(src, 'enginehost-list').group(0):
    print('already applied: nothing to do')
    sys.exit(0)

# ---- row templates from the frame provider-list (wide) and provider-list-narrow, with Ready in place of Update
READY = '<span class="st " style="font-weight:400"><svg class="ic sm" viewBox="0 0 24 24" aria-hidden="true" style="color:inherit"><path d="M20 6 9 17l-5-5"/></svg>Ready</span>'
UPD = re.compile(r'<span class="st " style="font-weight:400">Update [0-9.]+</span>')


def template(sid):
    t = sec(src, sid).group(0)
    a = t.index('<div class="tbl">')
    b = t.index('<div><div class="grp" style="padding:18px 0 4px">In use</div>', a)
    head = t[a:b]
    c = b + len('<div><div class="grp" style="padding:18px 0 4px">In use</div>')
    e = t.index('</div><div><div class="grp" style="padding:18px 0 4px">Found on this computer</div>', c)
    body = t[c:e]
    rows = ['<div class="tr"' + r for r in body.split('<div class="tr"')[1:]]
    assert len(rows) == 5, (sid, len(rows))
    names = [re.search(r'<b[^>]*>([^<]*)</b>', r).group(1) for r in rows]
    assert names == ['Claude (SDK)', 'Claude (CLI)', 'Codex', 'OpenCode', 'Goose'], names
    sdk, cli, codex = rows[:3]
    assert UPD.search(sdk) and UPD.search(cli) and UPD.search(codex)
    sdk, cli, codex = [UPD.sub(READY, r) for r in (sdk, cli, codex)]
    assert '2.1.318' in sdk and '2.1.318' in cli and '0.166.0' in codex or 'Signed in' in codex
    assert 'Running' in sdk and 'Not selected' in cli and 'Choose in Claude path' in cli and 'class="tgl on"' in sdk and 'class="tgl on"' in codex
    return head, '<div><div class="grp" style="padding:18px 0 4px">In use</div>' + sdk + cli + codex + '</div></div>', t


TPL = {False: template('provider-list'), True: template('provider-list-narrow')}
WIDTH = os.environ.get('TBL_W', '619')
NARROW_PAD = '<div class="pad" style="gap:0px;padding:6px 16px 32px">'
assert NARROW_PAD in TPL[True][2]
for narrow in (False, True):
    assert TPL[narrow][0].count('<span>Version</span>') == (0 if narrow else 1)  # wide template is only read to prove it differs

OLD_RE = re.compile(r'<div class="grp" style="padding:18px 0 4px">In use</div><div class="tbl">((?:(?!<div class="grp").)*?)</div></div>(?=<div class="grp")', re.S)

CAP_WIDE = ('Drawn in the Providers table as the app draws it (ProviderTable.tsx, ClaudePathRows.tsx, settingsDesign.css; orbyn-engineering origin/main 95a10671c): the header row, the In use group, and the one Claude engine as two rows, '
            'Claude (SDK) with the engine host’s chip beside Ready (%s) and Claude (CLI) with Not selected and the “Choose in Claude path” link, because the SDK is the default path; then Codex. '
            'Ready is the neutral check pill. The table is %s px wide in this frame (the sidebar is open), under the 800 px where Version has its own column, so Version is hidden and the version is not drawn. The rows between this table and the group below (Add provider, Check again, Agent history import, ACP registry) are left out of the frame.')
CAP_NARROW = ('Drawn in the Providers table as the app draws it (ProviderTable.tsx, ClaudePathRows.tsx, settingsDesign.css; orbyn-engineering origin/main 95a10671c): the header row, the In use group, and the one Claude engine as two rows, '
              'Claude (SDK) with the engine host’s chip beside Ready (%s) and Claude (CLI) with Not selected and the “Choose in Claude path” link, because the SDK is the default path; then Codex. '
              'Ready is the neutral check pill. The table is 527 px wide in this frame (528 in the app), under the 800 px where Version has its own column, so Version is hidden and the version is not drawn; each note wraps under its name and nothing is cut. The rows between this table and the group below (Add provider, Check again, Agent history import, ACP registry) are left out of the frame.')
HOSTWORD = {'host row Running in the same frame': 'Running, the same state as the Claude Code row in the Engine host group below',
            'no host group in this frame': 'Running here, the sample’s host state; the Engine host group is not drawn in this frame'}

for sid, (narrow, old_h, new_h, chipnote) in FRAMES.items():
    t = sec(out, sid).group(0)
    k = t.index('<div class="stage">')
    cap, st = t[:k], t[k:]
    ms = OLD_RE.findall(st)
    assert len(ms) == 1, sid
    old = ms[0]
    rows = re.findall(r'<b style="font-weight:400;color:var\(--t1\)">([^<]*)</b><br><small class="t3" style="font-size:12px">([^<]*)</small>', old)
    assert rows == [('Claude Code', '2.1.318'), ('Codex', '0.166.0')], (sid, rows)
    assert old.count('>Open<') == 2 and old.count('Ready</span>') == 2
    head, body, _ = TPL[True]  # every one of these frames has a table under 800 px (sidebar open: about 620 px; the narrow frames 528 px), so Version is hidden
    st2, n = OLD_RE.subn(lambda m: head + body, st)
    assert n == 1
    assert st2.count('height:%dpx' % old_h) == 1, (sid, st2.count('height:%dpx' % old_h))
    st2 = st2.replace('height:%dpx' % old_h, 'height:%dpx' % new_h)
    if narrow:
        a = st2.count('<div class="pad" style="gap:0px">')
        assert a == 1, (sid, a)
        st2 = st2.replace('<div class="pad" style="gap:0px">', NARROW_PAD)
    assert '>Claude Code</b>' not in st2.split('Engine host')[0].split('API key storage')[0], sid
    assert st2.count('Claude (SDK)') == 1 and st2.count('Claude (CLI)') == 1
    text = (CAP_NARROW % HOSTWORD[chipnote]) if narrow else (CAP_WIDE % (HOSTWORD[chipnote], WIDTH))
    j = cap.rindex('</p>')
    cap2 = cap[:j] + ' ' + text + cap[j:]
    set_section(sid, cap2 + st2)

# ================================================================ asserts
assert re.findall(r'<section id="([^"]+)">', out) == ALL_IDS and len(ALL_IDS) == n_before
assert re.findall(r'<a href="#([^"]+)"', out) == TOC_BEFORE
assert ('Sample data, not a real workspace. %d screens' % n_before) in out
for sid in CHANGED:
    s = sec(out, sid).group(0)
    o = sec(src, sid).group(0)
    assert s.count('<div') - s.count('</div>') == o.count('<div') - o.count('</div>') and s.count('<span') - s.count('</span>') == o.count('<span') - o.count('</span>'), sid
    assert sec(src, sid).group(0).split('</h2>')[0] == s.split('</h2>')[0], 'h2 / label changed ' + sid
    stg = s[s.index('<div class="stage">'):]
    assert stg.count('class="tgl on"') == 2 and stg.count('Not selected') == 1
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
