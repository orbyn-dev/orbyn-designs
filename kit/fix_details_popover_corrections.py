"""Engineer Designs: the Details popover and the thread-details frames agree on rows, order and text.
Idempotent: does nothing once thread-details says "Nine of ten rows". Run from the repo root.

Rulings (Engineering 2 asked which frame is right):
1. One row per setting turned on in Settings > General > Rows, in this order: Branch, Changes, Pull requests,
   Automations, Tools, Local servers, Limits, Usage, Scripts, then Open in an outside editor. Ten rows, nine on by
   default (Usage is off). Tools was missing from thread-details* and the Rows menu; Limits was missing from
   details-popover*.
2. Many local servers: first three addresses, then "+N more"; Stop only for servers in the checkout, otherwise hidden.
3. Loading: labels stay, rows that wait for data (Pull requests, Local servers) show a still grey bar after 400 ms.
4. The old card's collapse header is gone; Details has no shortcut (Cmd+Shift+B stays Toggle side panel); below 600 px
   the sheet closes by dragging its grabber or header down, Esc and an outside press.
Also: the avatar initials rule in Settings > Projects.
"""
import re
import sys

P = 'artifacts/engineer-designs.html'
s = open(P, encoding='utf-8').read()
if 'Nine of ten rows' in s:
    sys.exit(0)


def span(sid):
    m = re.search(r'<section id="%s">.*?</section>' % re.escape(sid), s, re.S)
    assert m, sid
    return m


def sec(sid):
    return span(sid).group(0)


def put(sid, h):
    global s
    m = span(sid)
    s = s[:m.start()] + h + s[m.end():]


def edit(sid, pairs):
    h = sec(sid)
    for old, new in pairs:
        assert h.count(old) == 1, (sid, old[:80], h.count(old))
        h = h.replace(old, new)
    put(sid, h)


def row_html(h, label):
    """The drow that holds <span class="dl">label</span> (rows hold only spans, so the first </div> ends it)."""
    k = h.index('<span class="dl">%s</span>' % label)
    a = h.rindex('<div class="drow', 0, k)
    b = h.index('</div>', k) + 6
    return h[a:b]


def insert_before(sid, label, new_row):
    h = sec(sid)
    assert h.count('<span class="dl">%s</span>' % label) == 1, (sid, label)
    k = h.index('<span class="dl">%s</span>' % label)
    a = h.rindex('<div class="drow', 0, k)
    put(sid, h[:a] + new_row + h[a:])


CHEV = '<svg class="ic sm" aria-hidden="true"><use href="#i-right"/></svg>'


def tools_row(value, engine, chevron):
    return ('<div class="drow" role="button" tabindex="0" aria-label="Tools"><svg class="ic sm" aria-hidden="true">'
            '<use href="#i-plug"/></svg><span class="dl">Tools</span><span class="dv"><span class="row1">%s</span>'
            '<small>%s</small></span>%s</div>' % (value, engine, CHEV if chevron else ''))


def tools_ready(engine, chevron):
    return tools_row('<span class="t2">10 ready</span>', engine, chevron)


LIMITS_NR = ('<div class="drow" role="button" tabindex="0" aria-label="Limits"><svg class="ic sm" aria-hidden="true">'
             '<use href="#i-activity"/></svg><span class="dl">Limits</span><span class="dv"><span class="row1">'
             '<span class="t3">Not reported</span></span></span></div>')

# ---- 1. rows: details-popover* get Limits ---------------------------------------------------------------------
for sid in ['details-popover', 'details-popover-empty', 'details-popover-many-servers',
            'details-popover-tools-not-reported', 'details-popover-narrow', 'acp-details-popover']:
    insert_before(sid, 'Scripts', LIMITS_NR)

# ---- 1. rows: thread-details* get Tools -----------------------------------------------------------------------
CODEX = ['thread-details-limit-near', 'thread-details-limit-reached']
FULL = ['thread-details', 'thread-details-usage', 'thread-details-menu', 'thread-details-servers',
        'thread-details-empty', 'thread-details-limit-near', 'thread-details-limit-reached',
        'thread-details-loading', 'thread-details-error', 'thread-details-offline', 'thread-details-focus',
        'thread-details-ledger', 'thread-details-reading']
for sid in FULL:
    h = sec(sid)
    chev = '#i-right' in row_html(h, 'Automations')
    engine = 'Codex' if sid in CODEX else 'Claude Code'
    if sid == 'thread-details-empty':
        row = tools_row('<span class="t3">Shown once this engine has run</span>', engine, False)
    else:
        row = tools_ready(engine, chev)
    insert_before(sid, 'Local servers', row)

# ---- 2. many servers: three addresses then "+N more" ---------------------------------------------------------
edit('details-popover-many-servers', [
    ('<small>localhost:5173 · :3000 · +5 more</small>',
     '<small style="white-space:normal;overflow:visible;text-overflow:clip;max-width:230px;text-align:right">'
     'localhost:5173 · :3000 · :6006 · +4 more</small>'),
    ('where each address has Open, Copy and Stop.',
     'where each address has Open, Copy and Stop. Stop shows only for servers in this checkout; for any other server '
     'it is hidden, not disabled, and Open and Copy stay.'),
])

