#!/usr/bin/env python3
"""Engineer, pass 248: one page-2 frame for Device tools: Appearance on Android.

Page 1 (artifacts/engineer-designs.html) is read only and must stay byte-identical:
its section device-tools-push-android is the Android device frame (Pixel 8,
Android 15, the Devices panel and the open Device tools drawer), and its section
device-tools-appearance supplies the drawer header and the Appearance pane.

Page 2 (artifacts/engineer-designs-2.html), one new Planned section:

  device-tools-appearance-android
                      the device-tools-push-android stage with the drawer's Push
                      pane replaced by the Appearance pane from
                      device-tools-appearance: the tab strip with Appearance
                      selected, the title Appearance, Info and Close, the Not
                      verified label, the Appearance row (The device's own
                      setting, Light and Dark) and the Increase contrast switch.
                      One more switch row, Reduce motion, is added in the same
                      markup as Increase contrast, off. No Bold text is drawn.
                      The section goes in the existing page-2 group "Devices
                      (continued)" after its last section, with one new TOC link.
                      Page 2 goes from 20 sections to 21.

The pin "Pass 248 (app origin/main 6aee15dd)" is once, in the one new caption.
Page 1 carries it zero times and is never written: --out-page1, when given, writes
the original bytes to that copy. A second run prints "already applied" and writes
nothing. Every exact source string is checked; a missing one is printed and exits
1. Every icon symbol id used by the new stage must exist once on page 2 (a missing
one is printed, exit 1). Page 2 grows by less than 16,000 bytes; the new section
introduces no duplicate ids; the section and the page are balanced HTML.

--out-page1 PATH / --out-page2 PATH read and write those copies (the artifacts are
not touched); --dry-run exercises every assertion and writes nothing at all. Page 1
is only written when --out-page1 is given, and then with its original bytes.
"""
import hashlib
import os
import re
import sys
from html.parser import HTMLParser

import page2

PIN = 'Pass 248 (app origin/main 6aee15dd)'
SID = 'device-tools-appearance-android'
TITLE = 'Device tools: Appearance on Android'
LABEL = 'Planned'
GROUP = 'Devices (continued)'
GROUP_LAST = 'device-setup-node-missing'
GROUP_NEXT = 'New thread (continued)'
SOURCE_ANDROID = 'device-tools-push-android'
SOURCE_APPEARANCE = 'device-tools-appearance'

CAPTION = (
    'Planned (H26). On an Android emulator the Appearance tab has Light and Dark, '
    'Increase contrast and Reduce motion. Reduce motion is Android only: on iOS the '
    'row is hidden, not disabled (device-tools-appearance). Bold text is not offered '
    'on either platform. Each change is one write and the controls are disabled while '
    'it runs; a failed write shows its sentence in red under the controls. The drawer '
    'is built against the Planned client and its dev-only mock, and every pane carries '
    'Not verified until Engineering checks it against adb. ' + PIN + '.'
)

# The page-1 drawer header differs only in the selected tab and its title.
TAB_APPEARANCE_OFF = ('<span class="" role="tab" aria-selected="false" '
                      'aria-label="Appearance" title="Appearance">')
TAB_APPEARANCE_ON = ('<span class="on" role="tab" aria-selected="true" '
                     'aria-label="Appearance" title="Appearance">')
TAB_PUSH_ON = ('<span class="on" role="tab" aria-selected="true" '
               'aria-label="Push" title="Push">')
TAB_PUSH_OFF = ('<span class="" role="tab" aria-selected="false" '
                'aria-label="Push" title="Push">')
PB_TITLE_PUSH = '<b class="pb-dn">Push</b>'
PB_TITLE_APPEARANCE = '<b class="pb-dn">Appearance</b>'

INCREASE_ROW = (
    '<div class="pb-row"><div class="pb-rl"><b>Increase contrast</b></div>'
    '<div class="pb-rr"><span class="tgl" role="switch" aria-checked="false" '
    'aria-label="Increase contrast"></span></div></div>'
)
REDUCE_ROW = INCREASE_ROW.replace('Increase contrast', 'Reduce motion')

PANE_TAIL = '</div></div></div></aside>'
GROUP_H = '<p class="group-h">%s</p>' % GROUP
LINK = '<a href="#%s">%s</a>' % (SID, TITLE)
NOTE_OPEN = '<p class="note">'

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
    'device-input-android-touch',
    'device-input-android-type',
    'device-input-android-type-refused',
    'device-setup-node-missing',
    'new-thread-naming-branch',
    'multirepo-pr-watch-read-failed',
    'host-picker-sign-out',
]
EXISTING_GROUPS = [
    'Settings · Maintenance (continued)',
    'Editor: the comment peek card',
    'Add a project: icon and publish at creation',
    'Issues (continued)',
    'Devices (continued)',
    'New thread (continued)',
    'Multiple repositories',
    'Settings',
]
P1_SECTIONS = 1733
P2_SECTIONS_BEFORE = 20
P2_SECTIONS_AFTER = 21
PAGE2_GROWTH_LIMIT = 16_000
PAGE1_HARD_LIMIT = 16_777_216
PAGE2_HARD_LIMIT = 1_000_000

# ------------------------------------------------------------------------------------------------ constants
assert PIN == 'Pass 248 (app origin/main 6aee15dd)'
assert PIN.count('6aee15dd') == 1 and PIN.endswith(')') and not PIN.endswith('.')
assert PIN.count('Pass') == 1

