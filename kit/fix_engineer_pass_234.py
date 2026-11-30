#!/usr/bin/env python3
"""Engineer, pass 234: Ask Crew to fix goes to Beta; two stale summaries say built.

Page 1 (artifacts/engineer-designs.html) is patched in place, in four sections:
  block-ask-crew    h2 label Planned -> Beta; the opening sentence becomes
                    "Beta. Built in pull request #2011 (app main 56806c22a)."; the
                    block-foot sentence loses "The button is built in that pull
                    request: "; the judgment sentence names the designer; the
                    caption gains " Pass 234 (app origin/main 56806c22a)."
  block-start-crew  h2 label Planned -> Beta; the same opening sentence and the same
                    new caption pin; every other word of the caption is unchanged
  block-default     "Ask Crew to fix is Planned, not built, and is marked in the
                    picture (block-ask-crew, block-start-crew)." becomes
                    "Ask Crew to fix is built (block-ask-crew, block-start-crew)."
  block-send-chip   "Ask Crew to fix is Planned, not built, and marked in the picture
                    (block-ask-crew)." becomes "Ask Crew to fix is built
                    (block-ask-crew)."

The pin "Pass 234 (app origin/main 56806c22a)" is the trailing sentence of the two
Beta captions only: exactly one per section, two in the file after the first run. It
is not added to block-default or block-send-chip. A second run prints
"already applied" and writes nothing.

Nothing outside these four sections changes: reversing every replacement restores
the input text byte for byte. The final page must stay under 16,700,000 bytes (the
hard limit is 16,777,216); the actual byte delta must also be within 200 bytes of
the sum of the replacement length differences.

--dry-run exercises every assertion and prints the counts without writing.
"""
import hashlib
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(ROOT, 'artifacts', 'engineer-designs.html')

PIN = 'Pass 234 (app origin/main 56806c22a)'
BETA_SECTIONS = ('block-ask-crew', 'block-start-crew')
STALE_SECTIONS = ('block-default', 'block-send-chip')
SECTIONS = BETA_SECTIONS + STALE_SECTIONS
ASK = 'block-ask-crew'
START = 'block-start-crew'
EXPECTED_SECTIONS = 1733
PAGE_LIMIT = 16_700_000
HARD_LIMIT = 16_777_216

LABEL_OLD = '<span class="sbb-label">Planned</span>'
LABEL_NEW = '<span class="sbb-label">Beta</span>'
OPEN_OLD = 'Planned until pull request #2011 merges, then Beta. '
OPEN_NEW = 'Beta. Built in pull request #2011 (app main 56806c22a). '
BUTTON_OLD = 'The button is built in that pull request: on a finished block'
BUTTON_NEW = 'On a finished block'
JUDGE_OLD = ' Judged from the code; not seen rendered.'
JUDGE_NEW = (' Judged from the code; the designer has not seen the dialog rendered '
             'in the app.')
PIN_OLD = ' Pass 232 (app origin/main 4b3bdb8cb).'
PIN_NEW = PIN_OLD + ' ' + PIN + '.'

STALE_DEFAULT_OLD = ('Ask Crew to fix is Planned, not built, and is marked in the '
                     'picture (block-ask-crew, block-start-crew).')
STALE_DEFAULT_NEW = 'Ask Crew to fix is built (block-ask-crew, block-start-crew).'
STALE_SEND_OLD = ('Ask Crew to fix is Planned, not built, and marked in the picture '
                  '(block-ask-crew).')
STALE_SEND_NEW = 'Ask Crew to fix is built (block-ask-crew).'
STALE = {
    'block-default': (STALE_DEFAULT_OLD, STALE_DEFAULT_NEW),
    'block-send-chip': (STALE_SEND_OLD, STALE_SEND_NEW),
}