# ---- 3. loading: the same card in both frames ------------------------------------------------------------------
tl = sec('thread-details-loading')
a = tl.index('<div class="dh">Details</div>') + len('<div class="dh">Details</div>')
rows = tl[a:tl.index('</div></div></main>', a)]
dp = sec('details-popover-loading')
a2 = dp.index('<div class="drow sk">')
b2 = dp.index('</div></div></main>', a2)
put('details-popover-loading', dp[:a2] + rows + dp[b2:])
h = sec('details-popover-loading')
for label in ('Changes', 'Automations', 'Tools'):
    r = row_html(h, label)
    if '#i-right' not in r:
        h = h.replace(r, r[:-6] + CHEV + '</div>')
put('details-popover-loading', h)
LOAD_TXT = ('Labels always stay and values load. Rows that wait for data (Pull requests, Local servers) show nothing for '
            'the first 400 ms, then a still grey bar in the value position; the other rows are already filled. A card '
            'that fills sooner never shows the bars, and Pull requests, which depends on the network, fills last and '
            'does not hold up the others. No shimmer; with reduced motion nothing changes.')
edit('details-popover-loading', [(
    'Labels stay and values load. The placeholders appear only after 400 ms; a card that fills sooner never shows '
    'them. Rows that depend on the network (Pull requests) fill last and do not hold up the others.', LOAD_TXT)])
edit('thread-details-loading', [(
    'Rows that wait for data (Pull requests, Local servers) show nothing for the first 400ms, then a still grey bar '
    'in the value position. The other rows are already filled. No shimmer; with reduced motion nothing changes.',
    'Labels always stay. Rows that wait for data (Pull requests, Local servers) show nothing for the first 400 ms, '
    'then a still grey bar in the value position; the other rows are already filled. No shimmer; with reduced '
    'motion nothing changes.')])

# ---- descriptions ----------------------------------------------------------------------------------------------
edit('details-popover', [
    ('It lists, in this order: Branch and path, Changes, Pull requests, Automations, Tools, Local servers and Scripts, '
     'then Open in an outside editor (⌘O), which uses the favourite editor picker.',
     'It has one row for each setting turned on in Settings › General › Rows, in this order: Branch and path, Changes, '
     'Pull requests, Automations, Tools, Local servers, Limits, Usage, Scripts, then Open in an outside editor (⌘O), '
     'which uses the favourite editor picker. Nine of the ten rows are on by default; Usage is off.'),
    ('Local servers opens the address.',
     'Local servers opens the address. Limits shows a window only for Codex; for Claude Code and OpenCode it reads '
     '“Not reported”.'),
    ('focus returns to the button.',
     'focus returns to the button. The old card’s collapse header and its stored state are gone: a popover has '
     'nothing to collapse into. Details has no keyboard shortcut of its own; ⌘⇧B stays Toggle side panel and '
     'toggles the side panel.'),
])
edit('details-popover-narrow', [
    ('like the phone layout.',
     'like the phone layout. The sheet closes by dragging its grabber or header down; Esc and a press outside also '
     'close it.')])
edit('thread-details', [('Eight of nine rows are on by default.', 'Nine of ten rows are on by default.')])
edit('thread-details-usage', [('reads 9 of 9 on.', 'reads 10 of 10 on.')])
edit('thread-details-menu', [('default eight of nine.', 'default nine of ten.')])
edit('thread-details-ledger', [('the app’s nine rows;', 'the app’s ten rows;')])

# ---- Settings > General > Rows: ten rows, Tools after Automations ------------------------------------------------
h = sec('s-x-general-rows')
tools_item = ('<div class="nav on" role="menuitemcheckbox" aria-checked="true" style="height:32px;'
              'justify-content:space-between">Tools<svg class="ic sm"><use href="#i-check"/></svg></div>')
auto_item = ('<div class="nav on" role="menuitemcheckbox" aria-checked="true" style="height:32px;'
             'justify-content:space-between">Automations<svg class="ic sm"><use href="#i-check"/></svg></div>')
assert h.count(auto_item) == 1
h = h.replace(auto_item, auto_item + tools_item)
assert h.count('8 of 9 on') == 2 and h.count('>8 of 9<') == 1, (h.count('8 of 9 on'), h.count('>8 of 9<'))
h = h.replace('8 of 9 on', '9 of 10 on').replace('>8 of 9<', '>9 of 10<')
for old, new in [('The nine rows and their order come from the app.', 'The ten rows and their order come from the app.'),
                 ('restores eight of nine rows on.', 'restores nine of ten rows on.')]:
    assert h.count(old) == 1, old
    h = h.replace(old, new)
put('s-x-general-rows', h)
edit('s-x-general-lists', [('8 of 9 on', '9 of 10 on')])

# ---- avatar rule --------------------------------------------------------------------------------------------------
edit('s-projects', [(
    'Per-project icon, name, checkouts and actions such as Run dev server;',
    'Per-project icon, name, checkouts and actions such as Run dev server; a project icon shows its initials on the '
    'project colour, in white or near-black, whichever reaches 4.5:1 on that colour (near-black on Dark and Dim), '
    'and any new colour must pass;')])

open(P, 'w', encoding='utf-8').write(s)
