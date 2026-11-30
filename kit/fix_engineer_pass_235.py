#!/usr/bin/env python3
"""Engineer, pass 235: Android touch, swipe, scroll and typing are built (page 1 captions
and three new page-2 frames).

Page 1 (artifacts/engineer-designs.html) is patched in place, inside three captions only:
  device-input-android  the "Touch and swipe need the live screen" sentence becomes the
                        built sentence naming page 2's three frames; the caption keeps
                        " Pass 211 (app origin/main 20661e3fe)." and gains
                        " Pass 235 (app origin/main c9ae9d75e)."
  device-input-touch    the refusal sentence becomes the iPhone refusal, with Android
                        built (device-input-android-touch on page 2).
  device-input-text     the production "Typing ... Planned" sentence becomes the iPhone
                        refusal, with Android built (device-input-android-type on page 2).
No markup changes. Reversing the three replacements restores page 1 byte for byte; the
page grows by 95 bytes, well under the 3,000-byte cap.

Page 2 (artifacts/engineer-designs-2.html), using kit/page2.py the way pass 233 does:
  group "Devices (continued)"
    device-input-android-touch        the Android stage, live screen and the press ring
    device-input-android-type         the same stage with Type text pressed and
                                      user@example.com in the field
    device-input-android-type-refused the same stage with hello! #1 and the red refusal
                                      under the field
The Android stage is read from page 1's device-input-android; the live-screen sketch is
the Pixel 8 screen from device-panel-screenshot (the stage's "No screenshot yet" note is
replaced). The ring is the exact markup from device-input-touch, over the Android screen.
The Type text pressed row and the textbox + Send row are page-1 device-input-text's exact
markup. The two built "Live screen · Planned" and "Type text · Planned" pills are dropped;
Record and Device tools stay Planned. The Android toolbar, Back, Home and Recents stay.

The pin "Pass 235 (app origin/main c9ae9d75e)" is once in each page-2 caption and once in
page 1's device-input-android caption. A second run prints "already applied" and writes
nothing. All counts are asserted; page 2's existing sections are byte-identical, and
stripping the new group heading, three sections and three TOC links gives page 2's input
byte for byte.

--out-page1 PATH / --out-page2 PATH read and write those copies (a dry run: the artifact
is not touched); --dry-run exercises every assertion and writes nothing at all.
"""
import hashlib
import os
import re
import sys
from html.parser import HTMLParser

import page2

PIN = 'Pass 235 (app origin/main c9ae9d75e)'
GROUP = 'Devices (continued)'
SIDS = (
    'device-input-android-touch',
    'device-input-android-type',
    'device-input-android-type-refused',
)
TITLES = (
    'Device: Android touch, swipe and scroll',
    'Device: Android typing',
    'Device: Android typing, a character the service refuses',
)
EXISTING = [
    's-x-maint-requests',
    's-x-maint-requests-empty',
    's-x-maint-requests-error',
    's-x-maint-process-paused',
    's-x-maint-pause-failed',
    'editor-comment-peek',
    'editor-comment-peek-stale',
    'editor-comment-peek-flip',
    'editor-comment-peek-narrow',
    'add-project-new-options',
    'add-project-new-publish',
    'add-project-new-no-host',
    't3gap-issue-detail-reopened',
]
P1_SECTIONS = 1733
P2_SECTIONS_BEFORE = 13
P2_SECTIONS_AFTER = 16
PAGE1_GROWTH_LIMIT = 3000
PAGE1_HARD_LIMIT = 16_777_216
PAGE2_GROWTH_LIMIT = 100_000
EXPECTED_P1_DELTA = 95

# ------------------------------------------------------------------------------------------------ arguments
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PAGE1 = os.path.join(ROOT, 'artifacts', 'engineer-designs.html')
PAGE2 = os.path.join(ROOT, 'artifacts', 'engineer-designs-2.html')


def arg(name):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else None


OUT1 = arg('--out-page1')
OUT2 = arg('--out-page2')
DRY = '--dry-run' in sys.argv
READ1 = os.path.abspath(OUT1) if OUT1 else PAGE1
READ2 = os.path.abspath(OUT2) if OUT2 else PAGE2
assert READ1 != READ2, 'page 1 and page 2 are the same path'
assert os.path.exists(READ1), READ1
assert os.path.exists(READ2), READ2
if DRY:
    WRITE1 = WRITE2 = None
elif OUT1 or OUT2:
    WRITE1 = os.path.abspath(OUT1) if OUT1 else None
    WRITE2 = os.path.abspath(OUT2) if OUT2 else None
    assert WRITE1 != WRITE2, 'page 1 and page 2 are the same output path'
else:
    WRITE1, WRITE2 = PAGE1, PAGE2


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


def sub1(s, old, new, what=''):
    assert old, what
    n = s.count(old)
    assert n == 1, '%s: expected exactly 1 occurrence, found %d' % (what or old[:120], n)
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


# ------------------------------------------------------------------------------------------------ page 1, captions
page1_before = read_text(READ1)
page1_bytes = page1_before.encode('utf-8')
with open(READ1, 'rb') as f:
    assert f.read() == page1_bytes, 'page 1 did not read back byte for byte'
