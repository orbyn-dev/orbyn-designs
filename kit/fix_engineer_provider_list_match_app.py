#!/usr/bin/env python3
"""Engineer page: the provider list drawn as ProviderTable.tsx draws it (orbyn-engineering origin/main c6803dd72, code decides).

What the app draws (web/src/features/settings/providers/ProviderTable.tsx, providerLabels.ts, settingsDesign.css):
- one table, one header row (Provider, Version, Status, In use) and six columns: mark, name and line, Version, Status, Edit, In use (28px, 1fr, 90px, minmax(130px, auto), 60px, 72px);
  the groups are row groups inside the table, a group's note is plain muted text, not a banner;
- the name is weight 500; no Open button (the name and the row open the detail where there is one); Edit only on a person-added instance (none exists by default);
  the In use switch on every engine row (checked unless this project switched it off), none on a row with no engine behind it;
- a startable engine under Found on this computer or More engines is one whose In use switch is off (default: nothing is off, so it sits under In use);
- Ready is a neutral pill with a check icon (no dot, not green); Update X a neutral pill; Signed out a neutral pill with a dot, then the sign-in command; Start failed a warning
  pill without a dot; every label (Unmanaged, Not verified, Not found, Can't start) a neutral pill with a dot; Planned the outlined pill; pill text is weight 400;
- an ACP engine has no version (the probe sets none), so its Version cell is empty; the line under a name is the instance, who is signed in, and the note.

Wide frames (the table is redrawn in the app's six columns): provider-list, provider-list-more, provider-extras, engine-acp-list-ready, engine-acp-list-only-ready,
engine-acp-list-signed-out, engine-acp-list-not-installed, engine-acp-list-failed, acp-status-list-mixed.
Narrow frames (the app keeps its six-column grid at any width: no narrow rule for .set-tr; measured with the app's CSS, a row with three pills leaves the name column 0 px at 528 and 580 px):
provider-list-narrow, engine-acp-list-ready-narrow, engine-acp-list-failed-narrow, acp-status-list-not-installed-narrow become Planned (the stacked arrangement is a proposal, not built);
acp-status-list-signed-out-narrow was Planned already. Their rows take the app's pill looks, name weight and the In use switch; no other change to their arrangement.

Idempotent: does nothing once applied. `--out PATH` writes to PATH and leaves the artifact alone. Counts asserted; the bytes outside the changed sections are asserted identical;
ids and the section count are unchanged; the only h2 and TOC changes are the four relabels to Planned."""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None
src = open(PATH, encoding='utf-8').read()

SEC_RE = re.compile(r'<section id="([^"]+)">(.*?)</section>', re.S)
VOID = {'br', 'img', 'input', 'hr', 'meta', 'link', 'path', 'use'}
TAG_RE = re.compile(r'<(/?)([a-zA-Z0-9]+)([^>]*?)(/?)>')


def top_children(frag):
    out, depth, start = [], 0, None
    for m in TAG_RE.finditer(frag):
        close, tag, _, selfc = m.groups()
        if tag in VOID or selfc:
            if depth == 0:
                out.append(frag[m.start():m.end()])
            continue
        if not close:
            if depth == 0:
                start = m.start()
            depth += 1
        else:
            depth -= 1
            if depth == 0:
                out.append(frag[start:m.end()])
    return out


def inner_of(el):
    return el[el.find('>') + 1:el.rfind('</')]


def text_of(el):
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', el)).strip()


# ---- the pills, as .set-pill draws them (text weight 400) --------------------------------------------------------------------------------------------------
W = 'font-weight:400'
def dotpill(t): return '<span class="st " style="%s"><i class="sd"></i>%s</span>' % (W, t)
def ready(): return '<span class="st " style="%s"><svg class="ic sm" viewBox="0 0 24 24" aria-hidden="true" style="color:inherit"><path d="M20 6 9 17l-5-5"/></svg>Ready</span>' % W
def update(t): return '<span class="st " style="%s">%s</span>' % (W, t)
def warn(t): return '<span class="st warn" style="%s;box-shadow:none">%s</span>' % (W, t)
def planned(t): return '<span class="st planned" style="%s">%s</span>' % (W, t)

