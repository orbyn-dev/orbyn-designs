#!/usr/bin/env python3
"""Engineer page: the Providers list frames draw the Claude engine as the app draws it since #1234, two rows (audit/pass-110-provider-claude-two-rows.md).

App read only (`git show origin/main:<path>`, clone HEAD never moved), origin/main 896453eff: web/src/features/settings/providers/{ClaudePathRows.tsx,ProviderTable.tsx}
(unchanged since #1234, 848808ae8). `claudePathRows` returns two rows for the engine whose id is "claude" and is not an instance; every other engine, and every instance
("Claude Code · Name"), keeps one row. Each Claude row's note replaces the line under the name (no account line); both rows read the engine's own version and Status; the SDK
row adds the engine host's chip; both In use switches read the one engine's switch (`!off.includes(engine.id)`).

Frames that draw the engine "Claude" row in a provider table: provider-list and provider-list-narrow only (checked over every section's stage). provider-list-more, provider-extras,
engine-acp-list-*, acp-status-list-* draw no Claude row at all (they draw Codex, the ACP engines and the groups below In use), so there is nothing to redraw in them; s-providers
draws two person-added instances ("Claude Code" with Personal / Work), which keep one row in the app. All of them are asserted byte-identical.

Changed (4 sections): provider-list, provider-list-narrow (the one "Claude Code" row becomes the two rows, made from the frame's own row: its grid, mark, Update 2.1.319 pill and switch are kept;
caption sentences about the two rows); claude-path-providers-list(-narrow): caption only, one Planned sentence about the In use switch (stage asserted identical).
Idempotent: does nothing once applied. `--out PATH` writes to PATH and leaves the artifact alone."""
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


def stage_of(s):
    k = s.find('<div class="stage">')
    return s[k:] if k >= 0 else ''


def set_section(sid, new):
    global out
    m = sec(out, sid)
    out = out[:m.start()] + new + out[m.end():]


def edit_cap(sid, old, new):
    m = sec(out, sid)
    s = m.group(0)
    k = s.index('<div class="stage">')
    assert s[:k].count(old) == 1, (sid, old[:80], s[:k].count(old))
    set_section(sid, s[:k].replace(old, new) + s[k:])


ALL_IDS = re.findall(r'<section id="([^"]+)">', src)
n_before = len(ALL_IDS)
TOC_BEFORE = re.findall(r'<a href="#([^"]+)"', src)
LISTS = ['provider-list', 'provider-list-narrow']
CP = ['claude-path-providers-list', 'claude-path-providers-list-narrow']
CHANGED = LISTS + CP

if 'Claude (SDK)' in stage_of(sec(src, 'provider-list').group(0)):
    print('already applied: nothing to do')
    sys.exit(0)

# every frame whose stage draws the engine row named "Claude Code" in the current provider table grid: exactly the two lists. Older layouts (Open button, grid 28px 1fr auto auto: enginehost-*,
# updateall-*, connect-agent*) and the instance tables (s-providers, s-x-*: grid with a 130px Status, Edit button) are other components or layouts and are left as they are (audit note, Open)
GRID = r'(?:28px minmax\(0,1fr\) 90px minmax\(130px,auto\) 60px 72px|28px minmax\(120px,1fr\) minmax\(130px,auto\) 60px 72px)'
ROW_RE = re.compile(r'<div class="tr" style="grid-template-columns:' + GRID + r'">(?:(?!</div>).)*?>Claude Code</b>.*?</div>')
holders = [i for i in ALL_IDS if ROW_RE.search(stage_of(sec(src, i).group(0)))]
assert holders == ['provider-list', 'provider-list-narrow'], holders
SPROV = sec(src, 's-providers').group(0)
assert SPROV.count('>Claude Code</b>') == 2 and 'Personal · sam@example.com' in SPROV and 'Work · sam@acme.com' in SPROV  # instances: one row each

NOTE_SDK = 'Runs through Orbyn’s engine host with the Claude Agent SDK, using your own Claude Code. Default.'
NOTE_CLI = 'Runs your Claude Code directly, without the engine host.'
CHIP_RUNNING = '<span class="st ok" style="font-weight:400"><i class="sd"></i>Running</span>'
NOTE_RE = re.compile(r'<small class="t3" style="font-size:12px">[^<]*</small>')
STATUS_END = '</span><span></span><span><span class="tgl on"></span></span></div>'
UPDATE_PILL = '<span class="st " style="font-weight:400">Update 2.1.319</span>'


def two_rows(row):
    assert row.count('>Claude Code</b>') == 1 and row.count(UPDATE_PILL) == 1 and row.endswith(UPDATE_PILL + STATUS_END), row
    assert row.count('class="tgl on"') == 1

    def one(name, note, chip):
        r = row.replace('>Claude Code</b>', '>%s</b>' % name)
        r, n = NOTE_RE.subn(lambda mm: '<small class="t3" style="font-size:12px">%s</small>' % note, r)
        assert n == 1
        assert r.endswith(UPDATE_PILL + STATUS_END)
        return r[:-len(STATUS_END)] + chip + STATUS_END
    return one('Claude (SDK)', NOTE_SDK, CHIP_RUNNING) + one('Claude (CLI)', NOTE_CLI, '')