# Every replacement, and how many times the script makes it. Their summed byte
# difference is the delta the page is expected to have.
REPLACEMENTS = (
    ('h2 label', LABEL_OLD, LABEL_NEW, 2),
    ('opening sentence', OPEN_OLD, OPEN_NEW, 2),
    ('block-ask-crew button phrase', BUTTON_OLD, BUTTON_NEW, 1),
    ('block-ask-crew judgment', JUDGE_OLD, JUDGE_NEW, 1),
    ('caption pin', PIN_OLD, PIN_NEW, 2),
    ('block-default stale sentence', STALE_DEFAULT_OLD, STALE_DEFAULT_NEW, 1),
    ('block-send-chip stale sentence', STALE_SEND_OLD, STALE_SEND_NEW, 1),
)
EXPECTED_DELTA = sum((len(new.encode('utf-8')) - len(old.encode('utf-8'))) * count
                     for _, old, new, count in REPLACEMENTS)

assert PAGE_LIMIT < HARD_LIMIT
assert len(LABEL_NEW) - len(LABEL_OLD) == -3
assert len(OPEN_NEW) - len(OPEN_OLD) == 4
assert len(BUTTON_NEW) - len(BUTTON_OLD) == -42
assert len(JUDGE_NEW) - len(JUDGE_OLD) == 39
assert len(PIN_NEW) - len(PIN_OLD) == 38
assert len(STALE_DEFAULT_NEW) - len(STALE_DEFAULT_OLD) == -43
assert len(STALE_SEND_NEW) - len(STALE_SEND_OLD) == -40
assert EXPECTED_DELTA == -8, EXPECTED_DELTA


def read_section(text, sid):
    marker = '<section id="%s">' % sid
    n = text.count(marker)
    assert n == 1, (sid, 'marker count', n)
    start = text.index(marker)
    end = text.index('</section>', start) + len('</section>')
    sec = text[start:end]
    assert sec.startswith(marker), sid
    assert sec.endswith('</section>'), sid
    assert sec.count('<section') == 1, (sid, 'nested section')
    assert sec.count('</section>') == 1, (sid, 'nested section close')
    return sec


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


def sub1(s, old, new, what):
    assert old, what
    n = s.count(old)
    assert n == 1, ('%s: expected exactly 1 occurrence, found %d' % (what, n))
    return s.replace(old, new, 1)


def edit_beta_section(sec, sid):
    h2_start, h2_end, p_start, p_end, cap = h2_and_caption(sec, sid)
    assert cap.count(PIN) == 0, (sid, 'pin already in caption')
    assert cap.count(PIN_OLD) == 1, (sid, 'old pin count', cap.count(PIN_OLD))
    assert cap.endswith(PIN_OLD), (sid, 'old pin is not the caption ending')

    assert sec.count(LABEL_OLD) == 1, (sid, 'Planned label count', sec.count(LABEL_OLD))
    h2 = sec[h2_start:h2_end]
    assert h2.count(LABEL_OLD) == 1, (sid, 'Planned label is not in the h2')
    h2_new = h2.replace(LABEL_OLD, LABEL_NEW, 1)

    para = cap
    assert sec.count(OPEN_OLD) == 1, (sid, 'opening count', sec.count(OPEN_OLD))
    para = sub1(para, OPEN_OLD, OPEN_NEW, sid + ' opening')
    if sid == ASK:
        assert sec.count(BUTTON_OLD) == 1, (sid, 'button phrase count', sec.count(BUTTON_OLD))
        assert sec.count(JUDGE_OLD) == 1, (sid, 'judgment count', sec.count(JUDGE_OLD))
        para = sub1(para, BUTTON_OLD, BUTTON_NEW, sid + ' button phrase')
        para = sub1(para, JUDGE_OLD, JUDGE_NEW, sid + ' judgment')
    else:
        assert sec.count(BUTTON_OLD) == 0, (sid, 'start caption must not carry the button phrase')
        assert sec.count(JUDGE_OLD) == 0, (sid, 'start caption must not carry the judgment')
    para = sub1(para, PIN_OLD, PIN_NEW, sid + ' pin')
    assert para.endswith(PIN_NEW), (sid, 'new pin is not the caption ending')
    assert para.count(PIN) == 1, (sid, 'new pin count in caption', para.count(PIN))

    out = sec[:h2_start] + h2_new + sec[h2_end:p_start] + para + sec[p_end:]
    assert out[:h2_start] == sec[:h2_start], (sid, 'text before the h2 changed')
    assert out.count(LABEL_OLD) == 0, (sid, 'Planned label still present')
    assert out.count(LABEL_NEW) == 1, (sid, 'Beta label count', out.count(LABEL_NEW))
    assert out.count(OPEN_OLD) == 0, (sid, 'old opening still present')
    assert out.count(OPEN_NEW) == 1, (sid, 'new opening count', out.count(OPEN_NEW))
    assert out.count(PIN) == 1, (sid, 'new pin count in section', out.count(PIN))
    return out


