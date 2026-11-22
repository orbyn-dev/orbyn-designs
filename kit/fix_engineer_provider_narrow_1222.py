#!/usr/bin/env python3
"""Engineer page: the narrow provider list drawn as the app draws it below 900 px (orbyn-engineering origin/main e934c72e8, #1222; code decides).

What #1222 changed (web/src/features/settings/settingsDesign.css, ProviderTable.tsx, providerLabels.ts):
- the Providers table (`.set-tbl.prov`) is a container; at 900 px or less of its own width the Version cell is hidden in the header row and in every row, and the grid is
  `28px minmax(120px, 1fr) minmax(130px, auto) 60px 72px` (mark, name, Status, Edit, In use; 12 px gaps, 4 px row padding); above 900 px the six columns stay;
- Status wraps (`white-space: normal`, pills `max-width: 100%`) and is never clipped;
- an installed engine whose provider entry carries the can't-start label reads the warning pill "Can’t start" in Status (before Update and Ready), with no Ready, and the chip is not drawn a second time;
  a row with no engine behind it (plainRow, e.g. Antigravity) still draws it as a neutral dot pill. The app writes the label with the typographic apostrophe (providerLabels.ts: "Can’t start", U+2019).

Measured with the app's own CSS (tokens, base, pages, settingsDesign) in headless Chrome, a table 528 px wide (560 px window, sidebar closed, `.settings-body` padding 6 16 32 below 600 px): name column 182 px beside a single pill
(Status 130), 142 px beside Ready + Not verified (Status 170), 120 px beside three pills (Status 192); the row is 38 px tall with one short line, about 75 to 95 px with three pills and a sentence.

Narrow frames redrawn (table = header row without Version + the groups as row groups, a group's note as plain muted text, `.pad` side gutters 16 px so the table is 528 px, Update all above the info banner as Providers.tsx draws it):
provider-list-narrow, engine-acp-list-ready-narrow, engine-acp-list-failed-narrow (the Engine host rows below it are untouched), acp-status-list-not-installed-narrow, acp-status-list-signed-out-narrow.
Relabeled Planned -> Beta (every piece drawn is built): provider-list-narrow, engine-acp-list-ready-narrow, acp-status-list-not-installed-narrow, acp-status-list-signed-out-narrow.
engine-acp-list-failed-narrow stays Planned: its Engine host group draws ACP-family host rows the host does not run yet.
Wide frames (9): captions follow #1222 (the six columns hold above 900 px; below it Version is hidden); engine-acp-list-failed draws Codex with the warning pill Can’t start and no Ready;
provider-list moves Update all above the banner. The stage of the other seven is unchanged (asserted). The wide frames stay 1160 px wide to fit the page; the app hides Version at that width (table about 850 px), and the captions say the frames show a window about 50 px wider.

Idempotent: does nothing once applied. `--out PATH` writes to PATH and leaves the artifact alone. Counts asserted; the bytes outside the changed sections are asserted identical
(except the TOC suffix of the relabeled frames); ids, the section count and the TOC are otherwise unchanged."""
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


W = 'font-weight:400'
def dotpill(t): return '<span class="st " style="%s"><i class="sd"></i>%s</span>' % (W, t)
def ready(): return '<span class="st " style="%s"><svg class="ic sm" viewBox="0 0 24 24" aria-hidden="true" style="color:inherit"><path d="M20 6 9 17l-5-5"/></svg>Ready</span>' % W
def warn(t): return '<span class="st warn" style="%s;box-shadow:none">%s</span>' % (W, t)


MARK = 'e934c72e8, #1222'
if MARK in src:
    print('already applied: nothing to do')
    sys.exit(0)

COLS_WIDE = '28px minmax(0,1fr) 90px minmax(130px,auto) 60px 72px'
COLS = '28px minmax(120px,1fr) minmax(130px,auto) 60px 72px'  # the app's grid below 900 px: Version is gone
HEADER = ('<div class="tr h" style="grid-template-columns:%s"><span></span><span>Provider</span><span>Status</span><span></span>'
          '<span>In use <span style="display:inline-flex;vertical-align:middle;margin-left:4px"><span class="inh" title="Set for this project" aria-label="Set for this project">'
          '<svg class="ic sm"><use href="#i-layers"/></svg></span></span></span></div>') % COLS