CHIP_RE = re.compile(r'<span class="(st|mono)([^"]*)"([^>]*)>(<i class="sd"></i>)?([^<]*)</span>')


def new_chip(m):
    kind, cls, attrs, dot, text = m.groups()
    if kind == 'mono':
        return m.group(0)
    cls = cls.strip()
    if cls == 'ok':
        assert text == 'Ready', text
        return ready()
    if cls == 'info':
        assert text.startswith('Update '), text
        return update(text)
    if cls == 'warn':
        assert text in ('Start failed', 'Not found'), text
        return warn(text) if text == 'Start failed' else dotpill(text)
    if cls == 'planned':
        return planned(text)
    assert cls == '' and dot, (cls, text)
    assert text in ('Unmanaged', 'Not verified', 'Can’t start', 'Not found', 'Signed out', 'Limited support'), text
    return dotpill(text)


def restyle_chips(html):
    return CHIP_RE.sub(new_chip, html)


# ---- rows ---------------------------------------------------------------------------------------------------------------------------------------------------
COLS = '28px minmax(0,1fr) 90px minmax(130px,auto) 60px 72px'
ROW_RE = re.compile(r'<div class="tr" style="grid-template-columns:[^"]*">(.*?)</div>(?=<div class="tr"|$)', re.S)
PLAIN = {'Antigravity', 'Grok Build', 'Pi', 'Muse Code', 'ZCode'}  # rows with no engine behind them: only their words (plainRow)
ACCOUNT = {'Claude Code': 'sam@example.com', 'Codex': 'Signed in'}


def parse_row(html):
    cells = top_children(html)
    assert len(cells) in (3, 4), len(cells)
    mark = cells[0]
    name_html = inner_of(cells[1])
    name = text_of(re.match(r'<b[^>]*>(.*?)</b>', name_html).group(1))
    sm = re.search(r'<small[^>]*>(.*?)</small>', name_html)
    sub = sm.group(1) if sm else None
    chips = inner_of(cells[2])
    button = text_of(cells[3]) if len(cells) == 4 else ''
    return dict(mark=mark, name=name, sub=sub, chips=chips, button=button, chips_open=cells[2][:cells[2].find('>') + 1])


def version_and_line(r):
    """The version moves to its own column; the line keeps who is signed in or the note."""
    ver, sub = '', r['sub']
    if r['name'] in PLAIN:
        return ver, sub
    if sub is not None:
        m = re.match(r'^(\d[\d.]*)(?: · (.*))?$', sub)
        if m:
            ver, rest = m.group(1), m.group(2)
            if rest is None or rest.endswith('is available'):
                sub = ACCOUNT.get(r['name'])
            else:
                assert rest == 'Not signed in', rest
                sub = rest
    if r['name'] == 'Codex' and not ver and 'Not found' not in r['chips']:
        ver = '0.166.0'  # an installed Codex: its version is in the Version column
    return ver, sub


def wide_row(r, switch):
    ver, sub = version_and_line(r)
    chips = restyle_chips(r['chips'])
    if r['name'] == 'Codex' and 'Can’t start' in chips and 'Ready' not in chips:
        chips = ready() + chips  # Status reads Ready for an installed engine with no issue; the can't-start label follows (ProviderTable.tsx: Status, Labels)
    name = '<b style="font-weight:500;color:var(--t1)">%s</b>' % r['name'] + ('<br><small class="t3" style="font-size:12px">%s</small>' % sub if sub else '')
    sw = '' if switch is None else '<span class="tgl%s"></span>' % (' on' if switch else '')
    return ('<div class="tr" style="grid-template-columns:%s"><span>%s</span><span>%s</span><span>%s</span><span style="display:flex;gap:6px;flex-wrap:wrap">%s</span>'
            '<span></span><span>%s</span></div>') % (COLS, r['mark'], name, '<span class="t3">%s</span>' % ver if ver else '', chips, sw)


