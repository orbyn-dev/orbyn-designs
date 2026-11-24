#!/usr/bin/env python3
"""Engineer page, pass 154: Settings > Keybindings, "Reset to default" for a rebound rule (Planned, issue #1122).

Read against the app (read only, origin/main 6ec23a831, after #1251):
- web/src/features/settings/pages/Keybindings.tsx (rows: pencil and a More button; the More menu has one item, Copy id; a clash is an amber banner above the table and
  amber key caps on both rows; a save replaces the view and runs "keybindings.reload"; a failed save shows the page's field error),
  web/src/ui/Menu.tsx (MenuItem: label, shortcut shown right-aligned, disabled, title), web/src/features/settings/pages/commandLabels.ts (names, whenPhrase, whenClause),
  web/src/product/state/ui/{store.ts,types.ts} and web/src/product/ui/Toasts.tsx (pushToast(text, kind, action, options): a toast stays TOAST_MS = 4000 ms unless durationMs is given,
  its action button closes it), web/src/features/crew/lessons/UndoToast.tsx (the only other reversible toast: a service window, not a fixed time),
  crates/orbyn-core/src/settings/keybindings.rs (DEFAULTS, merged(): the person's rules are pushed after the defaults; conflicts(); save_keybinding adds or replaces a rule and queues removal markers for sync),
  web/src/generated/KeybindingRule.ts and KeybindingsView.ts (key, command, when, remove: nothing says a rule is custom or what its default is).
  No Reset to default, no Custom marker and no default key exists in the app today.

New frames: NEW (6), after s-x-keys-issues. Changed frames: none.
Idempotent: does nothing when s-x-keys-reset-menu exists. `--out PATH` writes to PATH and leaves the artifact alone.
All counts asserted; the bytes outside the new sections (TOC links and the screen count aside) are asserted identical."""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None
src = open(PATH, encoding='utf-8').read()
out = src

NEW = ['s-x-keys-reset-menu', 's-x-keys-reset-menu-default', 's-x-keys-reset-done', 's-x-keys-reset-undone', 's-x-keys-reset-clash', 's-x-keys-reset-narrow']
assert len(NEW) == 6 and len(set(NEW)) == 6

if 'id="s-x-keys-reset-menu"' in out:
    assert all(('id="%s"' % n) in out for n in NEW)
    print('already applied: nothing to do')
    sys.exit(0)
assert not any(('id="%s"' % n) in out for n in NEW)


def sec(text, sid):
    ms = list(re.finditer(r'<section id="%s">.*?</section>' % re.escape(sid), text, re.S))
    assert len(ms) == 1, (sid, len(ms))
    return ms[0]


def balanced(t, start, tag):
    assert t.startswith('<' + tag, start), t[start:start + 40]
    depth = 0
    for m in re.finditer(r'<%s\b|</%s>' % (tag, tag), t[start:]):
        depth += 1 if not m.group(0).startswith('</') else -1
        if depth == 0:
            return start + m.end()
    raise AssertionError('unbalanced')


def stage_of(sid):
    s = sec(src, sid).group(0)
    return s[s.index('<div class="stage">'):s.rindex('</section>')]


n_before = len(re.findall(r'<section id=', src))
m_count = re.search(r'Sample data, not a real workspace\. (\d+) screens', src)
assert m_count and int(m_count.group(1)) == n_before, (m_count and m_count.group(1), n_before)

APP = 'app origin/main 6ec23a831'
SRC = ('Source: web/src/features/settings/pages/Keybindings.tsx, web/src/ui/Menu.tsx, web/src/product/state/ui/store.ts, web/src/product/ui/Toasts.tsx, '
       'crates/orbyn-core/src/settings/keybindings.rs and web/src/generated/KeybindingRule.ts on ' + APP + ' (issue #1122, #1251). Not seen in a running app: read from the code.')
NOTE = ('Planned, not built: Eng 1 builds it after this frame (issue #1122). Today the row’s More menu has one item, Copy id; no row carries a Custom marker, and the service’s rule (key, command, when, remove) says nothing about a default, '
        'so the page cannot yet tell a rebound rule from a default one (open question 1 in the audit note). Here a rebound rule is one whose key differs from its built-in key. '
        'The older Keybindings frames draw the pencil only; the app has the pencil and the More button, so these frames draw both and the older ones are left as they are. ')


