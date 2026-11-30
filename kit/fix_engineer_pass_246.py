#!/usr/bin/env python3
"""Engineer, pass 246: multi-repository PR rows name their repository after app PR #2055.

Page 1 (artifacts/engineer-designs.html), inside one section:

  multirepo-pr-watch-planned
                      the h2 label stays Beta. In the header's pull request
                      popover, row 1's title span "#142" becomes
                      "orbyn-engineering #142" and its aria-label becomes
                      "orbyn-engineering #142 Return to the page people came
                      from"; its muted mono line "orbyn-engineering · fix/login"
                      stays. Row 2's title span "#31" becomes "orbyn-planner #31"
                      and its aria-label becomes "orbyn-planner #31 Add the feed
                      time zone"; its muted mono line "orbyn-planner · fix/login"
                      becomes "orbyn-engineering · fix/login" (the thread's
                      project). The caption phrase "one list names each row by
                      its repository, with the same Watch switch and the same
                      notices." becomes "one list starts each row's title with
                      its repository beside the number (orbyn-planner #31), the
                      primary's rows too, and the line below each row keeps the
                      thread's project and branch, with the same Watch switch and
                      the same notices.", and the caption gains the trailing
                      sentence "Pass 246 (app origin/main 9cd14315)." after its
                      existing pass-243 pin.

Page 2 (artifacts/engineer-designs-2.html), inside one section:

  multirepo-pr-watch-read-failed
                      the h2 label stays Beta. Its one row's title span "#142"
                      becomes "orbyn-engineering #142" with the same aria-label
                      prefix; its mono line "orbyn-engineering · fix/login" stays.
                      The caption gains, after its existing pass-243 pin, " Rows
                      are titled with their repository and number. Pass 246 (app
                      origin/main 9cd14315).".

Each section must contain exactly one of every replaced string (page 1 has two
rows, page 2 one), and each old string is replaced in its section only: all bytes
outside the two sections, every newline included, are unchanged. Both pages grow
by less than 800 bytes. The pin "Pass 246 (app origin/main 9cd14315)" appears once
on page 1 and once on page 2. A second run prints "already applied" and writes
nothing.

The row title's CSS is checked, not edited: .prr .tt .n carries flex:none and no
overflow, text-overflow or white-space, so the repository name stays on one line
and no nowrap-ellipsis hides it. The rules are printed before the edit and the
stylesheet is asserted byte-identical after it.

--out-page1 PATH / --out-page2 PATH read and write those copies instead of the
artifacts. --dry-run exercises every assertion and writes nothing at all. If an
exact string is missing, the caption is printed and the script exits 1 without
writing.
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

PIN = 'Pass 246 (app origin/main 9cd14315)'
P1 = 'multirepo-pr-watch-planned'
P2 = 'multirepo-pr-watch-read-failed'
EXPECTED_P1_SECTIONS = 1733
EXPECTED_P2_SECTIONS = 20
GROWTH_LIMIT = 800
PAGE1_LIMIT = 16_777_216
PAGE2_LIMIT = 1_000_000

LABEL_PLANNED = '<span class="sbb-label">Planned</span>'
LABEL_BETA = '<span class="sbb-label">Beta</span>'
PASS243 = 'Pass 243 (app origin/main 75707ed0c).'

ROW1_OLD = '<span class="n">#142</span>'
ROW1_NEW = '<span class="n">orbyn-engineering #142</span>'
ARIA1_OLD = 'aria-label="#142 Return to the page people came from"'
ARIA1_NEW = 'aria-label="orbyn-engineering #142 Return to the page people came from"'
ROW2_OLD = '<span class="n">#31</span>'
ROW2_NEW = '<span class="n">orbyn-planner #31</span>'
ARIA2_OLD = 'aria-label="#31 Add the feed time zone"'
ARIA2_NEW = 'aria-label="orbyn-planner #31 Add the feed time zone"'
MONO1 = '<span class="mono">orbyn-engineering · fix/login</span>'
MONO2_OLD = '<span class="mono">orbyn-planner · fix/login</span>'
MONO2_NEW = '<span class="mono">orbyn-engineering · fix/login</span>'

P1_PHRASE_OLD = (
    'one list names each row by its repository, with the same Watch switch and '
    'the same notices.')
P1_PHRASE_NEW = (
    'one list starts each row’s title with its repository beside the number '
    '(orbyn-planner #31), the primary’s rows too, and the line below each row '
    'keeps the thread’s project and branch, with the same Watch switch and the '
    'same notices.')
P1_CAPTION_OLD = (
    'Beta. The header’s PR chip and its list cover every repository of the '
    'thread: the chip counts all of their pull requests (PR 2), and one list '
    'names each row by its repository, with the same Watch switch and the same '
    'notices. Each other repository is read on its own, up to 8. A repository '
    'with no pull request adds no rows. Built in pull request #2055 (app main '
    '75707ed0c). Names, numbers, branches and messages in the frame are '
    'samples. Pass 243 (app origin/main 75707ed0c).')
P1_CAPTION_NEW = (
    P1_CAPTION_OLD.replace(P1_PHRASE_OLD, P1_PHRASE_NEW) + ' ' + PIN + '.')

P2_CAPTION_OLD = (
    'Beta. The header’s pull request list reads each of the thread’s '
    'repositories on its own. When one read fails, the rows of the others stay, '
    'the chip counts only what was read, and one muted line at the foot of the '
    'list says which repository could not be read, with a plain Retry that '
    'reads that repository again. Nothing else changes: Watch and Open work on '
    'the rows that are there. A repository with no pull request adds no rows '
    'and no line. Built in pull request #2055 (app main 75707ed0c). Sample '
    'data. Pass 243 (app origin/main 75707ed0c).')
P2_ROWS = 'Rows are titled with their repository and number.'
P2_APPEND = ' ' + P2_ROWS + ' ' + PIN + '.'
P2_CAPTION_NEW = P2_CAPTION_OLD + P2_APPEND


def blen(s):
    return len(s.encode('utf-8'))


# Sanity checks on the strings built above.
assert PIN == 'Pass 246 (app origin/main 9cd14315)'
assert PIN.count('9cd14315') == 1 and PIN.endswith(')')
assert not PIN.endswith('.')
assert PASS243 == 'Pass 243 (app origin/main 75707ed0c).'
assert PASS243.count('75707ed0c') == 1 and PASS243.endswith('.')
assert PIN not in PASS243 and PASS243 not in PIN

assert ROW1_NEW == '<span class="n">orbyn-engineering #142</span>'
assert ROW1_OLD == '<span class="n">#142</span>'
assert 'orbyn-engineering #142' in ROW1_NEW
assert ARIA1_NEW == ('aria-label="orbyn-engineering #142 Return to the page '
                     'people came from"')
assert ROW2_NEW == '<span class="n">orbyn-planner #31</span>'
assert ARIA2_NEW == 'aria-label="orbyn-planner #31 Add the feed time zone"'
assert MONO2_NEW == MONO1
assert MONO2_OLD != MONO1
assert MONO2_OLD == '<span class="mono">orbyn-planner · fix/login</span>'
assert MONO1 == '<span class="mono">orbyn-engineering · fix/login</span>'

assert P1_PHRASE_OLD in P1_CAPTION_OLD
assert P1_CAPTION_OLD.count(P1_PHRASE_OLD) == 1
assert P1_PHRASE_OLD.count('one list names each row by its repository') == 1
assert P1_PHRASE_NEW.startswith('one list starts each row’s title ')
assert P1_PHRASE_NEW.endswith('with the same Watch switch and the same notices.')
assert P1_PHRASE_NEW.count('orbyn-planner #31') == 1
assert P1_PHRASE_NEW.count('the primary’s rows too') == 1
assert P1_PHRASE_NEW.count('the thread’s project and branch') == 1
assert P1_CAPTION_OLD.startswith('Beta. ')
assert P1_CAPTION_OLD.count(PASS243) == 1
assert P1_CAPTION_OLD.endswith(PASS243)
assert P1_CAPTION_NEW.startswith('Beta. ')
assert P1_CAPTION_NEW.count(P1_PHRASE_OLD) == 0
assert P1_CAPTION_NEW.count(P1_PHRASE_NEW) == 1
assert P1_CAPTION_NEW.count(PASS243) == 1
assert P1_CAPTION_NEW.count(PIN) == 1
assert P1_CAPTION_NEW.endswith(PASS243 + ' ' + PIN + '.')
assert P1_CAPTION_NEW.endswith(PIN + '.')
assert 'Planned' not in P1_CAPTION_NEW
assert blen(P1_CAPTION_NEW) > blen(P1_CAPTION_OLD)

assert P2_CAPTION_OLD.startswith('Beta. ')
assert P2_CAPTION_OLD.count(PASS243) == 1
assert P2_CAPTION_OLD.endswith(PASS243)
assert P2_ROWS == 'Rows are titled with their repository and number.'
assert P2_APPEND == ' ' + P2_ROWS + ' ' + PIN + '.'
assert P2_APPEND.startswith(' Rows are titled ')
assert P2_APPEND.endswith(PIN + '.')
assert P2_CAPTION_NEW == P2_CAPTION_OLD + ' ' + P2_ROWS + ' ' + PIN + '.'
assert P2_CAPTION_NEW.count(PASS243) == 1
assert P2_CAPTION_NEW.count(P2_ROWS) == 1
assert P2_CAPTION_NEW.count(PIN) == 1
assert P2_CAPTION_NEW.endswith(PASS243 + P2_APPEND)
assert P2_CAPTION_NEW.endswith(PIN + '.')
assert 'Planned' not in P2_CAPTION_NEW

# Exact net byte change, from the exact replacements (curly apostrophes differ
# in byte length, so use blen, not len).
P1_NET = (blen(ROW1_NEW) - blen(ROW1_OLD)
          + blen(ARIA1_NEW) - blen(ARIA1_OLD)
          + blen(ROW2_NEW) - blen(ROW2_OLD)
          + blen(ARIA2_NEW) - blen(ARIA2_OLD)
          + blen(MONO2_NEW) - blen(MONO2_OLD)
          + blen(P1_CAPTION_NEW) - blen(P1_CAPTION_OLD))
P2_NET = (blen(ROW1_NEW) - blen(ROW1_OLD)
          + blen(ARIA1_NEW) - blen(ARIA1_OLD)
          + blen(P2_CAPTION_NEW) - blen(P2_CAPTION_OLD))
assert P1_NET == 251, P1_NET
assert P2_NET == 123, P2_NET
assert 0 < P1_NET < GROWTH_LIMIT, P1_NET
assert 0 < P2_NET < GROWTH_LIMIT, P2_NET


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
    WRITE1 = WRITE2 = None
else:
    WRITE1 = os.path.abspath(OUT1) if OUT1 else PAGE1
    WRITE2 = os.path.abspath(OUT2) if OUT2 else PAGE2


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


def sub_last(s, old, new, what=''):
    """Replace the last occurrence; used only where the new mono line is identical
    to row 1's unchanged one."""
    assert old, what
    n = s.count(old)
    assert n >= 1, '%s: expected at least 1 occurrence, found %d' % (what, n)
    head, sep, tail = s.rpartition(old)
    assert sep, what
    return head + new + tail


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


