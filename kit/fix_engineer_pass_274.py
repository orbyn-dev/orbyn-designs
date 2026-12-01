#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 274: the four device frames device-frozen, device-frozen-numbers,
device-crashed and device-crashed-numbers go from Planned to Beta.

They were Planned "only because of the action" (Restart device and Start it
again went through a Planned client that answered null). Since app #2192 (iOS
start and restart routes), #2197 (web start and restart wired to those routes,
commit 7544824f7) and #2198 (Android emulator start, restart and crash
observation, service side, commit 40a684f35) both actions are real:

- DeviceView.tsx: Restart device (frozen) opens a confirm titled "Restart this
  device?" with the device name and "It is stopped and started again. Anything
  open on it is lost." (Not now, Restart device) and then sends POST
  /api/devices/{id}/restart; Start it again (crashed) sends POST
  /api/devices/{id}/start with no confirm; a failure shows "Couldn't
  restart|start <name>. <service sentence>" with Try again.
- DevicesPanel.states.test.tsx covers each of those.
- The service sends crashed (exit_code, ended_secs_ago) only for an Android
  emulator it started itself (docs/devices.md, android_start_tests.rs); iOS
  never reports crashed. The two crashed stages therefore name the device
  Pixel 8 (was iPhone 16).
- The built Devices header says Beta in the devices view (DevicesPanel.tsx), so
  the stage's header pill goes from Planned to Beta, as on device-running.

Only artifacts/engineer-designs.html (page 1) is written. Each changed caption
keeps its older pins and takes "Pass 274 (app origin/main 3dd2f4251)" appended
once. A missing exact string prints the caption and exits 1 with nothing
written; a second run prints "already applied" and writes nothing.

