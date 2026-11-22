#!/usr/bin/env python3
"""Engineer page: the Linked threads tab, one Claude Code row, the Crew views flyout and the Devices menu row follow the app (Code decides, frames decide look).

Leftovers of pass 65 (audit/pass-65-leftovers-2.md), ruled by the lead: code is the source of truth. Read against the app (read only, orbyn-engineering main 7d9e33752):
web/src/features/panels/{PanelHost.tsx,strip/tabs.ts,strip/launcher.tsx}, web/src/features/family/{FamilyPanel,FamilyChip}.tsx, web/src/features/settings/providers/{ProviderTable,ProviderDetail,Providers}.tsx,
web/src/features/usage/UsageLimits.tsx, docs/parity.md (A48).

1. t3gap-family-*: the app has a Linked threads tab (RIGHT_TABS "linked", after Tools in the + menu; FamilyPanel: loading rows, Retry on a failed read, "No linked threads" with Start a linked thread, else
   the tree). The frames said there is no such tab and drew the empty, loading and failed states as popovers with a Link a thread action the app does not have. t3gap-family-panel, -empty, -loading and
   -error now draw the tab; the chip has no popover state for them (FamilyChip draws no chip for no relatives or a failed read). The tree frame loses its Link a thread row. Header and phone: prose only.
2. One Claude Code row. ProviderTable draws one row per registered engine and the Usage Limits title is the engine's name (plus the reported plan), so "Claude Code . Personal / Work / Team" goes in
   enginehost-*, usage-*, updateall-*, codemode-setting-*, s-x-provider-detail, s-x-provider-states and s-x-projects-*. The default engine's detail page has no Edit (ProviderDetail: Edit only for an instance).
   Where a frame drew three states on three instances of Claude Code (picker and list of SDK missing, sign in again, not installed) the SDK missing state stays on Claude Code, the sign-in state moves to
   Codex and the Claude Code Not found row goes (Cursor, OpenCode and Muse Code already show Not found). The Stopped row of the engine host group goes (enginehost-states draws it).
   The instance editor frames (s-x-instance-editor*) stay: an instance exists once a person adds one.
3. panel-launcher-crew: the Crew views submenu sits beside its row.
4. device-launcher, device-launcher-disabled: the tab is Devices and the row comes after Review and comments, before Library (RIGHT_TABS order).
Idempotent: does nothing once the t3gap-family-panel link reads "the panel tab". `--out PATH` writes to PATH and leaves the artifact alone. All counts asserted."""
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


FAMILY = ['t3gap-family-header', 't3gap-family-tree', 't3gap-family-panel', 't3gap-family-empty', 't3gap-family-loading', 't3gap-family-error', 't3gap-family-phone']
if '<a href="#t3gap-family-panel">Linked threads: the panel tab</a>' in out:
    assert 'no second Linked threads tab' not in sec(out, 't3gap-family-panel').group(0)
    print('already applied: nothing to do')
    sys.exit(0)
assert 'no second Linked threads tab' in sec(out, 't3gap-family-panel').group(0), 'partly applied'


def once(text, old, new, count=1):
    assert text.count(old) == count, (old[:90], text.count(old))
    return text.replace(old, new)


def edit(sid, fn):
    global out
    m = sec(out, sid)
    new = fn(m.group(0))
    assert new != m.group(0), sid
    out = out[:m.start()] + new + out[m.end():]


def p_of(t, fn):
    m = re.search(r'(<section id="[^"]*"><h2>.*?</h2><p>)(.*?)(</p>)', t, re.S)
    return t[:m.start(2)] + fn(m.group(2)) + t[m.end(2):]


def svg(i, cls='ic sm'):
    return '<svg class="%s" aria-hidden="true"><use href="#%s"/></svg>' % (cls, i)


# ================================================================ 1. the Linked threads tab
OLD_TAIL = 'The screen is new: the app does not draw the family yet. Samples below are not real threads.'
NEW_TAIL = ('Built in the app (web/src/features/family: the chip, the popover and sheet, and the Linked threads panel tab); not yet walked against a real orbynd (parity A48). '
            'Samples below are not real threads.')

