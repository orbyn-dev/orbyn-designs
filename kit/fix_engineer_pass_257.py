#!/usr/bin/env python3
"""Engineer, pass 257: the H26 device-tools frames leave Planned for Beta.

App pull request #2123 merged (app origin/main 1369ef5a6). The pin
"Pass 257 (app origin/main 1369ef5a6)" is appended once to each changed caption.
Parity row H26 stays partial: nothing has run against a real device, simctl or
adb, so every Not verified pill and label in the frames stays.

Page 1 (artifacts/engineer-designs.html), eight sections:

  device-tools-appearance, device-tools-text, device-tools-location,
  device-tools-permissions, device-tools-push, device-tools-push-android,
  device-tools-platforms, device-tools-unavailable

                      each h2 label span "Planned" becomes "Beta". In every one
                      except device-tools-unavailable the stage's pill text
                      "Device tools · Planned" becomes "Device tools"; only the
                      text node changes. The 404 fallback keeps
                      "Device tools · Planned". The stale paragraph "Planned
                      (H26, #1212): the drawer is built against the Planned
                      client and its dev-only mock. ..." is replaced with the
                      Beta paragraph naming GET/PUT tools and POST push, and
                      "Device tools · Planned is the pill that opens the
                      drawer" becomes "the pill that opens the drawer reads
                      Device tools once the service answers". Every other
                      Planned pill (Live screen · Planned, Record · Planned,
                      Type text · Planned, the stage status pill) is unchanged,
                      and every Not verified pill and label is unchanged.

Page 2 (artifacts/engineer-designs-2.html), three sections:

  device-tools-appearance-android, device-tools-errors,
  device-tools-push-result

                      the h2 label and the same stage pill change, and the
                      caption opening "Planned (H26)." becomes "Beta (H26).".
                      In device-tools-appearance-android the sentence "The
                      drawer is built against the Planned client and its
                      dev-only mock, and every pane carries Not verified until
                      Engineering checks it against adb." becomes "The drawer
                      reads and writes the built service routes (app pull
                      request #2123), and every pane carries Not verified until
                      Engineering checks it against adb." These three captions
                      carry no stale paragraph.

device-tools-accessibility and device-tools-accessibility-no-screen are not
touched: Show elements stays Planned because the contract has no accessibility
tree.

The stale paragraph appears in seven of the eleven edited captions. Page 1 has
eight copies; the eighth is the untouched device-tools-accessibility frame, so
the script asserts the eight on page 1 and seven among the edited frames, and
prints the four edited captions that do not carry it. device-tools-unavailable
opens "Planned (H26): what a service without the tools routes gets." and that
opening becomes "Beta (H26): what a service without the tools routes gets.".
Its 404 sentence becomes "an older service answers 404 and the drawer draws
this."; "The service has no tools route, so the drawer reads the Planned
client, which answers nothing, and the body is one Planned pill" becomes "With
no tools route the drawer has nothing to read, and the body is one Planned
pill"; and "draw the same drawer against the dev-only mock." becomes "draw the
same drawer with the service answering.".

None of the eleven TOC links carries a " (Planned)" marker; each is printed and
left unchanged. All changes are exact replacements inside a target section. All
bytes outside the target sections and the TOC links, every newline included,
are unchanged. Page 1 grows 284 bytes net (seven sections +49, unavailable -59;
TOC 0), inside its 4,000-byte cap. Page 2 grows 72 bytes (appearance-android +30,
errors +21, push-result +21), inside 2,500. Both pages stay balanced HTML; no
section id is duplicated and no new id is introduced.

--out-page1 PATH / --out-page2 PATH read and write those copies instead of the
artifacts. --dry-run exercises every assertion and writes nothing at all. A
second run prints "already applied" and writes nothing. If an exact string is
missing, the caption is printed and the script exits 1 without writing.
"""
import hashlib
import os
import re
import sys
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PAGE1 = os.path.join(ROOT, 'artifacts', 'engineer-designs.html')
PAGE2 = os.path.join(ROOT, 'artifacts', 'engineer-designs-2.html')

PIN = 'Pass 257 (app origin/main 1369ef5a6)'
PIN_SENTENCE = ' ' + PIN + '.'
APP_MAIN = '1369ef5a6'
PR = '2123'
MID = '\u00b7'
APOS = '\u2019'

STALE_OLD = (
    'Planned (H26, #1212): the drawer is built against the Planned client '
    'and its dev-only mock. In production it reads nothing and draws one '
    'Planned note (device-tools-unavailable), so no control here works '
    'outside the preview. Every pane carries Not verified until Engineering '
    'checks it against simctl and adb.'
)
STALE_NEW = (
    'Beta (H26, built in app pull request #2123): the drawer reads GET '
    '/api/devices/{id}/tools when it opens and writes through PUT '
    '/api/devices/{id}/tools and POST /api/devices/{id}/push; a 404 answer '
    'draws device-tools-unavailable. Every pane carries Not verified: nothing '
    'has run against a real device, simctl or adb.'
)

B_OLD = (
    'The panel behind is the built one: tab row, bar, the stage' + APOS +
    's Planned note, the toolbar and the Planned pills; Device tools ' + MID +
    ' Planned is the pill that opens the drawer, drawn open here.'
)
B_NEW = (
    'The panel behind is the built one: tab row, bar, the stage' + APOS +
    's Planned note, the toolbar and the Planned pills; the pill that opens '
    'the drawer reads Device tools once the service answers, drawn open here.'
)

OPEN_P2_OLD = 'Planned (H26). '
OPEN_P2_NEW = 'Beta (H26). '
OPEN_U_OLD = 'Planned (H26): what a service without the tools routes gets.'
OPEN_U_NEW = 'Beta (H26): what a service without the tools routes gets.'

ANDROID_SENT_OLD = (
    'The drawer is built against the Planned client and its dev-only mock, '
    'and every pane carries Not verified until Engineering checks it against '
    'adb.'
)
ANDROID_SENT_NEW = (
    'The drawer reads and writes the built service routes (app pull request '
    '#2123), and every pane carries Not verified until Engineering checks it '
    'against adb.'
)
UN_DRAWER_LEAD = 'an older service answers 404 and the drawer'
UN_DRAWER_OLD = ', still on the Planned client until the web swap, draws this.'
UN_DRAWER_NEW = ' draws this.'
UN_DRAWER_OLD_FULL = UN_DRAWER_LEAD + UN_DRAWER_OLD
UN_DRAWER_NEW_FULL = UN_DRAWER_LEAD + UN_DRAWER_NEW
UN_READ_OLD = (
    'The service has no tools route, so the drawer reads the Planned client, '
    'which answers nothing, and the body is one Planned pill'
)
UN_READ_NEW = (
    'With no tools route the drawer has nothing to read, and the body is one '
    'Planned pill'
)
UN_MOCK_OLD = (
    'device-tools-appearance and its siblings draw the same drawer against '
    'the dev-only mock.'
)
UN_MOCK_NEW = (
    'device-tools-appearance and its siblings draw the same drawer with the '
    'service answering.'
)

LABEL_PLANNED = '<span class="sbb-label">Planned</span>'
LABEL_BETA = '<span class="sbb-label">Beta</span>'
PILL_TEXT_OLD = '>Device tools ' + MID + ' Planned</span>'
PILL_TEXT_NEW = '>Device tools</span>'
DEVTOOLS_PLANNED = 'Device tools ' + MID + ' Planned'
LIVE_PLANNED = 'Live screen ' + MID + ' Planned'
RECORD_PLANNED = 'Record ' + MID + ' Planned'
TYPE_PLANNED = 'Type text ' + MID + ' Planned'
STATUS_PLANNED = (
    '<span class="st planned" style="margin-left:8px;vertical-align:middle;'
    'height:20px"><i class="sd"></i>Planned</span>'
)
BODY_PLANNED = (
    '<span class="st planned" style="flex:none"><i class="sd"></i>'
    'Planned</span>'
)
NV_PILL = '<span class="st "><i class="sd"></i>Not verified</span>'
TOC_SUFFIX = ' (Planned)'

APPEARANCE = 'device-tools-appearance'
TEXT = 'device-tools-text'
LOCATION = 'device-tools-location'
PERMISSIONS = 'device-tools-permissions'
PUSH = 'device-tools-push'
PUSH_ANDROID = 'device-tools-push-android'
PLATFORMS = 'device-tools-platforms'
UNAVAILABLE = 'device-tools-unavailable'
P2_APPEARANCE_ANDROID = 'device-tools-appearance-android'
P2_ERRORS = 'device-tools-errors'
P2_PUSH_RESULT = 'device-tools-push-result'

P1_SIDS = (
    APPEARANCE,
    TEXT,
    LOCATION,
    PERMISSIONS,
    PUSH,
    PUSH_ANDROID,
    PLATFORMS,
    UNAVAILABLE,
)
P2_SIDS = (P2_APPEARANCE_ANDROID, P2_ERRORS, P2_PUSH_RESULT)
ALL_SIDS = P1_SIDS + P2_SIDS
STALE_TARGET_SIDS = P1_SIDS[:-1]
STALE_ABSENT_SIDS = (UNAVAILABLE,) + P2_SIDS