assert SID == 'device-tools-appearance-android'
assert TITLE == 'Device tools: Appearance on Android'
assert '<' not in TITLE and '>' not in TITLE
assert GROUP == 'Devices (continued)' and GROUP in EXISTING_GROUPS
assert GROUP_LAST == 'device-setup-node-missing'
assert GROUP_NEXT == 'New thread (continued)' and GROUP_NEXT in EXISTING_GROUPS
assert GROUP_LAST in EXISTING
assert EXISTING.index(GROUP_LAST) == 16, EXISTING.index(GROUP_LAST)
assert EXISTING[EXISTING.index(GROUP_LAST) + 1] == 'new-thread-naming-branch'

assert CAPTION.startswith('Planned (H26). On an Android emulator the Appearance tab ')
assert CAPTION.endswith(' ' + PIN + '.')
assert CAPTION.count(PIN) == 1
assert CAPTION.count('Planned (H26).') == 1
assert CAPTION.count('Bold text') == 1
assert CAPTION.count('Reduce motion') == 2
assert CAPTION.count('Increase contrast') == 1
assert CAPTION.count('Appearance') == 1
assert CAPTION.count('device-tools-appearance') == 1
assert CAPTION.count('adb') == 1
assert CAPTION.count('Not verified') == 1
assert CAPTION.count('Not available') == 0
assert '<' not in CAPTION and '>' not in CAPTION
assert len(CAPTION.encode('utf-8')) == 570, len(CAPTION.encode('utf-8'))

assert INCREASE_ROW.count('Increase contrast') == 2
assert INCREASE_ROW.count('aria-checked="false"') == 1
assert INCREASE_ROW.count('role="switch"') == 1
assert REDUCE_ROW == INCREASE_ROW.replace('Increase contrast', 'Reduce motion')
assert REDUCE_ROW.count('Reduce motion') == 2
assert REDUCE_ROW.count('aria-checked="false"') == 1
assert REDUCE_ROW.count('role="switch"') == 1
assert 'Bold' not in INCREASE_ROW and 'Bold' not in REDUCE_ROW
assert TAB_APPEARANCE_OFF != TAB_APPEARANCE_ON and TAB_PUSH_OFF != TAB_PUSH_ON
assert 'aria-selected="true"' in TAB_APPEARANCE_ON
assert 'aria-selected="false"' in TAB_PUSH_OFF

assert len(EXISTING) == P2_SECTIONS_BEFORE
assert len(set(EXISTING)) == P2_SECTIONS_BEFORE
assert len(EXISTING_GROUPS) == 8
assert SID not in EXISTING
assert GROUP_H == '<p class="group-h">Devices (continued)</p>'
assert LINK == ('<a href="#device-tools-appearance-android">'
                'Device tools: Appearance on Android</a>')
assert LINK.count('<a href="#') == 1 and LINK.count('</a>') == 1
assert 'Planned' not in LINK

# ------------------------------------------------------------------------------------------------ arguments
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PAGE1 = os.path.join(ROOT, 'artifacts', 'engineer-designs.html')
PAGE2 = os.path.join(ROOT, 'artifacts', 'engineer-designs-2.html')


def arg(name):
    if name not in sys.argv:
        return None
    at = sys.argv.index(name)
    assert at + 1 < len(sys.argv), name
    return sys.argv[at + 1]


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
    # Page 1 is never edited by this pass, so it is not opened for writing.
    WRITE1 = None
    WRITE2 = PAGE2


# ------------------------------------------------------------------------------------------------ helpers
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


def blen(s):
    return len(s.encode('utf-8'))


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


def caption_of(sec):
    m = re.search(r'<h2>.*?</h2><p>(.*?)</p>', sec, re.S)
    return m.group(1) if m else ''


def missing(page, sid, cap, what, wanted, found, want=1):
    print('%s: missing exact string in section %s: %s' % (page, sid, what))
    print('wanted (%d): %s' % (want, wanted))
    print('found: %d' % found)
    if cap:
        print('caption: %s' % cap)
    sys.exit(1)


def need(s, old, what, page, sid, cap=None, want=1):
    found = s.count(old)
    if found != want:
        missing(page, sid, cap, what, old, found, want)
    return found


def section_of(sections, sid, page):
    if sid not in sections:
        print('%s: missing section %s' % (page, sid))
        sys.exit(1)
    return sections[sid]


def source_stage(sec, sid):
    assert sec.startswith('<section id="%s">' % sid), sid
    assert sec.endswith('</section>'), sid
    need(sec, '<div class="stage">', 'stage opening', 'page 1', sid,
         caption_of(sec))
    at = sec.index('<div class="stage">')
    stage = sec[at:sec.rindex('</section>')]
    if not (stage.startswith('<div class="stage">') and stage.endswith('</div>')):
        missing('page 1', sid, caption_of(sec), 'stage bounds', '', 0)
    if stage.count('<div class="stage">') != 1:
        missing('page 1', sid, caption_of(sec), 'one stage', '<div class="stage">',
                stage.count('<div class="stage">'))
    if stage.count(' id="') != 0:
        missing('page 1', sid, caption_of(sec), 'stage has no id', ' id="', 0)
    if '<section' in stage:
        missing('page 1', sid, caption_of(sec), 'stage has no section', '<section', 0)
    assert imbalance(stage) == (0, 0), (sid, imbalance(stage))
    return stage