CHIP_ON = '<span class="prchip on" role="button" aria-haspopup="dialog" aria-expanded="true" aria-label="Linked threads">'
CHIP_OFF = '<span class="prchip" role="button" aria-haspopup="dialog" aria-expanded="false" aria-label="Linked threads">'
TAB_CHANGES = '<span class="ptab on" role="tab" tabindex="0" aria-selected="true" aria-label="Changes" title="Changes">'
TAB_CHANGES_OFF = '<span class="ptab" role="tab" tabindex="0" aria-selected="false" aria-label="Changes" title="Changes">'
TAB_SIDE_END = '<use href="#i-side"/></svg></span>'
TAB_LINKED = '<span class="ptab on" role="tab" tabindex="0" aria-selected="true" aria-label="Linked threads" title="Linked threads">%s</span>' % svg('i-tree')


def linked_tab(t, body, chip=None):
    """The panel with the Linked threads tab open: the tab joins the strip after Side chat, the body is the tab's content, and the popover (if any) goes."""
    t = once(t, TAB_CHANGES, TAB_CHANGES_OFF)
    t = once(t, TAB_SIDE_END, TAB_SIDE_END + TAB_LINKED)
    t = once(t, '<div class="phd2"><b>Changes</b>', '<div class="phd2"><b>Linked threads</b>')
    a = t.index('<div class="pbody">')
    b = t.index('</aside>', a)
    t = t[:a] + '<div class="pbody">' + body + '</div>' + t[b:]
    i = t.index('<div class="prpop"')
    j = t.index('</main>', i)
    t = t[:i] + t[j:]
    if chip == 'off':
        t = once(t, CHIP_ON, CHIP_OFF)
    elif chip == 'none':
        a = t.index(CHIP_ON)
        b = t.index('</span>', a) + len('</span>')
        t = t[:a] + t[b:]
    return t


NOTE_BOX = 'display:flex;flex-direction:column;gap:6px;padding:16px 18px;align-items:flex-start'

tree_src = sec(out, 't3gap-family-tree').group(0)
LINK_ROW = re.search(r'<div role="button" tabindex="0" aria-label="Link a thread"[^>]*>.*?</div>', tree_src, re.S).group(0)
ROWS = tree_src[tree_src.index('<div class="prr"'):tree_src.index(LINK_ROW)]
assert ROWS.count('<div class="prr"') == 5


def tree(t):
    t = once(t, LINK_ROW, '')
    return p_of(t, lambda p: once(once(p, ' Link a thread… is Beta (see the next frame).', ' The same tree is the Linked threads tab of the side panel (the next frame).'), OLD_TAIL, NEW_TAIL))


def header(t):
    return p_of(t, lambda p: once(once(
        p, 'The side chat in the side panel is unchanged (T3 Code still has it).',
        'The side chat in the side panel is unchanged (T3 Code still has it), and the family also has its own Linked threads tab in the side panel (a later frame).'), OLD_TAIL, NEW_TAIL))


def panel(t):
    t = once(t, '<h2>Linked threads: link a thread<span class="sbb-label">Beta</span></h2>', '<h2>Linked threads: the panel tab<span class="sbb-label">Beta</span></h2>')
    t = linked_tab(t, '<div style="display:flex;flex-direction:column;padding:6px 0 0;min-height:0">' + ROWS + '</div>', chip='off')
    m = re.search(r'(<section id="[^"]*"><h2>.*?</h2><p>)(.*?)(</p>)', t, re.S)
    prose = ('Linked threads is a tab of the side panel, after Tools in the + menu, as the app has it: the family tree beside the thread, root first, the open thread marked, a row opens that thread. '
             'The chip in the header opens the same tree in a popover (previous frames). Side chat stays its own tab. The tab has three other states (the next frames): loading, no linked threads and a read that failed. '
             'The app has no action that joins two existing threads. The one linked thread it can start without a run is a side chat, which the empty tab offers as Start a linked thread. '
             'Real data: GET /api/threads/{id}/family returns the whole family as one tree; the one stored edge is the parent thread, and relation names how a thread was made: fork, side or subagent. ' + NEW_TAIL)
    return t[:m.start(2)] + prose + t[m.end(2):]