BEFORE_PLANNED = {
    APPEARANCE: 17,
    TEXT: 17,
    LOCATION: 17,
    PERMISSIONS: 17,
    PUSH: 17,
    PUSH_ANDROID: 13,
    PLATFORMS: 18,
    UNAVAILABLE: 18,
    P2_APPEARANCE_ANDROID: 9,
    P2_ERRORS: 10,
    P2_PUSH_RESULT: 10,
}
AFTER_PLANNED = {
    APPEARANCE: 11,
    TEXT: 11,
    LOCATION: 11,
    PERMISSIONS: 11,
    PUSH: 11,
    PUSH_ANDROID: 7,
    PLATFORMS: 12,
    UNAVAILABLE: 14,
    P2_APPEARANCE_ANDROID: 5,
    P2_ERRORS: 7,
    P2_PUSH_RESULT: 7,
}
PASSES_BEFORE = {
    APPEARANCE: 1,
    TEXT: 2,
    LOCATION: 2,
    PERMISSIONS: 2,
    PUSH: 1,
    PUSH_ANDROID: 1,
    PLATFORMS: 1,
    UNAVAILABLE: 1,
    P2_APPEARANCE_ANDROID: 1,
    P2_ERRORS: 1,
    P2_PUSH_RESULT: 1,
}
NV_COUNTS = {
    APPEARANCE: 2,
    TEXT: 2,
    LOCATION: 2,
    PERMISSIONS: 2,
    PUSH: 2,
    PUSH_ANDROID: 2,
    PLATFORMS: 15,
    UNAVAILABLE: 2,
    P2_APPEARANCE_ANDROID: 2,
    P2_ERRORS: 1,
    P2_PUSH_RESULT: 1,
}
NV_PILL_COUNTS = {
    APPEARANCE: 1,
    TEXT: 1,
    LOCATION: 1,
    PERMISSIONS: 1,
    PUSH: 1,
    PUSH_ANDROID: 1,
    PLATFORMS: 0,
    UNAVAILABLE: 0,
    P2_APPEARANCE_ANDROID: 1,
    P2_ERRORS: 1,
    P2_PUSH_RESULT: 1,
}

# Real section counts in the two artifacts, asserted before anything is edited.
EXPECTED_P1_SECTIONS = 1733
EXPECTED_P2_SECTIONS = 29
P1_SECTION_DELTAS = {
    APPEARANCE: 49,
    TEXT: 49,
    LOCATION: 49,
    PERMISSIONS: 49,
    PUSH: 49,
    PUSH_ANDROID: 49,
    PLATFORMS: 49,
    UNAVAILABLE: -59,
}
P2_SECTION_DELTAS = {
    P2_APPEARANCE_ANDROID: 30,
    P2_ERRORS: 21,
    P2_PUSH_RESULT: 21,
}
P1_SECTION_NET = sum(P1_SECTION_DELTAS.values())
P1_TOC_NET = 0
P1_NET = P1_SECTION_NET + P1_TOC_NET
P2_NET = sum(P2_SECTION_DELTAS.values())
GROWTH_LIMIT = 4_000
P2_GROWTH_LIMIT = 2_500
PAGE1_LIMIT = 16_777_216
PAGE2_LIMIT = 1_000_000

# Sanity checks on the strings and counts built above.
assert PIN == 'Pass 257 (app origin/main 1369ef5a6)'
assert PIN.count(APP_MAIN) == 1 and PIN.endswith(')')
assert PIN.count('Pass') == 1 and not PIN.endswith('.')
assert PIN_SENTENCE == ' ' + PIN + '.'
assert PIN_SENTENCE.startswith(' ') and PIN_SENTENCE.endswith(PIN + '.')
assert PIN_SENTENCE.count(PIN) == 1
assert len(PIN_SENTENCE.encode('utf-8')) == 38

assert STALE_OLD.startswith('Planned (H26, #1212): ')
assert STALE_OLD.endswith('simctl and adb.')
assert STALE_OLD.count('Planned') == 3
assert STALE_OLD.count('Not verified') == 1
assert '\u2019' not in STALE_OLD and MID not in STALE_OLD
assert STALE_NEW.startswith('Beta (H26, built in app pull request #2123): ')
assert STALE_NEW.endswith('simctl or adb.')
assert 'Planned' not in STALE_NEW
assert STALE_NEW.count('Not verified') == 1
assert STALE_NEW.count('GET /api/devices/{id}/tools') == 1
assert STALE_NEW.count('PUT /api/devices/{id}/tools') == 1
assert STALE_NEW.count('POST /api/devices/{id}/push') == 1
assert STALE_NEW.count('404') == 1
assert len(STALE_NEW) > len(STALE_OLD)

assert B_OLD.startswith('The panel behind is the built one: ')
assert B_OLD.endswith('drawn open here.')
assert B_OLD.count('Planned') == 3
assert B_OLD.count(MID) == 1 and APOS in B_OLD
assert B_NEW.startswith('The panel behind is the built one: ')
assert B_NEW.endswith('drawn open here.')
assert B_NEW.count('Planned') == 2
assert DEVTOOLS_PLANNED not in B_NEW
assert APOS in B_NEW and MID not in B_NEW
assert len(B_NEW) > len(B_OLD)

assert OPEN_P2_OLD == 'Planned (H26). '
assert OPEN_P2_NEW == 'Beta (H26). '
assert OPEN_P2_NEW.startswith('Beta (H26)')
assert OPEN_P2_NEW.count('Planned') == 0
assert len(OPEN_P2_NEW) == len(OPEN_P2_OLD) - 3
assert OPEN_U_OLD == ('Planned (H26): what a service without the tools '
                      'routes gets.')
assert OPEN_U_NEW == ('Beta (H26): what a service without the tools '
                     'routes gets.')
assert OPEN_U_OLD.count('Planned') == 1 and OPEN_U_NEW.count('Planned') == 0
assert OPEN_U_NEW.endswith('gets.')
assert len(OPEN_U_NEW) == len(OPEN_U_OLD) - 3

assert ANDROID_SENT_OLD.startswith('The drawer is built against the Planned client')
assert ANDROID_SENT_OLD.endswith('checks it against adb.')
assert ANDROID_SENT_OLD.count('Planned') == 1
assert ANDROID_SENT_NEW.startswith('The drawer reads and writes the built service routes')
assert ANDROID_SENT_NEW.endswith('checks it against adb.')
assert ANDROID_SENT_NEW.count('Planned') == 0
assert ANDROID_SENT_NEW.count('#2123') == 1
assert len(ANDROID_SENT_NEW) - len(ANDROID_SENT_OLD) == 9
assert UN_DRAWER_OLD_FULL == ('an older service answers 404 and the drawer, '
                              'still on the Planned client until the web swap, '
                              'draws this.')
assert UN_DRAWER_NEW_FULL == ('an older service answers 404 and the drawer '
                              'draws this.')
assert UN_DRAWER_OLD_FULL.count('Planned') == 1
assert UN_DRAWER_NEW_FULL.count('Planned') == 0
assert UN_READ_OLD.count('Planned') == 2
assert UN_READ_NEW.count('Planned') == 1
assert UN_READ_NEW.startswith('With no tools route the drawer has nothing to read')
assert UN_MOCK_OLD.count('Planned') == 0
assert UN_MOCK_NEW.count('Planned') == 0
assert len(UN_DRAWER_NEW) - len(UN_DRAWER_OLD) == -49
assert len(UN_READ_NEW) - len(UN_READ_OLD) == -43
assert len(UN_MOCK_NEW) - len(UN_MOCK_OLD) == 1

assert LABEL_BETA == LABEL_PLANNED.replace('Planned', 'Beta')
assert PILL_TEXT_OLD == '>Device tools ' + MID + ' Planned</span>'
assert PILL_TEXT_NEW == '>Device tools</span>'
assert PILL_TEXT_NEW == PILL_TEXT_OLD.replace(' ' + MID + ' Planned', '')
assert PILL_TEXT_OLD.count('Planned') == 1
assert PILL_TEXT_NEW.count('Planned') == 0
assert DEVTOOLS_PLANNED == 'Device tools ' + MID + ' Planned'
assert LIVE_PLANNED == 'Live screen ' + MID + ' Planned'
assert RECORD_PLANNED == 'Record ' + MID + ' Planned'
assert TYPE_PLANNED == 'Type text ' + MID + ' Planned'
assert STATUS_PLANNED.count('Planned') == 1
assert BODY_PLANNED.count('Planned') == 1
assert NV_PILL.count('Not verified') == 1
assert TOC_SUFFIX == ' (Planned)'

assert len(P1_SIDS) == 8 and len(set(P1_SIDS)) == 8
assert len(P2_SIDS) == 3 and len(set(P2_SIDS)) == 3
assert len(ALL_SIDS) == 11 and len(set(ALL_SIDS)) == 11
assert P1_SIDS[0] == APPEARANCE and P1_SIDS[-1] == UNAVAILABLE
assert STALE_TARGET_SIDS == P1_SIDS[:7]
assert len(STALE_TARGET_SIDS) == 7
assert STALE_ABSENT_SIDS == (UNAVAILABLE,) + P2_SIDS
assert len(STALE_ABSENT_SIDS) == 4
assert not set(P1_SIDS) & set(P2_SIDS)
assert all(sid.startswith('device-tools-') for sid in ALL_SIDS)
assert all(sid in BEFORE_PLANNED for sid in ALL_SIDS)
assert all(sid in AFTER_PLANNED for sid in ALL_SIDS)
assert all(sid in PASSES_BEFORE for sid in ALL_SIDS)
assert all(sid in NV_COUNTS for sid in ALL_SIDS)
assert all(sid in NV_PILL_COUNTS for sid in ALL_SIDS)
assert sum(BEFORE_PLANNED.values()) == 163
assert sum(AFTER_PLANNED.values()) == 107
assert sum(BEFORE_PLANNED.values()) - sum(AFTER_PLANNED.values()) == 56
assert sum(P2_SECTION_DELTAS.values()) == 72
assert P1_SECTION_NET == 284, P1_SECTION_NET
assert P1_NET == 284, P1_NET
assert P2_NET == 72, P2_NET
assert 0 < P1_NET < GROWTH_LIMIT
assert 0 < P2_NET < P2_GROWTH_LIMIT


