#!/usr/bin/env python3
"""Engineer, pass 231: the narrow comment card, focus behaviour and the publish row note.

Page 2 (artifacts/engineer-designs-2.html) is patched in place; page 1 is only read
and its bytes are asserted unchanged. The page-2 helpers and the --out-page2 dry-run
argument follow kit/fix_engineer_pass_227.py.

Edits, each inside its own <section>:
  editor-comment-peek-narrow   the card moves 8 px right and narrows by 16 px; the
                               caption says "minus 16 px"; the one pin sentence is added
  editor-comment-peek          the caption no longer says Tab stays inside the card
  add-project-new-options      one trailing sentence about the publish row
  add-project-new-publish      the same sentence, once

The pin is a trailing sentence in the caption of the first section this pass edits
(editor-comment-peek-narrow). Passes 227 and 229 use a pin in the caption of frames
they create, not frames they edit, so their placement is not the edited-frame rule.

Idempotent via the pin "Pass 231 (app origin/main 647b1a52)": a second run prints
"already applied" and writes nothing. All counts asserted.
"""
import hashlib
import os
import re
import sys

import page2

PIN = 'Pass 231 (app origin/main 647b1a52)'
NARROW = 'editor-comment-peek-narrow'
PEEK = 'editor-comment-peek'
OPTIONS = 'add-project-new-options'
PUBLISH = 'add-project-new-publish'
SECTIONS = (NARROW, PEEK, OPTIONS, PUBLISH)

OLD_CARD = 'left:52px;top:194px;width:261px;padding:10px 12px;gap:8px'
NEW_CARD = 'left:60px;top:194px;width:245px;padding:10px 12px;gap:8px'
OLD_WIDTH = 'minus 8 px on each side'
NEW_WIDTH = 'minus 16 px on each side'
OLD_FOCUS = 'focus goes to the card and Tab stays inside it until it closes.'
NEW_FOCUS = ('focus goes to the card, and Tab moves on to the next control: '
             'the card does not trap focus.')
EXTRA = ('The publish row is not drawn until the app can publish a repository '
         '(the service’s publish_repo call); until then the dialog looks like add-project-new-no-host.')

TRAP_RE = re.compile(r'\b(?:trap|trapped)\b|stays inside', re.I)


def arg(name):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else None


if arg('--out-page2'):
    page2.PAGE2 = os.path.abspath(arg('--out-page2'))

assert os.path.abspath(page2.PAGE2) != os.path.abspath(page2.PAGE1), 'refusing to write page 1'


def sub1(s, old, new, what):
    assert old, what
    n = s.count(old)
    assert n == 1, '%s: expected exactly 1 occurrence, found %d' % (what, n)
    return s.replace(old, new)


def caption_of(sec, what):
    """The section's caption paragraph, without its <p> or </p>."""
    m = re.search(r'<p>(.*?)</p>', sec, re.S)
    assert m, '%s: no caption paragraph' % what
    cap = m.group(1)
    assert '<' not in cap and '>' not in cap, '%s: caption has markup' % what
    return m, cap


def replace_caption(sec, old_cap, new_cap, what):
    return sub1(sec, '<p>%s</p>' % old_cap, '<p>%s</p>' % new_cap, what)


def section_at(html, pos):
    for m in re.finditer(r'<section id="([^"]+)">.*?</section>', html, re.S):
        if m.start() <= pos < m.end():
            return m.group(1)
    return '(outside sections)'


# ------------------------------------------------------------------------------------------------ read
page2_before = open(page2.PAGE2, encoding='utf-8').read()
assert page2_before.startswith(page2.SKELETON_HEAD), 'page 2 does not start with the skeleton'
assert page2_before.endswith(page2.SKELETON_TAIL), 'page 2 does not end with the skeleton tail'
assert page2_before.count('<!doctype html>') == 1, 'page 2 doctype count'
assert page2_before.count('</body></html>') == 1, 'page 2 closing count'

page1_before = open(page2.PAGE1, 'rb').read()
page1_sha = hashlib.sha256(page1_before).hexdigest()

