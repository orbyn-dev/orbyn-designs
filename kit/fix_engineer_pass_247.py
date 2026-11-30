#!/usr/bin/env python3
"""Engineer, pass 247: the Device tools drawer follows the H26 service contract.

Only page 1 (artifacts/engineer-designs.html) changes, inside eight sections; all
of their h2 labels stay Planned and no label text is touched:

  device-tools-appearance
                      the Reduce motion switch row is removed from the drawer
                      pane: the Light/Dark group and the Increase contrast row
                      stay, with their layout unchanged. The caption phrase
                      "has two switches, Increase contrast and Reduce motion;"
                      becomes "has one switch, Increase contrast, and on Android
                      a second one, Reduce motion (iOS cannot set it, so the row
                      is hidden there, not disabled);".

  device-tools-text   the Bold text switch row is removed. The caption sentence
                      "Bold text is a switch. " becomes "There is no Bold text
                      row: neither iOS nor Android lets Orbyn set it, so it is
                      hidden, not disabled. The 12 steps are one scale on both
                      platforms; Android maps them to a fixed table of font
                      scales. ".

  device-tools-accessibility, device-tools-accessibility-no-screen
                      each caption gains, before the pin, " Show elements stays
                      Planned on both platforms when the tools service is built:
                      iOS has no command that reads the element tree, and
                      Android can only do it from a live frame.".

  device-tools-location
                      the caption gains, before the pin, " On Android, None
                      (clear) answers that clearing a place is unsupported,
                      because the emulator has no clear command.".

  device-tools-push-android
                      caption and markup are unchanged except for the pin; it
                      already says "Not available on Android".

  device-tools-platforms
                      the platform table notes change: Appearance "Light and
                      Dark, content size" -> "Light and Dark, increase contrast;
                      Reduce motion on Android only"; Text size "Dynamic Type or
                      font scale" -> "Dynamic Type or font scale, one 12-step
                      scale; no Bold text"; Location "A simulated place" -> "A
                      simulated place; clearing it is unsupported on Android";
                      Accessibility "Outline elements and read the tree" ->
                      "Outline elements and read the tree (Show elements is
                      Planned on both)".

  device-tools-permissions
                      only the pin is appended; its caption and markup are
                      otherwise unchanged.

  device-tools-unavailable
                      untouched, pin included.

Each of those eight captions ends with " Pass 247 (app origin/main 597a47bc)."
appended once. Every change is an exact string replacement inside its named
section: all bytes outside the eight sections, page 2 included, are unchanged,
and page 2's sha256 is asserted identical. All h2 labels stay Planned. Page 1 may
change by less than 1,500 bytes either way (the exact net change is asserted).
A second run prints "already applied" and writes nothing.

--out-page1 PATH / --out-page2 PATH read those copies instead of the artifacts.
Page 2 is never edited: it is read, checked and left byte-identical, so its write
path is reported rather than rewritten. --dry-run exercises every assertion and
writes nothing at all. If an exact string is missing, the caption is printed and
the script exits 1 without writing.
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

PIN = 'Pass 247 (app origin/main 597a47bc)'
APPEND_PIN = ' ' + PIN + '.'

P_APPEARANCE = 'device-tools-appearance'
P_TEXT = 'device-tools-text'
P_ACCESS = 'device-tools-accessibility'
P_ACCESS_NO_SCREEN = 'device-tools-accessibility-no-screen'
P_LOCATION = 'device-tools-location'
P_PERMISSIONS = 'device-tools-permissions'
P_PUSH_ANDROID = 'device-tools-push-android'
P_PLATFORMS = 'device-tools-platforms'
P_UNAVAILABLE = 'device-tools-unavailable'

EXPECTED_P1_SECTIONS = 1733
EXPECTED_P2_SECTIONS = 20
GROWTH_LIMIT = 1_500
PAGE1_LIMIT = 16_777_216
PAGE2_LIMIT = 1_000_000

LABEL_PLANNED = '<span class="sbb-label">Planned</span>'
LABEL_BETA = '<span class="sbb-label">Beta</span>'

# The seven sections that share the H26 caption tail and one that does not.
TAIL = (
    ' Planned (H26, #1212): the drawer is built against the Planned client and '
    'its dev-only mock. In production it reads nothing and draws one Planned note '
    '(device-tools-unavailable), so no control here works outside the preview. '
    'Every pane carries Not verified until Engineering checks it against simctl '
    'and adb. The Info button beside Close tools shows what each platform can do '
    'in place of the tools, with a Back to tools link (device-tools-platforms). '
    'The panel behind is the built one: tab row, bar, the stage’s Planned note, '
    'the toolbar and the Planned pills; Device tools · Planned is the pill that '
    'opens the drawer, drawn open here.')

APPEARANCE_PREFIX = (
    'Device tools open as a drawer over the bottom of the Devices panel. '
    'Appearance sets the simulated device to Light or Dark and has two switches, '
    'Increase contrast and Reduce motion; it changes the device, not Orbyn. Each '
    'change is one write and the controls are disabled while it runs; a failed '
    'write shows its sentence in red under the controls.')
TEXT_PREFIX = (
    'Text size changes the device’s Dynamic Type or font scale in steps, and the '
    'row names the current one (“Large · step 4 of 12”). − and + move one step '
    '(− is disabled at the first step, + at the last); Default sets a quarter of '
    'the way up (step 3 of 12) and is marked only when the device is on it. Bold '
    'text is a switch. The device is meant to re-lay out at once so wrapping and '
    'clipping can be checked.')
ACCESS_PREFIX = (
    'Accessibility shows what the device exposes to assistive tools: a Show '
    'elements switch (“Outline every element the device exposes”) and one row for '
    'each element the device lists, with its role and detail. Choosing a row marks '
    'it. The app records the switch and lists the elements; it does not draw '
    'outlines over the screen, and the stage keeps its Planned note (the outlines '
    'come with the live screen, and device-tools-accessibility-no-screen draws the '
    'switch with no screen).')
NO_SCREEN_CAPTION = (
    'Planned (H26): outlines with no live screen, built after phase 2’s live '
    'screen in a follow-up PR; the app does not draw this yet. With no screen to '
    'outline the Show elements switch keeps its label and is disabled, off and '
    'dimmed, and the line under the label gives the reason, “Outlines need a live '
    'screen.” The list under it is one muted line, “No screen is live.” The '
    'switch turns itself off when the screen goes away. The rest of the drawer, '
    'the panel and the Not verified label are as in '
    'device-tools-accessibility.')
LOCATION_PREFIX = (
    'Location sets a fixed place for the device: a Place list that starts with '
    'None, and Coordinates with a Set button. Picking a place sends it with its '
    'coordinates, and None clears them. The place is simulated; the person’s real '
    'location is not meant to be used.')
PERMISSIONS_PREFIX = (
    'Permissions lists each permission the app on the device asked for (here '
    'Camera, Notifications and Location for Acme), with Ask, Allow and Deny. Ask '
    'resets the permission so the app asks again; “asked once” says it already '
    'has. Agents change these only when Agent access allows it.')
PUSH_PREFIX = (
    'On an Android device the Push tab says “Not available on Android” and offers '
    'nothing to send: the push test is meant to go through the iOS Simulator’s '
    'own tool, and no Android route is designed. The App list and Send are '
    'disabled, the tab stays so the person sees why, and the other tabs keep '
    'working.')
PLATFORMS_PREFIX = (
    'The Info button (“What each platform can do”) swaps the drawer body for the '
    'platform table; it is not a popover. The tab icons go away, the title reads '
    'Platforms, a Back to tools link replaces Info and Close tools stays. Each '
    'row names a tool with its note and says per platform Not verified or “Not '
    'available on iOS” or “Not available on Android” (Push on Android, Hardware '
    'keys on iOS). The table is what the tabs promise, not a claim that any of it '
    'works.')

MOTION_PHRASE_OLD = 'has two switches, Increase contrast and Reduce motion;'
MOTION_PHRASE_NEW = (
    'has one switch, Increase contrast, and on Android a second one, Reduce motion '
    '(iOS cannot set it, so the row is hidden there, not disabled);')
BOLD_PHRASE_OLD = 'Bold text is a switch. '
BOLD_PHRASE_NEW = (
    'There is no Bold text row: neither iOS nor Android lets Orbyn set it, so it '
    'is hidden, not disabled. The 12 steps are one scale on both platforms; '
    'Android maps them to a fixed table of font scales. ')

SHOW_ELEMENTS = (
    ' Show elements stays Planned on both platforms when the tools service is '
    'built: iOS has no command that reads the element tree, and Android can only '
    'do it from a live frame.')
LOCATION_CLEAR = (
    ' On Android, None (clear) answers that clearing a place is unsupported, '
    'because the emulator has no clear command.')

MOTION_ROW = (
    '<div class="pb-row"><div class="pb-rl"><b>Reduce motion</b></div>'
    '<div class="pb-rr"><span class="tgl" role="switch" aria-checked="false" '
    'aria-label="Reduce motion"></span></div></div>')
BOLD_ROW = (
    '<div class="pb-row"><div class="pb-rl"><b>Bold text</b></div>'
    '<div class="pb-rr"><span class="tgl" role="switch" aria-checked="false" '
    'aria-label="Bold text"></span></div></div>')
CONTRAST_ROW = (
    '<div class="pb-row"><div class="pb-rl"><b>Increase contrast</b></div>'
    '<div class="pb-rr"><span class="tgl" role="switch" aria-checked="false" '
    'aria-label="Increase contrast"></span></div></div>')
TEXT_STEPPER = (
    '<div class="pb-row"><div class="pb-rl"><b>Text size</b><small>Large · step '
    '4 of 12</small></div><div class="pb-rr"><span role="group" aria-label="Text '
    'size" style="display:inline-flex;align-items:center;gap:1px;padding:2px;'
    'border-radius:8px;background:var(--raise);flex:none"><span role="button" '
    'aria-pressed="false" style="display:inline-flex;align-items:center;height:'
    '22px;padding:0 8px;border-radius:6px;font-size:11.5px;color:var(--t3)">−'
    '</span><span role="button" aria-pressed="false" style="display:inline-flex;'
    'align-items:center;height:22px;padding:0 8px;border-radius:6px;font-size:'
    '11.5px;color:var(--t3)">Default</span><span role="button" '
    'aria-pressed="false" style="display:inline-flex;align-items:center;height:'
    '22px;padding:0 8px;border-radius:6px;font-size:11.5px;color:var(--t3)">+'
    '</span></span></div></div>')

NOTE_APPEARANCE_OLD = '<small>Light and Dark, content size</small>'
NOTE_APPEARANCE_NEW = (
    '<small>Light and Dark, increase contrast; Reduce motion on Android only'
    '</small>')
NOTE_TEXT_OLD = '<small>Dynamic Type or font scale</small>'
NOTE_TEXT_NEW = (
    '<small>Dynamic Type or font scale, one 12-step scale; no Bold text</small>')
NOTE_LOCATION_OLD = '<small>A simulated place</small>'
NOTE_LOCATION_NEW = (
    '<small>A simulated place; clearing it is unsupported on Android</small>')
NOTE_ACCESS_OLD = '<small>Outline elements and read the tree</small>'
NOTE_ACCESS_NEW = (
    '<small>Outline elements and read the tree (Show elements is Planned on both)'
    '</small>')

CAP_APPEARANCE_OLD = APPEARANCE_PREFIX + TAIL
CAP_APPEARANCE_NEW = (APPEARANCE_PREFIX.replace(MOTION_PHRASE_OLD,
                                                MOTION_PHRASE_NEW)
                      + TAIL + APPEND_PIN)
CAP_TEXT_OLD = TEXT_PREFIX + TAIL
CAP_TEXT_NEW = (TEXT_PREFIX.replace(BOLD_PHRASE_OLD, BOLD_PHRASE_NEW)
                + TAIL + APPEND_PIN)
CAP_ACCESS_OLD = ACCESS_PREFIX + TAIL
CAP_ACCESS_NEW = CAP_ACCESS_OLD + SHOW_ELEMENTS + APPEND_PIN
CAP_ACCESS_NO_SCREEN_OLD = NO_SCREEN_CAPTION
CAP_ACCESS_NO_SCREEN_NEW = (CAP_ACCESS_NO_SCREEN_OLD + SHOW_ELEMENTS
                            + APPEND_PIN)
CAP_LOCATION_OLD = LOCATION_PREFIX + TAIL
CAP_LOCATION_NEW = CAP_LOCATION_OLD + LOCATION_CLEAR + APPEND_PIN
CAP_PUSH_ANDROID_OLD = PUSH_PREFIX + TAIL
CAP_PUSH_ANDROID_NEW = CAP_PUSH_ANDROID_OLD + APPEND_PIN
CAP_PLATFORMS_OLD = PLATFORMS_PREFIX + TAIL
CAP_PLATFORMS_NEW = CAP_PLATFORMS_OLD + APPEND_PIN
CAP_PERMISSIONS_OLD = PERMISSIONS_PREFIX + TAIL
CAP_PERMISSIONS_NEW = CAP_PERMISSIONS_OLD + APPEND_PIN

SECTIONS = (
    {
        'sid': P_APPEARANCE,
        'cap_old': CAP_APPEARANCE_OLD,
        'cap_new': CAP_APPEARANCE_NEW,
        'edits': ((MOTION_ROW, '', 'Reduce motion switch row'),),
        'anchor': CONTRAST_ROW,
        'checks': ((MOTION_ROW, 0), (CONTRAST_ROW, 1),
                   ('<div class="pb-row">', 2),
                   ('aria-label="Appearance"', 2)),
    },
    {
        'sid': P_TEXT,
        'cap_old': CAP_TEXT_OLD,
        'cap_new': CAP_TEXT_NEW,
        'edits': ((BOLD_ROW, '', 'Bold text switch row'),),
        'anchor': TEXT_STEPPER,
        'checks': ((BOLD_ROW, 0), (TEXT_STEPPER, 1),
                   ('<div class="pb-row">', 1)),
    },
    {
        'sid': P_ACCESS,
        'cap_old': CAP_ACCESS_OLD,
        'cap_new': CAP_ACCESS_NEW,
        'edits': (),
        'anchor': None,
        'checks': ((SHOW_ELEMENTS, 1),),
    },
    {
        'sid': P_ACCESS_NO_SCREEN,
        'cap_old': CAP_ACCESS_NO_SCREEN_OLD,
        'cap_new': CAP_ACCESS_NO_SCREEN_NEW,
        'edits': (),
        'anchor': None,
        'checks': ((SHOW_ELEMENTS, 1),),
    },
    {
        'sid': P_LOCATION,
        'cap_old': CAP_LOCATION_OLD,
        'cap_new': CAP_LOCATION_NEW,
        'edits': (),
        'anchor': None,
        'checks': ((LOCATION_CLEAR, 1),),
    },
    {
        'sid': P_PUSH_ANDROID,
        'cap_old': CAP_PUSH_ANDROID_OLD,
        'cap_new': CAP_PUSH_ANDROID_NEW,
        'edits': (),
        'anchor': None,
        'checks': (('Not available on Android', 2),),
    },
    {
        'sid': P_PLATFORMS,
        'cap_old': CAP_PLATFORMS_OLD,
        'cap_new': CAP_PLATFORMS_NEW,
        'edits': (
            (NOTE_APPEARANCE_OLD, NOTE_APPEARANCE_NEW, 'Appearance table note'),
            (NOTE_TEXT_OLD, NOTE_TEXT_NEW, 'Text size table note'),
            (NOTE_LOCATION_OLD, NOTE_LOCATION_NEW, 'Location table note'),
            (NOTE_ACCESS_OLD, NOTE_ACCESS_NEW, 'Accessibility table note'),
        ),
        'anchor': None,
        'checks': ((NOTE_APPEARANCE_NEW, 1), (NOTE_TEXT_NEW, 1),
                   (NOTE_LOCATION_NEW, 1), (NOTE_ACCESS_NEW, 1)),
    },
    {
        'sid': P_PERMISSIONS,
        'cap_old': CAP_PERMISSIONS_OLD,
        'cap_new': CAP_PERMISSIONS_NEW,
        'edits': (),
        'anchor': None,
        'checks': (),
    },
)
SECTION_IDS = tuple(s['sid'] for s in SECTIONS)


def blen(s):
    return len(s.encode('utf-8'))


# Sanity checks on the strings built above.
assert PIN == 'Pass 247 (app origin/main 597a47bc)'
assert PIN.count('597a47bc') == 1 and PIN.endswith(')')
assert not PIN.endswith('.')
assert APPEND_PIN == ' ' + PIN + '.'
assert APPEND_PIN.startswith(' ') and APPEND_PIN.endswith(PIN + '.')

assert TAIL.startswith(' Planned (H26, #1212): ')
assert TAIL.endswith('drawn open here.')
assert TAIL.count('device-tools-unavailable') == 1
assert TAIL.count('device-tools-platforms') == 1
assert 'Pass ' not in TAIL

assert MOTION_PHRASE_OLD == ('has two switches, Increase contrast and Reduce '
                             'motion;')
assert MOTION_PHRASE_NEW.startswith('has one switch, Increase contrast, ')
assert MOTION_PHRASE_NEW.endswith('(iOS cannot set it, so the row is hidden '
                                  'there, not disabled);')
assert MOTION_PHRASE_NEW.count('Reduce motion') == 1
assert MOTION_PHRASE_NEW.count('Android') == 1
assert MOTION_PHRASE_OLD in APPEARANCE_PREFIX
assert APPEARANCE_PREFIX.count(MOTION_PHRASE_OLD) == 1
assert BOLD_PHRASE_OLD == 'Bold text is a switch. '
assert BOLD_PHRASE_NEW.startswith('There is no Bold text row: ')
assert BOLD_PHRASE_NEW.endswith('fixed table of font scales. ')
assert BOLD_PHRASE_NEW.count('12 steps') == 1
assert BOLD_PHRASE_NEW.count('Android') == 2
assert TEXT_PREFIX.count(BOLD_PHRASE_OLD) == 1

assert SHOW_ELEMENTS.startswith(' Show elements stays Planned on both platforms ')
assert SHOW_ELEMENTS.endswith('Android can only do it from a live frame.')
assert SHOW_ELEMENTS.count('iOS has no command') == 1
assert LOCATION_CLEAR.startswith(' On Android, None (clear) ')
assert LOCATION_CLEAR.endswith('the emulator has no clear command.')
assert LOCATION_CLEAR.count('unsupported') == 1

assert MOTION_ROW.count('<b>Reduce motion</b>') == 1
assert BOLD_ROW.count('<b>Bold text</b>') == 1
assert '<b>Increase contrast</b>' in CONTRAST_ROW
assert '<b>Text size</b>' in TEXT_STEPPER

assert NOTE_APPEARANCE_OLD == '<small>Light and Dark, content size</small>'
assert NOTE_TEXT_OLD == '<small>Dynamic Type or font scale</small>'
assert NOTE_LOCATION_OLD == '<small>A simulated place</small>'
assert NOTE_ACCESS_OLD == '<small>Outline elements and read the tree</small>'
assert all(o != n for o, n, _ in SECTIONS[0]['edits'])
assert all(o != n for o, n, _ in SECTIONS[1]['edits'])
assert all(o != n for o, n, _ in SECTIONS[6]['edits'])
for _note in (NOTE_APPEARANCE_NEW, NOTE_TEXT_NEW, NOTE_LOCATION_NEW,
              NOTE_ACCESS_NEW):
    assert _note.startswith('<small>') and _note.endswith('</small>')
    assert len(_note) > len('<small></small>')

assert CAP_APPEARANCE_OLD == APPEARANCE_PREFIX + TAIL
assert CAP_TEXT_OLD == TEXT_PREFIX + TAIL
assert CAP_ACCESS_OLD == ACCESS_PREFIX + TAIL
assert CAP_ACCESS_NO_SCREEN_OLD == NO_SCREEN_CAPTION
assert CAP_LOCATION_OLD == LOCATION_PREFIX + TAIL
assert CAP_PUSH_ANDROID_OLD == PUSH_PREFIX + TAIL
assert CAP_PLATFORMS_OLD == PLATFORMS_PREFIX + TAIL
assert CAP_PERMISSIONS_OLD == PERMISSIONS_PREFIX + TAIL

ALL_CAPS = (
    (CAP_APPEARANCE_OLD, CAP_APPEARANCE_NEW),
    (CAP_TEXT_OLD, CAP_TEXT_NEW),
    (CAP_ACCESS_OLD, CAP_ACCESS_NEW),
    (CAP_ACCESS_NO_SCREEN_OLD, CAP_ACCESS_NO_SCREEN_NEW),
    (CAP_LOCATION_OLD, CAP_LOCATION_NEW),
    (CAP_PUSH_ANDROID_OLD, CAP_PUSH_ANDROID_NEW),
    (CAP_PLATFORMS_OLD, CAP_PLATFORMS_NEW),
    (CAP_PERMISSIONS_OLD, CAP_PERMISSIONS_NEW),
)
for _old, _new in ALL_CAPS:
    assert _old.count(PIN) == 0, _old[-120:]
    assert _new.count(PIN) == 1, _new[-120:]
    assert _new.endswith(APPEND_PIN), _new[-120:]
    assert _new.count(APPEND_PIN) == 1
    assert _new.count('Pass ') == 1
    assert '\n' not in _old and '\r' not in _old
    assert '\n' not in _new and '\r' not in _new
for _s in (PIN, APPEND_PIN, TAIL, SHOW_ELEMENTS, LOCATION_CLEAR, MOTION_ROW,
           BOLD_ROW, CONTRAST_ROW, TEXT_STEPPER):
    assert '\n' not in _s and '\r' not in _s
assert CAP_ACCESS_NEW.count(SHOW_ELEMENTS) == 1
assert CAP_ACCESS_NO_SCREEN_NEW.count(SHOW_ELEMENTS) == 1
assert CAP_LOCATION_NEW.count(LOCATION_CLEAR) == 1
assert CAP_ACCESS_NEW.endswith(SHOW_ELEMENTS + APPEND_PIN)
assert CAP_ACCESS_NO_SCREEN_NEW.endswith(SHOW_ELEMENTS + APPEND_PIN)
assert CAP_LOCATION_NEW.endswith(LOCATION_CLEAR + APPEND_PIN)
assert CAP_APPEARANCE_NEW.count(MOTION_PHRASE_OLD) == 0
assert CAP_APPEARANCE_NEW.count(MOTION_PHRASE_NEW) == 1
assert CAP_TEXT_NEW.count(BOLD_PHRASE_OLD) == 0
assert CAP_TEXT_NEW.count(BOLD_PHRASE_NEW) == 1
assert CAP_PUSH_ANDROID_NEW == CAP_PUSH_ANDROID_OLD + APPEND_PIN
assert CAP_PERMISSIONS_NEW == CAP_PERMISSIONS_OLD + APPEND_PIN
assert CAP_PLATFORMS_NEW == CAP_PLATFORMS_OLD + APPEND_PIN

# Exact net byte change, from the exact replacements. Row removals shrink,
# caption and table-note edits grow; the sum is the asserted net.
P1_NET = sum(blen(new) - blen(old) for old, new in ALL_CAPS)
P1_NET += blen('') - blen(MOTION_ROW)
P1_NET += blen('') - blen(BOLD_ROW)
for _spec in SECTIONS:
    for _old, _new, _what in _spec['edits']:
        if _new:
            P1_NET += blen(_new) - blen(_old)
assert P1_NET == 802, P1_NET
assert abs(P1_NET) < GROWTH_LIMIT, P1_NET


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
WRITE1 = os.path.abspath(OUT1) if OUT1 else PAGE1
WRITE2 = os.path.abspath(OUT2) if OUT2 else PAGE2


def read_text(path):
    with open(path, encoding='utf-8', newline='') as f:
        return f.read()


def write_text(path, text):
    data = text.encode('utf-8')
    with open(path, 'w', encoding='utf-8', newline='') as f:
        f.write(text)
    with open(path, 'rb') as f:
        assert f.read() == data, ('write did not round-trip', path)
    assert os.path.getsize(path) == len(data), (path, os.path.getsize(path),
                                                len(data))


def sha256(data):
    if isinstance(data, str):
        data = data.encode('utf-8')
    return hashlib.sha256(data).hexdigest()


def sub1(s, old, new, what=''):
    assert old, what
    n = s.count(old)
    assert n == 1, '%s: expected exactly 1 occurrence, found %d' % (
        what or old[:120], n)
    return s.replace(old, new, 1)


def del1(s, old, what=''):
    assert old, what
    n = s.count(old)
    assert n == 1, '%s: expected exactly 1 occurrence, found %d' % (
        what or old[:120], n)
    return s.replace(old, '', 1)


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
    assert sec[h2_end:h2_end + 3] == '<p>', (sid,
                                              'caption is not the first paragraph')
    p_end = sec.index('</p>', h2_end)
    cap = sec[h2_end + len('<p>'):p_end]
    assert cap, (sid, 'empty caption')
    assert '<' not in cap and '>' not in cap, (sid, 'caption has markup')
    return h2_end, p_end, cap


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


def outside_chunks(text, sections):
    spans = []
    for sid, sec in sections.items():
        assert text.count(sec) == 1, (sid, 'outside check section count',
                                      text.count(sec))
        start = text.index(sec)
        spans.append((start, start + len(sec)))
    spans.sort()
    out, previous = [], 0
    for start, end in spans:
        out.append(text[previous:start])
        previous = end
    out.append(text[previous:])
    return out


def toc_check(text, sid, page):
    """The TOC link for the id exists, carries no Planned marker, and stays put."""
    m = re.search(r'<nav class="toc".*?</nav>', text, re.S)
    assert m, (page, 'no TOC')
    nav = m.group(0)
    links = re.findall(r'<a href="#%s">.*?</a>' % re.escape(sid), nav, re.S)
    assert len(links) == 1, (page, sid, 'TOC link count', len(links))
    link = links[0]
    print('%s TOC link for %s: %s' % (page, sid, link))
    print('%s TOC Planned marker for %s: %s'
          % (page, sid, 'yes' if 'Planned' in link else 'no'))
    assert 'Planned' not in link, (page, sid, 'TOC link carries Planned', link)
    assert text.count('href="#%s"' % sid) == 1, (page, sid, 'href count')
    assert text.count('id="%s"' % sid) == 1, (page, sid, 'id count')
    return link


def missing(page, sid, cap, what, wanted, found):
    print('%s: missing exact string in section %s: %s' % (page, sid, what))
    print('wanted: %s' % wanted)
    print('found: %d' % found)
    print('caption: %s' % cap)
    sys.exit(1)


def measure(text, spec):
    sid = spec['sid']
    sec = read_section(text, sid)
    out = {
        'sections': len(section_ids(text)),
        'label_planned': sec.count(LABEL_PLANNED),
        'label_beta': sec.count(LABEL_BETA),
        'cap_old': sec.count('<p>%s</p>' % spec['cap_old']),
        'cap_new': sec.count('<p>%s</p>' % spec['cap_new']),
        'pin': sec.count(PIN),
    }
    for i, (old, new, _what) in enumerate(spec['edits']):
        out['old%d' % i] = sec.count(old)
        out['new%d' % i] = sec.count(new) if new else 0
    return out


def expected_counts(spec, applied):
    out = {
        'sections': EXPECTED_P1_SECTIONS,
        'label_planned': 1,
        'label_beta': 0,
        'cap_old': 0 if applied else 1,
        'cap_new': 1 if applied else 0,
        'pin': 1 if applied else 0,
    }
    for i, (old, new, _what) in enumerate(spec['edits']):
        out['old%d' % i] = 0 if applied else 1
        out['new%d' % i] = (1 if new else 0) if applied else 0
    return out


def verify(spec, sec):
    sid = spec['sid']
    assert sec.startswith('<section id="%s">' % sid), sid
    assert sec.endswith('</section>'), sid
    assert h2_label(sec, sid) == 'Planned', sid
    assert sec.count(LABEL_PLANNED) == 1, (sid, 'Planned label',
                                           sec.count(LABEL_PLANNED))
    assert sec.count(LABEL_BETA) == 0, (sid, 'Beta label', sec.count(LABEL_BETA))

    _, _, cap = caption_of(sec, sid)
    assert cap == spec['cap_new'], (sid, 'caption is not the new caption')
    assert cap.count(PIN) == 1, (sid, 'pin', cap.count(PIN))
    assert cap.endswith(PIN + '.'), (sid, 'caption ending')
    assert sec.count(PIN) == 1, (sid, 'section pin', sec.count(PIN))

    for old, new, what in spec['edits']:
        assert sec.count(old) == 0, (sid, 'old string remains', what,
                                     sec.count(old))
        if new:
            assert sec.count(new) == 1, (sid, 'new string count', what,
                                         sec.count(new))
    for needle, count in spec['checks']:
        assert sec.count(needle) == count, (sid, 'check count', needle,
                                            sec.count(needle), count)
    assert imbalance(sec) == (0, 0), (sid, 'section is unbalanced',
                                      imbalance(sec))
    assert sec.count('Pass ') == 1, (sid, 'pass pins', sec.count('Pass '))


def preflight(spec, sec):
    """Print the caption and stop before any write if an exact string is missing."""
    sid = spec['sid']
    assert sec.startswith('<section id="%s">' % sid), sid
    assert sec.endswith('</section>'), sid
    _, _, cap = caption_of(sec, sid)

    n = sec.count(LABEL_PLANNED)
    if n != 1 or h2_label(sec, sid) != 'Planned':
        missing('page 1', sid, cap, 'Planned h2 label (kept)', LABEL_PLANNED, n)
    n = sec.count(LABEL_BETA)
    if n != 0:
        missing('page 1', sid, cap, 'Beta h2 label (must be absent)', '0', n)
    if cap != spec['cap_old']:
        missing('page 1', sid, cap, 'whole old caption', spec['cap_old'],
                sec.count('<p>%s</p>' % spec['cap_old']))
    for old, new, what in spec['edits']:
        n = sec.count(old)
        if n != 1:
            missing('page 1', sid, cap, what, old, n)
        if new:
            n = sec.count(new)
            if n != 0:
                missing('page 1', sid, cap, what + ' before the edit', '0', n)
    if PIN in sec or spec['cap_new'] in sec:
        print('page 1: section %s already carries the pin or new caption' % sid)
        print('caption: %s' % cap)
        sys.exit(1)
    assert imbalance(sec) == (0, 0), (sid, 'section is unbalanced',
                                      imbalance(sec))
    return cap


def edit(spec, sec):
    sid = spec['sid']
    cap = preflight(spec, sec)
    out = sec
    for old, new, what in spec['edits']:
        out = sub1(out, old, new, 'page 1 ' + sid + ' ' + what) if new \
            else del1(out, old, 'page 1 ' + sid + ' ' + what)
    _, _, cap_now = caption_of(out, sid)
    assert cap_now == cap, (sid, 'caption moved during the markup edit')
    out = set_caption(out, sid, cap, spec['cap_new'])
    verify(spec, out)

    # Reversing the exact replacements restores the section byte for byte. A
    # deleted row goes back directly after its unchanged neighbour.
    rev = sub1(out, '<p>%s</p>' % spec['cap_new'], '<p>%s</p>' % cap,
               'reverse page 1 %s caption' % sid)
    for old, new, what in reversed(spec['edits']):
        if new:
            rev = sub1(rev, new, old, 'reverse page 1 %s %s' % (sid, what))
        else:
            anchor = spec['anchor']
            assert anchor, (sid, 'no reverse anchor for', what)
            rev = sub1(rev, anchor, anchor + old,
                       'reverse page 1 %s %s' % (sid, what))
    assert rev == sec, (sid, 'section changed beyond the exact replacements')
    return out, cap


def report_sections(counts_before, counts_after, already):
    for spec in SECTIONS:
        sid = spec['sid']
        b = counts_before[sid]
        a = counts_after[sid]
        tail = ' (unchanged)' if already else ''
        print('page 1 section %s%s' % (sid, tail))
        print('page 1 %s h2 label: Planned %d -> %d, Beta %d -> %d'
              % (sid, b['label_planned'], a['label_planned'],
                 b['label_beta'], a['label_beta']))
        print('page 1 %s whole caption: old %d -> %d, new %d -> %d'
              % (sid, b['cap_old'], a['cap_old'], b['cap_new'], a['cap_new']))
        print('page 1 %s pin: %d -> %d'
              % (sid, b['pin'], a['pin']))
        for i, (old, new, what) in enumerate(spec['edits']):
            print('page 1 %s %s: old %d -> %d, new %d -> %d'
                  % (sid, what, b['old%d' % i], a['old%d' % i],
                     b['new%d' % i], a['new%d' % i]))


def report(already, before_len, after_len, before_sha, after_sha,
           counts_before, counts_after, planned_before, planned_after,
           beta_before, beta_after, page2_len, page2_sha):
    print('page 1 sections: %d' % EXPECTED_P1_SECTIONS)
    print('page 1 h2 labels: Planned %d -> %d, Beta %d -> %d (all kept)'
          % (planned_before, planned_after, beta_before, beta_after))
    report_sections(counts_before, counts_after, already)
    pins_before = sum(c['pin'] for c in counts_before.values())
    pins_after = sum(c['pin'] for c in counts_after.values())
    print('page 1 pin count: %d -> %d' % (pins_before, pins_after))
    print('page 1 bytes before: %d' % before_len)
    print('page 1 bytes after: %d%s'
          % (after_len, ' (unchanged)' if already else ''))
    print('page 1 bytes delta: %+d%s'
          % (after_len - before_len,
             ' (unchanged)' if already else ' (exact net %+d)' % P1_NET))
    print('page 1 growth cap: abs(delta) < %d: %s (headroom %+d)'
          % (GROWTH_LIMIT, abs(after_len - before_len) < GROWTH_LIMIT,
             GROWTH_LIMIT - abs(after_len - before_len)))
    print('page 1 bytes outside the %d target sections: byte-identical%s'
          % (len(SECTIONS), ' (unchanged)' if already else ''))
    print('page 1 sha256 before: %s' % before_sha)
    print('page 1 sha256 after: %s%s'
          % (after_sha, ' (unchanged)' if already else ''))
    print('page 2 sections: %d' % EXPECTED_P2_SECTIONS)
    print('page 2 bytes: %d -> %d (byte-identical, nothing written)'
          % (page2_len, page2_len))
    print('page 2 sha256: %s (unchanged)' % page2_sha)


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
print('page 1 sections: %d (expected %d)'
      % (len(ids1_before), EXPECTED_P1_SECTIONS))
print('page 2 sections: %d (expected %d)'
      % (len(ids2_before), EXPECTED_P2_SECTIONS))
assert len(ids1_before) == EXPECTED_P1_SECTIONS, len(ids1_before)
assert len(set(ids1_before)) == EXPECTED_P1_SECTIONS, 'page 1 section ids are not unique'
assert len(ids2_before) == EXPECTED_P2_SECTIONS, len(ids2_before)
assert len(set(ids2_before)) == EXPECTED_P2_SECTIONS, 'page 2 section ids are not unique'
assert page1_before.count('<section id=') == EXPECTED_P1_SECTIONS
assert page1_before.count('</section>') == EXPECTED_P1_SECTIONS
assert page2_before.count('<section id=') == EXPECTED_P2_SECTIONS
assert page2_before.count('</section>') == EXPECTED_P2_SECTIONS
assert page1_len < PAGE1_LIMIT, (page1_len, PAGE1_LIMIT)
assert page2_len < PAGE2_LIMIT, (page2_len, PAGE2_LIMIT)
print('page 1 bytes: %d' % page1_len)
print('page 2 bytes: %d' % page2_len)
assert page2_before.count(PIN) == 0, 'page 2 already carries the pass-247 pin'
assert page2_before.count('<span class="sbb-label">Planned</span>') > 0

# Every target id is present once, on page 1 only, and the TOC links stay put.
for _sid in SECTION_IDS:
    assert ids1_before.count(_sid) == 1, (_sid, 'page 1 id count')
    assert ids2_before.count(_sid) == 0, (_sid, 'page 2 unexpectedly carries the id')
    toc_check(page1_before, _sid, 'page 1')
assert ids1_before.count(P_UNAVAILABLE) == 1, P_UNAVAILABLE

old_sections = {sid: read_section(page1_before, sid) for sid in SECTION_IDS}
old_unavailable = read_section(page1_before, P_UNAVAILABLE)
assert old_unavailable.count(PIN) == 0, 'untouched section already carries the pin'
assert h2_label(old_unavailable, P_UNAVAILABLE) == 'Planned', P_UNAVAILABLE

planned_before = page1_before.count(LABEL_PLANNED)
beta_before = page1_before.count(LABEL_BETA)

# ------------------------------------------------------------------------------------------------ applied state
P1_APPLIED = page1_before.count(PIN) == len(SECTIONS)
assert page1_before.count(PIN) in (0, len(SECTIONS)), (
    'page 1 carries a partial set of pins', page1_before.count(PIN))
if P1_APPLIED:
    assert page1_before.count(APPEND_PIN) == len(SECTIONS), (
        'page 1 pin sentence count', page1_before.count(APPEND_PIN))
    counts1_before = {}
    for spec in SECTIONS:
        verify(spec, old_sections[spec['sid']])
        counts1_before[spec['sid']] = measure(page1_before, spec)
        assert counts1_before[spec['sid']] == expected_counts(spec, True), (
            spec['sid'], counts1_before[spec['sid']])
        assert page1_before.count('<p>%s</p>' % spec['cap_new']) == 1, (
            spec['sid'], 'new caption count')
        assert page1_before.count('<p>%s</p>' % spec['cap_old']) == 0, (
            spec['sid'], 'old caption remains')
    for _needle in (MOTION_ROW, BOLD_ROW, NOTE_APPEARANCE_OLD,
                    NOTE_TEXT_OLD, NOTE_LOCATION_OLD, NOTE_ACCESS_OLD):
        assert page1_before.count(_needle) == 0, (
            'old string remains on page 1', _needle[:100])
    assert page1_before.count(MOTION_PHRASE_OLD) == 0
    assert page1_before.count(BOLD_PHRASE_OLD) == 0
    assert page1_before.count(SHOW_ELEMENTS) == 2, (
        page1_before.count(SHOW_ELEMENTS))
    assert page1_before.count(LOCATION_CLEAR) == 1
    assert page1_before.count(NOTE_APPEARANCE_NEW) == 1
    assert page1_before.count(NOTE_TEXT_NEW) == 1
    assert page1_before.count(NOTE_LOCATION_NEW) == 1
    assert page1_before.count(NOTE_ACCESS_NEW) == 1
    assert page1_before.count(MOTION_ROW) == 0
    assert page1_before.count(BOLD_ROW) == 0
    assert page1_before.count(CONTRAST_ROW) == 1
    assert page1_before.count(TEXT_STEPPER) == 1
    counts1_after = dict(counts1_before)
else:
    assert page1_before.count(PIN) == 0
    assert page1_before.count(APPEND_PIN) == 0
    counts1_before = {}
    for spec in SECTIONS:
        sid = spec['sid']
        preflight(spec, old_sections[sid])
        assert page1_before.count('<p>%s</p>' % spec['cap_old']) == 1, (
            sid, 'old caption count', page1_before.count('<p>%s</p>' % spec['cap_old']))
        assert page1_before.count('<p>%s</p>' % spec['cap_new']) == 0, (
            sid, 'new caption without applying')
        counts1_before[sid] = measure(page1_before, spec)
        assert counts1_before[sid] == expected_counts(spec, False), (
            sid, counts1_before[sid])
    assert page1_before.count(MOTION_ROW) == 1, 'Reduce motion row count'
    assert page1_before.count(BOLD_ROW) == 1, 'Bold text row count'
    assert page1_before.count(CONTRAST_ROW) == 1, 'Increase contrast row count'
    assert page1_before.count(TEXT_STEPPER) == 1, 'Text size stepper count'
    assert page1_before.count(SHOW_ELEMENTS) == 0
    assert page1_before.count(LOCATION_CLEAR) == 0

# ------------------------------------------------------------------------------------------------ already applied
if P1_APPLIED:
    with open(READ1, 'rb') as f:
        assert f.read() == page1_bytes, 'page 1 changed on a re-run'
    with open(READ2, 'rb') as f:
        assert f.read() == page2_bytes, 'page 2 changed on a re-run'
    assert os.path.getsize(READ1) == page1_len, 'page 1 size changed on a re-run'
    assert os.path.getsize(READ2) == page2_len, 'page 2 size changed on a re-run'
    assert page1_before.count(LABEL_PLANNED) == planned_before
    assert page1_before.count(LABEL_BETA) == beta_before
    print('already applied')
    report(True, page1_len, page1_len, page1_sha, page1_sha,
           counts1_before, counts1_after,
           planned_before, planned_before, beta_before, beta_before,
           page2_len, page2_sha)
    print('second run: page 1 and page 2 byte-identical (nothing written)')
    print('page 2: no edit; nothing written: %s' % READ2)
    sys.exit(0)

# ------------------------------------------------------------------------------------------------ page 1 edit
new_sections = {}
counts1_after = {}
for spec in SECTIONS:
    sid = spec['sid']
    assert counts1_before[sid] == expected_counts(spec, False), (
        sid, counts1_before[sid])
    new_sections[sid], _cap = edit(spec, old_sections[sid])

page1_after = page1_before
for spec in SECTIONS:
    sid = spec['sid']
    page1_after = sub1(page1_after, old_sections[sid], new_sections[sid],
                       'page 1 ' + sid)
assert page1_after != page1_before
assert section_ids(page1_after) == ids1_before, 'page 1 section ids or order changed'
assert page1_after.count('<section id=') == EXPECTED_P1_SECTIONS
assert page1_after.count('</section>') == EXPECTED_P1_SECTIONS
assert page1_after.count(PIN) == len(SECTIONS), page1_after.count(PIN)
assert page1_after.count(APPEND_PIN) == len(SECTIONS), page1_after.count(APPEND_PIN)
assert page1_after.count(SHOW_ELEMENTS) == 2, page1_after.count(SHOW_ELEMENTS)
assert page1_after.count(LOCATION_CLEAR) == 1
assert page1_after.count(MOTION_PHRASE_OLD) == 0
assert page1_after.count(BOLD_PHRASE_OLD) == 0
assert page1_after.count(MOTION_ROW) == 0
assert page1_after.count(BOLD_ROW) == 0
assert page1_after.count(LABEL_PLANNED) == page1_before.count(LABEL_PLANNED), (
    'page 1 Planned labels changed')
assert page1_after.count(LABEL_BETA) == page1_before.count(LABEL_BETA), (
    'page 1 Beta labels changed')
assert read_section(page1_after, P_UNAVAILABLE) == old_unavailable, (
    'device-tools-unavailable changed')
assert read_section(page1_after, P_UNAVAILABLE).count(PIN) == 0
for _sid in SECTION_IDS:
    assert h2_label(read_section(page1_after, _sid), _sid) == 'Planned', _sid

# Push on Android and Permissions changed by the pin alone.
assert read_section(page1_after, P_PUSH_ANDROID).replace(
    '<p>%s</p>' % CAP_PUSH_ANDROID_NEW,
    '<p>%s</p>' % CAP_PUSH_ANDROID_OLD, 1) == old_sections[P_PUSH_ANDROID], (
    'device-tools-push-android markup changed')
assert read_section(page1_after, P_PERMISSIONS).replace(
    '<p>%s</p>' % CAP_PERMISSIONS_NEW,
    '<p>%s</p>' % CAP_PERMISSIONS_OLD, 1) == old_sections[P_PERMISSIONS], (
    'device-tools-permissions markup changed')

# Nothing outside the eight sections moved: the outside chunks are equal, and
# reversing every section replacement restores the input byte for byte.
assert outside_chunks(page1_after, new_sections) == outside_chunks(
    page1_before, old_sections), 'page 1 bytes outside the target sections changed'
reverted = page1_after
for spec in reversed(SECTIONS):
    sid = spec['sid']
    reverted = sub1(reverted, new_sections[sid], old_sections[sid],
                    'reverse page 1 ' + sid)
assert reverted == page1_before, 'page 1 changed outside the target sections'
assert page1_before.count('\n') == page1_after.count('\n'), (
    'page 1 newline count changed')
assert page1_before.count('\r') == page1_after.count('\r'), (
    'page 1 carriage-return count changed')
assert page1_before.endswith('\n') == page1_after.endswith('\n'), (
    'page 1 trailing newline changed')

for spec in SECTIONS:
    sid = spec['sid']
    verify(spec, new_sections[sid])
    counts1_after[sid] = measure(page1_after, spec)
    assert counts1_after[sid] == expected_counts(spec, True), (
        sid, counts1_after[sid])

page1_after_bytes = page1_after.encode('utf-8')
page1_after_len = len(page1_after_bytes)
page1_delta = page1_after_len - page1_len
expected_delta = sum(blen(new_sections[sid]) - blen(old_sections[sid])
                     for sid in SECTION_IDS)
assert page1_delta == expected_delta, (page1_delta, expected_delta)
assert page1_delta == P1_NET, (page1_delta, P1_NET)
assert abs(page1_delta) < GROWTH_LIMIT, (page1_delta, GROWTH_LIMIT)
assert page1_after_len < PAGE1_LIMIT, (page1_after_len, PAGE1_LIMIT)
page1_after_sha = sha256(page1_after_bytes)

# ------------------------------------------------------------------------------------------------ page 2 unchanged
page2_after = page2_before
page2_after_bytes = page2_bytes
assert page2_after_bytes == page2_bytes, 'page 2 bytes changed'
assert sha256(page2_after_bytes) == page2_sha, 'page 2 sha256 changed'
assert section_ids(page2_after) == ids2_before, 'page 2 section ids changed'
assert page2_after.count(PIN) == 0, 'page 2 gained the pin'
assert page2_after.count(LABEL_PLANNED) == page2_before.count(LABEL_PLANNED)
assert page2_after.count(LABEL_BETA) == page2_before.count(LABEL_BETA)

# ------------------------------------------------------------------------------------------------ write
assert page1_after_len < page1_len + GROWTH_LIMIT, (
    page1_after_len, page1_len, GROWTH_LIMIT)
if DRY:
    print('dry run: nothing written')
else:
    write_text(WRITE1, page1_after)
    print('page 1 updated: %s' % WRITE1)
    print('page 2 not edited (byte-identical): %s' % WRITE2)

# The bytes on disk are the ones just computed, and nothing else moved.
if DRY:
    with open(READ1, 'rb') as f:
        assert f.read() == page1_bytes, 'page 1 changed on a dry run'
    with open(READ2, 'rb') as f:
        assert f.read() == page2_bytes, 'page 2 changed on a dry run'
else:
    with open(WRITE1, 'rb') as f:
        assert f.read() == page1_after_bytes, 'page 1 did not write back byte for byte'
    with open(WRITE2, 'rb') as f:
        assert f.read() == page2_bytes, 'page 2 was touched'
    assert sha256(open(WRITE1, 'rb').read()) == page1_after_sha
    assert sha256(open(WRITE2, 'rb').read()) == page2_sha
    assert os.path.getsize(WRITE1) == page1_after_len
    assert os.path.getsize(WRITE2) == page2_len

report(False, page1_len, page1_after_len, page1_sha, page1_after_sha,
       counts1_before, counts1_after, page1_before.count(LABEL_PLANNED),
       page1_after.count(LABEL_PLANNED), page1_before.count(LABEL_BETA),
       page1_after.count(LABEL_BETA), page2_len, page2_sha)
print('outside the eight target sections: page 1 byte-identical')
print('all nine Device tools sections stay Planned; labels untouched')
print('page 2: byte-identical, sha256 unchanged, nothing written')
print('page 1 sha256: %s' % page1_after_sha)
print('page 2 sha256: %s' % page2_sha)