HEADER = ('<div class="tr h" style="grid-template-columns:%s"><span></span><span>Provider</span><span>Version</span><span>Status</span><span></span>'
          '<span>In use <span style="display:inline-flex;vertical-align:middle;margin-left:4px"><span class="inh" title="Set for this project" aria-label="Set for this project">'
          '<svg class="ic sm"><use href="#i-layers"/></svg></span></span></span></div>') % COLS
GROUPS = {'In use': True, 'Found on this computer': False, 'More engines': False, 'Found, can’t start': True, 'Not found': True, 'Not built yet': None, 'ACP engines': False}
NOTE_START = 'These start over ACP when Orbyn finds their program.'
MORE_NOTE = 'These start over ACP when Orbyn finds their program. Each was tried so far with a test agent, so launch, models and approvals are not verified.'


def switch_for(group, name):
    if name in PLAIN:
        return None
    return GROUPS[group]


def rows_of(tbl):
    inner = inner_of(tbl)
    out = [m.group(1) for m in ROW_RE.finditer(inner)]
    assert len(out) == inner.count('<div class="tr"'), 'row count'
    return [parse_row(x) for x in out]


def region(kids):
    """The run of children that is the provider table: groups, the More engines note, the tables, the Update all button."""
    def ok(k):
        cls = re.match(r'<div class="([^"]*)"', k)
        cls = cls.group(1) if cls else ''
        if cls == 'grp':
            return text_of(k) in GROUPS
        if cls.startswith('banner'):
            return text_of(k).startswith(NOTE_START)
        return cls == 'tbl' or (k.startswith('<div style') and text_of(k) == 'Update all')
    first = next(i for i, k in enumerate(kids) if ok(k))
    last = first
    while last < len(kids) and ok(kids[last]):
        last += 1
    return first, last


def rebuild_wide(pad_inner, header, counts):
    kids = top_children(pad_inner)
    a, b = region(kids)
    update_all = [k for k in kids[a:b] if k.startswith('<div style')]
    groups, cur = [], None
    for k in kids[a:b]:
        if k.startswith('<div style'):
            continue
        cls = re.match(r'<div class="([^"]*)"', k).group(1)
        if cls == 'grp':
            cur = dict(name=text_of(k), note=None, rows=[], style=k)
            if cur['name'] == 'ACP engines':  # the app has no such heading: these rows are its More engines
                cur.update(name='More engines', note=MORE_NOTE, style='<div class="grp" style="padding:18px 0 4px">More engines</div>')
            groups.append(cur)
        elif cls.startswith('banner'):
            if cur is None:  # a scrolled frame: the heading is above the frame
                cur = dict(name='More engines', note=None, rows=[], style=None)
                groups.append(cur)
            cur['note'] = text_of(k)
        else:
            if cur is None:
                cur = dict(name='More engines', note=None, rows=[], style=None)
                groups.append(cur)
            for r in rows_of(k):
                cur['rows'].append(wide_row(r, switch_for(cur['name'], r['name'])))
                counts['rows'] += 1
    parts = [HEADER] if header else []
    for g in groups:
        part = ''
        if g['style']:
            part += g['style']
        if g['note']:
            part += '<div class="t3" style="font-size:12px;line-height:1.45">%s</div>' % g['note']
        parts.append('<div>' + part + ''.join(g['rows']) + '</div>')
        counts['groups'] += 1
    table = '<div class="tbl">' + ''.join(parts) + '</div>'
    return ''.join(kids[:a]) + ''.join(update_all) + table + ''.join(kids[b:])


