#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 270: classes-readonly-checkout is Planned, and the stale "Reassign is
Planned" sentences take the built card menu.

Every changed caption takes the pin "Pass 270 (app origin/main 41f0a5b5f)",
appended once at the end. Every target frame is read before it is touched; a
missing exact string prints the caption and exits 1, and nothing is written.
artifacts/crew-designs.html and artifacts/engineer-designs.html are written;
artifacts/engineer-designs-2.html is only read.

A. crew page, classes-readonly-checkout: Beta -> Planned, as classes-readonly.
   It draws the same banner, and the banner is held back by a label bug that
   Engineering 1 is fixing: the service labels a project read by the checkout's
   folder name, the web compares that label with the thread's worktree branch
   and finds the owner thread by branch === label, and the tests use a label
   the service never sends. The caption opens "Planned: built and tested with
   a mock label (...)", keeps the rest, and ends with "flips when that is
   fixed". The h2 and the table-of-contents link take "(Planned)".

B. Stale Reassign sentences. App pull requests #2174 and #2176 built the card
   menu "Start on <engine>" on a task that could not start (frame
   crew-board-reassign-menu); a pointer drag is not built (crew-board-drag,
   Planned). Only plainly stale caption sentences change; no label changes; no
   stage changes (no frame here draws the old menu entry on a card that could
   not start: crew-write-remote draws it on a running task, the others draw
   Map nodes, the Map banner, hover buttons or the route-card design).
   crew-map-list is read and not edited: the Map's own menu is still inert
   (web/src/features/crew/map/MapView.tsx inert("Reassign engine", AFTER);
   map.test.tsx "Reassign engine Planned").
   crew page: crew-decisions, crew-node-states, crew-node-stuck, crew-map-problems,
   crew-map-offline, crew-map-signedout, crew-write-remote, crew-card,
   crew-board-narrow-panel, crew-card-reassign. Page 1: summary-crew-stale.

--out-crew PATH and --out-page1 PATH read and write those working copies
instead of the artifacts; --out-page2 PATH reads a copy of page 2 (it must
match the artifact). --dry-run exercises every assertion and writes nothing. A
second run prints "already applied" and writes nothing. If an exact string is
missing, the caption is printed and the exit status is 1.