def frame(sid, title, caption, stage):
    return '<section id="%s"><h2>%s (Planned)<span class="sbb-label">Planned</span></h2><p>%s</p>%s</section>' % (sid, title, caption, stage)


# ---------------------------------------------------------------- rows
WHEN_NT = 'When the terminal isn’t focused'
# the built-in rules in the service's order (DEFAULTS in keybindings.rs): (id, name, when, default keys)
DEF = [
    ('sidebar', 'Toggle sidebar', 'Anywhere', '⌘B'),
    ('terminal', 'Toggle terminal', 'Anywhere', '⌘J'),
    ('browser', 'Toggle Browser', 'Anywhere', '⌘⇧J'),
    ('refresh', 'Refresh preview', 'When the preview is focused', '⌘R'),
    ('palette', 'Command palette', WHEN_NT, '⌘K'),
    ('file', 'Find a file', WHEN_NT, '⌘P'),
    ('search', 'Search projects', WHEN_NT, '⌘⇧F'),
    ('stash', 'Stash the draft', WHEN_NT, '⌘S'),
]
NAME = {d[0]: d[1] for d in DEF}
WHEN = {d[0]: d[2] for d in DEF}
DEFKEY = {d[0]: d[3] for d in DEF}

EDIT = '<svg class="ic sm" aria-hidden="true"><use href="#i-edit"/></svg>'
MORE = '<svg class="ic sm" aria-hidden="true"><use href="#i-more"/></svg>'
AMBER = ' style="box-shadow:inset 0 0 0 1px var(--amber-line);color:var(--amber-text)"'
G_FULL = 'minmax(0,1fr) 215px 160px 64px'
G_APP = 'minmax(150px,1fr) minmax(120px,230px) 150px 72px'   # COLUMNS in Keybindings.tsx


def caps(keys, amber=False):
    return ' '.join('<span class="kc"%s>%s</span>' % (AMBER if amber else '', k) for k in keys)


def row(rid, keys, grid, custom=False, amber=False, more_on=False, stuck=False):
    n = NAME[rid]
    marker = '<span class="pillx">Custom</span>' if custom else ''
    cell = ('<span style="display:inline-flex;align-items:center;gap:8px;flex-wrap:wrap">%s%s</span>' % (caps(keys, amber), marker))
    acts = ('<span style="display:inline-flex;gap:0"><span class="icb" role="button" aria-label="Change shortcut for %s" title="Change shortcut for %s">%s</span>'
            '<span class="icb%s" role="button" aria-label="More for %s" aria-haspopup="menu"%s>%s</span></span>') % (
        n, n, EDIT, ' on' if more_on else '', n, ' aria-expanded="true"' if more_on else '', MORE)
    wh = '<span class="t3">%s</span>' % WHEN[rid]
    return ('<div class="tr" role="row" style="grid-template-columns:%s"><span>%s</span><span>%s</span><span>%s</span><span>%s</span></div>' % (grid, n, wh, cell, acts))


def table(custom, grid, clash=(), more_on=None):
    """custom: list of (id, keys) the person's file holds, in file order. The service lists the defaults first and the person's rules after them."""
    head = ('<div class="tr h" style="grid-template-columns:%s"><span>Action</span><span>When</span><span>Shortcut</span><span></span></div>' % grid)
    own = {c[0]: c[1] for c in custom}
    rows = [row(rid, DEFKEY[rid], grid, amber=(rid in clash), more_on=(more_on == rid))
            for rid, *_ in DEF if rid not in own]
    rows += [row(rid, keys, grid, custom=True, amber=(rid in clash), more_on=(more_on == rid)) for rid, keys in custom]
    return '<div class="tbl" role="table" aria-label="Keybindings">' + head + ''.join(rows) + '</div>'


def warn_banner(text):
    return '<div class="banner warn" style="margin:10px 0"><svg class="ic sm"><use href="#i-alert"/></svg><div>%s</div></div>' % text