page1_sha = sha256(page1_bytes)
assert page1_before.startswith('<title>Orbyn Engineer Designs</title>'), 'not page 1'
assert not page1_before.startswith('<!doctype html>'), 'page 1 must not carry a skeleton'
page1_ids = section_ids(page1_before)
assert len(page1_ids) == P1_SECTIONS, len(page1_ids)
assert len(set(page1_ids)) == P1_SECTIONS, 'page 1 section ids are not unique'
assert page1_before.count('<section id=') == P1_SECTIONS
assert page1_before.count('</section>') == P1_SECTIONS
P1 = page2.read_sections(page1_before)
assert list(P1) == page1_ids, 'page 1 sections are not in document order'

P1_ANDROID = 'device-input-android'
P1_TOUCH = 'device-input-touch'
P1_TEXT = 'device-input-text'
for sid in (P1_ANDROID, P1_TOUCH, P1_TEXT):
    assert sid in P1, sid
for sid in SIDS:
    assert sid not in P1, sid
assert page1_before.count(PIN) in (0, 1), page1_before.count(PIN)

OLD_ANDROID = (
    'Touch and swipe need the live screen, which is Planned: the production client has '
    'none (planned.test.ts “sends nothing for the Planned live screen, pointer, typing or '
    'agent state either”; DeviceLive.test.tsx “keeps the live screen Planned in production '
    'while the built toolbar keeps working”; device-input-touch).'
)
NEW_ANDROID = (
    'Touch, swipe, scroll and typing are built for a booted Android device (pull request '
    '#2009; device-input-android-touch, device-input-android-type and '
    'device-input-android-type-refused on page 2). iOS stays Planned (device-input-touch, '
    'device-input-text). Nothing here has run against a real adb.'
)
OLD_TOUCH = (
    'A refusal shows “Touch, swipe and scroll are Planned. The service has no live screen '
    'yet.” in red under the stage.'
)
NEW_TOUCH = (
    'On an iPhone the app refuses with “This device can’t take touch, swipe or scroll yet.” '
    'in red under the stage; Android is built (device-input-android-touch on page 2).'
)
OLD_TEXT = (
    'a send in production answers “Typing on a device is Planned. The service has no such '
    'action yet.” in red.'
)
NEW_TEXT = (
    'on an iPhone a send answers “This device can’t take typed text yet.” in red; Android '
    'is built (device-input-android-type on page 2).'
)
PIN_211 = ' Pass 211 (app origin/main 20661e3fe).'
PIN_235 = ' ' + PIN + '.'
assert OLD_ANDROID not in NEW_ANDROID
assert OLD_TOUCH not in NEW_TOUCH
assert OLD_TEXT not in NEW_TEXT
assert NEW_ANDROID.endswith('Nothing here has run against a real adb.')
assert NEW_TOUCH.endswith('(device-input-android-touch on page 2).')
assert NEW_TEXT.endswith('(device-input-android-type on page 2).')
for text in (OLD_ANDROID, OLD_TOUCH, OLD_TEXT, NEW_ANDROID, NEW_TOUCH, NEW_TEXT):
    assert '<' not in text and '>' not in text, text

P1_DELTA = (len(NEW_ANDROID.encode('utf-8')) - len(OLD_ANDROID.encode('utf-8'))
            + len(NEW_TOUCH.encode('utf-8')) - len(OLD_TOUCH.encode('utf-8'))
            + len(NEW_TEXT.encode('utf-8')) - len(OLD_TEXT.encode('utf-8'))
            + len(PIN_235.encode('utf-8')))
assert P1_DELTA == EXPECTED_P1_DELTA, P1_DELTA
assert P1_DELTA <= PAGE1_GROWTH_LIMIT, P1_DELTA
P1_EDITS = (
    (P1_ANDROID, OLD_ANDROID, NEW_ANDROID, True),
    (P1_TOUCH, OLD_TOUCH, NEW_TOUCH, False),
    (P1_TEXT, OLD_TEXT, NEW_TEXT, False),
)