if PIN in page2_before:
    assert page2_before.count(PIN) == 1, ('pin count', page2_before.count(PIN))
    P2 = page2.read_sections(page2_before)
    assert NARROW in P2 and PIN in P2[NARROW], 'pin is not in %s' % NARROW
    assert open(page2.PAGE1, 'rb').read() == page1_before, 'page 1 changed'
    print('already applied')
    sys.exit(0)

assert page2_before.count(PIN) == 0, ('pin without applying', page2_before.count(PIN))

P2 = page2.read_sections(page2_before)
for sid in SECTIONS:
    assert sid in P2, 'missing section %s' % sid
# The two other peek captions are checked for trap words below; their ids must exist.
for sid in ('editor-comment-peek-stale', 'editor-comment-peek-flip'):
    assert sid in P2, 'missing section %s' % sid

old = {sid: P2[sid] for sid in SECTIONS}
before_counts = {
    'card style': page2_before.count(OLD_CARD),
    'minus 8 px': page2_before.count(OLD_WIDTH),
    'Tab stays inside': page2_before.count(OLD_FOCUS),
    'extra sentence': page2_before.count(EXTRA),
}
assert before_counts == {
    'card style': 1,
    'minus 8 px': 1,
    'Tab stays inside': 1,
    'extra sentence': 0,
}, before_counts

# The one occurrence this pass replaces is not an "other" trap word.
target_focus_at = page2_before.index(OLD_FOCUS)
other_traps = []
for m in TRAP_RE.finditer(page2_before):
    if target_focus_at <= m.start() and m.end() <= target_focus_at + len(OLD_FOCUS):
        continue
    sid = section_at(page2_before, m.start())
    start = max(0, m.start() - 60)
    end = min(len(page2_before), m.end() + 60)
    context = re.sub(r'\s+', ' ', page2_before[start:end]).strip()
    other_traps.append((sid, m.group(0), context))

# ------------------------------------------------------------------------------------------------ 1. narrow card
sec = old[NARROW]
assert sec.count(OLD_CARD) == 1, ('narrow card style', sec.count(OLD_CARD))
assert sec.count('class="menu cmt-peek"') == 1, 'narrow card is not the peek card'
m, cap = caption_of(sec, NARROW)
assert sec.count(OLD_WIDTH) == 1, ('narrow caption width', sec.count(OLD_WIDTH))
assert cap.count(OLD_WIDTH) == 1, ('narrow caption width in caption', cap.count(OLD_WIDTH))
assert PIN not in cap, 'narrow caption already has the pin'
new_cap = sub1(cap, OLD_WIDTH, NEW_WIDTH, 'narrow caption width')
assert new_cap.count(NEW_WIDTH) == 1 and new_cap.count(OLD_WIDTH) == 0
new_cap = new_cap.rstrip() + ' ' + PIN + '.'
assert new_cap.count(PIN) == 1 and new_cap.endswith(PIN + '.')
sec = sub1(sec, OLD_CARD, NEW_CARD, 'narrow card style')
sec = replace_caption(sec, cap, new_cap, 'narrow caption')
assert sec.count(OLD_CARD) == 0 and sec.count(NEW_CARD) == 1
assert sec.count(OLD_WIDTH) == 0 and sec.count(NEW_WIDTH) == 1
assert sec.count(PIN) == 1
new = {NARROW: sec}

# ------------------------------------------------------------------------------------------------ 2. focus sentence
sec = old[PEEK]
assert sec.count(OLD_FOCUS) == 1, ('peek focus sentence', sec.count(OLD_FOCUS))
m, cap = caption_of(sec, PEEK)
assert cap.count(OLD_FOCUS) == 1, ('peek focus sentence in caption', cap.count(OLD_FOCUS))
assert PIN not in cap, 'peek caption must not carry the pin'
new_cap = sub1(cap, OLD_FOCUS, NEW_FOCUS, 'peek focus sentence')
assert new_cap.count(NEW_FOCUS) == 1 and new_cap.count(OLD_FOCUS) == 0
assert 'trap' in NEW_FOCUS
sec = replace_caption(sec, cap, new_cap, 'peek caption')
assert sec.count(OLD_FOCUS) == 0 and sec.count(NEW_FOCUS) == 1
assert sec.count(PIN) == 0
new[PEEK] = sec

