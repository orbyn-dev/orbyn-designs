#!/usr/bin/env python3
"""Engineer, pass 238: the Device setup page when agent-device is installed but Node.js
is missing.

Page 1 (artifacts/engineer-designs.html) is frozen: it is read only, never edited.
Its `device-setup-failed` stage is the source for the one new page-2 frame.

Page 2 (artifacts/engineer-designs-2.html), using kit/page2.py the way pass 235 does,
in the existing group "Devices (continued)", after the last device frame:

  device-setup-node-missing   the device-setup-failed stage with only the agent-device
                              row and the notes under it changed: the chip reads Failed,
                              the Try again button is gone, the red alert and the
                              "Install downloads ..." note are gone, and one note in the
                              optional paragraph's style reads "agent-device needs
                              Node.js." The optional note, the "2 of 3 ready" count,
                              Check again beside the title, and Back/Continue stay.

The frame is Beta. The pin "Pass 238 (app origin/main bf6c67c97)" is once in its
caption. The group heading already exists, so add_group() is a no-op; exactly one
section and one TOC link are added. A second run prints "already applied" and writes
nothing. All counts are asserted; page 1 is byte-identical; page 2's existing sections
are byte-identical; stripping the new section and link gives page 2's input byte for
byte (newlines and whitespace elsewhere unchanged).

--out-page1 PATH / --out-page2 PATH read those copies instead of the artifacts (a
dry run: the artifacts are not touched). Page 1 is read only and is never written:
the --out-page1 copy is verified byte-identical and left alone. --dry-run exercises
every assertion and writes nothing at all.
"""
import hashlib
import os
import re
import sys
from html.parser import HTMLParser

import page2

PIN = 'Pass 238 (app origin/main bf6c67c97)'
GROUP = 'Devices (continued)'
SID = 'device-setup-node-missing'
TITLE = 'Device: setup, agent-device needs Node.js'
SOURCE = 'device-setup-failed'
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
]
P1_SECTIONS = 1733
P2_SECTIONS_BEFORE = 16
P2_SECTIONS_AFTER = 17
PAGE2_GROWTH_LIMIT = 16_000
PAGE2_HARD_LIMIT = 1_000_000

CAPTION = (
    'Beta. agent-device is installed but cannot run because Node.js is missing. '
    'The service reports state Failed with the note “agent-device needs Node.js.”; '
    'the row shows the chip Failed and that note, with no button: Install cannot fix it. '
    'Install Node.js yourself, then press Check again (beside the title) to re-read. '
    'agent-device is optional, so Continue stays available. '
    'Built in pull request #2023 (app main 1686ee8f3). '
    'Pass 238 (app origin/main bf6c67c97). '
    'Sample data.'
)
assert CAPTION.startswith('Beta. ')
assert CAPTION.endswith('Sample data.')
assert CAPTION.count('Sample data.') == 1
assert CAPTION.count(PIN) == 1
assert CAPTION.count('“agent-device needs Node.js.”') == 1
assert CAPTION.count('Install cannot fix it') == 1
assert CAPTION.count('Check again') == 1
assert CAPTION.count('Continue stays available') == 1
assert CAPTION.count('Built in pull request #2023 (app main 1686ee8f3)') == 1
assert '<' not in CAPTION and '>' not in CAPTION

NOTE_STYLE = ('margin:0;color:var(--t2);font-size:12px;overflow-wrap:anywhere;'
              'line-height:1.4')