# A re-run: page 2 carries the pin, so page 1 and page 2 were written. Verify both, then
# write nothing. This check sits before page 1 is edited, so the old sentences are gone.
page2_probe = read_text(READ2)
if PIN in page2_probe:
    assert page1_before.count(PIN) == 1, page1_before.count(PIN)
    assert page2_probe.count(PIN) == 3, page2_probe.count(PIN)
    assert page2_probe.count('<p class="group-h">%s</p>' % GROUP) == 1
    assert page2_probe.count('<p class="note">') == 1
    assert page2_probe.count('<a href="#') == P2_SECTIONS_AFTER, page2_probe.count('<a href="#')
    P2_PROBE = page2.read_sections(page2_probe)
    assert len(P2_PROBE) == P2_SECTIONS_AFTER, len(P2_PROBE)
    assert list(P2_PROBE) == EXISTING + list(SIDS), list(P2_PROBE)
    assert len(set(P2_PROBE)) == P2_SECTIONS_AFTER
    assert not set(P2_PROBE) & set(P1), 'an id is on both pages'
    for sid in EXISTING:
        assert P2_PROBE[sid].count(PIN) == 0, sid
    for sid in SIDS:
        sec = P2_PROBE[sid]
        assert sec.count(PIN) == 1, sid
        assert re.findall(r'sbb-label">([^<]*)</span>', sec) == ['Beta'], sid
        assert page2_probe.count('<a href="#%s">' % sid) == 1, sid
    for sid, old, new, pin in P1_EDITS:
        cap = re.search(r'<p>(.*?)</p>', P1[sid], re.S).group(1)
        assert cap.count(new) == 1, sid
        assert cap.count(old) == 0, sid
        if pin:
            assert cap.count(PIN) == 1 and cap.endswith(PIN_211 + PIN_235), sid
        else:
            assert cap.count(PIN) == 0, sid
    assert imbalance(page1_before) == (0, 0), imbalance(page1_before)
    assert imbalance(page2_probe) == (0, 0), imbalance(page2_probe)
    assert os.path.getsize(READ1) == len(page1_bytes), 'page 1 size changed on a re-run'
    assert os.path.getsize(READ2) == len(page2_probe.encode('utf-8')), (
        'page 2 size changed on a re-run')
    with open(READ1, 'rb') as f:
        assert f.read() == page1_bytes, 'page 1 bytes changed on a re-run'
    with open(READ2, 'rb') as f:
        assert f.read() == page2_probe.encode('utf-8'), 'page 2 bytes changed on a re-run'
    p2b = page2_probe.encode('utf-8')
    print('already applied')
    print('page 1 sections: %d (unchanged)' % len(page1_ids))
    print('page 1 bytes: %d (unchanged); pin count: %d' % (len(page1_bytes), page1_before.count(PIN)))
    print('page 1 sha256 before/after: %s / %s'
          % (sha256(page1_bytes), sha256(open(READ1, 'rb').read())))
    print('page 2 sections: %d (unchanged)' % len(P2_PROBE))
    print('page 2 group: %s (count %d)' % (GROUP, page2_probe.count('<p class="group-h">%s</p>' % GROUP)))
    print('page 2 toc links: %d' % page2_probe.count('<a href="#'))
    print('page 2 pin count: %d' % page2_probe.count(PIN))
    print('page 2 bytes: %d (unchanged)' % len(p2b))
    print('page 2 sha256 before/after: %s / %s' % (sha256(p2b), sha256(open(READ2, 'rb').read())))
    print('android device named in the stage: Pixel 8')
    print('second run: both files byte-identical (nothing written)')
    sys.exit(0)


def h2_and_caption(sec, sid):
    h2_start = sec.index('<h2>')
    h2_end = sec.index('</h2>', h2_start) + len('</h2>')
    assert sec.count('<h2>', 0, h2_end) == 1, (sid, 'h2 count')
    assert sec[h2_end:h2_end + 3] == '<p>', (sid, 'caption is not the first paragraph')
    p_start = h2_end + len('<p>')
    p_end = sec.index('</p>', p_start)
    cap = sec[p_start:p_end]
    assert cap, (sid, 'empty caption')
    assert '<' not in cap and '>' not in cap, (sid, 'caption has markup')
    return h2_start, h2_end, p_start, p_end, cap


def edit_p1_caption(sec, sid, old, new, pin=False):
    h2_start, h2_end, p_start, p_end, cap = h2_and_caption(sec, sid)
    assert cap.count(old) == 1, (sid, 'old sentence count', cap.count(old))
    assert cap.count(new) == 0, (sid, 'new sentence already present')
    cap_new = sub1(cap, old, new, sid + ' sentence')
    if pin:
        assert cap_new.count(PIN) == 0, (sid, 'pin already present')
        assert cap_new.count(PIN_211) == 1, (sid, 'pass 211 pin count', cap_new.count(PIN_211))
        assert cap_new.endswith(PIN_211), (sid, 'pass 211 pin is not the caption ending')
        cap_new = sub1(cap_new, PIN_211, PIN_211 + PIN_235, sid + ' pin')
        assert cap_new.endswith(PIN_211 + PIN_235), (sid, 'new pin is not the caption ending')
    else:
        assert cap_new.count(PIN) == 0, (sid, 'pin added to a caption that must not have it')
    out = sec[:p_start] + cap_new + sec[p_end:]
    assert out[:p_start] == sec[:p_start], (sid, 'markup before the caption changed')
    assert out[p_start + len(cap_new):] == sec[p_end:], (sid, 'markup after the caption changed')
    assert out.count(PIN) == (1 if pin else 0), (sid, 'pin count in section')
    return out, cap, cap_new


def reverse_p1_caption(sec, sid, old, new, pin=False):
    h2_start, h2_end, p_start, p_end, cap = h2_and_caption(sec, sid)
    cap_old = sub1(cap, new, old, sid + ' reverse sentence')
    if pin:
        cap_old = sub1(cap_old, PIN_211 + PIN_235, PIN_211, sid + ' reverse pin')
    return sec[:p_start] + cap_old + sec[p_end:]