def reverse_beta_section(sec, sid):
    rev = sec
    if sid == ASK:
        rev = sub1(rev, JUDGE_NEW, JUDGE_OLD, sid + ' reverse judgment')
        rev = sub1(rev, BUTTON_NEW, BUTTON_OLD, sid + ' reverse button phrase')
    rev = sub1(rev, OPEN_NEW, OPEN_OLD, sid + ' reverse opening')
    rev = sub1(rev, LABEL_NEW, LABEL_OLD, sid + ' reverse label')
    rev = sub1(rev, PIN_NEW, PIN_OLD, sid + ' reverse pin')
    return rev


def edit_stale_section(sec, sid):
    old, new = STALE[sid]
    assert sec.count(PIN) == 0, (sid, 'must not carry the pass 234 pin')
    assert sec.count(PIN_OLD) == 0, (sid, 'must not carry the pass 232 pin')
    assert sec.count(old) == 1, (sid, 'stale sentence count', sec.count(old))
    assert sec.count(new) == 0, (sid, 'new sentence already present')
    out = sub1(sec, old, new, sid + ' stale sentence')
    assert out.count(old) == 0, (sid, 'stale sentence still present')
    assert out.count(new) == 1, (sid, 'new sentence count', out.count(new))
    assert out.count(PIN) == 0 and out.count(PIN_OLD) == 0, (sid, 'pin added to stale caption')
    assert out.endswith('</section>'), sid
    return out


def reverse_stale_section(sec, sid):
    old, new = STALE[sid]
    return sub1(sec, new, old, sid + ' reverse stale sentence')


def section_ids(text):
    return re.findall(r'<section id="([^"]+)">', text)


with open(PAGE, encoding='utf-8', newline='') as f:
    before = f.read()
before_bytes = before.encode('utf-8')
with open(PAGE, 'rb') as f:
    assert f.read() == before_bytes, 'utf-8 round trip is not byte-identical'
before_len = len(before_bytes)
before_sha = hashlib.sha256(before_bytes).hexdigest()

assert before.startswith('<title>Orbyn Engineer Designs</title>'), 'not page 1'
assert not before.startswith('<!doctype html>'), 'page 1 must not carry a doctype'
assert before.count('<section id=') == EXPECTED_SECTIONS, before.count('<section id=')
assert before.count('</section>') == EXPECTED_SECTIONS, before.count('</section>')
BEFORE_IDS = section_ids(before)
assert len(BEFORE_IDS) == EXPECTED_SECTIONS, len(BEFORE_IDS)
assert len(set(BEFORE_IDS)) == EXPECTED_SECTIONS, 'section ids are not unique'
assert before.count(PIN_OLD) == 3, ('pass 232 pin count', before.count(PIN_OLD))
for sid in SECTIONS:
    assert before.count('<section id="%s">' % sid) == 1, sid