ROW_START = (
    '<div class="pb-row" style="flex:none;flex-wrap:wrap">'
    '<span class="pb-ri"><svg class="ic sm" aria-hidden="true">'
    '<use href="#i-wrench"/></svg></span>'
    '<div class="pb-rl"><b>agent-device</b>'
    '<small>Installs into Orbyn’s own folder</small></div>'
)
ROW_OLD = (
    ROW_START +
    '<div class="pb-rr" style="flex-basis:100%;padding-left:38px;flex-wrap:wrap">'
    '<span class="st warn"><i class="sd"></i>Missing</span>'
    '<span class="ghost" role="button" '
    'style="height:26px;padding:0 10px;font-size:12px;flex:none">Try again</span>'
    '</div></div>'
)
ROW_NEW = (
    ROW_START +
    '<div class="pb-rr" style="flex-basis:100%;padding-left:38px;flex-wrap:wrap">'
    '<span class="st err"><i class="sd"></i>Failed</span>'
    '</div></div>'
)
ALERT_OLD = (
    '<div role="alert" style="color:var(--red);font-size:12px">'
    'agent-device could not be installed. Try again.</div>'
)
INSTALL_NOTE_OLD = (
    '<p style="' + NOTE_STYLE + '">Install downloads agent-device 0.21.44 from the npm '
    'registry, checks it against a pinned hash, and unpacks it into Orbyn’s own folder. '
    'Nothing is run and nothing is added to your PATH.</p>'
)
NODE_NOTE = '<p style="%s">agent-device needs Node.js.</p>' % NOTE_STYLE
OPTIONAL_NOTE = (
    '<p style="%s">agent-device is optional: agents cannot use devices until it is '
    'installed.</p>' % NOTE_STYLE
)
READY_COUNT = (
    '<p style="%s" role="status">2 of 3 ready · agent-device is optional</p>'
    % NOTE_STYLE
)
BLOCK_OLD = ROW_OLD + ALERT_OLD + INSTALL_NOTE_OLD
BLOCK_NEW = ROW_NEW + NODE_NOTE
TAIL_OLD = BLOCK_OLD + OPTIONAL_NOTE + READY_COUNT
TAIL_NEW = BLOCK_NEW + OPTIONAL_NOTE + READY_COUNT

CHECK_AGAIN = (
    '<div class="pb-h" style="display:flex;align-items:flex-start;'
    'justify-content:space-between;gap:8px"><div style="min-width:0">'
    '<h4>Tools for the iOS Simulator</h4>'
    '<p>Orbyn checks what is installed. Required tools must be ready before a device '
    'can start.</p></div>'
    '<span class="ghost" role="button" '
    'style="height:26px;padding:0 10px;font-size:12px;flex:none">Check again</span>'
    '</div>'
)
FOOTER = (
    '<div class="pb-foot" style="justify-content:space-between">'
    '<span class="ghost" role="button" '
    'style="height:26px;padding:0 10px;font-size:12px;flex:none">'
    '<svg class="ic sm" aria-hidden="true"><use href="#i-left"/></svg>Back</span>'
    '<span class="btn" role="button" '
    'style="height:28px;padding:0 12px;font-size:12px;flex:none">Continue</span>'
    '</div>'
    '<div class="pb-foot"><span class="ghost" role="button" '
    'style="height:26px;padding:0 10px;font-size:12px">Back to devices</span></div>'
)
LINK = '<a href="#%s">%s</a>' % (SID, TITLE)

# Sanity checks on the strings built above.
assert PIN == 'Pass 238 (app origin/main bf6c67c97)'
assert ROW_OLD != ROW_NEW
assert '>Missing<' in ROW_OLD and '>Try again<' in ROW_OLD
assert '>Failed<' in ROW_NEW and 'role="button"' not in ROW_NEW
assert 'st err' in ROW_NEW and 'st warn' not in ROW_NEW
assert 'Installs into Orbyn’s own folder' in ROW_NEW
assert ALERT_OLD not in BLOCK_NEW
assert INSTALL_NOTE_OLD not in BLOCK_NEW
assert NODE_NOTE in BLOCK_NEW and NODE_NOTE not in BLOCK_OLD
assert BLOCK_OLD.count('Try again') == 2
assert BLOCK_NEW.count('Try again') == 0
assert BLOCK_NEW.count('role="button"') == 0
assert ROW_OLD.count('role="button"') == 1
assert ROW_NEW.count('role="button"') == 0
assert OPTIONAL_NOTE in TAIL_OLD and OPTIONAL_NOTE in TAIL_NEW
assert READY_COUNT in TAIL_OLD and READY_COUNT in TAIL_NEW
assert CHECK_AGAIN.count('Check again') == 1
assert FOOTER.count('>Back<') == 1 and FOOTER.count('>Continue<') == 1
assert LINK == ('<a href="#device-setup-node-missing">'
                'Device: setup, agent-device needs Node.js</a>')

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
assert os.path.realpath(READ1) != os.path.realpath(READ2), (
    'page 1 and page 2 are the same path')
