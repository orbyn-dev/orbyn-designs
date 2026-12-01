#!/usr/bin/env python3
"""Engineer, pass 253: retention gains a Run automatically row and a caption.

App pull request #2100 merged (app main 4fdcb0ac4): the retention service can
remove what the rules allow on its own. The pin "Pass 253 (app origin/main
4fdcb0ac4)" is appended once, in the one changed caption.

Page 1 (artifacts/engineer-designs.html), one section:

  s-x-maint-retention the stage gains one row between "Delete old rotated logs"
                      and "Delete now": the label "Run automatically", the note
                      "Removes what the rules above allow, on its own. Off by
                      default.", and a select reading "Off" with the #i-down
                      icon. The caption gains one run after "The preview line
                      shows counts and sizes from the dry run.": the Off /
                      Every 1, 3, 7, 14 or 30 days choices, the unattended
                      removal, "Last run", the wait for a running cleanup pass,
                      app pull request #2100 and the pin.

No h2, TOC link or other change. Every edit is one exact replacement inside the
section: all bytes outside them, every newline included, are unchanged, and
reversing the replacements restores page 1 byte for byte. Page 1 grows by 771
bytes net (the row 312, the caption 459), inside its 1,500-byte cap. Page 2 is
read only and stays byte-identical: its 26 sections are checked for balance and
size, and its sha256 is printed before and after.

--out-page1 PATH / --out-page2 PATH read those copies instead of the artifacts.
Page 1 is written to --out-page1 when given, or to the artifact; page 2 is never
written. --dry-run exercises every assertion and writes nothing at all. A second
run prints "already applied" and writes nothing. If an exact string is missing,
the caption is printed and the script exits 1 without writing.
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

PIN = 'Pass 253 (app origin/main 4fdcb0ac4)'
PIN_SENTENCE = ' ' + PIN + '.'

SID = 's-x-maint-retention'
MARKER = '<section id="%s">' % SID
H2 = '<h2>Settings · Maintenance: retention</h2>'
CAP_ANCHOR = 'The preview line shows counts and sizes from the dry run.'

CAP_OLD = (
    'How long old browser artifacts and rotated logs are kept. Delete now applies '
    'the rule right away, says what it would delete first, and is red because '
    'it can’t be undone. The preview line shows counts and sizes from the dry run.'
)
CAP_APPEND = (
    ' Run automatically is a select: Off (the default) or Every 1, 3, 7, 14 or '
    '30 days. When it is on, the service removes what the rules allow on its own, '
    'the same as Delete now but without asking, and the result shows under Last '
    'run. A thread that needs a new worktree waits until a running cleanup pass '
    'has finished; nothing is drawn for the wait and there is no error. Built in '
    'app pull request #2100 (app main 4fdcb0ac4). Pass 253 (app origin/main '
    '4fdcb0ac4).'
)
CAP_NEW = CAP_OLD + CAP_APPEND

ROW_OLD = (
    '<div class="srow"><div class="lab2"><b>Delete old rotated logs</b><small>Log '
    'files that are no longer written to</small></div><span class="numin"><span '
    'class="box">7</span><span class="t3">days</span></span></div>'
)
ROW_DELETE = (
    '<div class="srow"><div class="lab2"><b>Delete now</b><small>Would delete 3 '
    'browser artifacts (48 MB) and 1 log (2 MB)</small></div><span '
    'style="color:var(--red)">Delete now…</span></div>'
)
ROW_NEW = (
    '<div class="srow"><div class="lab2"><b>Run automatically</b><small>Removes what '
    'the rules above allow, on its own. Off by default.</small></div>'
    '<span class="sel" role="button" aria-haspopup="listbox" '
    'aria-label="Run automatically">Off<svg class="ic sm" aria-hidden="true">'
    '<use href="#i-down"/></svg></span></div>'
)
JOIN_OLD = ROW_OLD + ROW_DELETE
JOIN_NEW = ROW_OLD + ROW_NEW + ROW_DELETE

# Real counts in the two artifacts, asserted before anything is edited.
EXPECTED_P1_SECTIONS = 1733
EXPECTED_P2_SECTIONS = 26
CAP_DELTA = 688 - 229
ROW_DELTA = 312 - 0
P1_NET = CAP_DELTA + ROW_DELTA
GROWTH_LIMIT = 1_500
PAGE1_LIMIT = 16_777_216
PAGE2_LIMIT = 1_000_000

# Sanity checks on the strings and counts built above.
assert PIN == 'Pass 253 (app origin/main 4fdcb0ac4)'
assert PIN.count('4fdcb0ac4') == 1 and PIN.endswith(')')
assert not PIN.endswith('.') and PIN.count('Pass') == 1
assert PIN.count('app origin/main') == 1
assert len(PIN.encode('utf-8')) == 36, len(PIN.encode('utf-8'))
assert PIN_SENTENCE == ' ' + PIN + '.'
assert PIN_SENTENCE.startswith(' ') and PIN_SENTENCE.endswith(PIN + '.')
assert PIN_SENTENCE.count(PIN) == 1
assert len(PIN_SENTENCE.encode('utf-8')) == 38, len(PIN_SENTENCE.encode('utf-8'))

assert SID == 's-x-maint-retention'
assert MARKER == '<section id="s-x-maint-retention">'
assert H2 == '<h2>Settings · Maintenance: retention</h2>'
assert H2.count('<h2>') == 1 and H2.count('</h2>') == 1
assert CAP_ANCHOR == 'The preview line shows counts and sizes from the dry run.'
assert CAP_ANCHOR.endswith('.') and CAP_ANCHOR.count('dry run') == 1

assert CAP_OLD.startswith('How long old browser artifacts and rotated logs are kept.')
assert CAP_OLD.endswith('The preview line shows counts and sizes from the dry run.')
assert CAP_OLD.count(CAP_ANCHOR) == 1
assert CAP_OLD.count('Delete now') == 1
assert CAP_OLD.count('\u2019') == 1 and CAP_OLD.count('can’t') == 1
assert CAP_OLD.count('\n') == 0 and CAP_OLD.count('\r') == 0
assert CAP_OLD.count('<') == 0 and CAP_OLD.count('>') == 0
assert len(CAP_OLD.encode('utf-8')) == 229

assert CAP_APPEND.startswith(
    ' Run automatically is a select: Off (the default) or Every 1, 3, 7, 14 or '
    '30 days.')
assert CAP_APPEND.endswith('Pass 253 (app origin/main 4fdcb0ac4).')
assert CAP_APPEND.count(PIN) == 1
assert CAP_APPEND.count('Pass 253') == 1
assert CAP_APPEND.count('4fdcb0ac4') == 2
assert CAP_APPEND.count('app main 4fdcb0ac4') == 1
assert CAP_APPEND.count('app origin/main 4fdcb0ac4') == 1
assert CAP_APPEND.count('app pull request #2100') == 1
assert CAP_APPEND.count('#2100') == 1
assert CAP_APPEND.count('Last run') == 1
assert CAP_APPEND.count('Every 1, 3, 7, 14 or 30 days') == 1
assert CAP_APPEND.count('Off (the default)') == 1
assert CAP_APPEND.count('Delete now') == 1
assert CAP_APPEND.count(
    'A thread that needs a new worktree waits until a running cleanup pass has '
    'finished; nothing is drawn for the wait and there is no error.') == 1
assert CAP_APPEND.count('\n') == 0 and CAP_APPEND.count('\r') == 0
assert CAP_APPEND.count('<') == 0 and CAP_APPEND.count('>') == 0
assert CAP_APPEND.count('\u2019') == 0
assert CAP_APPEND.isascii()
assert len(CAP_APPEND.encode('utf-8')) == 459

assert CAP_NEW == CAP_OLD + CAP_APPEND
assert CAP_NEW.count(PIN) == 1
assert CAP_NEW.count(PIN_SENTENCE) == 1
assert CAP_NEW.endswith(PIN_SENTENCE)
assert CAP_NEW.count('Pass 253') == 1
assert CAP_NEW.count('4fdcb0ac4') == 2
assert CAP_NEW.count(CAP_ANCHOR) == 1
assert CAP_NEW.count('Run automatically is a select') == 1
assert CAP_NEW.count('Run automatically') == 1
assert CAP_NEW.count('\n') == 0 and CAP_NEW.count('\r') == 0
assert CAP_NEW.count('<') == 0 and CAP_NEW.count('>') == 0
assert len(CAP_NEW.encode('utf-8')) == 688

assert ROW_NEW.startswith('<div class="srow">')
assert ROW_NEW.endswith('</div>')
assert ROW_NEW.count('<div class="srow">') == 1
assert ROW_NEW.count('<div') == 2
assert ROW_NEW.count('</div>') == 2
assert ROW_NEW.count('class="lab2"') == 1
assert ROW_NEW.count('<small>Removes what the rules above allow, on its own. Off '
                     'by default.</small>') == 1
assert ROW_NEW.count('class="sel"') == 1
assert ROW_NEW.count('role="button"') == 1
assert ROW_NEW.count('aria-haspopup="listbox"') == 1
assert ROW_NEW.count('aria-label="Run automatically"') == 1
assert ROW_NEW.count('href="#i-down"') == 1
assert ROW_NEW.count('class="ic sm"') == 1
assert ROW_NEW.count('>Off<svg') == 1
assert ROW_NEW.count('Run automatically') == 2
assert ROW_NEW.count('Off by default.') == 1
assert ROW_NEW.count('\n') == 0 and ROW_NEW.count('\r') == 0
assert len(ROW_NEW.encode('utf-8')) == 312

assert ROW_OLD.startswith('<div class="srow">') and ROW_OLD.endswith('</div>')
assert ROW_OLD.count('Delete old rotated logs') == 1
assert ROW_OLD.count('class="srow"') == 1
assert ROW_OLD.count('class="numin"') == 1
assert ROW_OLD.count('\n') == 0
assert len(ROW_OLD.encode('utf-8')) == 213

assert ROW_DELETE.startswith('<div class="srow">') and ROW_DELETE.endswith('</div>')
assert ROW_DELETE.count('Delete now') == 2
assert ROW_DELETE.count('class="srow"') == 1
assert ROW_DELETE.count('color:var(--red)') == 1
assert ROW_DELETE.count('\n') == 0
assert len(ROW_DELETE.encode('utf-8')) == 188

assert JOIN_OLD == ROW_OLD + ROW_DELETE
assert JOIN_NEW == ROW_OLD + ROW_NEW + ROW_DELETE
assert JOIN_OLD.count('\n') == 0 and JOIN_NEW.count('\n') == 0
assert JOIN_OLD not in JOIN_NEW and JOIN_NEW.count(JOIN_OLD) == 0
assert ROW_NEW not in JOIN_OLD
assert len(JOIN_OLD.encode('utf-8')) == 401
assert len(JOIN_NEW.encode('utf-8')) == 713

assert CAP_DELTA == 459, CAP_DELTA
assert ROW_DELTA == 312, ROW_DELTA
assert P1_NET == 771, P1_NET
assert P1_NET == CAP_DELTA + ROW_DELTA
assert P1_NET < GROWTH_LIMIT
assert 713 - 401 == ROW_DELTA
assert 688 - 229 == CAP_DELTA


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
    WRITE1 = None
else:
    WRITE1 = os.path.abspath(OUT1) if OUT1 else PAGE1
# Page 2 is read only, even when --out-page2 names a copy.
WRITE2 = None
assert WRITE1 is None or os.path.realpath(WRITE1) == os.path.realpath(READ1)
assert WRITE2 is None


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


def blen(text):
    return len(text.encode('utf-8'))


def sub1(s, old, new, what=''):
    assert old, what
    n = s.count(old)
    assert n == 1, '%s: expected exactly 1 occurrence, found %d' % (
        what or old[:120], n)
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
    assert sec[h2_end:h2_end + 3] == '<p>', (sid, 'caption is not the first paragraph')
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


def toc_nav(text):
    m = re.search(r'<nav class="toc".*?</nav>', text, re.S)
    assert m, 'no TOC'
    return m.group(0)


def outside_chunks(text, pieces):
    spans = []
    for label, piece in pieces:
        assert piece, label
        assert text.count(piece) == 1, (label, 'piece count', text.count(piece))
        start = text.index(piece)
        spans.append((start, start + len(piece), label))
    spans.sort()
    out, previous = [], 0
    for start, end, label in spans:
        assert start >= previous, (label, 'overlapping allowed spans')
        out.append(text[previous:start])
        previous = end
    out.append(text[previous:])
    return out


def missing(page, sid, cap, what, wanted, found):
    print('%s: missing exact string in section %s: %s' % (page, sid, what))
    print('wanted: %s' % wanted)
    print('found: %s' % found)
    print('caption: %s' % cap)
    sys.exit(1)


def section_counts(sec, sid):
    cap = caption_of(sec, sid)[2]
    return {
        'pin': cap.count(PIN),
        'pass_253': cap.count('Pass 253'),
        'anchor': cap.count(CAP_ANCHOR),
        'old_caption': 1 if cap == CAP_OLD else 0,
        'new_caption': 1 if cap == CAP_NEW else 0,
        'old_row': sec.count(ROW_OLD),
        'delete_row': sec.count(ROW_DELETE),
        'new_row': sec.count(ROW_NEW),
        'joined_old': sec.count(JOIN_OLD),
        'joined_new': sec.count(JOIN_NEW),
    }


def preflight_section(sec, sid):
    """Print the caption and stop before any write if an exact string is missing."""
    marker = '<section id="%s">' % sid
    assert sec.startswith(marker), sid
    assert sec.endswith('</section>'), sid
    assert sec.count('<section') == 1, (sid, 'nested section')
    assert sec.count('</section>') == 1, (sid, 'nested section close')
    _, _, cap = caption_of(sec, sid)

    if sec.count(H2) != 1 or not sec.startswith(marker + H2):
        missing('page 1', sid, cap, 'h2', marker + H2, sec.count(H2))
    if sec.count(PIN) != 0 or cap.count(PIN) != 0:
        missing('page 1', sid, cap, 'pin before the edit', 0, sec.count(PIN))
    if cap.count('Pass 253') != 0:
        missing('page 1', sid, cap, 'Pass 253 before the edit', 0,
                cap.count('Pass 253'))
    if cap.count(CAP_ANCHOR) != 1:
        missing('page 1', sid, cap, 'caption anchor', CAP_ANCHOR,
                cap.count(CAP_ANCHOR))
    if cap != CAP_OLD:
        missing('page 1', sid, cap, 'old caption', CAP_OLD, cap)
    if cap.count(CAP_APPEND) != 0:
        missing('page 1', sid, cap, 'appended caption before the edit', 0,
                cap.count(CAP_APPEND))
    if sec.count(ROW_OLD) != 1:
        missing('page 1', sid, cap, 'Delete old rotated logs row', ROW_OLD,
                sec.count(ROW_OLD))
    if sec.count(ROW_DELETE) != 1:
        missing('page 1', sid, cap, 'Delete now row', ROW_DELETE,
                sec.count(ROW_DELETE))
    if sec.count(JOIN_OLD) != 1:
        missing('page 1', sid, cap,
                'adjacent Delete old rotated logs and Delete now rows',
                JOIN_OLD, sec.count(JOIN_OLD))
    if sec.count(ROW_NEW) != 0:
        missing('page 1', sid, cap, 'Run automatically row before the edit', 0,
                sec.count(ROW_NEW))
    if sec.count(JOIN_NEW) != 0:
        missing('page 1', sid, cap, 'new adjacent rows before the edit', 0,
                sec.count(JOIN_NEW))
    assert imbalance(sec) == (0, 0), (sid, 'section is unbalanced', imbalance(sec))
    return cap


def verify_section(sec, sid, cap_new):
    marker = '<section id="%s">' % sid
    assert sec.startswith(marker), sid
    assert sec.endswith('</section>'), sid
    assert sec.count('<section') == 1, (sid, 'nested section')
    assert sec.count('</section>') == 1, (sid, 'nested section close')
    assert sec.count(H2) == 1, (sid, 'h2 changed')
    assert sec.startswith(marker + H2), (sid, 'h2 moved')

    _, _, cap = caption_of(sec, sid)
    if cap_new is not None:
        assert cap == cap_new, (sid, 'caption is not the computed one')
    assert cap.count(PIN) == 1, (sid, 'pin', cap.count(PIN))
    assert cap.count(PIN_SENTENCE) == 1, (sid, 'pin sentence',
                                          cap.count(PIN_SENTENCE))
    assert cap.endswith(PIN_SENTENCE), (sid, 'caption does not end with the pin')
    assert cap.count('Pass 253') == 1, (sid, 'pin appears once')
    assert sec.count(PIN) == 1, (sid, 'pin in the section', sec.count(PIN))
    assert sec.count('Pass 253') == 1, (sid, 'Pass 253 in the section',
                                        sec.count('Pass 253'))

    assert cap != CAP_OLD, (sid, 'old caption remains')
    assert cap.startswith(CAP_OLD), (sid, 'old caption is not the prefix')
    assert cap.endswith(CAP_APPEND), (sid, 'caption does not end with the appended run')
    assert cap.count(CAP_NEW) == 1, (sid, 'new caption')
    assert cap.count(CAP_APPEND) == 1, (sid, 'appended caption')
    assert cap.count(CAP_ANCHOR) == 1, (sid, 'caption anchor')
    assert sec.count(ROW_NEW) == 1, (sid, 'new row', sec.count(ROW_NEW))
    assert sec.count(JOIN_NEW) == 1, (sid, 'new adjacent rows',
                                      sec.count(JOIN_NEW))
    assert sec.count(JOIN_OLD) == 0, (sid, 'old adjacent rows remain')
    assert sec.count(ROW_OLD) == 1, (sid, 'Delete old rotated logs row')
    assert sec.count(ROW_DELETE) == 1, (sid, 'Delete now row')
    assert imbalance(sec) == (0, 0), (sid, 'section is unbalanced', imbalance(sec))


def edit_section(sec, sid):
    cap = preflight_section(sec, sid)

    out = sub1(sec, JOIN_OLD, JOIN_NEW, 'page 1 retention row ' + sid)
    out = set_caption(out, sid, cap, CAP_NEW)
    verify_section(out, sid, CAP_NEW)

    # Reversing the exact replacements restores the section byte for byte.
    rev = sub1(out, JOIN_NEW, JOIN_OLD, 'reverse row ' + sid)
    rev = sub1(rev, '<p>%s</p>' % CAP_NEW, '<p>%s</p>' % cap,
               'reverse caption ' + sid)
    assert rev == sec, (sid, 'section changed beyond the exact replacements')
    return out


def old_section(sec, sid):
    cap = caption_of(sec, sid)[2]
    if cap.count(PIN) or sec.count(PIN):
        return False
    return (cap == CAP_OLD
            and cap.count(CAP_ANCHOR) == 1
            and sec.count(JOIN_OLD) == 1
            and sec.count(JOIN_NEW) == 0
            and sec.count(ROW_NEW) == 0)


def new_section(sec, sid):
    cap = caption_of(sec, sid)[2]
    if cap.count(PIN) != 1 or not cap.endswith(PIN_SENTENCE):
        return False
    if cap.count(PIN_SENTENCE) != 1 or sec.count(PIN) != 1:
        return False
    return (cap == CAP_NEW
            and cap.count(CAP_APPEND) == 1
            and sec.count(JOIN_NEW) == 1
            and sec.count(JOIN_OLD) == 0)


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
assert len(ids1_before) == EXPECTED_P1_SECTIONS, len(ids1_before)
assert len(set(ids1_before)) == EXPECTED_P1_SECTIONS, 'page 1 section ids are not unique'
assert len(ids2_before) == EXPECTED_P2_SECTIONS, len(ids2_before)
assert len(set(ids2_before)) == EXPECTED_P2_SECTIONS, 'page 2 section ids are not unique'
assert page1_before.count('<section id=') == EXPECTED_P1_SECTIONS
assert page1_before.count('</section>') == EXPECTED_P1_SECTIONS
assert page2_before.count('<section id=') == EXPECTED_P2_SECTIONS
assert page2_before.count('</section>') == EXPECTED_P2_SECTIONS
assert ids1_before.count(SID) == 1, SID
assert ids2_before.count(SID) == 0, (SID, 'on page 2')
assert page1_before.count(PIN) in (0, 1), page1_before.count(PIN)
assert page2_before.count(PIN) == 0, page2_before.count(PIN)
assert page1_before.count('Pass 253') in (0, 1)
assert page2_before.count('Pass 253') == 0
assert page1_before.count('4fdcb0ac4') in (0, 2), page1_before.count('4fdcb0ac4')
assert page2_before.count('4fdcb0ac4') == 0
assert page1_before.count('#2100') in (0, 1)
assert page2_before.count('#2100') == 0
assert page1_before.count('Run automatically') in (0, 3), (
    page1_before.count('Run automatically'))
assert page2_before.count('Run automatically') == 0
assert page1_len < PAGE1_LIMIT, (page1_len, PAGE1_LIMIT)
assert page2_len < PAGE2_LIMIT, (page2_len, PAGE2_LIMIT)
assert imbalance(page1_before) == (0, 0), ('page 1 is unbalanced',
                                          imbalance(page1_before))
assert imbalance(page2_before) == (0, 0), ('page 2 is unbalanced',
                                          imbalance(page2_before))

# The TOC, the h2 and every other section are not edited; they are recorded and
# checked again.
toc1_before = toc_nav(page1_before)
assert toc1_before.count('href="#%s"' % SID) == 1, (SID, 'TOC href count')
assert page1_before.count('href="#%s"' % SID) == 1, (SID, 'page href count')
assert page1_before.count('id="%s"' % SID) == 1, (SID, 'page id count')
assert page1_before.count(H2) == 1, (H2, 'h2 count')

sec_old = read_section(page1_before, SID)
assert sec_old.count(H2) == 1, (SID, 'h2 count in the section')
assert sec_old.startswith(MARKER + H2), (SID, 'h2 is not first')
assert imbalance(sec_old) == (0, 0), (SID, 'section is unbalanced',
                                    imbalance(sec_old))

if old_section(sec_old, SID):
    STATE = 'old'
elif new_section(sec_old, SID):
    STATE = 'new'
else:
    _cap = caption_of(sec_old, SID)[2]
    if sec_old.count(H2) != 1:
        missing('page 1', SID, _cap, 'h2', MARKER + H2, sec_old.count(H2))
    if sec_old.count(PIN) != 0:
        missing('page 1', SID, _cap, 'pin before the edit', 0,
                sec_old.count(PIN))
    if _cap.count(CAP_ANCHOR) != 1:
        missing('page 1', SID, _cap, 'caption anchor', CAP_ANCHOR,
                _cap.count(CAP_ANCHOR))
    if _cap != CAP_OLD:
        missing('page 1', SID, _cap, 'old caption', CAP_OLD, _cap)
    if sec_old.count(ROW_OLD) != 1:
        missing('page 1', SID, _cap, 'Delete old rotated logs row', ROW_OLD,
                sec_old.count(ROW_OLD))
    if sec_old.count(ROW_DELETE) != 1:
        missing('page 1', SID, _cap, 'Delete now row', ROW_DELETE,
                sec_old.count(ROW_DELETE))
    if sec_old.count(JOIN_OLD) != 1:
        missing('page 1', SID, _cap,
                'adjacent Delete old rotated logs and Delete now rows',
                JOIN_OLD, sec_old.count(JOIN_OLD))
    missing('page 1', SID, _cap, 'section state',
            'a fully old or a fully applied section', STATE)
APPLIED = STATE == 'new'
assert APPLIED == (STATE == 'new')

if APPLIED:
    verify_section(sec_old, SID, CAP_NEW)
    counts_before = section_counts(sec_old, SID)
    counts_after = dict(counts_before)
    assert counts_before == {
        'pin': 1, 'pass_253': 1, 'anchor': 1,
        'old_caption': 0, 'new_caption': 1,
        'old_row': 1, 'delete_row': 1, 'new_row': 1,
        'joined_old': 0, 'joined_new': 1,
    }, counts_before
    page1_after = page1_before
    page1_after_bytes = page1_bytes
    page1_after_len = page1_len
    page1_after_sha = page1_sha
    page1_delta = 0
    section_delta = 0
    cap_delta = 0
    row_delta = 0
    caps_before, caps_after = CAP_NEW, CAP_NEW
    assert page1_before.count(PIN) == 1
    assert page1_before.count('Pass 253') == 1
    assert page1_before.count('4fdcb0ac4') == 2
    assert page1_before.count('#2100') == 1
    assert page1_before.count('Run automatically') == 3
else:
    preflight_section(sec_old, SID)
    counts_before = section_counts(sec_old, SID)
    assert counts_before == {
        'pin': 0, 'pass_253': 0, 'anchor': 1,
        'old_caption': 1, 'new_caption': 0,
        'old_row': 1, 'delete_row': 1, 'new_row': 0,
        'joined_old': 1, 'joined_new': 0,
    }, counts_before

    sec_new = edit_section(sec_old, SID)
    counts_after = section_counts(sec_new, SID)
    assert counts_after == {
        'pin': 1, 'pass_253': 1, 'anchor': 1,
        'old_caption': 0, 'new_caption': 1,
        'old_row': 1, 'delete_row': 1, 'new_row': 1,
        'joined_old': 0, 'joined_new': 1,
    }, counts_after

    page1_after = sub1(page1_before, sec_old, sec_new, 'page 1 ' + SID)
    assert page1_after != page1_before
    assert section_ids(page1_after) == ids1_before, (
        'page 1 section ids or order changed')
    assert page1_after.count('<section id=') == EXPECTED_P1_SECTIONS
    assert page1_after.count('</section>') == EXPECTED_P1_SECTIONS
    assert page1_after.count(PIN) == 1, page1_after.count(PIN)
    assert page1_after.count(PIN_SENTENCE) == 1, page1_after.count(PIN_SENTENCE)
    assert page1_after.count('Pass 253') == 1, page1_after.count('Pass 253')
    assert page1_after.count('4fdcb0ac4') == 2, page1_after.count('4fdcb0ac4')
    assert page1_after.count('app main 4fdcb0ac4') == 1
    assert page1_after.count('app origin/main 4fdcb0ac4') == 1
    assert page1_after.count('#2100') == 1, page1_after.count('#2100')
    assert page1_after.count('Run automatically') == 3, (
        page1_after.count('Run automatically'))
    assert page1_after.count('<p>%s</p>' % CAP_OLD) == 0, (
        page1_after.count('<p>%s</p>' % CAP_OLD))
    assert page1_after.count('<p>%s</p>' % CAP_NEW) == 1, (
        page1_after.count('<p>%s</p>' % CAP_NEW))
    assert page1_after.count(ROW_NEW) == 1, page1_after.count(ROW_NEW)
    assert page1_after.count(JOIN_NEW) == 1, page1_after.count(JOIN_NEW)
    assert page1_after.count(JOIN_OLD) == page1_before.count(JOIN_OLD) - 1, (
        page1_after.count(JOIN_OLD), page1_before.count(JOIN_OLD))
    assert page1_after.count(JOIN_OLD) == 1, page1_after.count(JOIN_OLD)
    assert page1_after.count(H2) == 1, page1_after.count(H2)
    assert toc_nav(page1_after) == toc1_before, 'page 1 TOC changed'

    # Nothing outside the one target section moved.
    _p1_old_pieces = [('page 1 ' + SID, sec_old)]
    _p1_new_pieces = [('page 1 ' + SID, sec_new)]
    assert outside_chunks(page1_after, _p1_new_pieces) == outside_chunks(
        page1_before, _p1_old_pieces), (
        'page 1 bytes outside the target section changed')
    reverted = sub1(page1_after, sec_new, sec_old, 'reverse page 1 ' + SID)
    assert reverted == page1_before, 'page 1 changed outside the target section'

    # Inside the section, only the two exact replacements moved.
    _sec_old_pieces = [('caption', '<p>%s</p>' % CAP_OLD),
                       ('row', JOIN_OLD)]
    _sec_new_pieces = [('caption', '<p>%s</p>' % CAP_NEW),
                       ('row', JOIN_NEW)]
    assert outside_chunks(sec_new, _sec_new_pieces) == outside_chunks(
        sec_old, _sec_old_pieces), (
        'section bytes outside the row and the caption changed')

    assert page1_before.count('\n') == page1_after.count('\n'), (
        'page 1 newline count changed')
    assert page1_before.count('\r') == page1_after.count('\r'), (
        'page 1 carriage-return count changed')
    assert page1_before.endswith('\n') == page1_after.endswith('\n'), (
        'page 1 trailing newline changed')

    page1_after_bytes = page1_after.encode('utf-8')
    page1_after_len = len(page1_after_bytes)
    page1_delta = page1_after_len - page1_len
    section_delta = blen(sec_new) - blen(sec_old)
    cap_delta = blen(CAP_NEW) - blen(CAP_OLD)
    row_delta = blen(ROW_NEW) - 0
    assert section_delta == P1_NET, (section_delta, P1_NET)
    assert cap_delta == CAP_DELTA, (cap_delta, CAP_DELTA)
    assert row_delta == ROW_DELTA, (row_delta, ROW_DELTA)
    assert page1_delta == P1_NET, (page1_delta, P1_NET)
    assert 0 < page1_delta < GROWTH_LIMIT, (page1_delta, GROWTH_LIMIT)
    assert page1_after_len < PAGE1_LIMIT, (page1_after_len, PAGE1_LIMIT)
    assert page1_after_len < page1_len + GROWTH_LIMIT, (
        page1_after_len, page1_len, GROWTH_LIMIT)
    page1_after_sha = sha256(page1_after_bytes)
    assert imbalance(page1_after) == (0, 0), (
        'page 1 is unbalanced after the edit', imbalance(page1_after))

    # The h2, the TOC and every other section id are exactly as before.
    assert page1_after.count(H2) == 1
    assert page1_after.count('href="#%s"' % SID) == 1
    assert page1_after.count('id="%s"' % SID) == 1
    assert section_ids(page1_after) == ids1_before

    caps_before, caps_after = CAP_OLD, CAP_NEW

# Page 2 is read only: no computed copy exists and nothing may change.
page2_after = page2_before
page2_after_bytes = page2_bytes
page2_after_len = page2_len
page2_after_sha = page2_sha
assert page2_after_bytes == page2_bytes
assert page2_after_sha == page2_sha
assert page2_after.count(PIN) == 0, page2_after.count(PIN)
assert page2_after.count('Pass 253') == 0
assert page2_after.count('4fdcb0ac4') == 0
assert page2_after.count('#2100') == 0
assert page2_after.count('Run automatically') == 0
assert len(section_ids(page2_after)) == EXPECTED_P2_SECTIONS
assert imbalance(page2_after) == (0, 0), (
    'page 2 is unbalanced after the read', imbalance(page2_after))

# ------------------------------------------------------------------------------------------------ already applied
if APPLIED:
    with open(READ1, 'rb') as f:
        assert f.read() == page1_bytes, 'page 1 changed on a re-run'
    with open(READ2, 'rb') as f:
        assert f.read() == page2_bytes, 'page 2 changed on a re-run'
    assert os.path.getsize(READ1) == page1_len, 'page 1 size changed on a re-run'
    assert os.path.getsize(READ2) == page2_len, 'page 2 size changed on a re-run'
    assert len(section_ids(page1_before)) == EXPECTED_P1_SECTIONS
    assert len(section_ids(page2_before)) == EXPECTED_P2_SECTIONS
    print('already applied')
    page1_delta = 0


# ------------------------------------------------------------------------------------------------ reports
def report_p1(before_len, after_len, before_sha, after_sha, already,
              section_delta, cap_delta, row_delta):
    print('page 1 sections: %d%s'
          % (len(section_ids(page1_after)), ' (unchanged)' if already else ''))
    print('page 1 target section: %s' % SID)
    print('page 1 target section bytes delta: %+d' % section_delta)
    print('page 1 caption bytes: %d -> %d (%+d)'
          % (blen(caps_before), blen(caps_after), cap_delta))
    print('page 1 row bytes: %d -> %d (%+d)'
          % (0 if not already else blen(ROW_NEW), blen(ROW_NEW), row_delta))
    print('page 1 caption anchor: %d -> %d'
          % (counts_before['anchor'], counts_after['anchor']))
    print('page 1 pin in the caption: %d -> %d'
          % (counts_before['pin'], counts_after['pin']))
    print('page 1 Pass 253 in the caption: %d -> %d'
          % (counts_before['pass_253'], counts_after['pass_253']))
    print('page 1 old caption: %d -> %d'
          % (counts_before['old_caption'], counts_after['old_caption']))
    print('page 1 new caption: %d -> %d'
          % (counts_before['new_caption'], counts_after['new_caption']))
    print('page 1 Delete old rotated logs row: %d -> %d'
          % (counts_before['old_row'], counts_after['old_row']))
    print('page 1 Delete now row: %d -> %d'
          % (counts_before['delete_row'], counts_after['delete_row']))
    print('page 1 Run automatically row: %d -> %d'
          % (counts_before['new_row'], counts_after['new_row']))
    print('page 1 adjacent old rows: %d -> %d'
          % (counts_before['joined_old'], counts_after['joined_old']))
    print('page 1 adjacent new rows: %d -> %d'
          % (counts_before['joined_new'], counts_after['joined_new']))
    print('page 1 h2 and TOC for %s: unchanged' % SID)
    print('page 1 bytes before: %d' % before_len)
    print('page 1 bytes after: %d%s'
          % (after_len, ' (unchanged)' if already else ''))
    print('page 1 bytes delta: %+d' % (after_len - before_len))
    print('page 1 growth cap: after < before + %d: %s (headroom %+d)'
          % (GROWTH_LIMIT, after_len < before_len + GROWTH_LIMIT,
             before_len + GROWTH_LIMIT - after_len))
    print('page 1 bytes outside %s: byte-identical%s'
          % (SID, ' (unchanged)' if already else ''))
    print('page 1 sha256 before: %s' % before_sha)
    print('page 1 sha256 after: %s%s'
          % (after_sha, ' (unchanged)' if already else ''))


def report_p2(already, before_len, after_len, before_sha, after_sha, text):
    print('page 2 sections: %d (read only)'
          % len(section_ids(text)))
    print('page 2 has no %s: %d' % (SID, text.count('id="%s"' % SID)))
    print('page 2 bytes before: %d' % before_len)
    print('page 2 bytes after: %d%s'
          % (after_len, ' (unchanged)' if already else ' (unchanged)'))
    print('page 2 bytes delta: %+d' % (after_len - before_len))
    print('page 2 growth cap: abs(delta) < %d: %s'
          % (PAGE2_LIMIT, abs(after_len - before_len) < PAGE2_LIMIT))
    print('page 2 bytes outside %s: byte-identical' % SID)
    print('page 2 sha256 before: %s' % before_sha)
    print('page 2 sha256 after: %s%s'
          % (after_sha, ' (unchanged)' if after_sha == before_sha else ''))


# ------------------------------------------------------------------------------------------------ write
if APPLIED:
    print('page 1 already applied: nothing written')
    print('page 2 is read only: nothing written')
elif DRY:
    print('dry run: nothing written')
else:
    write_text(WRITE1, page1_after)
    print('page 1 updated: %s' % WRITE1)
    print('page 2 is read only: nothing written')

# The bytes on disk are the ones just computed, and nothing else moved.
if APPLIED:
    with open(READ1, 'rb') as f:
        assert f.read() == page1_after_bytes, 'page 1 changed on a re-run'
    with open(READ2, 'rb') as f:
        assert f.read() == page2_after_bytes, 'page 2 changed on a re-run'
elif DRY:
    with open(READ1, 'rb') as f:
        assert f.read() == page1_bytes, 'page 1 changed on a dry run'
    with open(READ2, 'rb') as f:
        assert f.read() == page2_bytes, 'page 2 changed on a dry run'
else:
    with open(WRITE1, 'rb') as f:
        assert f.read() == page1_after_bytes, 'page 1 did not write back byte for byte'
    with open(READ2, 'rb') as f:
        assert f.read() == page2_bytes, 'page 2 changed on a real run'
    assert sha256(open(WRITE1, 'rb').read()) == page1_after_sha
    assert os.path.getsize(WRITE1) == page1_after_len
    assert os.path.getsize(READ2) == page2_len

report_p1(page1_len, page1_after_len, page1_sha, page1_after_sha, APPLIED,
          section_delta, cap_delta, row_delta)
report_p2(APPLIED, page2_len, page2_after_len, page2_sha, page2_after_sha,
          page2_after)
print('outside %s: byte-identical' % SID)
print('page 1 bytes: %d -> %d (%+d)'
      % (page1_len, page1_after_len, page1_after_len - page1_len))
print('page 2 bytes: %d -> %d (%+d)'
      % (page2_len, page2_after_len, page2_after_len - page2_len))
print('page 1 sha256: %s' % page1_after_sha)
print('page 2 sha256: %s' % page2_after_sha)
if APPLIED:
    print('second run: page 1 and page 2 byte-identical (nothing written)')