# ---- narrow (Planned) frames: the rows take the app's looks, the arrangement stays ---------------------------------------------------------------------------
def rebuild_narrow(pad_inner, counts):
    kids = top_children(pad_inner)
    a, b = region(kids)
    out = []
    for k in kids[a:b]:
        cls = re.match(r'<div class="([^"]*)"', k)
        if not (cls and cls.group(1) == 'tbl'):
            out.append(k)
            continue
        group = 'In use'
        # the group of this table is the heading before it
        j = kids.index(k)
        for p in range(j - 1, a - 1, -1):
            if re.match(r'<div class="grp"', kids[p]):
                group = text_of(kids[p])
                break
        else:
            group = 'More engines'
        rows = []
        for m in ROW_RE.finditer(inner_of(k)):
            rm = re.match(r'<div class="tr" style="grid-template-columns:([^"]*)">', m.group(0))
            r = parse_row(m.group(1))
            sw = switch_for(group, r['name'])
            ver, sub = version_and_line(r)
            name = '<b style="font-weight:500;color:var(--t1)">%s</b>' % r['name'] + ('<br><small class="t3" style="font-size:12px">%s</small>' % sub if sub else '')
            chips = restyle_chips(r['chips'])
            if r['name'] == 'Codex' and 'Can’t start' in chips and 'Ready' not in chips:
                chips = ready() + chips
            cells = top_children(m.group(1))
            stacked = len(cells) == 3
            swcell = '<span>%s</span>' % ('' if sw is None else '<span class="tgl%s"></span>' % (' on' if sw else ''))
            chips_span = r['chips_open'] + chips + '</span>'
            if stacked:
                swcell = '<span style="grid-row:1;grid-column:3">%s</span>' % ('' if sw is None else '<span class="tgl%s"></span>' % (' on' if sw else ''))
                rows.append('<div class="tr" style="grid-template-columns:28px minmax(0,1fr) auto"><span>%s</span><span>%s</span>%s%s</div>' % (r['mark'], name, chips_span, swcell))
            else:
                rows.append('<div class="tr" style="grid-template-columns:%s"><span>%s</span><span>%s</span>%s%s</div>' % (rm.group(1), r['mark'], name, chips_span, swcell))
            counts['rows'] += 1
        out.append('<div class="tbl">' + ''.join(rows) + '</div>')
    return ''.join(kids[:a]) + ''.join(out) + ''.join(kids[b:])


FRAME_W = 1160
WIDE = {  # frame id: header row drawn (a scrolled frame has scrolled it away)
    'provider-list': True, 'provider-list-more': False, 'provider-extras': False, 'engine-acp-list-ready': True, 'engine-acp-list-only-ready': True,
    'engine-acp-list-signed-out': True, 'engine-acp-list-not-installed': True, 'engine-acp-list-failed': True, 'acp-status-list-mixed': True,
}
NARROW = ['provider-list-narrow', 'engine-acp-list-ready-narrow', 'engine-acp-list-failed-narrow', 'acp-status-list-not-installed-narrow', 'acp-status-list-signed-out-narrow']
RELABEL = ['provider-list-narrow', 'engine-acp-list-ready-narrow', 'engine-acp-list-failed-narrow', 'acp-status-list-not-installed-narrow']


def redraw(sid, sec, counts):
    i = sec.find('<div class="pad"')
    assert i >= 0, sid
    depth = 0
    for m in re.finditer(r'<(/?)div([^>]*)>', sec[i:]):
        depth += -1 if m.group(1) else 1
        if depth == 0:
            end = i + m.end()
            break
    pad = sec[i:end]
    open_tag = pad[:pad.find('>') + 1]
    inner = pad[len(open_tag):pad.rfind('</div>')]
    new_inner = rebuild_wide(inner, WIDE[sid], counts) if sid in WIDE else rebuild_narrow(inner, counts)
    out = sec[:i] + open_tag + new_inner + '</div>' + sec[end:]
    if sid == 'engine-acp-list-only-ready':  # the app's top note is the info banner (SettingsBanner tone info); this frame drew it grey
        assert out.count('<div class="banner " style="margin:6px 0">') == 1
        out = out.replace('<div class="banner " style="margin:6px 0">', '<div class="banner info" style="margin:6px 0">')
    if sid in WIDE:
        # The app's six columns need room: with the sidebar open the page is about 630 px wide at 1168 px and the sentence column of a three-pill row measures 0 px (module note).
        # The wide frames show the window with the sidebar closed, as the narrow frames already do, so the page keeps the full 1160 px.
        out, n = re.subn(r'<div class="app uni has-side" style="(?:width:[0-9]+px;)?height:', '<div class="app uni has-side collapsed" style="width:%dpx;height:' % FRAME_W, out, count=1)
        assert n == 1, sid
        out, n = re.subn(r'(<div class="tb">.*?)aria-label="Hide sidebar"', r'\1aria-label="Show sidebar"', out, count=1, flags=re.S)
        assert n == 1, sid
        out, n = re.subn(r'<div class="ebody" style="grid-template-columns:224px minmax\(0,1fr\)"><aside class="side">.*?</aside>', '<div class="ebody" style="grid-template-columns:minmax(0,1fr)">', out, count=1, flags=re.S)
        assert n == 1, sid
    return out