def empty(t):
    body = ('<div style="%s"><span style="color:var(--t3)">%s</span><b style="font-weight:500;color:var(--t1)">No linked threads</b>'
            '<span class="t3" style="font-size:12.5px">Fork this thread to try another approach, or start a linked thread to ask something on the side.</span>'
            '<span class="ghost sm" role="button" style="margin-top:4px">Start a linked thread</span></div>') % (NOTE_BOX, svg('i-tree', 'ic'))
    t = linked_tab(t, body, chip='none')
    return p_of(t, lambda p: (
        'A thread with no relatives has no Linked chip in its header, so the family is not a popover here: the Linked threads tab says so and offers one action, Start a linked thread, which starts a side chat '
        '(the one relation the app can start without a run). Real data: GET /api/threads/{id}/family returns the whole family as one tree. ' + NEW_TAIL))


def loading(t):
    one = '<div style="display:flex;flex-direction:column;gap:6px;padding:10px 14px"><span class="skel" style="width:70%;border-radius:6px"></span><span class="skel" style="width:40%;border-radius:6px"></span></div>'
    t = linked_tab(t, one * 3, chip='off')
    return p_of(t, lambda p: (
        'Quiet static bars in the Linked threads tab while the family loads, three rows of a title and a short line. The chip stays as it is, with no count, for a thread known to have relatives; it shows no count until the family is there. '
        'Real data: GET /api/threads/{id}/family returns the whole family as one tree. ' + NEW_TAIL))


def error(t):
    body = ('<div style="%s" role="alert"><b style="font-weight:500;color:var(--t1)">Can’t load linked threads</b>'
            '<span class="t3" style="font-size:12.5px">The thread is fine. Nothing is changed. Retry asks again.</span>'
            '<span class="ghost sm" role="button" style="margin-top:4px">%sRetry</span></div>') % (NOTE_BOX, svg('i-refresh'))
    t = linked_tab(t, body, chip='none')
    return p_of(t, lambda p: (
        'If the family cannot be fetched the Linked threads tab says so, keeps the thread usable and offers Retry; the header shows no Linked chip after a failed read, so there is no popover for this state. '
        'Real data: GET /api/threads/{id}/family returns the whole family as one tree. ' + NEW_TAIL))


edit('t3gap-family-header', header)
edit('t3gap-family-tree', tree)
edit('t3gap-family-panel', panel)
edit('t3gap-family-empty', empty)
edit('t3gap-family-loading', loading)
edit('t3gap-family-error', error)
edit('t3gap-family-phone', lambda t: p_of(t, lambda p: once(p, OLD_TAIL, NEW_TAIL)))
out = once(out, '<a href="#t3gap-family-panel">Linked threads: link a thread</a>', '<a href="#t3gap-family-panel">Linked threads: the panel tab</a>')

# ================================================================ 2. one Claude Code row
CC = re.compile(r'Claude Code · (Personal|Work|Team)')


def tr_row(name):
    return re.compile(r'<div class="tr"[^>]*>(?:(?!</div>).)*?Claude Code · %s(?:(?!</div>).)*?</div>' % name, re.S)


def mph_block(name):
    return re.compile(r'<div class="mph">Claude Code · %s</div><div class="mpr">(?:(?!</div>).)*?</div>' % name, re.S)


def drop(t, rx, n):
    assert len(rx.findall(t)) == n, (rx.pattern[:60], len(rx.findall(t)))
    return rx.sub('', t)


def plain(t):
    return CC.sub('Claude Code', t)


EDIT_BTN = re.compile(r'<span class="ghost sm"><svg class="ic sm"[^>]*><use href="#i-edit"/></svg> ?Edit</span>')

USAGE = ['usage-claude-windows', 'usage-claude-windows-loading', 'usage-claude-windows-near', 'usage-claude-windows-reached', 'usage-claude-windows-signedout', 'usage-claude-windows-narrow',
         'usage-checked-page-fresh', 'usage-checked-page-minutes', 'usage-checked-page-old', 'usage-checked-page-refreshing', 'usage-checked-page-failed',
         'usage-checked-page-minutes-narrow', 'usage-checked-page-failed-narrow']
RENAME_ONLY = ['enginehost-keychain-list', 'enginehost-keychain-list-narrow', 'enginehost-keychain-nokey', 'enginehost-unknown-list', 'enginehost-unknown-narrow', 'updateall-offline',
               'updateall-none', 's-x-provider-states', 's-x-projects-general', 's-x-projects-remove', 'codemode-setting-narrow', 'enginehost-detail-running']
