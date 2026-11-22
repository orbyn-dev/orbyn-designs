#!/usr/bin/env python3
"""Engineer page: the two Claude rows in the Providers list as the app draws them since #1244 (audit/pass-111-claude-rows-1244.md).

App read only (`git show origin/main:<path>`, clone HEAD never moved), origin/main f669ad523 (#1244 merge; feature commit 45255ca3e):
web/src/features/settings/providers/{ClaudePathRows.tsx,ProviderTable.tsx}, product/engines/claudePath.ts, settingsDesign.css.
- The chosen path is the preference `claude_engine_path`; "cli" means CLI, anything else (unset, unreadable, other) is the default, sdk. So the SDK row carries the In use switch by default.
- A row that is not the chosen path ("variant && !isChosenPath"): under the note, after a line break, a `.sub` span holding a `.set-link` button "Choose in Claude path" (aria-label
  "Choose in Claude path for Claude (CLI)"; onClick opens the Claude Code page like the row; nothing writes the path). `.set-link` is padding 0, no border or background, colour and font
  inherited from `.sub` (muted, the meta size), no underline, no hover rule, cursor pointer; `.settings-page .set-link` has min-height var(--hit) = 28px, so that line is 28px tall.
- Its In use cell holds `<span class="set-pill">Not selected</span>`: the neutral pill (sunken background, soft text, 22px), not a switch. The chosen row keeps the switch.
- Status and Version are the engine's on both rows; the SDK row's host chip (variant.chip) is drawn on the SDK row whichever path is chosen.
Drawn: the default, SDK chosen. No existing frame draws the CLI-chosen list, so it is described in the captions only.

Frames with two Claude rows in a provider table: provider-list, provider-list-narrow, claude-path-providers-list, claude-path-providers-list-narrow (asserted over every stage: no other
stage holds the row name "Claude (CLI)" in a table row grid). The older frames with one "Claude Code" row in the old layout (enginehost-*, updateall-*, connect-agent*) and the instance
tables (s-providers) are untouched, as in pass 110.

Changed (4 sections, picture and caption each). Idempotent: does nothing once applied. `--out PATH` writes to PATH and leaves the artifact alone.
Env WIDE_H / NARROW_H set the frame heights (the CLI row grows by the 28px link line)."""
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

if 'Not selected' in stage_of(sec(src, 'provider-list').group(0)):
    print('already applied: nothing to do')
    sys.exit(0)

# stages that draw a Claude (CLI) row in a provider-table row grid: exactly the four
GRID = r'grid-template-columns:28px (?:minmax\(0,1fr\)|minmax\(120px,1fr\)) '
ROW_RE = re.compile(r'<div class="tr" style="' + GRID + r'[^"]*">(?:(?!<div class="tr").)*?>Claude \(CLI\)</b>.*?<span class="tgl on"></span></span></div>', re.S)
holders = [i for i in ALL_IDS if ROW_RE.search(stage_of(sec(src, i).group(0)))]
assert holders == LISTS + CP or sorted(holders) == sorted(CHANGED), holders

NOTE_CLI = 'Runs your Claude Code directly, without the engine host.'
LINK = ('<br><small class="t3" style="font-size:12px"><span style="display:inline-flex;align-items:center;min-height:28px;cursor:pointer">Choose in Claude path</span></small>')
PILL = '<span class="st" style="font-weight:400">Not selected</span>'
SW = '<span><span class="tgl on"></span></span></div>'


def unchosen(row):
    assert row.count('>Claude (CLI)</b>') == 1 and row.count('class="tgl on"') == 1 and row.endswith(SW), row
    note_end = NOTE_CLI + '</small></span>'
    assert row.count(note_end) == 1
    r = row.replace(note_end, NOTE_CLI + '</small>' + LINK + '</span>')
    assert r.endswith(SW)
    return r[:-len(SW)] + '<span>' + PILL + '</span></div>'


HEIGHTS = {'provider-list': ('784', os.environ.get('WIDE_H', '784')), 'provider-list-narrow': ('920', os.environ.get('NARROW_H', '944')),
           'claude-path-providers-list': ('784', os.environ.get('WIDE_H', '784')), 'claude-path-providers-list-narrow': ('920', os.environ.get('NARROW_H', '944'))}
for sid in CHANGED:
    s = sec(out, sid).group(0)
    k = s.index('<div class="stage">')
    st = s[k:]
    assert len(ROW_RE.findall(st)) == 1, sid
    st2 = ROW_RE.sub(lambda mm: unchosen(mm.group(0)), st)
    assert st2.count('Not selected') == 1 and st2.count('Choose in Claude path') == 1
    assert st2.count('class="tgl on"') == st.count('class="tgl on"') - 1
    old_h, new_h = HEIGHTS[sid]
    assert st2.count('height:%spx' % old_h) == 1, (sid, old_h)
    st2 = st2.replace('height:%spx' % old_h, 'height:%spx' % new_h)
    set_section(sid, s[:k] + st2)