Checks: page 1 and page 2 are balanced; duplicate ids stay the pre-existing
ones; the crew page's whole-document imbalance is unchanged; section ids keep
their order; bytes outside the edited captions, h2 and toc link are proved
unchanged by reverting the replacements in memory. Page 1 size guard: fail at
>= 16,600,000 bytes, warn above 16,500,000.
"""
import hashlib
import os
import re
import sys
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ARTIFACTS = os.path.join(ROOT, 'artifacts')
PAGE1 = os.path.join(ARTIFACTS, 'engineer-designs.html')
PAGE2 = os.path.join(ARTIFACTS, 'engineer-designs-2.html')
CREW = os.path.join(ARTIFACTS, 'crew-designs.html')

PIN = 'Pass 270 (app origin/main 41f0a5b5f)'
PIN_SENTENCE = ' ' + PIN + '.'
LSQ, RSQ, LDQ, RDQ = '‘', '’', '“', '”'

PAGE1_SIZE_LIMIT = 16_600_000
PAGE1_SIZE_WARN = 16_500_000
PAGE2_LIMIT = 1_000_000
EXPECTED_P1_SECTIONS = 1733
EXPECTED_P2_SECTIONS = 39
EXPECTED_CREW_SECTIONS = 663
PAGE1_DUP_IDS = {'merge-strip-hint': 11, 'pf-plan': 12}
LABEL_PLANNED = '<span class="sbb-label">Planned</span>'
LABEL_BETA = '<span class="sbb-label">Beta</span>'

CK_ID = 'classes-readonly-checkout'
CK_H2_OLD = 'Path classes: read-only in the checkout'
CK_H2 = CK_H2_OLD + ' (Planned)'

assert PIN == 'Pass 270 (app origin/main 41f0a5b5f)' and PIN.endswith(')')

# Reusable pieces of the new sentences.
START = LDQ + 'Start on &lt;engine&gt;' + RDQ
BUILT = '(built; app pull requests #2174 and #2176; frame crew-board-reassign-menu)'
DRAG = 'the pointer drag stays Planned (frame crew-board-drag)'
MENU_NOTE = ('the card menu on a task that could not start lists ' + START + ' '
             + BUILT + ' while ' + DRAG)

# (page, id) -> list of (what, old, new). "old" must occur once in the caption;
# an old of None appends new to the end of the caption.
CK_OPEN_OLD = 'Beta (jsdom-tested; app pull requests #2172 and #2177, '
CK_OPEN_NEW = ('Planned: built and tested with a mock label (jsdom; app pull '
               'requests #2172 and #2177, ')
CK_END_OLD = 'which assert that the repository' + RSQ + 's own checkout is not linked).'
CK_END_NEW = (
    'which assert that the repository' + RSQ + 's own checkout is not linked), '
    'but the label the service sends (a folder name) is compared with the '
    'thread' + RSQ + 's branch, and the owner thread is found by branch === '
    'label, so the banner may show wrongly for real data; the tests use a '
    'label the service never sends; reported to Engineering 1; flips when '
    'that is fixed.')

EDITS = {
    ('crew', CK_ID): [
        ('opening', CK_OPEN_OLD, CK_OPEN_NEW),
        ('closing', CK_END_OLD, CK_END_NEW),
    ],
    ('crew', 'crew-decisions'): [
        ('append', None,
         'Pass 270 note. The stage lines that call Reassign Planned (the '
         'Actions list and the stuck-task bullet) predate app pull requests '
         '#2174 and #2176: ' + MENU_NOTE + '; a node has no Reassign button.'),
    ],
    ('crew', 'crew-node-states'): [
        ('first', 'and Reassign is Planned).', 'and a node has no Reassign button).'),
        ('second', 'Reassign engine is Planned; Cancel and Re-run checks on a node say',
         'Reassign engine on a node is Planned; ' + MENU_NOTE
         + '; Cancel and Re-run checks on a node say'),
    ],
    ('crew', 'crew-node-stuck'): [
        ('reassign', ' and Reassign is Planned. Nudge is Planned',
         ' and a node has no Reassign button. On the Board, ' + MENU_NOTE
         + '; a quiet task did start, so its card menu says '
         + LDQ + 'Reassign engine' + RDQ + ' off, with ' + LDQ + 'Only a task '
         'that could not start' + RDQ + '. Nudge is Planned'),
    ],
    ('p1', 'summary-crew-stale'): [
        ('reassign', 'Cancel is a beta action; Reassign is Planned.',
         'Cancel is a beta action. On the Board, ' + MENU_NOTE + '; a task '
         'that did start has Reassign engine off, with ' + LDQ + 'Only a task '
         'that could not start' + RDQ + '.'),
    ],
    ('crew', 'crew-map-problems'): [
        ('reassign', 'Reassign engine is Planned. The drawn tree',
         'The banner' + RSQ + 's Reassign engine is Planned; on the Board, '
         + MENU_NOTE + '. The drawn tree'),
    ],
    ('crew', 'crew-map-offline'): [
        ('reassign', 'Reassign engine, in the banner and on the card, is Planned.',
         'Reassign engine in the banner and the route card with the reasons '
         'are Planned; on the Board, ' + MENU_NOTE + '.'),
    ],
    ('crew', 'crew-map-signedout'): [
        ('reassign', 'Reassign engine, in the banner and on the card, is Planned.',
         'Reassign engine in the banner and the route card with the reasons '
         'are Planned; on the Board, ' + MENU_NOTE + '.'),
    ],
    ('crew', 'crew-write-remote'): [
        ('others', 'The other menu items are Planned, as everywhere.',
         'The menu is that of a running task, which did start: Reassign engine '
         'is off, with ' + LDQ + 'Only a task that could not start' + RDQ
         + ' (built; app pull requests #2174 and #2176), and on a task that '
         'could not start the menu lists ' + START + ' (frame '
         'crew-board-reassign-menu) while ' + DRAG + '. The stage still '
         'draws the older Reassign engine entry with a Planned mark. The other '
         'menu items (Message into a lane, Add reviewer lane, Propose a check) '
         'are Planned, as everywhere.'),
    ],
    ('crew', 'crew-card'): [
        ('reassign', 'Reassign and Add check are Planned, and so is Open: the app' + RSQ + 's card has no Open.',
         'Add check is Planned, and so is Open: the app' + RSQ + 's card has '
         'no Open. ' + MENU_NOTE[0].upper() + MENU_NOTE[1:] + '; the hover '
         'buttons and the table below still draw the older Reassign engine '
         'entry as Planned.'),
    ],
    ('crew', 'crew-board-narrow-panel'): [
        ('reassign', 'Open, Reassign and Add check are Planned.',
         'Open and Add check are Planned. ' + MENU_NOTE[0].upper()
         + MENU_NOTE[1:] + '.'),
    ],
    ('crew', 'crew-card-reassign'): [
        ('reassign', 'Planned: Reassign is target design, and the card menu entry that opens it is Planned too.',
         'Planned: this menu (every engine with its reason) is target design. '
         'What is built: ' + MENU_NOTE + '.'),
    ],
}
NO_EDIT = {('crew', 'crew-map-list'): (
    'its Reassign engine entry is the Map' + RSQ + 's own inert menu, still '
    'Planned in the app (MapView.tsx, map.test.tsx "Reassign engine Planned")')}
TARGETS = list(EDITS)
CREW_IDS = [s for p, s in TARGETS if p == 'crew']
P1_IDS = [s for p, s in TARGETS if p == 'p1']
N_PINS_CREW, N_PINS_P1 = len(CREW_IDS), len(P1_IDS)
assert (N_PINS_CREW, N_PINS_P1) == (11, 1), (N_PINS_CREW, N_PINS_P1)


def arg(name):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else None


OUT_CREW, OUT1, OUT2 = arg('--out-crew'), arg('--out-page1'), arg('--out-page2')
DRY = '--dry-run' in sys.argv
READ_CREW = os.path.abspath(OUT_CREW) if OUT_CREW else CREW
READ1 = os.path.abspath(OUT1) if OUT1 else PAGE1
READ2 = os.path.abspath(OUT2) if OUT2 else PAGE2
for _a, _b in ((READ_CREW, READ1), (READ_CREW, READ2), (READ1, READ2)):
    assert os.path.realpath(_a) != os.path.realpath(_b), 'two pages share a path'
for _path in (READ_CREW, READ1, READ2):
    assert os.path.exists(_path), _path
WRITE_CREW = None if DRY else READ_CREW
WRITE1 = None if DRY else READ1


def read_bytes(path):
    with open(path, 'rb') as f:
        return f.read()


def read_text(path):
    with open(path, encoding='utf-8', newline='') as f:
        return f.read()


def write_text(path, text):
    data = text.encode('utf-8')
    with open(path, 'w', encoding='utf-8', newline='') as f:
        f.write(text)
    assert read_bytes(path) == data, ('write did not round-trip', path)


def sha256(data):
    if isinstance(data, str):
        data = data.encode('utf-8')
    return hashlib.sha256(data).hexdigest()


def blen(text):
    return len(text.encode('utf-8'))


def sub1(s, old, new, what=''):
    assert old, what
    n = s.count(old)
    assert n == 1, '%s: expected exactly 1 occurrence, found %d' % (
        what or old[:120], n)
    out = s.replace(old, new, 1)
    assert out != s, what or old[:120]
    return out


class Balance(HTMLParser):
    VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input',
            'link', 'meta', 'param', 'source', 'track', 'wbr'}

    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.stack, self.bad = [], []

    def handle_starttag(self, tag, attrs):
        if tag not in self.VOID:
            self.stack.append(tag)

    def handle_startendtag(self, tag, attrs):
        pass

    def handle_endtag(self, tag):
        if tag in self.VOID:
            return
        if not self.stack:
            self.bad.append(('extra', tag))
        elif self.stack[-1] != tag:
            self.bad.append(('mismatch', tag, self.stack[-1]))
        else:
            self.stack.pop()


def imbalance(text):
    p = Balance()
    p.feed(text)
    p.close()
    return len(p.bad), len(p.stack)


def section_ids(text):
    return re.findall(r'<section id="([^"]+)">', text)


def id_attributes(text):
    return re.findall(r'\bid="([^"]+)"', text)


def duplicate_ids(text):
    seen, dups = set(), {}
    for value in id_attributes(text):
        if value in seen:
            dups[value] = dups.get(value, 1) + 1
        else:
            seen.add(value)
    return dups


def read_section(text, sid):
    marker = '<section id="%s">' % sid
    n = text.count(marker)
    assert n == 1, (sid, 'section marker count', n)
    start = text.index(marker)
    depth = 0
    for m in re.finditer(r'<section\b[^>]*>|</section>', text[start:]):
        depth += -1 if m.group(0).startswith('</') else 1
        if depth == 0:
            sec = text[start:start + m.end()]
            assert sec.startswith(marker) and sec.endswith('</section>'), sid
            return sec
    raise AssertionError((sid, 'unclosed section'))


def h2_of(sec):
    return re.search(r'<h2>(.*?)</h2>', sec, re.S).group(1)


def caption_of(sec, sid):
    h2_end = sec.index('</h2>') + len('</h2>')
    assert sec.count('<h2>', 0, h2_end) == 1, (sid, 'h2 count')
    if sec[h2_end:h2_end + 1] == '\n':
        h2_end += 1
    assert sec[h2_end:h2_end + 3] == '<p>', (sid, 'caption is not first')
    p_end = sec.index('</p>', h2_end)
    cap = sec[h2_end + 3:p_end]
    assert cap, (sid, 'empty caption')
    return cap


def set_caption(sec, sid, old_cap, new_cap):
    old = '<p>%s</p>' % old_cap
    assert sec.count(old) == 1, (sid, 'old caption count', sec.count(old))
    out = sec.replace(old, '<p>%s</p>' % new_cap, 1)
    assert out.count('<p>%s</p>' % new_cap) == 1, (sid, 'new caption count')
    assert out.count(old) == 0, (sid, 'old caption remains')
    return out


def add_pin(cap, sid):
    assert cap.count(PIN) == 0, (sid, 'pin already in the caption')
    if cap.endswith(' '):
        print('%s: trimming one trailing caption space before the pin' % sid)
        cap = cap[:-1]
    out = cap + PIN_SENTENCE
    assert out.count(PIN) == 1 and out.endswith(PIN_SENTENCE), sid
    return out


def first_word(cap):
    m = re.match(r'([A-Za-z]+)', cap)
    return m.group(1) if m else ''


def missing(sid, cap, what, wanted, found):
    print('missing exact string in section %s: %s' % (sid, what))
    print('wanted: %s' % (wanted,))
    print('found: %s' % (found,))
    print('caption: %s' % cap)
    sys.exit(1)


class PadText(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []

    def handle_data(self, data):
        data = re.sub(r'\s+', ' ', data).strip()
        if data:
            self.parts.append(data)


def stage_text(sec):
    p = PadText()
    p.feed(sec[sec.index('<div class="stage">'):sec.rindex('</section>')])
    return re.sub(r'\s+', ' ', ' '.join(p.parts)).strip()


def strip_tags(s):
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', s)).strip()


def page1_size_guard(size, where):
    print('page 1 size %s: %d bytes (hard limit: < %d; warning above %d)'
          % (where, size, PAGE1_SIZE_LIMIT, PAGE1_SIZE_WARN))
    if size > PAGE1_SIZE_WARN:
        print('WARNING: page 1 is above the %d-byte warning line'
              % PAGE1_SIZE_WARN)
    if size >= PAGE1_SIZE_LIMIT:
        print('page 1 is too large: %d bytes' % size)
        sys.exit(1)


# --------------------------------------------------------------------------
# Read the three artifacts.
page1_before = read_text(READ1)
page1_bytes = page1_before.encode('utf-8')
page1_sha, page1_len = sha256(page1_bytes), len(page1_bytes)
page2_before = read_text(READ2)
page2_bytes = page2_before.encode('utf-8')
page2_sha, page2_len = sha256(page2_bytes), len(page2_bytes)
crew_before = read_text(READ_CREW)
crew_bytes = crew_before.encode('utf-8')
crew_sha, crew_len = sha256(crew_bytes), len(crew_bytes)
if READ2 != os.path.abspath(PAGE2):
    assert page2_bytes == read_bytes(PAGE2), '--out-page2 is not a copy'

assert page1_before.startswith('<title>Orbyn Engineer Designs</title>'), 'not page 1'
assert page2_before.startswith('<!doctype html>'), 'not page 2'
assert crew_before.startswith('<title>Orbyn Crew Designs</title>') or (
    crew_before.startswith('<!doctype html>')), 'not the crew page'

ids1 = section_ids(page1_before)
ids2 = section_ids(page2_before)
ids_crew = section_ids(crew_before)
assert len(ids1) == len(set(ids1)) == EXPECTED_P1_SECTIONS, len(ids1)
assert len(ids2) == len(set(ids2)) == EXPECTED_P2_SECTIONS, len(ids2)
assert len(ids_crew) == len(set(ids_crew)) == EXPECTED_CREW_SECTIONS, len(ids_crew)
assert page1_before.count('<section id=') == page1_before.count('</section>') == EXPECTED_P1_SECTIONS
assert page2_before.count('<section id=') == page2_before.count('</section>') == EXPECTED_P2_SECTIONS
assert crew_before.count('<section id=') == EXPECTED_CREW_SECTIONS
assert crew_before.count('<section') == crew_before.count('</section>')
assert imbalance(page1_before) == (0, 0), imbalance(page1_before)
assert imbalance(page2_before) == (0, 0), imbalance(page2_before)
crew_imbalance_before = imbalance(crew_before)
print('crew page pre-existing imbalance: %r (the edited sections are checked '
      'against their own balance)' % (crew_imbalance_before,))
page1_size_guard(page1_len, 'input')
assert page2_len < PAGE2_LIMIT, (page2_len, PAGE2_LIMIT)
dups1_before = duplicate_ids(page1_before)
assert dups1_before == PAGE1_DUP_IDS, dups1_before
assert duplicate_ids(page2_before) == {} and duplicate_ids(crew_before) == {}
planned_before = page1_before.count(LABEL_PLANNED)
beta_before = page1_before.count(LABEL_BETA)
print('page 1 labels before: Planned %d, Beta %d' % (planned_before, beta_before))

TEXT = {'crew': crew_before, 'p1': page1_before}
IDS = {'crew': ids_crew, 'p1': ids1}
for _page, _sid in TARGETS + list(NO_EDIT):
    assert IDS[_page].count(_sid) == 1, (_page, _sid)
    assert (ids1 if _page == 'crew' else ids_crew).count(_sid) == 0, _sid
    assert ids2.count(_sid) == 0, _sid

toc_start = crew_before.index('<nav class="toc"')
toc = crew_before[toc_start:crew_before.index('</nav>', toc_start)]
assert toc.count('<a ') == EXPECTED_CREW_SECTIONS
assert re.findall(r'<a href="#([^"]+)">', toc) == ids_crew, 'toc order'
TOC_CK_OLD = '<a href="#%s">%s</a>' % (CK_ID, CK_H2_OLD)
TOC_CK = '<a href="#%s">%s</a>' % (CK_ID, CK_H2)

old_sec = {t: read_section(TEXT[t[0]], t[1]) for t in TARGETS}
old_cap = {t: caption_of(old_sec[t], t[1]) for t in TARGETS}
for _t in NO_EDIT:
    _s = read_section(TEXT[_t[0]], _t[1])
    assert PIN not in _s, _t


def expected(t):
    """The frame as it must read after the pass (a function of the old frame)."""
    sec, cap = old_sec[t], old_cap[t]
    if PIN in cap:
        return sec
    new_cap = cap
    for what, old, new in EDITS[t]:
        if old is None:
            new_cap = new_cap + ' ' + new
            continue
        if new_cap.count(old) != 1:
            missing(t[1], cap, what, old, new_cap.count(old))
        new_cap = new_cap.replace(old, new, 1)
    if t[1] == CK_ID:
        if first_word(cap) != 'Beta':
            missing(t[1], cap, 'Beta caption first word', 'Beta', first_word(cap))
        if sec.count('<h2>%s</h2>' % CK_H2_OLD) != 1:
            missing(t[1], cap, 'old h2', CK_H2_OLD, 0)
        if toc.count(TOC_CK_OLD) != 1:
            missing(t[1], cap, 'old toc link', TOC_CK_OLD, toc.count(TOC_CK_OLD))
        sec = sub1(sec, '<h2>%s</h2>' % CK_H2_OLD, '<h2>%s</h2>' % CK_H2, 'h2')
    out = set_caption(sec, t[1], cap, add_pin(new_cap, t[1]))
    assert imbalance(out) == imbalance(old_sec[t]), t
    return out


EXPECTED = {t: expected(t) for t in TARGETS}
applied = {t: PIN in old_cap[t] for t in TARGETS}
toc_applied = TOC_CK in toc
print('Pass 270 state: frames applied %d/%d; toc %s'
      % (sum(applied.values()), len(TARGETS),
         'applied' if toc_applied else 'old'))
ALL = all(applied.values()) and toc_applied
if any(applied.values()) and not ALL:
    _t = next(t for t in TARGETS if not applied[t])
    missing(_t[1], old_cap[_t], 'all frames old or all already applied',
            'fully old or fully applied', 0)
if toc_applied and not ALL:
    missing(CK_ID, old_cap[('crew', CK_ID)], 'toc applied but frames old',
            'fully old or fully applied', 0)


def final_checks(crew, page1):
    assert crew.count(PIN) == N_PINS_CREW, crew.count(PIN)
    assert crew.count(PIN_SENTENCE) == N_PINS_CREW
    assert page1.count(PIN) == 1 and page1.count(PIN_SENTENCE) == 1
    assert page2_before.count(PIN) == 0
    assert section_ids(crew) == ids_crew and section_ids(page1) == ids1
    assert crew.count('<section id=') == EXPECTED_CREW_SECTIONS
    assert crew.count('<section') == crew.count('</section>')
    assert duplicate_ids(crew) == {}, duplicate_ids(crew)
    assert imbalance(crew) == crew_imbalance_before
    assert imbalance(page1) == (0, 0)
    assert duplicate_ids(page1) == dups1_before
    assert page1.count(LABEL_PLANNED) == planned_before
    assert page1.count(LABEL_BETA) == beta_before
    for t in TARGETS:
        text = crew if t[0] == 'crew' else page1
        sec = read_section(text, t[1])
        cap = caption_of(sec, t[1])
        assert sec == EXPECTED[t], t
        assert cap.count(PIN) == 1 and cap.endswith(PIN_SENTENCE), t
        assert cap.count(LDQ) == cap.count(RDQ), t
    ck = read_section(crew, CK_ID)
    assert first_word(caption_of(ck, CK_ID)) == 'Planned'
    assert caption_of(ck, CK_ID).startswith('Planned: built and tested with a mock label (')
    assert 'flips when that is fixed' in caption_of(ck, CK_ID)
    assert h2_of(ck) == CK_H2
    nav = crew[crew.index('<nav class="toc"'):crew.index('</nav>', crew.index('<nav class="toc"'))]
    assert nav.count(TOC_CK) == 1 and nav.count(TOC_CK_OLD) == 0
    assert re.findall(r'<a href="#([^"]+)">', nav) == ids_crew
    assert '(Planned)' in h2_of(read_section(crew, 'classes-readonly'))
    # the frames the pass must leave alone
    for _sid in ('crew-board-reassign-menu', 'crew-board-drag', 'crew-map-list'):
        assert PIN not in read_section(crew, _sid), _sid
    page1_size_guard(len(page1.encode('utf-8')), 'final check')


def print_report(crew, page1):
    for t in TARGETS:
        sec = read_section(crew if t[0] == 'crew' else page1, t[1])
        print('%s final h2: %s' % (t[1], h2_of(sec)))
        print('%s final caption: %s' % (t[1], strip_tags(caption_of(sec, t[1]))))
    for t, why in NO_EDIT.items():
        print('%s not edited: %s' % (t[1], why))


if ALL:
    final_checks(crew_before, page1_before)
    print('already applied: the crew page and page 1 carry the pass-270 edits; '
          'nothing written')
    print('changed ids already present: crew %s; page 1 %s'
          % (', '.join(CREW_IDS), ', '.join(P1_IDS)))
    print('pins already present: crew %d, page 1 %d, page 2 0'
          % (N_PINS_CREW, N_PINS_P1))
    print('page 1 bytes: %d (unchanged)' % page1_len)
    print('page 2 bytes: %d (unchanged; sha256 %s)' % (page2_len, page2_sha))
    print('crew bytes: %d (unchanged)' % crew_len)
    print('page 1 labels: Planned %d, Beta %d' % (planned_before, beta_before))
    print('counts asserted: page 1 sections %d; page 2 sections %d; crew '
          'sections %d; changed crew ids %d; changed page 1 ids %d; duplicate '
          'ids page 1 %s, page 2 {}, crew {}'
          % (EXPECTED_P1_SECTIONS, EXPECTED_P2_SECTIONS, EXPECTED_CREW_SECTIONS,
             N_PINS_CREW, N_PINS_P1, dups1_before))
    page1_size_guard(page1_len, 'already applied')
    print_report(crew_before, page1_before)
    sys.exit(0)

# --------------------------------------------------------------------------
# Old state: every target was read and matched above (a miss exited 1).
assert crew_before.count(PIN) == 0 and page1_before.count(PIN) == 0
assert page2_before.count(PIN) == 0

print()
print('--- before (captions, stripped) ---')
for t in TARGETS:
    print('%s before: %s' % (t[1], strip_tags(old_cap[t])))

crew_after, page1_after = crew_before, page1_before
for t in TARGETS:
    if t[0] == 'crew':
        crew_after = sub1(crew_after, old_sec[t], EXPECTED[t], 'crew ' + t[1])
    else:
        page1_after = sub1(page1_after, old_sec[t], EXPECTED[t], 'page 1 ' + t[1])
crew_after = sub1(crew_after, TOC_CK_OLD, TOC_CK, 'toc classes-readonly-checkout')
assert crew_after != crew_before and page1_after != page1_before

# Revert in memory: only the target sections and the toc link differ.
_rev = sub1(crew_after, TOC_CK, TOC_CK_OLD, 'reverse toc')
for t in TARGETS:
    if t[0] == 'crew':
        _rev = sub1(_rev, EXPECTED[t], old_sec[t], 'reverse crew ' + t[1])
assert _rev == crew_before, 'crew changed outside the target sections'
_rev1 = page1_after
for t in TARGETS:
    if t[0] == 'p1':
        _rev1 = sub1(_rev1, EXPECTED[t], old_sec[t], 'reverse page 1 ' + t[1])
assert _rev1 == page1_before, 'page 1 changed outside the target section'
assert crew_before.count('\r') == crew_after.count('\r')
assert crew_before.endswith('\n') == crew_after.endswith('\n')
assert id_attributes(crew_after) == id_attributes(crew_before)
assert id_attributes(page1_after) == id_attributes(page1_before)
assert sha256(page2_bytes) == page2_sha
final_checks(crew_after, page1_after)

crew_after_bytes = crew_after.encode('utf-8')
page1_after_bytes = page1_after.encode('utf-8')
crew_after_len, page1_after_len = len(crew_after_bytes), len(page1_after_bytes)
crew_delta = crew_after_len - crew_len
assert crew_delta == sum(blen(EXPECTED[t]) - blen(old_sec[t]) for t in TARGETS
                         if t[0] == 'crew') + blen(TOC_CK) - blen(TOC_CK_OLD)
assert page1_after_len - page1_len == sum(
    blen(EXPECTED[t]) - blen(old_sec[t]) for t in TARGETS if t[0] == 'p1')

print()
print('--- after ---')
print('changed crew ids: %s' % ', '.join(CREW_IDS))
print('changed page 1 ids: %s' % ', '.join(P1_IDS))
print('not edited: %s' % ', '.join('%s (%s)' % (t[1], w)
                                   for t, w in NO_EDIT.items()))
print('toc edit: %s link takes "(Planned)"' % CK_ID)
for t in TARGETS:
    print('%s: %d -> %d bytes' % (t[1], blen(old_sec[t]), blen(EXPECTED[t])))
print('pins: crew %d, page 1 %d, page 2 0' % (N_PINS_CREW, N_PINS_P1))
print('page 2 bytes: %d (unchanged; sha256 %s)' % (page2_len, page2_sha))
print('crew bytes: %d -> %d (%+d)' % (crew_len, crew_after_len, crew_delta))
print('crew sha256: %s -> %s' % (crew_sha, sha256(crew_after_bytes)))
print('page 1 bytes: %d -> %d (%+d)' % (page1_len, page1_after_len,
                                        page1_after_len - page1_len))
print('page 1 sha256: %s -> %s' % (page1_sha, sha256(page1_after_bytes)))
print('page 1 labels: Planned %d -> %d, Beta %d -> %d'
      % (planned_before, page1_after.count(LABEL_PLANNED), beta_before,
         page1_after.count(LABEL_BETA)))
print('crew page label change: %s caption Beta -> Planned (no other label)' % CK_ID)
print('counts asserted: page 1 sections %d; page 2 sections %d; crew sections '
      '%d; changed crew ids %d; changed page 1 ids %d; pins %d (crew %d, page '
      '1 %d); toc links %d; duplicate ids page 1 %s, page 2 {}, crew {}'
      % (EXPECTED_P1_SECTIONS, EXPECTED_P2_SECTIONS, EXPECTED_CREW_SECTIONS,
         N_PINS_CREW, N_PINS_P1, N_PINS_CREW + N_PINS_P1, N_PINS_CREW,
         N_PINS_P1, EXPECTED_CREW_SECTIONS, dups1_before))
print('unmatched exact strings: none')
print()
print_report(crew_after, page1_after)

if DRY:
    print('dry run: nothing written')
    assert read_bytes(READ_CREW) == crew_bytes and read_bytes(READ1) == page1_bytes
    assert read_bytes(READ2) == page2_bytes
    page1_size_guard(page1_after_len, 'dry run (not written)')
else:
    page1_size_guard(page1_after_len, 'before write')
    write_text(WRITE_CREW, crew_after)
    write_text(WRITE1, page1_after)
    assert sha256(read_bytes(READ2)) == page2_sha
    print('crew page updated: %s' % WRITE_CREW)
    print('page 1 updated: %s' % WRITE1)
    print('page 2 not written: %s' % READ2)
    print('crew size on disk: %d bytes' % os.path.getsize(WRITE_CREW))
    print('page 1 size on disk: %d bytes' % os.path.getsize(WRITE1))
    print('page 2 size on disk: %d bytes (unchanged)' % os.path.getsize(READ2))
    page1_size_guard(os.path.getsize(WRITE1), 'after write')
    print('second run: prints "already applied" and writes nothing')