ids = [m.group(1) for m in SEC_RE.finditer(src)]
n_sections = len(re.findall(r'<section id=', src))
assert n_sections == len(ids) == 1581, (n_sections, len(ids))
toc = re.findall(r'<a href="#[^"]+">[^<]*</a>', src)
MARK = 'Table (ProviderTable.tsx, settingsDesign.css, providerLabels.ts; orbyn-engineering origin/main c6803dd72)'
if MARK in src:
    print('already applied: nothing to do')
    sys.exit(0)

TABLE = (' ' + MARK + ': one table with one header row and six columns, the mark, Provider (the name in weight 500, its line under it), Version, Status, Edit and In use; each row is its own grid, so the Status column starts where its pills need it. '
         'Ready is a neutral pill with a check icon (not green, no dot); Update 2.1.319 is a neutral pill; the labels (Unmanaged, Not verified, Not found, Can’t start) are neutral pills with a dot; Signed out is a neutral dot pill with its command beside it; '
         'Start failed is the warning pill, no dot; Planned is the outlined pill; the pill text is weight 400. There is no Open button: the name and the row open the detail where there is one. '
         'Edit shows on a person-added provider instance only, so none shows here. The In use switch is on every engine row, on unless this project switched the engine off; a startable engine under Found on this computer or More engines is one that is switched off '
         '(drawn off here), and switched on it sits under In use (the default: nothing is switched off). A row with no engine behind it (not built, refused, an app that cannot start) is only its words: no switch. '
         'A group’s note is muted text under its heading, not a banner. An ACP engine has no version (the probe sets none), so its Version cell is empty. '
         'The frame is the window with the sidebar closed, 1160 px wide: with the sidebar open the page is about 630 px and, measured with the app’s CSS in headless Chrome, a row with three pills leaves its sentence column 0 px (about 190 px with the sidebar closed), '
         'because the grid keeps its six columns at any width (settingsDesign.css has no narrow rule for .set-tr, and the table has no overflow rule); the narrow frames are Planned for that reason.')
TABLE_SCROLLED = ' The frame is scrolled, so the column headers and the first groups are above it.'
NARROW_TXT = (' The arrangement is Planned, not built: the app’s row keeps its six-column grid at any width (settingsDesign.css has no narrow rule for .set-tr and the table has no overflow rule, so nothing scrolls or stacks). '
          'Measured with the app’s CSS in headless Chrome (system font), at 528 and 580 px a row with three pills leaves its name column 0 px and the sentence runs several lines tall, and a row with a single pill leaves it 24 px at 528 px. '
          'This frame is the proposed arrangement: the Version column (empty for an ACP engine) and Edit are left out and the In use switch stays at the row’s end, drawn on or off as in the wide frames; the pills, the name weight and the switch are the app’s (ProviderTable.tsx, orbyn-engineering c6803dd72). '
          'The wide frames show the table as the app draws it.')
ACP_SIGNED = ('an ACP engine reads Ready, with Not verified beside it when it was only tried with a test agent, until a start fails: a start issue of kind signed_out sets Signed out, once, with the sign-in command when it has one, '
              'and one of kind failed sets Start failed in place of Ready (orbyn-engineering #1187, #1201; engine-acp-list-signed-out, engine-acp-list-failed).')