def outside_chunks(text, sections):
    spans = []
    for sid, sec in sections.items():
        assert text.count(sec) == 1, (sid, 'outside check section count', text.count(sec))
        start = text.index(sec)
        spans.append((start, start + len(sec)))
    spans.sort()
    out, previous = [], 0
    for start, end in spans:
        out.append(text[previous:start])
        previous = end
    out.append(text[previous:])
    return out


def toc_check(text, sid, page):
    """The TOC link for the id exists, carries no Planned marker, and stays put."""
    m = re.search(r'<nav class="toc".*?</nav>', text, re.S)
    assert m, (page, 'no TOC')
    nav = m.group(0)
    links = re.findall(r'<a href="#%s">.*?</a>' % re.escape(sid), nav, re.S)
    assert len(links) == 1, (page, sid, 'TOC link count', len(links))
    link = links[0]
    print('%s TOC link for %s: %s' % (page, sid, link))
    print('%s TOC Planned marker for %s: %s'
          % (page, sid, 'yes' if 'Planned' in link else 'no'))
    assert 'Planned' not in link, (page, sid, 'TOC link carries Planned', link)
    assert text.count('href="#%s"' % sid) == 1, (page, sid, 'href count')
    assert text.count('id="%s"' % sid) == 1, (page, sid, 'id count')
    return link


def css_rules(text, selector):
    """Every exact rule body for the selector, in document order."""
    return re.findall(re.escape(selector) + r'\s*\{([^}]*)\}', text)


CSS_SELECTORS = ('.prr .tt', '.prr .tt .n')


def css_snapshot(text):
    return {sel: css_rules(text, sel) for sel in CSS_SELECTORS}