NOTE_START = 'These start over ACP when Orbyn finds their program.'
PAD_OLD = '<div class="pad" style="gap:0px">'
PAD_NEW = '<div class="pad" style="gap:0px;padding:6px 16px 32px">'  # .settings-body padding below 600 px: 16 px gutters, the table is 528 px in a 560 px window

NARROW = ['provider-list-narrow', 'engine-acp-list-ready-narrow', 'engine-acp-list-failed-narrow', 'acp-status-list-not-installed-narrow', 'acp-status-list-signed-out-narrow']
BETA = ['provider-list-narrow', 'engine-acp-list-ready-narrow', 'acp-status-list-not-installed-narrow', 'acp-status-list-signed-out-narrow']  # Planned -> Beta
WIDE = ['provider-list', 'provider-list-more', 'provider-extras', 'engine-acp-list-ready', 'engine-acp-list-only-ready', 'engine-acp-list-signed-out',
        'engine-acp-list-not-installed', 'engine-acp-list-failed', 'acp-status-list-mixed']
HEIGHT = {'provider-list-narrow': 840, 'engine-acp-list-ready-narrow': 890, 'engine-acp-list-failed-narrow': 950,
          'acp-status-list-not-installed-narrow': 690, 'acp-status-list-signed-out-narrow': 1000}  # the content of each frame ends 15 to 25 px above its bottom edge


def narrow_row(row_html, counts):
    cells = top_children(inner_of(row_html))
    assert len(cells) == 4, len(cells)
    mark = re.search(r'<span class="pl"[^>]*>[^<]*</span>', cells[0]).group(0)
    name = inner_of(cells[1])
    chips = inner_of(cells[2])
    assert 'class="st' in chips, chips
    sw = cells[3]
    assert sw.count('class="tgl') == 1, sw
    on = 'tgl on' in sw
    if 'Can’t start' in chips and 'Ready' in chips:  # Codex under Found, can’t start: Status reads the can’t-start label before Ready; the chip is not drawn again
        assert chips == ready() + dotpill('Can’t start'), chips
        chips = warn('Can’t start')
        counts['cant_start'] += 1
    counts['rows'] += 1
    return ('<div class="tr" style="grid-template-columns:%s"><span>%s</span><span>%s</span><span style="display:flex;gap:6px;flex-wrap:wrap">%s</span><span></span>'
            '<span><span class="tgl%s"></span></span></div>') % (COLS, mark, name, chips, ' on' if on else '')


def rebuild_narrow(pad_inner, counts):
    kids = top_children(pad_inner)
    pre, update_all, groups, tail, cur = [], [], [], [], None
    for k in kids:
        if tail:
            tail.append(k)
            continue
        cls = (re.match(r'<div class="([^"]*)"', k) or [None, ''])[1]
        t = text_of(k)
        if cls == 'grp':
            if t.startswith('Engine host'):
                tail.append(k)
                continue
            cur = dict(head=k, note=None, rows=[])
            groups.append(cur)
        elif cls.startswith('banner'):
            if t.startswith(NOTE_START):
                cur['note'] = t
            else:
                assert t.startswith('Orbyn lists an engine'), t
                pre.append(k)
        elif k.startswith('<div style') and t == 'Update all':
            update_all.append(k)
        elif cls == 'tbl':
            for r in top_children(inner_of(k)):
                cur['rows'].append(narrow_row(r, counts))
        else:
            raise AssertionError(k[:80])
    parts = [HEADER]
    for g in groups:
        note = '<div class="t3" style="font-size:12px;line-height:1.45">%s</div>' % g['note'] if g['note'] else ''
        parts.append('<div>' + g['head'] + note + ''.join(g['rows']) + '</div>')
        counts['groups'] += 1
    return ''.join(update_all) + ''.join(pre) + '<div class="tbl">' + ''.join(parts) + '</div>' + ''.join(tail)