# ------------------------------------------------------------------------------------------------ 3. publish row
for sid in (OPTIONS, PUBLISH):
    sec = old[sid]
    m, cap = caption_of(sec, sid)
    assert sec.count(EXTRA) == 0, ('extra sentence already present', sid)
    assert cap.count(EXTRA) == 0, ('extra sentence in caption', sid)
    new_cap = cap.rstrip() + ' ' + EXTRA
    assert new_cap.count(EXTRA) == 1 and new_cap.endswith(EXTRA)
    sec = replace_caption(sec, cap, new_cap, sid + ' caption')
    assert sec.count(EXTRA) == 1, sid
    assert sec.count(PIN) == 0, sid
    new[sid] = sec

# ------------------------------------------------------------------------------------------------ rebuild
page2_after = page2_before
for sid in SECTIONS:
    page2_after = sub1(page2_after, old[sid], new[sid], 'section ' + sid)

P2_AFTER = page2.read_sections(page2_after)
assert list(P2_AFTER) == list(P2), 'section ids or order changed'
for sid in P2_AFTER:
    if sid not in SECTIONS:
        assert P2_AFTER[sid] == P2[sid], 'section changed outside the edit list: %s' % sid
for sid in SECTIONS:
    assert P2_AFTER[sid] == new[sid], sid

# Reversing only the four section edits must give the input back byte for byte.
stripped = page2_after
for sid in SECTIONS:
    stripped = stripped.replace(new[sid], old[sid], 1)
assert stripped == page2_before, 'page 2 changed outside the four sections'

assert page2_after.count(PIN) == 1, ('pin count', page2_after.count(PIN))
assert PIN in P2_AFTER[NARROW], 'pin is not in the first edited section'
for sid in (PEEK, OPTIONS, PUBLISH):
    assert PIN not in P2_AFTER[sid], 'pin in another section: %s' % sid
assert P2_AFTER[NARROW].count(NEW_CARD) == 1
assert P2_AFTER[NARROW].count(NEW_WIDTH) == 1
assert P2_AFTER[PEEK].count(NEW_FOCUS) == 1
assert P2_AFTER[OPTIONS].count(EXTRA) == 1
assert P2_AFTER[PUBLISH].count(EXTRA) == 1
assert page2_after.count(EXTRA) == 2, page2_after.count(EXTRA)
assert page2_after.count(OLD_FOCUS) == 0
assert page2_after.count(OLD_WIDTH) == 0
assert page2_after.count(OLD_CARD) == 0

# Page 1 is untouched. Its sections and bytes are still exactly what was read.
assert open(page2.PAGE1, 'rb').read() == page1_before, 'page 1 changed'
assert hashlib.sha256(open(page2.PAGE1, 'rb').read()).hexdigest() == page1_sha

# ------------------------------------------------------------------------------------------------ write
page2.write_page2(page2_after)
assert open(page2.PAGE2, encoding='utf-8').read() == page2_after
assert open(page2.PAGE1, 'rb').read() == page1_before, 'page 1 changed after write'

print('page 2 updated')
print('sections edited (%d): %s' % (len(SECTIONS), ', '.join(SECTIONS)))
print('%s: card style 1, caption width 1, pin sentence 1' % NARROW)
print('%s: focus sentence 1' % PEEK)
print('%s: extra sentence 1' % OPTIONS)
print('%s: extra sentence 1' % PUBLISH)
print('replacements: 3; appended sentences: 3; pin sentences: 1')
print('pin count in page 2: %d' % page2_after.count(PIN))
print('extra sentence count in page 2: %d' % page2_after.count(EXTRA))
print('other trap/trapped/stays inside occurrences: %d' % len(other_traps))
for sid, word, context in other_traps:
    print('  %s: %r in %r' % (sid, word, context))
print('page 1 sha256: %s (unchanged)' % page1_sha)
print('page 2 bytes: %d' % os.path.getsize(page2.PAGE2))