# ---------------------------------------------------------------- captions
BUILT = ('only the chosen path’s row carries the In use switch (orbyn-engineering #1244; ClaudePathRows.tsx, ProviderTable.tsx, settingsDesign.css on origin/main f669ad523). '
         'The path is the setting on the Claude Code page, Claude (SDK) unless it is set to Claude (CLI), so by default the SDK row has the switch (on here). '
         'The other row, Claude (CLI), has a neutral pill, “Not selected”, in the In use cell instead of a switch, and under its note a text link, “Choose in Claude path”: quiet, muted like the note, '
         'no underline, a 28 px line (the app’s minimum hit size), and it opens the Claude Code page like the row does; nothing in a row writes the path. '
         'The switch on the chosen row is still the one engine’s In use switch: it turns the engine on or off for both paths. Both rows keep the engine’s version and Status, and the SDK row keeps its host chip whichever path is chosen. '
         'The pill is drawn at its own width (the app gives it no more), wider than the 72 px In use track, so it runs about 9 px past the row’s edge, inside the frame. '
         'With Claude (CLI) chosen the two rows swap: the CLI row carries the switch and the SDK row shows Not selected and the link (not drawn here). ')

for sid in LISTS:
    edit_cap(sid, '; the two In use switches are the one engine’s switch, so both are on or both off. ', '. ' + BUILT[0].upper() + BUILT[1:])
    edit_cap(sid, '(orbyn-engineering #1234; ClaudePathRows.tsx, ProviderTable.tsx on origin/main 896453eff, unchanged since #1234)', '(orbyn-engineering #1234)')
    edit_cap(sid, ' claude-path-providers-list draws the same two rows with the host Running and every state of the setting. ', ' claude-path-providers-list draws the same two rows with the host Running. ')
edit_cap('provider-list', 'The In use switch is on every engine row, on unless this project switched the engine off;',
         'The In use switch is on every engine row (on the two Claude rows, only the chosen path’s), on unless this project switched the engine off;')
edit_cap('provider-list-narrow', 'In 560 px each note wraps under its name in its column and the SDK row’s second pill wraps beside Update; nothing is cut.',
         'In 560 px each note wraps under its name in its column, and the SDK row’s second pill wraps beside Update; nothing is cut.')

CP_OLD = ('Both In use switches are the one engine’s switch, so they turn on and off together. Planned, not drawn: today both Claude rows write the one In use switch; Eng 1 is changing this so that '
          'only the chosen path’s row has the switch (the other row shows “Not selected” and a “Choose in Claude path” link). The list does not mark which path is selected: that is the setting on the Claude Code page. ')
for sid in CP:
    edit_cap(sid, CP_OLD, BUILT[0].upper() + BUILT[1:] + 'The list does not say which path is chosen in words: the switch and the pill show it. ')
    edit_cap(sid, '(app origin/main 7203a47b5)', '(app origin/main f669ad523)')
    edit_cap(sid, 'web/src/features/settings/providers/{ClaudePath.tsx,ClaudePathRows.tsx,ProviderDetail.tsx,ProviderTable.tsx}', 'web/src/features/settings/providers/{ClaudePath.tsx,ClaudePathRows.tsx,ProviderDetail.tsx,ProviderTable.tsx} and their tests')

# ================================================================ asserts
assert len(re.findall(r'<section id=', out)) == n_before
assert re.findall(r'<section id="([^"]+)">', out) == ALL_IDS
assert re.findall(r'<a href="#([^"]+)"', out) == TOC_BEFORE
assert ('Sample data, not a real workspace. %d screens' % n_before) in out
for sid in CHANGED:
    s = sec(out, sid).group(0)
    assert s.count('<div') == s.count('</div>') and s.count('<span') == s.count('</span>'), sid
    assert 'Planned, not drawn: today both Claude rows' not in s and 'both are on or both off' not in s and 'Both In use switches' not in s, sid
check = out
for sid in CHANGED:
    m = sec(check, sid)
    check = check[:m.start()] + sec(src, sid).group(0) + check[m.end():]
assert check == src, 'bytes outside the changed sections changed'
for sid in CHANGED:
    a, b = sec(src, sid).group(0), sec(out, sid).group(0)
    assert a.split('</h2>')[0] == b.split('</h2>')[0], 'h2 / label changed ' + sid
    # the stage differs only in the CLI row and the frame height
    sa, sb = stage_of(a), stage_of(b)
    sb2 = sb.replace('height:%spx' % HEIGHTS[sid][1], 'height:%spx' % HEIGHTS[sid][0])
    sb2 = sb2.replace(LINK, '').replace('<span>' + PILL + '</span></div>', SW)
    assert sb2 == sa, sid
for sid in ALL_IDS:
    if sid not in CHANGED:
        assert sec(src, sid).group(0) == sec(out, sid).group(0)
if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
    print('wrote %s: %d sections changed' % (OUT, len(CHANGED)))
else:
    open(PATH, 'w', encoding='utf-8').write(out)
    print('applied: %d sections changed' % len(CHANGED))