p1_old_sections = {}
p1_new_sections = {}
for sid, old, new, pin in P1_EDITS:
    old_sec = P1[sid]
    new_sec, cap_old, cap_new = edit_p1_caption(old_sec, sid, old, new, pin)
    assert reverse_p1_caption(new_sec, sid, old, new, pin) == old_sec, (
        sid, 'section changed beyond the caption replacements')
    assert cap_new == h2_and_caption(new_sec, sid)[4]
    p1_old_sections[sid] = old_sec
    p1_new_sections[sid] = new_sec

page1_after = page1_before
for sid, _, _, _ in P1_EDITS:
    page1_after = sub1(page1_after, p1_old_sections[sid], p1_new_sections[sid],
                       'page 1 ' + sid)
assert page1_after != page1_before
assert section_ids(page1_after) == page1_ids, 'page 1 section ids or order changed'
assert page1_after.count('<section id=') == P1_SECTIONS
assert page1_after.count('</section>') == P1_SECTIONS
assert page1_after.count(PIN) == 1, page1_after.count(PIN)
assert page1_after.count(OLD_ANDROID) == 0 and page1_after.count(NEW_ANDROID) == 1
assert page1_after.count(OLD_TOUCH) == 0 and page1_after.count(NEW_TOUCH) == 1
assert page1_after.count(OLD_TEXT) == 0 and page1_after.count(NEW_TEXT) == 1
assert page1_after.count(PIN_211) == page1_before.count(PIN_211), 'pass 211 pins changed'

# Reversing every replacement restores page 1 byte for byte: nothing outside the three
# captions moved.
reverted = page1_after
for sid, old, new, pin in P1_EDITS:
    assert reverted.count(p1_new_sections[sid]) == 1, sid
    reverted = reverted.replace(p1_new_sections[sid], p1_old_sections[sid], 1)
assert reverted == page1_before, 'page 1 changed outside the three captions'
P1_AFTER = page2.read_sections(page1_after)
for sid in (P1_ANDROID, P1_TOUCH, P1_TEXT):
    assert P1_AFTER[sid] == p1_new_sections[sid], sid
assert imbalance(page1_before) == (0, 0), imbalance(page1_before)
assert imbalance(page1_after) == (0, 0), imbalance(page1_after)

page1_after_bytes = page1_after.encode('utf-8')
page1_after_len = len(page1_after_bytes)
page1_delta = page1_after_len - len(page1_bytes)
assert page1_delta == P1_DELTA, (page1_delta, P1_DELTA)
assert 0 < page1_delta <= PAGE1_GROWTH_LIMIT, page1_delta
assert page1_after_len < PAGE1_HARD_LIMIT, (page1_after_len, PAGE1_HARD_LIMIT)
page1_after_sha = sha256(page1_after_bytes)


# ------------------------------------------------------------------------------------------------ page 2 stages
def source_stage(sections, sid):
    sec = sections[sid]
    stage = sec[sec.index('<div class="stage">'):sec.rindex('</section>')]
    assert stage.startswith('<div class="stage">') and stage.endswith('</div>'), sid
    assert stage.count('<div class="stage">') == 1, sid
    assert stage.count(' id="') == 0, sid
    assert stage.count('<section') == 0, sid
    return stage


