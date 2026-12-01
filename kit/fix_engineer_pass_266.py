#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Engineer page 1, pass 266: device-agent-driving and device-agent-paused match the app.

Every changed caption takes the pin "Pass 266 (app origin/main a498beb65)",
appended once at the end. Both target frames are read before they are touched;
a missing exact string prints the caption and exits 1, and nothing is written.

Evidence (app #2164, #2167 and #2168 merged, tip a498beb65; web/src/features/
devices/DeviceView.tsx, agent/useDeviceAgent.ts, agent/AgentDevice.tsx,
agent/agent.css, agentApi.ts, DevicesPanel.agentHold.test.tsx; service routes
in crates/orbyn-core/src/devices/agent_device.rs, agent_access.rs and
agent_requests.rs):

  device-agent-driving   Planned -> Beta. The Devices panel reads the service's
                         agent-access state. A thread grant for this device
                         draws the chip (div.dev-agent, data-status, role=
                         status) at the bottom of the stage: "<agent> can use
                         this device" with a Take over button. The service
                         reports a grant, not whether the agent is acting, so
                         useDeviceAgent returns only "granted" or "paused";
                         "driving" (the "is using" wording, the agent cursor
                         span and the dimmed toolbar, data-agent="driving",
                         opacity .55) exists only for the dev-only Planned
                         mock. So the redrawn stage has no cursor, the chip
                         says "claude can use this device" and the toolbar is
                         at full strength. Touching the screen sends the
                         person's own tap, swipe or scroll (sendPointer) and
                         pauses nothing: only setAgentHold, called by the Take
                         over and Hand back button, writes the pause. The chip
                         has no tooltip (title); the thread-header chip of
                         device-agent-permission-granted has one, not this.
  device-agent-paused    Planned -> Beta. Take over and Hand back are one
                         PUT /api/devices/agent-access/grant/paused each, the
                         grant stays. The chip gets the built markup (class
                         dev-agent, data-status="paused", amber border). While
                         paused the service refuses a new request from the
                         agent for that device (agent_requests.rs: 409
                         device_taken_over, "The person is using this device.
                         Wait for them to hand it back."); it does not hold
                         the call, and no test here covers it. The thread
                         header "Waiting for you", the thread line "Waiting for
                         you to hand the device back" and the left-bar row with
                         no spinner exist only in the dev preview
                         (DevicesLivePreview.tsx); the app's thread draws
                         none of them, and the caption says so.

The table of contents entry for device-agent-driving is renamed with the h2
("Device: an agent can use it"). No table of contents entry carries a Planned
label. Other frames with stale wording are printed, never edited, and page 2
and the crew page are read and scanned only: they are never written. The
frames device-agent-permission, -granted, -revoked, -off, -lead and device-
agent-tools are not edited by this script.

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
outside the two frames and the one table of contents link are proved unchanged
by reverting the replacements in memory.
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

PIN = 'Pass 266 (app origin/main a498beb65)'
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
EXPECTED_P1_PLANNED = 307
EXPECTED_P1_BETA = 641
EXPECTED_P1_DUPS = {'merge-strip-hint': 11, 'pf-plan': 12}
EXPECTED_CREW_IMBALANCE = (13, 21)

LABEL_PLANNED = '<span class="sbb-label">Planned</span>'
LABEL_BETA = '<span class="sbb-label">Beta</span>'

IDS = ('device-agent-driving', 'device-agent-paused', 'device-setup-access')
FLIPS = {'device-agent-driving', 'device-agent-paused'}  # Planned -> Beta
# device-setup-access keeps its Beta label; it only gets a reworded line and the pin.
LABEL_BEFORE = {sid: ('Planned' if sid in FLIPS else 'Beta') for sid in IDS}
NOT_EDITED = (
    'device-agent-permission', 'device-agent-permission-granted',
    'device-agent-permission-revoked', 'device-agent-off',
    'device-agent-permission-lead', 'device-agent-tools',
)

TOC_OLD = '<a href="#device-agent-driving">Device: an agent is using it</a>'
TOC_NEW = '<a href="#device-agent-driving">Device: an agent can use it</a>'

# ---------------------------------------------------------------------------
# Caption edits: (old exact string, new string), applied in order, each old
# string must occur exactly once in the old caption.
CAPTION_EDITS = {}

CAPTION_EDITS['device-agent-driving'] = [
    ('While an agent drives, the live screen shows its cursor, a bar at the '
     'bottom of the screen says ' + LDQ + 'Claude Code is using this device'
     + RDQ + ' with Take over, and the toolbar is dimmed. Touching the screen '
     'or choosing Take over pauses the agent (device-agent-paused).',
     'Beta (jsdom-tested, app pull requests #2164, #2167 and #2168; '
     'DevicesPanel.agentHold.test.tsx ' + LDQ + 'draws no agent cursor on a '
     'grant alone' + RDQ + ', ' + LDQ + 'takes the device over from the agent '
     'that holds a grant, with one write' + RDQ + ', ' + LDQ + 'draws no '
     'agent chip for a grant on another device' + RDQ + ' and ' + LDQ
     + 'takes over and hands back by keyboard alone, and the button keeps '
     'focus through the write' + RDQ + '). The Devices panel reads the '
     'service' + RSQ + 's agent-access state (GET /api/devices/agent-access). '
     'A thread grant for this device draws a chip at the bottom of the '
     'screen: ' + LDQ + 'claude can use this device' + RDQ + ' (the name is the '
     'grant' + RSQ + 's agent name) with a Take over button. '
     'The service reports a grant, not whether the agent is acting right now, '
     'so the chip says ' + LDQ + 'can use' + RDQ + ', never ' + LDQ + 'is '
     'using' + RDQ + ', and no agent cursor is drawn on a grant alone. The '
     'toolbar stays at full strength: the app dims it only for a driving '
     'state, which only the dev-only mock sends (DeviceView.tsx, '
     'useDeviceAgent.ts). Take over is PUT /api/devices/agent-access/grant/'
     'paused (Person-class, one write) and turns the chip into the paused one '
     '(device-agent-paused). Only Take over pauses the agent: touching the '
     'screen sends the person' + RSQ + 's own tap, swipe or scroll and '
     'pauses nothing (read from DeviceView.tsx, not tested). A refusal shows '
     'the service' + RSQ + 's sentence and keeps the chip. A grant on '
     'another device draws no chip. Take over works by keyboard and the '
     'button keeps focus.'),
    (' The agent' + RSQ + 's own screenshots and taps are listed in the '
     'thread.',
     ' The thread beside it is the design' + RSQ + 's own (the preview draws '
     'a stand-in thread): its tool rows ' + LDQ + 'Opened' + RDQ + ' and '
     + LDQ + 'Tapping Email' + RDQ + ' are device-agent-tools, Planned.'),
    (' Planned (H27, #1212 and #1215): this exists only against the Planned '
     'client and its dev-only mock. Production answers nothing, so agent '
     'access always resolves off and no request, chip or driving agent can '
     'appear until the agent-device CLI is integrated (H42).',
     ' Not built: a grant exists only after an agent request is answered '
     'through the service' + RSQ + 's request route, and the agent-device CLI '
     'that sends requests is not integrated (H42), so no real agent has used '
     'a device yet. The live screen is a service-listed frame action '
     '(device-live-screen), so the panel here still draws its Planned live-'
     'screen note and pills.'),
    (' The thread is the design' + RSQ + 's own (the preview draws a stand-in '
     'thread); the Devices panel beside it is the built one: tab row, bar, '
     'the stage' + RSQ + 's Planned note, toolbar and Planned pills.',
     ' The Devices panel beside the thread is the built one: tab row, bar, '
     'the chip, toolbar and the Planned pills.'),
]

CAPTION_EDITS['device-agent-paused'] = [
    ('Touching the device or choosing Take over pauses the agent. The bar at '
     'the bottom of the screen says ' + LDQ + 'Paused. You are in control.'
     + RDQ + ' with Hand back, and the toolbar is back to full strength. The '
     'agent' + RSQ + 's next device call waits and the thread shows ' + LDQ
     + 'Waiting for you to hand the device back' + RDQ + '. While the person '
     'is in control the thread header says Waiting for you and its row in the '
     'left bar shows no spinner.',
     'Beta (jsdom-tested, app pull requests #2164, #2167 and #2168; '
     'DevicesPanel.agentHold.test.tsx ' + LDQ + 'takes the device over from '
     'the agent that holds a grant, with one write' + RDQ + ', ' + LDQ
     + 'hands the device back from the paused state' + RDQ + ' and ' + LDQ
     + 'takes over and hands back by keyboard alone, and the button keeps '
     'focus through the write' + RDQ + '). Take over (device-agent-driving) '
     'and Hand back are real writes, each one PUT /api/devices/agent-access/'
     'grant/paused (Person-class): the chip at the bottom of the screen says '
     + LDQ + 'Paused. You are in control.' + RDQ + ' with Hand back, the grant '
     'stays, and Hand back returns the chip to ' + LDQ + 'claude can use this '
     'device' + RDQ + '. Both work by keyboard and the button keeps focus. '
     'The toolbar is at full strength in both states, as the app does not '
     'dim it for a grant. Only Take over pauses; touching the screen does '
     'not. What the service does while paused is a refusal, not a wait: '
     'agent_requests.rs answers a new request from the agent for that device '
     'with 409 ' + LDQ + 'The person is using this device. Wait for them to '
     'hand it back.' + RDQ + ' (code read; no test seen here, and no real '
     'agent has asked, H42). The thread side is the design' + RSQ + 's own '
     'and is not built: the thread header ' + LDQ + 'Waiting for you' + RDQ
     + ', the line ' + LDQ + 'Waiting for you to hand the device back' + RDQ
     + ' and the left-bar row with no spinner exist only in the dev preview '
     '(DevicesLivePreview.tsx), and the app' + RSQ + 's thread draws none of '
     'them, so they are drawn here as the design.'),
    (' Planned (H27, #1212 and #1215): this exists only against the Planned '
     'client and its dev-only mock. Production answers nothing, so agent '
     'access always resolves off and no request, chip or driving agent can '
     'appear until the agent-device CLI is integrated (H42). The thread is '
     'the design' + RSQ + 's own (the preview draws a stand-in thread); the '
     'Devices panel beside it is the built one: tab row, bar, the stage' + RSQ
     + 's Planned note, toolbar and Planned pills.',
     ' A grant exists only after an agent request is answered through the '
     'service' + RSQ + 's request route and the agent-device CLI that sends '
     'requests is not integrated (H42); the live screen is a service-listed '
     'frame action (device-live-screen), so the panel still draws its '
     'Planned live-screen note and pills. The Devices panel beside the '
     'thread is the built one: tab row, bar, the chip, toolbar and the '
     'Planned pills.'),
]
CAPTION_EDITS['device-setup-access'] = [
    (' Pass 258 (app origin/main 1369ef5a6).',
     ' Pass 258 (app origin/main 1369ef5a6). The built setup page (SetupHub.'
     'tsx) says ' + LDQ + 'Touching the device pauses the agent until you '
     'hand it back.' + RDQ + ', but the code pauses only on Take over '
     '(touching sends the person' + RSQ + 's own input; code read, not '
     'tested), so the app' + RSQ + 's sentence is wrong and is reported to '
     'Engineering 1; the frame keeps the built wording until the app '
     'changes.'),
]
EXPECTED_CAPTION_EDITS = sum(len(v) for v in CAPTION_EDITS.values())

# ---------------------------------------------------------------------------
# Stage edits: (old exact markup, new markup) in the part after the caption.
CHIP_BASE = ('role="status" style="position:absolute;left:8px;right:8px;'
             'bottom:8px;display:flex;align-items:center;justify-content:'
             'space-between;gap:8px;padding:6px 8px;border:1px solid ')
CURSOR_OLD = ('<span aria-hidden="true" style="position:absolute;left:104px;'
              'top:106px;width:14px;height:14px;margin:-7px 0 0 -7px;'
              'box-sizing:border-box;border:2px solid var(--main);'
              'border-radius:50%;background:var(--t1);box-shadow:0 0 0 1px '
              'var(--t1)"></span>')
STAGE_EDITS = {
    'device-agent-driving': [
        # no agent cursor on a grant alone
        (CURSOR_OLD, ''),
        # the built chip: div.dev-agent[data-status] role=status
        ('<div ' + CHIP_BASE + 'var(--line2);',
         '<div class="dev-agent" data-status="granted" ' + CHIP_BASE
         + 'var(--line2);'),
        ('<span style="min-width:0;overflow-wrap:anywhere">Claude Code is '
         'using this device</span>',
         '<span style="min-width:0;overflow-wrap:anywhere">claude can use '
         'this device</span>'),
        # the toolbar is not dimmed on a grant
        ('role="toolbar" aria-label="Device controls" style="opacity:.55;'
         'display:flex',
         'role="toolbar" aria-label="Device controls" style="display:flex'),
    ],
    'device-agent-paused': [
        ('<div ' + CHIP_BASE + 'var(--amber-line);',
         '<div class="dev-agent" data-status="paused" ' + CHIP_BASE
         + 'var(--amber-line);'),
    ],
}
EXPECTED_STAGE_EDITS = sum(len(v) for v in STAGE_EDITS.values())
H2_OLD = {'device-agent-driving':
          '<h2>Device: an agent is using it<span class="sbb-'}
H2_NEW = {'device-agent-driving':
          '<h2>Device: an agent can use it<span class="sbb-'}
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



def stripped_stage(sec):
    """Visible text of the device area of a frame's stage."""
    k = (sec.index('aria-label="Device tabs"') if 'aria-label="Device tabs"'
         in sec else sec.index('<div class="stage"'))
    body = re.sub(r'<[^>]+>', ' ', sec[k:])
    return ' '.join(body.split())


def stage_markup(sec):
    k = sec.index('aria-label="Device tabs"')
    return sec[k:]




STALE_PATTERNS = (
    'is using this device', 'is using it', 'using this device',
    'agent cursor', 'agent' + RSQ + 's cursor', 'its cursor',
    'Touching the device', 'touching the screen', 'next device call',
    'device-agent-driving', 'device-agent-paused',
)


def scan_other_frames(text, page, exclude):
    """Print other frames whose text still speaks of an agent using a device,
    an agent cursor, touching the screen, or points at the two frames. Read only."""
    hits = []
    for sid, sec in iter_sections(text):
        if sid in exclude:
            continue
        plain = ' '.join(re.sub(r'<[^>]+>', ' ', sec).split())
        why = [p for p in STALE_PATTERNS if p in plain]
        if why:
            hits.append((sid, why))
    if not hits:
        print('%s: no other frame matches' % page)
    for sid, why in hits:
        owner = (' (lead is judging it; not touched)'
                 if sid in NOT_EDITED else '')
        print('%s: other frame %s: %s; printed, not edited%s'
              % (page, sid, '; '.join(why), owner))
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
    if label == LABEL_BEFORE[sid] and PIN not in cap:
        state[sid] = 'old'
    elif label == 'Beta' and cap.count(PIN) == 1 and cap.endswith(PIN_SENTENCE):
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
toc_state = ('old' if page1_before.count(TOC_OLD) == 1 and
             page1_before.count(TOC_NEW) == 0 else
             'new' if page1_before.count(TOC_NEW) == 1 and
             page1_before.count(TOC_OLD) == 0 else None)
assert toc_state is not None, 'table of contents entry is neither old nor new'
assert (toc_state == 'new') == ('device-agent-driving' in DONE), (
    toc_state, DONE)
pending_flips = len(FLIPS & set(TODO))
exp_planned = EXPECTED_P1_PLANNED - len(FLIPS) + pending_flips
exp_beta = EXPECTED_P1_BETA + len(FLIPS) - pending_flips

if not TODO:
    assert page1_before.count(PIN) == len(IDS), page1_before.count(PIN)
    assert page2_before.count('Pass 266') == 0 and crew_before.count('Pass 266') == 0
    assert planned_before == exp_planned, planned_before
    assert beta_before == exp_beta, beta_before
    print('already applied: page 1 carries the pass-266 edits; nothing written')
    print('page 1: Planned %d, Beta %d' % (planned_before, beta_before))
    print('page 1 sha256: %s' % page1_sha)
    print('page 2 sha256: %s (unchanged)' % page2_sha)
    print('crew sha256: %s (unchanged)' % crew_sha)
    page1_size_guard(page1_len, 'already applied')
    sys.exit(0)

assert page1_before.count('Pass 266') == len(DONE), page1_before.count('Pass 266')
assert page2_before.count('Pass 266') == 0 and crew_before.count('Pass 266') == 0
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
    before_stage_text = stripped_stage(sec)
    for old, new in STAGE_EDITS.get(sid, ()):
        n = rest.count(old)
        if n != 1:
            missing(sid, old_caps[sid], 'stage markup', old, n)
        rest = rest.replace(old, new, 1)
        stage_count += 1
    sec = head + '<p>%s</p>' % cap + rest
    if sid in FLIPS:
        assert sec.count(LABEL_PLANNED) == 1 and sec.count(LABEL_BETA) == 0, sid
        sec = sec.replace(LABEL_PLANNED, LABEL_BETA, 1)
    assert label_of(sec) == 'Beta', sid
    new_secs[sid] = sec
    stage_before_after[sid] = (before_stage_text, stripped_stage(sec))
assert edit_count == sum(len(CAPTION_EDITS[s]) for s in TODO), edit_count
assert stage_count == sum(len(STAGE_EDITS.get(s, ())) for s in TODO), stage_count
assert h2_count == sum(1 for s in TODO if s in H2_OLD), h2_count

# Content assertions on the new frames.
_d = new_secs['device-agent-driving']
_ds = stage_markup(_d)
_p = new_secs['device-agent-paused']
_ps = stage_markup(_p)
assert _d.startswith('<section id="device-agent-driving"><h2>Device: an agent '
                     'can use it<span class="sbb-label">Beta</span>')
assert _p.startswith('<section id="device-agent-paused"><h2>Device: paused '
                     'because you took over<span class="sbb-label">Beta</span>')
for s, cap in ((_ds, new_caps['device-agent-driving']),
               (_ps, new_caps['device-agent-paused'])):
    assert cap.startswith('Beta (jsdom-tested, app pull requests #2164, #2167 '
                          'and #2168; DevicesPanel.agentHold.test.tsx '), cap[:80]
    for stale in ('Planned (H27', 'Production answers nothing',
                  'always resolves off', 'Claude Code is using',
                  'is using this device</span>', 'dev-only mock supplies'):
        assert stale not in cap and stale not in s, stale
    assert s.count('role="status"') == 1 and s.count('class="dev-agent"') == 1
    assert 'aria-label="Device controls"' in s and 'opacity:.55;display' not in s
    assert s.count('role="img" aria-label="Live screen of iPhone 16"') == 1
    assert 'border-radius:50%;background:var(--t1)' not in s, 'cursor left'
    assert s.count('Live screen · Planned') == 1
assert 'data-status="granted"' in _ds and '>claude can use this device</span>' in _ds
assert '>Take over</span>' in _ds and 'Hand back' not in _ds
assert 'data-status="paused"' in _ps and '>Paused. You are in control.</span>' in _ps
assert '>Hand back</span>' in _ps and 'Take over' not in _ps
assert 'Waiting for you</span>' in _p and 'Waiting for you to hand the device back</span>' in _p
assert 'DevicesLivePreview.tsx' in new_caps['device-agent-paused']
assert 'not built' in new_caps['device-agent-paused']
assert 'a refusal, not a wait' in new_caps['device-agent-paused']
assert 'touching the screen' in new_caps['device-agent-driving']
assert 'never ' + LDQ + 'is using' in new_caps['device-agent-driving']
# the chip is the only thing the paused frame changed outside caption and label
_op = old_secs['device-agent-paused']
assert 'device-agent-paused' in DONE or _op.replace(_op[_op.index('<p>'):_op.index('</p>') + 4], '').replace(
    LABEL_PLANNED, LABEL_BETA) == _p.replace(
    _p[_p.index('<p>'):_p.index('</p>') + 4], '').replace(
    'class="dev-agent" data-status="paused" ', '')
_os, _ns = old_secs['device-setup-access'], new_secs['device-setup-access']
assert label_of(_ns) == 'Beta' and _ns.count(PIN) == 1
_BUILT = 'Touching the device pauses the agent until you hand it back.'
assert _BUILT in _ns[_ns.index('<div class="stage"'):], 'stage must keep the built string'
assert 'ahead of the app' not in new_caps['device-setup-access']
assert _ns[_ns.index('</p>'):] == _os[_os.index('</p>'):], 'stage changed'
assert new_caps['device-setup-access'].startswith(old_caps['device-setup-access'][:-1])
for sid in IDS:
    assert old_secs[sid].count('class="stage"') == 1
    assert old_secs[sid].count('<svg') == new_secs[sid].count('<svg'), sid

# Replace the two sections and the one table of contents link in page 1.
page1_after = page1_before
for sid in IDS:
    assert page1_after.count(old_secs[sid]) == 1, sid
    page1_after = page1_after.replace(old_secs[sid], new_secs[sid], 1)
toc_edits = 0
if toc_state == 'old':
    assert page1_after.count(TOC_OLD) == 1
    page1_after = page1_after.replace(TOC_OLD, TOC_NEW, 1)
    toc_edits = 1

# Everything outside the two frames and the link is byte-identical.
back = page1_after
if toc_edits:
    assert back.count(TOC_NEW) == 1
    back = back.replace(TOC_NEW, TOC_OLD, 1)
for sid in IDS:
    assert back.count(new_secs[sid]) == 1
    back = back.replace(new_secs[sid], old_secs[sid], 1)
assert back == page1_before, 'bytes outside the two frames changed'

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
assert page1_delta == (sum(blen(new_secs[s]) - blen(old_secs[s]) for s in IDS)
                       + toc_edits * (blen(TOC_NEW) - blen(TOC_OLD)))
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
print('stage edits: %d; heading edits: %d; table of contents link edits: %d'
      % (stage_count, h2_count, toc_edits))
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
      'heading edits %d; toc edits %d; pins %d; planned labels %d -> %d; beta '
      'labels %d -> %d; duplicate ids page 1 %s, page 2 %s, crew %s; crew '
      'imbalance %r unchanged'
      % (EXPECTED_P1_SECTIONS, EXPECTED_P2_SECTIONS, EXPECTED_CREW_SECTIONS,
         len(IDS), pending_flips, edit_count, stage_count, h2_count,
         toc_edits, len(IDS), planned_before,
         page1_after.count(LABEL_PLANNED), beta_before,
         page1_after.count(LABEL_BETA), dups1_before,
         duplicate_ids(page2_before), duplicate_ids(crew_before),
         crew_imbalance))
print('unmatched exact strings: none')
toc = scan_toc(page1_after)
print('table of contents entries for the two ids: %s'
      % ('; '.join('%s = %r' % t for t in toc) or 'none'))
assert not any('Planned' in t[1] for t in toc)
print('no table of contents label carries Planned')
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
    print('second run: both captions will print "already applied" and '
          'write nothing')
