#!/usr/bin/env python3
"""Engineer, pass 233: a closed issue that is reopened, on page 2.

Page 1 (artifacts/engineer-designs.html) is frozen: it is read only, never written.
The one new frame goes to artifacts/engineer-designs-2.html, using kit/page2.py the
way kit/fix_engineer_pass_227.py and kit/fix_engineer_pass_229.py do.

Page 2:
  group "Issues (continued)"
    t3gap-issue-detail-reopened   the page-1 t3gap-issue-detail-closed stage, reopened:
                                  state Open again, no "closed" in the header meta,
                                  Activity · 6 with the reopened row after the closed row

The stage is read from page 1's t3gap-issue-detail-closed; the open state markup is
read from page 1's t3gap-issue-detail. Page 1's sections are not edited.

Idempotent via the pin "Pass 233 (app origin/main 4b3bdb8cb)" in PAGE 2. All counts
asserted; page 1 is byte-identical; page 2's existing sections are byte-identical.
--out-page2 PATH is for a dry run only.
"""
import hashlib
import os
import re
import sys
from html.parser import HTMLParser

import page2

PIN = 'Pass 233 (app origin/main 4b3bdb8cb)'
SAMPLE = 'Sample data. Pass 233 note.'
END = SAMPLE
GROUP = 'Issues (continued)'
SID = 't3gap-issue-detail-reopened'
TITLE = 'Issue: closed, then reopened'
SOURCE = 't3gap-issue-detail-closed'
OPEN_SOURCE = 't3gap-issue-detail'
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
]
MAX_GROWTH = 130000


def arg(name):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else None


if arg('--out-page2'):
    page2.PAGE2 = os.path.abspath(arg('--out-page2'))

assert os.path.abspath(page2.PAGE2) != os.path.abspath(page2.PAGE1), 'refusing to write page 1'


def sub1(s, old, new, what=''):
    assert old, what
    n = s.count(old)
    assert n == 1, '%s: expected exactly 1 occurrence, found %d' % (what or old[:120], n)
    return s.replace(old, new)


def sha256(data):
    if isinstance(data, str):
        data = data.encode('utf-8')
    return hashlib.sha256(data).hexdigest()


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


# ------------------------------------------------------------------------------------------------ page 1, read only
page1_before = open(page2.PAGE1, 'rb').read()
page1_sha = sha256(page1_before)
page1_text = page1_before.decode('utf-8')
assert not page1_text.startswith('<!doctype html>'), 'page 1 must not carry the skeleton'
assert page1_text.startswith('<title>Orbyn Engineer Designs</title>')
P1 = page2.read_sections(page1_text)
P1_IDS = list(P1)
assert len(P1_IDS) == len(set(P1_IDS)), 'page 1 section ids are not unique'
assert len(P1_IDS) == 1733, len(P1_IDS)
for sid in (SOURCE, OPEN_SOURCE):
    assert sid in P1, sid
assert SID not in P1, SID


def source_stage(sid):
    sec = P1[sid]
    stage = sec[sec.index('<div class="stage">'):sec.rindex('</section>')]
    assert stage.startswith('<div class="stage">') and stage.endswith('</div>'), sid
    assert stage.count('<div class="stage">') == 1, sid
    assert stage.count(' id="') == 0, sid
    assert stage.count('<section') == 0, sid
    return stage


CLOSED_STAGE = source_stage(SOURCE)
OPEN_STAGE = source_stage(OPEN_SOURCE)

# ------------------------------------------------------------------------------------------------ the changed parts
# The closed state: a text glyph with a slash circle and a Planned note. It is replaced
# whole with the open state's selector, read from t3gap-issue-detail.
CLOSED_STATE_MARK = ('<span style="display:inline-flex;align-items:center;gap:8px" '
                     'aria-label="Issue state, Closed as not planned">')
assert CLOSED_STAGE.count(CLOSED_STATE_MARK) == 1
c_at = CLOSED_STAGE.index(CLOSED_STATE_MARK)
c_end = CLOSED_STAGE.index('</span></span>', c_at) + len('</span></span>')
CLOSED_STATE = CLOSED_STAGE[c_at:c_end]
assert CLOSED_STATE.count('<span') == 2 and CLOSED_STATE.count('</span>') == 2
assert CLOSED_STATE.endswith('Planned</span></span>')

OPEN_STATE_MARK = ('<span style="display:inline-flex;align-items:center">'
                   '<span class="sel" style="flex:none" aria-haspopup="menu" '
                   'aria-label="State: Open">')