def report_css(page, text):
    """Print the row-title rules and report whether .n clips or hides the name."""
    snap = css_snapshot(text)
    for sel in CSS_SELECTORS:
        rules = snap[sel]
        assert rules, (page, 'no CSS rule', sel)
        for i, body in enumerate(rules, 1):
            print('%s CSS rule %s (#%d): %s{%s}' % (page, sel, i, sel, body))
    n_rules = snap['.prr .tt .n']
    assert len(n_rules) == 1, (page, '.prr .tt .n rule count', len(n_rules))
    n_rule = n_rules[0]
    n_compact = re.sub(r'\s+', '', n_rule)
    flex_none = 'flex:none' in n_compact
    overflow_hidden = 'overflow:hidden' in n_compact
    ellipsis = 'text-overflow:ellipsis' in n_compact
    nowrap = 'white-space:nowrap' in n_compact
    clips = overflow_hidden or ellipsis or nowrap
    print('%s row title .n: flex:none %s, overflow:hidden %s, '
          'text-overflow:ellipsis %s, white-space:nowrap %s'
          % (page, flex_none, overflow_hidden, ellipsis, nowrap))
    print('%s row title .n repository name on one line: %s'
          % (page, flex_none and not clips))
    print('%s row title .n is clipped or hidden by nowrap-ellipsis: %s'
          % (page, clips))
    assert flex_none, (page, '.n does not keep the name on one line', n_rule)
    assert not clips, (page, '.n clips or ellipsizes the name', n_rule)
    print('%s CSS .prr .tt/.n needs no change: True (not edited)' % page)
    return snap


def missing(page, sid, cap, what, wanted, found):
    print('%s: missing exact string in section %s: %s' % (page, sid, what))
    print('wanted: %s' % wanted)
    print('found: %d' % found)
    print('caption: %s' % cap)
    sys.exit(1)


def verify_p1(sec):
    assert sec.startswith('<section id="%s">' % P1), P1
    assert sec.endswith('</section>'), P1
    assert h2_label(sec, P1) == 'Beta', P1
    assert sec.count(LABEL_BETA) == 1, (P1, 'Beta label', sec.count(LABEL_BETA))
    assert sec.count(LABEL_PLANNED) == 0, (P1, 'Planned label remains')
    assert sec.count('<div class="prr"') == 2, (P1, 'popover row count',
                                                 sec.count('<div class="prr"'))

    _, _, cap = caption_of(sec, P1)
    assert cap == P1_CAPTION_NEW, (P1, 'caption is not the new caption')
    assert cap.count(PASS243) == 1, (P1, 'pass-243 sentence', cap.count(PASS243))
    assert cap.count(PIN) == 1, (P1, 'pin', cap.count(PIN))
    assert cap.count(P1_PHRASE_OLD) == 0, (P1, 'old caption phrase remains')
    assert cap.count(P1_PHRASE_NEW) == 1, (P1, 'new caption phrase',
                                           cap.count(P1_PHRASE_NEW))
    assert cap.endswith(PASS243 + ' ' + PIN + '.'), (P1, 'caption ending')

    assert sec.count(ROW1_OLD) == 0, (P1, 'old row 1 title span')
    assert sec.count(ROW1_NEW) == 1, (P1, 'new row 1 title span')
    assert sec.count(ARIA1_OLD) == 0, (P1, 'old row 1 aria-label')
    assert sec.count(ARIA1_NEW) == 1, (P1, 'new row 1 aria-label')
    assert sec.count(ROW2_OLD) == 0, (P1, 'old row 2 title span')
    assert sec.count(ROW2_NEW) == 1, (P1, 'new row 2 title span')
    assert sec.count(ARIA2_OLD) == 0, (P1, 'old row 2 aria-label')
    assert sec.count(ARIA2_NEW) == 1, (P1, 'new row 2 aria-label')
    assert sec.count(MONO2_OLD) == 0, (P1, 'row 2 still names orbyn-planner')
    assert sec.count(MONO1) == 2, (P1, 'both mono lines are the thread project',
                                   sec.count(MONO1))
    assert imbalance(sec) == (0, 0), (P1, 'section is unbalanced', imbalance(sec))


def verify_p2(sec):
    assert sec.startswith('<section id="%s">' % P2), P2
    assert sec.endswith('</section>'), P2
    assert h2_label(sec, P2) == 'Beta', P2
    assert sec.count(LABEL_BETA) == 1, (P2, 'Beta label', sec.count(LABEL_BETA))
    assert sec.count(LABEL_PLANNED) == 0, (P2, 'Planned label remains')
    assert sec.count('<div class="prr"') == 1, (P2, 'popover row count',
                                                 sec.count('<div class="prr"'))

    _, _, cap = caption_of(sec, P2)
    assert cap == P2_CAPTION_NEW, (P2, 'caption is not the new caption')
    assert cap.count(PASS243) == 1, (P2, 'pass-243 sentence', cap.count(PASS243))
    assert cap.count(P2_ROWS) == 1, (P2, 'rows sentence', cap.count(P2_ROWS))
    assert cap.count(PIN) == 1, (P2, 'pin', cap.count(PIN))
    assert cap.endswith(PASS243 + P2_APPEND), (P2, 'caption ending')
    assert cap.endswith(PIN + '.'), (P2, 'caption does not end with the pin')

    assert sec.count(ROW1_OLD) == 0, (P2, 'old row title span')
    assert sec.count(ROW1_NEW) == 1, (P2, 'new row title span')
    assert sec.count(ARIA1_OLD) == 0, (P2, 'old row aria-label')
    assert sec.count(ARIA1_NEW) == 1, (P2, 'new row aria-label')
    assert sec.count(ROW2_OLD) == 0, (P2, 'unexpected second row')
    assert sec.count(MONO1) == 1, (P2, 'mono line changed', sec.count(MONO1))
    assert sec.count(MONO2_OLD) == 0, (P2, 'unexpected orbyn-planner mono line')
    assert imbalance(sec) == (0, 0), (P2, 'section is unbalanced', imbalance(sec))