def pad_of(table_html, banner=''):
    w = stage_of('s-x-keys-when')
    a = w.index('<div class="pad" style="gap:0px">')
    pad = w[a:balanced(w, a, 'div')]
    s0 = pad.index('<div class="search"')
    search = pad[s0:balanced(pad, s0, 'div')]
    l0 = pad.index('<div style="display:flex;gap:10px;align-items:center;padding-top:12px">')
    rest = pad[l0:pad.rindex('</div>')]   # the reserved-keys line and the Stored in line
    return a, balanced(w, a, 'div'), '<div class="pad" style="gap:0px">' + search + banner + table_html + rest + '</div>'


def full_stage(table_html, banner='', extra='', height=784):
    base = stage_of('s-x-keys-when')
    a, b, pad = pad_of(table_html, banner)
    st = base[:a] + pad + base[b:]
    assert st.count('<div class="app uni has-side" style="height:900px">') == 1
    st = st.replace('height:900px', 'height:%dpx' % height, 1)
    assert st.count('</main>') == 1
    return st.replace('</main>', extra + '</main>')


NARROW_W = 640


def narrow_stage(table_html, extra=''):
    base = stage_of('claude-path-settings-sdk-narrow')
    st = base.replace('<div class="nav on" style="height:28px">Providers</div>', '<div class="nav" style="height:28px">Providers</div>')
    assert st.count('<div class="nav" style="height:28px">Keybindings</div>') == 1
    st = st.replace('<div class="nav" style="height:28px">Keybindings</div>', '<div class="nav on" style="height:28px">Keybindings</div>')
    ph0 = st.index('<div class="ph"><span class="t3"')
    ph1 = balanced(st, ph0, 'div')
    st = st[:ph0] + ('<div class="ph"><h3 style="font-size:18px">Keybindings</h3><div class="acts"><span class="icb" role="button" aria-label="Close settings" title="Close settings">'
                     '<svg class="ic" aria-hidden="true"><use href="#i-x"/></svg></span></div></div>') + st[ph1:]
    p0 = st.index('<div class="pad" style="gap:0px">')
    p1 = balanced(st, p0, 'div')
    _, _, pad = pad_of(table_html)
    st = st[:p0] + pad + st[p1:]
    assert st.count('width:560px;height:820px') == 1
    st = st.replace('width:560px;height:820px', 'width:%dpx;height:720px' % NARROW_W)
    assert st.count('</main>') == 1
    return st.replace('</main>', extra + '</main>')


def menu(right, top, default_row, rid):
    """The More menu of a row: Copy id, then Reset to default (its default keys at the right, the Menu's shortcut), or off with a tip when the rule is already the default."""
    n = NAME[rid]
    if default_row:
        reset = '<div class="mi" role="menuitem" aria-disabled="true" title="Already the default" style="opacity:.45">Reset to default</div>'
    else:
        reset = '<div class="mi" role="menuitem" tabindex="0">Reset to default<span class="k">%s</span></div>' % DEFKEY[rid]
    return ('<div class="menu" role="menu" aria-label="Keybinding actions" style="right:%dpx;top:%dpx;min-width:200px">'
            '<div class="mi" role="menuitem" tabindex="0">Copy id</div>%s</div>') % (right, top, reset)


TOAST_DONE = ('<div class="toast" role="status"><span>Reset to default</span><span class="ta"><span class="ghost sm" role="button">Undo</span></span></div>')
TIP = '<div class="tip" role="tooltip" style="left:%dpx;top:%dpx">Already the default</div>'

# ---------------------------------------------------------------- the states
# What the person's file holds, in file order (a rule saved later comes later): Stash the draft on ⌘⇧S, Command palette on ⌘⇧P.
FILE_BEFORE = [('stash', '⌘⇧S'), ('palette', '⌘⇧P')]
FILE_AFTER = [('stash', '⌘⇧S')]
# the clash scenario: Toggle sidebar was moved onto ⌘K earlier; resetting Command palette puts it on ⌘K too
FILE_CLASH_BEFORE = [('stash', '⌘⇧S'), ('sidebar', '⌘K'), ('palette', '⌘⇧P')]
FILE_CLASH_AFTER = [('stash', '⌘⇧S'), ('sidebar', '⌘K')]

# menu geometry, px inside .emain (anchored under the More button, as the app's Menu does), measured on the rendered frames
GEOM = dict(r=8, t_pal=480, t_ter=217, tip_l=740, tip_t=287, nr=8, nt=624)