assert os.path.exists(READ1), READ1
assert os.path.exists(READ2), READ2
if DRY:
    WRITE2 = None
elif OUT1 or OUT2:
    # Copies in, copies out; the artifacts are left alone. Page 1 is read only: the
    # --out-page1 copy is verified unchanged, never written.
    WRITE2 = os.path.abspath(OUT2) if OUT2 else None
else:
    WRITE2 = PAGE2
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


# ------------------------------------------------------------------------------------------------ page 1, read only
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
assert SOURCE in P1, SOURCE
assert SID not in P1, SID
assert page1_before.count(PIN) == 0, page1_before.count(PIN)
assert page1_before.count('Pass 238') == 0
assert P1[SOURCE].startswith(
    '<section id="device-setup-failed"><h2>Device: setup, agent-device could not be '
    'installed<span class="sbb-label">Beta</span></h2>'), 'wrong source frame'
assert P1[SOURCE].count('agent-device could not be installed') >= 2, SOURCE
assert imbalance(page1_before) == (0, 0), imbalance(page1_before)


def source_stage(sections, sid):
    sec = sections[sid]
    stage = sec[sec.index('<div class="stage">'):sec.rindex('</section>')]
    assert stage.startswith('<div class="stage">') and stage.endswith('</div>'), sid
    assert stage.count('<div class="stage">') == 1, sid
    assert stage.count(' id="') == 0, sid
    assert stage.count('<section') == 0, sid
    return stage