def drawer_parts(stage, sid, cap=None):
    """Return (tab strip + title + Info + Close, pane) exactly as the stage has them."""
    need(stage, '<div class="pb-drawer"', 'drawer', 'page 1', sid, cap)
    need(stage, '<div class="pb-dtabs"', 'drawer tab strip', 'page 1', sid, cap)
    need(stage, '<div class="pb-dc">', 'drawer pane', 'page 1', sid, cap)
    hs = stage.index('<div class="pb-dtabs"')
    dc = stage.index('<div class="pb-dc">', hs)
    tail = stage.index(PANE_TAIL, dc)
    header = stage[hs:dc]
    pane = stage[dc:tail + len('</div>')]
    assert header.startswith('<div class="pb-dtabs"') and header.endswith('</div>'), sid
    assert pane.startswith('<div class="pb-dc">') and pane.endswith('</div>'), sid
    assert header.count('<div class="pb-dtabs"') == 1, sid
    assert pane.count('<div class="pb-dc">') == 1, sid
    assert stage.count(header) == 1, (sid, 'header count')
    assert stage.count(pane) == 1, (sid, 'pane count')
    assert imbalance(header) == (0, 0), (sid, 'header', imbalance(header))
    assert imbalance(pane) == (0, 0), (sid, 'pane', imbalance(pane))
    return header, pane


# ------------------------------------------------------------------------------------------------ page 1, read only
page1_before = read_text(READ1)
page1_bytes = page1_before.encode('utf-8')
with open(READ1, 'rb') as f:
    assert f.read() == page1_bytes, 'page 1 did not read back byte for byte'
page1_sha = sha256(page1_bytes)
assert page1_before.startswith('<title>Orbyn Engineer Designs</title>'), 'not page 1'
assert not page1_before.startswith('<!doctype html>'), 'page 1 must not carry a skeleton'
page1_ids = section_ids(page1_before)
if len(page1_ids) != P1_SECTIONS:
    print('page 1: expected %d sections, found %d' % (P1_SECTIONS, len(page1_ids)))
    sys.exit(1)
assert len(set(page1_ids)) == P1_SECTIONS, 'page 1 section ids are not unique'
assert page1_before.count('<section id=') == P1_SECTIONS
assert page1_before.count('</section>') == P1_SECTIONS
assert page1_before.count(PIN) == 0, page1_before.count(PIN)
assert len(page1_bytes) < PAGE1_HARD_LIMIT, len(page1_bytes)
P1 = page2.read_sections(page1_before)
assert list(P1) == page1_ids, 'page 1 sections are not in document order'
assert SID not in P1, SID
assert imbalance(page1_before) == (0, 0), imbalance(page1_before)

ANDROID_SEC = section_of(P1, SOURCE_ANDROID, 'page 1')
APPEARANCE_SEC = section_of(P1, SOURCE_APPEARANCE, 'page 1')
ANDROID_CAP = caption_of(ANDROID_SEC)
APPEARANCE_CAP = caption_of(APPEARANCE_SEC)
ANDROID_STAGE = source_stage(ANDROID_SEC, SOURCE_ANDROID)
APPEARANCE_STAGE = source_stage(APPEARANCE_SEC, SOURCE_APPEARANCE)

# The Android frame is the one this page-2 stage keeps.
need(ANDROID_STAGE, 'Pixel 8 · Android 15', 'Android device model', 'page 1',
     SOURCE_ANDROID, ANDROID_CAP)
need(ANDROID_STAGE, 'Android emulator', 'Android emulator sentence', 'page 1',
     SOURCE_ANDROID, ANDROID_CAP)
need(ANDROID_STAGE, 'aria-label="Orientation"', 'orientation', 'page 1',
     SOURCE_ANDROID, ANDROID_CAP)
need(ANDROID_STAGE, 'aria-label="Home"', 'Home control', 'page 1',
     SOURCE_ANDROID, ANDROID_CAP)
need(ANDROID_STAGE, 'No screenshot yet. The live screen is Planned.',
     'screenshot placeholder', 'page 1', SOURCE_ANDROID, ANDROID_CAP)
need(ANDROID_STAGE, 'Device tools · Planned', 'Device tools pill', 'page 1',
     SOURCE_ANDROID, ANDROID_CAP)
assert 'iPhone' not in ANDROID_STAGE
assert 'iOS 18.2' not in ANDROID_STAGE

# The Appearance stage is the source of the drawer header and pane.
need(APPEARANCE_STAGE, 'Not verified', 'Not verified label', 'page 1',
     SOURCE_APPEARANCE, APPEARANCE_CAP)
need(APPEARANCE_STAGE, 'Not seen on a real device yet', 'Not verified sub-line',
     'page 1', SOURCE_APPEARANCE, APPEARANCE_CAP)
need(APPEARANCE_STAGE, '<b>Appearance</b>', 'Appearance row label', 'page 1',
     SOURCE_APPEARANCE, APPEARANCE_CAP)
need(APPEARANCE_STAGE, 'The device’s own setting', 'Appearance row sub-line',
     'page 1', SOURCE_APPEARANCE, APPEARANCE_CAP)
need(APPEARANCE_STAGE, INCREASE_ROW, 'Increase contrast row', 'page 1',
     SOURCE_APPEARANCE, APPEARANCE_CAP)
need(APPEARANCE_STAGE, '>Light<', 'Light control', 'page 1',
     SOURCE_APPEARANCE, APPEARANCE_CAP)
