#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Engineer page 1, pass 262: the narrow Devices frames and the Float setting
go Planned -> Beta.

Every changed caption takes the pin "Pass 262 (app origin/main c705b7335)",
appended once at the end. Every target frame is read before it is touched; a
missing exact string prints the caption and exits 1, and nothing is written.

Page 1 (artifacts/engineer-designs.html):

  device-narrow-panel   Planned -> Beta. Opening: jsdom-tested at 320, 520 and
                        640 px (app pull request #2137, narrowFrames.test.tsx)
                        plus the Designer's layout measurement on the live copy
                        at fe0cf70fb. The "no test measures a width" clause is
                        replaced by what jsdom can and cannot say. The measured
                        numbers are given as read; what was not exercised is
                        named. The stage is not touched: a 320 px panel.

  device-narrow-window  Planned -> Beta. Same opening. The "no test draws the
                        Devices panel at 800 px" clause and the sentence "The
                        picture drew it docked beside the thread at 320 px" are
                        removed (the stage draws an overlay 380 px wide over the
                        right of an 800 px window and the thread keeps its
                        width, which is what was measured). Stage not touched.

  s-x-chat-float-off    Planned -> Beta. The "Planned: ... no test names the
                        row" opening becomes the Beta opening naming app pull
                        request #2138, ChatFloatRow.test.tsx (two tests) and
                        PreviewFloat.auto.test.tsx. The rest stays.

  s-x-chat-float-on     Planned -> Beta. Same opening; the sentence "No test
                        covers the effect either" is replaced by what the effect
                        tests assert (read-only float with Open in Browser panel
                        and Close; a page the person opened does not float;
                        nothing floats while the Browser panel is showing).

The table of contents has no Planned label for these four ids, so it is not
edited. Page 2 and the crew page are read and scanned only, never written; any
other frame that still says these four are Planned, or that no test names the
Float row or measures the narrow device widths, has its id printed and is not
edited.

--out-page1 PATH / --out-page2 PATH / --out-crew PATH read those copies instead
of the artifacts. Page 1 is written back to the page-1 path. --dry-run
exercises every assertion and writes nothing at all. A second run prints
"already applied" and writes nothing. If an exact string is missing, the
caption is printed and the script exits 1 without writing.

Size guard: page 1 must be < 16,600,000 bytes or the script exits 1; above
16,500,000 it prints a warning. The size is printed in every path.

Checks: page 1 and page 2 are balanced; the crew page carries a pre-existing
whole-document imbalance, asserted unchanged. Section ids are unique and keep
their order, no new duplicate id is introduced (page 1 carries the pre-existing
merge-strip-hint and pf-plan duplicates, left byte-identical), and the bytes
outside the four captions and four labels are proved unchanged by reverting the
replacements in memory.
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
CREW = os.path.join(ROOT, 'artifacts', 'crew-designs.html')

PIN = 'Pass 262 (app origin/main c705b7335)'
PIN_SENTENCE = ' ' + PIN + '.'
LSQ = '‘'
RSQ = '’'

PAGE1_SIZE_LIMIT = 16_600_000
PAGE1_SIZE_WARN = 16_500_000
PAGE2_LIMIT = 1_000_000
EXPECTED_P1_SECTIONS = 1733
EXPECTED_P2_SECTIONS = 34
EXPECTED_CREW_SECTIONS = 660
EXPECTED_P1_PLANNED = 313
EXPECTED_P1_BETA = 635
EXPECTED_P1_DUPS = {'merge-strip-hint': 11, 'pf-plan': 12}
EXPECTED_CREW_IMBALANCE = (13, 21)

LABEL_PLANNED = '<span class="sbb-label">Planned</span>'
LABEL_BETA = '<span class="sbb-label">Beta</span>'

IDS = (
    'device-narrow-panel',
    'device-narrow-window',
    's-x-chat-float-off',
    's-x-chat-float-on',
)

# ---------------------------------------------------------------------------
# New wording.
BETA_NARROW = (
    'Beta (jsdom-tested at 320, 520 and 640 px, app pull request #2137, '
    'narrowFrames.test.tsx; layout measured by the Designer on the live copy '
    'at fe0cf70fb, see below).'
)
BETA_FLOAT = (
    'Beta (jsdom-tested; app pull requests #2138, ChatFloatRow.test.tsx '
    + LSQ + 'draws Float pages agents open off by default, with its '
    'description' + RSQ + ' / ' + LSQ + 'turns on and off with one press each '
    'and keeps the choice in the UI preferences' + RSQ + ', and '
    'PreviewFloat.auto.test.tsx for the effect).'
)
MEASURED_SETUP = (
    'Measured by the Designer on the live copy (fe0cf70fb, browser, Dark, one '
    'Android device tab open, fake devices)'
)

# device-narrow-panel -------------------------------------------------------
PANEL_OLD_OPEN = 'Planned for layout. The service is built'
PANEL_NEW_OPEN = BETA_NARROW + ' The service is built'
PANEL_OLD_NOTEST = (
    '; no test measures a width (jsdom): DevicesPanel.test.tsx '
    + '“keeps the controls inside a phone-width panel” sets 320 px '
    'but only asserts the toolbar is visible.'
)
PANEL_NEW_NOTEST = '.'
PANEL_OLD_ONECOL = (
    ' At 320 px the panel is one column: the tab row scrolls sideways instead '
    'of wrapping, the stage takes the full width and the toolbar wraps '
    'instead of cutting a button off. Only the tab row scrolls sideways; '
    'nothing else does.'
)
PANEL_NEW_ONECOL = (
    ' By the stylesheet, which narrowFrames.test.tsx asserts: the tab row '
    'scrolls sideways instead of wrapping, the toolbar wraps instead of '
    'cutting a button off, and the stage is clipped to the panel. '
    + MEASURED_SETUP + ': in an 800 px window, dragging the panel edge to '
    'its minimum gives a 320 px panel; the tab row and the toolbar are 284 '
    'wide, the stage 282, nothing is wider than the panel, the page does not '
    'scroll sideways, and the six buttons fit on one row. jsdom has no '
    'layout, so the test does not measure widths. Not exercised: the toolbar '
    'wrap and the tab row' + RSQ + 's sideways scroll with many tabs (one tab '
    'only). The picture draws an iPhone 17 Pro tab with four buttons, docked '
    'beside the thread, as in a window wide enough to dock the panel; the '
    'measured Android tab had six buttons, and in an 800 px window the panel '
    'is an overlay (see device-narrow-window).'
)

# device-narrow-window ------------------------------------------------------
WINDOW_OLD_OPEN = 'Planned for layout. The service is built'
WINDOW_NEW_OPEN = BETA_NARROW + ' The service is built'
WINDOW_OLD_NODRAW = (
    ' (600 to 899 px is small, the panel an overlay) but no test draws the '
    'Devices panel at 800 px.'
)
WINDOW_NEW_NODRAW = ' (600 to 899 px is small, the panel an overlay).'
WINDOW_OLD_DOCKED = ' The picture drew it docked beside the thread at 320 px.'
WINDOW_OLD_TAIL = (
    ' The panel is the built one: the tab row, then the device' + RSQ + 's bar, '
    'stage and a toolbar that wraps.'
)
WINDOW_NEW_TAIL = (
    WINDOW_OLD_TAIL + ' ' + MEASURED_SETUP + ': at an 800 px window the '
    'Devices panel is an overlay 380 px wide at x 420 (the right edge of the '
    'window); the document does not scroll sideways (scrollWidth 800) and the '
    'thread keeps its width, the composer running under the panel; inside the '
    'panel the tab row is 344 wide with overflow-x auto, the toolbar is one '
    'row of six 32 px buttons (flex-wrap wrap) inside 344, and the stage is '
    '342. jsdom has no layout, so narrowFrames.test.tsx does not measure '
    'widths. Not exercised: the toolbar wrap and the tab row' + RSQ + 's '
    'sideways scroll with many tabs (one tab only).'
)

# s-x-chat-float-off --------------------------------------------------------
OFF_OLD_OPEN = (
    'Planned: built in the web, no test names the row '
    '(PreferenceSections.test.tsx and DeviceChoices.test.tsx render '
    'ChatSection but assert other rows), so it is labelled Planned until one '
    'does. Off is the default'
)
OFF_NEW_OPEN = BETA_FLOAT + ' Off is the default'

# s-x-chat-float-on ---------------------------------------------------------
ON_OLD_OPEN = 'Planned: same row switched on'
ON_NEW_OPEN = BETA_FLOAT + ' Same row switched on'
ON_OLD_NOTEST = (
    ' No test covers the effect either (newAgentTab and the setting are in no '
    'test).'
)
ON_NEW_NOTEST = (
    ' PreviewFloat.auto.test.tsx asserts it: with the switch on, a page an '
    'agent opens floats over the chat, read-only, with Open in Browser panel '
    'and Close; a page the person opened does not float; nothing floats while '
    'the Browser panel is showing; with it off, nothing floats and the '
    'service is not asked.'
)

# Ordered (old, new) pairs applied to each caption.
CAPTION_EDITS = {
    'device-narrow-panel': (
        (PANEL_OLD_OPEN, PANEL_NEW_OPEN),
        (PANEL_OLD_NOTEST, PANEL_NEW_NOTEST),
        (PANEL_OLD_ONECOL, PANEL_NEW_ONECOL),
    ),
    'device-narrow-window': (
        (WINDOW_OLD_OPEN, WINDOW_NEW_OPEN),
        (WINDOW_OLD_NODRAW, WINDOW_NEW_NODRAW),
        (WINDOW_OLD_DOCKED, ''),
        (WINDOW_OLD_TAIL, WINDOW_NEW_TAIL),
    ),
    's-x-chat-float-off': (
        (OFF_OLD_OPEN, OFF_NEW_OPEN),
    ),
    's-x-chat-float-on': (
        (ON_OLD_OPEN, ON_NEW_OPEN),
        (ON_OLD_NOTEST, ON_NEW_NOTEST),
    ),
}
EXPECTED_EDIT_COUNT = 3 + 4 + 1 + 2

# Sanity checks on the strings above.
assert PIN == 'Pass 262 (app origin/main c705b7335)'
assert PIN.count('Pass') == 1 and PIN.endswith(')') and not PIN.endswith('.')
assert PIN_SENTENCE == ' ' + PIN + '.' and PIN_SENTENCE.count(PIN) == 1
assert len(IDS) == 4 and len(set(IDS)) == 4
assert sum(len(v) for v in CAPTION_EDITS.values()) == EXPECTED_EDIT_COUNT
assert set(CAPTION_EDITS) == set(IDS)
assert BETA_NARROW.startswith('Beta (jsdom-tested at 320, 520 and 640 px, ')
assert BETA_NARROW.count('#2137') == 1 and 'narrowFrames.test.tsx' in BETA_NARROW
assert 'fe0cf70fb' in BETA_NARROW
assert BETA_FLOAT.count('#2138') == 1
assert BETA_FLOAT.count(LSQ) == 2 and BETA_FLOAT.count(RSQ) == 2
assert 'ChatFloatRow.test.tsx' in BETA_FLOAT
assert 'PreviewFloat.auto.test.tsx' in BETA_FLOAT
assert 'Planned' not in BETA_NARROW + BETA_FLOAT
for _sid, _pairs in CAPTION_EDITS.items():
    for _old, _new in _pairs:
        assert _old and _old != _new, _sid
assert 'no test' not in PANEL_NEW_ONECOL.lower()
assert 'no test' not in WINDOW_NEW_TAIL.lower()
assert 'no test' not in ON_NEW_NOTEST.lower()


def arg(name):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else None


OUT1 = arg('--out-page1')
OUT2 = arg('--out-page2')
OUT3 = arg('--out-crew')
DRY = '--dry-run' in sys.argv
READ1 = os.path.abspath(OUT1) if OUT1 else PAGE1
READ2 = os.path.abspath(OUT2) if OUT2 else PAGE2
READ3 = os.path.abspath(OUT3) if OUT3 else CREW
for _a, _b in ((READ1, READ2), (READ1, READ3), (READ2, READ3)):
    assert os.path.realpath(_a) != os.path.realpath(_b), 'two pages share a path'
for _p in (READ1, READ2, READ3):
    assert os.path.exists(_p), _p
WRITE1 = None if DRY else READ1


def read_text(path):
    with open(path, encoding='utf-8', newline='') as f:
        return f.read()


def write_text(path, text):
    data = text.encode('utf-8')
    with open(path, 'w', encoding='utf-8', newline='') as f:
        f.write(text)
    with open(path, 'rb') as f:
        assert f.read() == data, ('write did not round-trip', path)
    assert os.path.getsize(path) == len(data), path


def sha256(data):
    if isinstance(data, str):
        data = data.encode('utf-8')
    return hashlib.sha256(data).hexdigest()


def blen(text):
    return len(text.encode('utf-8'))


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
    end = text.index('</section>', start) + len('</section>')
    sec = text[start:end]
    assert sec.count('<section') == 1 and sec.count('</section>') == 1, sid
    return sec


def caption_of(sec, sid):
    h2_end = sec.index('</h2>') + len('</h2>')
    assert sec[h2_end:h2_end + 3] == '<p>', (sid, 'caption is not first <p>')
    p_end = sec.index('</p>', h2_end)
    return sec[h2_end + 3:p_end]


def label_of(sec):
    m = re.search(r'<span class="sbb-label">([^<]*)</span>', sec)
    return m.group(1) if m else None


def missing(sid, cap, what, wanted, found):
    print('engineer-designs.html: missing exact string in section %s: %s'
          % (sid, what))
    print('wanted: %s' % wanted)
    print('found: %s' % found)
    print('caption: %s' % cap)
    sys.exit(1)


def page1_size_guard(size, where):
    print('page 1 size %s: %d bytes (hard limit: < %d; warning above %d)'
          % (where, size, PAGE1_SIZE_LIMIT, PAGE1_SIZE_WARN))
    if size > PAGE1_SIZE_WARN:
        print('WARNING: page 1 is above the %d-byte warning line (%d bytes)'
              % (PAGE1_SIZE_WARN, size))
    if size >= PAGE1_SIZE_LIMIT:
        print('page 1 is too large: %d bytes, hard limit is < %d bytes'
              % (size, PAGE1_SIZE_LIMIT))
        sys.exit(1)


def iter_sections(text):
    starts = [m.start() for m in re.finditer(r'<section id="[^"]+">', text)]
    ids = section_ids(text)
    assert len(starts) == len(ids)
    ends = starts[1:] + [len(text)]
    for sid, start, end in zip(ids, starts, ends):
        yield sid, text[start:end]


STALE_PATTERNS = (
    'no test measures a width',
    'no test draws the Devices panel',
    'no test names the row',
    'no test covers it',
    'no test covers the effect',
    'phone-width panel',
)


def scan_other_frames(text, page, exclude):
    """Print other frames that still say the four are Planned or that no test
    names the Float row or measures the narrow device widths. Read only."""
    hits = []
    for sid, sec in iter_sections(text):
        if sid in exclude:
            continue
        why = [p for p in STALE_PATTERNS if p in sec]
        for target in IDS:
            if target in sec and 'Planned' in sec:
                why.append('names %s and says Planned' % target)
        if why:
            hits.append((sid, why))
    if not hits:
        print('%s: no other frame matches' % page)
    for sid, why in hits:
        print('%s: other frame %s: %s; printed, not edited'
              % (page, sid, '; '.join(why)))
    return hits


def scan_toc(text):
    out = []
    for target in IDS:
        for m in re.finditer(r'<a href="#%s">([^<]*)</a>' % re.escape(target),
                             text):
            out.append((target, m.group(1)))
    return out


# ---------------------------------------------------------------------------
# Read all three artifacts.
page1_before = read_text(READ1)
page1_bytes = page1_before.encode('utf-8')
page1_sha, page1_len = sha256(page1_bytes), len(page1_bytes)
page2_before = read_text(READ2)
page2_bytes = page2_before.encode('utf-8')
page2_sha, page2_len = sha256(page2_bytes), len(page2_bytes)
crew_before = read_text(READ3)
crew_bytes = crew_before.encode('utf-8')
crew_sha, crew_len = sha256(crew_bytes), len(crew_bytes)

assert page1_before.startswith('<title>Orbyn Engineer Designs</title>'), 'not page 1'
assert page2_before.startswith('<!doctype html>'), 'not page 2'
assert crew_before.startswith('<title>Orbyn Crew Designs</title>'), 'not crew'

ids1 = section_ids(page1_before)
assert len(ids1) == EXPECTED_P1_SECTIONS == len(set(ids1)), len(ids1)
ids2 = section_ids(page2_before)
assert len(ids2) == EXPECTED_P2_SECTIONS == len(set(ids2)), len(ids2)
idsc = section_ids(crew_before)
assert len(idsc) == EXPECTED_CREW_SECTIONS == len(set(idsc)), len(idsc)
assert page1_before.count('</section>') == EXPECTED_P1_SECTIONS
assert page2_before.count('</section>') == EXPECTED_P2_SECTIONS
assert imbalance(page1_before) == (0, 0), imbalance(page1_before)
assert imbalance(page2_before) == (0, 0), imbalance(page2_before)
crew_imbalance = imbalance(crew_before)
assert crew_imbalance == EXPECTED_CREW_IMBALANCE, crew_imbalance
print('crew page pre-existing imbalance: %r (read and scanned only)'
      % (crew_imbalance,))
page1_size_guard(page1_len, 'input')
assert page2_len < PAGE2_LIMIT, page2_len
dups1_before = duplicate_ids(page1_before)
assert dups1_before == EXPECTED_P1_DUPS, dups1_before
assert duplicate_ids(page2_before) == {}
assert duplicate_ids(crew_before) == {}
planned_before = page1_before.count(LABEL_PLANNED)
beta_before = page1_before.count(LABEL_BETA)

# Read every target frame before touching anything.
old_secs, old_caps, state = {}, {}, {}
for sid in IDS:
    sec = read_section(page1_before, sid)
    cap = caption_of(sec, sid)
    old_secs[sid], old_caps[sid] = sec, cap
    label = label_of(sec)
    if label == 'Planned' and PIN not in cap:
        state[sid] = 'old'
    elif label == 'Beta' and cap.count(PIN) == 1 and cap.endswith(PIN_SENTENCE):
        state[sid] = 'new'
    else:
        print('%s: label %r with %d pins is neither old nor applied'
              % (sid, label, cap.count(PIN)))
        print('caption: %s' % cap)
        sys.exit(1)
assert len(set(state.values())) == 1, (
    'all four frames old or all already applied', state)

if set(state.values()) == {'new'}:
    assert page1_before.count(PIN) == len(IDS), page1_before.count(PIN)
    assert page2_before.count('Pass 262') == 0 and crew_before.count('Pass 262') == 0
    assert planned_before == EXPECTED_P1_PLANNED - len(IDS), planned_before
    assert beta_before == EXPECTED_P1_BETA + len(IDS), beta_before
    print('already applied: page 1 carries the pass-262 edits; nothing written')
    print('page 1: Planned %d, Beta %d' % (planned_before, beta_before))
    print('page 1 sha256: %s' % page1_sha)
    print('page 2 sha256: %s (unchanged)' % page2_sha)
    print('crew sha256: %s (unchanged)' % crew_sha)
    page1_size_guard(page1_len, 'already applied')
    sys.exit(0)

assert page1_before.count(PIN) == 0
assert planned_before == EXPECTED_P1_PLANNED, planned_before
assert beta_before == EXPECTED_P1_BETA, beta_before

# ---------------------------------------------------------------------------
# Build the new frames.
new_caps, new_secs, edit_count = {}, {}, 0
for sid in IDS:
    cap = old_caps[sid]
    sec = old_secs[sid]
    assert label_of(sec) == 'Planned' and sec.count(LABEL_PLANNED) == 1, sid
    for old, new in CAPTION_EDITS[sid]:
        n = cap.count(old)
        if n != 1:
            missing(sid, old_caps[sid], 'caption sentence', old, n)
        cap = cap.replace(old, new, 1)
        edit_count += 1
    assert cap.count(PIN) == 0 and not cap.endswith(' '), sid
    cap = cap + PIN_SENTENCE
    assert cap.count(PIN) == 1 and cap.endswith(PIN_SENTENCE), sid
    assert cap.startswith('Beta ('), sid
    new_caps[sid] = cap
    _old_p = '<p>%s</p>' % old_caps[sid]
    assert sec.count(_old_p) == 1, sid
    sec = sec.replace(_old_p, '<p>%s</p>' % cap, 1)
    sec = sec.replace(LABEL_PLANNED, LABEL_BETA, 1)
    assert sec.count(LABEL_BETA) == 1 and sec.count(LABEL_PLANNED) == 0
    new_secs[sid] = sec
assert edit_count == EXPECTED_EDIT_COUNT, edit_count

# Content assertions on the new captions.
cp, cw = new_caps['device-narrow-panel'], new_caps['device-narrow-window']
co, cn = new_caps['s-x-chat-float-off'], new_caps['s-x-chat-float-on']
for cap in (cp, cw):
    assert cap.startswith(BETA_NARROW)
    assert 'nothing here has run against a real device, adb or simctl' in cap
    assert 'no test measures' not in cap and 'no test draws' not in cap
    assert 'jsdom has no layout' in cap and 'Not exercised' in cap
    assert 'fe0cf70fb' in cap and 'one tab only' in cap
for cap in (co, cn):
    assert cap.startswith(BETA_FLOAT)
    assert 'no test' not in cap.lower()
    assert 'Planned' not in cap, cap
assert 'The picture drew it docked' not in cw
for needle in ('284', '282', 'six buttons'):
    assert needle in cp, needle
for needle in ('380 px wide at x 420', 'scrollWidth 800', '344', '342',
               'six 32 px buttons'):
    assert needle in cw, needle
assert 'Off is the default' in co
assert 'every 3 seconds' in cn and 'Open in Browser panel' in cn
assert 'does not float' in cn and 'nothing floats while the Browser panel' in cn

# Stage bytes are untouched: everything after the caption is identical.
for sid in IDS:
    assert old_secs[sid][old_secs[sid].index('</p>'):] == (
        new_secs[sid][new_secs[sid].index('</p>'):]), sid
    assert old_secs[sid].count('class="stage"') == 1

# Replace the four sections in page 1.
page1_after = page1_before
for sid in IDS:
    assert page1_after.count(old_secs[sid]) == 1, sid
    page1_after = page1_after.replace(old_secs[sid], new_secs[sid], 1)

# Everything outside the four frames is byte-identical.
back = page1_after
for sid in IDS:
    assert back.count(new_secs[sid]) == 1
    back = back.replace(new_secs[sid], old_secs[sid], 1)
assert back == page1_before, 'bytes outside the four frames changed'

assert section_ids(page1_after) == ids1
assert page1_after.count('</section>') == EXPECTED_P1_SECTIONS
assert imbalance(page1_after) == (0, 0), imbalance(page1_after)
for sid in IDS:
    assert imbalance(new_secs[sid]) == (0, 0), sid
assert duplicate_ids(page1_after) == dups1_before
assert page1_after.count(PIN) == len(IDS)
assert page1_after.count(LABEL_PLANNED) == planned_before - len(IDS)
assert page1_after.count(LABEL_BETA) == beta_before + len(IDS)
assert id_attributes(page1_after) == id_attributes(page1_before)

page1_after_bytes = page1_after.encode('utf-8')
page1_after_len = len(page1_after_bytes)
page1_delta = page1_after_len - page1_len
assert page1_delta == sum(blen(new_secs[s]) - blen(old_secs[s]) for s in IDS)
page1_size_guard(page1_after_len, 'in memory before write')
page1_after_sha = sha256(page1_after_bytes)

# ---------------------------------------------------------------------------
# Report.
print()
print('changed page 1 frames: %s' % ', '.join(IDS))
print('labels flipped Planned -> Beta: %d' % len(IDS))
print('caption sentence replacements: %d; pins: %d (page 2 0, crew 0)'
      % (edit_count, len(IDS)))
print('stage edits: none (all four stages already draw what the evidence '
      'says; the one stale picture sentence was removed from the caption)')
print('page 1 labels: Planned %d -> %d, Beta %d -> %d'
      % (planned_before, page1_after.count(LABEL_PLANNED), beta_before,
         page1_after.count(LABEL_BETA)))
print('page 1 target frame sizes: %s'
      % '; '.join('%s %d -> %d' % (s, blen(old_secs[s]), blen(new_secs[s]))
                  for s in IDS))
print('page 1 bytes: %d -> %d (%+d), hard limit %d, warning above %d'
      % (page1_len, page1_after_len, page1_delta, PAGE1_SIZE_LIMIT,
         PAGE1_SIZE_WARN))
print('page 2 bytes: %d (unchanged)' % page2_len)
print('crew bytes: %d (read and scanned only)' % crew_len)
print('page 1 sha256: %s -> %s' % (page1_sha, page1_after_sha))
print('page 2 sha256: %s (unchanged)' % page2_sha)
print('crew sha256: %s (unchanged)' % crew_sha)
print('counts asserted: page 1 sections %d; page 2 sections %d; crew sections '
      '%d; target frames %d; label flips %d; caption edits %d; pins %d; '
      'planned labels %d -> %d; beta labels %d -> %d; duplicate ids page 1 '
      '%s, page 2 %s, crew %s; crew imbalance %r unchanged'
      % (EXPECTED_P1_SECTIONS, EXPECTED_P2_SECTIONS, EXPECTED_CREW_SECTIONS,
         len(IDS), len(IDS), edit_count, len(IDS), planned_before,
         page1_after.count(LABEL_PLANNED), beta_before,
         page1_after.count(LABEL_BETA), dups1_before,
         duplicate_ids(page2_before), duplicate_ids(crew_before),
         crew_imbalance))
print('unmatched exact strings: none')
toc = scan_toc(page1_after)
assert toc and not any('Planned' in t[1] for t in toc)
print('table of contents entries for the four ids: %s (none carries a '
      'Planned label, so none was edited)'
      % '; '.join('%s = %r' % t for t in toc))
scan_other_frames(page1_after, 'engineer-designs.html', set(IDS))
scan_other_frames(page2_before, 'engineer-designs-2.html', set())
scan_other_frames(crew_before, 'crew-designs.html', set())
for sid in IDS:
    print('%s final caption: %s' % (sid, new_caps[sid]))

# ---------------------------------------------------------------------------
if DRY:
    print('dry run: nothing written')
    assert open(READ1, 'rb').read() == page1_bytes
    assert open(READ2, 'rb').read() == page2_bytes
    assert open(READ3, 'rb').read() == crew_bytes
    page1_size_guard(page1_after_len, 'dry run (not written)')
else:
    write_text(WRITE1, page1_after)
    _size = os.path.getsize(WRITE1)
    assert _size == page1_after_len, (_size, page1_after_len)
    page1_size_guard(_size, 'after write')
    print('page 1 updated: %s' % WRITE1)
    assert open(WRITE1, 'rb').read() == page1_after_bytes
    assert open(READ2, 'rb').read() == page2_bytes
    assert open(READ3, 'rb').read() == crew_bytes
    print('page 1 size on disk: %d bytes' % os.path.getsize(WRITE1))
    print('page 2 size on disk: %d bytes (unchanged)' % os.path.getsize(READ2))
    print('crew size on disk: %d bytes (unchanged)' % os.path.getsize(READ3))
    print('second run: all four captions will print "already applied" and '
          'write nothing')