def build_new_section(page1_text):
    sections = page2.read_sections(page1_text)
    assert list(sections) == page1_ids, 'page 1 section order changed'
    stage_old = source_stage(sections, SOURCE)

    # The one changed region: the agent-device row and the notes directly under it.
    assert stage_old.count(TAIL_OLD) == 1, stage_old.count(TAIL_OLD)
    assert stage_old.count(BLOCK_OLD) == 1, stage_old.count(BLOCK_OLD)
    assert stage_old.count(ROW_OLD) == 1, stage_old.count(ROW_OLD)
    assert stage_old.count(ALERT_OLD) == 1, stage_old.count(ALERT_OLD)
    assert stage_old.count(INSTALL_NOTE_OLD) == 1, stage_old.count(INSTALL_NOTE_OLD)
    assert stage_old.count(CHECK_AGAIN) == 1, stage_old.count(CHECK_AGAIN)
    assert stage_old.count(FOOTER) == 1, stage_old.count(FOOTER)
    assert stage_old.index(CHECK_AGAIN) < stage_old.index(ROW_OLD) < stage_old.index(FOOTER)
    assert stage_old.count('agent-device is optional: agents cannot use devices until '
                           'it is installed.') == 1

    stage_new = sub1(stage_old, BLOCK_OLD, BLOCK_NEW,
                     'agent-device row and the notes under it')
    assert stage_new != stage_old
    assert stage_new.count(TAIL_NEW) == 1, stage_new.count(TAIL_NEW)
    assert stage_new.count(ROW_NEW) == 1, stage_new.count(ROW_NEW)
    assert stage_new.count(ROW_OLD) == 0
    assert stage_new.count(NODE_NOTE) == 1, stage_new.count(NODE_NOTE)
    assert stage_new.count(OPTIONAL_NOTE) == 1, stage_new.count(OPTIONAL_NOTE)
    assert stage_new.count(READY_COUNT) == 1, stage_new.count(READY_COUNT)
    assert stage_new.count(CHECK_AGAIN) == 1, stage_new.count(CHECK_AGAIN)
    assert stage_new.count(FOOTER) == 1, stage_new.count(FOOTER)
    assert stage_new.count('<span class="st err"><i class="sd"></i>Failed</span>') == 1
    assert stage_new.count('<span class="st warn">') == 0
    assert stage_new.count('Try again') == 0, 'a Try again button survived'
    assert stage_new.count('Show steps') == 0, 'a Show steps button appeared'
    assert stage_new.count('>Install<') == 0, 'an Install button appeared'
    assert ROW_NEW.count('role="button"') == 0, 'the agent-device row still has a button'
    assert stage_new.count('role="button"') == stage_old.count('role="button"') - 1, (
        'only the agent-device row lost its one button',
        stage_new.count('role="button"'), stage_old.count('role="button"'))
    assert stage_new.count('role="alert"') == 0, 'the red alert line survived'
    assert 'var(--red)' not in stage_new, 'a red failure line survived'
    assert 'could not be installed' not in stage_new
    assert 'Install downloads' not in stage_new
    assert 'Installs into Orbyn’s own folder' in stage_new
    assert stage_new.index('Installs into Orbyn’s own folder') < stage_new.index(NODE_NOTE)
    assert stage_new.index(NODE_NOTE) < stage_new.index(OPTIONAL_NOTE)
    assert stage_new.index(OPTIONAL_NOTE) < stage_new.index(READY_COUNT)
    assert stage_new.index(READY_COUNT) < stage_new.index(FOOTER)
    assert stage_new.index(CHECK_AGAIN) < stage_new.index(ROW_NEW)
    assert stage_new.count('<div class="pb-row"') == stage_old.count('<div class="pb-row"')
    assert stage_new.count('>Back<') == 1 and stage_new.count('>Continue<') == 1
    assert stage_new.count('>Back to devices<') == 2  # panel head and footer

    # Reversing the one replacement restores the source stage byte for byte.
    assert stage_new.replace(BLOCK_NEW, BLOCK_OLD, 1) == stage_old, (
        'the stage changed outside the agent-device row and its notes')
    stage_delta = (len(stage_new.encode('utf-8')) - len(stage_old.encode('utf-8')))
    expected_stage_delta = (len(BLOCK_NEW.encode('utf-8')) -
                            len(BLOCK_OLD.encode('utf-8')))
    assert stage_delta == expected_stage_delta, (stage_delta, expected_stage_delta)

    sec = ('<section id="%s"><h2>%s<span class="sbb-label">Beta</span></h2>'
           '<p>%s</p>%s</section>' % (SID, TITLE, CAPTION, stage_new))
    assert sec.startswith('<section id="%s"><h2>%s<span class="sbb-label">Beta</span>'
                          '</h2>' % (SID, TITLE)), SID
    assert sec.count(' id="') == 1 and sec.count('<section') == 1, SID
    assert sec.count('</section>') == 1 and sec.endswith('</section>'), SID
    assert re.findall(r'sbb-label">([^<]*)</span>', sec) == ['Beta'], SID
    assert sec.count(PIN) == 1, SID
    assert sec[sec.index('<p>') + 3:sec.index('</p>')] == CAPTION, SID
    assert sec.count(TITLE) == 1, (SID, 'the title is in the h2 only')
    assert imbalance(sec) == (0, 0), (SID, imbalance(sec))
    return stage_old, stage_new, sec


STAGE_OLD, STAGE_NEW, NEW_SECTION = build_new_section(page1_before)
assert NEW_SECTION.count(SID) == 1, (SID, 'id in the section tag only')
assert NEW_SECTION.count('<a href="#%s">' % SID) == 0, 'the TOC link is not in the section'
assert len(NEW_SECTION.encode('utf-8')) < PAGE2_GROWTH_LIMIT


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
assert len(P2_BEFORE) in (P2_SECTIONS_BEFORE, P2_SECTIONS_AFTER), len(P2_BEFORE)
assert len(set(P2_BEFORE)) == len(P2_BEFORE), 'page 2 section ids are not unique'
assert not set(P2_BEFORE) & set(P1), 'an id is on both pages'
GROUP_H = '<p class="group-h">%s</p>' % GROUP
assert page2_before.count(GROUP_H) == 1, page2_before.count(GROUP_H)
assert re.findall(r'<p class="group-h">(.*?)</p>', page2_before)[-1] == GROUP, (
    'Devices (continued) is not the last group')
assert page2_before.count('<p class="note">') == 1
nav_before = re.search(r'<nav class="toc".*?</nav>', page2_before, re.S).group(0)
assert page2_before.count('<a href="#') == len(P2_BEFORE)