need(APPEARANCE_STAGE, '>Dark<', 'Dark control', 'page 1',
     SOURCE_APPEARANCE, APPEARANCE_CAP)
assert 'Reduce motion' not in APPEARANCE_STAGE, 'page 1 already draws the iOS row'
assert 'Bold' not in APPEARANCE_STAGE

# ------------------------------------------------------------------------------------------------ build the one stage
ANDROID_HEADER, ANDROID_PANE = drawer_parts(
    ANDROID_STAGE, SOURCE_ANDROID, ANDROID_CAP)
APPEARANCE_HEADER, APPEARANCE_PANE = drawer_parts(
    APPEARANCE_STAGE, SOURCE_APPEARANCE, APPEARANCE_CAP)

# The page-2 header is the page-1 Android header with only the selected tab and
# title changed: the same strip, Info and Close. That is the appearance header.
need(ANDROID_HEADER, TAB_APPEARANCE_OFF, 'Appearance tab off', 'page 1',
     SOURCE_ANDROID, ANDROID_CAP)
need(ANDROID_HEADER, TAB_PUSH_ON, 'Push tab selected', 'page 1',
     SOURCE_ANDROID, ANDROID_CAP)
need(ANDROID_HEADER, PB_TITLE_PUSH, 'Push title', 'page 1',
     SOURCE_ANDROID, ANDROID_CAP)
need(ANDROID_HEADER, 'aria-label="What each platform can do"', 'Info button',
     'page 1', SOURCE_ANDROID, ANDROID_CAP)
need(ANDROID_HEADER, 'aria-label="Close tools"', 'Close button', 'page 1',
     SOURCE_ANDROID, ANDROID_CAP)
assert TAB_APPEARANCE_ON not in ANDROID_HEADER
assert TAB_PUSH_OFF not in ANDROID_HEADER
assert ANDROID_HEADER.count('role="tab"') == 6
ADAPTED_HEADER = sub1(ANDROID_HEADER, TAB_APPEARANCE_OFF, TAB_APPEARANCE_ON,
                      'select the Appearance tab')
ADAPTED_HEADER = sub1(ADAPTED_HEADER, TAB_PUSH_ON, TAB_PUSH_OFF,
                      'deselect the Push tab')
ADAPTED_HEADER = sub1(ADAPTED_HEADER, PB_TITLE_PUSH, PB_TITLE_APPEARANCE,
                      'title Appearance')
assert ADAPTED_HEADER == APPEARANCE_HEADER, 'the page-2 drawer header differs from page 1'

# The pane is the page-1 appearance pane exactly. Its last row is Increase contrast.
need(APPEARANCE_PANE, '<span class="st "><i class="sd"></i>Not verified</span>',
     'Not verified chip', 'page 1', SOURCE_APPEARANCE, APPEARANCE_CAP)
need(APPEARANCE_PANE, 'role="group" aria-label="Appearance"',
     'Appearance Light/Dark group', 'page 1', SOURCE_APPEARANCE, APPEARANCE_CAP)
need(APPEARANCE_PANE, INCREASE_ROW, 'Increase contrast row', 'page 1',
     SOURCE_APPEARANCE, APPEARANCE_CAP)
assert APPEARANCE_PANE.endswith(INCREASE_ROW + '</div>'), APPEARANCE_PANE[-160:]
assert 'Reduce motion' not in APPEARANCE_PANE
assert 'Push notification' not in APPEARANCE_PANE
assert 'Not available on Android' not in APPEARANCE_PANE
assert 'role="combobox"' not in APPEARANCE_PANE
assert 'Bold' not in APPEARANCE_PANE
assert APPEARANCE_PANE.count('role="switch"') == 1

NEW_PANE = APPEARANCE_PANE[:-len('</div>')] + REDUCE_ROW + '</div>'
assert NEW_PANE.startswith('<div class="pb-dc">')
assert NEW_PANE.endswith(REDUCE_ROW + '</div>')
assert NEW_PANE.count(INCREASE_ROW) == 1
assert NEW_PANE.count(REDUCE_ROW) == 1
assert NEW_PANE.count('role="switch"') == 2
assert NEW_PANE.count('aria-checked="false"') == 2
assert NEW_PANE.index(INCREASE_ROW) < NEW_PANE.index(REDUCE_ROW)
assert imbalance(NEW_PANE) == (0, 0), imbalance(NEW_PANE)

NEW_STAGE = sub1(ANDROID_STAGE, ANDROID_HEADER, APPEARANCE_HEADER,
                 'drawer header')
NEW_STAGE = sub1(NEW_STAGE, ANDROID_PANE, NEW_PANE, 'drawer pane')
assert NEW_STAGE == (ANDROID_STAGE.replace(ANDROID_HEADER, APPEARANCE_HEADER, 1)
                     .replace(ANDROID_PANE, NEW_PANE, 1))
assert len(NEW_STAGE) == (len(ANDROID_STAGE) - len(ANDROID_HEADER)
                          + len(APPEARANCE_HEADER) - len(ANDROID_PANE)
                          + len(NEW_PANE)), (
    len(ANDROID_STAGE), len(ANDROID_HEADER), len(APPEARANCE_HEADER),
    len(ANDROID_PANE), len(NEW_PANE), len(NEW_STAGE))

# Undo the two replacements: nothing else in the Android frame changed.
REVERSED = sub1(NEW_STAGE, APPEARANCE_HEADER, ANDROID_HEADER, 'reverse header')
REVERSED = sub1(REVERSED, NEW_PANE, ANDROID_PANE, 'reverse pane')
assert REVERSED == ANDROID_STAGE, 'the stage changed beyond the drawer header and pane'