new_html = {}

CAP_ROW = ('Rows read as the page draws them: Action, When (“Anywhere”, or “When” and the conditions), Shortcut as key caps and, new, a Custom marker after the caps on a rule that is not on its built-in key. '
           'Names, keys and conditions are sample data from the built-in rules (Command palette is ⌘K when the terminal isn’t focused, Toggle terminal ⌘J anywhere). '
           'A rule of the person’s own is listed below the built-in rules, as the service lists it (merged() puts the file’s rules after the defaults). ')

new_html['s-x-keys-reset-menu'] = frame(
    's-x-keys-reset-menu', 'Settings · Keybindings: Reset to default on a changed rule',
    NOTE + 'The More menu on Command palette, a rule that was moved from ⌘K to ⌘⇧P: two items, Copy id (built) and Reset to default (new), with the built-in keys, ⌘K, at the right as the item’s shortcut '
    '(the Menu already draws a right-aligned shortcut; the key is the one that will be restored, so the person sees what the click does). Reset to default appears only on a rule that is rebound; on a default row it stays but is off (next frame), '
    'so the menu keeps its shape. Choosing it saves at once, with no confirm: a reset is reversible, so it is a toast with Undo (s-x-keys-reset-done). ' + CAP_ROW + SRC,
    full_stage(table(FILE_BEFORE, G_FULL, more_on='palette'), '', menu(GEOM['r'], GEOM['t_pal'], False, 'palette')))
new_html['s-x-keys-reset-menu-default'] = frame(
    's-x-keys-reset-menu-default', 'Settings · Keybindings: Reset to default on a default rule',
    NOTE + 'The More menu on Toggle terminal, which is on its built-in ⌘J: Copy id works, Reset to default is shown off, not hidden, and its tip says “Already the default” '
    '(the Menu item’s own disabled and title). It carries no keys: the row already shows them. The tip is drawn as it shows on hover or keyboard focus; no Custom marker is on this row. ' + CAP_ROW + SRC,
    full_stage(table(FILE_BEFORE, G_FULL, more_on='terminal'), '', menu(GEOM['r'], GEOM['t_ter'], True, 'terminal') + TIP % (GEOM['tip_l'], GEOM['tip_t'])))
new_html['s-x-keys-reset-done'] = frame(
    's-x-keys-reset-done', 'Settings · Keybindings: after Reset to default',
    NOTE + 'After Reset to default on Command palette: the row shows ⌘K, the Custom marker is gone, and the row is back in its built-in place (the service lists a rule of the person’s own after the built-in rules, and a built-in one in the built-in order). '
    'The toast reads “Reset to default” with Undo. It is the app’s ordinary toast: it stays 4 s (TOAST_MS 4000 in the toast store; a caller can pass durationMs) and its action closes it. '
    'No countdown is drawn; the one other reversible toast in the app, a deleted lesson, uses a window the service sets, which a reset does not have. The toast does not name the rule; the row is in view. Nothing clashes with ⌘K here, so no banner. ' + CAP_ROW + SRC,
    full_stage(table(FILE_AFTER, G_FULL), '', TOAST_DONE))
new_html['s-x-keys-reset-undone'] = frame(
    's-x-keys-reset-undone', 'Settings · Keybindings: after Undo',
    NOTE + 'After Undo on the toast: the toast is gone (using its action closes it), Command palette is back on ⌘⇧P with the Custom marker, and the row is again below the built-in rules. '
    'Undo saves the rule the reset replaced, as a normal edit does; nothing else is shown. If that save fails the page shows its field error under the search line, as for any failed save (not drawn). ' + CAP_ROW + SRC,
    full_stage(table(FILE_BEFORE, G_FULL)))
new_html['s-x-keys-reset-clash'] = frame(
    's-x-keys-reset-clash', 'Settings · Keybindings: Reset to default onto a key another rule uses',
    NOTE + 'Toggle sidebar had been moved to ⌘K, which was free while Command palette was on ⌘⇧P. Resetting Command palette puts it back on ⌘K, where Toggle sidebar, which applies anywhere, overlaps Command palette’s condition (since #1251 a rule with no condition overlaps every condition). '
    'As in s-x-keys-when a clash does not block: the reset applies, one amber banner appears above the table and the key caps of both rows turn amber. The banner names the rule with no condition first, as the app does, '
    'and says the key and the condition. The toast and its Undo still show; Undo puts Command palette back on ⌘⇧P and the banner clears by itself. Toggle sidebar keeps its Custom marker; Command palette has none. ' + CAP_ROW + SRC,
    full_stage(table(FILE_CLASH_AFTER, G_FULL, clash=('sidebar', 'palette')),
               warn_banner('Toggle sidebar and Command palette both use ⌘K when the terminal isn’t focused.'), TOAST_DONE))