NARROW_HEIGHT = int(os.environ.get('NARROW_H', '920'))
for sid in LISTS:
    s = sec(out, sid).group(0)
    k = s.index('<div class="stage">')
    st = s[k:]
    assert len(ROW_RE.findall(st)) == 1, sid
    st2 = ROW_RE.sub(lambda mm: two_rows(mm.group(0)), st)
    assert st2.count('Claude (SDK)') == 1 and st2.count('Claude (CLI)') == 1 and '>Claude Code</b>' not in st2
    assert st2.count('class="tgl on"') == st.count('class="tgl on"') + 1
    if sid == 'provider-list-narrow':
        assert st2.count('height:840px') == 1
        st2 = st2.replace('height:840px', 'height:%dpx' % NARROW_HEIGHT)
    set_section(sid, s[:k] + st2)

SDK_ROW = ('Both are the one engine, so each reads its own version and Status (Update 2.1.319 here, Ready, Signed out, Start failed and Can’t start read the same on both) and each opens the one Claude Code page; the SDK row adds the engine host’s own chip beside the status (Running here) and the CLI row has none; the two In use switches are the one engine’s switch, so both are on or both off. ')
TWO = ('Claude has two rows, Claude (SDK) and Claude (CLI) (orbyn-engineering #1234; ClaudePathRows.tsx, ProviderTable.tsx on origin/main 896453eff, unchanged since #1234). Each row’s line is its own path note, '
       '“' + NOTE_SDK + '” and “' + NOTE_CLI + '”, which replaces the usual line under the name, so neither carries the account line. ' + SDK_ROW +
       'A provider instance (“Claude Code · Name”) and every other engine keep one row. claude-path-providers-list draws the same two rows with the host Running and every state of the setting. ')

edit_cap('provider-list', 'One list for the engines Orbyn runs, one row per engine. ',
         'One list for the engines Orbyn runs, one row per engine except Claude, which has two (Claude (SDK) and Claude (CLI), below). ')
edit_cap('provider-list', ' provider-list-narrow draws the table below 800 px.</p>', ' ' + TWO + 'provider-list-narrow draws the table below 800 px.</p>')
edit_cap('provider-list-narrow', ' The frame is drawn with the sidebar closed.</p>',
         ' ' + TWO + 'In 560 px each note wraps under its name in its column and the SDK row’s second pill wraps beside Update; nothing is cut. The frame is drawn with the sidebar closed.</p>')

PLANNED = ('Planned, not drawn: today both Claude rows write the one In use switch; Eng 1 is changing this so that only the chosen path’s row has the switch (the other row shows “Not selected” '
           'and a “Choose in Claude path” link). ')
for sid in CP:
    edit_cap(sid, 'Both In use switches are the one engine’s switch, so they turn on and off together. ',
             'Both In use switches are the one engine’s switch, so they turn on and off together. ' + PLANNED)

# ================================================================ asserts
assert len(re.findall(r'<section id=', out)) == n_before
assert re.findall(r'<section id="([^"]+)">', out) == ALL_IDS
assert re.findall(r'<a href="#([^"]+)"', out) == TOC_BEFORE
assert ('Sample data, not a real workspace. %d screens' % n_before) in out
for sid in CHANGED:
    s = sec(out, sid).group(0)
    assert s.count('<div') == s.count('</div>') and s.count('<span') == s.count('</span>'), sid
check = out
for sid in CHANGED:
    m = sec(check, sid)
    check = check[:m.start()] + sec(src, sid).group(0) + check[m.end():]
assert check == src, 'bytes outside the changed sections changed'
for sid in CP:
    assert stage_of(sec(src, sid).group(0)) == stage_of(sec(out, sid).group(0)), sid
    assert sec(src, sid).group(0).split('<div class="stage">')[0].count('sbb-label">Beta') == 1
for sid in LISTS:
    a, b = sec(src, sid).group(0), sec(out, sid).group(0)
    assert a.split('</h2>')[0] == b.split('</h2>')[0], 'h2 / label changed ' + sid
assert sec(src, 's-providers').group(0) == sec(out, 's-providers').group(0)
for sid in ['provider-list-more', 'provider-extras', 'engine-acp-list-ready', 'engine-acp-list-only-ready', 'engine-acp-list-signed-out', 'engine-acp-list-not-installed',
            'engine-acp-list-failed', 'engine-acp-list-ready-narrow', 'engine-acp-list-failed-narrow', 'acp-status-list-mixed', 'acp-status-list-not-installed-narrow',
            'acp-status-list-signed-out-narrow']:
    assert sec(src, sid).group(0) == sec(out, sid).group(0) and '>Claude Code</b>' not in sec(out, sid).group(0), sid
# the two list rows now match the claude-path frames' rows (name, note, switch), apart from the status
for a, b in (('provider-list', 'claude-path-providers-list'), ('provider-list-narrow', 'claude-path-providers-list-narrow')):
    ra = re.findall(r'<b style="font-weight:500;color:var\(--t1\)">(Claude \((?:SDK|CLI)\))</b><br><small class="t3" style="font-size:12px">([^<]*)</small>', stage_of(sec(out, a).group(0)))
    rb = re.findall(r'<b style="font-weight:500;color:var\(--t1\)">(Claude \((?:SDK|CLI)\))</b><br><small class="t3" style="font-size:12px">([^<]*)</small>', stage_of(sec(out, b).group(0)))
    assert ra == rb and len(ra) == 2, (a, ra, rb)
if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
    print('wrote %s: %d sections changed' % (OUT, len(CHANGED)))
else:
    open(PATH, 'w', encoding='utf-8').write(out)
    print('applied: %d sections changed (2 list pictures + captions, 2 caption-only)' % len(CHANGED))