def arg(name):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else None


OUT1 = arg('--out-page1')
OUT2 = arg('--out-page2')
DRY = '--dry-run' in sys.argv
READ1 = os.path.abspath(OUT1) if OUT1 else PAGE1
READ2 = os.path.abspath(OUT2) if OUT2 else PAGE2
assert os.path.realpath(READ1) != os.path.realpath(READ2), (
    'page 1 and page 2 are the same path')
assert os.path.exists(READ1), READ1
assert os.path.exists(READ2), READ2
if DRY:
    WRITE1 = None
    WRITE2 = None
else:
    WRITE1 = os.path.abspath(OUT1) if OUT1 else PAGE1
    WRITE2 = os.path.abspath(OUT2) if OUT2 else PAGE2
assert WRITE1 is None or os.path.realpath(WRITE1) == os.path.realpath(READ1)
assert WRITE2 is None or os.path.realpath(WRITE2) == os.path.realpath(READ2)


def read_text(path):
    with open(path, encoding='utf-8', newline='') as f:
        return f.read()


def write_text(path, text):
    data = text.encode('utf-8')
    with open(path, 'w', encoding='utf-8', newline='') as f:
        f.write(text)
    with open(path, 'rb') as f:
        assert f.read() == data, ('write did not round-trip', path)
    assert os.path.getsize(path) == len(data), (path, os.path.getsize(path), len(data))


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
    return s.replace(old, new, 1)


class Balance(HTMLParser):
    VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link',
            'meta', 'param', 'source', 'track', 'wbr'}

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


def read_section(text, sid):
    marker = '<section id="%s">' % sid
    n = text.count(marker)
    assert n == 1, (sid, 'section marker count', n)
    start = text.index(marker)
    end = text.index('</section>', start) + len('</section>')
    sec = text[start:end]
    assert sec.startswith(marker), sid
    assert sec.endswith('</section>'), sid
    assert sec.count('<section') == 1, (sid, 'nested section')
    assert sec.count('</section>') == 1, (sid, 'nested section close')
    return sec


def caption_of(sec, sid):
    h2_end = sec.index('</h2>') + len('</h2>')
    assert sec.count('<h2>', 0, h2_end) == 1, (sid, 'h2 count')
    assert sec[h2_end:h2_end + 3] == '<p>', (sid, 'caption is not the first paragraph')
    p_end = sec.index('</p>', h2_end)
    cap = sec[h2_end + len('<p>'):p_end]
    assert cap, (sid, 'empty caption')
    assert '<' not in cap and '>' not in cap, (sid, 'caption has markup')
    return h2_end, p_end, cap


def stage_of(sec, sid):
    marker = '<div class="stage">'
    n = sec.count(marker)
    assert n == 1, (sid, 'stage marker count', n)
    assert sec.endswith('</div></section>'), (sid, 'stage is not the last child')
    start = sec.index(marker)
    stage = sec[start:-len('</section>')]
    assert stage.startswith(marker), sid
    assert stage.endswith('</div>'), sid
    assert stage.count(marker) == 1, (sid, 'nested stage')
    assert imbalance(stage) == (0, 0), (sid, 'stage is unbalanced', imbalance(stage))
    return stage


def set_caption(sec, sid, old_cap, new_cap):
    old = '<p>%s</p>' % old_cap
    assert sec.count(old) == 1, (sid, 'old caption count', sec.count(old))
    out = sec.replace(old, '<p>%s</p>' % new_cap, 1)
    assert out.count('<p>%s</p>' % new_cap) == 1, (sid, 'new caption count')
    assert out.count(old) == 0, (sid, 'old caption remains')
    return out


def h2_label(sec, sid):
    m = re.search(r'<span class="sbb-label">([^<]*)</span>', sec)
    assert m and m.group(1) in ('Planned', 'Beta'), (sid, 'h2 label')
    return m.group(1)


def outside_chunks(text, pieces):
    spans = []
    for label, piece in pieces:
        assert piece, label
        assert text.count(piece) == 1, (label, 'piece count', text.count(piece))
        start = text.index(piece)
        spans.append((start, start + len(piece), label))
    spans.sort()
    out, previous = [], 0
    for start, end, label in spans:
        assert start >= previous, (label, 'overlapping allowed spans')
        out.append(text[previous:start])
        previous = end
    out.append(text[previous:])
    return out


def missing(page, sid, cap, what, wanted, found):
    print('%s: missing exact string in section %s: %s' % (page, sid, what))
    print('wanted: %s' % wanted)
    print('found: %d' % found if isinstance(found, int) else 'found: %s' % found)
    print('caption: %s' % cap)
    sys.exit(1)


def toc_link(text, sid, page):
    """The TOC link for the id must exist exactly once in the nav."""
    m = re.search(r'<nav class="toc".*?</nav>', text, re.S)
    assert m, (page, 'no TOC')
    nav = m.group(0)
    links = re.findall(r'<a href="#%s">.*?</a>' % re.escape(sid), nav, re.S)
    assert len(links) == 1, (page, sid, 'TOC link count', len(links))
    link = links[0]
    assert text.count('href="#%s"' % sid) == 1, (page, sid, 'href count')
    assert text.count('id="%s"' % sid) == 1, (page, sid, 'id count')
    return link


def toc_dropped(link):
    if link.endswith(TOC_SUFFIX + '</a>'):
        return link[:-len(TOC_SUFFIX + '</a>')] + '</a>'
    return link


def measure_section(sec, sid):
    _, _, cap = caption_of(sec, sid)
    stage = stage_of(sec, sid)
    return {
        'planned': sec.count('Planned'),
        'label_planned': sec.count(LABEL_PLANNED),
        'label_beta': sec.count(LABEL_BETA),
        'stage_pill_old': stage.count(PILL_TEXT_OLD),
        'stage_pill_new': stage.count(PILL_TEXT_NEW),
        'devtools_planned': sec.count(DEVTOOLS_PLANNED),
        'live': sec.count(LIVE_PLANNED),
        'record': sec.count(RECORD_PLANNED),
        'type': sec.count(TYPE_PLANNED),
        'status': sec.count(STATUS_PLANNED),
        'st_planned': sec.count('<span class="st planned"'),
        'not_verified': sec.count('Not verified'),
        'not_verified_pill': sec.count(NV_PILL),
        'passes': sec.count('Pass '),
        'pin': sec.count(PIN),
        'stale_old': sec.count(STALE_OLD),
        'stale_new': sec.count(STALE_NEW),
        'b_old': sec.count(B_OLD),
        'b_new': sec.count(B_NEW),
        'open_old': cap.count(OPEN_P2_OLD) + cap.count(OPEN_U_OLD),
        'open_new': cap.count(OPEN_P2_NEW) + cap.count(OPEN_U_NEW),
        'android_old': cap.count(ANDROID_SENT_OLD),
        'android_new': cap.count(ANDROID_SENT_NEW),
        'un_drawer_old': cap.count(UN_DRAWER_OLD_FULL),
        'un_drawer_new': cap.count(UN_DRAWER_NEW_FULL),
        'un_read_old': cap.count(UN_READ_OLD),
        'un_read_new': cap.count(UN_READ_NEW),
        'un_mock_old': cap.count(UN_MOCK_OLD),
        'un_mock_new': cap.count(UN_MOCK_NEW),
    }


def before_counts(sid):
    stale = 1 if sid in STALE_TARGET_SIDS else 0
    opened = 1 if sid in STALE_ABSENT_SIDS else 0
    return {
        'planned': BEFORE_PLANNED[sid],
        'label_planned': 1,
        'label_beta': 0,
        'stage_pill_old': 1,
        'stage_pill_new': 0,
        'devtools_planned': 2 if sid in STALE_TARGET_SIDS else 1,
        'live': 1,
        'record': 1,
        'type': 1,
        'status': 1,
        'st_planned': 6 if sid == UNAVAILABLE else 5,
        'not_verified': NV_COUNTS[sid],
        'not_verified_pill': NV_PILL_COUNTS[sid],
        'passes': PASSES_BEFORE[sid],
        'pin': 0,
        'stale_old': stale,
        'stale_new': 0,
        'b_old': stale,
        'b_new': 0,
        'open_old': opened,
        'open_new': 0,
        'android_old': 1 if sid == P2_APPEARANCE_ANDROID else 0,
        'android_new': 0,
        'un_drawer_old': 1 if sid == UNAVAILABLE else 0,
        'un_drawer_new': 0,
        'un_read_old': 1 if sid == UNAVAILABLE else 0,
        'un_read_new': 0,
        'un_mock_old': 1 if sid == UNAVAILABLE else 0,
        'un_mock_new': 0,
    }


