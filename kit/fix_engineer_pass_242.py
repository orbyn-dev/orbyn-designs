#!/usr/bin/env python3
"""Engineer, pass 242: one page-2 frame for a repository whose pull requests could not be read.

Page 1 (artifacts/engineer-designs.html) is read only. Its section
multirepo-pr-watch-planned supplies the stage; page 1 is asserted byte-identical
before and after (sha256, 1,733 sections, size and bytes).

Page 2 (artifacts/engineer-designs-2.html), using kit/page2.py the way pass 235 does:
  group "Multiple repositories" (created: no existing page-2 group heading fits
  multi-repo pull requests)
    multirepo-pr-watch-read-failed  the page-1 stage with the header chip PR 2 ->
                                    PR 1, the popover head "2 linked pull requests"
                                    -> "1 linked pull request", the second row
                                    (#31, orbyn-planner) removed, and one muted
                                    status line with a plain Retry directly under
                                    the row, above Link a pull request...
The section is Planned; the caption names the pin and ends "Sample data."

The pin "Pass 242 (app origin/main 54d124091)" is once, in the one new caption. A
second run prints "already applied" and writes nothing. Every count is asserted:
page 2's 18 existing sections are byte-identical, exactly one section, one TOC link
and one group heading are added, page 2 grows by less than 16,000 bytes, and page 1
is unchanged. All existing newlines and whitespace are untouched.

--out-page1 PATH / --out-page2 PATH read and write those copies (the artifact is not
touched); --dry-run exercises every assertion and writes nothing at all. Page 1 is
only written when --out-page1 is given, and then with its original bytes.
"""
import hashlib
import os
import re
import sys
from html.parser import HTMLParser

import page2

PIN = 'Pass 242 (app origin/main 54d124091)'
SID = 'multirepo-pr-watch-read-failed'
TITLE = "Thread header: one repository's pull requests could not be read"
SOURCE = 'multirepo-pr-watch-planned'
GROUP = 'Multiple repositories'
LABEL = 'Planned'

CAPTION = (
    'Planned. The header’s pull request list reads each of the thread’s repositories on its own. '
    'When one read fails, the rows of the others stay, the chip counts only what was read, and '
    'one muted line at the foot of the list says which repository could not be read, with a plain '
    'Retry that reads that repository again. Nothing else changes: Watch and Open work on the rows '
    'that are there. A repository with no pull request adds no rows and no line. ' + PIN + '. '
    'Sample data.'
)

STATUS_LINE = (
    '<p class="t3" role="status" style="margin:6px 10px 0;font-size:12px;line-height:1.4">'
    'Couldn’t read orbyn-planner’s pull requests. '
    '<span class="ghost" role="button" style="height:24px;padding:0 8px;font-size:12px;'
    'display:inline-flex;align-items:center">Retry</span></p>'
)

CHIP_OLD = 'PR 2<span class="d red">'
CHIP_NEW = 'PR 1<span class="d red">'
POPOVER_OPEN = '<div class="prpop" role="dialog" aria-label="Pull requests"'
POPOVER_HEAD_OLD = '<div class="ph0">2 linked pull requests</div>'
POPOVER_HEAD_NEW = '<div class="ph0">1 linked pull request</div>'
ROW31_OPEN = '<div class="prr" role="link" tabindex="0" aria-label="#31 Add the feed time zone">'
LINK_ROW_OPEN = '<div role="button" tabindex="0" aria-label="Link a pull request"'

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
]
EXISTING_GROUPS = [
    'Settings · Maintenance (continued)',
    'Editor: the comment peek card',
    'Add a project: icon and publish at creation',
    'Issues (continued)',
    'Devices (continued)',
    'New thread (continued)',
]
P1_SECTIONS = 1733
P2_SECTIONS_BEFORE = 18
P2_SECTIONS_AFTER = 19
PAGE2_GROWTH_LIMIT = 16_000
PAGE1_HARD_LIMIT = 16_777_216
PAGE2_HARD_LIMIT = 1_000_000