APPLIED = page2_before.count(PIN) == 1
if APPLIED:
    # A second run: verify the finished page and write nothing at all.
    assert page2_before.count(PIN) == 1, page2_before.count(PIN)
    assert page2_before.count('Pass 238') == 1, page2_before.count('Pass 238')
    assert page2_before.count(SID) == 2, page2_before.count(SID)
    assert len(P2_BEFORE) == P2_SECTIONS_AFTER, len(P2_BEFORE)
    assert list(P2_BEFORE) == EXISTING + [SID], list(P2_BEFORE)
    assert page2_before.count('<a href="#') == P2_SECTIONS_AFTER
    assert page2_before.count(LINK) == 1, page2_before.count(LINK)
    assert P2_BEFORE[SID] == NEW_SECTION, SID
    assert P2_BEFORE[SID].count(PIN) == 1, SID
    assert re.findall(r'sbb-label">([^<]*)</span>', P2_BEFORE[SID]) == ['Beta'], SID
    for sid in EXISTING:
        assert sid in P2_BEFORE, sid
        assert P2_BEFORE[sid].count(PIN) == 0, sid
    assert page2_before.count(GROUP_H) == 1, page2_before.count(GROUP_H)
    assert page2_before.count('<p class="note">') == 1
    assert page2_before.count('device-setup-node-missing') == 2, (
        'the id should be in the section tag and the TOC link')
    assert page2_before.index(P2_BEFORE[EXISTING[-1]]) < page2_before.index(NEW_SECTION)
    assert page2_before.index(NEW_SECTION) + len(NEW_SECTION) == (
        page2_before.index('<p class="note">'))
    assert page1_before.count(SID) == 0 and page1_before.count(PIN) == 0
    with open(READ1, 'rb') as f:
        assert f.read() == page1_bytes, 'page 1 changed on a re-run'
    with open(READ2, 'rb') as f:
        assert f.read() == page2_bytes, 'page 2 changed on a re-run'
    assert os.path.getsize(READ1) == len(page1_bytes), 'page 1 size changed on a re-run'
    assert os.path.getsize(READ2) == len(page2_bytes), 'page 2 size changed on a re-run'
    assert imbalance(page2_before) == (0, 0), imbalance(page2_before)
    print('already applied')
    if DRY:
        print('dry run: nothing written')
    print('page 1 sections: %d (unchanged)' % P1_SECTIONS)
    print('page 1 bytes: %d (unchanged)' % len(page1_bytes))
    print('page 1 pin count: %d' % page1_before.count(PIN))
    print('page 1 sha256 before/after: %s / %s'
          % (page1_sha, sha256(open(READ1, 'rb').read())))
    print('page 2 sections: %d (unchanged)' % len(P2_BEFORE))
    print('page 2 new section: %s (count 1)' % SID)
    print('page 2 existing sections byte-identical: %d' % len(EXISTING))
    print('page 2 toc links: %d (unchanged)' % page2_before.count('<a href="#'))
    print('page 2 group: %s (count %d)' % (GROUP, page2_before.count(GROUP_H)))
    print('page 2 pin count: %d' % page2_before.count(PIN))
    print('page 2 bytes: %d (unchanged)' % len(page2_bytes))
    print('page 2 sha256 before/after: %s / %s'
          % (page2_sha_before, sha256(open(READ2, 'rb').read())))
    print('second run: both files byte-identical (nothing written)')
    sys.exit(0)

assert page2_before.count(PIN) == 0, page2_before.count(PIN)
assert page2_before.count('Pass 238') == 0, page2_before.count('Pass 238')
assert len(P2_BEFORE) == P2_SECTIONS_BEFORE, len(P2_BEFORE)
assert list(P2_BEFORE) == EXISTING, list(P2_BEFORE)
assert SID not in P2_BEFORE, SID
assert page2_before.count(SID) == 0, page2_before.count(SID)
assert page2_before.count(LINK) == 0, page2_before.count(LINK)
assert page2_before.count('<a href="#') == P2_SECTIONS_BEFORE
for sid in EXISTING:
    assert sid in P2_BEFORE, sid
assert EXISTING[-1] == 'device-input-android-type-refused', (
    'the last device frame changed')