def after_counts(sid):
    stale = 1 if sid in STALE_TARGET_SIDS else 0
    opened = 1 if sid in STALE_ABSENT_SIDS else 0
    return {
        'planned': AFTER_PLANNED[sid],
        'label_planned': 0,
        'label_beta': 1,
        'stage_pill_old': 1 if sid == UNAVAILABLE else 0,
        'stage_pill_new': 0 if sid == UNAVAILABLE else 1,
        'devtools_planned': 1 if sid == UNAVAILABLE else 0,
        'live': 1,
        'record': 1,
        'type': 1,
        'status': 1,
        'st_planned': 6 if sid == UNAVAILABLE else 5,
        'not_verified': NV_COUNTS[sid],
        'not_verified_pill': NV_PILL_COUNTS[sid],
        'passes': PASSES_BEFORE[sid] + 1,
        'pin': 1,
        'stale_old': 0,
        'stale_new': stale,
        'b_old': 0,
        'b_new': stale,
        'open_old': 0,
        'open_new': opened,
        'android_old': 0,
        'android_new': 1 if sid == P2_APPEARANCE_ANDROID else 0,
        'un_drawer_old': 0,
        'un_drawer_new': 1 if sid == UNAVAILABLE else 0,
        'un_read_old': 0,
        'un_read_new': 1 if sid == UNAVAILABLE else 0,
        'un_mock_old': 0,
        'un_mock_new': 1 if sid == UNAVAILABLE else 0,
    }


def build_caption(cap, sid, page):
    if sid == UNAVAILABLE:
        out = sub1(cap, OPEN_U_OLD, OPEN_U_NEW, page + ' caption opening ' + sid)
        out = sub1(out, UN_DRAWER_OLD, UN_DRAWER_NEW,
                   page + ' caption 404 sentence ' + sid)
        out = sub1(out, UN_READ_OLD, UN_READ_NEW,
                   page + ' caption read sentence ' + sid)
        out = sub1(out, UN_MOCK_OLD, UN_MOCK_NEW,
                   page + ' caption mock sentence ' + sid)
    elif sid in P2_SIDS:
        out = sub1(cap, OPEN_P2_OLD, OPEN_P2_NEW,
                   page + ' caption opening ' + sid)
        if sid == P2_APPEARANCE_ANDROID:
            out = sub1(out, ANDROID_SENT_OLD, ANDROID_SENT_NEW,
                       page + ' caption Android service sentence ' + sid)
    else:
        out = sub1(cap, STALE_OLD, STALE_NEW, page + ' caption stale ' + sid)
        out = sub1(out, B_OLD, B_NEW, page + ' caption panel sentence ' + sid)
    assert not out.endswith(' '), (sid, 'caption ends with a space')
    out = out + PIN_SENTENCE
    assert out.endswith(PIN_SENTENCE), (sid, 'pin is not the caption ending')
    assert out.count(PIN) == 1, (sid, 'pin count')
    return out


def counts_differ(page, sid, cap, found, wanted):
    print('%s: section %s counts differ before the edit' % (page, sid))
    print('wanted: %s' % wanted)
    print('found: %s' % found)
    print('caption: %s' % cap)
    sys.exit(1)


def preflight_section(sec, sid, page):
    """Print the caption and stop before any write if an exact string is missing."""
    assert sec.startswith('<section id="%s">' % sid), sid
    assert sec.endswith('</section>'), sid
    _, _, cap = caption_of(sec, sid)

    n = sec.count(LABEL_PLANNED)
    if n != 1 or h2_label(sec, sid) != 'Planned':
        missing(page, sid, cap, 'Planned h2 label', LABEL_PLANNED, n)
    n = sec.count(LABEL_BETA)
    if n != 0:
        missing(page, sid, cap, 'Beta h2 label before the edit', 0, n)

    stage = stage_of(sec, sid)
    n = stage.count(PILL_TEXT_OLD)
    if n != 1:
        missing(page, sid, cap, 'stage Device tools pill', PILL_TEXT_OLD, n)
    n = stage.count(PILL_TEXT_NEW)
    if n != 0:
        missing(page, sid, cap, 'new stage pill text before the edit',
                PILL_TEXT_NEW, n)

    if sid in STALE_TARGET_SIDS:
        n = cap.count(STALE_OLD)
        if n != 1:
            missing(page, sid, cap, 'stale paragraph', STALE_OLD, n)
        n = cap.count(B_OLD)
        if n != 1:
            missing(page, sid, cap, 'panel sentence', B_OLD, n)
        if cap.count(STALE_NEW) or cap.count(B_NEW):
            missing(page, sid, cap, 'new caption text before the edit',
                    'no new stale paragraph or panel sentence',
                    cap.count(STALE_NEW) + cap.count(B_NEW))
    else:
        n = cap.count(STALE_OLD)
        if n != 0:
            missing(page, sid, cap, 'stale paragraph before the edit', 0, n)
        n = cap.count(B_OLD)
        if n != 0:
            missing(page, sid, cap, 'panel sentence before the edit', 0, n)

    if sid == UNAVAILABLE:
        n = cap.count(OPEN_U_OLD)
        if n != 1 or not cap.startswith(OPEN_U_OLD):
            missing(page, sid, cap, 'caption opening', OPEN_U_OLD, n)
    elif sid in P2_SIDS:
        n = cap.count(OPEN_P2_OLD)
        if n != 1 or not cap.startswith(OPEN_P2_OLD):
            missing(page, sid, cap, 'caption opening', OPEN_P2_OLD, n)
    elif cap.startswith('Planned (H26'):
        missing(page, sid, cap, 'caption opening rule',
                'no Planned (H26) opening on page 1', 1)

    if sid == P2_APPEARANCE_ANDROID:
        n = cap.count(ANDROID_SENT_OLD)
        if n != 1:
            missing(page, sid, cap, 'Android service sentence',
                    ANDROID_SENT_OLD, n)
        n = cap.count(ANDROID_SENT_NEW)
        if n != 0:
            missing(page, sid, cap, 'new Android service sentence before the edit',
                    ANDROID_SENT_NEW, n)
    elif sid == UNAVAILABLE:
        n = cap.count(UN_DRAWER_OLD_FULL)
        if n != 1:
            missing(page, sid, cap, '404 drawer sentence',
                    UN_DRAWER_OLD_FULL, n)
        n = cap.count(UN_DRAWER_OLD)
        if n != 1:
            missing(page, sid, cap, '404 drawer clause', UN_DRAWER_OLD, n)
        n = cap.count(UN_DRAWER_NEW_FULL)
        if n != 0:
            missing(page, sid, cap, 'new 404 drawer sentence before the edit',
                    UN_DRAWER_NEW_FULL, n)
        n = cap.count(UN_READ_OLD)
        if n != 1:
            missing(page, sid, cap, 'no-route read sentence', UN_READ_OLD, n)
        n = cap.count(UN_READ_NEW)
        if n != 0:
            missing(page, sid, cap, 'new no-route read sentence before the edit',
                    UN_READ_NEW, n)
        n = cap.count(UN_MOCK_OLD)
        if n != 1:
            missing(page, sid, cap, 'mock sentence', UN_MOCK_OLD, n)
        n = cap.count(UN_MOCK_NEW)
        if n != 0:
            missing(page, sid, cap, 'new mock sentence before the edit',
                    UN_MOCK_NEW, n)

    n = cap.count(PIN)
    if n != 0 or cap.count(PIN_SENTENCE):
        missing(page, sid, cap, 'pass-257 pin before the edit', 0, n)
    if cap.endswith(' '):
        missing(page, sid, cap, 'caption trailing space before the edit',
                'a caption without a trailing space', 1)

    n = sec.count('Pass ')
    if n != PASSES_BEFORE[sid]:
        missing(page, sid, cap, 'pass pins in the section', PASSES_BEFORE[sid],
                n)

    found = measure_section(sec, sid)
    wanted = before_counts(sid)
    if found != wanted:
        counts_differ(page, sid, cap, found, wanted)
    assert imbalance(sec) == (0, 0), (sid, 'section is unbalanced', imbalance(sec))
    return cap, build_caption(cap, sid, page)