DETAIL = ['s-x-provider-detail', 'codemode-setting-off', 'codemode-setting-on', 'codemode-setting-not-offered']
HOST_LIST = ['enginehost-list', 'enginehost-list-narrow']
PICKERS = ['enginehost-picker-missing', 'enginehost-picker-narrow']
GAPS = ['enginehost-gaps-list', 'enginehost-gaps-list-narrow']

for sid in USAGE + RENAME_ONLY:
    edit(sid, plain)


def detail(t):
    assert len(EDIT_BTN.findall(t)) == 1
    return plain(EDIT_BTN.sub('', t))


for sid in DETAIL:
    edit(sid, detail)


def host_list(t):
    return plain(drop(t, tr_row('Work'), 2))  # one in the engine list, one in the engine host group


for sid in HOST_LIST:
    edit(sid, host_list)
edit('enginehost-list', lambda t: p_of(t, lambda p: once(once(
    p, 'Running with its version and start time, Stopped when idle (starts again by itself), Starting,', 'Running with its version and start time, Starting,'),
    'Try again and Update Orbyn are the only actions:', 'Stopped when idle (it starts again by itself) is drawn with the other labels in enginehost-states. Try again and Update Orbyn are the only actions:')))
edit('enginehost-states', lambda t: p_of(t, lambda p: once(
    p, 'per instance where the engine reads process-wide settings (Claude Code · Personal and Work are two).',
    'per instance where the engine reads process-wide settings (a second Claude Code that a person adds is a second host; none exists by default).')))

SIGN_OLD = 'Your sign-in expired. Sign in with claude.'
SIGN_NEW = 'Your sign-in expired. Sign in with codex.'


def picker(team):
    def fn(t):
        if team:
            t = drop(t, mph_block('Team'), 1)
        t = once(t, '<div class="mph">Claude Code · Work</div>', '<div class="mph">Claude Code</div>')
        t = once(t, '<div class="mph">Claude Code · Personal</div>', '<div class="mph">Codex</div>')
        return once(t, SIGN_OLD, SIGN_NEW)
    return fn


edit('enginehost-picker-missing', picker(True))
edit('enginehost-picker-narrow', picker(False))
for sid in PICKERS:
    edit(sid, lambda t: once(t, '<span class="mc" role="tab">Claude Code</span>', '<span class="mc" role="tab">Claude Code</span><span class="mc" role="tab">Codex</span>'))
edit('enginehost-picker-missing', lambda t: p_of(t, lambda p: once(
    p, 'Not installed, once for each program the person installs themselves (claude, opencode, muse, cursor)', 'Not installed, once for each program the person installs themselves (opencode, muse, cursor)')))


def gaps(t):
    t = drop(t, tr_row('Team'), 1)
    t = once(t, '>Claude Code · Work</b>', '>Claude Code</b>')
    m = tr_row('Personal').search(t)
    row = m.group(0)
    assert row.count('>C</span>') == 1
    new = row.replace('>C</span>', '>X</span>').replace('Claude Code · Personal', 'Codex').replace(SIGN_OLD, SIGN_NEW)
    assert new.count('Codex') == 1 and SIGN_NEW in new
    return t[:m.start()] + new + t[m.end():]


for sid in GAPS:
    edit(sid, gaps)

# ================================================================ 3. the Crew views flyout beside its row
# The + menu is 230 px wide at left 604, top 38 and the window ends 100 px to its right, so a flyout does not fit there: as a submenu does at a window edge it opens to the LEFT of the menu, its first item
# level with the Crew views row (the menu's ninth row: 5 px padding, then eight rows of 30 px and a 1 px gap).
MENU_LEFT, MENU_TOP, FLY_W = 604, 38, 200
CREW_ROW_TOP = MENU_TOP + 5 + 8 * 31
FLY_STYLE_OLD = 'style="right:336px;top:64px;width:200px"'
FLY_STYLE_NEW = 'style="left:%dpx;top:%dpx;width:%dpx"' % (MENU_LEFT - 4 - FLY_W, CREW_ROW_TOP - 5, FLY_W)
edit('panel-launcher-crew', lambda t: p_of(once(t, FLY_STYLE_OLD, FLY_STYLE_NEW), lambda p: p + ' The submenu opens beside the Crew views row, level with it, on the left of the menu because the window has no room on its right.'))

