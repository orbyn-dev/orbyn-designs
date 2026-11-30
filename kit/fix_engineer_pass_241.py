#!/usr/bin/env python3
"""Engineer, pass 241: two sections leave Planned for Beta after their app changes.

Page 1 (artifacts/engineer-designs.html), inside one section:

  pb-h10-list-narrow  the h2 label Planned -> Beta. The caption's opening
                      "Planned for layout. The Browser page in a 560 px window."
                      becomes "Beta. The Browser page in a 560 px window."; the
                      caption's layout sentence ("The section list is a row of
                      tabs") is checked and left byte-identical. The caption gains,
                      at its end, "Built in pull request #2043 (app main
                      4f51f35d3): the list is one row per profile up to 560 px of
                      content, and the breadcrumb sits on one line. Pass 241 (app
                      origin/main 54d124091)." The page-1 TOC link for the id
                      carries no Planned marker: it is printed and left unchanged.

Page 2 (artifacts/engineer-designs-2.html), inside one section:

  new-thread-naming-branch  the h2 label Planned -> Beta. The caption's opening
                      "Planned. While a new thread is created," becomes
                      "Beta. While a new thread is created," and the caption gains,
                      at its end, "Built in pull request #2044 (app main
                      54d124091). Pass 241 (app origin/main 54d124091)." The page-2
                      TOC link for the id carries no Planned marker: it is printed
                      and left unchanged.

The pin "Pass 241 (app origin/main 54d124091)" is the trailing sentence of each new
caption: once on page 1 and once on page 2. A second run prints "already applied"
and writes nothing. Every change is an exact string replacement inside the two
sections: all bytes outside them, and every newline, are unchanged. Each page grows
by less than 700 bytes.

--out-page1 PATH / --out-page2 PATH read and write those copies instead of the
artifacts. --dry-run exercises every assertion and writes nothing at all. If an
exact string is missing, the caption is printed and the script exits 1 without
writing.

The brief names the untouched layout sentence as "Settings section list is a row of
tabs"; the caption's wording is "The section list is a row of tabs". The actual
sentence is checked and left unchanged.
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

PIN = 'Pass 241 (app origin/main 54d124091)'
P1 = 'pb-h10-list-narrow'
P2 = 'new-thread-naming-branch'
EXPECTED_P1_SECTIONS = 1733
EXPECTED_P2_SECTIONS = 18
GROWTH_LIMIT = 700
PAGE1_LIMIT = 16_777_216
PAGE2_LIMIT = 1_000_000

LABEL_PLANNED = '<span class="sbb-label">Planned</span>'
LABEL_BETA = '<span class="sbb-label">Beta</span>'

P1_PREFIX_OLD = 'Planned for layout. The Browser page in a 560 px window.'
P1_PREFIX_NEW = 'Beta. The Browser page in a 560 px window.'
P1_STAYS = 'The section list is a row of tabs'
P1_BUILT = ('Built in pull request #2043 (app main 4f51f35d3): the list is one row '
            'per profile up to 560 px of content, and the breadcrumb sits on one '
            'line.')
P1_APPEND = P1_BUILT + ' ' + PIN + '.'

P2_PREFIX_OLD = 'Planned. While a new thread is created,'
P2_PREFIX_NEW = 'Beta. While a new thread is created,'
P2_BUILT = 'Built in pull request #2044 (app main 54d124091).'
P2_APPEND = P2_BUILT + ' ' + PIN + '.'

# Sanity checks on the strings built above.
assert PIN == 'Pass 241 (app origin/main 54d124091)'
assert PIN.count('54d124091') == 1 and PIN.endswith(')')
assert not PIN.endswith('.')
assert P1_PREFIX_OLD.startswith('Planned for layout. ')
assert P1_PREFIX_OLD.endswith('The Browser page in a 560 px window.')
assert P1_PREFIX_NEW.startswith('Beta. ')
assert P1_PREFIX_NEW.endswith('The Browser page in a 560 px window.')
assert 'Planned' not in P1_PREFIX_NEW
assert len(P1_PREFIX_NEW) < len(P1_PREFIX_OLD)
assert P1_STAYS == 'The section list is a row of tabs'
assert P1_STAYS not in P1_PREFIX_OLD and P1_STAYS not in P1_PREFIX_NEW
assert P1_BUILT.startswith('Built in pull request #2043 (app main 4f51f35d3): ')
assert P1_BUILT.endswith('one line.')
assert P1_BUILT.count('2043') == 1 and P1_BUILT.count('4f51f35d3') == 1
assert P1_BUILT.count('560 px of content') == 1
assert P1_BUILT.count('breadcrumb sits on one line') == 1
assert PIN not in P1_BUILT
assert P1_APPEND == P1_BUILT + ' ' + PIN + '.'
assert P1_APPEND.endswith(PIN + '.')
assert not P1_APPEND.startswith(' ')

assert P2_PREFIX_OLD.startswith('Planned. ')
assert P2_PREFIX_OLD.endswith('While a new thread is created,')
assert P2_PREFIX_NEW.startswith('Beta. ')
assert P2_PREFIX_NEW.endswith('While a new thread is created,')
assert 'Planned' not in P2_PREFIX_NEW
assert len(P2_PREFIX_NEW) < len(P2_PREFIX_OLD)
assert P2_BUILT == 'Built in pull request #2044 (app main 54d124091).'
assert P2_BUILT.count('2044') == 1 and P2_BUILT.count('54d124091') == 1
assert PIN not in P2_BUILT
assert P2_APPEND == P2_BUILT + ' ' + PIN + '.'
assert P2_APPEND.endswith(PIN + '.')
assert not P2_APPEND.startswith(' ')

# The exact net growth of each section, from the three exact replacements.
P1_NET = (len(P1_PREFIX_NEW) - len(P1_PREFIX_OLD)
          + len(LABEL_BETA) - len(LABEL_PLANNED)
          + 1 + len(P1_APPEND))
P2_NET = (len(P2_PREFIX_NEW) - len(P2_PREFIX_OLD)
          + len(LABEL_BETA) - len(LABEL_PLANNED)
          + 1 + len(P2_APPEND))
assert 0 < P1_NET < GROWTH_LIMIT, P1_NET
assert 0 < P2_NET < GROWTH_LIMIT, P2_NET


def arg(name):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else None


OUT1 = arg('--out-page1')
OUT2 = arg('--out-page2')
DRY = '--dry-run' in sys.argv
READ1 = os.path.abspath(OUT1) if OUT1 else PAGE1
READ2 = os.path.abspath(OUT2) if OUT2 else PAGE2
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


def missing(page, sid, cap, what, wanted, found):
    print('%s: missing exact string in section %s: %s' % (page, sid, what))
    print('wanted: %s' % wanted)
    print('found: %d' % found)
    print('caption: %s' % cap)
    sys.exit(1)


def toc_check(text, sid, page):
    """The TOC link for the id must exist, carry no Planned marker, and stay put."""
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
    assert 'Planned' not in link.replace(sid, ''), (page, sid, 'TOC marker elsewhere')
    assert text.count('href="#%s"' % sid) == 1, (page, sid, 'href count')
    assert text.count('id="%s"' % sid) == 1, (page, sid, 'id count')
    return link


def verify_p1(sec):
    assert sec.startswith('<section id="%s">' % P1), P1
    assert sec.endswith('</section>'), P1
    assert h2_label(sec, P1) == 'Beta', P1
    assert sec.count(LABEL_PLANNED) == 0, (P1, 'Planned label remains')
    assert sec.count(LABEL_BETA) == 1, (P1, 'Beta label', sec.count(LABEL_BETA))

    _, _, cap = caption_of(sec, P1)
    assert cap.startswith(P1_PREFIX_NEW), (P1, 'caption opening')
    assert cap.count(P1_PREFIX_OLD) == 0, (P1, 'old caption opening remains')
    assert cap.count(P1_STAYS) == 1, (P1, 'layout sentence', cap.count(P1_STAYS))
    assert cap.count(P1_BUILT) == 1, (P1, 'built sentence', cap.count(P1_BUILT))
    assert cap.count(PIN) == 1, (P1, 'pin', cap.count(PIN))
    assert cap.endswith(P1_BUILT + ' ' + PIN + '.'), (P1, 'caption does not end with built + pin')
    assert cap.count('so the layout is Planned') == 1, (P1, 'untouched layout sentence changed')
    assert sec.count('Planned') == 1, (P1, 'remaining Planned word', sec.count('Planned'))
    assert imbalance(sec) == (0, 0), (P1, 'section is unbalanced', imbalance(sec))


def verify_p2(sec):
    assert sec.startswith('<section id="%s">' % P2), P2
    assert sec.endswith('</section>'), P2
    assert h2_label(sec, P2) == 'Beta', P2
    assert sec.count(LABEL_PLANNED) == 0, (P2, 'Planned label remains')
    assert sec.count(LABEL_BETA) == 1, (P2, 'Beta label', sec.count(LABEL_BETA))

    _, _, cap = caption_of(sec, P2)
    assert cap.startswith(P2_PREFIX_NEW), (P2, 'caption opening')
    assert cap.count(P2_PREFIX_OLD) == 0, (P2, 'old caption opening remains')
    assert cap.count(P2_BUILT) == 1, (P2, 'built sentence', cap.count(P2_BUILT))
    assert cap.count(PIN) == 1, (P2, 'pin', cap.count(PIN))
    assert cap.endswith(P2_BUILT + ' ' + PIN + '.'), (P2, 'caption does not end with built + pin')
    assert sec.count('Planned') == 0, (P2, 'Planned remains', sec.count('Planned'))
    assert imbalance(sec) == (0, 0), (P2, 'section is unbalanced', imbalance(sec))


def preflight_p1(sec):
    """Print the caption and stop before any write if an exact string is missing."""
    assert sec.startswith('<section id="%s">' % P1), P1
    assert sec.endswith('</section>'), P1
    _, _, cap = caption_of(sec, P1)

    n = sec.count(LABEL_PLANNED)
    if n != 1 or h2_label(sec, P1) != 'Planned':
        missing('page 1', P1, cap, 'Planned h2 label', LABEL_PLANNED, n)
    n = cap.count(P1_PREFIX_OLD)
    if n != 1:
        missing('page 1', P1, cap, 'caption opening', P1_PREFIX_OLD, n)
    n = cap.count(P1_STAYS)
    if n != 1:
        missing('page 1', P1, cap, 'unchanged layout sentence', P1_STAYS, n)
    if PIN in sec or P1_BUILT in sec:
        print('page 1: section %s already carries the pin or built sentence' % P1)
        print('caption: %s' % cap)
        sys.exit(1)
    return cap


def preflight_p2(sec):
    """Print the caption and stop before any write if an exact string is missing."""
    assert sec.startswith('<section id="%s">' % P2), P2
    assert sec.endswith('</section>'), P2
    _, _, cap = caption_of(sec, P2)

    n = sec.count(LABEL_PLANNED)
    if n != 1 or h2_label(sec, P2) != 'Planned':
        missing('page 2', P2, cap, 'Planned h2 label', LABEL_PLANNED, n)
    n = cap.count(P2_PREFIX_OLD)
    if n != 1:
        missing('page 2', P2, cap, 'caption opening', P2_PREFIX_OLD, n)
    if PIN in sec or P2_BUILT in sec:
        print('page 2: section %s already carries the pin or built sentence' % P2)
        print('caption: %s' % cap)
        sys.exit(1)
    return cap


def edit_p1(sec):
    cap = preflight_p1(sec)
    out = sub1(sec, LABEL_PLANNED, LABEL_BETA, 'page 1 label')
    _, _, cap_now = caption_of(out, P1)
    assert cap_now == cap
    assert cap_now.count(P1_STAYS) == 1
    cap_new = sub1(cap_now, P1_PREFIX_OLD, P1_PREFIX_NEW, 'page 1 caption opening')
    assert cap_new.count(P1_STAYS) == 1, 'the layout sentence would change'
    cap_new = cap_new + ' ' + P1_BUILT + ' ' + PIN + '.'
    out = set_caption(out, P1, cap_now, cap_new)
    verify_p1(out)
    return out, cap, cap_new


def edit_p2(sec):
    cap = preflight_p2(sec)
    out = sub1(sec, LABEL_PLANNED, LABEL_BETA, 'page 2 label')
    _, _, cap_now = caption_of(out, P2)
    assert cap_now == cap
    cap_new = sub1(cap_now, P2_PREFIX_OLD, P2_PREFIX_NEW, 'page 2 caption opening')
    cap_new = cap_new + ' ' + P2_BUILT + ' ' + PIN + '.'
    out = set_caption(out, P2, cap_now, cap_new)
    verify_p2(out)
    return out, cap, cap_new


def measure_p1(text):
    sec = read_section(text, P1)
    cap = caption_of(sec, P1)[2]
    return {
        'sections': len(section_ids(text)),
        'label_beta': sec.count(LABEL_BETA),
        'label_planned': sec.count(LABEL_PLANNED),
        'prefix_old': cap.count(P1_PREFIX_OLD),
        'prefix_new': cap.count(P1_PREFIX_NEW),
        'layout_stays': cap.count(P1_STAYS),
        'built': sec.count(P1_BUILT),
        'pin': text.count(PIN),
        'section_pin': sec.count(PIN),
        'planned_left': sec.count('Planned'),
        'toc_links': text.count('href="#%s"' % P1),
    }


def measure_p2(text):
    sec = read_section(text, P2)
    cap = caption_of(sec, P2)[2]
    return {
        'sections': len(section_ids(text)),
        'label_beta': sec.count(LABEL_BETA),
        'label_planned': sec.count(LABEL_PLANNED),
        'prefix_old': cap.count(P2_PREFIX_OLD),
        'prefix_new': cap.count(P2_PREFIX_NEW),
        'built': sec.count(P2_BUILT),
        'pin': text.count(PIN),
        'section_pin': sec.count(PIN),
        'planned_left': sec.count('Planned'),
        'toc_links': text.count('href="#%s"' % P2),
    }


P1_BEFORE_COUNTS = {
    'sections': EXPECTED_P1_SECTIONS,
    'label_beta': 0,
    'label_planned': 1,
    'prefix_old': 1,
    'prefix_new': 0,
    'layout_stays': 1,
    'built': 0,
    'pin': 0,
    'section_pin': 0,
    'planned_left': 3,
    'toc_links': 1,
}
P1_AFTER_COUNTS = dict(
    P1_BEFORE_COUNTS,
    label_beta=1,
    label_planned=0,
    prefix_old=0,
    prefix_new=1,
    built=1,
    pin=1,
    section_pin=1,
    planned_left=1,
)
P2_BEFORE_COUNTS = {
    'sections': EXPECTED_P2_SECTIONS,
    'label_beta': 0,
    'label_planned': 1,
    'prefix_old': 1,
    'prefix_new': 0,
    'built': 0,
    'pin': 0,
    'section_pin': 0,
    'planned_left': 2,
    'toc_links': 1,
}
P2_AFTER_COUNTS = dict(
    P2_BEFORE_COUNTS,
    label_beta=1,
    label_planned=0,
    prefix_old=0,
    prefix_new=1,
    built=1,
    pin=1,
    section_pin=1,
    planned_left=0,
)


def report_p1(before_counts, after_counts, already, before_len, after_len,
              before_sha, after_sha):
    print('page 1 section edited (1): %s' % P1)
    print('page 1 h2 label: Planned %d -> %d, Beta %d -> %d'
          % (before_counts['label_planned'], after_counts['label_planned'],
             before_counts['label_beta'], after_counts['label_beta']))
    print('page 1 caption old opening: %d -> %d'
          % (before_counts['prefix_old'], after_counts['prefix_old']))
    print('page 1 caption new opening: %d -> %d'
          % (before_counts['prefix_new'], after_counts['prefix_new']))
    print('page 1 layout sentence "The section list is a row of tabs": %d -> %d'
          % (before_counts['layout_stays'], after_counts['layout_stays']))
    print('page 1 built sentence: %d -> %d'
          % (before_counts['built'], after_counts['built']))
    print('page 1 pin count: %d -> %d' % (before_counts['pin'], after_counts['pin']))
    print('page 1 pin in the section: %d -> %d'
          % (before_counts['section_pin'], after_counts['section_pin']))
    print('page 1 Planned words inside the section: %d -> %d'
          % (before_counts['planned_left'], after_counts['planned_left']))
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
    print('page 2 h2 label: Planned %d -> %d, Beta %d -> %d'
          % (before_counts['label_planned'], after_counts['label_planned'],
             before_counts['label_beta'], after_counts['label_beta']))
    print('page 2 caption old opening: %d -> %d'
          % (before_counts['prefix_old'], after_counts['prefix_old']))
    print('page 2 caption new opening: %d -> %d'
          % (before_counts['prefix_new'], after_counts['prefix_new']))
    print('page 2 built sentence: %d -> %d'
          % (before_counts['built'], after_counts['built']))
    print('page 2 pin count: %d -> %d' % (before_counts['pin'], after_counts['pin']))
    print('page 2 pin in the section: %d -> %d'
          % (before_counts['section_pin'], after_counts['section_pin']))
    print('page 2 Planned words inside the section: %d -> %d'
          % (before_counts['planned_left'], after_counts['planned_left']))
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

# The TOC links exist and carry no Planned marker; print exactly what was found.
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
    assert page1_before.count(P1_BUILT) == 1, ('page 1 built count',
                                               page1_before.count(P1_BUILT))
    verify_p1(old1)
    assert page1_before.count(P1_PREFIX_OLD) == 0, 'page 1 old caption opening remains'
    assert page1_before.count(P1_PREFIX_NEW) == 1, 'page 1 new caption opening'
else:
    assert page1_before.count(PIN) == 0, ('page 1 pin without applying',
                                          page1_before.count(PIN))
    assert page1_before.count(P1_BUILT) == 0, ('page 1 built without applying',
                                               page1_before.count(P1_BUILT))
    assert old1.count(PIN) == 0, (P1, 'pin without applying in section')
    assert old1.count(P1_BUILT) == 0, (P1, 'built without applying in section')
    preflight_p1(old1)

if P2_APPLIED:
    assert page2_before.count(PIN) == 1, ('page 2 pin count', page2_before.count(PIN))
    assert old2.count(PIN) == 1, (P2, 'pin count in section')
    assert page2_before.count(P2_BUILT) == 1, ('page 2 built count',
                                               page2_before.count(P2_BUILT))
    verify_p2(old2)
    assert page2_before.count(P2_PREFIX_OLD) == 0, 'page 2 old caption opening remains'
    assert page2_before.count(P2_PREFIX_NEW) == 1, 'page 2 new caption opening'
else:
    assert page2_before.count(PIN) == 0, ('page 2 pin without applying',
                                          page2_before.count(PIN))
    assert page2_before.count(P2_BUILT) == 0, ('page 2 built without applying',
                                               page2_before.count(P2_BUILT))
    assert old2.count(PIN) == 0, (P2, 'pin without applying in section')
    assert old2.count(P2_BUILT) == 0, (P2, 'built without applying in section')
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
    print('already applied')
    report_p1(counts1, counts1, True, page1_len, page1_len, page1_sha, page1_sha)
    report_p2(counts2, counts2, True, page2_len, page2_len, page2_sha, page2_sha)
    print('second run: page 1 and page 2 byte-identical (nothing written)')
    sys.exit(0)

# ------------------------------------------------------------------------------------------------ page 1 edit
if P1_APPLIED:
    page1_after = page1_before
    page1_after_bytes = page1_bytes
    page1_after_len = page1_len
    page1_after_sha = page1_sha
    counts1_before = counts1_after = measure_p1(page1_before)
    assert counts1_after == P1_AFTER_COUNTS, counts1_after
else:
    counts1_before = measure_p1(page1_before)
    assert counts1_before == P1_BEFORE_COUNTS, counts1_before
    new1, cap1_old, cap1_new = edit_p1(old1)

    # Reversing the caption and the label restores the section byte for byte.
    rev = sub1(new1, '<p>%s</p>' % cap1_new, '<p>%s</p>' % cap1_old,
               'reverse page 1 caption')
    rev = sub1(rev, LABEL_BETA, LABEL_PLANNED, 'reverse page 1 label')
    assert rev == old1, (P1, 'section changed beyond the exact replacements')

    page1_after = sub1(page1_before, old1, new1, 'page 1 ' + P1)
    assert page1_after != page1_before
    assert section_ids(page1_after) == ids1_before, 'page 1 section ids or order changed'
    assert page1_after.count('<section id=') == EXPECTED_P1_SECTIONS
    assert page1_after.count('</section>') == EXPECTED_P1_SECTIONS
    assert page1_after.count(PIN) == 1, page1_after.count(PIN)
    assert page1_after.count(P1_BUILT) == 1, page1_after.count(P1_BUILT)
    assert page1_after.count(P1_PREFIX_OLD) == page1_before.count(P1_PREFIX_OLD) - 1
    assert page1_after.count(P1_PREFIX_NEW) == 1
    assert page1_after.count(P1_STAYS) == page1_before.count(P1_STAYS), (
        'the layout sentence changed outside the caption')
    assert page1_after.count(LABEL_PLANNED) == page1_before.count(LABEL_PLANNED) - 1, (
        'Planned labels outside the target section changed')
    assert page1_after.count(LABEL_BETA) == page1_before.count(LABEL_BETA) + 1, (
        'Beta labels outside the target section changed')
    assert page1_after.count('Planned') == page1_before.count('Planned') - 2, (
        'Planned words outside the target section changed')

    # Nothing outside the one section moved: the two outside chunks are equal, and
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
    verify_p1(new1)

    page1_after_bytes = page1_after.encode('utf-8')
    page1_after_len = len(page1_after_bytes)
    page1_delta = page1_after_len - page1_len
    expected_delta = len(new1.encode('utf-8')) - len(old1.encode('utf-8'))
    assert page1_delta == expected_delta, (page1_delta, expected_delta)
    assert page1_delta == P1_NET, (page1_delta, P1_NET)
    assert page1_delta < GROWTH_LIMIT, (page1_delta, GROWTH_LIMIT)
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
    counts2_before = counts2_after = measure_p2(page2_before)
    assert counts2_after == P2_AFTER_COUNTS, counts2_after
else:
    counts2_before = measure_p2(page2_before)
    assert counts2_before == P2_BEFORE_COUNTS, counts2_before
    new2, cap2_old, cap2_new = edit_p2(old2)

    # Reversing the caption and the label restores the section byte for byte.
    rev = sub1(new2, '<p>%s</p>' % cap2_new, '<p>%s</p>' % cap2_old,
               'reverse page 2 caption')
    rev = sub1(rev, LABEL_BETA, LABEL_PLANNED, 'reverse page 2 label')
    assert rev == old2, (P2, 'section changed beyond the exact replacements')

    page2_after = sub1(page2_before, old2, new2, 'page 2 ' + P2)
    assert page2_after != page2_before
    assert section_ids(page2_after) == ids2_before, 'page 2 section ids or order changed'
    assert page2_after.count('<section id=') == EXPECTED_P2_SECTIONS
    assert page2_after.count('</section>') == EXPECTED_P2_SECTIONS
    assert page2_after.count(PIN) == 1, page2_after.count(PIN)
    assert page2_after.count(P2_BUILT) == 1, page2_after.count(P2_BUILT)
    assert page2_after.count(P2_PREFIX_OLD) == page2_before.count(P2_PREFIX_OLD) - 1
    assert page2_after.count(P2_PREFIX_NEW) == 1
    assert page2_after.count(LABEL_PLANNED) == page2_before.count(LABEL_PLANNED) - 1, (
        'Planned labels outside the target section changed')
    assert page2_after.count(LABEL_BETA) == page2_before.count(LABEL_BETA) + 1, (
        'Beta labels outside the target section changed')
    assert page2_after.count('Planned') == page2_before.count('Planned') - 2, (
        'Planned words outside the target section changed')

    # Nothing outside the one section moved: the two outside chunks are equal, and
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
    verify_p2(new2)

    page2_after_bytes = page2_after.encode('utf-8')
    page2_after_len = len(page2_after_bytes)
    page2_delta = page2_after_len - page2_len
    expected_delta = len(new2.encode('utf-8')) - len(old2.encode('utf-8'))
    assert page2_delta == expected_delta, (page2_delta, expected_delta)
    assert page2_delta == P2_NET, (page2_delta, P2_NET)
    assert page2_delta < GROWTH_LIMIT, (page2_delta, GROWTH_LIMIT)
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
print('page 1 sha256: %s' % page1_after_sha)
print('page 2 sha256: %s' % page2_after_sha)