def verify_section(sec, sid, page):
    assert sec.startswith('<section id="%s">' % sid), sid
    assert sec.endswith('</section>'), sid
    assert h2_label(sec, sid) == 'Beta', sid
    assert sec.count(LABEL_PLANNED) == 0, (sid, 'Planned label remains')
    assert sec.count(LABEL_BETA) == 1, (sid, 'Beta label', sec.count(LABEL_BETA))

    _, _, cap = caption_of(sec, sid)
    assert cap.count(PIN) == 1, (sid, 'pin', cap.count(PIN))
    assert cap.endswith(PIN_SENTENCE), (sid, 'caption does not end with the pin')
    assert cap.count('Pass 257') == 1, (sid, 'pass-257 sentence')
    assert cap.count('Planned (H26') == 0, (sid, 'old caption opening remains')
    assert cap.count(STALE_OLD) == 0, (sid, 'old stale paragraph remains')
    assert cap.count(B_OLD) == 0, (sid, 'old panel sentence remains')

    if sid in STALE_TARGET_SIDS:
        assert cap.count(STALE_NEW) == 1, (sid, 'new stale paragraph')
        assert cap.count(B_NEW) == 1, (sid, 'new panel sentence')
    else:
        assert cap.count(STALE_NEW) == 0, (sid, 'new stale paragraph')
        assert cap.count(B_NEW) == 0, (sid, 'new panel sentence')

    if sid == UNAVAILABLE:
        assert cap.startswith(OPEN_U_NEW), (sid, 'new caption opening')
        assert cap.count(OPEN_U_OLD) == 0, (sid, 'old caption opening')
    elif sid in P2_SIDS:
        assert cap.startswith(OPEN_P2_NEW), (sid, 'new caption opening')
        assert cap.count(OPEN_P2_OLD) == 0, (sid, 'old caption opening')
    else:
        assert not cap.startswith('Beta (H26'), (sid, 'caption opening')

    if sid == P2_APPEARANCE_ANDROID:
        assert cap.count(ANDROID_SENT_OLD) == 0, (sid, 'old Android sentence')
        assert cap.count(ANDROID_SENT_NEW) == 1, (sid, 'new Android sentence')
    elif sid == UNAVAILABLE:
        assert cap.count(UN_DRAWER_OLD_FULL) == 0, (sid, 'old 404 sentence')
        assert cap.count(UN_DRAWER_OLD) == 0, (sid, 'old 404 clause')
        assert cap.count(UN_DRAWER_NEW_FULL) == 1, (sid, 'new 404 sentence')
        assert cap.count(UN_DRAWER_NEW) == 1, (sid, 'new 404 clause')
        assert cap.count(UN_READ_OLD) == 0, (sid, 'old read sentence')
        assert cap.count(UN_READ_NEW) == 1, (sid, 'new read sentence')
        assert cap.count(UN_MOCK_OLD) == 0, (sid, 'old mock sentence')
        assert cap.count(UN_MOCK_NEW) == 1, (sid, 'new mock sentence')

    stage = stage_of(sec, sid)
    if sid == UNAVAILABLE:
        assert stage.count(PILL_TEXT_OLD) == 1, (sid, 'unavailable stage pill')
        assert stage.count(PILL_TEXT_NEW) == 0, (sid, 'unavailable stage pill')
    else:
        assert stage.count(PILL_TEXT_OLD) == 0, (sid, 'old stage pill remains')
        assert stage.count(PILL_TEXT_NEW) == 1, (sid, 'new stage pill',
                                                 stage.count(PILL_TEXT_NEW))

    found = measure_section(sec, sid)
    wanted = after_counts(sid)
    if found != wanted:
        counts_differ(page, sid, cap, found, wanted)
    assert imbalance(sec) == (0, 0), (sid, 'section is unbalanced', imbalance(sec))


def edit_section(sec, sid, page):
    cap, cap_new = preflight_section(sec, sid, page)

    out = sub1(sec, LABEL_PLANNED, LABEL_BETA, page + ' label ' + sid)
    if sid != UNAVAILABLE:
        out = sub1(out, PILL_TEXT_OLD, PILL_TEXT_NEW, page + ' stage pill ' + sid)
    out = set_caption(out, sid, cap, cap_new)
    verify_section(out, sid, page)

    # Reversing the exact replacements restores the section byte for byte.
    rev = sub1(out, '<p>%s</p>' % cap_new, '<p>%s</p>' % cap,
               'reverse caption ' + sid)
    if sid != UNAVAILABLE:
        rev = sub1(rev, PILL_TEXT_NEW, PILL_TEXT_OLD,
                   'reverse stage pill ' + sid)
    rev = sub1(rev, LABEL_BETA, LABEL_PLANNED, 'reverse label ' + sid)
    assert rev == sec, (sid, 'section changed beyond the exact replacements')
    return out, cap, cap_new


def section_state(sec, sid, page):
    cap = caption_of(sec, sid)[2]
    stage = stage_of(sec, sid)
    if (h2_label(sec, sid) == 'Beta' and cap.count(PIN) == 1
            and cap.endswith(PIN_SENTENCE)
            and stage.count(PILL_TEXT_OLD) == (1 if sid == UNAVAILABLE else 0)
            and stage.count(PILL_TEXT_NEW) == (0 if sid == UNAVAILABLE else 1)):
        return 'new'
    if (h2_label(sec, sid) == 'Planned' and cap.count(PIN) == 0
            and stage.count(PILL_TEXT_OLD) == 1
            and stage.count(PILL_TEXT_NEW) == 0):
        return 'old'
    missing(page, sid, cap, 'section state',
            'a fully planned or fully applied section', 0)


# ------------------------------------------------------------------------------------------------ read both pages
page1_before = read_text(READ1)
page1_bytes = page1_before.encode('utf-8')
with open(READ1, 'rb') as f:
    assert f.read() == page1_bytes, 'page 1 did not read back byte for byte'
page1_sha = sha256(page1_bytes)
page1_len = len(page1_bytes)

page2_before = read_text(READ2)
page2_bytes = page2_before.encode('utf-8')
with open(READ2, 'rb') as f:
    assert f.read() == page2_bytes, 'page 2 did not read back byte for byte'
page2_sha = sha256(page2_bytes)
page2_len = len(page2_bytes)

assert page1_before.startswith('<title>Orbyn Engineer Designs</title>'), 'not page 1'
assert not page1_before.startswith('<!doctype html>'), 'page 1 must not carry a skeleton'
assert page2_before.startswith('<!doctype html>'), 'not page 2'
ids1_before = section_ids(page1_before)
ids2_before = section_ids(page2_before)
assert len(ids1_before) == EXPECTED_P1_SECTIONS, len(ids1_before)
assert len(set(ids1_before)) == EXPECTED_P1_SECTIONS, 'page 1 section ids are not unique'
assert len(ids2_before) == EXPECTED_P2_SECTIONS, len(ids2_before)
assert len(set(ids2_before)) == EXPECTED_P2_SECTIONS, 'page 2 section ids are not unique'
assert page1_before.count('<section id=') == EXPECTED_P1_SECTIONS
assert page1_before.count('</section>') == EXPECTED_P1_SECTIONS
assert page2_before.count('<section id=') == EXPECTED_P2_SECTIONS
assert page2_before.count('</section>') == EXPECTED_P2_SECTIONS
all_ids1_before = id_attributes(page1_before)
all_ids2_before = id_attributes(page2_before)
assert all_ids2_before == list(dict.fromkeys(all_ids2_before)), (
    'page 2 has a duplicate id before the edit')
for _sid in P1_SIDS:
    assert ids1_before.count(_sid) == 1, _sid
    assert ids2_before.count(_sid) == 0, (_sid, 'on page 2')
    assert page1_before.count('id="%s"' % _sid) == 1, (_sid, 'id count')
for _sid in P2_SIDS:
    assert ids2_before.count(_sid) == 1, _sid
    assert ids1_before.count(_sid) == 0, (_sid, 'on page 1')
    assert page2_before.count('id="%s"' % _sid) == 1, (_sid, 'id count')
assert page1_len < PAGE1_LIMIT, (page1_len, PAGE1_LIMIT)
assert page2_len < PAGE2_LIMIT, (page2_len, PAGE2_LIMIT)
assert imbalance(page1_before) == (0, 0), ('page 1 is unbalanced', imbalance(page1_before))
assert imbalance(page2_before) == (0, 0), ('page 2 is unbalanced', imbalance(page2_before))
old = {sid: read_section(page1_before, sid) for sid in P1_SIDS}
old.update({sid: read_section(page2_before, sid) for sid in P2_SIDS})

# The TOC links exist once each. No target link carries the marker, so each is
# printed and left unchanged; a marker is supported and dropped if it appears.
toc1_old = {}
for _sid in P1_SIDS:
    toc1_old[_sid] = toc_link(page1_before, _sid, 'page 1')
toc1_new = {sid: toc_dropped(link) for sid, link in toc1_old.items()}
for _sid in P1_SIDS:
    _link = toc1_old[_sid]
    if toc1_new[_sid] != _link:
        print('page 1 TOC link for %s: %s (will drop the Planned marker)'
              % (_sid, _link))
    else:
        print('page 1 TOC link for %s has no " (Planned)" marker (left unchanged): %s'
              % (_sid, _link))
toc2_old = {}
for _sid in P2_SIDS:
    _link = toc_link(page2_before, _sid, 'page 2')
    if not _link.endswith(TOC_SUFFIX + '</a>'):
        print('page 2 TOC link for %s has no " (Planned)" marker (left unchanged): %s'
              % (_sid, _link))
    toc2_old[_sid] = _link
toc2_new = {sid: toc_dropped(link) for sid, link in toc2_old.items()}
for _sid in P2_SIDS:
    if toc2_new[_sid] != toc2_old[_sid]:
        print('page 2 TOC link for %s: %s (will drop the Planned marker)'
              % (_sid, toc2_old[_sid]))
assert toc2_old == {sid: toc_dropped(link) for sid, link in toc2_old.items()}
assert sum(blen(toc1_new[sid]) - blen(toc1_old[sid])
           for sid in P1_SIDS) == P1_TOC_NET

