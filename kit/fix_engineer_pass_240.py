#!/usr/bin/env python3
"""Engineer, pass 240: the new-thread composer while the branch is being named, on
page 2.

Page 1 (artifacts/engineer-designs.html) is frozen: it is read only, never written.
Its `new-thread` stage is the source for the one new page-2 frame.

Page 2 (artifacts/engineer-designs-2.html), using kit/page2.py the way pass 235 does,
in a new group after the last group:

  group "New thread (continued)"
    new-thread-naming-branch   the new-thread stage with the draft's first message
                               being sent: the composer holds the typed goal instead
                               of the placeholder, the Send button is disabled, the
                               composer is busy, and one quiet status line under it
                               says "Naming the branch…"; the four suggestion rows are
                               gone. The project, "New worktree" and "from main" chips
                               stay, and so do the model, effort and permission picks.

The stage is page 1's new-thread stage. Only the composer block and the suggestions
change; reversing the two replacements gives the page-1 stage back byte for byte.
The status line keeps the exact requested markup and sits in a 28 px side-margin
wrapper that matches the composer's own margin, so it has the composer's left edge.
The wrapper cancels the composer's 20 px bottom margin (-20 px top) and keeps 8 px
below the line, so the line's own margin-top is the visible 8 px gap.

The pin "Pass 240 (app origin/main e1321785e)" is once in the frame's caption. A
second run prints "already applied" and writes nothing. All counts are asserted; page
1 is byte-identical; page 2's existing sections are byte-identical; stripping the new
group heading, section and TOC link gives page 2's input byte for byte (newlines and
whitespace elsewhere unchanged).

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

PIN = 'Pass 240 (app origin/main e1321785e)'
GROUP = 'New thread (continued)'
SID = 'new-thread-naming-branch'
TITLE = 'New thread: naming the branch'
SOURCE = 'new-thread'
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
]
P1_SECTIONS = 1733
P2_SECTIONS_BEFORE = 17
P2_SECTIONS_AFTER = 18
PAGE2_GROWTH_LIMIT = 14_000
PAGE2_HARD_LIMIT = 1_000_000

CAPTION = (
    'Planned. While a new thread is created, the draft already shows what it is waiting '
    'for. When the project names branches by Semantic or Custom, creating the worktree '
    'can take up to 20 seconds, because the service writes the name first. Send is '
    'disabled for that time, and one quiet line under the composer says “Naming the '
    'branch…”. The line appears only for those two modes; the static mode, and a thread '
    'that works in this checkout, never show it. There is no Cancel: the service has '
    'none, and after 20 seconds it uses the purpose name and carries on, so the line '
    'simply goes. If creating fails, the line goes and the draft shows its usual error. '
    'Pass 240 (app origin/main e1321785e). Sample data.'
)
assert CAPTION.startswith('Planned. While a new thread is created')
assert CAPTION.endswith('Sample data.')
assert CAPTION.count('Sample data.') == 1
assert CAPTION.count(PIN) == 1
assert CAPTION.count('“Naming the branch…”.') == 1
assert CAPTION.count('Semantic or Custom') == 1
assert CAPTION.count('There is no Cancel') == 1
assert CAPTION.count('the purpose name and carries on') == 1
assert CAPTION.count('its usual error') == 1
assert '<' not in CAPTION and '>' not in CAPTION and '—' not in CAPTION

PLACEHOLDER = 'Ask anything. @ files, $ skills, / commands'
TYPED = 'Fix the login redirect on expired sessions'
assert PLACEHOLDER != TYPED
assert TYPED.count('“') == 0 and TYPED.count('”') == 0

STATUS = ('<p class="t3" role="status" '
          'style="margin:8px 0 0;font-size:12px;line-height:1.4">Naming the branch…</p>')
STATUS_WRAP = '<div style="margin:-20px 28px 8px">' + STATUS + '</div>'
assert STATUS_WRAP.count(STATUS) == 1
assert STATUS_WRAP.startswith('<div style="margin:-20px 28px 8px">')
assert STATUS_WRAP.endswith('</div>')
assert STATUS_WRAP.count('margin:-20px 28px 8px') == 1
assert STATUS.count('<p ') == 1 and STATUS.count('</p>') == 1
assert STATUS.count('role="status"') == 1
assert STATUS.count('margin:8px 0 0;font-size:12px;line-height:1.4') == 1
assert STATUS.count('Naming the branch…') == 1
assert '<' not in STATUS[STATUS.index('>') + 1:STATUS.rindex('<')]

SUGGESTIONS = (
    '<div class="sugg"><span><svg class="ic sm"><use href="#i-x"/></svg>Fix a failing '
    'test</span><span><svg class="ic sm"><use href="#i-pr"/></svg>Review an open pull '
    'request</span><span><svg class="ic sm"><use href="#i-eye"/></svg>Explain this '
    'codebase</span><span><svg class="ic sm"><use href="#i-sparkle"/></svg>Use a '
    'skill</span></div>'
)
SUGGESTION_WORDS = ('Fix a failing test', 'Review an open pull request',
                    'Explain this codebase', 'Use a skill')
assert SUGGESTIONS.count('<div class="sugg">') == 1
assert SUGGESTIONS.count('</div>') == 1
for word in SUGGESTION_WORDS:
    assert SUGGESTIONS.count(word) == 1, word

SEND_OLD = '<span class="send"><svg class="ic"><use href="#i-up"/></svg></span>'
SEND_NEW = SEND_OLD.replace(
    '<span class="send">',
    '<span class="send" aria-disabled="true" style="opacity:.5">', 1)
assert SEND_OLD.count('<span class="send">') == 1
assert SEND_NEW.count('aria-disabled="true"') == 1
assert SEND_NEW.count('style="opacity:.5"') == 1
assert SEND_NEW.count('<svg class="ic"><use href="#i-up"/></svg>') == 1
assert SEND_NEW.replace(' aria-disabled="true" style="opacity:.5"', '') == SEND_OLD

PICKS = (
    '<span class="pick">Opus 5.5<svg class="ic sm"><use href="#i-down"/></svg></span>'
    '<span class="pick"><svg class="ic sm"><use href="#i-sparkle"/></svg>High</span>'
    '<span class="pick"><svg class="ic sm"><use href="#i-shield"/></svg>Supervised</span>'
)
ATTACH = ('<span class="icb"><svg class="ic"><use href="#i-clip"/></svg></span>')
CONTROLS_OLD = '<div class="r">' + ATTACH + PICKS + SEND_OLD + '</div>'
CONTROLS_NEW = '<div class="r">' + ATTACH + PICKS + SEND_NEW + '</div>'
assert CONTROLS_NEW.replace(SEND_NEW, SEND_OLD) == CONTROLS_OLD

COMPOSER_OLD = ('<div class="ecomp"><span class="phd">' + PLACEHOLDER + '</span>'
                + CONTROLS_OLD + '</div>')
COMPOSER_NEW = ('<div class="ecomp" aria-busy="true"><span class="txt">' + TYPED
                + '</span>' + CONTROLS_NEW + '</div>' + STATUS_WRAP)
assert COMPOSER_OLD.count(PLACEHOLDER) == 1
assert COMPOSER_OLD.count(CONTROLS_OLD) == 1
assert COMPOSER_OLD.count(SEND_OLD) == 1
assert COMPOSER_NEW.count('aria-busy="true"') == 1
assert COMPOSER_NEW.count('<span class="txt">' + TYPED + '</span>') == 1
assert COMPOSER_NEW.count(PLACEHOLDER) == 0
assert COMPOSER_NEW.count(CONTROLS_NEW) == 1
assert COMPOSER_NEW.count(SEND_OLD) == 0
assert COMPOSER_NEW.count(SEND_NEW) == 1
assert COMPOSER_NEW.count(PICKS) == 1
assert COMPOSER_NEW.count(ATTACH) == 1
assert COMPOSER_NEW.count(STATUS) == 1
assert COMPOSER_NEW.count(STATUS_WRAP) == 1
assert COMPOSER_NEW.index(STATUS) > COMPOSER_NEW.index(SEND_NEW)
assert COMPOSER_NEW.index(STATUS) > COMPOSER_NEW.index('</div></div>')
assert COMPOSER_NEW.count('<div class="ecomp" aria-busy="true">') == 1

# The suggestions sit between the chips and the composer; putting them back at this
# exact boundary restores the page-1 stage.
SUGGESTIONS_AT = '</div></div><div class="ecomp"'
assert SUGGESTIONS_AT.count('<div class="ecomp"') == 1

LINK = '<a href="#%s">%s</a>' % (SID, TITLE)
GROUP_H = '<p class="group-h">%s</p>' % GROUP
GROUP_ADD = GROUP_H + '\n  '
assert LINK == ('<a href="#new-thread-naming-branch">New thread: naming the '
                'branch</a>')
assert GROUP_H == '<p class="group-h">New thread (continued)</p>'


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
assert page1_before.count('Pass 240') == 0
SOURCE_PREFIX = ('<section id="new-thread"><h2>New thread</h2>'
                 '<p>A draft until the first message.')
assert P1[SOURCE].startswith(SOURCE_PREFIX), 'wrong source frame'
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

    assert stage_old.count(COMPOSER_OLD) == 1, stage_old.count(COMPOSER_OLD)
    assert stage_old.count(SUGGESTIONS) == 1, stage_old.count(SUGGESTIONS)
    assert stage_old.count(PLACEHOLDER) == 1
    assert stage_old.count(SEND_OLD) == 1
    assert stage_old.count('<div class="ecomp">') == 1
    assert stage_old.count('<div class="sugg">') == 1
    for word in SUGGESTION_WORDS:
        assert stage_old.count(word) == 1, word
    assert stage_old.count('>New worktree<') == 1, 'New worktree chip'
    assert stage_old.count('>from main<') == 1, 'from main chip'
    assert stage_old.index(SUGGESTIONS) < stage_old.index(COMPOSER_OLD)

    # Remove the four suggestion pills entirely, then swap the one composer block.
    stage_new = sub1(stage_old, SUGGESTIONS, '', 'suggestion rows')
    stage_new = sub1(stage_new, COMPOSER_OLD, COMPOSER_NEW, 'composer')
    assert stage_new.startswith('<div class="stage">') and stage_new.endswith('</div>')
    assert stage_new.count('<div class="stage">') == 1
    assert stage_new.count(' id="') == 0 and stage_new.count('<section') == 0
    assert stage_new.count(COMPOSER_NEW) == 1, stage_new.count(COMPOSER_NEW)
    assert stage_new.count(COMPOSER_OLD) == 0
    assert stage_new.count('<div class="ecomp" aria-busy="true">') == 1
    assert stage_new.count('aria-busy="true"') == 1
    assert stage_new.count('<span class="txt">' + TYPED + '</span>') == 1
    assert stage_new.count(PLACEHOLDER) == 0
    assert stage_new.count(SEND_NEW) == 1, stage_new.count(SEND_NEW)
    assert stage_new.count(SEND_OLD) == 0
    assert stage_new.count(STATUS) == 1, stage_new.count(STATUS)
    assert stage_new.count(STATUS_WRAP) == 1
    assert stage_new.count('<div class="sugg">') == 0
    for word in SUGGESTION_WORDS:
        assert stage_new.count(word) == 0, word
    assert stage_new.count('>New worktree<') == 1
    assert stage_new.count('>from main<') == 1
    assert stage_new.count('>orbyn-engineering<') == stage_old.count('>orbyn-engineering<')
    assert stage_new.count(PICKS) == 1
    assert stage_new.index(STATUS) > stage_new.index(SEND_NEW)
    assert stage_new.index('>New worktree<') < stage_new.index('>from main<')
    assert stage_new.index('>from main<') < stage_new.index(COMPOSER_NEW)
    assert stage_new.count('</div></main>') == 1

    # Reversing both edits gives the page-1 stage back byte for byte: nothing else
    # in the stage moved.
    reverted = sub1(stage_new, COMPOSER_NEW, COMPOSER_OLD, 'reverse composer')
    reverted = sub1(reverted, SUGGESTIONS_AT, SUGGESTIONS + SUGGESTIONS_AT,
                    'reverse suggestions')
    assert reverted == stage_old, 'the new stage differs beyond the composer and pills'

    return stage_new


STAGE = build_new_section(page1_before)
assert '<div class="stage">' in STAGE and STAGE.endswith('</div>')
assert 'Naming the branch…' in STAGE
assert 'Fix the login redirect on expired sessions' in STAGE
assert 'aria-busy="true"' in STAGE

NEW_SECTION = ('<section id="%s"><h2>%s<span class="sbb-label">Planned</span></h2>'
               '<p>%s</p>%s</section>' % (SID, TITLE, CAPTION, STAGE))
assert NEW_SECTION.startswith(
    '<section id="new-thread-naming-branch"><h2>New thread: naming the branch'
    '<span class="sbb-label">Planned</span></h2>'), NEW_SECTION[:160]
assert NEW_SECTION.count(' id="') == 1 and NEW_SECTION.count('<section') == 1
assert NEW_SECTION.endswith('</section>')
assert re.findall(r'sbb-label">([^<]*)</span>', NEW_SECTION) == ['Planned']
assert NEW_SECTION.count(PIN) == 1
cap = NEW_SECTION[NEW_SECTION.index('<p>') + 3:NEW_SECTION.index('</p>')]
assert cap == CAPTION
assert not set((SID,)) & set(P1), SID
assert imbalance(NEW_SECTION) == (0, 0), imbalance(NEW_SECTION)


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
nav_before = re.search(r'<nav class="toc".*?</nav>', page2_before, re.S).group(0)
assert page2_before.count('<p class="note">') == 1
assert page2_before.count(GROUP_H) in (0, 1), page2_before.count(GROUP_H)
assert nav_before.count(LINK) in (0, 1), nav_before.count(LINK)
assert page2_before.count('<div class="stage">') in (
    P2_SECTIONS_BEFORE, P2_SECTIONS_AFTER), page2_before.count('<div class="stage">')


def report_header():
    print('frame id: %s' % SID)
    print('frame title: %s' % TITLE)
    print('label: Planned')
    print('caption: %s' % CAPTION)
    print('composer holds: %s' % TYPED)
    print('status line: %s' % STATUS)
    print('suggestions removed: %s' % ', '.join(SUGGESTION_WORDS))
    print('chips kept: New worktree, from main')


def report_re_run():
    print('page 2 sections: %d (unchanged)' % len(P2_BEFORE))
    print('page 2 toc links: %d (unchanged)' % page2_before.count('<a href="#'))
    print('page 2 group headings: %d (unchanged)' % len(
        re.findall(r'<p class="group-h">', page2_before)))
    print('page 2 group: %s (count %d)' % (GROUP, page2_before.count(GROUP_H)))
    print('page 2 pin count: %d' % page2_before.count(PIN))
    print('page 2 bytes: %d (unchanged)' % len(page2_bytes))
    print('page 2 sha256 before/after: %s / %s'
          % (page2_sha_before, sha256(open(READ2, 'rb').read())))
    print('page 1 sections: %d (unchanged)' % len(page1_ids))
    print('page 1 bytes: %d (unchanged)' % len(page1_bytes))
    print('page 1 sha256 before/after: %s / %s'
          % (page1_sha, sha256(open(READ1, 'rb').read())))
    print('second run: both files byte-identical (nothing written)')


if PIN in page2_before:
    # A re-run: the pin means the frame and the group heading were written. Verify
    # them, then leave both files alone.
    assert page2_before.count(PIN) == 1, page2_before.count(PIN)
    assert page2_before.count(GROUP_H) == 1, page2_before.count(GROUP_H)
    assert page2_before.count('<p class="note">') == 1
    assert page2_before.count('<a href="#') == P2_SECTIONS_AFTER
    assert page2_before.count('<div class="stage">') == P2_SECTIONS_AFTER
    assert nav_before.count('<a href="#') == P2_SECTIONS_AFTER
    assert nav_before.count(LINK) == 1
    assert nav_before[:-len('</nav>')].endswith(LINK), 'new TOC link is not last'
    assert len(P2_BEFORE) == P2_SECTIONS_AFTER, len(P2_BEFORE)
    assert list(P2_BEFORE) == EXISTING + [SID], list(P2_BEFORE)
    assert len(set(P2_BEFORE)) == P2_SECTIONS_AFTER
    assert page2_before.count(SID) == 2, page2_before.count(SID)
    assert P2_BEFORE[SID] == NEW_SECTION, SID
    assert not set(P2_BEFORE) & set(P1), 'an id is on both pages'
    for sid in EXISTING:
        assert P2_BEFORE[sid].count(PIN) == 0, sid
    assert [g for g in re.findall(r'<p class="group-h">(.*?)</p>', page2_before)][-1] == GROUP
    assert page1_before.count(PIN) == 0 and page1_before.count(SID) == 0
    assert imbalance(page2_before) == (0, 0), imbalance(page2_before)
    with open(READ1, 'rb') as f:
        assert f.read() == page1_bytes, 'page 1 bytes changed on a re-run'
    with open(READ2, 'rb') as f:
        assert f.read() == page2_bytes, 'page 2 bytes changed on a re-run'
    print('already applied')
    if DRY:
        print('dry run: nothing written')
    report_header()
    report_re_run()
    sys.exit(0)

assert len(P2_BEFORE) == P2_SECTIONS_BEFORE, len(P2_BEFORE)
assert list(P2_BEFORE) == EXISTING, list(P2_BEFORE)
assert len(set(P2_BEFORE)) == P2_SECTIONS_BEFORE
assert page2_before.count(PIN) == 0
assert page2_before.count(GROUP_H) == 0, page2_before.count(GROUP_H)
assert nav_before.count('<a href="#') == P2_SECTIONS_BEFORE
assert nav_before.count(LINK) == 0
assert page2_before.count('<div class="stage">') == P2_SECTIONS_BEFORE
assert SID not in P2_BEFORE
for sid in EXISTING:
    assert P2_BEFORE[sid].count(PIN) == 0, sid
assert re.findall(r'<p class="group-h">(.*?)</p>', page2_before)[-1] == 'Devices (continued)'
assert page2_before.index(P2_BEFORE[EXISTING[-1]]) < page2_before.index('<p class="note">')

page2_after = page2.add_group(GROUP, page2_before)
page2_after = page2.insert_section(page2_after, NEW_SECTION, None, TITLE)
assert page2_after != page2_before
assert page2_after.startswith(page2.SKELETON_HEAD)
assert page2_after.endswith(page2.SKELETON_TAIL)
assert not page2_after.endswith('\n')
assert page2_after.count('<!doctype html>') == 1
assert page2_after.count('</body></html>') == 1
assert page2_after.count(GROUP_H) == 1, page2_after.count(GROUP_H)
assert page2_after.count(PIN) == 1, page2_after.count(PIN)
assert page2_after.count(LINK) == 1, page2_after.count(LINK)
assert page2_after.count(SID) == 2, page2_after.count(SID)
assert page2_after.count('<p class="note">') == 1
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
assert P2_AFTER[SID].count(PIN) == 1
assert P2_AFTER[SID].count('Naming the branch…') == 2  # status line and caption
assert P2_AFTER[SID].count('Fix the login redirect on expired sessions') == 1
assert re.findall(r'sbb-label">([^<]*)</span>', P2_AFTER[SID]) == ['Planned']

nav_after = re.search(r'<nav class="toc".*?</nav>', page2_after, re.S).group(0)
assert nav_before[:-len('</nav>')] + LINK + '</nav>' == nav_after, 'nav changed'
assert nav_after.count('<a href="#') == P2_SECTIONS_AFTER

# The new group is after the last existing group, and its frame follows the heading,
# before the footer note.
last_existing = P2_BEFORE[EXISTING[-1]]
assert page2_after.index(last_existing) < page2_after.index(GROUP_H)
assert page2_after.index(GROUP_H) < page2_after.index(NEW_SECTION)
assert page2_after.index(NEW_SECTION) + len(NEW_SECTION) == page2_after.index(
    '<p class="note">'), 'the new section is not the last thing before the note'
assert re.findall(r'<p class="group-h">(.*?)</p>', page2_after) == (
    ['Settings · Maintenance (continued)', 'Editor: the comment peek card',
     'Add a project: icon and publish at creation', 'Issues (continued)',
     'Devices (continued)', GROUP])

# Stripping the one section, the one heading and the one link gives the input byte
# for byte: no existing page-2 section or whitespace changed.
stripped = page2_after
assert stripped.count(NEW_SECTION) == 1
stripped = stripped.replace(NEW_SECTION, '', 1)
assert stripped.count(GROUP_ADD) == 1
stripped = stripped.replace(GROUP_ADD, '', 1)
assert stripped.count(LINK) == 1
stripped = stripped.replace(LINK, '', 1)
assert stripped == page2_before, 'page 2 changed beyond the new group, section and link'

head = page2_before[:page2_before.index('<nav class="toc"')]
foot = page2_before[page2_before.index('<p class="note">'):]
assert page2_after.startswith(head), 'page 2 head changed'
assert page2_after.endswith(foot), 'page 2 footer changed'
assert page2_after.count('<title>Orbyn Engineer Designs 2</title>') == 1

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

page2_after_bytes = page2_after.encode('utf-8')
page2_after_len = len(page2_after_bytes)
expected_p2_delta = (len(NEW_SECTION.encode('utf-8')) + len(GROUP_ADD.encode('utf-8'))
                     + len(LINK.encode('utf-8')))
page2_delta = page2_after_len - len(page2_bytes)
assert page2_delta == expected_p2_delta, (page2_delta, expected_p2_delta)
assert 0 < page2_delta < PAGE2_GROWTH_LIMIT, (page2_delta, PAGE2_GROWTH_LIMIT)
assert page2_after_len < PAGE2_HARD_LIMIT, (page2_after_len, PAGE2_HARD_LIMIT)
page2_after_sha = sha256(page2_after_bytes)


def report():
    print('page 1 sections: %d (unchanged)' % P1_SECTIONS)
    print('page 1 bytes: %d (unchanged)' % len(page1_bytes))
    print('page 1 sha256 before/after: %s / %s'
          % (page1_sha, sha256(page1_after_bytes)))
    print('page 1 pin count: %d -> %d' % (page1_before.count(PIN),
                                          page1_after.count(PIN)))
    print('page 2 sections: %d -> %d (added 1)'
          % (P2_SECTIONS_BEFORE, len(page2.read_sections(page2_after))))
    print('page 2 section id: %s' % SID)
    print('page 2 section title: %s' % TITLE)
    print('page 2 label: Planned')
    print('page 2 existing sections byte-identical: %d' % len(EXISTING))
    print('page 2 toc links: %d -> %d (added 1)'
          % (page2_before.count('<a href="#'), page2_after.count('<a href="#')))
    print('page 2 group headings: %d -> %d (added 1: %s)'
          % (len(re.findall(r'<p class="group-h">', page2_before)),
             len(re.findall(r'<p class="group-h">', page2_after)), GROUP))
    print('page 2 group heading: %s (count %d)' % (GROUP, page2_after.count(GROUP_H)))
    print('page 2 pin count: %d -> %d' % (page2_before.count(PIN),
                                          page2_after.count(PIN)))
    print('page 2 new section bytes: %d' % len(NEW_SECTION.encode('utf-8')))
    print('page 2 group heading and link bytes: %d'
          % (len(GROUP_ADD.encode('utf-8')) + len(LINK.encode('utf-8'))))
    print('page 2 bytes: %d -> %d (delta %+d; limit +%d)'
          % (len(page2_bytes), page2_after_len, page2_delta, PAGE2_GROWTH_LIMIT))
    print('page 2 sha256 before: %s' % page2_sha_before)
    print('page 2 sha256 after:  %s' % page2_after_sha)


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
    write_text(PAGE2, page2_after)
    print('page 2 updated: %s' % PAGE2)

with open(READ1, 'rb') as f:
    assert f.read() == page1_after_bytes, 'page 1 changed'
if WRITE2:
    with open(WRITE2, 'rb') as f:
        assert f.read() == page2_after_bytes, 'page 2 did not write back byte for byte'
    assert sha256(open(WRITE2, 'rb').read()) == page2_after_sha
else:
    with open(READ2, 'rb') as f:
        assert f.read() == page2_bytes, 'page 2 changed without being written'

report_header()
report()
print('page 1 sha256 after: %s' % page1_sha)
print('page 2 sha256 after: %s' % page2_after_sha)