# ------------------------------------------------------------------------------------------------ constants
assert PIN == 'Pass 242 (app origin/main 54d124091)'
assert PIN.count('54d124091') == 1 and PIN.endswith(')') and not PIN.endswith('.')
assert TITLE == 'Thread header: one repository\'s pull requests could not be read'
assert TITLE.count("'") == 1 and '’' not in TITLE
assert '<' not in TITLE and '>' not in TITLE
assert CAPTION.startswith('Planned. The header’s pull request list ')
assert CAPTION.endswith(' ' + PIN + '. Sample data.')
assert CAPTION.count(PIN) == 1
assert CAPTION.count('Sample data.') == 1
assert CAPTION.count('Planned.') == 1
assert 'header’s' in CAPTION and 'thread’s' in CAPTION
assert 'Couldn’t' not in CAPTION
assert '<' not in CAPTION and '>' not in CAPTION
assert STATUS_LINE.startswith('<p class="t3" role="status" ')
assert STATUS_LINE.endswith('</p>')
assert STATUS_LINE.count('class="ghost"') == 1
assert STATUS_LINE.count('role="button"') == 1
assert STATUS_LINE.count('Retry') == 1
assert 'Couldn’t read orbyn-planner’s pull requests.' in STATUS_LINE
assert CHIP_OLD != CHIP_NEW and CHIP_OLD.count('PR 2') == 1 and CHIP_NEW.count('PR 1') == 1
assert POPOVER_HEAD_OLD.endswith('</div>') and POPOVER_HEAD_NEW.endswith('</div>')
assert POPOVER_HEAD_OLD != POPOVER_HEAD_NEW
assert len(EXISTING) == P2_SECTIONS_BEFORE
assert len(set(EXISTING)) == P2_SECTIONS_BEFORE
assert len(EXISTING_GROUPS) == 6
assert not any('pull' in g.lower() or 'repo' in g.lower() for g in EXISTING_GROUPS)
assert GROUP not in EXISTING_GROUPS
GROUP_H = '<p class="group-h">%s</p>' % GROUP
GROUP_ADD = GROUP_H + '\n  '
LINK = '<a href="#%s">%s</a>' % (SID, TITLE)
assert GROUP_ADD == '<p class="group-h">Multiple repositories</p>\n  '
assert LINK.count('<a href="#') == 1 and LINK.count('</a>') == 1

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


def source_stage(sections, sid):
    assert sid in sections, sid
    sec = sections[sid]
    assert sec.count('<div class="stage">') == 1, sid
    at = sec.index('<div class="stage">')
    stage = sec[at:sec.rindex('</section>')]
    assert stage.startswith('<div class="stage">') and stage.endswith('</div>'), sid
    assert stage.count('<div class="stage">') == 1, sid
    assert stage.count(' id="') == 0, sid
    assert stage.count('<section') == 0, sid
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
assert len(page1_ids) == P1_SECTIONS, len(page1_ids)
assert len(set(page1_ids)) == P1_SECTIONS, 'page 1 section ids are not unique'
assert page1_before.count('<section id=') == P1_SECTIONS
assert page1_before.count('</section>') == P1_SECTIONS
assert page1_before.count(PIN) == 0, page1_before.count(PIN)
assert len(page1_bytes) < PAGE1_HARD_LIMIT, len(page1_bytes)
P1 = page2.read_sections(page1_before)
assert list(P1) == page1_ids, 'page 1 sections are not in document order'
assert SOURCE in P1, SOURCE
assert SID not in P1, SID
assert imbalance(page1_before) == (0, 0), imbalance(page1_before)

# The ghost class is the page's plain-button style; the status line uses it.
assert '.ghost{display:inline-flex' in page1_before, 'ghost CSS is missing'
assert page1_before.count('class="ghost"') > 0, 'ghost is not used on page 1'
assert page1_before.count('<span class="ghost" role="button"') > 0, 'ghost plain buttons'