# The frame, the selected tab and the two switches are the ones asked for.
assert NEW_STAGE.startswith('<div class="stage">') and NEW_STAGE.endswith('</div>')
assert NEW_STAGE.count('<div class="stage">') == 1
assert NEW_STAGE.count(' id="') == 0, 'the copied stage introduces an id'
assert 'Pixel 8 · Android 15' in NEW_STAGE
assert 'Android emulator' in NEW_STAGE
assert 'iPhone' not in NEW_STAGE and 'iOS 18.2' not in NEW_STAGE
assert NEW_STAGE.count(TAB_APPEARANCE_ON) == 1
assert NEW_STAGE.count(TAB_PUSH_OFF) == 1
assert NEW_STAGE.count(TAB_APPEARANCE_OFF) == 0
assert NEW_STAGE.count(TAB_PUSH_ON) == 0
assert NEW_STAGE.count(PB_TITLE_APPEARANCE) == 1
assert NEW_STAGE.count(PB_TITLE_PUSH) == 0
assert NEW_STAGE.count('role="tab"') == 11
assert NEW_STAGE.count('<div class="pb-drawer"') == 1
assert NEW_STAGE.count('<div class="pb-dtabs"') == 1
assert NEW_STAGE.count('<div class="pb-dc">') == 1
assert NEW_STAGE.count('Not verified') == 1
assert NEW_STAGE.count(INCREASE_ROW) == 1
assert NEW_STAGE.count(REDUCE_ROW) == 1
assert NEW_STAGE.index('Not verified') < NEW_STAGE.index(INCREASE_ROW) < NEW_STAGE.index(REDUCE_ROW)
assert NEW_STAGE.count('Increase contrast') == 2
assert NEW_STAGE.count('Reduce motion') == 2
assert NEW_STAGE.count('role="switch"') == 2
assert NEW_STAGE.count('aria-checked="false"') == 2
assert 'Bold' not in NEW_STAGE, 'Bold text is not offered on either platform'
assert 'Push notification' not in NEW_STAGE
assert 'Not available on Android' not in NEW_STAGE
assert 'Acme' not in NEW_STAGE
assert 'Send' not in NEW_STAGE
assert 'role="combobox"' not in NEW_STAGE
assert 'The device’s own setting' in NEW_STAGE
assert imbalance(NEW_STAGE) == (0, 0), imbalance(NEW_STAGE)

NEW_SECTION = (
    '<section id="%s"><h2>%s<span class="sbb-label">%s</span></h2>'
    '<p>%s</p>%s</section>' % (SID, TITLE, LABEL, CAPTION, NEW_STAGE)
)
assert NEW_SECTION.startswith('<section id="%s"><h2>%s<span class="sbb-label">%s'
                              '</span></h2>' % (SID, TITLE, LABEL))
assert NEW_SECTION.endswith('</section>')
assert NEW_SECTION.count(' id="') == 1 and NEW_SECTION.count('<section') == 1
assert NEW_SECTION.count('</section>') == 1
assert NEW_SECTION.count(PIN) == 1, NEW_SECTION.count(PIN)
assert re.findall(r'sbb-label">([^<]*)</span>', NEW_SECTION) == [LABEL]
CAP_AT = NEW_SECTION.index('<p>') + len('<p>')
CAP_END = NEW_SECTION.index('</p>', CAP_AT)
assert NEW_SECTION[CAP_AT:CAP_END] == CAPTION, NEW_SECTION[CAP_AT:CAP_END]
assert NEW_SECTION.index(NEW_STAGE) == CAP_END + len('</p>')
assert NEW_SECTION.count('Bold text') == 1, 'Bold text appears only in the caption'
assert NEW_SECTION.count('Bold') == 1
assert 'Reduce motion' in NEW_SECTION
assert imbalance(NEW_SECTION) == (0, 0), imbalance(NEW_SECTION)

NEW_IDS = re.findall(r'\bid="([^"]+)"', NEW_SECTION)
assert NEW_IDS == [SID], NEW_IDS
assert len(NEW_IDS) == len(set(NEW_IDS))
assert NEW_STAGE.count(' id="') == 0

# ------------------------------------------------------------------------------------------------ page 2, read
page2_before = read_text(READ2)
page2_bytes = page2_before.encode('utf-8')
with open(READ2, 'rb') as f:
    assert f.read() == page2_bytes, 'page 2 did not read back byte for byte'
page2_sha_before = sha256(page2_bytes)
assert page2_before.startswith(page2.SKELETON_HEAD), 'page 2 does not start with the skeleton'
assert page2_before.endswith(page2.SKELETON_TAIL), 'page 2 does not end with the skeleton'
assert not page2_before.endswith('\n'), 'page 2 has a trailing newline after </html>'
assert page2_before.count('<!doctype html>') == 1
assert page2_before.count('</body></html>') == 1
assert imbalance(page2_before) == (0, 0), imbalance(page2_before)
P2_BEFORE = page2.read_sections(page2_before)
NAV_BEFORE = re.search(r'<nav class="toc".*?</nav>', page2_before, re.S).group(0)
assert NAV_BEFORE.count('<a href="#') == len(P2_BEFORE), NAV_BEFORE
assert page2_before.count('<a href="#') == len(P2_BEFORE)
assert page2_before.count('<p class="note">') == 1
assert page2_before.count('<section id=') == len(P2_BEFORE)
assert page2_before.count('</section>') == len(P2_BEFORE)
assert len(set(P2_BEFORE)) == len(P2_BEFORE), 'page 2 section ids are not unique'
GROUPS_BEFORE = re.findall(r'<p class="group-h">(.*?)</p>', page2_before)
if GROUP not in GROUPS_BEFORE:
    print('page 2: missing the existing group heading: %s' % GROUP)
    sys.exit(1)
