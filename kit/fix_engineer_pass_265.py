#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Engineer page 1, pass 265: device booting, frozen and crashed match the app.

Every changed caption takes the pin "Pass 265 (app origin/main 722dd9ed5)",
appended once at the end. Every target frame is read before it is touched; a
missing exact string prints the caption and exits 1, and nothing is written.

Evidence (app #2160 merged, tip 722dd9ed5; web/src/features/devices/
DeviceView.tsx, model.ts, DevicesPanel.states.test.tsx, model.test.ts; service
#2158; crashed overlay app #2165):

  device-booting          Planned -> Beta. DevicesPanel.states.test.tsx "draws a
                          booting device as Starting with a spinner, no
                          controls and no start-it-yourself note": the bar says
                          Starting, the stage is a role=status with a spinner
                          and "Starting...", no Device controls toolbar, not the
                          note "Start this device in its own tools to use the
                          controls.", no alert, no Orientation. The service
                          sends booting since #2158. The sentences saying the
                          app has no Starting label or stage, and that the
                          Starting stage is not built, are untrue and go. The
                          stage already drew all of that; the one fix is
                          role="status" on the spinner line (the test and the
                          app's .dev-starting are a status).
  device-frozen,          stay Planned. State, overlay and (numbers frame) the
  device-frozen-numbers   seconds sentence are built and tested ("replaces a
                          frozen device's screen with Not responding and
                          restarts through the Planned client"; "says how long
                          a frozen device has been silent when the service sent
                          the seconds, and not otherwise") and the service
                          sends frozen with unresponsive_secs. They stay
                          Planned only because Restart device goes through the
                          Planned client, whose default restart is
                          `async () => null`: no production implementation, so
                          the button does nothing in production.
  device-crashed,         stay Planned. The overlay title is "The device
  device-crashed-numbers  stopped" for every platform (it was "The simulator
                          stopped"), the line "The device process exited.", a
                          number line from only the parts the contract carries
                          (exit_code, ended_secs_ago) and "Start it again" are
                          built and tested (app #2165). The service never sends
                          a crashed state, and the action goes through the
                          Planned client, so nothing can happen yet. Stage: the
                          title, the heading (h2) and nothing else change; the
                          iPhone tab stays (an iOS device can crash too).

  device-panel-list,      stay Beta. Only the stale state sentences are reworded:
  device-shutdown         the service sends booting and frozen (#2158), the web
                          words them "Starting" and "Not responding" (#2160)
                          and draws crashed as "Stopped" with "The device
                          stopped" (#2165), which the service never sends.
                          Stages are not touched.

Frames are handled one by one: a frame already carrying the pin is skipped, so
the script also resumes from a page that has only the first five frames
applied. It prints "already applied" when all seven carry the pin.

The table of contents entry for device-booting ("Device: starting") carries no
Planned label, so it is not edited. Other frames and list entries with stale
wording are printed, never edited; page 2 and the crew page are read and
scanned only and are never written.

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
outside the seven frames are proved unchanged by reverting the replacements in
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

PIN = 'Pass 265 (app origin/main 722dd9ed5)'
PIN_SENTENCE = ' ' + PIN + '.'
LSQ = '‘'
RSQ = '’'
LDQ = '“'
RDQ = '”'
ELL = '…'

PAGE1_SIZE_LIMIT = 16_600_000
PAGE1_SIZE_WARN = 16_500_000
PAGE2_LIMIT = 1_000_000
EXPECTED_P1_SECTIONS = 1733
EXPECTED_P2_SECTIONS = 34
EXPECTED_CREW_SECTIONS = 660
EXPECTED_P1_PLANNED = 308
EXPECTED_P1_BETA = 640
EXPECTED_P1_DUPS = {'merge-strip-hint': 11, 'pf-plan': 12}
EXPECTED_CREW_IMBALANCE = (13, 21)

LABEL_PLANNED = '<span class="sbb-label">Planned</span>'
LABEL_BETA = '<span class="sbb-label">Beta</span>'

IDS = (
    'device-booting',
    'device-frozen',
    'device-frozen-numbers',
    'device-crashed',
    'device-crashed-numbers',
    'device-panel-list',
    'device-shutdown',
)
FLIPS = {'device-booting'}  # Planned -> Beta; the rest keep their label
BETA_KEPT = {'device-panel-list', 'device-shutdown'}
LABEL_BEFORE = {sid: ('Beta' if sid in BETA_KEPT else 'Planned') for sid in IDS}
LABEL_AFTER = {sid: ('Beta' if sid in FLIPS or sid in BETA_KEPT else 'Planned')
               for sid in IDS}

RESTART_NOTE = ('whose default restart is async () => null, so there is no '
                'production implementation')

# ---------------------------------------------------------------------------
# Caption edits: (old exact string, new string), applied in order, each old
# string must occur exactly once in the old caption.
CAPTION_EDITS = {}

# 1. device-booting -> Beta
CAPTION_EDITS['device-booting'] = [
    ('Planned: the service now sends booting (app #2158; crates/orbyn-contracts'
     '/src/devices.rs, crates/orbyn-core/src/devices/state.rs): an Android '
     'emulator',
     'Beta (jsdom-tested, app pull request #2160, DevicesPanel.states.test.tsx '
     + LSQ + 'draws a booting device as Starting with a spinner, no controls '
     'and no start-it-yourself note' + RSQ + '; the service sends booting '
     'since #2158). The service sends booting (crates/orbyn-contracts/src/'
     'devices.rs, crates/orbyn-core/src/devices/state.rs) for an Android '
     'emulator'),
    (' The app has no Starting label or stage yet: stateLabel reads booting as '
     'Unknown (contract.ts says booting has no label until its frame is '
     'drawn), which with the note ' + LDQ + 'Start this device in its own '
     'tools to use the controls.' + RDQ + ' reads wrong while a device '
     'starts. This frame is what the web builds to: the bar says Starting, '
     'with no version and no orientation, and the stage shows a spinner with '
     + LDQ + 'Starting' + ELL + RDQ + '.',
     ' The bar says Starting, with no version and no orientation, and the '
     'stage is a status with a spinner and ' + LDQ + 'Starting' + ELL + RDQ
     + ': no Device controls toolbar, not the note ' + LDQ + 'Start this '
     'device in its own tools to use the controls.' + RDQ + ', no alert and '
     'no Orientation.'),
    (' The tab row and the bar follow the app (#1203); the Starting stage is '
     'not built.',
     ' The tab row, bar and stage follow the app (#1203, #2160).'),
]

# 2. device-frozen stays Planned
CAPTION_EDITS['device-frozen'] = [
    ('Planned: the state is real and the action is not. The service now sends '
     'frozen for an Android emulator',
     'Planned, only because of the action: the state and the overlay are built '
     'and tested in the web, and the service sends frozen for an Android '
     'emulator'),
    (' The web draws this overlay (DevicesPanel.states.test.tsx ' + LDQ
     + 'replaces a frozen device' + RSQ + 's screen with Not responding and '
     'restarts through the Planned client' + RDQ + '), but Restart device goes '
     'through the Planned client, which has no production implementation. The '
     'web' + RSQ + 's overlay says ' + LDQ + 'simulator' + RDQ + ' for every '
     'platform, while only an emulator can be frozen: this frame is redrawn '
     'for an Android emulator and says ' + LDQ + 'The emulator has not '
     'answered.' + RDQ + ' (the web builds to this).',
     ' The web draws this overlay (app #2160, DevicesPanel.states.test.tsx '
     + LDQ + 'replaces a frozen device' + RSQ + 's screen with Not responding '
     'and restarts through the Planned client' + RDQ + '), but Restart device '
     'goes through the Planned client, ' + RESTART_NOTE + ', and the button '
     'does nothing in production: that is the only reason the frame stays '
     'Planned. Only an emulator can be frozen, so this is an Android emulator '
     'and the overlay says ' + LDQ + 'The emulator has not answered.' + RDQ),
    (' No number is drawn: the contract now carries unresponsive_secs and the '
     'web does not draw it (device-frozen-numbers).',
     ' No number is drawn here because the service sent no unresponsive_secs; '
     'when it does, the line carries the seconds (device-frozen-numbers).'),
    (' The tab row, bar and stage follow the app (#1203, #1215) except the '
     'emulator wording; the state itself stays Planned.',
     ' The tab row, bar and stage follow the app (#1203, #1215, #2160).'),
]

# 3. device-frozen-numbers stays Planned
CAPTION_EDITS['device-frozen-numbers'] = [
    ('Planned: the contract now carries unresponsive_secs, the whole seconds '
     'an Android emulator has been silent, at least 10 when it is frozen (app '
     '#2158); the web does not draw it yet and draws the state word only '
     '(device-frozen). The overlay would say ' + LDQ + 'The emulator has not '
     'answered for 12 seconds.' + RDQ + ' (12 is a sample).',
     'Planned, only because of the action: the service sends '
     'unresponsive_secs, the whole seconds an Android emulator has been '
     'silent, at least 10 when it is frozen (app #2158), and the web draws it '
     '(app #2160, DevicesPanel.states.test.tsx ' + LDQ + 'says how long a '
     'frozen device has been silent when the service sent the seconds, and '
     'not otherwise' + RDQ + '): the overlay says ' + LDQ + 'The emulator has '
     'not answered for 12 seconds.' + RDQ + ' (12 is a sample; the seconds '
     'are rounded, and one second reads ' + LDQ + '1 second' + RDQ + ').'),
    (' one action, Restart device, and a Planned client behind it. Nothing '
     'ran against a real emulator.',
     ' one action, Restart device, and a Planned client behind it, '
     + RESTART_NOTE + ': the button does nothing in production, and that is '
     'the only reason the frame stays Planned. The service tests are Rust '
     'against fake tools only; nothing ran against a real emulator.'),
]

# 4. device-crashed stays Planned
CAPTION_EDITS['device-crashed'] = [
    ('Planned: not in the service contract. The app draws the state word as '
     'the code has it: the bar says Stopped and the stage is replaced by '
     + LDQ + 'The simulator stopped' + RDQ + ' over ' + LDQ + 'The device '
     'process exited.' + RDQ + ', with one action, Start it again;',
     'Planned: the overlay, the title and the action are built and tested in '
     'the web (app #2165, DevicesPanel.states.test.tsx ' + LDQ + 'draws the '
     'crashed overlay in red with Start it again' + RDQ + '), but nothing '
     'here can happen yet. The bar says Stopped and the stage is replaced by '
     + LDQ + 'The device stopped' + RDQ + ' (the same title for every '
     'platform; an iOS device can crash too) over ' + LDQ + 'The device '
     'process exited.' + RDQ + ', with one action, Start it again;'),
    (' No exit code or age is drawn because the service contract carries none '
     '(device-crashed-numbers keeps the version with them).',
     ' The contract carries exit_code and ended_secs_ago, and the number line '
     'is drawn from only the parts the service sent; here none were sent, so '
     'no number line is drawn (device-crashed-numbers keeps the version with '
     'them).'),
    (' The service never sends a crashed state and the contract has no start '
     'action; the action goes through a Planned client with no production '
     'implementation, so nothing here can happen yet (device-shutdown). The '
     'tab row, bar and stage follow the app (#1203, #1215); the state itself '
     'stays Planned.',
     ' The service never sends a crashed state (it does not start devices, so '
     'it never sees one end), and Start it again goes through the Planned '
     'client, ' + RESTART_NOTE + '; so nothing here can happen yet and the '
     'frame stays Planned (device-shutdown). The tab row, bar and stage '
     'follow the app (#1203, #1215, #2165).'),
]

# 5. device-crashed-numbers stays Planned
CAPTION_EDITS['device-crashed-numbers'] = [
    ('Planned: needs the exit code and age from the contract. The service '
     'sends no crashed state, no exit code and no time, so the app cannot '
     'draw this today; it draws the state word only (device-crashed). If '
     'Engineering 4 adds them, the overlay would say ' + LDQ + 'Exit code 9 '
     '· 0:04 ago' + RDQ + '.',
     'Planned: the overlay, the title ' + LDQ + 'The device stopped' + RDQ
     + ', the number line and the action are built and tested in the web (app '
     '#2165, DevicesPanel.states.test.tsx ' + LDQ + 'draws the crashed '
     'device' + RSQ + 's exit code and age when the service sent them' + RDQ
     + ', which asserts ' + LDQ + 'Exit code 9 · 0:04 ago' + RDQ
     + ' and ' + LDQ + 'The device process exited.' + RDQ + '; model.test.ts '
     + LDQ + 'the frozen and crashed numbers' + RDQ + '). The contract '
     'carries exit_code and ended_secs_ago, and the number line is drawn from '
     'only the parts the service sent (' + LDQ + 'Exit code 9 · 0:04 '
     'ago' + RDQ + ' is a sample); but the service never sends a crashed '
     'state (it does not start devices, so it never sees one end), so no '
     'number can arrive yet.'),
    (' one action, Start it again, and a Planned client behind it.',
     ' one action, Start it again, and a Planned client behind it, '
     + RESTART_NOTE + ': nothing here can happen yet, so the frame stays '
     'Planned.'),
]

# 6. device-panel-list and device-shutdown stay Beta
CAPTION_EDITS['device-panel-list'] = [
    ('its state: Running or Shut down (the service sends only booted and '
     'shutdown; the app also words frozen and crashed, which no service sends '
     'yet, and shows any other word as Unknown; there is no Starting).',
     'its state: Running or Shut down in the frames drawn here (the service '
     'also sends booting and frozen since #2158, which the web words ' + LDQ
     + 'Starting' + RDQ + ' and ' + LDQ + 'Not responding' + RDQ + ' (#2160; '
     'device-booting, device-frozen); the web words crashed ' + LDQ
     + 'Stopped' + RDQ + ' (#2165; device-crashed) but the service never '
     'sends it; any other word reads Unknown).'),
]
CAPTION_EDITS['device-shutdown'] = [
    ('The service sends only booted and shutdown; a state word the app does '
     'not know gets no toolbar and no note, and frozen and crashed, which no '
     'service sends yet, draw their own Planned overlays instead '
     '(device-frozen, device-crashed).',
     'The service also sends booting and frozen (#2158); a state word the app '
     'does not know gets no toolbar and no note, and booting, frozen and '
     'crashed draw their own stages instead: ' + LDQ + 'Starting' + ELL + RDQ
     + ' with a spinner (#2160, device-booting), ' + LDQ + 'Not responding'
     + RDQ + ' with the emulator sentence (device-frozen) and ' + LDQ
     + 'The device stopped' + RDQ + ' (#2165, device-crashed), which the '
     'service never sends.'),
]
EXPECTED_CAPTION_EDITS = sum(len(v) for v in CAPTION_EDITS.values())

# ---------------------------------------------------------------------------
# Stage edits: (old exact markup, new markup) in the part after the caption.
BOOT_STATUS_OLD = ('<div style="display:flex;align-items:center;gap:8px;'
                   'color:var(--t2);font-size:12px"><i class="spin" '
                   'aria-label="Starting"></i><span>Starting' + ELL
                   + '</span></div>')
BOOT_STATUS_NEW = BOOT_STATUS_OLD.replace('<div style=',
                                          '<div role="status" style=', 1)
CRASH_TITLE_OLD = '<b style="color:var(--red)">The simulator stopped</b>'
CRASH_TITLE_NEW = '<b style="color:var(--red)">The device stopped</b>'
H2_OLD = {
    'device-crashed': '<h2>Device: the simulator stopped<span class="sbb-',
    'device-crashed-numbers': ('<h2>Device: the simulator stopped, with the '
                               'exit code<span class="sbb-'),
}
H2_NEW = {
    'device-crashed': '<h2>Device: stopped<span class="sbb-',
    'device-crashed-numbers': ('<h2>Device: stopped, with the exit '
                               'code<span class="sbb-'),
}
STAGE_EDITS = {
    'device-booting': [(BOOT_STATUS_OLD, BOOT_STATUS_NEW)],
    'device-crashed': [(CRASH_TITLE_OLD, CRASH_TITLE_NEW)],
    'device-crashed-numbers': [(CRASH_TITLE_OLD, CRASH_TITLE_NEW)],
}
EXPECTED_STAGE_EDITS = sum(len(v) for v in STAGE_EDITS.values())
EXPECTED_H2_EDITS = len(H2_OLD)

assert PIN.count('Pass') == 1 and PIN_SENTENCE.endswith('.')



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



OLD_NO_PIN_STATE = 'old'

STALE_PATTERNS = (
    'there is no Starting',
    'The app has no Starting label',
    'the Starting stage is not built',
    'reads booting as Unknown',
    'the web does not draw it yet and draws the state word only',
    'the contract now carries unresponsive_secs and the web does not draw it',
    'The simulator stopped',
    'The simulator has not answered',
    'the service contract carries none',
    'frozen and crashed, which no service sends yet',
    'which no service sends yet',
    'service sends only booted and shutdown',
    'service answers only booted and shutdown',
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


def stage_markup(sec):
    k = sec.index('aria-label="Device tabs"')
    return sec[k:]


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
TODO = [sid for sid in IDS if state[sid] == 'old']
DONE = [sid for sid in IDS if state[sid] == 'new']
print('frames to edit: %s; already carrying the pin: %s'
      % (', '.join(TODO) or 'none', ', '.join(DONE) or 'none'))
# Planned and Beta counts the page must have, given how many flips are done.
pending_flips = len(FLIPS & set(TODO))
exp_planned = EXPECTED_P1_PLANNED - len(FLIPS) + pending_flips
exp_beta = EXPECTED_P1_BETA + len(FLIPS) - pending_flips

if not TODO:
    assert page1_before.count(PIN) == len(IDS), page1_before.count(PIN)
    assert page2_before.count('Pass 265') == 0 and crew_before.count('Pass 265') == 0
    assert planned_before == exp_planned, planned_before
    assert beta_before == exp_beta, beta_before
    print('already applied: page 1 carries the pass-265 edits; nothing written')
    print('page 1: Planned %d, Beta %d' % (planned_before, beta_before))
    print('page 1 sha256: %s' % page1_sha)
    print('page 2 sha256: %s (unchanged)' % page2_sha)
    print('crew sha256: %s (unchanged)' % crew_sha)
    page1_size_guard(page1_len, 'already applied')
    sys.exit(0)

assert page1_before.count(PIN) == len(DONE), page1_before.count(PIN)
assert planned_before == exp_planned, planned_before
assert beta_before == exp_beta, beta_before

# ---------------------------------------------------------------------------
# Build the new frames.
new_caps, new_secs = {}, {}
edit_count = stage_count = h2_count = 0
stage_before_after = {}
for sid in IDS:
    if sid in DONE:
        new_caps[sid], new_secs[sid] = old_caps[sid], old_secs[sid]
        continue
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
    if sid in H2_OLD:
        n = head.count(H2_OLD[sid])
        if n != 1:
            missing(sid, old_caps[sid], 'heading', H2_OLD[sid], n)
        head = head.replace(H2_OLD[sid], H2_NEW[sid], 1)
        h2_count += 1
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
assert edit_count == sum(len(CAPTION_EDITS[s]) for s in TODO), edit_count
assert stage_count == sum(len(STAGE_EDITS.get(s, ())) for s in TODO), stage_count
assert h2_count == sum(1 for s in TODO if s in H2_OLD), h2_count

# Content assertions on the new frames.
_b = new_secs['device-booting']
_bs = stage_markup(_b)
assert re.search(r'iPhone 16</b><span class="t3" style="font-size:12px">'
                 r'Starting</span></div>', _bs), 'bar has version or orientation'
assert _bs.count('role="status"') == 1 and 'Starting…' in _bs
assert 'aria-label="Orientation"' not in _bs
assert 'role="alert"' not in _bs
assert 'aria-label="Device controls"' not in _bs
assert 'Start this device in its own tools' not in _bs
assert _b.startswith('<section id="device-booting"><h2>Device: starting'
                     '<span class="sbb-label">Beta</span>')
assert new_caps['device-booting'].startswith('Beta (jsdom-tested, app pull '
                                             'request #2160, DevicesPanel.')
assert 'DevicesPanel.states.test.tsx' in new_caps['device-booting']
for stale in ('no Starting label', 'is not built', 'what the web builds to'):
    assert stale not in new_caps['device-booting'], stale
for sid in ('device-frozen', 'device-frozen-numbers'):
    s = new_secs[sid]
    for stale in ('the web builds to', 'does not draw it', 'would say',
                  'web does not draw', 'for every platform, while'):
        assert stale not in new_caps[sid], (sid, stale)
    assert 'async () => null' in new_caps[sid], sid
    assert 'does nothing in production' in new_caps[sid], sid
    assert 'Android' in new_caps[sid], sid
    assert 'Rust against fake tools' in new_caps[sid], sid
    assert s.count('>Pixel 8<span class="pb-x"') == 1, sid
    assert 'Restart device' in s
assert 'for 12 seconds.' in new_secs['device-frozen-numbers']
assert 'The emulator has not answered.</p>' in new_secs['device-frozen']
for sid in ('device-crashed', 'device-crashed-numbers'):
    s = new_secs[sid]
    assert 'The simulator stopped' not in s, sid
    assert s.count('>The device stopped</b>') == 1, sid
    assert 'simulator' not in s[:s.index('</h2>')], sid
    assert 'carries none' not in new_caps[sid], sid
    assert 'async () => null' in new_caps[sid], sid
    assert 'never sends a crashed state' in new_caps[sid], sid
    assert 'the frame stays Planned' in new_caps[sid], sid
    assert s.count('>iPhone 16<span class="pb-x"') == 1, sid
assert 'Exit code 9' not in stage_markup(new_secs['device-crashed'])
assert 'Exit code 9 · 0:04 ago</p>' in new_secs['device-crashed-numbers']
for sid in ('device-panel-list', 'device-shutdown'):
    for stale in ('no service sends yet', 'sends only booted and shutdown',
                  'there is no Starting'):
        assert stale not in new_caps[sid], (sid, stale)
    assert 'never sends' in new_caps[sid] and '#2158' in new_caps[sid] or (
        sid == 'device-panel-list' and 'never sends' in new_caps[sid]), sid
    assert label_of(new_secs[sid]) == 'Beta', sid
    assert new_caps[sid].startswith('Beta.'), sid
for sid in IDS:
    assert old_secs[sid].count('class="stage"') == 1
    if sid not in STAGE_EDITS and sid not in H2_OLD:
        assert old_secs[sid][old_secs[sid].index('</p>'):] == (
            new_secs[sid][new_secs[sid].index('</p>'):]), sid
    if sid not in FLIPS and sid not in BETA_KEPT:
        assert new_caps[sid].startswith('Planned'), sid

# Replace the seven sections in page 1.
page1_after = page1_before
for sid in IDS:
    assert page1_after.count(old_secs[sid]) == 1, sid
    page1_after = page1_after.replace(old_secs[sid], new_secs[sid], 1)

# Everything outside the seven frames is byte-identical.
back = page1_after
for sid in IDS:
    assert back.count(new_secs[sid]) == 1
    back = back.replace(new_secs[sid], old_secs[sid], 1)
assert back == page1_before, 'bytes outside the seven frames changed'

assert section_ids(page1_after) == ids1
assert page1_after.count('</section>') == EXPECTED_P1_SECTIONS
assert imbalance(page1_after) == (0, 0), imbalance(page1_after)
for sid in IDS:
    assert imbalance(new_secs[sid]) == (0, 0), sid
assert duplicate_ids(page1_after) == dups1_before
assert page1_after.count(PIN) == len(IDS)
assert page1_after.count(LABEL_PLANNED) == planned_before - pending_flips
assert page1_after.count(LABEL_BETA) == beta_before + pending_flips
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
print('changed page 1 frames this run: %s' % ', '.join(TODO))
print('labels flipped Planned -> Beta this run: %d (%s)'
      % (pending_flips, ', '.join(sorted(FLIPS & set(TODO)))))
print('caption sentence replacements: %d; pins: %d (page 2 0, crew 0)'
      % (edit_count, len(IDS)))
print('stage edits: %d; heading edits: %d' % (stage_count, h2_count))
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
      'heading edits %d; pins %d; planned labels %d -> %d; beta labels %d -> '
      '%d; duplicate ids page 1 %s, page 2 %s, crew %s; crew imbalance %r '
      'unchanged'
      % (EXPECTED_P1_SECTIONS, EXPECTED_P2_SECTIONS, EXPECTED_CREW_SECTIONS,
         len(IDS), pending_flips, edit_count, stage_count, h2_count, len(IDS),
         planned_before, page1_after.count(LABEL_PLANNED), beta_before,
         page1_after.count(LABEL_BETA), dups1_before,
         duplicate_ids(page2_before), duplicate_ids(crew_before),
         crew_imbalance))
print('unmatched exact strings: none')
toc = scan_toc(page1_after)
print('table of contents entries for the seven ids: %s'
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
    print('second run: all seven captions will print "already applied" and '
          'write nothing')