def redraw_narrow(sid, sec, counts):
    i = sec.find('<div class="pad"')
    depth = 0
    for m in re.finditer(r'<(/?)div([^>]*)>', sec[i:]):
        depth += -1 if m.group(1) else 1
        if depth == 0:
            end = i + m.end()
            break
    pad = sec[i:end]
    assert pad.startswith(PAD_OLD), sid
    inner = pad[len(PAD_OLD):pad.rfind('</div>')]
    out = sec[:i] + PAD_NEW + rebuild_narrow(inner, counts) + '</div>' + sec[end:]
    out, n = re.subn(r'(<div class="app uni has-side collapsed" style="width:560px;height:)[0-9]+px', r'\g<1>%dpx' % HEIGHT[sid], out, count=1)
    assert n == 1, sid
    return out


# ---- captions --------------------------------------------------------------------------------------------------------------------------------------------
OLD_NARROW_RE = re.compile(r' The arrangement is Planned, not built: the app’s row keeps its six-column grid at any width.*?The wide frames show the table as the app draws it\.')
NEW_NARROW = (' Table (ProviderTable.tsx, settingsDesign.css, providerLabels.ts; orbyn-engineering origin/main e934c72e8, #1222): the table is its own container, and at 900 px or less of its own width the Version column is hidden in the header row and in every row. '
              'What is left is the mark (28 px), the name (at least 120 px), Status (at least 130 px, as wide as its pills when there is room), Edit (60 px) and In use (72 px), with 12 px gaps. '
              'A 560 px window with the sidebar closed leaves the settings body 528 px wide (16 px side gutters below 600 px), so the table is 528 px, and measured with the app’s own CSS in headless Chrome the name column is 182 px beside one pill, '
              '142 px beside Ready and Not verified (Status 170 px) and 120 px beside three pills (Status 192 px); a row is 38 px tall with one short line and about 75 to 95 px with three pills and a sentence under the name. '
              'Status wraps its pills and a sign-in command onto further lines and never clips; the line under a name wraps in its column. Edit shows on a person-added instance only, so its 60 px is empty here. '
              'The In use switch is drawn on or off as in the wide frames, and a group’s note is plain muted text under its heading, as in the wide frames. The frame is drawn with the sidebar closed.')

TABLE_OLD_TAIL = ('The frame is the window with the sidebar closed, 1160 px wide: with the sidebar open the page is about 630 px and, measured with the app’s CSS in headless Chrome, a row with three pills leaves its sentence column 0 px '
                  '(about 190 px with the sidebar closed), because the grid keeps its six columns at any width (settingsDesign.css has no narrow rule for .set-tr, and the table has no overflow rule); the narrow frames are Planned for that reason.')
TABLE_NEW_TAIL = ('The frame is the window with the sidebar closed, drawn 1160 px wide to fit the page. The app keeps all six columns only while the table is wider than 900 px, which takes a window of about 1210 px or more with the sidebar closed: '
                  'at 1160 px the table is about 850 px (measured with the app’s CSS), so at exactly this width the app already hides the Version column, as it does at 560 px and with the sidebar open (orbyn-engineering #1222, settingsDesign.css; '
                  'provider-list-narrow draws that arrangement). This frame shows the six-column table of a window about 50 px wider than drawn.')
LABELS_OLD = 'the labels (Unmanaged, Not verified, Not found, Can’t start) are neutral pills with a dot;'
LABELS_NEW = ('the labels (Unmanaged, Not verified, Not found, and Can’t start on a row with no engine behind it) are neutral pills with a dot; on an installed engine Can’t start is the warning pill in the Status cell, '
              'before Update and Ready, and is drawn once (#1222);')
SHA_OLD, SHA_NEW = 'orbyn-engineering origin/main c6803dd72', 'orbyn-engineering origin/main e934c72e8'