assert GROUPS_BEFORE == EXISTING_GROUPS, GROUPS_BEFORE
assert page2_before.count(GROUP_H) == 1, page2_before.count(GROUP_H)
assert page2_before.count('<p class="group-h">') == len(EXISTING_GROUPS)

# Every icon symbol the new stage uses must exist on page 2, exactly once.
USED_ICONS = sorted(set(re.findall(r'href="#(i-[^"]+)"', NEW_STAGE)))
assert USED_ICONS, 'the new stage uses no icons'
DEFINED_ICONS = set(re.findall(r'id="(i-[^"]+)"', page2_before))
MISSING_ICONS = [ref for ref in USED_ICONS if ref not in DEFINED_ICONS]
if MISSING_ICONS:
    for ref in MISSING_ICONS:
        print('page 2 is missing icon symbol #%s' % ref)
    sys.exit(1)
for ref in USED_ICONS:
    if page2_before.count('id="%s"' % ref) != 1:
        print('page 2 does not define icon symbol #%s exactly once (found %d)'
              % (ref, page2_before.count('id="%s"' % ref)))
        sys.exit(1)
print('page 2 icons used by the new stage: %d, all present' % len(USED_ICONS))
print('page 2 icons used by the new stage: %s'
      % ', '.join('#' + ref for ref in USED_ICONS))

# The existing group must be present, and its last section must be GROUP_LAST.
if GROUP_LAST not in P2_BEFORE:
    print('page 2: missing the group\'s last section: %s' % GROUP_LAST)
    sys.exit(1)
assert page2_before.index(GROUP_H) < page2_before.index(P2_BEFORE[GROUP_LAST])
NEXT_GROUP_H = '<p class="group-h">%s</p>' % GROUP_NEXT
assert page2_before.count(NEXT_GROUP_H) == 1
assert (page2_before.index(P2_BEFORE[GROUP_LAST])
        < page2_before.index(NEXT_GROUP_H))
for gsid in ('device-input-android-touch', 'device-input-android-type',
             'device-input-android-type-refused', GROUP_LAST):
    assert gsid in P2_BEFORE, gsid
    assert page2_before.index(GROUP_H) < page2_before.index(P2_BEFORE[gsid])
    assert page2_before.index(P2_BEFORE[gsid]) < page2_before.index(NEXT_GROUP_H)
print('page 2 group for the new section: %s (existing)' % GROUP)

APPLIED = SID in P2_BEFORE
if APPLIED:
    # A re-run: the pin and the frame are on page 2. Verify them, then write nothing.
    assert page2_before.count(PIN) == 1, page2_before.count(PIN)
    assert len(P2_BEFORE) == P2_SECTIONS_AFTER, len(P2_BEFORE)
    ORDER_AFTER = (EXISTING[:EXISTING.index(GROUP_LAST) + 1] + [SID]
                   + EXISTING[EXISTING.index(GROUP_LAST) + 1:])
    assert list(P2_BEFORE) == ORDER_AFTER, list(P2_BEFORE)
    assert len(set(P2_BEFORE)) == P2_SECTIONS_AFTER
    assert P2_BEFORE[SID] == NEW_SECTION, 'the applied section is not the built section'
    assert P2_BEFORE[SID].count(PIN) == 1
    assert re.findall(r'sbb-label">([^<]*)</span>', P2_BEFORE[SID]) == [LABEL]
    for sid in EXISTING:
        assert P2_BEFORE[sid].count(PIN) == 0, sid
    assert page2_before.count(LINK) == 1, page2_before.count(LINK)
    assert page2_before.count('<a href="#') == P2_SECTIONS_AFTER
    assert page2_before.count('<section id=') == P2_SECTIONS_AFTER
    assert page2_before.count('</section>') == P2_SECTIONS_AFTER
    assert GROUPS_BEFORE == EXISTING_GROUPS
    assert page2_before.count('<p class="group-h">') == len(EXISTING_GROUPS)
    SIBLING = re.search(r'<a href="#%s">[^<]*</a>' % re.escape(GROUP_LAST),
                        NAV_BEFORE)
    assert SIBLING, GROUP_LAST
    assert NAV_BEFORE[SIBLING.end():SIBLING.end() + len(LINK)] == LINK
    assert (page2_before.index(P2_BEFORE[GROUP_LAST]) < page2_before.index(NEW_SECTION)
            < page2_before.index(NEXT_GROUP_H))
    assert (page2_before.index(P2_BEFORE[GROUP_LAST]) + len(P2_BEFORE[GROUP_LAST])
            == page2_before.index(NEW_SECTION))
    for ident in NEW_IDS:
        assert page2_before.count('id="%s"' % ident) == 1, ident
    assert imbalance(page2_before) == (0, 0), imbalance(page2_before)

    # Page 1 is read only: it stays byte-identical and carries no pass-248 pin.
    assert section_ids(page1_before) == page1_ids
    assert page1_before.count('<section id=') == P1_SECTIONS
    assert page1_before.count('</section>') == P1_SECTIONS
    assert page1_before.count(PIN) == 0
    assert imbalance(page1_before) == (0, 0), imbalance(page1_before)
    with open(READ1, 'rb') as f:
        assert f.read() == page1_bytes, 'page 1 bytes changed on a re-run'
    with open(READ2, 'rb') as f:
        assert f.read() == page2_bytes, 'page 2 bytes changed on a re-run'
    assert os.path.getsize(READ1) == len(page1_bytes), 'page 1 size changed on a re-run'
    assert os.path.getsize(READ2) == len(page2_bytes), 'page 2 size changed on a re-run'
    print('already applied')
    print('page 1 sections: %d (unchanged)' % len(page1_ids))
    print('page 1 bytes: %d (unchanged)' % len(page1_bytes))
    print('page 1 pin count: %d (unchanged)' % page1_before.count(PIN))
    print('page 1 sha256 before/after: %s / %s'
          % (page1_sha, sha256(open(READ1, 'rb').read())))
    print('page 2 existing sections: %d (byte-identical)' % len(EXISTING))
    print('page 2 sections: %d (unchanged)' % len(P2_BEFORE))
    print('page 2 group: %s (count %d, unchanged)' % (GROUP, page2_before.count(GROUP_H)))
    print('page 2 toc links: %d (unchanged)' % page2_before.count('<a href="#'))
    print('page 2 pin count: %d (unchanged)' % page2_before.count(PIN))
    print('page 2 bytes: %d (unchanged)' % len(page2_bytes))
    print('page 2 sha256 before/after: %s / %s'
          % (page2_sha_before, sha256(open(READ2, 'rb').read())))
    print('second run: both files byte-identical (nothing written)')
    sys.exit(0)