states = {sid: section_state(old[sid], sid, 'page 1') for sid in P1_SIDS}
states.update({sid: section_state(old[sid], sid, 'page 2') for sid in P2_SIDS})
old_count = sum(1 for state in states.values() if state == 'old')
new_count = sum(1 for state in states.values() if state == 'new')
assert old_count + new_count == 11, states
if old_count not in (0, 11):
    _sid = next(sid for sid in ALL_SIDS if states[sid] == 'old')
    _cap = caption_of(old[_sid], _sid)[2]
    missing('page 1' if _sid in P1_SIDS else 'page 2', _sid, _cap,
            'all eleven sections old or all eleven applied',
            '11 old or 11 new sections', old_count)
APPLIED = old_count == 0
assert APPLIED == (new_count == 11)

stale_targets = []
stale_absent = []
if APPLIED:
    assert page1_before.count(STALE_OLD) == 1, page1_before.count(STALE_OLD)
    assert page1_before.count(STALE_NEW) == 7, page1_before.count(STALE_NEW)
    assert page1_before.count(B_OLD) == 1, page1_before.count(B_OLD)
    assert page1_before.count(B_NEW) == 7, page1_before.count(B_NEW)
    assert page1_before.count('Pass 257') == 8, page1_before.count('Pass 257')
    assert page2_before.count('Pass 257') == 3, page2_before.count('Pass 257')
    for _sid in P1_SIDS:
        assert page1_before.count(toc1_old[_sid]) == 1, (_sid, 'TOC link')
        assert toc1_new[_sid] == toc1_old[_sid], (_sid, 'TOC link changed')
    for _sid in P2_SIDS:
        assert page2_before.count(toc2_old[_sid]) == 1, (_sid, 'TOC link')
        assert toc2_new[_sid] == toc2_old[_sid], (_sid, 'TOC link changed')
    print('already applied: the stale paragraph is replaced in the seven target '
          'captions; the untouched device-tools-accessibility frame keeps the '
          'one copy on page 1')
    stale_absent = list(STALE_ABSENT_SIDS)
else:
    assert page1_before.count(PIN) == 0 and page2_before.count(PIN) == 0
    assert page2_before.count(STALE_OLD) == 0
    assert page2_before.count(B_OLD) == 0
    assert page1_before.count('Pass 257') == 0
    assert page2_before.count('Pass 257') == 0
    for _sid in ALL_SIDS:
        _cap = caption_of(old[_sid], _sid)[2]
        _page = 'page 1' if _sid in P1_SIDS else 'page 2'
        if _sid in STALE_TARGET_SIDS:
            if _cap.count(STALE_OLD) != 1:
                missing(_page, _sid, _cap, 'stale paragraph', STALE_OLD,
                        _cap.count(STALE_OLD))
            if _cap.count(B_OLD) != 1:
                missing(_page, _sid, _cap, 'panel sentence', B_OLD,
                        _cap.count(B_OLD))
            stale_targets.append(_sid)
            print('stale paragraph present in %s %s' % (_page, _sid))
        else:
            if _cap.count(STALE_OLD) != 0:
                missing(_page, _sid, _cap, 'stale paragraph before the edit', 0,
                        _cap.count(STALE_OLD))
            if _cap.count(B_OLD) != 0:
                missing(_page, _sid, _cap, 'panel sentence before the edit', 0,
                        _cap.count(B_OLD))
            stale_absent.append(_sid)
            print('stale paragraph absent from %s %s (printed):' % (_page, _sid))
            print('caption: %s' % _cap)
    assert len(stale_targets) == 7, stale_targets
    assert stale_targets == list(STALE_TARGET_SIDS), stale_targets
    assert stale_absent == list(STALE_ABSENT_SIDS), stale_absent
    # Seven of the eleven edited captions carry the paragraph. Page 1 holds
    # eight copies; the eighth is the untouched device-tools-accessibility
    # frame, which this pass must not edit. Assert all eight on page 1 and the
    # seven edited ones, and print the four edited captions without it above.
    assert page1_before.count(STALE_OLD) >= 8, page1_before.count(STALE_OLD)
    assert page1_before.count(B_OLD) == 8, page1_before.count(B_OLD)
    print('stale paragraph: %d of the 11 target captions (page 1 carries 8, '
          'including the untouched device-tools-accessibility frame)'
          % len(stale_targets))

# ------------------------------------------------------------------------------------------------ already applied
if APPLIED:
    for sid in ALL_SIDS:
        verify_section(old[sid], sid, 'page 1' if sid in P1_SIDS else 'page 2')
        assert measure_section(old[sid], sid) == after_counts(sid), (
            sid, measure_section(old[sid], sid))
    counts1_before = {sid: measure_section(old[sid], sid) for sid in P1_SIDS}
    counts1_after = dict(counts1_before)
    counts2_before = {sid: measure_section(old[sid], sid) for sid in P2_SIDS}
    counts2_after = dict(counts2_before)
    sizes1_before = {sid: blen(old[sid]) for sid in P1_SIDS}
    sizes1_after = dict(sizes1_before)
    sizes2_before = {sid: blen(old[sid]) for sid in P2_SIDS}
    sizes2_after = dict(sizes2_before)
    page1_after = page1_before
    page1_after_bytes = page1_bytes
    page1_after_len = page1_len
    page1_after_sha = page1_sha
    page2_after = page2_before
    page2_after_bytes = page2_bytes
    page2_after_len = page2_len
    page2_after_sha = page2_sha
    page1_delta = 0
    page2_delta = 0
    with open(READ1, 'rb') as f:
        assert f.read() == page1_bytes, 'page 1 changed on a re-run'
    with open(READ2, 'rb') as f:
        assert f.read() == page2_bytes, 'page 2 changed on a re-run'
    assert os.path.getsize(READ1) == page1_len, 'page 1 size changed on a re-run'
    assert os.path.getsize(READ2) == page2_len, 'page 2 size changed on a re-run'
    assert len(section_ids(page1_before)) == EXPECTED_P1_SECTIONS
    assert len(section_ids(page2_before)) == EXPECTED_P2_SECTIONS
    print('already applied')