Options: --dry-run exercises every assertion and writes nothing;
--out-page1 PATH reads and writes that file instead of page 1; --out-page2 and
--out-crew are accepted for the kit's shared interface and are never touched
(page 2 and the crew page are not changed).
Checks: page 1 stays balanced and gains no duplicate id; size guard: fail at
>= 16,600,000 bytes, warn above 16,500,000.
"""
import hashlib
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PIN = 'Pass 274 (app origin/main 3dd2f4251)'
PIN_SENTENCE = ' ' + PIN + '.'
PAGE1_SIZE_LIMIT = 16_600_000
PAGE1_SIZE_WARN = 16_500_000
EXPECTED_P1_SECTIONS = None  # taken from the input and checked unchanged

PILL_OLD = ('<span class="st planned" style="margin-left:8px;vertical-align:middle;'
            'height:20px"><i class="sd"></i>Planned</span>')
PILL_NEW = ('<span class="st beta" style="margin-left:8px;vertical-align:middle;'
            'height:20px"><i class="sd"></i>Beta</span>')
LABEL_OLD = '<span class="sbb-label">Planned</span></h2>'
LABEL_NEW = '<span class="sbb-label">Beta</span></h2>'

COMMON_LIMITS = (
    'Limits: the service tests are Rust against fake tools only, so nothing ran '
    'against a real emulator; iOS simctl start and restart (#2192) were not run '
    'for real; the web tests run in jsdom against the web’s mock service.'
)

FROZEN_OPEN = (
    'Beta (web tests: DevicesPanel.states.test.tsx “replaces a frozen device’s '
    'screen with Not responding, and restarts it after a confirm” and “sends '
    'nothing when the restart confirm is dismissed”; service tests: '
    'crates/orbyn-core/src/devices/state_tests.rs '
    'a_silent_emulator_is_frozen_after_the_wait_and_booted_again_when_it_answers '
    'and android_start_tests.rs a_restart_stops_through_emu_kill_and_is_not_a_crash; '
    'app #2158, #2160, #2192, #2197 and #2198). '
)
FROZEN_NUMBERS_OPEN = (
    'Beta (web tests: DevicesPanel.states.test.tsx “says how long a frozen device '
    'has been silent when the service sent the seconds, and not otherwise” and '
    '“replaces a frozen device’s screen with Not responding, and restarts it '
    'after a confirm”; model.test.ts “the frozen and crashed numbers”; service '
    'tests: state_tests.rs; app #2158, #2160, #2192, #2197 and #2198). '
)
CRASHED_OPEN = (
    'Beta (web tests: DevicesPanel.states.test.tsx “draws the crashed overlay in '
    'red with Start it again”, “starts a crashed device with one write and no '
    'confirm” and “shows the service’s own sentence when it cannot start the '
    'device, and offers Try again”; service tests: '
    'crates/orbyn-core/src/devices/android_start_tests.rs '
    'an_unexpected_exit_code_reads_crashed_with_its_code, '
    'a_signal_exit_reads_crashed_as_128_plus_the_signal and '
    'a_crash_is_cleared_by_a_later_start_and_by_ten_minutes; app #2165, #2192, '
    '#2197 and #2198). '
)
CRASHED_NUMBERS_OPEN = (
    'Beta (web tests: DevicesPanel.states.test.tsx “draws the crashed device’s '
    'exit code and age when the service sent them”, which asserts “Exit code 9 · '
    '0:04 ago” and “The device process exited.”, and “starts a crashed device '
    'with one write and no confirm”; model.test.ts “the frozen and crashed '
    'numbers”; service tests: android_start_tests.rs '
    'an_unexpected_exit_code_reads_crashed_with_its_code and '
    'a_signal_exit_reads_crashed_as_128_plus_the_signal; app #2165, #2192, #2197 '
    'and #2198). '
)

FROZEN_BODY = (
    'The service sends frozen for an Android emulator that adb lists and that has '
    'not answered a read for 10 seconds; the first seconds of silence still read as '
    'booted, one answer clears it, and an iOS simulator never reads as frozen. Only '
    'an emulator can be frozen, so this is an Android emulator and the overlay says '
    '“The emulator has not answered.” The bar says Not responding and the stage is '
    'replaced by “Not responding” over that line, with one action, Restart device. '
    'There is no toolbar and no screenshot, only the Planned pills; the panel '
    'header pill reads Beta, as the built Devices view draws it. No number is drawn '
    'here because the service sent no unresponsive_secs; when it does, the line '
    'carries the seconds (device-frozen-numbers). Restart device is built. The '
    'button does not restart at once: it opens a confirm titled “Restart this '
    'device?” with the device name and “It is stopped and started again. Anything '
    'open on it is lost.”, whose buttons are Not now and Restart device (this '
    'confirm is described here and is not drawn as its own frame). Not now sends '
    'nothing; Restart device sends one POST /api/devices/{id}/restart and the list '
    'is read again. For an Android emulator the service stops it with adb emu kill, '
    'waits up to 4 seconds, stops its own child only if it started it, and starts '
    'it again (an emulator that will not end answers tool_timeout, 504); a person-'
    'started emulator is only ever stopped through adb emu kill. A failure shows '
    '“Couldn’t restart” and the device name, then the service’s own sentence, '
    'with Try again (not drawn here). ' + COMMON_LIMITS + ' Whether a really '
    'frozen emulator obeys adb emu kill is not confirmed. The tab row, bar and '
    'stage follow the app (#1203, #1215, #2160).'
)
FROZEN_NUMBERS_BODY = (
    'The service sends unresponsive_secs, the whole seconds an Android emulator has '
    'been silent, at least 10 when it is frozen (app #2158), and the web draws it: '
    'the overlay says “The emulator has not answered for 12 seconds.” (12 is a '
    'sample; the seconds are rounded, and one second reads “1 second”). Everything '
    'else is as in device-frozen: an Android emulator, no toolbar, no screenshot, '
    'only the Planned pills, the Beta header pill, and one action, Restart device, '
    'which opens the confirm “Restart this device?” (“It is stopped and started '
    'again. Anything open on it is lost.”, with Not now and Restart device) before '
    'it sends one restart. ' + COMMON_LIMITS
)
CRASHED_BODY = (
    'The bar says Stopped and the stage is replaced by “The device stopped” over '
    '“The device process exited.”, with one action, Start it again; red is used on '
    'the overlay because it failed, and a device the person shut down gets no red. '
    'The contract carries exit_code and ended_secs_ago, and the number line is '
    'drawn from only the parts the service sent; here none were sent, so no number '
    'line is drawn (device-crashed-numbers keeps the version with them). There is '
    'no toolbar and no screenshot, only the Planned pills; the panel header pill '
    'reads Beta. The service sends crashed only for an Android emulator it started '
    'itself: an exit it did not ask for, other than exit code 0, is crashed for ten '
    'minutes or until the next successful start of that AVD; a simulator that shuts '
    'down on its own stays shut down, and an emulator the person started or closed '
    'is never crashed. So this frame names an Android emulator, Pixel 8 (it named an '
    'iPhone before: an iOS device never arrives as crashed from the service). Start '
    'it again has no confirm: it sends one POST /api/devices/{id}/start, which '
    'spawns the emulator with its fixed arguments from the AVD name the service '
    'itself listed. A failure shows “Couldn’t start” and the device name, then the '
    'service’s own sentence, with Try again (not drawn here); for example a start of '
    'an AVD that is already running answers 409 device_already_running (“That '
    'emulator is already running.”), and a start while another emulator the service '
    'started is still booting answers 409 emulator_still_booting. ' + COMMON_LIMITS +
    ' How long a real emulator takes to release its AVD (a start right after a '
    'crash may fail and read crashed again) and the exit codes a real crash gives '
    'are not confirmed. The tab row, bar and stage follow the app (#1203, #1215, '
    '#2165).'
)
CRASHED_NUMBERS_BODY = (
    'The contract carries exit_code and ended_secs_ago, and the number line is drawn '
    'from only the parts the service sent (“Exit code 9 · 0:04 ago” is a sample). '
    'The service sends both for an Android emulator it started that ended without a '
    'stop it asked for: exit_code is the process exit code (a signal is 128 plus its '
    'number), and after a core restart exit_code is absent, so the line then carries '
    'only the age. Everything else is as in device-crashed: an Android emulator, red '
    'because it failed, no toolbar, no screenshot, only the Planned pills, the Beta '
    'header pill, and one action, Start it again, with no confirm. ' + COMMON_LIMITS
)

TARGETS = [
    # sid, old caption opening (exact start), open, body, expected iPhone 16 count in the stage
    ('device-frozen', 'Planned, only because of the action: the state and the overlay are built',
     FROZEN_OPEN, FROZEN_BODY, 0),
    ('device-frozen-numbers', 'Planned, only because of the action: the service sends unresponsive_secs',
     FROZEN_NUMBERS_OPEN, FROZEN_NUMBERS_BODY, 0),
    ('device-crashed', 'Planned: the overlay, the title and the action are built',
     CRASHED_OPEN, CRASHED_BODY, 2),
    ('device-crashed-numbers', 'Planned: the overlay, the title “The device stopped”, the number line',
     CRASHED_NUMBERS_OPEN, CRASHED_NUMBERS_BODY, 2),
]
H2 = {
    'device-frozen': 'Device: not responding',
    'device-frozen-numbers': 'Device: not responding, with how long',
    'device-crashed': 'Device: stopped',
    'device-crashed-numbers': 'Device: stopped, with the exit code',
}


def arg(name):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else None


DRY = '--dry-run' in sys.argv
PAGE1 = os.path.abspath(arg('--out-page1')) if arg('--out-page1') else os.path.join(ROOT, 'artifacts', 'engineer-designs.html')
for _opt in ('--out-page2', '--out-crew'):
    arg(_opt)  # accepted, never used


def read_text(path):
    with open(path, encoding='utf-8', newline='') as f:
        return f.read()


def blen(text):
    return len(text.encode('utf-8'))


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


def duplicate_ids(text):
    seen, dups = set(), {}
    for value in re.findall(r'\bid="([^"]+)"', text):
        if value in seen:
            dups[value] = dups.get(value, 1) + 1
        else:
            seen.add(value)
    return dups


def strip_tags(s):
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', s)).strip()


def size_guard(size, where):
    print('page 1 size %s: %d bytes (hard limit: < %d; warning above %d)'
          % (where, size, PAGE1_SIZE_LIMIT, PAGE1_SIZE_WARN))
    if size > PAGE1_SIZE_WARN:
        print('WARNING: page 1 is above the %d-byte warning line' % PAGE1_SIZE_WARN)
    if size >= PAGE1_SIZE_LIMIT:
        print('page 1 is too large: %d bytes' % size)
        sys.exit(1)


def missing(sid, cap, what, wanted, found):
    print('missing exact string in section %s: %s' % (sid, what))
    print('wanted: %s' % (wanted,))
    print('found: %s' % (found,))
    print('caption: %s' % cap)
    sys.exit(1)


def bounds(text, sid):
    marker = '<section id="%s">' % sid
    if text.count(marker) != 1:
        print('section %s found %d times' % (sid, text.count(marker)))
        sys.exit(1)
    a = text.index(marker)
    return a, text.index('</section>', a) + len('</section>')


def caption_of(sec):
    a = sec.index('</h2><p>') + len('</h2><p>')
    return sec[a:sec.index('</p><div class="stage">')]


text = read_text(PAGE1)
before_len = blen(text)
sha_before = hashlib.sha256(text.encode('utf-8')).hexdigest()
assert text.startswith('<title>Orbyn Engineer Designs</title>'), 'not page 1'
n_sections = text.count('<section id=')
assert n_sections == text.count('</section>'), 'section tags unbalanced'
assert imbalance(text) == (0, 0), imbalance(text)
dups_before = duplicate_ids(text)
size_guard(before_len, 'input')

# Already applied: every target caption carries the pin.
applied = []
for sid, *_ in TARGETS:
    a, b = bounds(text, sid)
    applied.append(PIN in caption_of(text[a:b]))
if all(applied):
    assert text.count(PIN) == 4
    for sid, *_ in TARGETS:
        assert text.count('<a href="#%s">%s</a>' % (sid, H2[sid])) == 1
    print('Pass 274: already applied (engineer-designs.html %d bytes)' % before_len)
    sys.exit(0)
assert not any(applied), 'partly applied: %r' % (applied,)
assert PIN not in text

out = text
report = []
for sid, old_open, new_open, body, iphones in TARGETS:
    a, b = bounds(out, sid)
    sec = out[a:b]
    cap = caption_of(sec)
    if not cap.startswith(old_open):
        missing(sid, cap, 'caption opening', old_open, cap[:100])
    if cap.count(' Pass 2') < 1:
        missing(sid, cap, 'older pins', ' Pass 2', cap.count(' Pass 2'))
    tail = cap[cap.index(' Pass 2'):]  # the older pins stay
    assert tail.count('(app origin/main') == tail.count('Pass 2'), tail
    new_cap = new_open + body + tail + PIN_SENTENCE
    for gone in ('async () => null', 'stays Planned', 'Planned client'):
        assert gone not in new_cap, (sid, gone)
    h2_old = '<h2>%s%s' % (H2[sid], LABEL_OLD)
    h2_new = '<h2>%s%s' % (H2[sid], LABEL_NEW)
    if sec.count(h2_old) != 1:
        missing(sid, cap, 'h2 with Planned label', h2_old, sec.count(h2_old))
    stage_at = sec.index('<div class="stage">')
    head, stage = sec[:stage_at], sec[stage_at:]
    if stage.count(PILL_OLD) != 1:
        missing(sid, cap, 'header Planned pill', PILL_OLD, stage.count(PILL_OLD))
    if stage.count('iPhone 16') != iphones:
        missing(sid, cap, 'stage device name', 'iPhone 16 x%d' % iphones, stage.count('iPhone 16'))
    stage_new = stage.replace(PILL_OLD, PILL_NEW, 1)
    if iphones:
        stage_new = stage_new.replace('iPhone 16', 'Pixel 8')
        assert 'iPhone 16' not in stage_new
    head_new = head.replace(h2_old, h2_new, 1).replace('<p>%s</p>' % cap, '<p>%s</p>' % new_cap, 1)
    assert head_new.count(new_cap) == 1 and head_new.count(h2_new) == 1
    new_sec = head_new + stage_new
    assert imbalance(new_sec) == imbalance(sec), (sid, imbalance(new_sec), imbalance(sec))
    out = out[:a] + new_sec + out[b:]
    report.append((sid, cap, new_cap, blen(sec), blen(new_sec), iphones))

# Table of contents: the links carry no label, so they are unchanged.
for sid, *_ in TARGETS:
    assert out.count('<a href="#%s">%s</a>' % (sid, H2[sid])) == 1, sid

assert out.count(PIN) == 4, out.count(PIN)
assert out.count('<section id=') == n_sections == out.count('</section>')
assert imbalance(out) == (0, 0), imbalance(out)
assert duplicate_ids(out) == dups_before, 'duplicate ids changed'
after_len = blen(out)
assert 0 < after_len - before_len < 15000, after_len - before_len

for sid, cap, new_cap, b0, b1, iph in report:
    print('== %s' % sid)
    print('old caption: %s' % strip_tags(cap))
    print('new caption: %s' % strip_tags(new_cap))
    print('section bytes %d -> %d; stage: header pill Planned -> Beta; '
          'device name iPhone 16 -> Pixel 8 x%d' % (b0, b1, iph))
print('h2 labels Planned -> Beta: %s' % ', '.join(t[0] for t in TARGETS))
print('toc edits: none (links carry no label)')
print('counts asserted: sections %d unchanged; pins 4; header pills 4; '
      'iPhone 16 renamed 4 (2 sections x 2); duplicate ids unchanged %r; '
      'unmatched exact strings: none' % (n_sections, dups_before))
print('page 1 bytes: %d -> %d (%+d)' % (before_len, after_len, after_len - before_len))
if DRY:
    size_guard(after_len, 'dry run (not written)')
    print('dry run: nothing written')
else:
    size_guard(after_len, 'before write')
    data = out.encode('utf-8')
    with open(PAGE1, 'w', encoding='utf-8', newline='') as f:
        f.write(out)
    with open(PAGE1, 'rb') as f:
        assert f.read() == data, 'write did not round-trip'
    print('page 1 updated: %s (%d bytes on disk)' % (PAGE1, os.path.getsize(PAGE1)))
    print('second run: prints "already applied" and writes nothing')