# A first run: the pin and the section are absent.
assert page2_before.count(PIN) == 0, page2_before.count(PIN)
assert len(P2_BEFORE) == P2_SECTIONS_BEFORE, len(P2_BEFORE)
assert list(P2_BEFORE) == EXISTING, list(P2_BEFORE)
assert SID not in P2_BEFORE
assert page2_before.count(LINK) == 0
assert page2_before.count('<a href="#') == P2_SECTIONS_BEFORE
assert page2_before.count(GROUP_H) == 1

# ------------------------------------------------------------------------------------------------ apply page 2
page2_after = page2.insert_section(page2_before, NEW_SECTION, GROUP_LAST, TITLE)
assert page2_after != page2_before
assert page2_after.startswith(page2.SKELETON_HEAD)
assert page2_after.endswith(page2.SKELETON_TAIL)
assert not page2_after.endswith('\n')
assert page2_after.count('<!doctype html>') == 1
assert page2_after.count('</body></html>') == 1
assert imbalance(page2_after) == (0, 0), imbalance(page2_after)
assert page2_after.count(PIN) == 1, page2_after.count(PIN)
assert page2_after.count(LINK) == 1, page2_after.count(LINK)
assert page2_after.count(GROUP_H) == 1, page2_after.count(GROUP_H)
assert page2_after.count('<p class="note">') == 1
assert page2_after.count('<a href="#') == P2_SECTIONS_AFTER
assert page2_after.count('<section id=') == P2_SECTIONS_AFTER
assert page2_after.count('</section>') == P2_SECTIONS_AFTER

P2_AFTER = page2.read_sections(page2_after)
ORDER_AFTER = (EXISTING[:EXISTING.index(GROUP_LAST) + 1] + [SID]
               + EXISTING[EXISTING.index(GROUP_LAST) + 1:])
assert len(P2_AFTER) == P2_SECTIONS_AFTER, len(P2_AFTER)
assert list(P2_AFTER) == ORDER_AFTER, list(P2_AFTER)
assert len(set(P2_AFTER)) == P2_SECTIONS_AFTER
assert set(P2_AFTER) - set(P2_BEFORE) == {SID}
assert P2_AFTER[SID] == NEW_SECTION
assert P2_AFTER[SID].count(PIN) == 1
assert re.findall(r'sbb-label">([^<]*)</span>', P2_AFTER[SID]) == [LABEL]
for sid in EXISTING:
    assert P2_AFTER[sid] == P2_BEFORE[sid], sid
    assert P2_AFTER[sid].count(PIN) == 0, sid

# The section sits after the group's last section, before the next group heading.
assert (page2_after.index(P2_AFTER[GROUP_LAST]) + len(P2_AFTER[GROUP_LAST])
        == page2_after.index(NEW_SECTION))
assert (page2_after.index(NEW_SECTION) + len(NEW_SECTION)
        == page2_after.index(NEXT_GROUP_H))
assert page2_after.index(GROUP_H) < page2_after.index(NEW_SECTION)
assert page2_after.index(NEW_SECTION) < page2_after.index('<p class="note">')

NAV_AFTER = re.search(r'<nav class="toc".*?</nav>', page2_after, re.S).group(0)
SIBLING = re.search(r'<a href="#%s">[^<]*</a>' % re.escape(GROUP_LAST), NAV_BEFORE)
assert SIBLING, GROUP_LAST
NAV_EXPECTED = (NAV_BEFORE[:SIBLING.end()] + LINK + NAV_BEFORE[SIBLING.end():])
assert NAV_AFTER == NAV_EXPECTED, 'the TOC changed beyond the one new link'
assert NAV_AFTER.count('<a href="#') == P2_SECTIONS_AFTER
assert page2_after.count('<a href="#%s">' % SID) == 1
assert 'Planned' not in LINK