def preflight_p1(sec):
    """Print the caption and stop before any write if an exact string is missing."""
    assert sec.startswith('<section id="%s">' % P1), P1
    assert sec.endswith('</section>'), P1
    _, _, cap = caption_of(sec, P1)

    n = sec.count(LABEL_BETA)
    if n != 1 or h2_label(sec, P1) != 'Beta':
        missing('page 1', P1, cap, 'Beta h2 label (kept)', LABEL_BETA, n)
    n = sec.count(LABEL_PLANNED)
    if n != 0:
        missing('page 1', P1, cap, 'Planned h2 label (must be absent)', '0', n)
    n = sec.count('<div class="prr"')
    if n != 2:
        missing('page 1', P1, cap, 'popover rows', '2', n)

    for old, what in (
            (ROW1_OLD, 'row 1 title span'),
            (ARIA1_OLD, 'row 1 aria-label'),
            (ROW2_OLD, 'row 2 title span'),
            (ARIA2_OLD, 'row 2 aria-label'),
            (MONO2_OLD, 'row 2 mono line')):
        n = sec.count(old)
        if n != 1:
            missing('page 1', P1, cap, what, old, n)
    for new, what in (
            (ROW1_NEW, 'new row 1 title span'),
            (ARIA1_NEW, 'new row 1 aria-label'),
            (ROW2_NEW, 'new row 2 title span'),
            (ARIA2_NEW, 'new row 2 aria-label')):
        n = sec.count(new)
        if n != 0:
            missing('page 1', P1, cap, what + ' before the edit', '0', n)
    n = sec.count(MONO1)
    if n != 1:
        missing('page 1', P1, cap, 'row 1 mono line', MONO1, n)

    n = cap.count(P1_PHRASE_OLD)
    if n != 1:
        missing('page 1', P1, cap, 'caption phrase', P1_PHRASE_OLD, n)
    n = cap.count(PASS243)
    if n != 1 or not cap.endswith(PASS243):
        missing('page 1', P1, cap, 'pass-243 sentence at the caption end',
                PASS243, n)
    if cap != P1_CAPTION_OLD:
        missing('page 1', P1, cap, 'whole old caption', P1_CAPTION_OLD,
                sec.count(P1_CAPTION_OLD))
    n = cap.count(P1_PHRASE_NEW)
    if n != 0:
        missing('page 1', P1, cap, 'new caption phrase before the edit', '0', n)

    if PIN in sec or P1_CAPTION_NEW in sec:
        print('page 1: section %s already carries the pin or new caption' % P1)
        print('caption: %s' % cap)
        sys.exit(1)
    assert imbalance(sec) == (0, 0), (P1, 'section is unbalanced', imbalance(sec))
    return cap


def preflight_p2(sec):
    """Print the caption and stop before any write if an exact string is missing."""
    assert sec.startswith('<section id="%s">' % P2), P2
    assert sec.endswith('</section>'), P2
    _, _, cap = caption_of(sec, P2)

    n = sec.count(LABEL_BETA)
    if n != 1 or h2_label(sec, P2) != 'Beta':
        missing('page 2', P2, cap, 'Beta h2 label (kept)', LABEL_BETA, n)
    n = sec.count(LABEL_PLANNED)
    if n != 0:
        missing('page 2', P2, cap, 'Planned h2 label (must be absent)', '0', n)
    n = sec.count('<div class="prr"')
    if n != 1:
        missing('page 2', P2, cap, 'popover rows', '1', n)

    for old, what in (
            (ROW1_OLD, 'row title span'),
            (ARIA1_OLD, 'row aria-label')):
        n = sec.count(old)
        if n != 1:
            missing('page 2', P2, cap, what, old, n)
    for new, what in (
            (ROW1_NEW, 'new row title span'),
            (ARIA1_NEW, 'new row aria-label')):
        n = sec.count(new)
        if n != 0:
            missing('page 2', P2, cap, what + ' before the edit', '0', n)
    n = sec.count(MONO1)
    if n != 1:
        missing('page 2', P2, cap, 'row mono line', MONO1, n)
    n = sec.count(ROW2_OLD) + sec.count(ARIA2_OLD)
    if n != 0:
        missing('page 2', P2, cap, 'unexpected second row', '0', n)

    n = cap.count(PASS243)
    if n != 1 or not cap.endswith(PASS243):
        missing('page 2', P2, cap, 'pass-243 sentence at the caption end',
                PASS243, n)
    if cap != P2_CAPTION_OLD:
        missing('page 2', P2, cap, 'whole old caption', P2_CAPTION_OLD,
                sec.count(P2_CAPTION_OLD))
    n = cap.count(P2_ROWS)
    if n != 0:
        missing('page 2', P2, cap, 'rows sentence before the edit', '0', n)

    if PIN in sec or P2_CAPTION_NEW in sec:
        print('page 2: section %s already carries the pin or new caption' % P2)
        print('caption: %s' % cap)
        sys.exit(1)
    assert imbalance(sec) == (0, 0), (P2, 'section is unbalanced', imbalance(sec))
    return cap


def edit_p1(sec):
    cap = preflight_p1(sec)
    out = sec
    for old, new, what in (
            (ROW1_OLD, ROW1_NEW, 'page 1 row 1 title span'),
            (ARIA1_OLD, ARIA1_NEW, 'page 1 row 1 aria-label'),
            (ROW2_OLD, ROW2_NEW, 'page 1 row 2 title span'),
            (ARIA2_OLD, ARIA2_NEW, 'page 1 row 2 aria-label'),
            (MONO2_OLD, MONO2_NEW, 'page 1 row 2 mono line')):
        out = sub1(out, old, new, what)
    cap_new = sub1(cap, P1_PHRASE_OLD, P1_PHRASE_NEW, 'page 1 caption phrase')
    cap_new = cap_new + ' ' + PIN + '.'
    assert cap_new == P1_CAPTION_NEW, (P1, 'new caption assembly')
    out = set_caption(out, P1, cap, cap_new)
    verify_p1(out)

    # Reversing the exact replacements restores the section byte for byte. The
    # row-2 mono line is now identical to row 1's, so undo it at the last
    # occurrence, after the two rows are otherwise back to their old form.
    rev = sub1(out, ROW1_NEW, ROW1_OLD, 'reverse page 1 row 1 title')
    rev = sub1(rev, ARIA1_NEW, ARIA1_OLD, 'reverse page 1 row 1 aria-label')
    rev = sub1(rev, ROW2_NEW, ROW2_OLD, 'reverse page 1 row 2 title')
    rev = sub1(rev, ARIA2_NEW, ARIA2_OLD, 'reverse page 1 row 2 aria-label')
    assert rev.count(MONO2_NEW) == 2, ('page 1', 'both mono lines', rev.count(MONO2_NEW))
    rev = sub_last(rev, MONO2_NEW, MONO2_OLD, 'reverse page 1 row 2 mono line')
    rev = sub1(rev, '<p>%s</p>' % cap_new, '<p>%s</p>' % cap,
               'reverse page 1 caption')
    assert rev == sec, (P1, 'section changed beyond the exact replacements')
    return out, cap, cap_new