else:
    # -------------------------------------------------------------------------------------------- preflight
    for sid in P1_SIDS:
        _cap, _new_cap = preflight_section(old[sid], sid, 'page 1')
        assert page1_before.count('<p>%s</p>' % _cap) == 1
    for sid in P2_SIDS:
        _cap, _new_cap = preflight_section(old[sid], sid, 'page 2')
        assert page2_before.count('<p>%s</p>' % _cap) == 1

    counts1_before = {sid: measure_section(old[sid], sid) for sid in P1_SIDS}
    for sid in P1_SIDS:
        assert counts1_before[sid] == before_counts(sid), (
            sid, counts1_before[sid])
    counts2_before = {sid: measure_section(old[sid], sid) for sid in P2_SIDS}
    for sid in P2_SIDS:
        assert counts2_before[sid] == before_counts(sid), (
            sid, counts2_before[sid])

    # -------------------------------------------------------------------------------------------- edits
    new = {}
    for sid in P1_SIDS:
        new[sid] = edit_section(old[sid], sid, 'page 1')[0]
    for sid in P2_SIDS:
        new[sid] = edit_section(old[sid], sid, 'page 2')[0]

    sizes1_before = {sid: blen(old[sid]) for sid in P1_SIDS}
    sizes1_after = {sid: blen(new[sid]) for sid in P1_SIDS}
    sizes2_before = {sid: blen(old[sid]) for sid in P2_SIDS}
    sizes2_after = {sid: blen(new[sid]) for sid in P2_SIDS}

    # -------------------------------------------------------------------------------------------- page 1 edit
    page1_after = page1_before
    for sid in P1_SIDS:
        page1_after = sub1(page1_after, old[sid], new[sid], 'page 1 ' + sid)
    for sid in P1_SIDS:
        if toc1_new[sid] != toc1_old[sid]:
            page1_after = sub1(page1_after, toc1_old[sid], toc1_new[sid],
                               'page 1 TOC ' + sid)
    assert page1_after != page1_before
    assert section_ids(page1_after) == ids1_before, 'page 1 section ids or order changed'
    assert page1_after.count('<section id=') == EXPECTED_P1_SECTIONS
    assert page1_after.count('</section>') == EXPECTED_P1_SECTIONS
    assert page1_after.count(PIN) == 8, page1_after.count(PIN)
    assert page1_after.count(PIN_SENTENCE) == 8, page1_after.count(PIN_SENTENCE)
    assert page1_after.count('Pass 257') == 8, page1_after.count('Pass 257')
    assert page1_after.count(LABEL_PLANNED) == page1_before.count(LABEL_PLANNED) - 8, (
        'Planned h2 labels outside the target sections changed')
    assert page1_after.count(LABEL_BETA) == page1_before.count(LABEL_BETA) + 8, (
        'Beta h2 labels outside the target sections changed')
    assert page1_after.count('Planned') == page1_before.count('Planned') - 46, (
        'Planned words outside the target sections changed')
    assert page1_after.count('Planned (H26') == page1_before.count(
        'Planned (H26') - 8, 'old caption openings outside the targets changed'
    assert page1_after.count(STALE_OLD) == 1, page1_after.count(STALE_OLD)
    assert page1_after.count(STALE_NEW) == 7, page1_after.count(STALE_NEW)
    assert page1_after.count(B_OLD) == 1, page1_after.count(B_OLD)
    assert page1_after.count(B_NEW) == 7, page1_after.count(B_NEW)
    assert page1_after.count(DEVTOOLS_PLANNED) == page1_before.count(
        DEVTOOLS_PLANNED) - 14, 'Device tools · Planned words changed elsewhere'
    assert page1_after.count(PILL_TEXT_OLD) == page1_before.count(
        PILL_TEXT_OLD) - 7, 'stage Planned pill left in a target section'
    assert page1_after.count(PILL_TEXT_NEW) == page1_before.count(
        PILL_TEXT_NEW) + 7, 'stage Device tools pill changed elsewhere'
    assert page1_after.count('Not verified') == page1_before.count(
        'Not verified'), 'Not verified words changed'
    assert page1_after.count(NV_PILL) == page1_before.count(NV_PILL), (
        'Not verified pills changed')
    assert page1_after.count(LIVE_PLANNED) == page1_before.count(LIVE_PLANNED), (
        'Live screen pills changed')
    assert page1_after.count(RECORD_PLANNED) == page1_before.count(RECORD_PLANNED), (
        'Record pills changed')
    assert page1_after.count(TYPE_PLANNED) == page1_before.count(TYPE_PLANNED), (
        'Type text pills changed')
    assert page1_after.count(STATUS_PLANNED) == page1_before.count(STATUS_PLANNED), (
        'status Planned pills changed')
    assert page1_after.count(BODY_PLANNED) == page1_before.count(BODY_PLANNED), (
        'body Planned pills changed')
    assert page1_after.count('<span class="st planned"') == page1_before.count(
        '<span class="st planned"'), 'Planned pill markup changed'
    for _sid in P1_SIDS:
        assert page1_after.count(toc1_old[_sid]) == 0 if toc1_new[_sid] != toc1_old[_sid] else True
        assert page1_after.count(toc1_new[_sid]) == 1, (_sid, 'new TOC link count')
        assert page1_after.count('href="#%s"' % _sid) == 1, (_sid, 'href count')
        assert page1_after.count('id="%s"' % _sid) == 1, (_sid, 'id count')

    for sid in P1_SIDS:
        verify_section(new[sid], sid, 'page 1')
        assert measure_section(new[sid], sid) == after_counts(sid), sid
    for sid in P2_SIDS:
        verify_section(new[sid], sid, 'page 2')
        assert measure_section(new[sid], sid) == after_counts(sid), sid

    # Nothing outside the eight page-1 sections and the eight TOC links moved.
    _p1_old_pieces = [('page 1 ' + sid, old[sid]) for sid in P1_SIDS]
    _p1_old_pieces += [('page 1 TOC ' + sid, toc1_old[sid]) for sid in P1_SIDS]
    _p1_new_pieces = [('page 1 ' + sid, new[sid]) for sid in P1_SIDS]
    _p1_new_pieces += [('page 1 TOC ' + sid, toc1_new[sid]) for sid in P1_SIDS]
    assert outside_chunks(page1_after, _p1_new_pieces) == outside_chunks(
        page1_before, _p1_old_pieces), (
        'page 1 bytes outside the target sections and TOC links changed')
    reverted = page1_after
    for sid in reversed(P1_SIDS):
        reverted = sub1(reverted, new[sid], old[sid], 'reverse page 1 ' + sid)
    for sid in reversed(P1_SIDS):
        if toc1_new[sid] != toc1_old[sid]:
            reverted = sub1(reverted, toc1_new[sid], toc1_old[sid],
                            'reverse page 1 TOC ' + sid)
    assert reverted == page1_before, 'page 1 changed outside the target sections'
    assert page1_before.count('\n') == page1_after.count('\n'), (
        'page 1 newline count changed')
    assert page1_before.count('\r') == page1_after.count('\r'), (
        'page 1 carriage-return count changed')
    assert page1_before.endswith('\n') == page1_after.endswith('\n'), (
        'page 1 trailing newline changed')

    page1_after_bytes = page1_after.encode('utf-8')
    page1_after_len = len(page1_after_bytes)
    page1_delta = page1_after_len - page1_len
    actual1_deltas = {sid: blen(new[sid]) - blen(old[sid]) for sid in P1_SIDS}
    assert actual1_deltas == P1_SECTION_DELTAS, actual1_deltas
    actual1_toc_delta = sum(blen(toc1_new[sid]) - blen(toc1_old[sid])
                            for sid in P1_SIDS)
    assert actual1_toc_delta == P1_TOC_NET, (actual1_toc_delta, P1_TOC_NET)
    assert page1_delta == P1_NET, (page1_delta, P1_NET)
    assert page1_delta < GROWTH_LIMIT, (page1_delta, GROWTH_LIMIT)
    assert page1_after_len < PAGE1_LIMIT, (page1_after_len, PAGE1_LIMIT)
    assert page1_after_len < page1_len + GROWTH_LIMIT, (
        page1_after_len, page1_len, GROWTH_LIMIT)
    assert sorted(id_attributes(page1_after)) == sorted(all_ids1_before), (
        'page 1 id attributes changed or duplicated')
    counts1_after = {sid: measure_section(new[sid], sid) for sid in P1_SIDS}
    for sid in P1_SIDS:
        assert counts1_after[sid] == after_counts(sid), sid
    page1_after_sha = sha256(page1_after_bytes)
    assert imbalance(page1_after) == (0, 0), (
        'page 1 is unbalanced after the edit', imbalance(page1_after))

    # -------------------------------------------------------------------------------------------- page 2 edit
    page2_after = page2_before
    for sid in P2_SIDS:
        page2_after = sub1(page2_after, old[sid], new[sid], 'page 2 ' + sid)
    for sid in P2_SIDS:
        if toc2_new[sid] != toc2_old[sid]:
            page2_after = sub1(page2_after, toc2_old[sid], toc2_new[sid],
                               'page 2 TOC ' + sid)
    assert page2_after != page2_before
    assert section_ids(page2_after) == ids2_before, 'page 2 section ids or order changed'
    assert page2_after.count('<section id=') == EXPECTED_P2_SECTIONS
    assert page2_after.count('</section>') == EXPECTED_P2_SECTIONS
    assert page2_after.count(PIN) == 3, page2_after.count(PIN)
    assert page2_after.count(PIN_SENTENCE) == 3, page2_after.count(PIN_SENTENCE)
    assert page2_after.count('Pass 257') == 3, page2_after.count('Pass 257')
    assert page2_after.count(LABEL_PLANNED) == page2_before.count(LABEL_PLANNED) - 3, (
        'Planned h2 labels outside the target sections changed')
    assert page2_after.count(LABEL_BETA) == page2_before.count(LABEL_BETA) + 3, (
        'Beta h2 labels outside the target sections changed')
    assert page2_after.count('Planned') == page2_before.count('Planned') - 10, (
        'Planned words outside the target sections changed')
    assert page2_after.count('Planned (H26') == 0, page2_after.count('Planned (H26')
    assert page2_after.count(STALE_OLD) == 0
    assert page2_after.count(STALE_NEW) == 0
    assert page2_after.count(B_OLD) == 0
    assert page2_after.count(B_NEW) == 0
    assert page2_after.count(DEVTOOLS_PLANNED) == page2_before.count(
        DEVTOOLS_PLANNED) - 3, 'Device tools · Planned words changed elsewhere'
    assert page2_after.count(PILL_TEXT_OLD) == page2_before.count(
        PILL_TEXT_OLD) - 3, 'stage Planned pill left in a target section'
    assert page2_after.count(PILL_TEXT_NEW) == page2_before.count(
        PILL_TEXT_NEW) + 3, 'stage Device tools pill changed elsewhere'
    assert page2_after.count('Not verified') == page2_before.count(
        'Not verified'), 'Not verified words changed'
    assert page2_after.count(NV_PILL) == page2_before.count(NV_PILL), (
        'Not verified pills changed')
    assert page2_after.count(LIVE_PLANNED) == page2_before.count(LIVE_PLANNED), (
        'Live screen pills changed')
    assert page2_after.count(RECORD_PLANNED) == page2_before.count(RECORD_PLANNED), (
        'Record pills changed')
    assert page2_after.count(TYPE_PLANNED) == page2_before.count(TYPE_PLANNED), (
        'Type text pills changed')
    assert page2_after.count(STATUS_PLANNED) == page2_before.count(STATUS_PLANNED), (
        'status Planned pills changed')
    assert page2_after.count('<span class="st planned"') == page2_before.count(
        '<span class="st planned"'), 'Planned pill markup changed'
    for sid in P2_SIDS:
        assert page2_after.count(toc2_new[sid]) == 1, (sid, 'page 2 TOC link changed')
        assert page2_after.count('href="#%s"' % sid) == 1, (sid, 'href count')
        assert page2_after.count('id="%s"' % sid) == 1, (sid, 'id count')

    for sid in P2_SIDS:
        verify_section(new[sid], sid, 'page 2')
        assert measure_section(new[sid], sid) == after_counts(sid), sid

    # Nothing outside the three page-2 sections and their TOC links moved.
    _p2_old_pieces = [('page 2 ' + sid, old[sid]) for sid in P2_SIDS]
    _p2_old_pieces += [('page 2 TOC ' + sid, toc2_old[sid]) for sid in P2_SIDS]
    _p2_new_pieces = [('page 2 ' + sid, new[sid]) for sid in P2_SIDS]
    _p2_new_pieces += [('page 2 TOC ' + sid, toc2_new[sid]) for sid in P2_SIDS]
    assert outside_chunks(page2_after, _p2_new_pieces) == outside_chunks(
        page2_before, _p2_old_pieces), (
        'page 2 bytes outside the target sections and TOC links changed')
    reverted2 = page2_after
    for sid in reversed(P2_SIDS):
        reverted2 = sub1(reverted2, new[sid], old[sid], 'reverse page 2 ' + sid)
    for sid in reversed(P2_SIDS):
        if toc2_new[sid] != toc2_old[sid]:
            reverted2 = sub1(reverted2, toc2_new[sid], toc2_old[sid],
                             'reverse page 2 TOC ' + sid)
    assert reverted2 == page2_before, 'page 2 changed outside the target sections'
    assert page2_before.count('\n') == page2_after.count('\n'), (
        'page 2 newline count changed')
    assert page2_before.count('\r') == page2_after.count('\r'), (
        'page 2 carriage-return count changed')
    assert page2_before.endswith('\n') == page2_after.endswith('\n'), (
        'page 2 trailing newline changed')

    page2_after_bytes = page2_after.encode('utf-8')
    page2_after_len = len(page2_after_bytes)
    page2_delta = page2_after_len - page2_len
    actual2_deltas = {sid: blen(new[sid]) - blen(old[sid]) for sid in P2_SIDS}
    assert actual2_deltas == P2_SECTION_DELTAS, actual2_deltas
    actual2_toc_delta = sum(blen(toc2_new[sid]) - blen(toc2_old[sid])
                            for sid in P2_SIDS)
    assert actual2_toc_delta == 0, actual2_toc_delta
    assert page2_delta == P2_NET, (page2_delta, P2_NET)
    assert page2_delta < P2_GROWTH_LIMIT, (page2_delta, P2_GROWTH_LIMIT)
    assert page2_after_len < PAGE2_LIMIT, (page2_after_len, PAGE2_LIMIT)
    assert sorted(id_attributes(page2_after)) == sorted(all_ids2_before), (
        'page 2 id attributes changed or duplicated')
    counts2_after = {sid: measure_section(new[sid], sid) for sid in P2_SIDS}
    for sid in P2_SIDS:
        assert counts2_after[sid] == after_counts(sid), sid
    page2_after_sha = sha256(page2_after_bytes)
    assert imbalance(page2_after) == (0, 0), (
        'page 2 is unbalanced after the edit', imbalance(page2_after))