def build_new_sections(page1_text):
    S = page2.read_sections(page1_text)
    for sid in (P1_ANDROID, P1_TOUCH, P1_TEXT):
        assert sid in S, sid
    android_stage = source_stage(S, P1_ANDROID)
    touch_stage = source_stage(S, P1_TOUCH)
    text_stage = source_stage(S, P1_TEXT)

    # The device the source Android stage names.
    m = re.search(r'<b style="color:var\(--t1\)">([^<]+)</b>', android_stage)
    assert m, 'the Android stage names no device'
    device = m.group(1)
    assert android_stage.count('>%s<span class="pb-x"' % device) == 1, device
    assert android_stage.count('<b style="color:var(--t1)">%s</b>' % device) == 1, device

    # The exact press ring from device-input-touch.
    ring_start = ('<span aria-hidden="true" style="position:absolute;left:124px;'
                  'top:248px;')
    assert touch_stage.count(ring_start) == 1, touch_stage.count(ring_start)
    r_at = touch_stage.index(ring_start)
    r_end = touch_stage.index('</span>', touch_stage.index('</i>', r_at)) + len('</span>')
    ring = touch_stage[r_at:r_end]
    assert ring.startswith(ring_start), ring
    assert ring.count('<span') == 1 and ring.count('</span>') == 1, ring
    assert ring.count('<i') == 1 and ring.count('</i>') == 1, ring
    assert 'width:26px;height:26px' in ring and 'margin:-13px 0 0 -13px' in ring, ring
    assert 'left:124px;top:248px' in ring, ring

    # The exact Type text pressed row and textbox + Send row from device-input-text.
    type_row = (
        '<div style="display:flex;justify-content:flex-end">'
        '<span class="ghost sm" role="button" aria-pressed="true" '
        'style="background:var(--sel);color:var(--t1)">Type text</span></div>'
    )
    text_row = (
        '<div style="display:flex;align-items:center;gap:6px">'
        '<span role="textbox" aria-label="Text to type" style="flex:1;min-width:0;'
        'padding:6px 8px;border:1px solid var(--line2);border-radius:6px;'
        'background:var(--main);color:var(--t1);font-size:12px">user@example.com</span>'
        '<span class="btn sm" role="button">Send</span></div>'
    )
    assert text_stage.count(type_row) == 1, text_stage.count(type_row)
    assert text_stage.count(text_row) == 1, text_stage.count(text_row)
    text_row_refused = sub1(text_row, '>user@example.com</span>', '>hello! #1</span>',
                            'refused textbox')
    assert text_row_refused.count('hello! #1') == 1
    assert text_row_refused.count('>Send</span>') == 1
    assert 'disabled' not in text_row_refused and 'aria-disabled' not in text_row_refused

    # The Android live screen: page 1's Pixel 8 screen sketch, relabelled from a
    # screenshot to the live screen. It is the only Android phone-region markup on page 1.
    screenshot_stage = source_stage(S, 'device-panel-screenshot')
    screen = (
        '<div class="pb-phone and" style="width:176px;height:276px;border-radius:20px;'
        'flex:none" role="img" aria-label="Screenshot of %s">'
        '<div class="pb-app"><div class="pb-sb"><span>9:41</span>'
        '<span class="pb-punch"></span></div><div class="pb-ttl">Sign in</div>'
        '<span class="pb-f">Email</span><span class="pb-f">Password</span>'
        '<span class="pb-b">Sign in</span><span class="pb-lnk">Forgot your password?</span>'
        '</div><span class="pb-home"></span></div>' % device
    )
    assert screenshot_stage.count(screen) == 1, screenshot_stage.count(screen)
    live_screen = sub1(screen, 'Screenshot of %s' % device, 'Live screen of %s' % device,
                       'live screen label')
    assert live_screen.count('Live screen of %s' % device) == 1

    # The source stage's empty screen box becomes the live screen; the ring is a child of
    # the relative box, exactly as in device-input-touch.
    screen_note = (
        '<div style="display:flex;align-items:center;justify-content:center;'
        'min-height:80px;padding:8px;border:1px solid var(--line);border-radius:8px">'
        '<p style="margin:0;color:var(--t2);font-size:12px;overflow-wrap:anywhere;'
        'line-height:1.4">No screenshot yet. The live screen is Planned.</p></div>'
    )
    assert android_stage.count(screen_note) == 1, android_stage.count(screen_note)
    screen_box = (
        '<div style="position:relative;display:flex;align-items:center;'
        'justify-content:center;min-height:80px;padding:8px;box-sizing:border-box;'
        'border:1px solid var(--line);border-radius:8px;overflow:hidden">'
    )
    toolbar = ('<div role="toolbar" aria-label="Device controls" '
               'style="display:flex;flex-wrap:wrap;align-items:center;gap:4px">')
    assert android_stage.count(toolbar) == 1, android_stage.count(toolbar)
    pills_old = (
        '<div style="display:flex;flex-wrap:wrap;gap:6px">'
        '<span class="st planned" style="height:20px">Live screen · Planned</span>'
        '<span class="st planned" style="height:20px">Record · Planned</span>'
        '<span class="st planned" style="height:20px">Type text · Planned</span>'
        '<span class="st planned" style="height:20px">Device tools · Planned</span></div>'
    )
    pills_new = (
        '<div style="display:flex;flex-wrap:wrap;gap:6px">'
        '<span class="st planned" style="height:20px">Record · Planned</span>'
        '<span class="st planned" style="height:20px">Device tools · Planned</span></div>'
    )
    assert android_stage.count(pills_old) == 1, android_stage.count(pills_old)

    def live_stage(with_ring):
        out = sub1(android_stage, screen_note,
                   screen_box + live_screen + (ring if with_ring else '') + '</div>',
                   'live screen')
        assert out.count('No screenshot yet. The live screen is Planned.') == 0
        assert out.count('Live screen of %s' % device) == 1
        out = sub1(out, pills_old, pills_new, 'built planned pills')
        assert out.count('Live screen · Planned') == 0
        assert out.count('Type text · Planned') == 0
        assert out.count('Record · Planned') == 1
        assert out.count('Device tools · Planned') == 1
        return out

    stage_touch = live_stage(True)
    stage_type = live_stage(False)
    stage_refused = live_stage(False)
    stage_type = sub1(stage_type, toolbar, type_row + text_row + toolbar, 'typing rows')
    stage_refused = sub1(stage_refused, toolbar,
                         type_row + text_row_refused + (
                             '<div style="color:var(--red);font-size:12px">Couldn’t type on '
                             '%s. Only letters, digits, space and . , _ - @ : / + = can be '
                             'typed on a device.</div>' % device) + toolbar,
                         'refused typing rows')
    assert stage_touch.count(ring) == 1 and stage_touch.count(type_row) == 0
    assert stage_touch.index(ring) < stage_touch.index(toolbar)
    for stage in (stage_type, stage_refused):
        assert stage.count(ring) == 0
        assert stage.count(type_row) == 1
        assert stage.count(toolbar) == 1
        assert stage.count('aria-label="Back"') == 2  # window bar and device toolbar
        assert stage.index(live_screen) < stage.index(type_row) < stage.index(toolbar)
        assert 'aria-label="Home"' in stage and 'aria-label="Recents"' in stage
        assert 'aria-label="Rotate"' in stage and 'aria-label="Screenshot"' in stage
        assert 'aria-label="Power off"' in stage
    assert stage_type.count(text_row) == 1
    assert stage_type.index(type_row) < stage_type.index(text_row) < stage_type.index(toolbar)
    assert stage_type.count('hello! #1') == 0
    assert stage_refused.count('hello! #1') == 1
    assert stage_refused.count('user@example.com') == 0
    red = ('<div style="color:var(--red);font-size:12px">Couldn’t type on %s. Only letters, '
           'digits, space and . , _ - @ : / + = can be typed on a device.</div>' % device)
    assert stage_refused.count(red) == 1, stage_refused.count(red)
    assert stage_refused.index(text_row_refused) < stage_refused.index(red) < stage_refused.index(toolbar)
    assert stage_type.count('color:var(--red)') == 0

    caps = (
        'Beta. Built for a booted Android device (pull request #2009; '
        'web/src/features/devices/liveInput.ts and liveInput.test.ts, the service’s tap and '
        'swipe actions in docs/devices.md). A press shorter than 2% of the screen is a tap, '
        'a longer one a swipe, and the wheel scrolls; each is sent as fractions of the screen '
        'at the device’s orientation, and a scroll is a swipe whose finger moves 30% of the '
        'screen per notch. A ring marks the press for a moment (drawn here at rest). The '
        'service allows one writer per device, so the web waits for the frame in flight and '
        'quietly retries a busy answer a few times before it shows a failure. Nothing is sent '
        'for iOS: there the app says “This device can’t take touch, swipe or scroll yet.” '
        '(device-input-touch). Beta means the web and the service are built and tested '
        'against fakes; no real adb or emulator has run. Sample data.',
        'Beta. Built for a booted Android device (pull request #2009; liveInput.ts typeDevice, '
        'the service’s type_text action). Type text opens a field under the live screen; Send '
        'types what is in it into the focused field on the device, and a new line is Return. '
        'The device’s own keyboard shows when a field is focused. Only letters, digits, space '
        'and . , _ - @ : / + = can be typed, and the text is sent in runs of at most 200 '
        'characters, in order. The box is cleared after a successful send. On an iPhone the '
        'app says “This device can’t take typed text yet.” (device-input-text). Beta means '
        'built and tested against fakes; no real adb or emulator has run. Sample data.',
        'Beta. Nothing is sent: the web checks the characters before it calls the service and '
        'shows the sentence in red under the field, keeping what was typed so it can be '
        'edited. If the service itself refuses or fails, the line reads “Couldn’t type on '
        '%s.” followed by the service’s own sentence, capped. A failure of a tap, swipe or '
        'scroll reads “Couldn’t use the screen.” in the same place, followed by the service’s '
        'sentence. Built and tested against fakes; no real adb has run. Sample data.' % device,
    )
    stages = (stage_touch, stage_type, stage_refused)
    out = []
    for sid, title, cap, stage in zip(SIDS, TITLES, caps, stages):
        assert cap.startswith('Beta. ') and cap.endswith('Sample data.'), sid
        assert cap.count('Sample data.') == 1, sid
        assert cap.count(PIN) == 0, sid
        assert '<' not in cap and '>' not in cap and '—' not in cap, sid
        cap = cap + ' ' + PIN + '.'
        assert cap.count(PIN) == 1 and cap.endswith(PIN + '.'), sid
        sec = ('<section id="%s"><h2>%s<span class="sbb-label">Beta</span></h2>'
               '<p>%s</p>%s</section>' % (sid, title, cap, stage))
        assert sec.startswith('<section id="%s"><h2>%s<span class="sbb-label">Beta</span>'
                              '</h2>' % (sid, title)), sid
        assert sec.count(' id="') == 1 and sec.count('<section') == 1, sid
        assert sec.endswith('</section>'), sid
        assert re.findall(r'sbb-label">([^<]*)</span>', sec) == ['Beta'], sid
        assert sec.count(PIN) == 1, sid
        assert sec[sec.index('<p>') + 3:sec.index('</p>')] == cap, sid
        assert imbalance(sec) == (0, 0), (sid, imbalance(sec))
        out.append(sec)
    return device, out