assert OPEN_STAGE.count(OPEN_STATE_MARK) == 1
o_at = OPEN_STAGE.index(OPEN_STATE_MARK)
o_end = OPEN_STAGE.index('</span></span>', o_at) + len('</span></span>')
OPEN_STATE = OPEN_STAGE[o_at:o_end]
assert OPEN_STATE.count('<span') == 2 and OPEN_STATE.count('</span>') == 2
assert 'aria-label="State: Open"' in OPEN_STATE and '#i-rec' in OPEN_STATE
assert 'i-down' in OPEN_STATE and 'closed' not in OPEN_STATE
assert CLOSED_STATE not in OPEN_STAGE

# The closed frame's header meta line: "2 days ago · closed 3 hours ago". The open frame
# draws the same line as just "2 days ago"; take that line from it.
CLOSED_META = '<div class="kv"><span>Opened</span><b>2 days ago · closed 3 hours ago</b></div>'
OPEN_META = '<div class="kv"><span>Opened</span><b>2 days ago</b></div>'
assert CLOSED_STAGE.count(CLOSED_META) == 1
assert OPEN_STAGE.count(OPEN_META) == 1

# Reopened reuses the closed row's exact markup, including its #i-rec dot, changing
# only the words and the time.
CLOSED_ROW_TAIL = ('<span>sam closed this as not planned</span>'
                   '<span style="margin-left:auto;font-size:12px">3 hours ago</span></div>')
assert CLOSED_STAGE.count(CLOSED_ROW_TAIL) == 1
row_at = CLOSED_STAGE.rindex('<div class="t3"', 0, CLOSED_STAGE.index(CLOSED_ROW_TAIL))
row_end = CLOSED_STAGE.index(CLOSED_ROW_TAIL) + len(CLOSED_ROW_TAIL)
CLOSED_ROW = CLOSED_STAGE[row_at:row_end]
assert CLOSED_ROW.startswith('<div class="t3" style="font-size:12.5px;display:flex;gap:8px;'
                             'align-items:center;padding:0 4px">')
assert CLOSED_ROW.count('#i-rec') == 1 and CLOSED_ROW.count('</div>') == 1

REOPENED_ROW = sub1(CLOSED_ROW, '<span>sam closed this as not planned</span>',
                    '<span>sam reopened this</span>', 'reopened words')
REOPENED_ROW = sub1(REOPENED_ROW, '>3 hours ago<', '>1 hour ago<', 'reopened time')
assert REOPENED_ROW.count('sam reopened this') == 1
assert REOPENED_ROW.count('>1 hour ago<') == 1
assert REOPENED_ROW.count('#i-rec') == 1, 'reopened row must keep the closed row icon'
assert (REOPENED_ROW.replace('<span>sam reopened this</span>',
                             '<span>sam closed this as not planned</span>')
        .replace('>1 hour ago<', '>3 hours ago<') == CLOSED_ROW)

# Only the state, the header meta line, the Activity count and the new row change.
STAGE = CLOSED_STAGE
STAGE = sub1(STAGE, CLOSED_STATE, OPEN_STATE, 'state')
STAGE = sub1(STAGE, CLOSED_META, OPEN_META, 'header meta')
STAGE = sub1(STAGE, 'Activity · 5', 'Activity · 6', 'activity count')
STAGE = sub1(STAGE, CLOSED_ROW, CLOSED_ROW + REOPENED_ROW, 'reopened row')

assert STAGE.startswith('<div class="stage">') and STAGE.endswith('</div>')
assert STAGE.count('Issue state, Closed as not planned') == 0
assert STAGE.count('aria-label="State: Open"') == 1
assert 'closed 3 hours ago' not in STAGE
assert STAGE.count('Activity · 6') == 1 and STAGE.count('Activity · 5') == 0
ACTIVITY_ROW = ('<div class="t3" style="font-size:12.5px;display:flex;gap:8px;'
                'align-items:center;padding:0 4px">')
assert STAGE.count(ACTIVITY_ROW) == 4, STAGE.count(ACTIVITY_ROW)
order = ['riley labeled', 'sam assigned riley', 'sam closed this as not planned',
         'sam reopened this']
positions = [STAGE.index(text) for text in order]
assert positions == sorted(positions) and len(set(positions)) == 4, positions
assert STAGE.index('sam reopened this') < STAGE.index('Reproduced. The redirect reads')
assert STAGE.index('Reproduced. The redirect reads') < STAGE.index(
    'The picker has the same problem')

# Reversing the four edits gives the page-1 stage back byte for byte.
reverted = STAGE
reverted = sub1(reverted, OPEN_STATE, CLOSED_STATE, 'revert state')
reverted = sub1(reverted, OPEN_META, CLOSED_META, 'revert meta')
reverted = sub1(reverted, 'Activity · 6', 'Activity · 5', 'revert count')
reverted = sub1(reverted, REOPENED_ROW, '', 'revert reopened row')
assert reverted == CLOSED_STAGE, 'the new stage differs beyond the agreed changes'