# ------------------------------------------------------------------------------------------------ build the one stage
SOURCE_STAGE = source_stage(P1, SOURCE)
assert SOURCE_STAGE.count('PR 2') == 1, SOURCE_STAGE.count('PR 2')
assert SOURCE_STAGE.index(CHIP_OLD) < SOURCE_STAGE.index(POPOVER_OPEN), 'chip is not in the header'
assert SOURCE_STAGE.count(POPOVER_OPEN) == 1
assert SOURCE_STAGE.count(POPOVER_HEAD_OLD) == 1
assert SOURCE_STAGE.count(ROW31_OPEN) == 1
assert SOURCE_STAGE.count(LINK_ROW_OPEN) == 1
assert SOURCE_STAGE.index(ROW31_OPEN) < SOURCE_STAGE.index(LINK_ROW_OPEN)
assert SOURCE_STAGE.index('1 of 4 checks failed') < SOURCE_STAGE.index(ROW31_OPEN)
assert SOURCE_STAGE.count('aria-label="#142 Return to the page people came from"') == 1
assert SOURCE_STAGE.count('orbyn-engineering · fix/login') == 1
assert SOURCE_STAGE.count('orbyn-planner · fix/login') == 1
assert SOURCE_STAGE.count('2 linked pull requests') == 1
assert SOURCE_STAGE.count('2 of 4 checks failed') == 0


def build_stage(src):
    """Change only the chip and the open popover; return the stage and the removed row."""
    out = sub1(src, CHIP_OLD, CHIP_NEW, 'header chip PR 2 -> PR 1')
    out = sub1(out, POPOVER_HEAD_OLD, POPOVER_HEAD_NEW, 'popover head')
    start = out.index(ROW31_OPEN)
    end = out.index(LINK_ROW_OPEN)
    row31 = out[start:end]
    assert row31.startswith(ROW31_OPEN) and row31.endswith('</div>'), row31[-80:]
    assert row31.count('<div') == 1 and row31.count('</div>') == 1, row31.count('<div')
    assert row31.count('aria-label="#31 Add the feed time zone"') == 1
    assert 'orbyn-planner · fix/login' in row31
    assert 'aria-label="#142 Return to the page people came from"' not in row31
    assert out.count(STATUS_LINE) == 0
    out = out[:start] + STATUS_LINE + out[end:]
    assert out.count(ROW31_OPEN) == 0
    assert out.count('#31 Add the feed time zone') == 0
    assert out.count('PR 2') == 0
    assert out.count('2 linked pull requests') == 0
    assert out.count(CHIP_NEW) == 1
    assert out.count(POPOVER_HEAD_NEW) == 1
    assert out.count(STATUS_LINE) == 1
    assert out.count('Retry') == 1
    assert out.count('#142 Return to the page people came from') == 1
    assert out.count('1 of 4 checks failed') == 1
    assert out.count('orbyn-engineering · fix/login') == 1
    assert out.count('orbyn-planner · fix/login') == 0
    assert out.count('aria-label="Pull requests"') == 2  # header chip and open popover
    return out, row31


def reverse_stage(stage, row31):
    """Undo build_stage; proves nothing else in the stage changed."""
    out = sub1(stage, CHIP_NEW, CHIP_OLD, 'reverse chip')
    out = sub1(out, POPOVER_HEAD_NEW, POPOVER_HEAD_OLD, 'reverse popover head')
    out = sub1(out, STATUS_LINE, '', 'reverse status line')
    at = out.index(LINK_ROW_OPEN)
    out = out[:at] + row31 + out[at:]
    assert out.count(ROW31_OPEN) == 1
    return out


NEW_STAGE, ROW31 = build_stage(SOURCE_STAGE)
assert reverse_stage(NEW_STAGE, ROW31) == SOURCE_STAGE, 'the stage changed beyond chip, popover and row 31'
assert imbalance(NEW_STAGE) == (0, 0), imbalance(NEW_STAGE)
assert len(NEW_STAGE) == (len(SOURCE_STAGE) - len(ROW31) + len(STATUS_LINE)
                          - len(POPOVER_HEAD_OLD) + len(POPOVER_HEAD_NEW)), (
    len(SOURCE_STAGE), len(NEW_STAGE), len(ROW31), len(STATUS_LINE))

NEW_SECTION = (
    '<section id="%s"><h2>%s<span class="sbb-label">%s</span></h2>'
    '<p>%s</p>%s</section>' % (SID, TITLE, LABEL, CAPTION, NEW_STAGE)
)
assert NEW_SECTION.startswith('<section id="%s"><h2>%s<span class="sbb-label">%s</span></h2>'
                              % (SID, TITLE, LABEL))