DEVICE, NEW_SECTIONS = build_new_sections(page1_after)
assert DEVICE, 'device name'
assert len(NEW_SECTIONS) == 3
NEW_BY_ID = dict(zip(SIDS, NEW_SECTIONS))
assert len(NEW_BY_ID) == 3
for sid in SIDS:
    assert NEW_BY_ID[sid].count(' id="') == 1, sid
    assert sid not in P1, sid


# ------------------------------------------------------------------------------------------------ page 2
page2_before = read_text(READ2)
page2_bytes = page2_before.encode('utf-8')
with open(READ2, 'rb') as f:
    assert f.read() == page2_bytes, 'page 2 did not read back byte for byte'
page2_sha_before = sha256(page2_bytes)
assert page2_before.startswith(page2.SKELETON_HEAD), 'page 2 does not start with the skeleton'
assert page2_before.endswith(page2.SKELETON_TAIL), 'page 2 does not end with the skeleton'
assert not page2_before.endswith('\n')
assert page2_before.count('<!doctype html>') == 1
assert page2_before.count('</body></html>') == 1
assert imbalance(page2_before) == (0, 0), imbalance(page2_before)
P2_BEFORE = page2.read_sections(page2_before)
assert len(P2_BEFORE) == P2_SECTIONS_BEFORE, len(P2_BEFORE)
assert list(P2_BEFORE) == EXISTING, list(P2_BEFORE)
assert len(set(P2_BEFORE)) == P2_SECTIONS_BEFORE
nav_before = re.search(r'<nav class="toc".*?</nav>', page2_before, re.S).group(0)
GROUP_H = '<p class="group-h">%s</p>' % GROUP
GROUP_ADD = GROUP_H + '\n  '
LINKS = tuple('<a href="#%s">%s</a>' % (sid, title) for sid, title in zip(SIDS, TITLES))
assert all(link.count('<a href="#') == 1 for link in LINKS)
EXPECTED_P2_DELTA = (sum(len(sec.encode('utf-8')) for sec in NEW_SECTIONS)
                     + len(GROUP_ADD.encode('utf-8'))
                     + sum(len(link.encode('utf-8')) for link in LINKS))


