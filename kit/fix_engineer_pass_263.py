#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Engineer page 1, pass 263: device states (booting, frozen), narrow Devices
frames, the Float-pages-agents-open frame and one Browser profiles caption.

Every changed caption takes the pin "Pass 263 (app origin/main 23d6a86d4)",
appended once at the end. Every target frame is read before it is touched; a
missing exact string prints the caption and exits 1, and nothing is written.

Page 1 (artifacts/engineer-designs.html), eight frames:

  browser-float-agent      Planned -> Beta. The "Planned: ... no test covers it"
                           opening becomes a Beta opening naming app #2138 and
                           PreviewFloat.auto.test.tsx with the tests it has. One
                           sentence says the test does not assert the agent's
                           cursor and click ring on the float or the 3-second
                           read. The "no frame of its own yet (H43)" sentence
                           and "no test covers it yet" are untrue (the row is
                           drawn in s-x-chat-float-off/-on, Beta) and go.
  device-booting           stays Planned. The service now sends booting (app
                           #2158); the app has no Starting label or stage yet.
                           Stage not edited: the bar already says Starting with
                           no version and no orientation.
  device-frozen            stays Planned. Real state, Planned action. Caption
                           and stage redrawn for an Android emulator (tab and
                           bar Pixel 8, "The emulator has not answered.").
  device-frozen-numbers    stays Planned. Same Android redraw; contract now
                           carries unresponsive_secs, the web does not draw it.
  device-panel-list-narrow, device-fold-narrow, device-fold-hinge-narrow
                           stay Planned. The "no test measures a width" clause
                           is replaced by what narrowFrames.test.tsx (#2137)
                           covers and what no test renders.
  pb-h10-list-narrow       stays Beta. The "no test measures a width ... so the
                           layout is Planned" clause contradicted the label.

The Android frame is device-input-android, which draws the tab and bar name as
"Pixel 8" (the app's DeviceLive.production.test.tsx names it "Pixel 8" too, with
the id android:Pixel_8_API_35); the redraw copies that tab markup byte for byte.
That frame draws no version in the bar, so none is drawn.

The table of contents entry for browser-float-agent carries no Planned label,
so it is not edited. Page 2 and the crew page are read and scanned only, never
written; other frames that still carry the stale wording have their id printed
and are not edited.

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
outside the eight frames are proved unchanged by reverting the replacements in
memory.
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

PIN = 'Pass 263 (app origin/main 23d6a86d4)'
PIN_SENTENCE = ' ' + PIN + '.'
LSQ = '‘'
RSQ = '’'
LDQ = '“'
RDQ = '”'

PAGE1_SIZE_LIMIT = 16_600_000
PAGE1_SIZE_WARN = 16_500_000
PAGE2_LIMIT = 1_000_000
EXPECTED_P1_SECTIONS = 1733
EXPECTED_P2_SECTIONS = 34
EXPECTED_CREW_SECTIONS = 660
EXPECTED_P1_PLANNED = 309
EXPECTED_P1_BETA = 639
EXPECTED_P1_DUPS = {'merge-strip-hint': 11, 'pf-plan': 12}
EXPECTED_CREW_IMBALANCE = (13, 21)

LABEL_PLANNED = '<span class="sbb-label">Planned</span>'
LABEL_BETA = '<span class="sbb-label">Beta</span>'

IDS = (
    'browser-float-agent',
    'device-booting',
    'device-frozen',
    'device-frozen-numbers',
    'device-panel-list-narrow',
    'device-fold-narrow',
    'device-fold-hinge-narrow',
    'pb-h10-list-narrow',
)
FLIPS = {'browser-float-agent'}  # Planned -> Beta; the rest keep their label
LABEL_BEFORE = {sid: ('Planned' if sid != 'pb-h10-list-narrow' else 'Beta')
                for sid in IDS}
LABEL_AFTER = {sid: ('Beta' if sid in FLIPS or sid == 'pb-h10-list-narrow'
                     else 'Planned') for sid in IDS}

# ---------------------------------------------------------------------------
# 1. browser-float-agent
FLOAT_OLD_OPEN = (
    'Planned: built in the web, no test covers it (newAgentTab and the setting '
    'are in no test), so it is labelled Planned until one does. With the '
    'setting'
)
FLOAT_NEW_OPEN = (
    'Beta (jsdom-tested; app #2138, PreviewFloat.auto.test.tsx with '
    'PreviewFloat.tsx): ' + LDQ + 'is off by default: nothing floats and the '
    'service is not asked' + RDQ + '; ' + LDQ + 'is on: a page an agent opens '
    'floats over the chat, read-only, with Open in Browser panel and Close'
    + RDQ + ' (closing clears the float); ' + LDQ + 'is on: a page the person '
    'opened does not float' + RDQ + '; ' + LDQ + 'is on: nothing floats while '
    'the Browser panel is showing' + RDQ + '; newAgentTab picks the newest '
    'agent tab not seen before and never a person-opened tab. With the setting'
)
FLOAT_OLD_H43 = (
    ' The setting row has no frame of its own yet (H43). Read from the source '
    'with git show; the app was not run.'
)
FLOAT_NEW_H43 = (
    ' The test does not assert the agent' + RSQ + 's cursor and click ring on '
    'the float or the 3-second read (read from PreviewFloat.tsx; the app was '
    'not run). Read from the source with git show; the app was not run.'
)
FLOAT_OLD_T221 = (
    '(Settings > Chat, not the Browser section); no test covers it yet. Pass '
    '221 (app origin/main 929bda5ce).'
)
FLOAT_NEW_T221 = (
    '(Settings > Chat, not the Browser section), both Beta. Pass 221 (app '
    'origin/main 929bda5ce).'
)

# 2. device-booting
BOOT_OLD = (
    'Planned: the service answers only booted and shutdown, so a device is '
    'never Starting today. Since #1207 the app has no Starting label either: '
    'it shows any other word, booting included, as Unknown and draws no '
    'Starting stage (the state words it knows are Running, Shut down and, '
    'Planned, Not responding and Stopped). This frame draws the target if the '
    'service adds the state: the bar says Starting, the stage shows a spinner '
    'with ' + LDQ + 'Starting…' + RDQ + ' and there are no controls. The app '
    'would give a state it does not know the note ' + LDQ + 'Start this device '
    'in its own tools to use the controls.' + RDQ + ', which reads wrong while '
    'a device starts (Engineering to confirm). Nothing measures a start, so '
    'there is no duration.'
)
BOOT_NEW = (
    'Planned: the service now sends booting (app #2158; '
    'crates/orbyn-contracts/src/devices.rs, crates/orbyn-core/src/devices/'
    'state.rs): an Android emulator that adb lists and answers but whose '
    'sys.boot_completed is not 1, or an iOS simulator the tool lists as '
    'Booting. state_tests.rs asserts a booting row has an empty version and no '
    'orientation. The app has no Starting label or stage yet: stateLabel reads '
    'booting as Unknown (contract.ts says booting has no label until its frame '
    'is drawn), which with the note ' + LDQ + 'Start this device in its own '
    'tools to use the controls.' + RDQ + ' reads wrong while a device starts. '
    'This frame is what the web builds to: the bar says Starting, with no '
    'version and no orientation, and the stage shows a spinner with ' + LDQ
    + 'Starting…' + RDQ + '. The service tests are Rust against fake tools '
    'only; nothing ran against a real emulator. Nothing measures a start, so '
    'there is no duration.'
)

# 3. device-frozen
FROZEN_OLD = (
    'Planned: not in the service contract. The app draws the state word as '
    'the code has it: the bar says Not responding and the stage is replaced by '
    + LDQ + 'Not responding' + RDQ + ' over ' + LDQ + 'The simulator has not '
    'answered.' + RDQ + ', with one action, Restart device. There is no '
    'toolbar and no screenshot, only the Planned pills. No number is drawn '
    'because the service contract carries none (device-frozen-numbers keeps '
    'the version with seconds). The service never sends a frozen state (it '
    'sends booted or shutdown), and Restart device goes through a Planned '
    'client with no production implementation, so nothing here can happen yet '
    '(device-shutdown shows what a device that is not running gets today). '
    'Input is not built either. The tab row, bar and stage follow the app '
    '(#1203, #1215); the state itself stays Planned.'
)
FROZEN_NEW = (
    'Planned: the state is real and the action is not. The service now sends '
    'frozen for an Android emulator that adb lists and that has not answered a '
    'read for 10 seconds (app #2158; crates/orbyn-core/src/devices/state.rs); '
    'the first seconds of silence still read as booted, one answer clears it '
    '(state_tests.rs a_silent_emulator_is_frozen_after_the_wait_and_booted_'
    'again_when_it_answers), and an iOS simulator never reads as frozen. The '
    'web draws this overlay (DevicesPanel.states.test.tsx ' + LDQ + 'replaces '
    'a frozen device' + RSQ + 's screen with Not responding and restarts '
    'through the Planned client' + RDQ + '), but Restart device goes through '
    'the Planned client, which has no production implementation. The web' + RSQ
    + 's overlay says ' + LDQ + 'simulator' + RDQ + ' for every platform, '
    'while only an emulator can be frozen: this frame is redrawn for an '
    'Android emulator and says ' + LDQ + 'The emulator has not answered.' + RDQ
    + ' (the web builds to this). The bar says Not responding and the stage is '
    'replaced by ' + LDQ + 'Not responding' + RDQ + ' over that line, with one '
    'action, Restart device. There is no toolbar and no screenshot, only the '
    'Planned pills. No number is drawn: the contract now carries '
    'unresponsive_secs and the web does not draw it (device-frozen-numbers). '
    'The service tests are Rust against fake tools only; nothing ran against a '
    'real emulator. Input is not built either. The tab row, bar and stage '
    'follow the app (#1203, #1215) except the emulator wording; the state '
    'itself stays Planned.'
)

# 4. device-frozen-numbers
NUMS_OLD = (
    'Planned: needs seconds from the contract. The service sends no frozen '
    'state and no time, so the app cannot draw this today; it draws the state '
    'word only (device-frozen). If Engineering 4 adds how long the simulator '
    'has been silent, the overlay would say ' + LDQ + 'The simulator has not '
    'answered for 12 seconds.' + RDQ + ' Everything else is as in '
    'device-frozen: no toolbar, no screenshot, one action, Restart device, and '
    'a Planned client behind it.'
)
NUMS_NEW = (
    'Planned: the contract now carries unresponsive_secs, the whole seconds an '
    'Android emulator has been silent, at least 10 when it is frozen (app '
    '#2158); the web does not draw it yet and draws the state word only '
    '(device-frozen). The overlay would say ' + LDQ + 'The emulator has not '
    'answered for 12 seconds.' + RDQ + ' (12 is a sample). Everything else is '
    'as in device-frozen: an Android emulator, no toolbar, no screenshot, one '
    'action, Restart device, and a Planned client behind it. Nothing ran '
    'against a real emulator.'
)

# 5. narrow device frames
NARROW_COVERS = (
    'narrowFrames.test.tsx (#2137) covers the panel' + RSQ + 's header, tab '
    'row, toolbar and stage at 320, 520 and 640 px, but no test renders the '
    '%s at a width and they are not measured, so the layout stays Planned.'
)
LIST_OLD = (
    '; no test measures a width (jsdom). The list itself is tested'
)
LIST_NEW = (
    '. ' + NARROW_COVERS % 'device list rows' + ' The list itself is tested'
)
FOLD_OLD = (
    'No test measures a width (jsdom): DevicesPanel.test.tsx ' + LDQ + 'keeps '
    'the controls inside a phone-width panel' + RDQ + ' opens Pixel Fold at '
    '320 px but only asserts the toolbar is visible, so the layout stays '
    'Planned.'
)
FOLD_NEW = NARROW_COVERS % 'Pixel Fold controls'
HINGE_OLD = (
    'No test measures a width (jsdom): ' + LDQ + 'keeps the controls inside a '
    'phone-width panel' + RDQ + ' opens Pixel Fold at 320 px but only asserts '
    'the toolbar is visible, so the layout stays Planned.'
)
HINGE_NEW = NARROW_COVERS % 'Pixel Fold controls'

# 6. pb-h10-list-narrow
PB_OLD = (
    'The one-row layout is the stylesheet' + RSQ + 's container query '
    '(browserProfiles.css, max-width 520px); no test measures a width (jsdom), '
    'so the layout is Planned; the list itself is tested '
    '(BrowserProfiles.test.tsx ' + LDQ + 'lists each profile with whether a '
    'tab has it open, and offers Rename, Clear and Delete' + RDQ + ').'
)
PB_NEW = (
    'The list is Beta by BrowserProfiles.test.tsx (' + LDQ + 'lists each '
    'profile with whether a tab has it open, and offers Rename, Clear and '
    'Delete' + RDQ + '); the one-row layout at 560 px is the stylesheet' + RSQ
    + 's container query (browserProfiles.css, max-width 520px) and is not '
    'measured by a test or by the Designer.'
)

CAPTION_EDITS = {
    'browser-float-agent': (
        (FLOAT_OLD_OPEN, FLOAT_NEW_OPEN),
        (FLOAT_OLD_H43, FLOAT_NEW_H43),
        (FLOAT_OLD_T221, FLOAT_NEW_T221),
    ),
    'device-booting': ((BOOT_OLD, BOOT_NEW),),
    'device-frozen': ((FROZEN_OLD, FROZEN_NEW),),
    'device-frozen-numbers': ((NUMS_OLD, NUMS_NEW),),
    'device-panel-list-narrow': ((LIST_OLD, LIST_NEW),),
    'device-fold-narrow': ((FOLD_OLD, FOLD_NEW),),
    'device-fold-hinge-narrow': ((HINGE_OLD, HINGE_NEW),),
    'pb-h10-list-narrow': ((PB_OLD, PB_NEW),),
}
EXPECTED_CAPTION_EDITS = 3 + 1 + 1 + 1 + 1 + 1 + 1 + 1

# Stage edits (exact string, new string), each exactly once in the section.
ANDROID_REDRAW = (
    ('padding:0 6px 0 8px">iPhone 16<span class="pb-x"',
     'padding:0 6px 0 8px">Pixel 8<span class="pb-x"'),
    ('<b style="color:var(--t1)">iPhone 16</b>',
     '<b style="color:var(--t1)">Pixel 8</b>'),
)
STAGE_EDITS = {
    'device-frozen': ANDROID_REDRAW + (
        ('>The simulator has not answered.</p>',
         '>The emulator has not answered.</p>'),
    ),
    'device-frozen-numbers': ANDROID_REDRAW + (
        ('>The simulator has not answered for 12 seconds.</p>',
         '>The emulator has not answered for 12 seconds.</p>'),
    ),
}
ANDROID_FRAME = 'device-input-android'
EXPECTED_STAGE_EDITS = 3 + 3

# Sanity checks on the strings above.
assert PIN == 'Pass 263 (app origin/main 23d6a86d4)'
assert PIN.count('Pass') == 1 and PIN.endswith(')') and not PIN.endswith('.')
assert PIN_SENTENCE == ' ' + PIN + '.' and PIN_SENTENCE.count(PIN) == 1
assert len(IDS) == 8 and len(set(IDS)) == 8
assert set(CAPTION_EDITS) == set(IDS)
assert sum(len(v) for v in CAPTION_EDITS.values()) == EXPECTED_CAPTION_EDITS
assert sum(len(v) for v in STAGE_EDITS.values()) == EXPECTED_STAGE_EDITS
for _sid, _pairs in CAPTION_EDITS.items():
    for _old, _new in _pairs:
        assert _old and _old != _new, _sid
for _sid, _pairs in STAGE_EDITS.items():
    for _old, _new in _pairs:
        assert _old and _old != _new, _sid
for _txt in (FLOAT_NEW_OPEN, BOOT_NEW, FROZEN_NEW, NUMS_NEW, LIST_NEW, FOLD_NEW,
             HINGE_NEW, PB_NEW):
    assert 'no test measures' not in _txt.lower() or False, _txt
assert 'all four' not in FROZEN_NEW
assert FOLD_NEW == HINGE_NEW and NARROW_COVERS.count('%s') == 1
assert '#2158' in BOOT_NEW and '#2158' in FROZEN_NEW and '#2158' in NUMS_NEW
assert '#2138' in FLOAT_NEW_OPEN and 'PreviewFloat.auto.test.tsx' in FLOAT_NEW_OPEN
assert 'Engineering to confirm' not in BOOT_NEW and 'Since #1207' not in BOOT_NEW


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
    'phone-width panel',
    'The simulator has not answered',
    'service answers only booted and shutdown',
    'never sends a frozen state',
    'no test covers it (newAgentTab',
    'has no frame of its own yet (H43)',
)


def scan_other_frames(text, page, exclude):
    """Print other frames that still carry stale wording. Read only."""
    hits = []
    for sid, sec in iter_sections(text):
        if sid in exclude:
            continue
        why = [p for p in STALE_PATTERNS if p in sec]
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


def stripped_stage(sec):
    """Visible text of the device area of a frame's stage."""
    k = sec.index('aria-label="Device tabs"')
    body = re.sub(r'<[^>]+>', ' ', sec[k:])
    return ' '.join(body.split())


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
    if label == LABEL_BEFORE[sid] and PIN not in cap:
        state[sid] = 'old'
    elif (label == LABEL_AFTER[sid] and cap.count(PIN) == 1
          and cap.endswith(PIN_SENTENCE)):
        state[sid] = 'new'
    else:
        print('%s: label %r with %d pins is neither old nor applied'
              % (sid, label, cap.count(PIN)))
        print('caption: %s' % cap)
        sys.exit(1)
assert len(set(state.values())) == 1, (
    'all eight frames old or all already applied', state)

if set(state.values()) == {'new'}:
    assert page1_before.count(PIN) == len(IDS), page1_before.count(PIN)
    assert page2_before.count('Pass 263') == 0 and crew_before.count('Pass 263') == 0
    assert planned_before == EXPECTED_P1_PLANNED - len(FLIPS), planned_before
    assert beta_before == EXPECTED_P1_BETA + len(FLIPS), beta_before
    print('already applied: page 1 carries the pass-263 edits; nothing written')
    print('page 1: Planned %d, Beta %d' % (planned_before, beta_before))
    print('page 1 sha256: %s' % page1_sha)
    print('page 2 sha256: %s (unchanged)' % page2_sha)
    print('crew sha256: %s (unchanged)' % crew_sha)
    page1_size_guard(page1_len, 'already applied')
    sys.exit(0)

assert page1_before.count(PIN) == 0
assert planned_before == EXPECTED_P1_PLANNED, planned_before
assert beta_before == EXPECTED_P1_BETA, beta_before

# The Android frame the redraw copies from.
android_sec = read_section(page1_before, ANDROID_FRAME)
_k = android_sec.index('<div class="pb-tabs"')
_end = '</div><div style="display:flex;flex-direction:column;gap:8px;min-width:0">'
android_tabs = android_sec[_k:android_sec.index(_end, _k) + len('</div>')]
assert android_tabs.count('>Pixel 8<span class="pb-x"') == 1, 'android tab row'

# ---------------------------------------------------------------------------
# Build the new frames.
new_caps, new_secs, edit_count, stage_count = {}, {}, 0, 0
stage_before_after = {}
for sid in IDS:
    cap = old_caps[sid]
    sec = old_secs[sid]
    assert label_of(sec) == LABEL_BEFORE[sid], sid
    for old, new in CAPTION_EDITS[sid]:
        n = cap.count(old)
        if n != 1:
            missing(sid, old_caps[sid], 'caption sentence', old, n)
        cap = cap.replace(old, new, 1)
        edit_count += 1
    assert cap.count(PIN) == 0 and not cap.endswith(' '), sid
    cap = cap + PIN_SENTENCE
    assert cap.count(PIN) == 1 and cap.endswith(PIN_SENTENCE), sid
    new_caps[sid] = cap
    _old_p = '<p>%s</p>' % old_caps[sid]
    assert sec.count(_old_p) == 1, sid
    head, rest = sec.split(_old_p, 1)
    assert head.count('<p>') == 0
    before_stage_text = stripped_stage(sec) if sid in STAGE_EDITS else None
    for old, new in STAGE_EDITS.get(sid, ()):
        n = rest.count(old)
        if n != 1:
            missing(sid, old_caps[sid], 'stage markup', old, n)
        rest = rest.replace(old, new, 1)
        stage_count += 1
    sec = head + '<p>%s</p>' % cap + rest
    if LABEL_BEFORE[sid] != LABEL_AFTER[sid]:
        assert sec.count(LABEL_PLANNED) == 1 and sec.count(LABEL_BETA) == 0, sid
        sec = sec.replace(LABEL_PLANNED, LABEL_BETA, 1)
    assert label_of(sec) == LABEL_AFTER[sid], sid
    new_secs[sid] = sec
    if sid in STAGE_EDITS:
        stage_before_after[sid] = (before_stage_text, stripped_stage(sec))
assert edit_count == EXPECTED_CAPTION_EDITS, edit_count
assert stage_count == EXPECTED_STAGE_EDITS, stage_count

# Content assertions on the new frames.
for sid in ('device-frozen', 'device-frozen-numbers'):
    s = new_secs[sid]
    _panel = s[s.index('<aside class="panel">'):]
    assert 'iPhone' not in _panel and 'simulator has not' not in _panel, sid
    assert s.count('>Pixel 8<span class="pb-x"') == 1, sid
    assert s.count('<b style="color:var(--t1)">Pixel 8</b>'
                   '<span class="t3" style="font-size:12px">Not responding</span>') == 1
    assert _panel.count('Restart device') == 1 and _panel.count('Planned</span>') >= 5, sid
    assert 'The emulator has not answered' in s, sid
    # The tab row is the Android frame's, byte for byte.
    _k = s.index('<div class="pb-tabs"')
    assert s[_k:_k + len(android_tabs)] == android_tabs, sid
assert 'for 12 seconds.</p>' in new_secs['device-frozen-numbers']
assert 'The emulator has not answered.</p>' in new_secs['device-frozen']
# The booting stage already draws what the evidence says; it is not touched.
_b = new_secs['device-booting']
assert '>Starting</span>' in _b and 'Starting…' in _b
assert re.search(r'iPhone 16</b><span class="t3" style="font-size:12px">'
                 r'Starting</span></div>', _b), 'bar has version or orientation'
assert 'aria-label="Orientation"' not in _b
for sid in IDS:
    if sid not in STAGE_EDITS:
        assert old_secs[sid][old_secs[sid].index('</p>'):] == (
            new_secs[sid][new_secs[sid].index('</p>'):]), sid
    assert old_secs[sid].count('class="stage"') == 1
    if sid != 'browser-float-agent':
        assert 'Planned' in new_caps[sid][:10] or sid == 'pb-h10-list-narrow'
assert new_caps['browser-float-agent'].startswith('Beta (')
assert new_caps['pb-h10-list-narrow'].startswith('Beta.')
assert 'H43' not in new_caps['browser-float-agent']
assert 'no test covers' not in new_caps['browser-float-agent']
for sid in ('device-panel-list-narrow', 'device-fold-narrow',
            'device-fold-hinge-narrow'):
    assert '#2137' in new_caps[sid] and '320, 520 and 640 px' in new_caps[sid]
    assert 'stays Planned' in new_caps[sid]
    assert 'phone-width panel' not in new_caps[sid]
assert 'so the layout is Planned' not in new_caps['pb-h10-list-narrow']

# Replace the eight sections in page 1.
page1_after = page1_before
for sid in IDS:
    assert page1_after.count(old_secs[sid]) == 1, sid
    page1_after = page1_after.replace(old_secs[sid], new_secs[sid], 1)

# Everything outside the eight frames is byte-identical.
back = page1_after
for sid in IDS:
    assert back.count(new_secs[sid]) == 1
    back = back.replace(new_secs[sid], old_secs[sid], 1)
assert back == page1_before, 'bytes outside the eight frames changed'

assert section_ids(page1_after) == ids1
assert page1_after.count('</section>') == EXPECTED_P1_SECTIONS
assert imbalance(page1_after) == (0, 0), imbalance(page1_after)
for sid in IDS:
    assert imbalance(new_secs[sid]) == (0, 0), sid
assert duplicate_ids(page1_after) == dups1_before
assert page1_after.count(PIN) == len(IDS)
assert page1_after.count(LABEL_PLANNED) == planned_before - len(FLIPS)
assert page1_after.count(LABEL_BETA) == beta_before + len(FLIPS)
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
print('labels flipped Planned -> Beta: %d (%s)'
      % (len(FLIPS), ', '.join(sorted(FLIPS))))
print('caption sentence replacements: %d; pins: %d (page 2 0, crew 0)'
      % (edit_count, len(IDS)))
print('stage edits: %d, in %s; device-booting stage not touched (the bar '
      'already says Starting with no version and no orientation)'
      % (stage_count, ', '.join(STAGE_EDITS)))
for sid, (b, a) in stage_before_after.items():
    print('stage %s before: %s' % (sid, b))
    print('stage %s after:  %s' % (sid, a))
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
      '%d; target frames %d; label flips %d; caption edits %d; stage edits %d; '
      'pins %d; planned labels %d -> %d; beta labels %d -> %d; duplicate ids '
      'page 1 %s, page 2 %s, crew %s; crew imbalance %r unchanged'
      % (EXPECTED_P1_SECTIONS, EXPECTED_P2_SECTIONS, EXPECTED_CREW_SECTIONS,
         len(IDS), len(FLIPS), edit_count, stage_count, len(IDS),
         planned_before, page1_after.count(LABEL_PLANNED), beta_before,
         page1_after.count(LABEL_BETA), dups1_before,
         duplicate_ids(page2_before), duplicate_ids(crew_before),
         crew_imbalance))
print('unmatched exact strings: none')
toc = scan_toc(page1_after)
print('table of contents entries for the eight ids: %s'
      % ('; '.join('%s = %r' % t for t in toc) or 'none'))
assert not any('Planned' in t[1] for t in toc)
print('no table of contents label carries Planned, so none was edited')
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
    print('second run: all eight captions will print "already applied" and '
          'write nothing')
