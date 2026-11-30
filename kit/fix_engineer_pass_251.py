#!/usr/bin/env python3
"""Engineer, pass 251: one page-2 frame for Settings: a host change failed.

Page 1 (artifacts/engineer-designs.html) is read only and must stay byte-identical:
its section host-picker-off is the Settings > Source control drawer (the Hosts
header with Rescan, the GitHub Signed in row and the GitLab Off row with Turn on),
and its section issues-list-failed-github supplies the built failure banner: the
alert icon #i-alert in var(--red) and one text run.

Page 2 (artifacts/engineer-designs-2.html), one new Beta section:

  host-picker-change-failed
                      the host-picker-off stage with exactly one addition:
                      directly under the Hosts header row and above the host
                      table, the failure banner "Couldn’t change that host. The
                      service did not answer." It is a .banner with role alert,
                      the #i-alert icon in var(--red), the text as one run and no
                      bold. Every host row is kept as in host-picker-off. The
                      section goes in the existing page-2 group "Settings" after
                      its last section, host-picker-sign-out, with one new TOC
                      link. Page 2 goes from 25 sections to 26.

The pin "Pass 251 (app origin/main fc102cccd)" is once, in the one new caption.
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

PIN = 'Pass 251 (app origin/main fc102cccd)'
SID = 'host-picker-change-failed'
TITLE = 'Settings: a host change failed'
LABEL = 'Beta'
GROUP = 'Settings'
GROUP_LAST = 'host-picker-sign-out'
GROUP_NEXT = 'Issues'
SOURCE_STAGE = 'host-picker-off'
SOURCE_BANNER = 'issues-list-failed-github'

CAPTION = (
    'Beta. When turning a host off or on fails, one line sits under the Hosts '
    'header, above the list: “Couldn’t change that host.” followed by the service’s '
    'own reason (here “The service did not answer.”, a sample). It is an alert, it '
    'stays until the next change or Rescan, and the row keeps the state it had, so '
    'nothing looks half done. The same banner style is used for the offline line. '
    'Built in pull request #2056 (app main fd4f428e7). ' + PIN + '.'
)

FAILURE = 'Couldn’t change that host. The service did not answer.'
# The built line is a p.banner with role alert and one text run. The design's
# .banner (as in issues-list-failed-github) adds the #i-alert icon in red and
# keeps the sentence unbroken and unbolded, so it reuses that structure.
BANNER_OPEN = '<div class="banner" role="alert" style="margin:0 0 8px">'
BANNER_ICON = ('<svg class="ic sm" aria-hidden="true" style="color:var(--red)">'
               '<use href="#i-alert"/></svg>')
BANNER = BANNER_OPEN + BANNER_ICON + '<div>%s</div></div>' % FAILURE
FAILURE_RUN = '<div>%s</div>' % FAILURE

HOSTS_HEADER = (
    '<div style="display:flex;align-items:center;padding:16px 0 8px">'
    '<span class="grp" style="padding:0;flex:1">Hosts</span>'
    '<span class="ghost sm"><svg class="ic sm" aria-hidden="true">'
    '<use href="#i-refresh"/></svg> Rescan</span></div>'
)
TABLE_OPEN = '<div class="tbl">'

SOURCE_BANNER_OPEN = (
    '<div class="banner" style="display:flex;justify-content:space-between;'
    'margin:10px 0 4px;border-radius:10px" role="status">'
)

GROUP_H = '<p class="group-h">%s</p>' % GROUP
NEXT_GROUP_H = '<p class="group-h">%s</p>' % GROUP_NEXT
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
    'device-tools-appearance-android',
    'new-thread-naming-branch',
    'multirepo-pr-watch-read-failed',
    'host-picker-sign-out',
    'issues-list-failed-all',
    'issues-list-failed-all-several',
    'issues-list-failed-filtered',
    'issues-list-failed-narrow',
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
    'Issues',
]
P1_SECTIONS = 1733
P2_SECTIONS_BEFORE = 25
P2_SECTIONS_AFTER = 26
PAGE2_GROWTH_LIMIT = 16_000
PAGE1_HARD_LIMIT = 16_777_216
PAGE2_HARD_LIMIT = 1_000_000

# ------------------------------------------------------------------------------------------------ constants
assert PIN == 'Pass 251 (app origin/main fc102cccd)'
assert PIN.count('fc102cccd') == 1 and PIN.endswith(')') and not PIN.endswith('.')
assert PIN.count('Pass') == 1

assert SID == 'host-picker-change-failed'
assert TITLE == 'Settings: a host change failed'
assert '<' not in TITLE and '>' not in TITLE
assert LABEL == 'Beta'
assert GROUP == 'Settings' and GROUP in EXISTING_GROUPS
assert GROUP_LAST == 'host-picker-sign-out'
assert GROUP_NEXT == 'Issues' and GROUP_NEXT in EXISTING_GROUPS
assert GROUP_LAST in EXISTING
assert EXISTING.index(GROUP_LAST) == 20, EXISTING.index(GROUP_LAST)
assert EXISTING[EXISTING.index(GROUP_LAST) + 1] == 'issues-list-failed-all'
assert EXISTING_GROUPS.index(GROUP) == 7
assert EXISTING_GROUPS.index(GROUP_NEXT) == 8
assert EXISTING_GROUPS.index(GROUP) + 1 == EXISTING_GROUPS.index(GROUP_NEXT)

assert CAPTION.startswith('Beta. When turning a host off or on fails, ')
assert CAPTION.endswith(' ' + PIN + '.')
assert CAPTION.count(PIN) == 1
assert CAPTION.count('Beta.') == 1
assert CAPTION.count('Couldn’t change that host.') == 1
assert CAPTION.count('The service did not answer.') == 1
assert CAPTION.count('The same banner style is used for the offline line.') == 1
assert CAPTION.count('Built in pull request #2056 (app main fd4f428e7).') == 1
assert CAPTION.count('Pass 251') == 1
assert CAPTION.count('Pass 250') == 0
assert '<' not in CAPTION and '>' not in CAPTION
assert len(CAPTION.encode('utf-8')) == 484, len(CAPTION.encode('utf-8'))

assert FAILURE == 'Couldn’t change that host. The service did not answer.'
assert FAILURE.count('\u2019') == 1
assert "'" not in FAILURE
assert BANNER_OPEN == '<div class="banner" role="alert" style="margin:0 0 8px">'
assert BANNER_ICON == ('<svg class="ic sm" aria-hidden="true" style="color:var(--red)">'
                       '<use href="#i-alert"/></svg>')
assert BANNER == (BANNER_OPEN + BANNER_ICON
                  + '<div>Couldn’t change that host. The service did not answer.</div>'
                  + '</div>')
assert BANNER.count(FAILURE) == 1
assert BANNER.count(FAILURE_RUN) == 1
assert BANNER.count('href="#i-alert"') == 1
assert BANNER.count('role="alert"') == 1
assert BANNER.count('class="banner"') == 1
assert BANNER.count('<b') == 0 and BANNER.count('<strong') == 0
assert BANNER.count('font-weight') == 0
assert BANNER.count('display:flex') == 0
assert FAILURE_RUN in BANNER
assert BANNER.index(BANNER_ICON) < BANNER.index(FAILURE_RUN)

assert HOSTS_HEADER.count('Hosts') == 1
assert HOSTS_HEADER.count('Rescan') == 1
assert HOSTS_HEADER.count('<use href="#i-refresh"/>') == 1
assert HOSTS_HEADER.count('display:flex') == 1
assert HOSTS_HEADER.endswith('</div>')
assert TABLE_OPEN == '<div class="tbl">'

assert SOURCE_BANNER_OPEN.startswith('<div class="banner" ')
assert SOURCE_BANNER_OPEN.count('role="status"') == 1
assert SOURCE_BANNER_OPEN.count('border-radius:10px') == 1
assert 'role="alert"' not in SOURCE_BANNER_OPEN

assert GROUP_H == '<p class="group-h">Settings</p>'
assert NEXT_GROUP_H == '<p class="group-h">Issues</p>'
assert LINK == ('<a href="#host-picker-change-failed">'
                'Settings: a host change failed</a>')
assert LINK.count('<a href="#') == 1 and LINK.count('</a>') == 1
assert 'Beta' not in LINK and 'Planned' not in LINK

assert len(EXISTING) == P2_SECTIONS_BEFORE
assert len(set(EXISTING)) == P2_SECTIONS_BEFORE
assert len(EXISTING_GROUPS) == 9
assert SID not in EXISTING
assert P2_SECTIONS_AFTER == P2_SECTIONS_BEFORE + 1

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

OFF_SEC = section_of(P1, SOURCE_STAGE, 'page 1')
BANNER_SEC = section_of(P1, SOURCE_BANNER, 'page 1')
OFF_CAP = caption_of(OFF_SEC)
BANNER_CAP = caption_of(BANNER_SEC)
OFF_STAGE = source_stage(OFF_SEC, SOURCE_STAGE)

# The stage this page-2 frame copies: the Source control drawer with its Hosts
# header, Rescan, two host rows, and GitLab Off with Turn on.
need(OFF_STAGE, HOSTS_HEADER, 'Hosts header', 'page 1', SOURCE_STAGE, OFF_CAP)
need(OFF_STAGE, '<span class="grp" style="padding:0;flex:1">Hosts</span>',
     'Hosts label', 'page 1', SOURCE_STAGE, OFF_CAP)
need(OFF_STAGE, ' Rescan</span>', 'Rescan button', 'page 1', SOURCE_STAGE, OFF_CAP)
need(OFF_STAGE, TABLE_OPEN, 'host table', 'page 1', SOURCE_STAGE, OFF_CAP)
need(OFF_STAGE, '<div class="tr"', 'host rows', 'page 1', SOURCE_STAGE, OFF_CAP,
     want=2)
need(OFF_STAGE, 'aria-label="More for GitHub"', 'GitHub More button', 'page 1',
     SOURCE_STAGE, OFF_CAP)
need(OFF_STAGE, 'sam-arden', 'GitHub account', 'page 1', SOURCE_STAGE, OFF_CAP)
need(OFF_STAGE, 'Signed in', 'GitHub status', 'page 1', SOURCE_STAGE, OFF_CAP)
need(OFF_STAGE, '<div class="pc-off">', 'Off row wrapper', 'page 1',
     SOURCE_STAGE, OFF_CAP)
need(OFF_STAGE, '<b style="font-weight:500;color:var(--t2)">GitLab</b>',
     'GitLab Off name', 'page 1', SOURCE_STAGE, OFF_CAP)
need(OFF_STAGE, '>Off<', 'Off status', 'page 1', SOURCE_STAGE, OFF_CAP)
need(OFF_STAGE, '>Turn on</span>', 'Turn on button', 'page 1',
     SOURCE_STAGE, OFF_CAP)
assert OFF_STAGE.count('<div class="tbl">') == 1
assert OFF_STAGE.index(TABLE_OPEN) == OFF_STAGE.index(HOSTS_HEADER) + len(HOSTS_HEADER)
assert OFF_STAGE.count('role="alert"') == 0
assert 'couldn’t change that host' not in OFF_STAGE.lower()

# The existing failure banner this one is modelled on: .banner, #i-alert in red.
need(BANNER_SEC, SOURCE_BANNER_OPEN, 'existing failure banner', 'page 1',
     SOURCE_BANNER, BANNER_CAP)
need(BANNER_SEC, BANNER_ICON, 'existing alert icon in red', 'page 1',
     SOURCE_BANNER, BANNER_CAP)
need(BANNER_SEC, '<b style="font-weight:500">GitHub can’t be reached:</b>',
     'existing banner label', 'page 1', SOURCE_BANNER, BANNER_CAP)
assert 'role="status"' in BANNER_SEC

BANNER_CSS = ('.banner{display:flex;align-items:center;gap:12px;padding:10px 14px;'
              'border-radius:14px;background:var(--raise);color:var(--t1);'
              'font-size:12.5px}')
need(page1_before, BANNER_CSS, 'banner style', 'page 1', SOURCE_BANNER, BANNER_CAP)
assert page1_before.count(BANNER_CSS) == 1

# ------------------------------------------------------------------------------------------------ build the one stage
# The banner sits directly under the Hosts header and above the host table. It is
# the existing .banner structure (icon plus one text run), with the alert role and
# the alert icon in red; nothing else in the stage changes.
HEADER_AT = OFF_STAGE.index(HOSTS_HEADER)
TABLE_AT = OFF_STAGE.index(TABLE_OPEN, HEADER_AT)
assert TABLE_AT == HEADER_AT + len(HOSTS_HEADER), 'the Hosts header is not above the table'
NEW_STAGE = OFF_STAGE[:TABLE_AT] + BANNER + OFF_STAGE[TABLE_AT:]
assert NEW_STAGE == OFF_STAGE.replace(HOSTS_HEADER, HOSTS_HEADER + BANNER, 1)
assert len(NEW_STAGE) == len(OFF_STAGE) + len(BANNER)

# Undo the one insertion: nothing else in the host-picker-off frame changed.
REVERSED = sub1(NEW_STAGE, BANNER, '', 'reverse the banner')
assert REVERSED == OFF_STAGE, 'the stage changed beyond the one banner'
assert REVERSED.count(HOSTS_HEADER) == 1
assert REVERSED.count('<div class="tr"') == 2
assert REVERSED.count('>Turn on</span>') == 1
assert REVERSED.count('>Off<') == 1

assert NEW_STAGE.startswith('<div class="stage">') and NEW_STAGE.endswith('</div>')
assert NEW_STAGE.count('<div class="stage">') == 1
assert NEW_STAGE.count(' id="') == 0, 'the copied stage introduces an id'
assert NEW_STAGE.count(HOSTS_HEADER) == 1
assert NEW_STAGE.count(BANNER) == 1
assert NEW_STAGE.count(TABLE_OPEN) == 1
assert NEW_STAGE.count('<div class="tr"') == 2
assert NEW_STAGE.count('role="alert"') == 1
assert NEW_STAGE.count('class="banner"') == 1
assert NEW_STAGE.count('href="#i-alert"') == 1
assert NEW_STAGE.count(FAILURE) == 1
assert NEW_STAGE.count(FAILURE_RUN) == 1
assert NEW_STAGE.count('>Off<') == 1
assert NEW_STAGE.count('>Turn on</span>') == 1
assert NEW_STAGE.count('aria-label="More for GitHub"') == 1
assert NEW_STAGE.count('Signed in') == 1
assert NEW_STAGE.count('sam-arden') == 1
assert NEW_STAGE.count('The service did not answer.') == 1
assert NEW_STAGE.count('font-weight:500">GitHub can’t be reached:') == 0
assert NEW_STAGE.index(HOSTS_HEADER) + len(HOSTS_HEADER) == NEW_STAGE.index(BANNER)
assert NEW_STAGE.index(BANNER) + len(BANNER) == NEW_STAGE.index(TABLE_OPEN)
assert NEW_STAGE.index(BANNER) < NEW_STAGE.index('aria-label="More for GitHub"')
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
assert NEW_SECTION.count(FAILURE) == 1
assert NEW_SECTION.count(BANNER) == 1
assert NEW_SECTION.count('role="alert"') == 1
assert NEW_SECTION.count('#i-alert') == 1
assert NEW_SECTION.count('Turn on') == 1
assert NEW_SECTION.count('font-weight:500">Couldn’t') == 0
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
assert page2_before.count(BANNER_CSS) == 1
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
assert page2_before.count(NEXT_GROUP_H) == 1
APPLIED = SID in P2_BEFORE
if APPLIED:
    assert (page2_before.index(P2_BEFORE[GROUP_LAST])
            + len(P2_BEFORE[GROUP_LAST]) == page2_before.index(NEW_SECTION)), (
        'host-picker-sign-out is not followed by the new section')
else:
    assert (page2_before.index(P2_BEFORE[GROUP_LAST])
            + len(P2_BEFORE[GROUP_LAST]) == page2_before.index(NEXT_GROUP_H)), (
        'host-picker-sign-out is not the Settings group\'s last section')
for gsid in ('host-picker-sign-out', 'issues-list-failed-all',
             'issues-list-failed-all-several', 'issues-list-failed-filtered',
             'issues-list-failed-narrow'):
    assert gsid in P2_BEFORE, gsid
assert page2_before.index(NEXT_GROUP_H) < page2_before.index(
    P2_BEFORE['issues-list-failed-all'])
print('page 2 group for the new section: %s (existing)' % GROUP)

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
    assert (page2_before.index(NEW_SECTION) + len(NEW_SECTION)
            == page2_before.index(NEXT_GROUP_H))
    for ident in NEW_IDS:
        assert page2_before.count('id="%s"' % ident) == 1, ident
    assert imbalance(page2_before) == (0, 0), imbalance(page2_before)

    # Page 1 is read only: it stays byte-identical and carries no pass-251 pin.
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
assert page2_after.index(NEW_SECTION) < page2_after.index(NOTE_OPEN)

NAV_AFTER = re.search(r'<nav class="toc".*?</nav>', page2_after, re.S).group(0)
SIBLING = re.search(r'<a href="#%s">[^<]*</a>' % re.escape(GROUP_LAST), NAV_BEFORE)
assert SIBLING, GROUP_LAST
NAV_EXPECTED = (NAV_BEFORE[:SIBLING.end()] + LINK + NAV_BEFORE[SIBLING.end():])
assert NAV_AFTER == NAV_EXPECTED, 'the TOC changed beyond the one new link'
assert NAV_AFTER.count('<a href="#') == P2_SECTIONS_AFTER
assert page2_after.count('<a href="#%s">' % SID) == 1
assert 'Beta' not in LINK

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
print('page 2 new section stage: page-1 %s frame with one failure banner above the host table'
      % SOURCE_STAGE)
print('page 2 new section alert icon: #i-alert in var(--red), text one run, no bold')
print('page 1 unchanged: %s' % sha256(open(READ1, 'rb').read()))
print('page 2 sha256 after: %s' % page2_after_sha)