def report(page1_now, page2_now, applied_note):
    p1_len = len(page1_now.encode('utf-8'))
    p2_len = len(page2_now.encode('utf-8'))
    print('page 1 sections: %d (unchanged)' % P1_SECTIONS)
    print('page 1 bytes: %d -> %d (delta %+d; limit +%d)'
          % (len(page1_bytes), p1_len, p1_len - len(page1_bytes), PAGE1_GROWTH_LIMIT))
    print('page 1 pin count: %d -> %d' % (page1_before.count(PIN), page1_now.count(PIN)))
    print('page 1 sha256 before: %s' % page1_sha)
    print('page 1 sha256 after:  %s' % sha256(page1_now))
    print('page 2 sections: %d -> %d' % (P2_SECTIONS_BEFORE, len(page2.read_sections(page2_now))))
    print('page 2 frames added: %s' % ', '.join(SIDS))
    print('page 2 titles: %s' % ' | '.join(TITLES))
    print('page 2 group: %s (count %d)' % (GROUP, page2_now.count(GROUP_H)))
    print('page 2 toc links added: %d' % sum(page2_now.count(link) for link in LINKS))
    print('page 2 pin count: %d -> %d' % (page2_before.count(PIN), page2_now.count(PIN)))
    print('page 2 sha256 before: %s' % page2_sha_before)
    print('page 2 sha256 after:  %s' % sha256(page2_now))
    print('page 2 bytes: %d -> %d (delta %+d)'
          % (len(page2_bytes), p2_len, p2_len - len(page2_bytes)))
    print('android device named in the stage: %s' % DEVICE)
    if applied_note:
        print(applied_note)


assert page2_before.count(PIN) == 0, page2_before.count(PIN)
assert page1_before.count(PIN) == 0, page1_before.count(PIN)
assert page2_before.count(GROUP_H) == 0, page2_before.count(GROUP_H)
assert page2_before.count('<p class="note">') == 1
assert nav_before.count('<a href="#') == P2_SECTIONS_BEFORE, nav_before.count('<a href="#')
for link in LINKS:
    assert nav_before.count(link) == 0, link
for sid in SIDS:
    assert sid not in P2_BEFORE, sid

page2_after = page2.add_group(GROUP, page2_before)
for sec, title in zip(NEW_SECTIONS, TITLES):
    page2_after = page2.insert_section(page2_after, sec, None, title)
assert page2_after != page2_before
assert page2_after.startswith(page2.SKELETON_HEAD)
assert page2_after.endswith(page2.SKELETON_TAIL)
assert not page2_after.endswith('\n')
assert page2_after.count('<!doctype html>') == 1
assert page2_after.count('</body></html>') == 1
assert page2_after.count(GROUP_H) == 1, page2_after.count(GROUP_H)
assert page2_after.count(PIN) == 3, page2_after.count(PIN)
assert page2_after.count('<p class="note">') == 1
assert imbalance(page2_after) == (0, 0), imbalance(page2_after)
P2_AFTER = page2.read_sections(page2_after)
assert len(P2_AFTER) == P2_SECTIONS_AFTER, len(P2_AFTER)
assert list(P2_AFTER) == EXISTING + list(SIDS), list(P2_AFTER)
assert len(set(P2_AFTER)) == P2_SECTIONS_AFTER
assert not set(P2_AFTER) & set(P1), 'an id is on both pages'
for sid in EXISTING:
    assert P2_AFTER[sid] == P2_BEFORE[sid], sid