STATUS_ORDER = 'A row shows one status: Start failed, else Signed out, else Update with the newer version, else Ready; a row with an update available does not also say Ready.'
OLD_STATUS = 'A row shows one state: Signed out, else Update with the newer version, else Ready; a row with an update available does not also say Ready.'
OLD_NEVER = ('An ACP engine never reads Signed out here: the list sets that only for an engine whose sign-in state is signed out, and an ACP engine has none (its sign-in is its own, asked when a run fails with kind auth). '
             'It reads Ready, and Not verified beside it when it was only tried with a test agent.')
NEW_NEVER = 'Without a start issue ' + ACP_SIGNED[0].lower() + ACP_SIGNED[1:]
NEW_NEVER = NEW_NEVER.replace('Without a start issue an ACP', 'Without a start issue an ACP')

PROVIDER_LIST_COMMON = [
    ('Open shows only on Claude Code, Codex and OpenCode: the other engines have no detail page in the beta.',
     'There is no Open button: the name opens the detail page on Claude Code, Codex and OpenCode only, the other engines have none in the beta.'),
    (OLD_STATUS, STATUS_ORDER),
    (OLD_NEVER, NEW_NEVER),
    ('Engines that are not found do not appear, except where a different program with the same name was found and refused (see the end of the list).',
     'A registered engine whose program is not found sits under Not found with that label alone (engine-acp-list-not-installed), and where a different program with the same name was found and refused its row says so (see the end of the list).'),
]