assert page2_before.index(P2_BEFORE[EXISTING[-1]]) < page2_before.index('<p class="note">')
assert page2_before.index(P2_BEFORE[EXISTING[-1]]) + len(P2_BEFORE[EXISTING[-1]]) == (
    page2_before.index('<p class="note">')), 'the last device frame is not last'
assert page2_before.count('device-input-android-touch') == 2
assert page2_before.count('device-input-android-type') == 4  # two ids, two links
assert page2_before.count('device-input-android-type-refused') == 2
assert page2_before.count('<div class="stage">') == P2_SECTIONS_BEFORE

# The group already exists: add_group is a no-op, never a second heading.
page2_after = page2.add_group(GROUP, page2_before)
assert page2_after == page2_before, 'a group heading was added; it already exists'
assert page2_after.count(GROUP_H) == 1, page2_after.count(GROUP_H)
page2_after = page2.insert_section(page2_after, NEW_SECTION, None, TITLE)
assert page2_after != page2_before
assert page2_after.startswith(page2.SKELETON_HEAD)
assert page2_after.endswith(page2.SKELETON_TAIL)
assert not page2_after.endswith('\n')
assert page2_after.count('<!doctype html>') == 1
assert page2_after.count('</body></html>') == 1
assert page2_after.count(GROUP_H) == 1, page2_after.count(GROUP_H)
assert page2_after.count(PIN) == 1, page2_after.count(PIN)
assert page2_after.count('Pass 238') == 1
assert page2_after.count('<p class="note">') == 1
assert page2_after.count('<a href="#') == P2_SECTIONS_AFTER
assert page2_after.count(LINK) == 1, page2_after.count(LINK)
assert page2_after.count('<div class="stage">') == P2_SECTIONS_AFTER
assert imbalance(page2_after) == (0, 0), imbalance(page2_after)
P2_AFTER = page2.read_sections(page2_after)
assert len(P2_AFTER) == P2_SECTIONS_AFTER, len(P2_AFTER)
assert list(P2_AFTER) == EXISTING + [SID], list(P2_AFTER)
assert len(set(P2_AFTER)) == P2_SECTIONS_AFTER
assert not set(P2_AFTER) & set(P1), 'an id is on both pages'
for sid in EXISTING:
    assert P2_AFTER[sid] == P2_BEFORE[sid], sid
assert P2_AFTER[SID] == NEW_SECTION, SID
assert P2_AFTER[SID].count(PIN) == 1, SID
assert re.findall(r'sbb-label">([^<]*)</span>', P2_AFTER[SID]) == ['Beta'], SID
assert page2_after.count('<a href="#%s">' % SID) == 1, SID

# The TOC changed by exactly one link at the end; no existing link moved.
nav_after = re.search(r'<nav class="toc".*?</nav>', page2_after, re.S).group(0)
assert nav_before[:-len('</nav>')] + LINK + '</nav>' == nav_after, 'the TOC changed'
assert nav_after.count(LINK) == 1

# Placement: after the last device frame, immediately before the footer note.
last_existing = P2_BEFORE[EXISTING[-1]]
assert page2_after.index(last_existing) < page2_after.index(NEW_SECTION)
assert page2_after.index(NEW_SECTION) + len(NEW_SECTION) == (
    page2_after.index('<p class="note">')), 'the frame is not after the last device frame'
assert page2_after.index(NEW_SECTION) < page2_after.index('<p class="note">')

# Stripping the new section and its one TOC link gives the input byte for byte:
# no existing section, newline or whitespace moved.
stripped = page2_after.replace(NEW_SECTION, '', 1)
assert stripped != page2_after
stripped = stripped.replace(LINK, '', 1)
assert stripped == page2_before, 'page 2 changed beyond the new section and TOC link'
head = page2_before[:page2_before.index('<nav class="toc"')]
foot = page2_before[page2_before.index('<p class="note">'):]
assert page2_after.startswith(head), 'page 2 head changed'
assert page2_after.endswith(foot), 'page 2 footer changed'
assert page2_before.count('\r') == page2_after.count('\r'), 'carriage returns changed'
assert page2_before.endswith('\n') == page2_after.endswith('\n')
assert page2_before.count('<title>Orbyn Engineer Designs 2</title>') == 1
assert page2_after.count('<title>Orbyn Engineer Designs 2</title>') == 1