for sid in SIDS:
    assert P2_AFTER[sid] == NEW_BY_ID[sid], sid
    assert page2_after.count('<a href="#%s">' % sid) == 1, sid
    assert P2_AFTER[sid].count(PIN) == 1, sid
    assert re.findall(r'sbb-label">([^<]*)</span>', P2_AFTER[sid]) == ['Beta'], sid
nav_after = re.search(r'<nav class="toc".*?</nav>', page2_after, re.S).group(0)
assert nav_before[:-len('</nav>')] + ''.join(LINKS) + '</nav>' == nav_after, 'nav changed'
last_existing = P2_BEFORE[EXISTING[-1]]
assert page2_after.index(last_existing) < page2_after.index(GROUP_H)
assert page2_after.index(GROUP_H) < page2_after.index(NEW_BY_ID[SIDS[0]])
assert page2_after.index(NEW_BY_ID[SIDS[0]]) < page2_after.index(NEW_BY_ID[SIDS[1]])
assert page2_after.index(NEW_BY_ID[SIDS[1]]) < page2_after.index(NEW_BY_ID[SIDS[2]])
assert page2_after.index(NEW_BY_ID[SIDS[2]]) < page2_after.index('<p class="note">')

# Stripping the three sections, the one group heading and the three links gives the input
# byte for byte: no existing page-2 section changed.
stripped = page2_after
for sec in NEW_SECTIONS:
    assert stripped.count(sec) == 1
    stripped = stripped.replace(sec, '', 1)
stripped = stripped.replace(GROUP_ADD, '', 1)
for link in LINKS:
    stripped = stripped.replace(link, '', 1)
assert stripped == page2_before, 'page 2 changed beyond the new group, sections and links'
head = page2_before[:page2_before.index('<nav class="toc"')]
foot = page2_before[page2_before.index('<p class="note">'):]
assert page2_after.startswith(head), 'page 2 head changed'
assert page2_after.endswith(foot), 'page 2 footer changed'
assert page2_after.count('<title>Orbyn Engineer Designs 2</title>') == 1

# Page 1 is only three captions; its stages are untouched.
assert 'No screenshot yet. The live screen is Planned.' not in ''.join(NEW_SECTIONS)
assert 'Live screen · Planned' not in ''.join(NEW_SECTIONS)
assert 'Type text · Planned' not in ''.join(NEW_SECTIONS)
assert ''.join(NEW_SECTIONS).count('aria-label="Back"') == 6  # 2 per frame
assert ''.join(NEW_SECTIONS).count('aria-label="Home"') == 3
assert ''.join(NEW_SECTIONS).count('aria-label="Recents"') == 3

page2_after_bytes = page2_after.encode('utf-8')
page2_after_len = len(page2_after_bytes)
page2_delta = page2_after_len - len(page2_bytes)
assert page2_delta == EXPECTED_P2_DELTA, (page2_delta, EXPECTED_P2_DELTA)
assert 0 < page2_delta < PAGE2_GROWTH_LIMIT, page2_delta
assert page2_after_len < 1_000_000, page2_after_len
page2_after_sha = sha256(page2_after_bytes)

# ------------------------------------------------------------------------------------------------ write
if DRY:
    print('dry run: nothing written')
elif OUT1 or OUT2:
    if WRITE1:
        write_text(WRITE1, page1_after)
    if WRITE2:
        write_text(WRITE2, page2_after)
    print('dry run copies written: %s' % ', '.join(p for p in (WRITE1, WRITE2) if p))
else:
    write_text(PAGE1, page1_after)
    write_text(PAGE2, page2_after)
    print('page 1 updated: %s' % PAGE1)
    print('page 2 updated: %s' % PAGE2)

if WRITE1:
    with open(WRITE1, 'rb') as f:
        assert f.read() == page1_after_bytes, 'page 1 did not write back byte for byte'
else:
    with open(READ1, 'rb') as f:
        assert f.read() == page1_bytes, 'page 1 changed without being written'
if WRITE2:
    with open(WRITE2, 'rb') as f:
        assert f.read() == page2_after_bytes, 'page 2 did not write back byte for byte'
else:
    with open(READ2, 'rb') as f:
        assert f.read() == page2_bytes, 'page 2 changed without being written'

report(page1_after, page2_after, None)
if WRITE1:
    assert sha256(open(WRITE1, 'rb').read()) == page1_after_sha
else:
    assert sha256(open(READ1, 'rb').read()) == page1_sha
if WRITE2:
    assert sha256(open(WRITE2, 'rb').read()) == page2_after_sha
else:
    assert sha256(open(READ2, 'rb').read()) == page2_sha_before
print('page 1 sha256 after: %s' % page1_after_sha)
print('page 2 sha256 after: %s' % page2_after_sha)