# frame id: (header drawn, [(old, new)], appended text)
CAPTION = {
    'provider-list': (PROVIDER_LIST_COMMON, TABLE),
    'provider-list-more': ([
        ('None of these rows has an Open button: nothing opens. Not-built rows have no action at all. Kimi Code is an ACP engine, so it reads Ready (it starts) beside Not verified; no ACP row reads Signed out.',
         'No name here opens: none of these rows has a detail page. Not-built rows are only their words, with no In use switch and no action. Kimi Code is an ACP engine, so it reads Ready (it starts) beside Not verified; '
         'it would read Signed out only after a start issue of kind signed_out (orbyn-engineering #1187, #1201: engine-acp-list-signed-out).')], TABLE + TABLE_SCROLLED),
    'provider-extras': ([
        ('These rows have no Open button: they have no detail page in the beta.', 'No name here opens: these engines have no detail page in the beta.'),
        ('so each reads Ready (it starts) beside Not verified; none reads Signed out.',
         'so each reads Ready (it starts) beside Not verified; none has a start issue here, so neither Signed out nor Start failed shows (engine-acp-list-signed-out, engine-acp-list-failed).')], TABLE + TABLE_SCROLLED),
    'provider-list-narrow': ([
        ('In a window of 640 px', 'Planned. In a window of 640 px'),
        ('Rows keep their name, state labels and action on one line; descriptions wrap inside their column and nothing is cut: names wrap, labels never truncate.',
         'Rows keep their name, state labels and the In use switch on one line; descriptions wrap inside their column and nothing is cut: names wrap, labels never truncate.'),
        ('Only Claude Code, Codex and OpenCode have an Open button.', 'Only Claude Code, Codex and OpenCode open a detail page, from the name: there is no Open button.'),
    ] + PROVIDER_LIST_COMMON[1:3], NARROW_TXT),
    'engine-acp-list-ready': ([
        ('Codex is In use with Ready and Open (Codex has a detail page).',
         'Codex is In use with Ready and its version in the Version column (Codex has a detail page: it opens from its name, there is no Open button).'),
        ('No Open: only Claude Code, Codex and OpenCode have a detail page.', 'No ACP name opens: only Claude Code, Codex and OpenCode have a detail page.')], TABLE),
    'engine-acp-list-only-ready': ([
        ('No Open: an ACP engine has no detail page yet.', 'No name opens: an ACP engine has no detail page yet.'),
        ('Only the ACP engines: Ready, Not verified and Unmanaged,', 'Only the six ACP engines, the app’s More engines group without the rows around it: Ready, Not verified and Unmanaged,')], TABLE),
    'engine-acp-list-signed-out': ([], TABLE + ' Codex’s line reads Not signed in and its version has its own column.'),
    'engine-acp-list-not-installed': ([
        ('with that label alone; the ACP rows read via ACP and have no Open. Codex keeps Open: its detail page carries the install page.',
         'with that label alone (a neutral dot pill, the Status cell stays empty); the ACP rows read via ACP and their names do not open. Codex opens from its name: its detail page carries the install page.')], TABLE +
        ' The In use switches are on: they are on for every engine this project has not switched off, found or not.'),
    'engine-acp-list-failed': ([
        ('and the engine stays in its group (here More engines);', 'and the engine stays in its group (here More engines, where its In use switch is off; switched on it sits under In use);')],
        TABLE + ' Codex’s row reads Ready beside Can’t start: the Status cell does not read the can’t-start label (ProviderTable.tsx), so the two show together.'),
    'acp-status-list-mixed': ([], TABLE + ' GLM, not found, sits under Not found with its switch on.'),
    'engine-acp-list-ready-narrow': ([
        ('Beta. The ready list in a window of 560 px: the left bar and the category column are folded, rows keep name, labels and action,',
         'Planned. The ready list in a window of 560 px: the left bar and the category column are folded, rows keep name, labels and the In use switch,')], NARROW_TXT),
    'engine-acp-list-failed-narrow': ([
        ('Beta. The failed list in a window of 560 px: the sentence under each engine wraps, the labels never truncate and Try again stays on its row.',
         'Planned. The failed list in a window of 560 px: the sentence under each engine wraps, the labels never truncate and Try again (the Planned engine host group) stays on its row.')],
        NARROW_TXT + ' Codex’s row reads Ready beside Can’t start, as in engine-acp-list-failed.'),
    'acp-status-list-not-installed-narrow': ([
        ('Beta. None of the six is found, in a window of 560 px:', 'Planned. None of the six is found, in a window of 560 px:'),
        ('with no Open and no install page', 'with names that do not open and no install page')], NARROW_TXT),
    'acp-status-list-signed-out-narrow': ([
        ('the labels and the command stay at the row’s right end and nothing is cut.', 'the labels and the command sit under the sentence and nothing is cut.'),
        ('The frame stays Planned for the arrangement: the rows stack the labels under the sentence here, which was not checked against the app at 560 px (the app’s row has no narrow rule in settingsDesign.css: it keeps its six columns, so this stacked arrangement is not what the code draws).',
         'The frame stays Planned for the arrangement: the rows stack the labels under the sentence here, which the app does not do.')], NARROW_TXT),
}
assert set(CAPTION) == set(WIDE) | set(NARROW), set(WIDE) | set(NARROW) ^ set(CAPTION)

H2_LABEL = re.compile(r'(<h2>)(.*?)(<span class="sbb-label">Beta</span>)?(</h2>)', re.S)
changed, pictures, counts = {}, set(), dict(rows=0, groups=0)


def retitle(sid, sec):
    """The four narrow frames that were Beta (or unlabeled) become Planned: the h2 label here, the TOC line below."""
    m = re.search(r'<h2>(.*?)</h2>', sec, re.S)
    h2 = m.group(0)
    if sid == 'acp-status-list-signed-out-narrow':
        return sec
    new = re.sub(r'<span class="sbb-label">Beta</span>', '<span class="sbb-label">Planned</span>', h2) if 'sbb-label' in h2 else h2[:-5] + '<span class="sbb-label">Planned</span></h2>'
    assert new != h2 and new.count('sbb-label">Planned') == 1, sid
    return sec.replace(h2, new, 1)