if PIN in before:
    assert before.count(PIN) == 2, ('pin count', before.count(PIN))
    old_secs = {sid: read_section(before, sid) for sid in SECTIONS}
    for sid in BETA_SECTIONS:
        sec = old_secs[sid]
        _, _, _, _, cap = h2_and_caption(sec, sid)
        assert sec.count(PIN) == 1, (sid, 'pin count in section', sec.count(PIN))
        assert cap.count(PIN) == 1, (sid, 'pin count in caption', cap.count(PIN))
        assert cap.endswith(PIN_NEW), (sid, 'caption does not end with both pins')
        assert sec.count(PIN_OLD) == 1, (sid, 'pass 232 pin count', sec.count(PIN_OLD))
        assert sec.count(LABEL_OLD) == 0, (sid, 'Planned label still present')
        assert sec.count(LABEL_NEW) == 1, (sid, 'Beta label count', sec.count(LABEL_NEW))
        assert sec.count(OPEN_OLD) == 0, (sid, 'old opening still present')
        assert sec.count(OPEN_NEW) == 1, (sid, 'new opening count', sec.count(OPEN_NEW))
        if sid == ASK:
            assert sec.count(BUTTON_OLD) == 0, (sid, 'old button phrase still present')
            assert sec.count(BUTTON_NEW) == 1, (sid, 'new button phrase count')
            assert sec.count(JUDGE_OLD) == 0, (sid, 'old judgment still present')
            assert sec.count(JUDGE_NEW) == 1, (sid, 'new judgment count')
        else:
            assert sec.count(BUTTON_OLD) == 0 and sec.count(JUDGE_OLD) == 0, sid
        assert sec.endswith('</section>'), sid
    for sid in STALE_SECTIONS:
        sec = old_secs[sid]
        old, new = STALE[sid]
        assert sec.count(PIN) == 0, (sid, 'pass 234 pin on a stale caption', sec.count(PIN))
        assert sec.count(PIN_OLD) == 0, (sid, 'pass 232 pin on a stale caption')
        assert sec.count(old) == 0, (sid, 'stale sentence still present')
        assert sec.count(new) == 1, (sid, 'new sentence count', sec.count(new))
        assert sec.endswith('</section>'), sid
    with open(PAGE, 'rb') as f:
        assert f.read() == before_bytes, 'page 1 changed'
    assert before_len < PAGE_LIMIT, ('page over the limit', before_len, PAGE_LIMIT)
    print('already applied')
    print('sections edited (4): %s' % ', '.join(SECTIONS))
    print('pin count: 2 (block-ask-crew and block-start-crew only)')
    print('stale sentences fixed: 2 (block-default and block-send-chip)')
    print('pass 232 pin count: 3')
    print('Planned labels in the beta sections: 0')
    print('Beta labels in the beta sections: 2')
    print('bytes before: %d' % before_len)
    print('bytes after: %d (unchanged)' % before_len)
    print('page limit: %d; headroom: %d' % (PAGE_LIMIT, PAGE_LIMIT - before_len))
    print('sha256 before: %s' % before_sha)
    print('sha256 after: %s' % before_sha)
    sys.exit(0)

assert before.count(PIN) == 0, ('pin without applying', before.count(PIN))
assert before.count(OPEN_OLD) == 2, ('old opening count', before.count(OPEN_OLD))
for sid in STALE_SECTIONS:
    old, new = STALE[sid]
    assert before.count(old) == 1, (sid, 'stale sentence count', before.count(old))
    assert before.count(new) == 0, (sid, 'new sentence already present', before.count(new))

old = {sid: read_section(before, sid) for sid in SECTIONS}
new = {}
for sid in BETA_SECTIONS:
    new[sid] = edit_beta_section(old[sid], sid)
for sid in STALE_SECTIONS:
    new[sid] = edit_stale_section(old[sid], sid)

# Each section reverses to its input byte for byte.
for sid in BETA_SECTIONS:
    assert reverse_beta_section(new[sid], sid) == old[sid], (sid, 'section changed beyond the replacements')
for sid in STALE_SECTIONS:
    assert reverse_stale_section(new[sid], sid) == old[sid], (sid, 'section changed beyond the replacements')

after = before
for sid in SECTIONS:
    assert after.count(old[sid]) == 1, (sid, 'old section count', after.count(old[sid]))
    after = after.replace(old[sid], new[sid], 1)