def edit_p2(sec):
    cap = preflight_p2(sec)
    out = sub1(sec, ROW1_OLD, ROW1_NEW, 'page 2 row title span')
    out = sub1(out, ARIA1_OLD, ARIA1_NEW, 'page 2 row aria-label')
    cap_new = cap + P2_APPEND
    assert cap_new == P2_CAPTION_NEW, (P2, 'new caption assembly')
    out = set_caption(out, P2, cap, cap_new)
    verify_p2(out)

    # Reversing the exact replacements restores the section byte for byte.
    rev = sub1(out, ROW1_NEW, ROW1_OLD, 'reverse page 2 row title')
    rev = sub1(rev, ARIA1_NEW, ARIA1_OLD, 'reverse page 2 row aria-label')
    rev = sub1(rev, '<p>%s</p>' % cap_new, '<p>%s</p>' % cap,
               'reverse page 2 caption')
    assert rev == sec, (P2, 'section changed beyond the exact replacements')
    return out, cap, cap_new


def measure_p1(text):
    sec = read_section(text, P1)
    return {
        'sections': len(section_ids(text)),
        'label_beta': sec.count(LABEL_BETA),
        'label_planned': sec.count(LABEL_PLANNED),
        'prr_rows': sec.count('<div class="prr"'),
        'row1_old': sec.count(ROW1_OLD),
        'row1_new': sec.count(ROW1_NEW),
        'aria1_old': sec.count(ARIA1_OLD),
        'aria1_new': sec.count(ARIA1_NEW),
        'row2_old': sec.count(ROW2_OLD),
        'row2_new': sec.count(ROW2_NEW),
        'aria2_old': sec.count(ARIA2_OLD),
        'aria2_new': sec.count(ARIA2_NEW),
        'mono1': sec.count(MONO1),
        'mono2_old': sec.count(MONO2_OLD),
        'caption_old': sec.count('<p>%s</p>' % P1_CAPTION_OLD),
        'caption_new': sec.count('<p>%s</p>' % P1_CAPTION_NEW),
        'phrase_old': sec.count(P1_PHRASE_OLD),
        'phrase_new': sec.count(P1_PHRASE_NEW),
        'pass243': sec.count(PASS243),
        'pin': text.count(PIN),
        'section_pin': sec.count(PIN),
        'toc_links': text.count('href="#%s"' % P1),
    }


def measure_p2(text):
    sec = read_section(text, P2)
    return {
        'sections': len(section_ids(text)),
        'label_beta': sec.count(LABEL_BETA),
        'label_planned': sec.count(LABEL_PLANNED),
        'prr_rows': sec.count('<div class="prr"'),
        'row1_old': sec.count(ROW1_OLD),
        'row1_new': sec.count(ROW1_NEW),
        'aria1_old': sec.count(ARIA1_OLD),
        'aria1_new': sec.count(ARIA1_NEW),
        'mono1': sec.count(MONO1),
        'caption_old': sec.count('<p>%s</p>' % P2_CAPTION_OLD),
        'caption_new': sec.count('<p>%s</p>' % P2_CAPTION_NEW),
        'rows_sentence': sec.count(P2_ROWS),
        'pass243': sec.count(PASS243),
        'pin': text.count(PIN),
        'section_pin': sec.count(PIN),
        'toc_links': text.count('href="#%s"' % P2),
    }


P1_BEFORE_COUNTS = {
    'sections': EXPECTED_P1_SECTIONS,
    'label_beta': 1,
    'label_planned': 0,
    'prr_rows': 2,
    'row1_old': 1,
    'row1_new': 0,
    'aria1_old': 1,
    'aria1_new': 0,
    'row2_old': 1,
    'row2_new': 0,
    'aria2_old': 1,
    'aria2_new': 0,
    'mono1': 1,
    'mono2_old': 1,
    'caption_old': 1,
    'caption_new': 0,
    'phrase_old': 1,
    'phrase_new': 0,
    'pass243': 1,
    'pin': 0,
    'section_pin': 0,
    'toc_links': 1,
}
P1_AFTER_COUNTS = dict(
    P1_BEFORE_COUNTS,
    row1_old=0,
    row1_new=1,
    aria1_old=0,
    aria1_new=1,
    row2_old=0,
    row2_new=1,
    aria2_old=0,
    aria2_new=1,
    mono1=2,
    mono2_old=0,
    caption_old=0,
    caption_new=1,
    phrase_old=0,
    phrase_new=1,
    pin=1,
    section_pin=1,
)
P2_BEFORE_COUNTS = {
    'sections': EXPECTED_P2_SECTIONS,
    'label_beta': 1,
    'label_planned': 0,
    'prr_rows': 1,
    'row1_old': 1,
    'row1_new': 0,
    'aria1_old': 1,
    'aria1_new': 0,
    'mono1': 1,
    'caption_old': 1,
    'caption_new': 0,
    'rows_sentence': 0,
    'pass243': 1,
    'pin': 0,
    'section_pin': 0,
    'toc_links': 1,
}
P2_AFTER_COUNTS = dict(
    P2_BEFORE_COUNTS,
    row1_old=0,
    row1_new=1,
    aria1_old=0,
    aria1_new=1,
    caption_old=0,
    caption_new=1,
    rows_sentence=1,
    pin=1,
    section_pin=1,
)


def report_p1(before_counts, after_counts, already, before_len, after_len,
              before_sha, after_sha):
    print('page 1 section edited (1): %s' % P1)
    print('page 1 sections: %d' % before_counts['sections'])
    print('page 1 h2 label (kept): Planned %d -> %d, Beta %d -> %d'
          % (before_counts['label_planned'], after_counts['label_planned'],
             before_counts['label_beta'], after_counts['label_beta']))
    print('page 1 popover rows: %d' % before_counts['prr_rows'])
    print('page 1 row 1 title span: old %d -> %d, new %d -> %d'
          % (before_counts['row1_old'], after_counts['row1_old'],
             before_counts['row1_new'], after_counts['row1_new']))
    print('page 1 row 1 aria-label: old %d -> %d, new %d -> %d'
          % (before_counts['aria1_old'], after_counts['aria1_old'],
             before_counts['aria1_new'], after_counts['aria1_new']))
    print('page 1 row 2 title span: old %d -> %d, new %d -> %d'
          % (before_counts['row2_old'], after_counts['row2_old'],
             before_counts['row2_new'], after_counts['row2_new']))
    print('page 1 row 2 aria-label: old %d -> %d, new %d -> %d'
          % (before_counts['aria2_old'], after_counts['aria2_old'],
             before_counts['aria2_new'], after_counts['aria2_new']))
    print('page 1 row 1 mono line (thread project): %d -> %d'
          % (before_counts['mono1'], after_counts['mono1']))
    print('page 1 row 2 old mono line: %d -> %d'
          % (before_counts['mono2_old'], after_counts['mono2_old']))
    print('page 1 caption phrase: old %d -> %d, new %d -> %d'
          % (before_counts['phrase_old'], after_counts['phrase_old'],
             before_counts['phrase_new'], after_counts['phrase_new']))
    print('page 1 whole caption: old %d -> %d, new %d -> %d'
          % (before_counts['caption_old'], after_counts['caption_old'],
             before_counts['caption_new'], after_counts['caption_new']))
    print('page 1 pass-243 sentence: %d -> %d'
          % (before_counts['pass243'], after_counts['pass243']))
    print('page 1 pin count: %d -> %d' % (before_counts['pin'], after_counts['pin']))
    print('page 1 pin in the section: %d -> %d'
          % (before_counts['section_pin'], after_counts['section_pin']))
    print('page 1 TOC links for the id: %d -> %d (unchanged)'
          % (before_counts['toc_links'], after_counts['toc_links']))
    print('page 1 bytes before: %d' % before_len)
    print('page 1 bytes after: %d%s' % (after_len, ' (unchanged)' if already else ''))
    print('page 1 bytes delta: %+d' % (after_len - before_len))
    print('page 1 growth cap: after < before + %d: %s (headroom %+d)'
          % (GROWTH_LIMIT, after_len < before_len + GROWTH_LIMIT,
             before_len + GROWTH_LIMIT - after_len))
    print('page 1 bytes outside %s: byte-identical%s'
          % (P1, ' (unchanged)' if already else ''))
    print('page 1 sha256 before: %s' % before_sha)
    print('page 1 sha256 after: %s%s' % (after_sha, ' (unchanged)' if already else ''))