new_html['s-x-keys-reset-narrow'] = frame(
    's-x-keys-reset-narrow', 'Settings · Keybindings: Reset to default in a narrow window',
    NOTE + 'The same menu in a 640 px window: the left bar is folded and the settings list is the row of names under the search field. The table keeps the page’s own track widths (Action and When keep a minimum, Shortcut 150 px, last column 72 px), '
    'so it fits at this width; narrower than about 590 px it scrolls sideways inside the page (kb-scroll), which is built and not drawn. '
    'The menu opens under the More button and is kept 8 px inside the window (Menu’s placed()), so it ends 8 px from the right edge. Nothing in the menu wraps. ' + CAP_ROW + SRC,
    narrow_stage(table(FILE_BEFORE, G_APP, more_on='palette'), menu(GEOM['nr'], GEOM['nt'], False, 'palette')))

assert len(new_html) == 6
for sid in NEW:
    h = new_html[sid]
    assert h.count('<div') == h.count('</div>') and h.count('<span') == h.count('</span>') and h.count('<main') == h.count('</main>'), sid
    assert not re.search(r'<(id|model)>', h), sid


# ---------------------------------------------------------------- place, TOC, count
def place(after_sid, sids):
    global out
    m = sec(out, after_sid)
    out = out[:m.end()] + ''.join('\n' + new_html[s] for s in sids) + out[m.end():]


TOC = {sid: re.search(r'<h2>(.*?)(<span class="sbb-label">|</h2>)', new_html[sid]).group(1) for sid in NEW}
link = lambda s: '<a href="#%s">%s</a>' % (s, TOC[s])


def toc_after(anchor_sid, sids):
    global out
    ms = re.findall(r'<a href="#%s">[^<]*</a>' % re.escape(anchor_sid), out)
    assert len(ms) == 1, anchor_sid
    k = out.index(ms[0]) + len(ms[0])
    out = out[:k] + ''.join(link(s) for s in sids) + out[k:]


place('s-x-keys-issues', NEW)
toc_after('s-x-keys-issues', NEW)
old_count = 'Sample data, not a real workspace. %d screens' % n_before
assert out.count(old_count) == 1
out = out.replace(old_count, 'Sample data, not a real workspace. %d screens' % (n_before + len(NEW)))

# ---------------------------------------------------------------- asserts
assert len(re.findall(r'<section id=', out)) == n_before + len(NEW)
ids_before = re.findall(r'<section id="([^"]+)"', src)
ids_after = re.findall(r'<section id="([^"]+)"', out)
assert [i for i in ids_after if i not in NEW] == ids_before, 'existing ids changed or moved'
assert ids_after.index('s-x-keys-reset-menu') == ids_after.index('s-x-keys-issues') + 1
for sid in NEW:
    s = sec(out, sid).group(0)
    assert s.count('<div') == s.count('</div>') and s.count('<span') == s.count('</span>'), sid
    assert ('href="#%s"' % sid) in out
    assert 'sbb-label">Planned</span>' in s and TOC[sid].endswith('(Planned)') and 'Planned, not built' in s and 'Source: web/src/features/settings/pages/Keybindings.tsx' in s, sid
    assert 'After the beta' not in s, sid
check = out
for sid in NEW:
    check = check.replace('\n' + sec(check, sid).group(0), '', 1)
    check = check.replace(link(sid), '', 1)
check = check.replace('%d screens' % (n_before + len(NEW)), '%d screens' % n_before, 1)
assert check == src, 'bytes outside the new frames changed'
if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
    print('wrote %s: %d frames added' % (OUT, len(NEW)))
else:
    open(PATH, 'w', encoding='utf-8').write(out)
    print('applied: %d frames added' % len(NEW))