GROUPS_AFTER = re.findall(r'<p class="group-h">(.*?)</p>', page2_after)
assert GROUPS_AFTER == EXISTING_GROUPS, GROUPS_AFTER
assert page2_after.count('<p class="group-h">') == len(EXISTING_GROUPS)

# No duplicate ids: each id the new section introduces occurs once on page 2.
for ident in NEW_IDS:
    if page2_after.count('id="%s"' % ident) != 1:
        print('page 2 duplicate id from the new section: %s (found %d)'
              % (ident, page2_after.count('id="%s"' % ident)))
        sys.exit(1)
assert page2_after.count('id="%s"' % SID) == 1

# Stripping the one section and one TOC link gives the input byte for byte.
stripped = page2_after
for piece in (NEW_SECTION, LINK):
    assert stripped.count(piece) == 1, piece[:60]
    stripped = stripped.replace(piece, '', 1)
assert stripped == page2_before, 'page 2 changed beyond the new section and link'
assert page2_after.startswith(
    page2_before[:page2_before.index('<nav class="toc"')]), 'page 2 head changed'
assert page2_after.endswith(
    page2_before[page2_before.index(NOTE_OPEN):]), 'page 2 footer changed'

page2_after_bytes = page2_after.encode('utf-8')
page2_after_len = len(page2_after_bytes)
page2_delta = page2_after_len - len(page2_bytes)
EXPECTED_P2_DELTA = blen(NEW_SECTION) + blen(LINK)
assert page2_delta == EXPECTED_P2_DELTA, (page2_delta, EXPECTED_P2_DELTA)
assert 0 < page2_delta < PAGE2_GROWTH_LIMIT, page2_delta
assert page2_after_len < PAGE2_HARD_LIMIT, page2_after_len
page2_after_sha = sha256(page2_after_bytes)

# ------------------------------------------------------------------------------------------------ page 1, unchanged
page1_after_bytes = page1_bytes
assert page1_after_bytes == page1_before.encode('utf-8')
assert sha256(page1_after_bytes) == page1_sha
assert section_ids(page1_before) == page1_ids
assert page1_before.count('<section id=') == P1_SECTIONS
assert page1_before.count('</section>') == P1_SECTIONS
assert page1_before.count(PIN) == 0
assert imbalance(page1_before) == (0, 0), imbalance(page1_before)


# ------------------------------------------------------------------------------------------------ write
if DRY:
    print('dry run: nothing written')
else:
    if WRITE1:
        write_text(WRITE1, page1_before)
        print('page 1 copy written (byte-identical): %s' % WRITE1)
    if WRITE2:
        write_text(WRITE2, page2_after)
        print('page 2 updated: %s' % WRITE2)
    else:
        print('page 2 not written (no --out-page2)')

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

assert sha256(open(READ1, 'rb').read()) == page1_sha
if WRITE1:
    assert sha256(open(WRITE1, 'rb').read()) == page1_sha
if WRITE2:
    assert sha256(open(WRITE2, 'rb').read()) == page2_after_sha
else:
    assert sha256(open(READ2, 'rb').read()) == page2_sha_before

# ------------------------------------------------------------------------------------------------ report
print('page 1 sections: %d (unchanged)' % len(page1_ids))
print('page 1 bytes: %d -> %d (delta %+d; unchanged)'
      % (len(page1_bytes), len(page1_after_bytes),
         len(page1_after_bytes) - len(page1_bytes)))
print('page 1 pin count: %d (unchanged)' % page1_before.count(PIN))
print('page 1 sha256 before: %s' % page1_sha)
print('page 1 sha256 after:  %s' % sha256(page1_after_bytes))
print('page 2 existing sections: %d (byte-identical)' % len(EXISTING))
print('page 2 sections: %d -> %d (added 1: %s)'
      % (P2_SECTIONS_BEFORE, len(P2_AFTER), SID))
print('page 2 group: %s (existing; count %d, unchanged)'
      % (GROUP, page2_after.count('<p class="group-h">')))
print('page 2 toc links: %d -> %d (added 1)'
      % (page2_before.count('<a href="#'), page2_after.count('<a href="#')))
print('page 2 pin count: %d -> %d' % (page2_before.count(PIN), page2_after.count(PIN)))
print('page 2 duplicated ids from the new section: 0 (introduced: %s)'
      % ', '.join(NEW_IDS))
print('page 2 bytes: %d -> %d (delta %+d; limit < +%d)'
      % (len(page2_bytes), page2_after_len, page2_delta, PAGE2_GROWTH_LIMIT))
print('page 2 growth headroom: %d bytes'
      % (PAGE2_GROWTH_LIMIT - page2_delta))
print('page 2 sha256 before: %s' % page2_sha_before)
print('page 2 sha256 after:  %s' % page2_after_sha)
print('page 2 new section: %s' % SID)
print('page 2 new section title: %s' % TITLE)
print('page 2 new section label: %s' % LABEL)
print('page 2 new section stage: page-1 %s frame with the %s pane plus Reduce motion'
      % (SOURCE_ANDROID, SOURCE_APPEARANCE))
print('page 2 new section Bold text rows: 0 (the caption names the absence once)')
print('page 1 unchanged: %s' % sha256(open(READ1, 'rb').read()))
print('page 2 sha256 after: %s' % page2_after_sha)