def report_p2(before_counts, after_counts, already, before_len, after_len,
              before_sha, after_sha):
    print('page 2 section edited (1): %s' % P2)
    print('page 2 sections: %d' % before_counts['sections'])
    print('page 2 h2 label (kept): Planned %d -> %d, Beta %d -> %d'
          % (before_counts['label_planned'], after_counts['label_planned'],
             before_counts['label_beta'], after_counts['label_beta']))
    print('page 2 popover rows: %d' % before_counts['prr_rows'])
    print('page 2 row title span: old %d -> %d, new %d -> %d'
          % (before_counts['row1_old'], after_counts['row1_old'],
             before_counts['row1_new'], after_counts['row1_new']))
    print('page 2 row aria-label: old %d -> %d, new %d -> %d'
          % (before_counts['aria1_old'], after_counts['aria1_old'],
             before_counts['aria1_new'], after_counts['aria1_new']))
    print('page 2 mono line (thread project, unchanged): %d -> %d'
          % (before_counts['mono1'], after_counts['mono1']))
    print('page 2 whole caption: old %d -> %d, new %d -> %d'
          % (before_counts['caption_old'], after_counts['caption_old'],
             before_counts['caption_new'], after_counts['caption_new']))
    print('page 2 rows sentence: %d -> %d'
          % (before_counts['rows_sentence'], after_counts['rows_sentence']))
    print('page 2 pass-243 sentence: %d -> %d'
          % (before_counts['pass243'], after_counts['pass243']))
    print('page 2 pin count: %d -> %d' % (before_counts['pin'], after_counts['pin']))
    print('page 2 pin in the section: %d -> %d'
          % (before_counts['section_pin'], after_counts['section_pin']))
    print('page 2 TOC links for the id: %d -> %d (unchanged)'
          % (before_counts['toc_links'], after_counts['toc_links']))
    print('page 2 bytes before: %d' % before_len)
    print('page 2 bytes after: %d%s' % (after_len, ' (unchanged)' if already else ''))
    print('page 2 bytes delta: %+d' % (after_len - before_len))
    print('page 2 growth cap: after < before + %d: %s (headroom %+d)'
          % (GROWTH_LIMIT, after_len < before_len + GROWTH_LIMIT,
             before_len + GROWTH_LIMIT - after_len))
    print('page 2 bytes outside %s: byte-identical%s'
          % (P2, ' (unchanged)' if already else ''))
    print('page 2 sha256 before: %s' % before_sha)
    print('page 2 sha256 after: %s%s' % (after_sha, ' (unchanged)' if already else ''))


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
print('page 1 sections: %d (expected %d)' % (len(ids1_before), EXPECTED_P1_SECTIONS))
print('page 2 sections: %d (expected %d)' % (len(ids2_before), EXPECTED_P2_SECTIONS))
assert len(ids1_before) == EXPECTED_P1_SECTIONS, len(ids1_before)
assert len(set(ids1_before)) == EXPECTED_P1_SECTIONS, 'page 1 section ids are not unique'
assert len(ids2_before) == EXPECTED_P2_SECTIONS, len(ids2_before)
assert len(set(ids2_before)) == EXPECTED_P2_SECTIONS, 'page 2 section ids are not unique'
assert page1_before.count('<section id=') == EXPECTED_P1_SECTIONS
assert page1_before.count('</section>') == EXPECTED_P1_SECTIONS
assert page2_before.count('<section id=') == EXPECTED_P2_SECTIONS
assert page2_before.count('</section>') == EXPECTED_P2_SECTIONS
assert ids1_before.count(P1) == 1, P1
assert ids2_before.count(P2) == 1, P2
assert page1_len < PAGE1_LIMIT, (page1_len, PAGE1_LIMIT)
assert page2_len < PAGE2_LIMIT, (page2_len, PAGE2_LIMIT)
print('page 1 bytes: %d' % page1_len)
print('page 2 bytes: %d' % page2_len)

# The row title's .prr/.tt/.n rules are printed and checked; the CSS is not edited.
css1_before = report_css('page 1', page1_before)
css2_before = report_css('page 2', page2_before)

# The TOC links exist, carry no Planned marker, and stay put.
toc_check(page1_before, P1, 'page 1')
toc_check(page2_before, P2, 'page 2')

old1 = read_section(page1_before, P1)
old2 = read_section(page2_before, P2)

# ------------------------------------------------------------------------------------------------ applied state
P1_APPLIED = PIN in page1_before
P2_APPLIED = PIN in page2_before
if P1_APPLIED:
    assert page1_before.count(PIN) == 1, ('page 1 pin count', page1_before.count(PIN))
    assert old1.count(PIN) == 1, (P1, 'pin count in section')
    assert page1_before.count('<p>%s</p>' % P1_CAPTION_NEW) == 1, (
        'page 1 new caption count')
    assert page1_before.count('<p>%s</p>' % P1_CAPTION_OLD) == 0, (
        'page 1 old caption remains')
    verify_p1(old1)
    counts1_before = measure_p1(page1_before)
    assert counts1_before == P1_AFTER_COUNTS, counts1_before