# ------------------------------------------------------------------------------------------------ the caption and section
TEXT = ('When a closed issue is reopened, the activity shows who reopened it and when, in '
        'the same row style as “closed this”. The state goes back to Open and the “closed” '
        'line in the header goes away. GitHub only: it is the tracker’s own reopened event; '
        'other trackers do not send it, and their activity stays as drawn. The list keeps '
        'the tracker’s order, oldest first. Event fields (actor, time) are the same as for '
        'closed.')
CAP = 'Planned. ' + TEXT + ' ' + PIN + '. ' + END
assert CAP.startswith('Planned. When a closed issue is reopened')
assert CAP.endswith(END) and CAP.count(END) == 1
assert CAP.count(PIN) == 1 and CAP.count('Sample data.') == 1
assert '<' not in CAP and '>' not in CAP and '—' not in CAP

NEW_SECTION = ('<section id="%s"><h2>%s<span class="sbb-label">Planned</span></h2>'
               '<p>%s</p>%s</section>' % (SID, TITLE, CAP, STAGE))
assert NEW_SECTION.startswith('<section id="%s"><h2>%s'
                              '<span class="sbb-label">Planned</span></h2>' % (SID, TITLE))
assert NEW_SECTION.count(' id="') == 1 and NEW_SECTION.count('<section') == 1
assert NEW_SECTION.endswith('</section>')
assert re.findall(r'sbb-label">([^<]*)</span>', NEW_SECTION) == ['Planned']
assert NEW_SECTION.count(PIN) == 1
cap = NEW_SECTION[NEW_SECTION.index('<p>') + 3:NEW_SECTION.index('</p>')]
assert cap == CAP
assert imbalance(NEW_SECTION) == (0, 0), imbalance(NEW_SECTION)
assert SID not in P1

# ------------------------------------------------------------------------------------------------ page 2
assert os.path.exists(page2.PAGE2), 'page 2 is missing'
page2_before = open(page2.PAGE2, encoding='utf-8').read()
page2_sha_before = sha256(page2_before)
assert page2_before.startswith(page2.SKELETON_HEAD)
assert page2_before.endswith(page2.SKELETON_TAIL)
assert page2_before.count('<!doctype html>') == 1
assert page2_before.count('</body></html>') == 1
assert imbalance(page2_before) == (0, 0), imbalance(page2_before)

P2_BEFORE = page2.read_sections(page2_before)
nav_before = re.search(r'<nav class="toc".*?</nav>', page2_before, re.S).group(0)
LINK = '<a href="#%s">%s</a>' % (SID, TITLE)
assert LINK.count('<a href="#') == 1


def report_header():
    print('frame id: %s' % SID)
    print('header: state and Opened line taken from page-1 %s' % OPEN_SOURCE)
    print('  state: %s' % OPEN_STATE)
    print('  Opened: %s' % OPEN_META)
    print('  removed: %s' % CLOSED_META)
    print('caption: %s' % CAP)


def report_end(page2_text, before, after):
    P2 = page2.read_sections(page2_text)
    print('page 2 sections before: %d' % before)
    print('page 2 sections after: %d' % after)
    print('page 2 section ids: %s' % list(P2))
    print('group heading: %s' % GROUP)
    print('toc link: %s' % LINK)
    print('pin: %s (count %d)' % (PIN, page2_text.count(PIN)))
    print('page 2 sha256: %s' % sha256(page2_text))
    print('page 2 bytes: %d' % len(page2_text.encode('utf-8')))
    print('page 1 sha256: %s (unchanged)' % page1_sha)


if PIN in page2_before:
    # A re-run: the pin means the frame was written. Verify it, then leave page 2 alone.
    assert page2_before.count(PIN) == 1, page2_before.count(PIN)
    assert len(P2_BEFORE) == 13, len(P2_BEFORE)
    assert list(P2_BEFORE) == EXISTING + [SID], list(P2_BEFORE)
    assert P2_BEFORE[SID] == NEW_SECTION, SID
    assert page2_before.count('<p class="group-h">%s</p>' % GROUP) == 1
    assert nav_before.count(LINK) == 1, LINK
    assert nav_before[:-len('</nav>')].endswith(LINK)
    assert open(page2.PAGE1, 'rb').read() == page1_before, 'page 1 changed'
    assert sha256(open(page2.PAGE1, 'rb').read()) == page1_sha
    assert open(page2.PAGE2, 'rb').read() == page2_before.encode('utf-8')
    print('already applied')
    report_header()
    report_end(page2_before, len(P2_BEFORE), len(page2.read_sections(page2_before)))
    print('page 2 sha256 before/after: %s / %s (unchanged)'
          % (page2_sha_before, sha256(open(page2.PAGE2, 'rb').read())))
    sys.exit(0)