def swap(m):
    sid, old = m.group(1), m.group(0)
    if sid not in CAPTION:
        return old
    new = redraw(sid, old, counts)
    pairs, extra = CAPTION[sid]
    for a, b in pairs:
        assert new.count(a) == 1, (sid, a[:60])
        new = new.replace(a, b)
    new = new.replace('</p><div class="stage">', extra + '</p><div class="stage">', 1)
    assert extra in new, sid
    if sid in RELABEL:
        new = retitle(sid, new)
    changed[sid] = old
    return new


out = SEC_RE.sub(swap, src)
assert set(changed) == set(CAPTION), set(CAPTION) - set(changed)
assert len(changed) == 14 and counts == dict(rows=87, groups=18), (len(changed), counts)

# TOC: only the four relabeled frames gain " (Planned)"
new_toc = list(toc)
for i, t in enumerate(toc):
    sid = re.match(r'<a href="#([^"]+)">', t).group(1)
    if sid in RELABEL:
        assert not t.endswith('(Planned)</a>'), sid
        new_toc[i] = t[:-4] + ' (Planned)</a>'
for t_old, t_new in zip(toc, new_toc):
    if t_old != t_new:
        assert out.count(t_old) == 1, t_old
        out = out.replace(t_old, t_new, 1)

# ---- assertions ----
def strip(text):
    return SEC_RE.sub(lambda m: '<section id="%s"></section>' % m.group(1) if m.group(1) in changed else m.group(0), text)


# the bytes outside the changed sections: identical except the four TOC lines
toc_re = re.compile(r'<a href="#(%s)">[^<]*</a>' % '|'.join(RELABEL))
assert toc_re.sub('', strip(src)) == toc_re.sub('', strip(out))
assert [m.group(1) for m in SEC_RE.finditer(out)] == ids and len(re.findall(r'<section id=', out)) == n_sections == 1581
assert re.findall(r'<a href="#[^"]+">[^<]*</a>', out) == new_toc
assert len(re.findall(r'<a href="#[^"]+">[^<]*</a>', out)) == len(toc)
for m in SEC_RE.finditer(out):
    if m.group(1) in changed and m.group(1) not in RELABEL:  # every other h2, title and label, untouched
        assert re.search(r'<h2>.*?</h2>', m.group(0), re.S).group(0) == re.search(r'<h2>.*?</h2>', changed[m.group(1)], re.S).group(0), m.group(1)
for sid in RELABEL:
    sec = re.search(r'<section id="%s">(.*?)</section>' % sid, out, re.S).group(1)
    assert re.search(r'<h2>.*?<span class="sbb-label">Planned</span></h2>', sec, re.S) and 'sbb-label">Beta' not in sec.split('<div class="stage">')[0], sid
# stale phrases gone from the changed captions
for m in SEC_RE.finditer(out):
    if m.group(1) in changed:
        cap = m.group(2).split('<div class="stage">')[0]
        for stale in ('never reads Signed out', 'no ACP row reads Signed out', 'none reads Signed out', 'Open shows only', 'ghost sm" role="button">Open', 'has no Open', 'No Open'):
            assert stale not in cap, (m.group(1), stale)
        stage = m.group(2)[len(cap):]
        assert 'class="st ok"' not in stage and '#i-check' not in stage, m.group(1)  # no green Ready, no checkbox glyph
        assert stage.count('>Open</span>') == 0, m.group(1)
# the six columns: every wide row has them
for sid in WIDE:
    sec = re.search(r'<section id="%s">(.*?)</section>' % sid, out, re.S).group(1)
    stage = sec[sec.find('<div class="stage">'):]
    assert stage.count('grid-template-columns:' + COLS) >= 2, sid
print('rows redrawn %d, groups %d; %d frames: %d wide, %d narrow (%d relabeled Planned)' % (counts['rows'], counts['groups'], len(changed), len(WIDE), len(NARROW), len(RELABEL)))
print('wide (Beta, unlabeled built frames):', ' '.join(WIDE))
print('narrow:', ' '.join(NARROW))
if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
else:
    open(PATH, 'w', encoding='utf-8').write(out)
