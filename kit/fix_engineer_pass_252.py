#!/usr/bin/env python3
"""Engineer, pass 252: the hidden-value count is built; three page-1 captions say so.

App pull request #2098 merged (app origin/main 7efbcb878): a block now carries
CommandBlock.hidden_count, the count of values hidden in its command, its working
directory and its output so far, and the page draws it. App pull request #2026
draws the closed and reopened activity rows on GitHub. The pin
"Pass 252 (app origin/main 7efbcb878)" is appended once to each of the three
changed captions.

Page 1 (artifacts/engineer-designs.html), three sections:

  redact-block        the footer line under the dots loses its kinds list: the
                      stage span "2 values hidden · AWS access key, AWS secret key"
                      becomes "2 values hidden". The caption sentence that calls
                      the grey chip and the "2 values hidden · ..." line Planned
                      becomes the built count line: the grey line under the
                      output, from CommandBlock.hidden_count, a plain label with
                      no Reveal, the header count on a collapsed block ("exit 0 ·
                      9.7 s · 2 hidden"), the running update, and the accessible
                      name. The pin is appended.

  redact-chip         the caption sentence saying the service sends no count is
                      replaced with the built count: CommandBlock.hidden_count,
                      app pull request #2098, count only and no kinds, the chip
                      showing "2 hidden" ("1 hidden" for one) with aria-label
                      "2 values hidden" ("1 value hidden"), and the drawn hover
                      text. If the caption carries exactly one
                      'The “2 hidden” line has no Reveal here:' that phrase
                      becomes 'The “2 hidden” mark has no Reveal here:'; if it is
                      absent or appears more than once it is printed and skipped.
                      The pin is appended.

  issues-detail-built the sentence "There are no activity events and no comment
                      count." becomes the GitHub activity rows for closed and
                      reopened issues (app pull request #2026; see
                      t3gap-issue-detail-reopened), with no comment count. The
                      placeholder is written &lt;who&gt; in the caption so it
                      renders as "<who>" and the page stays balanced. The pin is
                      appended.

No TOC link and no h2 label changes. Every edit is one exact replacement inside
one of the three sections: all bytes outside them, every newline included, are
unchanged, and reversing the replacements restores page 1 byte for byte. Page 1
grows by 927 bytes net (the sections grow by 426, 272 and 229), inside its
3,000-byte cap. Page 2 is read only and stays byte-identical: its 26 sections are
checked for balance and size, and its sha256 is printed before and after.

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

PIN = 'Pass 252 (app origin/main 7efbcb878)'
PIN_SENTENCE = ' ' + PIN + '.'

BLOCK = 'redact-block'
CHIP = 'redact-chip'
ISSUES = 'issues-detail-built'
P1_SIDS = (BLOCK, CHIP, ISSUES)
EXPECTED_LABELS = {BLOCK: 'Planned', CHIP: 'Planned', ISSUES: 'Beta'}
BLOCK_END_OLD = 'Pass 203 (app origin/main 9938b23bb)'
CHIP_END_OLD = 'Pass 203 (app origin/main 9938b23bb)'
ISSUES_END_OLD = 'the built page.'
EXPECTED_PASSES = {BLOCK: 2, CHIP: 2, ISSUES: 1}

A_SPAN_OLD = (
    '<span><b style="font-weight:500;color:var(--t1)">2 values hidden</b>'
    ' · AWS access key, AWS secret key</span>'
)
A_SPAN_NEW = (
    '<span><b style="font-weight:500;color:var(--t1)">2 values hidden</b>'
    '</span>'
)
A_OLD = (
    'Planned, not built, and marked in the picture: the grey chip around the '
    'dots, and the line “2 values hidden · AWS access key, AWS secret key”. '
    'The line needs a count and kinds that the service does not send '
    '(CommandBlock has no such field, and the web cannot tell a dot a program '
    'printed from a dot the mask wrote).'
)
A_NEW = (
    'Planned, not built, and marked in the picture: the grey line under the '
    'output, “2 values hidden” (“1 value hidden” for one), from '
    'CommandBlock.hidden_count, which the service now sends (app pull request '
    '#2098): the count of values hidden in the command, the working directory '
    'and the output kept so far, absent when there are none, and no kinds. The '
    'line is a plain label with no Reveal; it draws only when the count is 1 or '
    'more. On a collapsed block the same count sits in the header after the time '
    '(“exit 0 · 9.7 s · 2 hidden”, “1 hidden”); on a running block it shows as '
    'soon as the count is 1 and updates in place as it grows. Its accessible '
    'name is the text, and the short header form is read as “2 values hidden”.'
)

B_OLD = (
    'The mark is not built: the service sends no count of hidden values, and '
    'the web cannot count dots reliably, so it needs a field on the block first.'
)
B_NEW = (
    'The mark is not built: the service now sends the count '
    '(CommandBlock.hidden_count, app pull request #2098; count only, no kinds), '
    'so the chip shows “2 hidden” (“1 hidden” for one) with aria-label '
    '“2 values hidden” (“1 value hidden”). The hover text is the one drawn; for '
    'one value it reads “It was hidden as dots in the block, so the agent reads '
    'the same dots.”'
)
B_LINE_OLD = 'The “2 hidden” line has no Reveal here:'
B_LINE_NEW = 'The “2 hidden” mark has no Reveal here:'

C_OLD = 'There are no activity events and no comment count.'
C_NEW = (
    'A closed issue shows “&lt;who&gt; closed this” and a reopened one '
    '“&lt;who&gt; reopened this” as activity rows for GitHub (app pull request '
    '#2026; see t3gap-issue-detail-reopened); other trackers draw none. There is '
    'no comment count.'
)

# Real section counts in the two artifacts, asserted before anything is edited.
EXPECTED_P1_SECTIONS = 1733
EXPECTED_P2_SECTIONS = 26
A_CAP_DELTA = 742 - 320
A_SPAN_DELTA = 75 - 109
B_CAP_DELTA = 381 - 147
B_LINE_DELTA = 43 - 43
C_CAP_DELTA = 241 - 50
P1_SECTION_DELTAS = {
    BLOCK: A_CAP_DELTA + A_SPAN_DELTA + 38,
    CHIP: B_CAP_DELTA + B_LINE_DELTA + 38,
    ISSUES: C_CAP_DELTA + 38,
}
P1_NET = sum(P1_SECTION_DELTAS.values())
GROWTH_LIMIT = 3_000
PAGE1_LIMIT = 16_777_216
PAGE2_LIMIT = 1_000_000

# Sanity checks on the strings and counts built above.
assert PIN == 'Pass 252 (app origin/main 7efbcb878)'
assert PIN.count('7efbcb878') == 1 and PIN.endswith(')')
assert not PIN.endswith('.') and PIN.count('Pass') == 1
assert len(PIN.encode('utf-8')) == 36, len(PIN.encode('utf-8'))
assert PIN_SENTENCE == ' ' + PIN + '.'
assert PIN_SENTENCE.startswith(' ') and PIN_SENTENCE.endswith(PIN + '.')
assert PIN_SENTENCE.count(PIN) == 1
assert len(PIN_SENTENCE.encode('utf-8')) == 38, len(PIN_SENTENCE.encode('utf-8'))

assert BLOCK == 'redact-block' and CHIP == 'redact-chip'
assert ISSUES == 'issues-detail-built'
assert P1_SIDS == ('redact-block', 'redact-chip', 'issues-detail-built')
assert len(P1_SIDS) == 3 and len(set(P1_SIDS)) == 3
assert EXPECTED_LABELS == {
    'redact-block': 'Planned',
    'redact-chip': 'Planned',
    'issues-detail-built': 'Beta',
}
assert BLOCK_END_OLD == 'Pass 203 (app origin/main 9938b23bb)'
assert CHIP_END_OLD == BLOCK_END_OLD
assert ISSUES_END_OLD == 'the built page.' and ISSUES_END_OLD.endswith('.')
assert EXPECTED_PASSES == {
    'redact-block': 2, 'redact-chip': 2, 'issues-detail-built': 1}

assert A_SPAN_OLD == (
    '<span><b style="font-weight:500;color:var(--t1)">2 values hidden</b>'
    ' · AWS access key, AWS secret key</span>')
assert A_SPAN_NEW == (
    '<span><b style="font-weight:500;color:var(--t1)">2 values hidden</b>'
    '</span>')
assert A_SPAN_OLD.count('2 values hidden') == 1
assert A_SPAN_NEW.count('2 values hidden') == 1
assert A_SPAN_OLD.count(' · AWS access key, AWS secret key') == 1
assert A_SPAN_OLD.replace(' · AWS access key, AWS secret key', '') == A_SPAN_NEW
assert len(A_SPAN_OLD.encode('utf-8')) == 109
assert len(A_SPAN_NEW.encode('utf-8')) == 75
assert len(A_SPAN_NEW.encode('utf-8')) < len(A_SPAN_OLD.encode('utf-8'))

assert A_OLD.startswith('Planned, not built, and marked in the picture: the grey '
                        'chip around the dots, and the line ')
assert A_OLD.endswith('a dot a program printed from a dot the mask wrote).')
assert A_OLD.count('Planned, not built') == 1
assert A_OLD.count('“2 values hidden · AWS access key, AWS secret key”') == 1
assert A_OLD.count('\u201c') == 1 and A_OLD.count('\u201d') == 1
assert A_OLD.count(' · ') == 1 and A_OLD.count('#2098') == 0
assert len(A_OLD.encode('utf-8')) == 320
assert A_NEW.startswith('Planned, not built, and marked in the picture: the grey '
                        'line under the output, ')
assert A_NEW.endswith('the short header form is read as “2 values hidden”.')
assert A_NEW.count('\u201c') == 5 and A_NEW.count('\u201d') == 5
assert A_NEW.count('“2 values hidden”') == 2
assert A_NEW.count('“1 value hidden”') == 1
assert A_NEW.count('CommandBlock.hidden_count') == 1
assert A_NEW.count('app pull request #2098') == 1
assert A_NEW.count('exit 0 · 9.7 s · 2 hidden') == 1
assert A_NEW.count('no Reveal') == 1
assert A_NEW.count('Planned') == 1
assert len(A_NEW.encode('utf-8')) == 742
assert len(A_NEW.encode('utf-8')) > len(A_OLD.encode('utf-8'))

assert B_OLD == (
    'The mark is not built: the service sends no count of hidden values, and '
    'the web cannot count dots reliably, so it needs a field on the block first.')
assert B_OLD.startswith('The mark is not built: ') and B_OLD.endswith('first.')
assert B_OLD.count('hidden values') == 1 and B_OLD.count('\u201c') == 0
assert len(B_OLD.encode('utf-8')) == 147
assert B_NEW.startswith('The mark is not built: the service now sends the count')
assert B_NEW.endswith('the agent reads the same dots.”')
assert B_NEW.count('\u201c') == 5 and B_NEW.count('\u201d') == 5
assert B_NEW.count('“2 hidden”') == 1 and B_NEW.count('“1 hidden”') == 1
assert B_NEW.count('“2 values hidden”') == 1
assert B_NEW.count('“1 value hidden”') == 1
assert B_NEW.count('CommandBlock.hidden_count') == 1
assert B_NEW.count('app pull request #2098') == 1
assert B_NEW.count('count only, no kinds') == 1
assert len(B_NEW.encode('utf-8')) == 381
assert len(B_NEW.encode('utf-8')) > len(B_OLD.encode('utf-8'))
assert B_LINE_OLD == 'The “2 hidden” line has no Reveal here:'
assert B_LINE_NEW == 'The “2 hidden” mark has no Reveal here:'
assert B_LINE_NEW == B_LINE_OLD.replace('line', 'mark')
assert B_LINE_OLD.count('\u201c') == 1 and B_LINE_OLD.count('\u201d') == 1
assert len(B_LINE_OLD.encode('utf-8')) == 43
assert len(B_LINE_NEW.encode('utf-8')) == 43

assert C_OLD == 'There are no activity events and no comment count.'
assert len(C_OLD.encode('utf-8')) == 50
assert C_NEW.startswith(
    'A closed issue shows “&lt;who&gt; closed this” and a reopened one ')
assert C_NEW.endswith('There is no comment count.')
assert C_NEW.count('&lt;who&gt;') == 2
assert C_NEW.count('closed this') == 1 and C_NEW.count('reopened this') == 1
assert C_NEW.count('#2026') == 1
assert C_NEW.count('t3gap-issue-detail-reopened') == 1
assert len(C_NEW.encode('utf-8')) == 241

for _text in (A_OLD, A_NEW, B_OLD, B_NEW, B_LINE_OLD, B_LINE_NEW, C_OLD, C_NEW):
    assert '\n' not in _text and '\r' not in _text
    assert "'" not in _text, _text
    assert '\u2019' not in _text, _text
    assert '<' not in _text and '>' not in _text, _text
assert A_OLD.count('\u201c') == A_OLD.count('\u201d')
assert A_NEW.count('\u201c') == A_NEW.count('\u201d')
assert B_NEW.count('\u201c') == B_NEW.count('\u201d')
assert C_NEW.count('\u201c') == 2 and C_NEW.count('\u201d') == 2
assert '2 values hidden' not in B_NEW.replace('“2 values hidden”', '')
assert PIN not in A_OLD + A_NEW + B_OLD + B_NEW + C_OLD + C_NEW

assert A_CAP_DELTA == 422, A_CAP_DELTA
assert A_SPAN_DELTA == -34, A_SPAN_DELTA
assert B_CAP_DELTA == 234, B_CAP_DELTA
assert B_LINE_DELTA == 0, B_LINE_DELTA
assert C_CAP_DELTA == 191, C_CAP_DELTA
assert P1_SECTION_DELTAS == {
    'redact-block': 426,
    'redact-chip': 272,
    'issues-detail-built': 229,
}, P1_SECTION_DELTAS
assert P1_NET == 927, P1_NET
assert P1_NET < GROWTH_LIMIT
assert 426 + 272 + 229 == P1_NET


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


def h2_label(sec, sid):
    m = re.search(r'<span class="sbb-label">([^<]*)</span>', sec)
    assert m and m.group(1) in ('Planned', 'Beta'), (sid, 'h2 label')
    return m.group(1)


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
    print('found: %d' % found)
    print('caption: %s' % cap)
    sys.exit(1)


def measure_section(sec, sid):
    cap = caption_of(sec, sid)[2]
    counts = {
        'pin': cap.count(PIN),
        'anchor_old': cap.count(A_OLD if sid == BLOCK else
                                B_OLD if sid == CHIP else C_OLD),
        'anchor_new': cap.count(A_NEW if sid == BLOCK else
                                B_NEW if sid == CHIP else C_NEW),
        'span_old': sec.count(A_SPAN_OLD) if sid == BLOCK else 0,
        'span_new': sec.count(A_SPAN_NEW) if sid == BLOCK else 0,
    }
    if sid == CHIP:
        counts['line_old'] = cap.count(B_LINE_OLD)
        counts['line_new'] = cap.count(B_LINE_NEW)
    return counts


def expected_counts(sid, phase, line_edit):
    if phase == 'before':
        counts = {'pin': 0, 'anchor_old': 1, 'anchor_new': 0,
                  'span_old': 1 if sid == BLOCK else 0, 'span_new': 0}
        if sid == CHIP and line_edit:
            counts['line_old'], counts['line_new'] = 1, 0
        return counts
    counts = {'pin': 1, 'anchor_old': 0, 'anchor_new': 1,
              'span_old': 0, 'span_new': 1 if sid == BLOCK else 0}
    if sid == CHIP and line_edit:
        counts['line_old'], counts['line_new'] = 0, 1
    return counts


def measured(sec, sid, line_edit):
    counts = measure_section(sec, sid)
    if sid == CHIP and not line_edit:
        counts.pop('line_old')
        counts.pop('line_new')
    return counts


def build_caption(cap, sid, line_edit):
    if sid == BLOCK:
        out = sub1(cap, A_OLD, A_NEW, 'page 1 caption planned note ' + sid)
    elif sid == CHIP:
        out = sub1(cap, B_OLD, B_NEW, 'page 1 caption count sentence ' + sid)
        if line_edit:
            out = sub1(out, B_LINE_OLD, B_LINE_NEW,
                       'page 1 caption wording line ' + sid)
    else:
        out = sub1(cap, C_OLD, C_NEW, 'page 1 caption activity sentence ' + sid)
    out += PIN_SENTENCE
    assert out.count(PIN) == 1, (sid, 'pin count', out.count(PIN))
    assert out.count(PIN_SENTENCE) == 1, (sid, 'pin sentence count',
                                          out.count(PIN_SENTENCE))
    assert out.endswith(PIN_SENTENCE), (sid, 'caption does not end with the pin')
    assert out.count('Pass 252') == 1, (sid, 'pin appears once')
    assert '\n' not in out and '\r' not in out, (sid, 'caption newline')
    assert '<' not in out and '>' not in out, (sid, 'caption markup')
    return out


def preflight_section(sec, sid):
    """Print the caption and stop before any write if an exact string is missing."""
    marker = '<section id="%s">' % sid
    assert sec.startswith(marker), sid
    assert sec.endswith('</section>'), sid
    assert sec.count('<section') == 1, (sid, 'nested section')
    _, _, cap = caption_of(sec, sid)

    if h2_label(sec, sid) != EXPECTED_LABELS[sid]:
        missing('page 1', sid, cap, 'h2 label',
                EXPECTED_LABELS[sid], h2_label(sec, sid))
    if sec.count(PIN) != 0 or cap.count(PIN) != 0:
        missing('page 1', sid, cap, 'pin before the edit', 0, sec.count(PIN))
    if cap.count('Pass 252') != 0:
        missing('page 1', sid, cap, 'Pass 252 before the edit', 0,
                cap.count('Pass 252'))
    if sec.count('Pass ') != EXPECTED_PASSES[sid]:
        missing('page 1', sid, cap, 'pass pins before the edit',
                EXPECTED_PASSES[sid], sec.count('Pass '))

    line_edit = False
    if sid == BLOCK:
        if cap.count(A_OLD) != 1:
            missing('page 1', sid, cap, 'planned note', A_OLD,
                    cap.count(A_OLD))
        if cap.count(A_NEW) != 0:
            missing('page 1', sid, cap, 'new planned note before the edit', 0,
                    cap.count(A_NEW))
        if sec.count(A_SPAN_OLD) != 1:
            missing('page 1', sid, cap, 'stage kinds span', A_SPAN_OLD,
                    sec.count(A_SPAN_OLD))
        if sec.count(A_SPAN_NEW) != 0:
            missing('page 1', sid, cap, 'new stage span before the edit', 0,
                    sec.count(A_SPAN_NEW))
        if not cap.endswith(BLOCK_END_OLD):
            missing('page 1', sid, cap, 'caption ending', BLOCK_END_OLD,
                    cap.count(BLOCK_END_OLD))
    elif sid == CHIP:
        if cap.count(B_OLD) != 1:
            missing('page 1', sid, cap, 'not-built count sentence', B_OLD,
                    cap.count(B_OLD))
        if cap.count(B_NEW) != 0:
            missing('page 1', sid, cap, 'new count sentence before the edit', 0,
                    cap.count(B_NEW))
        if cap.count(B_LINE_NEW) != 0:
            missing('page 1', sid, cap, 'new wording line before the edit', 0,
                    cap.count(B_LINE_NEW))
        line_edit = cap.count(B_LINE_OLD) == 1
        if not cap.endswith(CHIP_END_OLD):
            missing('page 1', sid, cap, 'caption ending', CHIP_END_OLD,
                    cap.count(CHIP_END_OLD))
    else:
        if cap.count(C_OLD) != 1:
            missing('page 1', sid, cap, 'activity sentence', C_OLD,
                    cap.count(C_OLD))
        if cap.count(C_NEW) != 0:
            missing('page 1', sid, cap, 'new activity sentence before the edit',
                    0, cap.count(C_NEW))
        if '&lt;who&gt;' in cap:
            missing('page 1', sid, cap, 'activity placeholder before the edit',
                    0, cap.count('&lt;who&gt;'))
        if not cap.endswith(ISSUES_END_OLD):
            missing('page 1', sid, cap, 'caption ending', ISSUES_END_OLD,
                    cap.count(ISSUES_END_OLD))

    if sec.count(PIN) != 0:
        missing('page 1', sid, cap, 'pin in the section before the edit', 0,
                sec.count(PIN))
    assert imbalance(sec) == (0, 0), (sid, 'section is unbalanced', imbalance(sec))
    return cap, line_edit


def verify_section(sec, sid, cap_new, line_edit):
    marker = '<section id="%s">' % sid
    assert sec.startswith(marker), sid
    assert sec.endswith('</section>'), sid
    assert h2_label(sec, sid) == EXPECTED_LABELS[sid], (sid, 'h2 label changed')

    _, _, cap = caption_of(sec, sid)
    if cap_new is not None:
        assert cap == cap_new, (sid, 'caption is not the computed one')
    assert cap.count(PIN) == 1, (sid, 'pin', cap.count(PIN))
    assert cap.count(PIN_SENTENCE) == 1, (sid, 'pin sentence',
                                          cap.count(PIN_SENTENCE))
    assert cap.endswith(PIN_SENTENCE), (sid, 'caption does not end with the pin')
    assert cap.count('Pass 252') == 1, (sid, 'pin appears once')
    assert sec.count(PIN) == 1, (sid, 'pin in the section', sec.count(PIN))
    assert sec.count('Pass ') == EXPECTED_PASSES[sid] + 1, (
        sid, 'pass pins', sec.count('Pass '))

    if sid == BLOCK:
        assert cap.count(A_OLD) == 0 and cap.count(A_NEW) == 1, (
            sid, 'planned note')
        assert sec.count(A_SPAN_OLD) == 0, (sid, 'old stage span remains')
        assert sec.count(A_SPAN_NEW) == 1, (
            sid, 'new stage span', sec.count(A_SPAN_NEW))
    elif sid == CHIP:
        assert cap.count(B_OLD) == 0 and cap.count(B_NEW) == 1, (
            sid, 'count sentence')
        if line_edit:
            assert cap.count(B_LINE_OLD) == 0 and cap.count(B_LINE_NEW) == 1, (
                sid, 'wording line')
        else:
            assert cap.count(B_LINE_OLD) + cap.count(B_LINE_NEW) <= 1, (
                sid, 'wording line counts')
            print('page 1 redact-chip wording line left unchanged')
    else:
        assert cap.count(C_OLD) == 0 and cap.count(C_NEW) == 1, (
            sid, 'activity sentence')
        assert cap.count('&lt;who&gt;') == 2, (sid, 'activity placeholder')
    assert imbalance(sec) == (0, 0), (sid, 'section is unbalanced', imbalance(sec))


def edit_section(sec, sid):
    cap, line_edit = preflight_section(sec, sid)
    cap_new = build_caption(cap, sid, line_edit)

    out = sec
    if sid == BLOCK:
        out = sub1(out, A_SPAN_OLD, A_SPAN_NEW, 'page 1 stage span ' + sid)
    out = set_caption(out, sid, cap, cap_new)
    verify_section(out, sid, cap_new, line_edit)

    # Reversing the exact replacements restores the section byte for byte.
    rev = sub1(out, '<p>%s</p>' % cap_new, '<p>%s</p>' % cap,
               'reverse caption ' + sid)
    if sid == BLOCK:
        rev = sub1(rev, A_SPAN_NEW, A_SPAN_OLD, 'reverse stage span ' + sid)
    assert rev == sec, (sid, 'section changed beyond the exact replacements')
    return out, cap, cap_new, line_edit


def old_section(sec, sid):
    cap = caption_of(sec, sid)[2]
    if cap.count(PIN) or sec.count(PIN):
        return False
    if sid == BLOCK:
        return (cap.count(A_OLD) == 1 and cap.count(A_NEW) == 0
                and sec.count(A_SPAN_OLD) == 1 and sec.count(A_SPAN_NEW) == 0
                and cap.endswith(BLOCK_END_OLD))
    if sid == CHIP:
        return (cap.count(B_OLD) == 1 and cap.count(B_NEW) == 0
                and cap.count(B_LINE_NEW) == 0 and cap.endswith(CHIP_END_OLD))
    return (cap.count(C_OLD) == 1 and cap.count(C_NEW) == 0
            and cap.endswith(ISSUES_END_OLD))


def new_section(sec, sid):
    cap = caption_of(sec, sid)[2]
    if cap.count(PIN) != 1 or not cap.endswith(PIN_SENTENCE):
        return False
    if cap.count(PIN_SENTENCE) != 1 or sec.count(PIN) != 1:
        return False
    if sid == BLOCK:
        return (cap.count(A_OLD) == 0 and cap.count(A_NEW) == 1
                and sec.count(A_SPAN_OLD) == 0 and sec.count(A_SPAN_NEW) == 1)
    if sid == CHIP:
        return (cap.count(B_OLD) == 0 and cap.count(B_NEW) == 1
                and cap.count(B_LINE_OLD) + cap.count(B_LINE_NEW) <= 1)
    return cap.count(C_OLD) == 0 and cap.count(C_NEW) == 1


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
for _sid in P1_SIDS:
    assert ids1_before.count(_sid) == 1, _sid
    assert ids2_before.count(_sid) == 0, (_sid, 'on page 2')
assert page1_before.count(PIN) in (0, 3), page1_before.count(PIN)
assert page2_before.count(PIN) == 0, page2_before.count(PIN)
assert page1_before.count('Pass 252') in (0, 3)
assert page2_before.count('Pass 252') == 0
assert page1_before.count('7efbcb878') in (0, 3)
assert page2_before.count('7efbcb878') == 0
assert page1_len < PAGE1_LIMIT, (page1_len, PAGE1_LIMIT)
assert page2_len < PAGE2_LIMIT, (page2_len, PAGE2_LIMIT)
assert imbalance(page1_before) == (0, 0), ('page 1 is unbalanced',
                                          imbalance(page1_before))
assert imbalance(page2_before) == (0, 0), ('page 2 is unbalanced',
                                          imbalance(page2_before))

# The TOC and the h2 labels are not edited; they are recorded and checked again.
toc1_before = toc_nav(page1_before)
for _sid in P1_SIDS:
    assert toc1_before.count('href="#%s"' % _sid) == 1, (
        _sid, 'TOC href count')
    assert page1_before.count('href="#%s"' % _sid) == 1, (
        _sid, 'page href count')
    assert page1_before.count('id="%s"' % _sid) == 1, (_sid, 'page id count')

old = {sid: read_section(page1_before, sid) for sid in P1_SIDS}
labels_before = {sid: h2_label(old[sid], sid) for sid in P1_SIDS}
assert labels_before == EXPECTED_LABELS, labels_before

states = {}
for sid in P1_SIDS:
    if old_section(old[sid], sid):
        states[sid] = 'old'
    elif new_section(old[sid], sid):
        states[sid] = 'new'
    else:
        _cap = caption_of(old[sid], sid)[2]
        if sid == BLOCK and _cap.count(A_OLD) != 1:
            missing('page 1', sid, _cap, 'planned note', A_OLD,
                    _cap.count(A_OLD))
        if sid == BLOCK and old[sid].count(A_SPAN_OLD) != 1:
            missing('page 1', sid, _cap, 'stage kinds span', A_SPAN_OLD,
                    old[sid].count(A_SPAN_OLD))
        if sid == CHIP and _cap.count(B_OLD) != 1:
            missing('page 1', sid, _cap, 'not-built count sentence', B_OLD,
                    _cap.count(B_OLD))
        if sid == ISSUES and _cap.count(C_OLD) != 1:
            missing('page 1', sid, _cap, 'activity sentence', C_OLD,
                    _cap.count(C_OLD))
        missing('page 1', sid, _cap, 'section state',
                'a fully old or a fully applied section', 0)
old_count = sum(1 for state in states.values() if state == 'old')
new_count = sum(1 for state in states.values() if state == 'new')
assert old_count + new_count == 3, states
if old_count not in (0, 3):
    _sid = P1_SIDS[0]
    _cap = caption_of(old[_sid], _sid)[2]
    missing('page 1', _sid, _cap, 'all three sections old or all three applied',
            '3 old or 3 new sections', old_count)
APPLIED = old_count == 0
assert APPLIED == (states == {sid: 'new' for sid in P1_SIDS})

if APPLIED:
    line_edit = old[CHIP].count(B_LINE_NEW) == 1
    for sid in P1_SIDS:
        verify_section(old[sid], sid, None, line_edit)
    caps_before = {sid: caption_of(old[sid], sid)[2] for sid in P1_SIDS}
    caps_after = dict(caps_before)
    counts1_before = {sid: measured(old[sid], sid, line_edit) for sid in P1_SIDS}
    assert all(counts1_before[sid] == expected_counts(sid, 'after', line_edit)
               for sid in P1_SIDS), counts1_before
    counts1_after = dict(counts1_before)
    page1_after = page1_before
    page1_after_bytes = page1_bytes
    page1_after_len = page1_len
    page1_after_sha = page1_sha
    page1_delta = 0
    actual1_deltas = {sid: 0 for sid in P1_SIDS}
    lines_edited = line_edit
else:
    line_edit = old[CHIP].count(B_LINE_OLD) == 1
    print('page 1 redact-chip wording line: %s'
          % ('line -> mark' if line_edit else
             'not present exactly once (%d); skipped'
             % old[CHIP].count(B_LINE_OLD)))
    for sid in P1_SIDS:
        preflight_section(old[sid], sid)
        assert measured(old[sid], sid, line_edit) == expected_counts(
            sid, 'before', line_edit), (
            sid, measured(old[sid], sid, line_edit))

    new, caps_before, caps_after = {}, {}, {}
    for sid in P1_SIDS:
        new[sid], caps_before[sid], caps_after[sid], _line = edit_section(
            old[sid], sid)
        assert sid != CHIP or _line == line_edit, (
            sid, 'wording line decision changed')
    counts1_before = {sid: measured(old[sid], sid, line_edit) for sid in P1_SIDS}
    counts1_after = {sid: measured(new[sid], sid, line_edit) for sid in P1_SIDS}
    for sid in P1_SIDS:
        assert counts1_before[sid] == expected_counts(sid, 'before', line_edit), (
            sid, counts1_before[sid])
        assert counts1_after[sid] == expected_counts(sid, 'after', line_edit), (
            sid, counts1_after[sid])
    lines_edited = line_edit

    page1_after = page1_before
    for sid in P1_SIDS:
        page1_after = sub1(page1_after, old[sid], new[sid], 'page 1 ' + sid)
    assert page1_after != page1_before
    assert section_ids(page1_after) == ids1_before, 'page 1 section ids or order changed'
    assert page1_after.count('<section id=') == EXPECTED_P1_SECTIONS
    assert page1_after.count('</section>') == EXPECTED_P1_SECTIONS
    assert page1_after.count(PIN) == 3, page1_after.count(PIN)
    assert page1_after.count(PIN_SENTENCE) == 3, page1_after.count(PIN_SENTENCE)
    assert page1_after.count('Pass 252') == 3, page1_after.count('Pass 252')
    assert page1_after.count('7efbcb878') == 3, page1_after.count('7efbcb878')
    assert page1_after.count(A_OLD) == 0, page1_after.count(A_OLD)
    assert page1_after.count(A_NEW) == 1, page1_after.count(A_NEW)
    assert page1_after.count(B_OLD) == 0, page1_after.count(B_OLD)
    assert page1_after.count(B_NEW) == 1, page1_after.count(B_NEW)
    assert page1_after.count(C_OLD) == 0, page1_after.count(C_OLD)
    assert page1_after.count(C_NEW) == 1, page1_after.count(C_NEW)
    assert page1_after.count(A_SPAN_OLD) == 1, page1_after.count(A_SPAN_OLD)
    assert page1_after.count(A_SPAN_NEW) == 1, page1_after.count(A_SPAN_NEW)
    if lines_edited:
        assert page1_after.count(B_LINE_OLD) == 0, page1_after.count(B_LINE_OLD)
        assert page1_after.count(B_LINE_NEW) == 1, page1_after.count(B_LINE_NEW)
    else:
        assert page1_after.count(B_LINE_NEW) == 0, page1_after.count(B_LINE_NEW)

    for sid in P1_SIDS:
        verify_section(new[sid], sid, caps_after[sid], line_edit)
        assert h2_label(new[sid], sid) == labels_before[sid], (
            sid, 'h2 label changed')
    assert toc_nav(page1_after) == toc1_before, 'page 1 TOC changed'

    # Nothing outside the three sections moved.
    _p1_old_pieces = [('page 1 ' + sid, old[sid]) for sid in P1_SIDS]
    _p1_new_pieces = [('page 1 ' + sid, new[sid]) for sid in P1_SIDS]
    assert outside_chunks(page1_after, _p1_new_pieces) == outside_chunks(
        page1_before, _p1_old_pieces), (
        'page 1 bytes outside the three target sections changed')
    reverted = page1_after
    for sid in reversed(P1_SIDS):
        reverted = sub1(reverted, new[sid], old[sid], 'reverse page 1 ' + sid)
    assert reverted == page1_before, 'page 1 changed outside the target sections'
    assert page1_before.count('\n') == page1_after.count('\n'), (
        'page 1 newline count changed')
    assert page1_before.count('\r') == page1_after.count('\r'), (
        'page 1 carriage-return count changed')
    assert page1_before.endswith('\n') == page1_after.endswith('\n'), (
        'page 1 trailing newline changed')

    page1_after_bytes = page1_after.encode('utf-8')
    page1_after_len = len(page1_after_bytes)
    page1_delta = page1_after_len - page1_len
    actual1_deltas = {sid: blen(new[sid]) - blen(old[sid]) for sid in P1_SIDS}
    assert actual1_deltas == P1_SECTION_DELTAS, actual1_deltas
    assert page1_delta == P1_NET, (page1_delta, P1_NET)
    assert 0 < page1_delta < GROWTH_LIMIT, (page1_delta, GROWTH_LIMIT)
    assert page1_after_len < PAGE1_LIMIT, (page1_after_len, PAGE1_LIMIT)
    assert page1_after_len < page1_len + GROWTH_LIMIT, (
        page1_after_len, page1_len, GROWTH_LIMIT)
    page1_after_sha = sha256(page1_after_bytes)
    assert imbalance(page1_after) == (0, 0), (
        'page 1 is unbalanced after the edit', imbalance(page1_after))

# Page 2 is read only: no computed copy exists and nothing may change.
page2_after = page2_before
page2_after_bytes = page2_bytes
page2_after_len = page2_len
page2_after_sha = page2_sha
assert page2_after_bytes == page2_bytes
assert page2_after_sha == page2_sha
assert page2_after.count(PIN) == 0, page2_after.count(PIN)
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
def report_p1(caps_b, caps_a, counts_b, counts_a, already, before_len, after_len,
              before_sha, after_sha, section_delta):
    print('page 1 sections: %d%s'
          % (len(section_ids(page1_after)), ' (unchanged)' if already else ''))
    for sid in P1_SIDS:
        b, a = counts_b[sid], counts_a[sid]
        print('page 1 %s caption bytes: %d -> %d (%+d)'
              % (sid, blen(caps_b[sid]), blen(caps_a[sid]),
                 blen(caps_a[sid]) - blen(caps_b[sid])))
        print('page 1 %s pin in the caption: %d -> %d'
              % (sid, b['pin'], a['pin']))
        print('page 1 %s old sentence: %d -> %d'
              % (sid, b['anchor_old'], a['anchor_old']))
        print('page 1 %s new sentence: %d -> %d'
              % (sid, b['anchor_new'], a['anchor_new']))
        if sid == BLOCK:
            print('page 1 %s stage kinds span: old %d -> %d, new %d -> %d'
                  % (sid, b['span_old'], a['span_old'],
                     b['span_new'], a['span_new']))
        if sid == CHIP:
            print('page 1 %s wording line: line %s -> %s, mark %s -> %s'
                  % (sid, b.get('line_old', '-'), a.get('line_old', '-'),
                     b.get('line_new', '-'), a.get('line_new', '-')))
    print('page 1 h2 labels: %s (unchanged)'
          % ', '.join('%s=%s' % (sid, labels_before[sid]) for sid in P1_SIDS))
    print('page 1 TOC links for the three ids: unchanged')
    print('page 1 target section bytes delta: %+d' % section_delta)
    print('page 1 bytes before: %d' % before_len)
    print('page 1 bytes after: %d%s'
          % (after_len, ' (unchanged)' if already else ''))
    print('page 1 bytes delta: %+d' % (after_len - before_len))
    print('page 1 growth cap: after < before + %d: %s (headroom %+d)'
          % (GROWTH_LIMIT, after_len < before_len + GROWTH_LIMIT,
             before_len + GROWTH_LIMIT - after_len))
    print('page 1 bytes outside the three sections: byte-identical%s'
          % (' (unchanged)' if already else ''))
    print('page 1 sha256 before: %s' % before_sha)
    print('page 1 sha256 after: %s%s'
          % (after_sha, ' (unchanged)' if already else ''))


def report_p2(already, before_len, after_len, before_sha, after_sha, text):
    print('page 2 sections: %d (read only)'
          % len(section_ids(text)))
    for sid in P1_SIDS:
        print('page 2 has no %s: %d' % (sid, text.count('id="%s"' % sid)))
    print('page 2 bytes before: %d' % before_len)
    print('page 2 bytes after: %d%s'
          % (after_len, ' (unchanged)' if already else ' (unchanged)'))
    print('page 2 bytes delta: %+d' % (after_len - before_len))
    print('page 2 growth cap: abs(delta) < %d: %s'
          % (PAGE2_LIMIT, abs(after_len - before_len) < PAGE2_LIMIT))
    print('page 2 bytes outside the three target sections: byte-identical')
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

report_p1(caps_before, caps_after, counts1_before, counts1_after, APPLIED,
          page1_len, page1_after_len, page1_sha, page1_after_sha,
          0 if APPLIED else sum(actual1_deltas.values()))
report_p2(APPLIED, page2_len, page2_after_len, page2_sha, page2_after_sha,
          page2_after)
print('outside the three target sections: byte-identical')
print('page 1 bytes: %d -> %d (%+d)'
      % (page1_len, page1_after_len, page1_after_len - page1_len))
print('page 2 bytes: %d -> %d (%+d)'
      % (page2_len, page2_after_len, page2_after_len - page2_len))
print('page 1 sha256: %s' % page1_after_sha)
print('page 2 sha256: %s' % page2_after_sha)
if APPLIED:
    print('second run: page 1 and page 2 byte-identical (nothing written)')