assert len(P2_BEFORE) == 12, len(P2_BEFORE)
assert list(P2_BEFORE) == EXISTING, list(P2_BEFORE)
assert page2_before.count(PIN) == 0, page2_before.count(PIN)
assert page2_before.count('<p class="group-h">%s</p>' % GROUP) == 0
assert nav_before.count('<a href="#') == 12, nav_before.count('<a href="#')
assert nav_before.count(LINK) == 0
assert page2_before.count('<p class="note">') == 1

page2_after = page2.add_group(GROUP, page2_before)
page2_after = page2.insert_section(page2_after, NEW_SECTION, None, TITLE)

P2_AFTER = page2.read_sections(page2_after)
assert list(P2_AFTER) == EXISTING + [SID], list(P2_AFTER)
assert len(P2_AFTER) == 13, len(P2_AFTER)
assert len(set(P2_AFTER)) == 13
assert not set(P2_AFTER) & set(P1_IDS), 'an id is on both pages'
assert P2_AFTER[SID] == NEW_SECTION
for sid in EXISTING:
    assert P2_AFTER[sid] == P2_BEFORE[sid], sid
assert page2_after.count(PIN) == 1, page2_after.count(PIN)
assert page2_after.count('<p class="group-h">%s</p>' % GROUP) == 1
assert page2_after.count(LINK) == 1
assert page2_after.count('<p class="note">') == 1
assert imbalance(page2_after) == (0, 0), imbalance(page2_after)

# The group heading, frame and link sit at the end: after the last existing frame.
last_sec = P2_BEFORE[EXISTING[-1]]
assert page2_after.index(last_sec) < page2_after.index('<p class="group-h">%s</p>' % GROUP)
assert page2_after.index('<p class="group-h">%s</p>' % GROUP) < page2_after.index(NEW_SECTION)
assert page2_after.index(NEW_SECTION) < page2_after.index('<p class="note">')

# Nav keeps every old link and gains the one new link at the end.
assert nav_before[:-len('</nav>')] + LINK + '</nav>' == re.search(
    r'<nav class="toc".*?</nav>', page2_after, re.S).group(0), 'nav changed beyond the new link'
assert nav_before.count(LINK) == 0

# Stripping the one section, its heading and its link gives the input byte for byte.
stripped = page2_after.replace(NEW_SECTION, '', 1)
stripped = stripped.replace('<p class="group-h">%s</p>\n  ' % GROUP, '', 1)
stripped = stripped.replace(LINK, '', 1)
assert stripped == page2_before, 'page 2 changed beyond the new frame, heading and link'

head = page2_before[:page2_before.index('<nav class="toc"')]
foot = page2_before[page2_before.index('<p class="note">'):]
assert page2_after.startswith(head), 'page 2 head changed'
assert page2_after.endswith(foot), 'page 2 footer changed'
assert page2_after.startswith(page2.SKELETON_HEAD)
assert page2_after.endswith(page2.SKELETON_TAIL)
assert not page2_after.endswith('\n')
assert page2_after.count('<!doctype html>') == 1
assert page2_after.count('</body></html>') == 1
assert page2_after.count('<title>Orbyn Engineer Designs 2</title>') == 1

# Page 1 is frozen: never written, same bytes and sections.
assert open(page2.PAGE1, 'rb').read() == page1_before, 'page 1 changed'
assert sha256(open(page2.PAGE1, 'rb').read()) == page1_sha
assert page2.read_sections(open(page2.PAGE1, encoding='utf-8').read()) == P1
assert page2.section_ids(open(page2.PAGE1, encoding='utf-8').read()) == P1_IDS

# ------------------------------------------------------------------------------------------------ write
after_bytes = page2_after.encode('utf-8')
growth = len(after_bytes) - len(page2_before.encode('utf-8'))
assert growth > 0, growth
assert growth < MAX_GROWTH, growth
assert len(after_bytes) < 1000000, len(after_bytes)

if page2_after != page2_before:
    page2.write_page2(page2_after)
    assert open(page2.PAGE2, 'rb').read() == after_bytes
    print('page 2 updated')
else:
    print('page 2 already applied: nothing to do')

assert open(page2.PAGE1, 'rb').read() == page1_before, 'page 1 changed after write'
assert sha256(open(page2.PAGE1, 'rb').read()) == page1_sha
print('growth: %d bytes (under 130,000)' % growth)
report_header()
report_end(page2_after, len(P2_BEFORE), len(page2.read_sections(page2_after)))