assert NEW_SECTION.endswith('</section>')
assert NEW_SECTION.count(' id="') == 1 and NEW_SECTION.count('<section') == 1
assert NEW_SECTION.count('</section>') == 1
assert NEW_SECTION.count(PIN) == 1, NEW_SECTION.count(PIN)
assert re.findall(r'sbb-label">([^<]*)</span>', NEW_SECTION) == [LABEL]
CAP_AT = NEW_SECTION.index('<p>') + len('<p>')
CAP_END = NEW_SECTION.index('</p>', CAP_AT)
assert NEW_SECTION[CAP_AT:CAP_END] == CAPTION, NEW_SECTION[CAP_AT:CAP_END]
assert NEW_SECTION.index(NEW_STAGE) == CAP_END + len('</p>')
assert NEW_SECTION.index(STATUS_LINE) < NEW_SECTION.index('Link a pull request…')
assert NEW_SECTION.index('1 of 4 checks failed') < NEW_SECTION.index(STATUS_LINE)
assert imbalance(NEW_SECTION) == (0, 0), imbalance(NEW_SECTION)

# ------------------------------------------------------------------------------------------------ page 2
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
assert '.ghost{display:inline-flex' in page2_before, 'page 2 has no ghost CSS'
assert imbalance(page2_before) == (0, 0), imbalance(page2_before)
P2_BEFORE = page2.read_sections(page2_before)
NAV_BEFORE = re.search(r'<nav class="toc".*?</nav>', page2_before, re.S).group(0)
assert NAV_BEFORE.count('<a href="#') == len(P2_BEFORE), NAV_BEFORE
assert page2_before.count('<p class="note">') == 1
assert page2_before.count('<p class="group-h">') in (len(EXISTING_GROUPS), len(EXISTING_GROUPS) + 1)

# A re-run: the pin is on page 2, so the frame was written. Verify it, then write nothing.
if page2_before.count(PIN) == 1:
    assert page1_before.count(PIN) == 0, page1_before.count(PIN)
    assert page2_before.count(GROUP_H) == 1, page2_before.count(GROUP_H)
    assert page2_before.count(LINK) == 1, page2_before.count(LINK)
    assert page2_before.count('<a href="#') == P2_SECTIONS_AFTER, page2_before.count('<a href="#')
    assert page2_before.count('<p class="group-h">') == len(EXISTING_GROUPS) + 1
    assert page2_before.count('<p class="note">') == 1
    assert len(P2_BEFORE) == P2_SECTIONS_AFTER, len(P2_BEFORE)
    assert list(P2_BEFORE) == EXISTING + [SID], list(P2_BEFORE)
    assert len(set(P2_BEFORE)) == P2_SECTIONS_AFTER
    assert P2_BEFORE[SID] == NEW_SECTION, 'the applied section is not the built section'
    for sid in EXISTING:
        assert P2_BEFORE[sid].count(PIN) == 0, sid
    assert imbalance(page2_before) == (0, 0), imbalance(page2_before)
    assert section_ids(page1_before) == page1_ids
    assert page1_before.count('<section id=') == P1_SECTIONS
    assert page1_before.count('</section>') == P1_SECTIONS
    assert page1_before.count(PIN) == 0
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
    print('page 2 group: %s (count %d)' % (GROUP, page2_before.count(GROUP_H)))
    print('page 2 toc links: %d (unchanged)' % page2_before.count('<a href="#'))
    print('page 2 pin count: %d (unchanged)' % page2_before.count(PIN))
    print('page 2 bytes: %d (unchanged)' % len(page2_bytes))
    print('page 2 sha256 before/after: %s / %s'
          % (page2_sha_before, sha256(open(READ2, 'rb').read())))
    print('second run: both files byte-identical (nothing written)')
    sys.exit(0)