else:
    assert page1_before.count(PIN) == 0, ('page 1 pin without applying',
                                          page1_before.count(PIN))
    assert page1_before.count('<p>%s</p>' % P1_CAPTION_NEW) == 0, (
        'page 1 new caption without applying')
    assert page1_before.count('<p>%s</p>' % P1_CAPTION_OLD) == 1, (
        'page 1 old caption count')
    for _needle in (ROW1_NEW, ARIA1_NEW, ROW2_NEW, ARIA2_NEW):
        assert page1_before.count(_needle) == 0, (
            'page 1 already carries a new row string', _needle[:80])
    preflight_p1(old1)

if P2_APPLIED:
    assert page2_before.count(PIN) == 1, ('page 2 pin count', page2_before.count(PIN))
    assert old2.count(PIN) == 1, (P2, 'pin count in section')
    assert page2_before.count('<p>%s</p>' % P2_CAPTION_NEW) == 1, (
        'page 2 new caption count')
    assert page2_before.count('<p>%s</p>' % P2_CAPTION_OLD) == 0, (
        'page 2 old caption remains')
    verify_p2(old2)
    counts2_before = measure_p2(page2_before)
    assert counts2_before == P2_AFTER_COUNTS, counts2_before
else:
    assert page2_before.count(PIN) == 0, ('page 2 pin without applying',
                                          page2_before.count(PIN))
    assert page2_before.count('<p>%s</p>' % P2_CAPTION_NEW) == 0, (
        'page 2 new caption without applying')
    assert page2_before.count('<p>%s</p>' % P2_CAPTION_OLD) == 1, (
        'page 2 old caption count')
    for _needle in (ROW1_NEW, ARIA1_NEW):
        assert page2_before.count(_needle) == 0, (
            'page 2 already carries a new row string', _needle[:80])
    preflight_p2(old2)

# ------------------------------------------------------------------------------------------------ already applied
if P1_APPLIED and P2_APPLIED:
    with open(READ1, 'rb') as f:
        assert f.read() == page1_bytes, 'page 1 changed on a re-run'
    with open(READ2, 'rb') as f:
        assert f.read() == page2_bytes, 'page 2 changed on a re-run'
    assert os.path.getsize(READ1) == page1_len, 'page 1 size changed on a re-run'
    assert os.path.getsize(READ2) == page2_len, 'page 2 size changed on a re-run'
    counts1 = measure_p1(page1_before)
    counts2 = measure_p2(page2_before)
    assert counts1 == P1_AFTER_COUNTS, counts1
    assert counts2 == P2_AFTER_COUNTS, counts2
    assert css_snapshot(page1_before) == css1_before, 'page 1 CSS changed'
    assert css_snapshot(page2_before) == css2_before, 'page 2 CSS changed'
    print('already applied')
    report_p1(counts1, counts1, True, page1_len, page1_len, page1_sha, page1_sha)
    report_p2(counts2, counts2, True, page2_len, page2_len, page2_sha, page2_sha)
    print('second run: page 1 and page 2 byte-identical (nothing written)')
    print('page 1 CSS .prr .tt/.n: unchanged, not edited')
    print('page 2 CSS .prr .tt/.n: unchanged, not edited')
    sys.exit(0)

# ------------------------------------------------------------------------------------------------ page 1 edit
if P1_APPLIED:
    page1_after = page1_before
    page1_after_bytes = page1_bytes
    page1_after_len = page1_len
    page1_after_sha = page1_sha
    counts1_after = measure_p1(page1_before)
    assert counts1_after == P1_AFTER_COUNTS, counts1_after
else:
    counts1_before = measure_p1(page1_before)
    assert counts1_before == P1_BEFORE_COUNTS, counts1_before
    new1, cap1_old, cap1_new = edit_p1(old1)

    page1_after = sub1(page1_before, old1, new1, 'page 1 ' + P1)
    assert page1_after != page1_before
    assert section_ids(page1_after) == ids1_before, 'page 1 section ids or order changed'
    assert page1_after.count('<section id=') == EXPECTED_P1_SECTIONS
    assert page1_after.count('</section>') == EXPECTED_P1_SECTIONS
    assert page1_after.count(PIN) == 1, page1_after.count(PIN)
    assert page1_after.count(PASS243) == 1, page1_after.count(PASS243)
    assert page1_after.count('<p>%s</p>' % P1_CAPTION_OLD) == 0, (
        'page 1 old caption remains')
    assert page1_after.count('<p>%s</p>' % P1_CAPTION_NEW) == 1, (
        'page 1 new caption count')
    assert page1_after.count(ROW1_OLD) == page1_before.count(ROW1_OLD) - 1, (
        'page 1 other row 1 title spans changed')
    assert page1_after.count(ROW1_NEW) == 1, 'page 1 row 1 new title span count'
    assert page1_after.count(ARIA1_OLD) == page1_before.count(ARIA1_OLD) - 1, (
        'page 1 other row 1 aria-labels changed')
    assert page1_after.count(ARIA1_NEW) == 1, 'page 1 row 1 new aria-label count'
    assert page1_after.count(ROW2_OLD) == 0, 'page 1 old row 2 title span remains'
    assert page1_after.count(ROW2_NEW) == 1, 'page 1 row 2 new title span count'
    assert page1_after.count(ARIA2_OLD) == 0, 'page 1 old row 2 aria-label remains'
    assert page1_after.count(ARIA2_NEW) == 1, 'page 1 row 2 new aria-label count'
    assert page1_after.count(MONO2_OLD) == 0, 'page 1 old row 2 mono line remains'
    assert page1_after.count(MONO1) == page1_before.count(MONO1) + 1, (
        'page 1 thread-project mono lines changed')
    assert page1_after.count(LABEL_PLANNED) == page1_before.count(LABEL_PLANNED), (
        'page 1 Planned labels changed')
    assert page1_after.count(LABEL_BETA) == page1_before.count(LABEL_BETA), (
        'page 1 Beta labels changed')

    # Nothing outside the one section moved: the outside chunks are equal, and
    # reversing the section replacement restores the input byte for byte.
    assert outside_chunks(page1_after, {P1: new1}) == outside_chunks(
        page1_before, {P1: old1}), 'page 1 bytes outside the target section changed'
    reverted = sub1(page1_after, new1, old1, 'reverse page 1 section')
    assert reverted == page1_before, 'page 1 changed outside the target section'
    assert page1_before.count('\n') == page1_after.count('\n'), (
        'page 1 newline count changed')
    assert page1_before.count('\r') == page1_after.count('\r'), (
        'page 1 carriage-return count changed')
    assert page1_before.endswith('\n') == page1_after.endswith('\n'), (
        'page 1 trailing newline changed')
    assert css_snapshot(page1_after) == css1_before, 'page 1 CSS changed'
    verify_p1(new1)

    page1_after_bytes = page1_after.encode('utf-8')
    page1_after_len = len(page1_after_bytes)
    page1_delta = page1_after_len - page1_len
    expected_delta = blen(new1) - blen(old1)
    assert page1_delta == expected_delta, (page1_delta, expected_delta)
    assert page1_delta == P1_NET, (page1_delta, P1_NET)
    assert 0 < page1_delta < GROWTH_LIMIT, (page1_delta, GROWTH_LIMIT)
    assert page1_after_len < PAGE1_LIMIT, (page1_after_len, PAGE1_LIMIT)
    counts1_after = measure_p1(page1_after)
    assert counts1_after == P1_AFTER_COUNTS, counts1_after
    page1_after_sha = sha256(page1_after_bytes)