page2_after_bytes = page2_after.encode('utf-8')
page2_after_len = len(page2_after_bytes)
expected_p2_delta = (len(NEW_SECTION.encode('utf-8')) + len(LINK.encode('utf-8')))
page2_delta = page2_after_len - len(page2_bytes)
assert page2_delta == expected_p2_delta, (page2_delta, expected_p2_delta)
assert 0 < page2_delta < PAGE2_GROWTH_LIMIT, (page2_delta, PAGE2_GROWTH_LIMIT)
assert page2_after_len < PAGE2_HARD_LIMIT, (page2_after_len, PAGE2_HARD_LIMIT)
page2_after_sha = sha256(page2_after_bytes)

# Page 1 is only read: the edit above is for page 2 alone.
page1_after = page1_before
page1_after_bytes = page1_bytes
assert page1_after == page1_before
assert page1_after_bytes == page1_bytes
assert sha256(page1_after_bytes) == page1_sha
assert section_ids(page1_after) == page1_ids
assert page1_after.count(PIN) == 0
assert page1_after.count(SID) == 0
assert imbalance(page1_after) == (0, 0), imbalance(page1_after)


def report(applied_note=None):
    p1_len = len(page1_after_bytes)
    p2_len = len(page2_after_bytes)
    print('page 1 sections: %d (unchanged)' % P1_SECTIONS)
    print('page 1 bytes: %d (unchanged)' % p1_len)
    print('page 1 sha256 before/after: %s / %s'
          % (page1_sha, sha256(page1_after_bytes)))
    print('page 1 pin count: %d -> %d' % (page1_before.count(PIN),
                                          page1_after.count(PIN)))
    print('page 2 sections: %d -> %d' % (P2_SECTIONS_BEFORE,
                                         len(page2.read_sections(page2_after))))
    print('page 2 sections added: 1 (%s)' % SID)
    print('page 2 existing sections byte-identical: %d' % len(EXISTING))
    print('page 2 toc links: %d -> %d (added 1)'
          % (page2_before.count('<a href="#'), page2_after.count('<a href="#')))
    print('page 2 group: %s (count %d; existing, no heading added)'
          % (GROUP, page2_after.count(GROUP_H)))
    print('page 2 pin count: %d -> %d' % (page2_before.count(PIN),
                                          page2_after.count(PIN)))
    print('page 2 new section bytes: %d' % len(NEW_SECTION.encode('utf-8')))
    print('page 2 bytes: %d -> %d (delta %+d; limit +%d)'
          % (len(page2_bytes), p2_len, p2_len - len(page2_bytes), PAGE2_GROWTH_LIMIT))
    print('page 2 sha256 before: %s' % page2_sha_before)
    print('page 2 sha256 after:  %s' % page2_after_sha)
    print('page 2 title: %s' % TITLE)
    if applied_note:
        print(applied_note)


# ------------------------------------------------------------------------------------------------ write
if DRY:
    print('dry run: nothing written')
elif OUT1 or OUT2:
    if OUT1:
        print('page 1 copy unchanged: %s (page 1 is never written)' % READ1)
    if WRITE2:
        write_text(WRITE2, page2_after)
        print('page 2 copy updated: %s' % WRITE2)
    else:
        print('no page-2 output named: nothing written')
else:
    write_text(WRITE2, page2_after)
    print('page 2 updated: %s' % WRITE2)

with open(READ1, 'rb') as f:
    assert f.read() == page1_after_bytes, 'page 1 changed'
if WRITE2:
    with open(WRITE2, 'rb') as f:
        assert f.read() == page2_after_bytes, 'page 2 did not write back byte for byte'
    assert sha256(open(WRITE2, 'rb').read()) == page2_after_sha
else:
    with open(READ2, 'rb') as f:
        assert f.read() == page2_bytes, 'page 2 changed without being written'

report(None)
print('page 1 sha256 after: %s' % page1_sha)
print('page 2 sha256 after: %s' % page2_after_sha)