# ================================================================ 4. Devices, after Review and comments
PHONE = svg('i-phone')
DEV_ROW = '<div class="mi" role="menuitem" tabindex="0">%s%s<span class="st beta" style="margin-left:8px;vertical-align:middle"><i class="sd"></i>Beta</span><span class="k"></span></div>'
REVIEW = '<div class="mi" role="menuitem" tabindex="0"><svg class="ic sm" aria-hidden="true"><use href="#i-chat"/></svg>Review and comments<span class="k"></span></div>'


def devices(t):
    t = once(t, DEV_ROW % (PHONE, 'Device'), '')
    return once(t, REVIEW, REVIEW + DEV_ROW % (PHONE, 'Devices'))


DIS_ROW = '<div class="mi" role="menuitem" aria-disabled="true" style="opacity:.55;cursor:default">' + PHONE + 'Device</div>'


def devices_disabled(t):
    a = t.index(DIS_ROW)
    end = t.index('</span></span></div>', a) + len('</span></span></div>')
    block = t[a:end]
    assert block.count('class="mi"') == 2 and 'Needs Xcode' in block
    t = t[:a] + t[end:]
    return once(t, REVIEW, REVIEW + block.replace('Device</div>', 'Devices</div>', 1))


edit('device-launcher', lambda t: p_of(devices(t), lambda p: once(
    once(p, 'Device sits beside Browser in the + launcher. Choosing it opens a Device tab.', 'Devices sits after Review and comments in the + launcher, as the app orders it. Choosing it opens the Devices tab.'),
    'The Device tab is Beta', 'The Devices tab is Beta')))
edit('device-launcher-disabled', lambda t: p_of(devices_disabled(t), lambda p: once(
    once(p, 'Device stays in the + launcher but is disabled', 'Devices stays in the + launcher, after Review and comments, but is disabled'),
    'The Device tab is Beta', 'The Devices tab is Beta')))

# ================================================================ 5. one sentence for an engine Orbyn cannot ask before (lead ruling after #413): "Orbyn cannot ask before <Engine> acts."
# Non-Cursor engines only; the cursor-thread-* frames keep the app's own strings, and "Not seen asking before it acts." on rows and lists is unchanged.
SAY = 'Orbyn cannot ask before Kiro acts.'
edit('engine-picker-closed', lambda t: once(t, 'Kiro does not ask before it acts, so Orbyn cannot hold its actions for your approval.', SAY))
edit('engine-picker-project-default', lambda t: once(t, 'Kiro does not ask before it acts. Orbyn cannot hold its actions for your approval, so new threads on it carry no access control.', SAY + ' New threads on it carry no access control.'))
edit('engine-picker-thread-header', lambda t: once(t, 'Kiro is working on the login redirect. Its actions are not held for your approval.', 'Kiro is working on the login redirect. ' + SAY))
edit('engine-picker-thread-history', lambda t: once(t, 'Ran on Kiro. It did not ask before it acted.', 'Ran on Kiro. ' + SAY, 2))
SAY_FRAMES = ['engine-picker-closed', 'engine-picker-project-default', 'engine-picker-thread-header', 'engine-picker-thread-history']

# ================================================================ checks and write
CHANGED = FAMILY + USAGE + RENAME_ONLY + DETAIL + HOST_LIST + PICKERS + GAPS + ['enginehost-states', 'panel-launcher-crew', 'device-launcher', 'device-launcher-disabled'] + SAY_FRAMES
assert len(set(CHANGED)) == len(CHANGED)
assert len(re.findall(r'<section id=', out)) == len(re.findall(r'<section id=', src))
for sid in CHANGED:
    s = sec(out, sid).group(0)
    assert s.count('<div') == s.count('</div>'), sid
    assert CC.search(s) is None, sid
for sid in FAMILY:
    s = sec(out, sid).group(0)
    assert 'no second Linked threads tab' not in s and 'the app does not draw the family yet' not in s and 'Link a thread' not in s, sid
left = sorted({re.findall(r'<section id="([^"]*)"', out[:m.start()])[-1] for m in CC.finditer(out)})
assert left == ['s-x-instance-editor', 's-x-instance-editor-error'], left  # the instance editor frames keep their instance
if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
    print('wrote %s: %d frames changed in place' % (OUT, len(CHANGED)))
else:
    open(PATH, 'w', encoding='utf-8').write(out)
    print('applied: %d frames changed in place' % len(CHANGED))