assert page2_before.count(PIN) == 0, page2_before.count(PIN)
assert len(P2_BEFORE) == P2_SECTIONS_BEFORE, len(P2_BEFORE)
assert list(P2_BEFORE) == EXISTING, list(P2_BEFORE)
assert len(set(P2_BEFORE)) == P2_SECTIONS_BEFORE
assert page2_before.count('<section id=') == P2_SECTIONS_BEFORE
assert page2_before.count('</section>') == P2_SECTIONS_BEFORE
assert SID not in P2_BEFORE
assert page2_before.count(LINK) == 0
assert page2_before.count(GROUP_H) == 0, page2_before.count(GROUP_H)
assert page2_before.count('<p class="group-h">') == len(EXISTING_GROUPS)
assert re.findall(r'<p class="group-h">(.*?)</p>', page2_before) == EXISTING_GROUPS
assert NAV_BEFORE.count('<a href="#') == P2_SECTIONS_BEFORE
assert page2_before.count('<a href="#') == P2_SECTIONS_BEFORE, page2_before.count('<a href="#')
for link in (LINK,):
    assert link not in page2_before
for sid in EXISTING:
    assert sid in P2_BEFORE
assert not set(P2_BEFORE) & set(P1), 'an id is on both pages'

EXPECTED_P2_DELTA = (len(NEW_SECTION.encode('utf-8'))
                     + len(GROUP_ADD.encode('utf-8'))
                     + len(LINK.encode('utf-8')))
assert 0 < EXPECTED_P2_DELTA < PAGE2_GROWTH_LIMIT, EXPECTED_P2_DELTA
assert len(page2_bytes) + EXPECTED_P2_DELTA < PAGE2_HARD_LIMIT, len(page2_bytes)

# ------------------------------------------------------------------------------------------------ apply page 2
page2_after = page2.add_group(GROUP, page2_before)
assert page2_after.count(GROUP_ADD) == 1, page2_after.count(GROUP_ADD)
page2_after = page2.insert_section(page2_after, NEW_SECTION, None, TITLE)
assert page2_after != page2_before
assert page2_after.startswith(page2.SKELETON_HEAD)
assert page2_after.endswith(page2.SKELETON_TAIL)
assert not page2_after.endswith('\n')
assert page2_after.count('<!doctype html>') == 1
assert page2_after.count('</body></html>') == 1
assert page2_after.count(GROUP_ADD) == 1
assert page2_after.count(GROUP_H) == 1
assert page2_after.count(PIN) == 1, page2_after.count(PIN)
assert page2_after.count(LINK) == 1
assert page2_after.count('<p class="note">') == 1
assert imbalance(page2_after) == (0, 0), imbalance(page2_after)
P2_AFTER = page2.read_sections(page2_after)
assert len(P2_AFTER) == P2_SECTIONS_AFTER, len(P2_AFTER)
assert list(P2_AFTER) == EXISTING + [SID], list(P2_AFTER)
assert len(set(P2_AFTER)) == P2_SECTIONS_AFTER
assert set(P2_AFTER) - set(P2_BEFORE) == {SID}
assert not set(P2_AFTER) & set(P1), 'an id is on both pages'
assert P2_AFTER[SID] == NEW_SECTION
assert P2_AFTER[SID].count(PIN) == 1
assert re.findall(r'sbb-label">([^<]*)</span>', P2_AFTER[SID]) == [LABEL]
for sid in EXISTING:
    assert P2_AFTER[sid] == P2_BEFORE[sid], sid
    assert P2_AFTER[sid].count(PIN) == 0, sid
assert page2_after.count('<a href="#%s">' % SID) == 1

NAV_AFTER = re.search(r'<nav class="toc".*?</nav>', page2_after, re.S).group(0)
assert NAV_BEFORE[:NAV_BEFORE.rindex('</nav>')] + LINK + '</nav>' == NAV_AFTER, 'nav changed'
assert NAV_AFTER.count('<a href="#') == P2_SECTIONS_AFTER, NAV_AFTER.count('<a href="#')
assert page2_after.count('<a href="#') == P2_SECTIONS_AFTER, page2_after.count('<a href="#')

GROUPS_AFTER = re.findall(r'<p class="group-h">(.*?)</p>', page2_after)
assert GROUPS_AFTER == EXISTING_GROUPS + [GROUP], GROUPS_AFTER
assert page2_after.count('<p class="group-h">') == len(EXISTING_GROUPS) + 1

# The last existing section, the new group and the new section are adjacent; the new
# section sits before the footer note.
assert page2_after.count(P2_BEFORE[EXISTING[-1]] + GROUP_ADD + NEW_SECTION) == 1
assert page2_after.index(P2_BEFORE[EXISTING[-1]]) < page2_after.index(GROUP_H)
assert page2_after.index(GROUP_H) < page2_after.index(NEW_SECTION)
assert page2_after.index(NEW_SECTION) < page2_after.index('<p class="note">')