CAPTION = {
    'provider-list-narrow': [
        ('Planned. In a window of 640 px', 'Beta. In a window of 560 px'),
        ('Rows keep their name, state labels and the In use switch on one line; descriptions wrap inside their column and nothing is cut: names wrap, labels never truncate.',
         'Each row keeps its name, its Status and the In use switch in their own columns; the line under a name wraps in its column, the Status pills wrap onto further lines and nothing is cut.'),
    ],
    'engine-acp-list-ready-narrow': [
        ('Planned. The ready list in a window of 560 px: the left bar and the category column are folded, rows keep name, labels and the In use switch, the line under a name wraps and nothing is cut.',
         'Beta. The ready list in a window of 560 px: the left bar and the category column are folded, rows keep name, Status and the In use switch, the line under a name wraps, the Status pills wrap and nothing is cut.'),
    ],
    'engine-acp-list-failed-narrow': [
        ('Planned. The failed list in a window of 560 px: the sentence under each engine wraps, the labels never truncate and Try again (the Planned engine host group) stays on its row.',
         'Planned, for the Engine host group only: its ACP-family rows are Planned (the host runs no ACP family yet; see enginehost-list), and the Providers table above it is built and drawn as the app draws it below 900 px. '
         'The failed list in a window of 560 px: the sentence under each engine wraps, the Status pills wrap and never clip, and Try again (the Planned engine host group) stays on its row.'),
        ('Codex’s row reads Ready beside Can’t start, as in engine-acp-list-failed.',
         'Codex’s row reads Can’t start, the warning pill, alone in Status with no Ready, as in engine-acp-list-failed (#1222).'),
    ],
    'acp-status-list-not-installed-narrow': [
        ('Planned. None of the six is found, in a window of 560 px:', 'Beta. None of the six is found, in a window of 560 px:'),
    ],
    'acp-status-list-signed-out-narrow': [
        ('Planned. The signed-out list in a window of 560 px, the six ACP engines only: the left bar and the category column are folded, the labels and the command sit under the sentence and nothing is cut.',
         'Beta. The signed-out list in a window of 560 px, the six ACP engines only: the left bar and the category column are folded, the Status column holds the Signed out pill, its command where there is one and the labels, wrapped, and nothing is cut.'),
        (' The frame stays Planned for the arrangement: the rows stack the labels under the sentence here, which the app does not do.', ''),
    ],
}
WIDE_FAILED_OLD = ' Codex’s row reads Ready beside Can’t start: the Status cell does not read the can’t-start label (ProviderTable.tsx), so the two show together.'
WIDE_FAILED_NEW = (' Codex’s row reads Can’t start, the warning pill, alone in the Status cell and no Ready: Status reads the can’t-start label before Update and Ready, and the chip is not drawn a second time (ProviderTable.tsx, orbyn-engineering #1222); '
                   'a row with no engine behind it, such as Antigravity in provider-list-more, still draws it as a neutral dot pill.')
# provider-list: Update all sits in the page's section bar, above the info banner (Providers.tsx)
UPDATE_ALL = '<div style="display:flex;justify-content:flex-end;padding:2px 0 0"><span class="ghost sm">Update all</span></div>'


def pad_bounds(sec):
    i = sec.find('<div class="pad"')
    depth = 0
    for m in re.finditer(r'<(/?)div([^>]*)>', sec[i:]):
        depth += -1 if m.group(1) else 1
        if depth == 0:
            return i, i + m.end()


ids = [m.group(1) for m in SEC_RE.finditer(src)]
n_sections = len(ids)
toc = re.findall(r'<a href="#[^"]+">[^<]*</a>', src)
changed, counts = {}, dict(rows=0, groups=0, cant_start=0)


def swap(m):
    sid, old = m.group(1), m.group(0)
    if sid in NARROW:
        new = redraw_narrow(sid, old, counts)
        new, n = OLD_NARROW_RE.subn(NEW_NARROW, new)
        assert n == 1, sid
        for a, b in CAPTION[sid]:
            assert new.count(a) == 1, (sid, a[:70])
            new = new.replace(a, b)
        if sid in BETA:
            h2 = re.search(r'<h2>.*?</h2>', new, re.S).group(0)
            assert h2.count('<span class="sbb-label">Planned</span>') == 1, sid
            new = new.replace(h2, h2.replace('<span class="sbb-label">Planned</span>', '<span class="sbb-label">Beta</span>'), 1)
        changed[sid] = old
        return new
    if sid in WIDE:
        new = old
        for a, b in ((TABLE_OLD_TAIL, TABLE_NEW_TAIL), (LABELS_OLD, LABELS_NEW), (SHA_OLD, SHA_NEW)):
            assert new.count(a) == 1, (sid, a[:60])
            new = new.replace(a, b)
        if sid == 'engine-acp-list-failed':
            assert new.count(WIDE_FAILED_OLD) == 1
            new = new.replace(WIDE_FAILED_OLD, WIDE_FAILED_NEW)
            old_chips = '<span style="display:flex;gap:6px;flex-wrap:wrap">%s%s</span>' % (ready(), dotpill('Can’t start'))
            assert new.count(old_chips) == 1, sid
            new = new.replace(old_chips, '<span style="display:flex;gap:6px;flex-wrap:wrap">%s</span>' % warn('Can’t start'))
            counts['cant_start'] += 1
        if sid == 'provider-list':
            assert new.count(UPDATE_ALL) == 1
            new = new.replace(UPDATE_ALL, '')
            i, _ = pad_bounds(new)
            tag_end = new.find('>', i) + 1
            new = new[:tag_end] + UPDATE_ALL + new[tag_end:]
        changed[sid] = old
        return new
    return old