assert after != before
assert section_ids(after) == BEFORE_IDS, 'section ids or order changed'
assert after.count('<section id=') == EXPECTED_SECTIONS
assert after.count('</section>') == EXPECTED_SECTIONS
assert after.count(PIN) == 2, ('pin count', after.count(PIN))
assert after.count(PIN_OLD) == 3, ('pass 232 pin count', after.count(PIN_OLD))
assert after.count(OPEN_OLD) == 0, 'old opening still present'
assert after.count(OPEN_NEW) == 2, ('new opening count', after.count(OPEN_NEW))
assert after.count(STALE_DEFAULT_OLD) == 0 and after.count(STALE_SEND_OLD) == 0
assert after.count(STALE_DEFAULT_NEW) == 1 and after.count(STALE_SEND_NEW) == 1

# Reversing every replacement gives the input back byte for byte: nothing outside
# the four edited sections moved.
reversed_text = after
for sid in SECTIONS:
    assert reversed_text.count(new[sid]) == 1, (sid, 'new section count', reversed_text.count(new[sid]))
    reversed_text = reversed_text.replace(new[sid], old[sid], 1)
assert reversed_text == before, 'page 1 changed outside the four sections'

after_bytes = after.encode('utf-8')
after_len = len(after_bytes)
assert after_len < PAGE_LIMIT, ('page over the limit', after_len, PAGE_LIMIT)
delta = after_len - before_len
assert abs(delta - EXPECTED_DELTA) <= 200, (
    'byte delta differs from the replacement sum', delta, EXPECTED_DELTA)
after_sha = hashlib.sha256(after_bytes).hexdigest()

if '--dry-run' in sys.argv:
    print('dry run: page 1 not written')
else:
    with open(PAGE, 'w', encoding='utf-8', newline='') as f:
        f.write(after)
    assert os.path.getsize(PAGE) == after_len, (os.path.getsize(PAGE), after_len)
    with open(PAGE, 'rb') as f:
        assert f.read() == after_bytes, 'page 1 did not write back byte for byte'
    with open(PAGE, encoding='utf-8', newline='') as f:
        assert f.read() == after, 'page 1 did not read back as written'
    print('page 1 updated: %s' % PAGE)

print('sections edited (4): %s' % ', '.join(SECTIONS))
print('h2 label Planned -> Beta: 2 (one in each beta section)')
print('opening sentence replaced: 2 (one in each beta section)')
print('block-ask-crew button phrase removed: 1')
print('block-ask-crew judgment sentence replaced: 1')
print('caption pins added: 2 (block-ask-crew and block-start-crew only)')
print('stale sentence fixed in block-default: 1')
print('stale sentence fixed in block-send-chip: 1')
print('pin count: %d -> %d (one in each beta caption)' % (before.count(PIN), after.count(PIN)))
print('pass 232 pin count: %d -> %d' % (before.count(PIN_OLD), after.count(PIN_OLD)))
print('Planned labels in the beta sections: 2 -> 0')
print('Beta labels in the beta sections: 0 -> 2')
print('block-ask-crew bytes: %d -> %d'
      % (len(old[ASK].encode('utf-8')), len(new[ASK].encode('utf-8'))))
print('block-start-crew bytes: %d -> %d'
      % (len(old[START].encode('utf-8')), len(new[START].encode('utf-8'))))
print('block-default bytes: %d -> %d'
      % (len(old['block-default'].encode('utf-8')), len(new['block-default'].encode('utf-8'))))
print('block-send-chip bytes: %d -> %d'
      % (len(old['block-send-chip'].encode('utf-8')), len(new['block-send-chip'].encode('utf-8'))))
print('bytes before: %d' % before_len)
print('bytes after: %d' % after_len)
print('bytes delta: %+d' % delta)
print('expected replacement delta: %+d' % EXPECTED_DELTA)
print('delta vs expected: %+d' % (delta - EXPECTED_DELTA))
print('page limit: %d; headroom: %d' % (PAGE_LIMIT, PAGE_LIMIT - after_len))
print('sha256 before: %s' % before_sha)
print('sha256 after: %s' % after_sha)