# Stripping the one section, one group heading and one TOC link gives the input byte
# for byte: no existing page-2 section and no other byte changed.
stripped = page2_after
for piece in (NEW_SECTION, GROUP_ADD, LINK):
    assert stripped.count(piece) == 1, piece[:60]
    stripped = stripped.replace(piece, '', 1)
assert stripped == page2_before, 'page 2 changed beyond the new group, section and link'
assert page2_after.startswith(page2_before[:page2_before.index('<nav class="toc"')]), 'page 2 head changed'
assert page2_after.endswith(page2_before[page2_before.index('<p class="note">'):]), 'page 2 footer changed'
assert page2_after.count('<title>Orbyn Engineer Designs 2</title>') == 1
assert page2_after.count('<p class="note">') == 1

page2_after_bytes = page2_after.encode('utf-8')
page2_after_len = len(page2_after_bytes)
page2_delta = page2_after_len - len(page2_bytes)
assert page2_delta == EXPECTED_P2_DELTA, (page2_delta, EXPECTED_P2_DELTA)
assert 0 < page2_delta < PAGE2_GROWTH_LIMIT, page2_delta
assert page2_after_len < PAGE2_HARD_LIMIT, page2_after_len
page2_after_sha = sha256(page2_after_bytes)

# Page 1 is never touched: its stage supplied the bytes above.
page1_after_bytes = page1_bytes
assert page1_after_bytes == page1_before.encode('utf-8')
assert sha256(page1_after_bytes) == page1_sha
assert section_ids(page1_before) == page1_ids
assert page1_before.count('<section id=') == P1_SECTIONS
assert page1_before.count('</section>') == P1_SECTIONS
assert page1_before.count(PIN) == 0
assert imbalance(page1_before) == (0, 0), imbalance(page1_before)


def report(page1_now, page2_now):
    p1_len = len(page1_now.encode('utf-8'))
    p2_len = len(page2_now.encode('utf-8'))
    print('page 1 sections: %d (unchanged)' % P1_SECTIONS)
    print('page 1 bytes: %d -> %d (delta %+d; unchanged)' % (len(page1_bytes), p1_len, p1_len - len(page1_bytes)))
    print('page 1 pin count: %d (unchanged)' % page1_now.count(PIN))
    print('page 1 sha256 before: %s' % page1_sha)
    print('page 1 sha256 after:  %s' % sha256(page1_now))
    print('page 2 existing sections: %d (byte-identical)' % len(EXISTING))
    print('page 2 sections: %d -> %d (added 1: %s)'
          % (P2_SECTIONS_BEFORE, len(page2.read_sections(page2_now)), SID))
    print('page 2 toc links: %d -> %d (added 1)'
          % (P2_SECTIONS_BEFORE, page2_now.count('<a href="#')))
    print('page 2 group headings: %d -> %d (added 1: %s; no existing page-2 heading fits '
          'multi-repo pull requests)' % (len(EXISTING_GROUPS),
                                         len(re.findall(r'<p class="group-h">', page2_now)),
                                         GROUP))
    print('page 2 pin count: %d -> %d' % (page2_before.count(PIN), page2_now.count(PIN)))
    print('page 2 sha256 before: %s' % page2_sha_before)
    print('page 2 sha256 after:  %s' % sha256(page2_now))
    print('page 2 bytes: %d -> %d (delta %+d; limit < +%d)'
          % (len(page2_bytes), p2_len, p2_len - len(page2_bytes), PAGE2_GROWTH_LIMIT))
    print('page 2 growth headroom: %d bytes' % (PAGE2_GROWTH_LIMIT - (p2_len - len(page2_bytes))))
    print('page 2 new frame: %s' % SID)
    print('page 2 new frame title: %s' % TITLE)
    print('page 2 new frame label: %s' % LABEL)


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

report(page1_before, page2_after)
print('page 1 unchanged: %s' % sha256(open(READ1, 'rb').read()))
print('page 2 sha256 after: %s' % page2_after_sha)