# ------------------------------------------------------------------------------------------------ page 2 edit
if P2_APPLIED:
    page2_after = page2_before
    page2_after_bytes = page2_bytes
    page2_after_len = page2_len
    page2_after_sha = page2_sha
    counts2_after = measure_p2(page2_before)
    assert counts2_after == P2_AFTER_COUNTS, counts2_after
else:
    counts2_before = measure_p2(page2_before)
    assert counts2_before == P2_BEFORE_COUNTS, counts2_before
    new2, cap2_old, cap2_new = edit_p2(old2)

    page2_after = sub1(page2_before, old2, new2, 'page 2 ' + P2)
    assert page2_after != page2_before
    assert section_ids(page2_after) == ids2_before, 'page 2 section ids or order changed'
    assert page2_after.count('<section id=') == EXPECTED_P2_SECTIONS
    assert page2_after.count('</section>') == EXPECTED_P2_SECTIONS
    assert page2_after.count(PIN) == 1, page2_after.count(PIN)
    assert page2_after.count(PASS243) == 1, page2_after.count(PASS243)
    assert page2_after.count('<p>%s</p>' % P2_CAPTION_OLD) == 0, (
        'page 2 old caption remains')
    assert page2_after.count('<p>%s</p>' % P2_CAPTION_NEW) == 1, (
        'page 2 new caption count')
    assert page2_after.count(ROW1_OLD) == 0, 'page 2 old row title span remains'
    assert page2_after.count(ROW1_NEW) == 1, 'page 2 new row title span count'
    assert page2_after.count(ARIA1_OLD) == 0, 'page 2 old row aria-label remains'
    assert page2_after.count(ARIA1_NEW) == 1, 'page 2 new row aria-label count'
    assert page2_after.count(MONO1) == 1, 'page 2 mono line changed'
    assert page2_after.count(MONO2_OLD) == 0, 'page 2 gained an orbyn-planner mono line'
    assert page2_after.count(LABEL_PLANNED) == page2_before.count(LABEL_PLANNED), (
        'page 2 Planned labels changed')
    assert page2_after.count(LABEL_BETA) == page2_before.count(LABEL_BETA), (
        'page 2 Beta labels changed')

    # Nothing outside the one section moved: the outside chunks are equal, and
    # reversing the section replacement restores the input byte for byte.
    assert outside_chunks(page2_after, {P2: new2}) == outside_chunks(
        page2_before, {P2: old2}), 'page 2 bytes outside the target section changed'
    reverted = sub1(page2_after, new2, old2, 'reverse page 2 section')
    assert reverted == page2_before, 'page 2 changed outside the target section'
    assert page2_before.count('\n') == page2_after.count('\n'), (
        'page 2 newline count changed')
    assert page2_before.count('\r') == page2_after.count('\r'), (
        'page 2 carriage-return count changed')
    assert page2_before.endswith('\n') == page2_after.endswith('\n'), (
        'page 2 trailing newline changed')
    assert css_snapshot(page2_after) == css2_before, 'page 2 CSS changed'
    verify_p2(new2)

    page2_after_bytes = page2_after.encode('utf-8')
    page2_after_len = len(page2_after_bytes)
    page2_delta = page2_after_len - page2_len
    expected_delta = blen(new2) - blen(old2)
    assert page2_delta == expected_delta, (page2_delta, expected_delta)
    assert page2_delta == P2_NET, (page2_delta, P2_NET)
    assert 0 < page2_delta < GROWTH_LIMIT, (page2_delta, GROWTH_LIMIT)
    assert page2_after_len < PAGE2_LIMIT, (page2_after_len, PAGE2_LIMIT)
    counts2_after = measure_p2(page2_after)
    assert counts2_after == P2_AFTER_COUNTS, counts2_after
    page2_after_sha = sha256(page2_after_bytes)

# ------------------------------------------------------------------------------------------------ write
assert page1_after_len < page1_len + GROWTH_LIMIT, (
    page1_after_len, page1_len, GROWTH_LIMIT)
assert page2_after_len < page2_len + GROWTH_LIMIT, (
    page2_after_len, page2_len, GROWTH_LIMIT)
if DRY:
    print('dry run: nothing written')
else:
    if not P1_APPLIED:
        write_text(WRITE1, page1_after)
        print('page 1 updated: %s' % WRITE1)
    else:
        print('page 1 already applied: nothing written')
    if not P2_APPLIED:
        write_text(WRITE2, page2_after)
        print('page 2 updated: %s' % WRITE2)
    else:
        print('page 2 already applied: nothing written')

# The bytes on disk are the ones just computed, and nothing else moved.
if DRY:
    with open(READ1, 'rb') as f:
        assert f.read() == page1_bytes, 'page 1 changed on a dry run'
    with open(READ2, 'rb') as f:
        assert f.read() == page2_bytes, 'page 2 changed on a dry run'
else:
    with open(WRITE1, 'rb') as f:
        assert f.read() == page1_after_bytes, 'page 1 did not write back byte for byte'
    with open(WRITE2, 'rb') as f:
        assert f.read() == page2_after_bytes, 'page 2 did not write back byte for byte'
    assert sha256(open(WRITE1, 'rb').read()) == page1_after_sha
    assert sha256(open(WRITE2, 'rb').read()) == page2_after_sha
    assert os.path.getsize(WRITE1) == page1_after_len
    assert os.path.getsize(WRITE2) == page2_after_len

report_p1(counts1_before, counts1_after, P1_APPLIED, page1_len, page1_after_len,
          page1_sha, page1_after_sha)
report_p2(counts2_before, counts2_after, P2_APPLIED, page2_len, page2_after_len,
          page2_sha, page2_after_sha)
print('outside the two target sections: both files byte-identical')
print('page 1 CSS .prr .tt/.n: unchanged, not edited')
print('page 2 CSS .prr .tt/.n: unchanged, not edited')
print('page 1 sha256: %s' % page1_after_sha)
print('page 2 sha256: %s' % page2_after_sha)