out = SEC_RE.sub(swap, src)
assert set(changed) == set(NARROW) | set(WIDE), set(NARROW + WIDE) ^ set(changed)
assert len(changed) == 14 and counts == dict(rows=28, groups=8, cant_start=2), counts

# TOC: the four relabeled frames lose " (Planned)"
new_toc = list(toc)
for i, t in enumerate(toc):
    sid = re.match(r'<a href="#([^"]+)">', t).group(1)
    if sid in BETA:
        assert t.endswith(' (Planned)</a>'), sid
        new_toc[i] = t[:-len(' (Planned)</a>')] + '</a>'
for t_old, t_new in zip(toc, new_toc):
    if t_old != t_new:
        assert out.count(t_old) == 1, t_old
        out = out.replace(t_old, t_new, 1)


# ---- assertions ----
def strip(text):
    return SEC_RE.sub(lambda m: '<section id="%s"></section>' % m.group(1) if m.group(1) in changed else m.group(0), text)


toc_re = re.compile(r'<a href="#(%s)">[^<]*</a>' % '|'.join(BETA))
assert toc_re.sub('', strip(src)) == toc_re.sub('', strip(out)), 'bytes outside the changed sections'
assert [m.group(1) for m in SEC_RE.finditer(out)] == ids and len(re.findall(r'<section id=', out)) == n_sections
assert re.findall(r'<a href="#[^"]+">[^<]*</a>', out) == new_toc and len(new_toc) == len(toc)
H2 = re.compile(r'<h2>.*?</h2>', re.S)
for m in SEC_RE.finditer(out):
    sid = m.group(1)
    if sid in changed and sid not in BETA:
        assert H2.search(m.group(0)).group(0) == H2.search(changed[sid]).group(0), sid
    if sid in BETA:
        assert re.search(r'<h2>[^<]*<span class="sbb-label">Beta</span></h2>', m.group(0)), sid
STAGE = lambda t: t[t.find('<div class="stage">'):]
# the stage of a wide frame is unchanged except the two named edits
for sid in WIDE:
    o = STAGE(re.search(r'<section id="%s">.*?</section>' % sid, src, re.S).group(0))
    n = STAGE(re.search(r'<section id="%s">.*?</section>' % sid, out, re.S).group(0))
    assert (o == n) == (sid not in ('engine-acp-list-failed', 'provider-list')), sid
for sid in NARROW:
    sec = re.search(r'<section id="%s">(.*?)</section>' % sid, out, re.S).group(1)
    cap, stage = sec.split('<div class="stage">', 1)
    assert MARK in cap and 'six-column grid' not in cap and 'proposed arrangement' not in cap and 'proposal' not in cap.lower() and 'unchecked' not in cap.lower(), sid
    assert ('sbb-label">Planned</span></h2>' in cap) == (sid not in BETA), sid
    assert stage.count('grid-template-columns:' + COLS) >= 2 and COLS_WIDE not in stage and '>Version<' not in stage, sid
    assert 'Ready beside Can’t start' not in cap and 'class="st ok"' not in stage and '#i-check' not in stage and stage.count('>Open</span>') == 0, sid
    assert 'padding:6px 16px 32px' in stage
print('rows redrawn %d, groups %d, Can’t start warn pills %d; %d frames: %d narrow (%d Beta, %d Planned), %d wide' % (
    counts['rows'], counts['groups'], counts['cant_start'], len(changed), len(NARROW), len(BETA), len(NARROW) - len(BETA), len(WIDE)))
print('Beta:', ' '.join(BETA), '| Planned:', ' '.join(x for x in NARROW if x not in BETA))
if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
else:
    open(PATH, 'w', encoding='utf-8').write(out)