# ------------------------------------------------------------------------------------------------ reports
def report_page(name, sids, counts_before, counts_after, sizes_before,
                sizes_after, already, before_len, after_len, before_sha,
                after_sha, text):
    print('%s sections: %d%s'
          % (name, len(section_ids(text)), ' (unchanged)' if already else ''))
    for sid in sids:
        b, a = counts_before[sid], counts_after[sid]
        print('%s %s: %d -> %d bytes (%+d)'
              % (name, sid, sizes_before[sid], sizes_after[sid],
                 sizes_after[sid] - sizes_before[sid]))
        print('%s %s Planned words: %d -> %d'
              % (name, sid, b['planned'], a['planned']))
        print('%s %s h2 label: Planned %d -> %d, Beta %d -> %d'
              % (name, sid, b['label_planned'], a['label_planned'],
                 b['label_beta'], a['label_beta']))
        print('%s %s stage pill: Device tools · Planned %d -> %d, '
              'Device tools %d -> %d'
              % (name, sid, b['stage_pill_old'], a['stage_pill_old'],
                 b['stage_pill_new'], a['stage_pill_new']))
        print('%s %s other pills: Live screen · Planned %d -> %d, '
              'Record · Planned %d -> %d, Type text · Planned %d -> %d, '
              'status Planned %d -> %d (unchanged)'
              % (name, sid, b['live'], a['live'], b['record'], a['record'],
                 b['type'], a['type'], b['status'], a['status']))
        print('%s %s caption stale paragraph: old %d -> %d, new %d -> %d'
              % (name, sid, b['stale_old'], a['stale_old'],
                 b['stale_new'], a['stale_new']))
        print('%s %s caption panel sentence: old %d -> %d, new %d -> %d'
              % (name, sid, b['b_old'], a['b_old'], b['b_new'], a['b_new']))
        if b['android_old'] or a['android_old'] or b['android_new'] or a['android_new']:
            print('%s %s caption Android service sentence: old %d -> %d, '
                  'new %d -> %d'
                  % (name, sid, b['android_old'], a['android_old'],
                     b['android_new'], a['android_new']))
        if (b['un_drawer_old'] or a['un_drawer_old']
                or b['un_drawer_new'] or a['un_drawer_new']):
            print('%s %s caption unavailable sentences: 404 old %d -> %d, '
                  'new %d -> %d; read old %d -> %d, new %d -> %d; '
                  'mock old %d -> %d, new %d -> %d'
                  % (name, sid, b['un_drawer_old'], a['un_drawer_old'],
                     b['un_drawer_new'], a['un_drawer_new'],
                     b['un_read_old'], a['un_read_old'],
                     b['un_read_new'], a['un_read_new'],
                     b['un_mock_old'], a['un_mock_old'],
                     b['un_mock_new'], a['un_mock_new']))
        print('%s %s caption opening: old %d -> %d, new %d -> %d; pin %d -> %d'
              % (name, sid, b['open_old'], a['open_old'],
                 b['open_new'], a['open_new'], b['pin'], a['pin']))
        print('%s %s Not verified: %d -> %d (unchanged); pills %d -> %d'
              % (name, sid, b['not_verified'], a['not_verified'],
                 b['not_verified_pill'], a['not_verified_pill']))
    print('%s TOC links for the %d ids: no (Planned) marker, unchanged'
          % (name, len(sids)))
    print('%s target section bytes delta: %+d'
          % (name, sum(sizes_after[sid] - sizes_before[sid] for sid in sids)))
    print('%s bytes before: %d' % (name, before_len))
    print('%s bytes after: %d%s'
          % (name, after_len, ' (unchanged)' if already else ''))
    print('%s bytes delta: %+d' % (name, after_len - before_len))
    print('%s growth cap: after < before + %d: %s (headroom %+d)'
          % (name, GROWTH_LIMIT if name == 'page 1' else P2_GROWTH_LIMIT,
             after_len < before_len + (
                 GROWTH_LIMIT if name == 'page 1' else P2_GROWTH_LIMIT),
             before_len + (GROWTH_LIMIT if name == 'page 1' else P2_GROWTH_LIMIT)
             - after_len))
    print('%s bytes outside the target sections and TOC links: byte-identical%s'
          % (name, ' (unchanged)' if already else ''))
    print('%s sha256 before: %s' % (name, before_sha))
    print('%s sha256 after: %s%s'
          % (name, after_sha, ' (unchanged)' if already else ''))


# ------------------------------------------------------------------------------------------------ write
if APPLIED:
    print('page 1 already applied: nothing written')
    print('page 2 already applied: nothing written')
elif DRY:
    print('dry run: nothing written')
else:
    write_text(WRITE1, page1_after)
    write_text(WRITE2, page2_after)
    print('page 1 updated: %s' % WRITE1)
    print('page 2 updated: %s' % WRITE2)

# The bytes on disk are the ones just computed, and nothing else moved.
if APPLIED:
    with open(READ1, 'rb') as f:
        assert f.read() == page1_after_bytes, 'page 1 changed on a re-run'
    with open(READ2, 'rb') as f:
        assert f.read() == page2_after_bytes, 'page 2 changed on a re-run'
elif DRY:
    with open(READ1, 'rb') as f:
        assert f.read() == page1_bytes, 'page 1 changed on a dry run'
    with open(READ2, 'rb') as f:
        assert f.read() == page2_bytes, 'page 2 changed on a dry run'
else:
    with open(WRITE1, 'rb') as f:
        assert f.read() == page1_after_bytes, 'page 1 did not write back byte for byte'
    with open(WRITE2, 'rb') as f:
        assert f.read() == page2_after_bytes, 'page 2 did not write back byte for byte'
    assert sha256(open(WRITE1, 'rb').read()) == page1_after_sha
    assert sha256(open(WRITE2, 'rb').read()) == page2_after_sha
    assert os.path.getsize(WRITE1) == page1_after_len
    assert os.path.getsize(WRITE2) == page2_after_len

report_page('page 1', P1_SIDS, counts1_before, counts1_after, sizes1_before,
            sizes1_after, APPLIED, page1_len, page1_after_len, page1_sha,
            page1_after_sha, page1_after)
report_page('page 2', P2_SIDS, counts2_before, counts2_after, sizes2_before,
            sizes2_after, APPLIED, page2_len, page2_after_len, page2_sha,
            page2_after_sha, page2_after)
print('outside the eight page-1 target sections and the three page-2 target '
      'sections, and their TOC links: byte-identical')
if APPLIED:
    print('stale paragraph: already replaced in the seven target captions; '
          'absent from %s' % ', '.join(stale_absent))
else:
    print('stale paragraph: 7 of 11 target captions; absent from %s'
          % ', '.join(stale_absent))
print('page 1 bytes: %d -> %d (%+d)'
      % (page1_len, page1_after_len, page1_delta))
print('page 2 bytes: %d -> %d (%+d)'
      % (page2_len, page2_after_len, page2_delta))
print('page 1 sha256: %s' % page1_after_sha)
print('page 2 sha256: %s' % page2_after_sha)
if APPLIED:
    print('second run: page 1 and page 2 byte-identical (nothing written)')
