#!/usr/bin/env python3
"""Engineer, pass 245: three host-picker frames leave Planned for Beta after PR #2056.

Page 1 (artifacts/engineer-designs.html), inside three sections:

  host-picker-off     the h2 label Planned -> Beta. The caption's opening
                      "Planned until pull request #2056 merges. Each host" becomes
                      "Beta. Each host". The caption's ending
                      "Pass 244 (app origin/main 75707ed0c)." becomes
                      "Built in pull request #2056 (app main fd4f428e7). Pass 245
                      (app origin/main fd4f428e7)."

  host-picker-menu    the h2 label Planned -> Beta. The caption's opening
                      "Planned until pull request #2056 merges. The ⋯" becomes
                      "Beta. The ⋯". Its ending is replaced the same way.

  host-picker-narrow  the h2 label Planned -> Beta. The caption has no "Planned"
                      word; only its ending is replaced the same way.

Page 2 (artifacts/engineer-designs-2.html) is frozen and is never written: its
host-picker-sign-out section stays Planned, its caption keeps the pass-244 pin, and
its sha256 is unchanged.

Before the edits, the "Planned" word counts inside the three sections are exactly 2,
2 and 1 (the label only for the narrow frame); after them the count is zero in each.
The page-1 TOC links for the three ids carry no Planned marker: each is printed and
left unchanged.

The pin "Pass 245 (app origin/main fd4f428e7)" is the trailing sentence of each new
caption, once in each of the three sections. Every change is an exact replacement
inside those sections: all bytes outside them, every newline included, are unchanged,
and page 1 grows by less than 400 bytes. A second run prints "already applied" and
writes nothing.

--out-page1 PATH / --out-page2 PATH read and write those copies instead of the
artifacts. Page 2 is read only: a --out-page2 copy is verified byte-identical and left
alone. --dry-run exercises every assertion and writes nothing at all. If an exact
string is missing, the caption is printed and the script exits 1 without writing.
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

PIN = 'Pass 245 (app origin/main fd4f428e7)'
END_OLD = 'Pass 244 (app origin/main 75707ed0c).'
BUILT = 'Built in pull request #2056 (app main fd4f428e7).'
END_NEW = BUILT + ' ' + PIN + '.'

P1_OFF = 'host-picker-off'
P1_MENU = 'host-picker-menu'
P1_NARROW = 'host-picker-narrow'
P1_SIDS = (P1_OFF, P1_MENU, P1_NARROW)
P1_ACCOUNTS = 'host-picker-accounts'
P2_SIGNOUT = 'host-picker-sign-out'

# Real section counts in the two artifacts, asserted before anything is edited.
EXPECTED_P1_SECTIONS = 1733
EXPECTED_P2_SECTIONS = 20
GROWTH_LIMIT = 400
PAGE1_LIMIT = 16_777_216
PAGE2_LIMIT = 1_000_000

LABEL_PLANNED = '<span class="sbb-label">Planned</span>'
LABEL_BETA = '<span class="sbb-label">Beta</span>'

P1_OFF_PREFIX_OLD = 'Planned until pull request #2056 merges. Each host'
P1_OFF_PREFIX_NEW = 'Beta. Each host'
P1_MENU_PREFIX_OLD = 'Planned until pull request #2056 merges. The ⋯'
P1_MENU_PREFIX_NEW = 'Beta. The ⋯'

# sid -> (old caption opening, new caption opening, Planned count before)
# The narrow caption has no "Planned" word in its opening, so both are None.
SPECS = {
    P1_OFF: (P1_OFF_PREFIX_OLD, P1_OFF_PREFIX_NEW, 2),
    P1_MENU: (P1_MENU_PREFIX_OLD, P1_MENU_PREFIX_NEW, 2),
    P1_NARROW: (None, None, 1),
}

# Sanity checks on the strings built above.
assert PIN == 'Pass 245 (app origin/main fd4f428e7)'
assert PIN.count('fd4f428e7') == 1 and PIN.endswith(')')
assert not PIN.endswith('.')
assert END_OLD == 'Pass 244 (app origin/main 75707ed0c).'
assert END_OLD.count('75707ed0c') == 1 and END_OLD.endswith('.')
assert BUILT == 'Built in pull request #2056 (app main fd4f428e7).'
assert BUILT.count('2056') == 1 and BUILT.count('fd4f428e7') == 1
assert BUILT.endswith('.') and PIN not in BUILT
assert END_OLD not in BUILT and END_OLD not in END_NEW
assert END_NEW == BUILT + ' ' + PIN + '.'
assert END_NEW.endswith(PIN + '.')
assert not END_NEW.startswith(' ')

assert P1_OFF_PREFIX_OLD.startswith('Planned until pull request #2056 merges. ')
assert P1_OFF_PREFIX_OLD.endswith('Each host')
assert P1_OFF_PREFIX_NEW == 'Beta. Each host'
assert 'Planned' not in P1_OFF_PREFIX_NEW
assert len(P1_OFF_PREFIX_NEW) < len(P1_OFF_PREFIX_OLD)
assert P1_MENU_PREFIX_OLD.startswith('Planned until pull request #2056 merges. ')
assert P1_MENU_PREFIX_OLD.endswith('The ⋯')
assert P1_MENU_PREFIX_NEW == 'Beta. The ⋯'
assert 'Planned' not in P1_MENU_PREFIX_NEW
assert len(P1_MENU_PREFIX_NEW) < len(P1_MENU_PREFIX_OLD)
assert SPECS[P1_NARROW][0] is None and SPECS[P1_NARROW][1] is None
assert SPECS[P1_OFF][2] == 2 and SPECS[P1_MENU][2] == 2
assert SPECS[P1_NARROW][2] == 1

# The exact net growth of each section, from the label, opening and ending.
NET = {}
for _sid in P1_SIDS:
    _old, _new, _ = SPECS[_sid]
    _delta = len(LABEL_BETA) - len(LABEL_PLANNED)
    if _old is not None:
        _delta += len(_new) - len(_old)
    _delta += len(END_NEW) - len(END_OLD)
    NET[_sid] = _delta
P1_NET = sum(NET.values())
assert NET[P1_OFF] == 12, NET[P1_OFF]
assert NET[P1_MENU] == 12, NET[P1_MENU]
assert NET[P1_NARROW] == 47, NET[P1_NARROW]
assert P1_NET == 71, P1_NET
assert 0 < P1_NET < GROWTH_LIMIT, P1_NET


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
# Page 2 is read only and is never written.
assert WRITE1 is None or os.path.realpath(WRITE1) == os.path.realpath(READ1)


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
    assert text.count('href="#%s"' % sid) == 1, (page, sid, 'href count')
    assert text.count('id="%s"' % sid) == 1, (page, sid, 'id count')
    return link


def measure_section(sec, sid):
    old_prefix, new_prefix, _ = SPECS[sid]
    cap = caption_of(sec, sid)[2]
    return {
        'planned': sec.count('Planned'),
        'label_planned': sec.count(LABEL_PLANNED),
        'label_beta': sec.count(LABEL_BETA),
        'prefix_old': cap.count(old_prefix) if old_prefix else 0,
        'prefix_new': cap.count(new_prefix) if new_prefix else 0,
        'end_old': sec.count(END_OLD),
        'end_new': sec.count(END_NEW),
        'pin': sec.count(PIN),
        'built': sec.count(BUILT),
    }


def before_counts(sid):
    old_prefix, _, planned = SPECS[sid]
    return {
        'planned': planned,
        'label_planned': 1,
        'label_beta': 0,
        'prefix_old': 1 if old_prefix else 0,
        'prefix_new': 0,
        'end_old': 1,
        'end_new': 0,
        'pin': 0,
        'built': 0,
    }


def after_counts(sid):
    old_prefix, _, _ = SPECS[sid]
    return {
        'planned': 0,
        'label_planned': 0,
        'label_beta': 1,
        'prefix_old': 0,
        'prefix_new': 1 if old_prefix else 0,
        'end_old': 0,
        'end_new': 1,
        'pin': 1,
        'built': 1,
    }


def preflight_section(sec, sid):
    """Print the caption and stop before any write if an exact string is missing."""
    old_prefix, new_prefix, planned_before = SPECS[sid]
    assert sec.startswith('<section id="%s">' % sid), sid
    assert sec.endswith('</section>'), sid
    _, _, cap = caption_of(sec, sid)

    n = sec.count(LABEL_PLANNED)
    if n != 1 or h2_label(sec, sid) != 'Planned':
        missing('page 1', sid, cap, 'Planned h2 label', LABEL_PLANNED, n)
    n = sec.count(LABEL_BETA)
    if n != 0:
        missing('page 1', sid, cap, 'Beta h2 label before the edit', 0, n)

    if old_prefix is not None:
        n = cap.count(old_prefix)
        if n != 1:
            missing('page 1', sid, cap, 'caption opening', old_prefix, n)
        n = cap.count(new_prefix)
        if n != 0:
            missing('page 1', sid, cap, 'new caption opening before the edit',
                    new_prefix, n)

    n = cap.count(END_OLD)
    if n != 1 or not cap.endswith(END_OLD):
        missing('page 1', sid, cap, 'caption ending', END_OLD, n)
    n = sec.count(END_NEW)
    if n != 0 or sec.count(PIN) != 0 or sec.count(BUILT) != 0:
        missing('page 1', sid, cap, 'new ending before the edit',
                'no pin or built sentence', n)

    n = sec.count('Planned')
    if n != planned_before:
        missing('page 1', sid, cap, 'Planned word count', planned_before, n)
    assert imbalance(sec) == (0, 0), (sid, 'section is unbalanced', imbalance(sec))
    return cap


def verify_section(sec, sid):
    old_prefix, new_prefix, _ = SPECS[sid]
    assert sec.startswith('<section id="%s">' % sid), sid
    assert sec.endswith('</section>'), sid
    assert h2_label(sec, sid) == 'Beta', sid
    assert sec.count(LABEL_PLANNED) == 0, (sid, 'Planned label remains')
    assert sec.count(LABEL_BETA) == 1, (sid, 'Beta label', sec.count(LABEL_BETA))

    _, _, cap = caption_of(sec, sid)
    if new_prefix is not None:
        assert cap.startswith(new_prefix), (sid, 'caption opening')
        assert cap.count(old_prefix) == 0, (sid, 'old caption opening remains')
    assert cap.count(END_OLD) == 0, (sid, 'old caption ending remains')
    assert cap.count(BUILT) == 1, (sid, 'built sentence', cap.count(BUILT))
    assert cap.count(PIN) == 1, (sid, 'pin', cap.count(PIN))
    assert cap.count(END_NEW) == 1, (sid, 'new caption ending', cap.count(END_NEW))
    assert cap.endswith(END_NEW), (sid, 'caption does not end with built + pin')
    assert sec.count('Planned') == 0, (sid, 'Planned remains', sec.count('Planned'))
    assert imbalance(sec) == (0, 0), (sid, 'section is unbalanced', imbalance(sec))


def edit_section(sec, sid):
    old_prefix, new_prefix, _ = SPECS[sid]
    cap = preflight_section(sec, sid)

    out = sub1(sec, LABEL_PLANNED, LABEL_BETA, 'page 1 label ' + sid)
    _, _, cap_now = caption_of(out, sid)
    assert cap_now == cap

    cap_new = cap_now
    if old_prefix is not None:
        cap_new = sub1(cap_new, old_prefix, new_prefix,
                       'page 1 caption opening ' + sid)
    assert cap_new.count(END_OLD) == 1, (sid, 'old caption ending count')
    assert cap_new.endswith(END_OLD), (sid, 'old caption ending is not at the end')
    cap_new = sub1(cap_new, END_OLD, END_NEW, 'page 1 caption ending ' + sid)
    assert cap_new.endswith(END_NEW), (sid, 'new caption ending is not at the end')

    out = set_caption(out, sid, cap_now, cap_new)
    verify_section(out, sid)

    # Reversing the caption and the label restores the section byte for byte.
    rev = sub1(out, '<p>%s</p>' % cap_new, '<p>%s</p>' % cap, 'reverse caption ' + sid)
    rev = sub1(rev, LABEL_BETA, LABEL_PLANNED, 'reverse label ' + sid)
    assert rev == sec, (sid, 'section changed beyond the exact replacements')
    return out, cap, cap_new


def verify_page2(text):
    """Page 2 is frozen: the sign-out frame is still Planned and untouched."""
    assert text.startswith('<!doctype html>'), 'not page 2'
    assert text.count(PIN) == 0, ('page 2 pin count', text.count(PIN))
    assert text.count(END_NEW) == 0, ('page 2 built/pin count', text.count(END_NEW))
    assert text.count(BUILT) == 0, ('page 2 built count', text.count(BUILT))
    assert text.count(END_OLD) == 1, ('page 2 pass-244 pin count',
                                      text.count(END_OLD))
    sec = read_section(text, P2_SIGNOUT)
    assert h2_label(sec, P2_SIGNOUT) == 'Planned', 'sign-out h2 label is not Planned'
    assert sec.count(LABEL_PLANNED) == 1, ('sign-out Planned label',
                                           sec.count(LABEL_PLANNED))
    assert sec.count(LABEL_BETA) == 0, 'sign-out gained a Beta label'
    assert sec.count(PIN) == 0 and sec.count(END_NEW) == 0
    _, _, cap = caption_of(sec, P2_SIGNOUT)
    assert cap.startswith('Planned. '), 'sign-out caption opening changed'
    assert cap.count(END_OLD) == 1 and cap.endswith(END_OLD), (
        'sign-out caption ending changed')
    assert sec.count('Planned') == 7, ('sign-out Planned count', sec.count('Planned'))
    assert imbalance(sec) == (0, 0), ('sign-out unbalanced', imbalance(sec))
    return sec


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
assert ids1_before.count(P1_ACCOUNTS) == 1, P1_ACCOUNTS
assert ids2_before.count(P2_SIGNOUT) == 1, P2_SIGNOUT
assert page1_len < PAGE1_LIMIT, (page1_len, PAGE1_LIMIT)
assert page2_len < PAGE2_LIMIT, (page2_len, PAGE2_LIMIT)

# The TOC links exist and carry no Planned marker; print exactly what was found.
toc1_links = {}
for _sid in P1_SIDS:
    toc1_links[_sid] = toc_check(page1_before, _sid, 'page 1')

old = {sid: read_section(page1_before, sid) for sid in P1_SIDS}
accounts_before = read_section(page1_before, P1_ACCOUNTS)
signout_before = verify_page2(page2_before)

assert accounts_before.count('Planned') == 4, (
    P1_ACCOUNTS, 'Planned count', accounts_before.count('Planned'))

# ------------------------------------------------------------------------------------------------ applied state
P1_PIN_COUNT = page1_before.count(PIN)
P1_APPLIED = P1_PIN_COUNT == 3
if P1_PIN_COUNT not in (0, 3):
    for _sid in P1_SIDS:
        _sec = old[_sid]
        if _sec.count(PIN) != 1 or _sec.count(END_NEW) != 1:
            _cap = caption_of(_sec, _sid)[2]
            missing('page 1', _sid, _cap,
                    'applied state (all three sections or none)',
                    '3 pins in page 1', P1_PIN_COUNT)
    _cap = caption_of(old[P1_SIDS[0]], P1_SIDS[0])[2]
    missing('page 1', P1_SIDS[0], _cap,
            'applied state (all three sections or none)',
            '3 pins in page 1', P1_PIN_COUNT)

if P1_APPLIED:
    assert page1_before.count(END_NEW) == 3, page1_before.count(END_NEW)
    assert page1_before.count(BUILT) == 3, page1_before.count(BUILT)
    assert page1_before.count(END_OLD) == 0, page1_before.count(END_OLD)
    for sid in P1_SIDS:
        verify_section(old[sid], sid)
        assert measure_section(old[sid], sid) == after_counts(sid), sid
else:
    for sid in P1_SIDS:
        preflight_section(old[sid], sid)
    assert page1_before.count(PIN) == 0, ('page 1 pin before',
                                          page1_before.count(PIN))
    assert page1_before.count(END_NEW) == 0, ('page 1 built/pin before',
                                              page1_before.count(END_NEW))
    assert page1_before.count(BUILT) == 0, ('page 1 built before',
                                            page1_before.count(BUILT))
    assert page1_before.count(END_OLD) == 3, ('page 1 pass-244 pin count',
                                              page1_before.count(END_OLD))

# Page 2 is frozen and must stay exactly as read, whether page 1 runs or re-runs.
assert page2_before.count(PIN) == 0
assert page2_before.count(END_OLD) == 1
assert signout_before == read_section(page2_before, P2_SIGNOUT)

# ------------------------------------------------------------------------------------------------ already applied
if P1_APPLIED:
    with open(READ1, 'rb') as f:
        assert f.read() == page1_bytes, 'page 1 changed on a re-run'
    with open(READ2, 'rb') as f:
        assert f.read() == page2_bytes, 'page 2 changed on a re-run'
    assert os.path.getsize(READ1) == page1_len, 'page 1 size changed on a re-run'
    assert os.path.getsize(READ2) == page2_len, 'page 2 size changed on a re-run'
    assert len(section_ids(page1_before)) == EXPECTED_P1_SECTIONS
    assert len(section_ids(page2_before)) == EXPECTED_P2_SECTIONS
    print('already applied')
    page1_after = page1_before
    page1_after_bytes = page1_bytes
    page1_after_len = page1_len
    page1_after_sha = page1_sha
    page2_after = page2_before
    page2_after_bytes = page2_bytes
    page2_after_len = page2_len
    page2_after_sha = page2_sha
    counts1_after = {sid: measure_section(old[sid], sid) for sid in P1_SIDS}
    counts1_before = counts1_after
    for sid in P1_SIDS:
        assert counts1_after[sid] == after_counts(sid), (sid, counts1_after[sid])
else:
    # -------------------------------------------------------------------------------------------- page 1 edit
    counts1_before = {sid: measure_section(old[sid], sid) for sid in P1_SIDS}
    for sid in P1_SIDS:
        assert counts1_before[sid] == before_counts(sid), (sid, counts1_before[sid])

    new = {}
    for sid in P1_SIDS:
        new[sid] = edit_section(old[sid], sid)[0]

    page1_after = page1_before
    for sid in P1_SIDS:
        page1_after = sub1(page1_after, old[sid], new[sid], 'page 1 ' + sid)
    assert page1_after != page1_before
    assert section_ids(page1_after) == ids1_before, 'page 1 section ids or order changed'
    assert page1_after.count('<section id=') == EXPECTED_P1_SECTIONS
    assert page1_after.count('</section>') == EXPECTED_P1_SECTIONS
    assert page1_after.count(PIN) == 3, page1_after.count(PIN)
    assert page1_after.count(BUILT) == 3, page1_after.count(BUILT)
    assert page1_after.count(END_NEW) == 3, page1_after.count(END_NEW)
    assert page1_after.count(END_OLD) == 0, page1_after.count(END_OLD)
    assert page1_after.count(LABEL_PLANNED) == page1_before.count(LABEL_PLANNED) - 3, (
        'Planned labels outside the target sections changed')
    assert page1_after.count(LABEL_BETA) == page1_before.count(LABEL_BETA) + 3, (
        'Beta labels outside the target sections changed')
    assert page1_after.count('Planned') == page1_before.count('Planned') - 5, (
        'Planned words outside the target sections changed')
    assert page1_after.count(accounts_before) == 1, (
        P1_ACCOUNTS, 'accounts section changed')
    assert read_section(page1_after, P1_ACCOUNTS) == accounts_before
    for _sid, _link in toc1_links.items():
        assert page1_after.count(_link) == 1, (_sid, 'TOC link changed')
        assert 'Planned' not in _link

    # Nothing outside the three sections moved: the outside chunks are equal, and
    # reversing the section replacements restores the input byte for byte.
    assert outside_chunks(page1_after, new) == outside_chunks(page1_before, old), (
        'page 1 bytes outside the target sections changed')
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
    for sid in P1_SIDS:
        verify_section(new[sid], sid)
        assert measure_section(new[sid], sid) == after_counts(sid), sid

    page1_after_bytes = page1_after.encode('utf-8')
    page1_after_len = len(page1_after_bytes)
    page1_delta = page1_after_len - page1_len
    expected_delta = sum(len(new[sid].encode('utf-8')) - len(old[sid].encode('utf-8'))
                         for sid in P1_SIDS)
    assert page1_delta == expected_delta, (page1_delta, expected_delta)
    assert page1_delta == P1_NET, (page1_delta, P1_NET)
    assert 0 < page1_delta < GROWTH_LIMIT, (page1_delta, GROWTH_LIMIT)
    assert page1_after_len < PAGE1_LIMIT, (page1_after_len, PAGE1_LIMIT)
    counts1_after = {sid: measure_section(new[sid], sid) for sid in P1_SIDS}
    for sid in P1_SIDS:
        assert counts1_after[sid] == after_counts(sid), (sid, counts1_after[sid])
    page1_after_sha = sha256(page1_after_bytes)

    # -------------------------------------------------------------------------------------------- page 2, frozen
    page2_after = page2_before
    page2_after_bytes = page2_bytes
    page2_after_len = page2_len
    page2_after_sha = page2_sha
    assert page2_after == page2_before
    assert page2_after_bytes == page2_bytes
    assert page2_after_sha == page2_sha
    assert page2_after_len == page2_len
    assert page2_after.count(PIN) == 0
    assert page2_after.count(END_OLD) == 1
    assert read_section(page2_after, P2_SIGNOUT) == signout_before
    verify_page2(page2_after)

# ------------------------------------------------------------------------------------------------ reports
def report_p1(before_counts, after_counts, already, before_len, after_len,
              before_sha, after_sha, text):
    print('page 1 sections: %d%s'
          % (len(section_ids(text)), ' (unchanged)' if already else ''))
    for sid in P1_SIDS:
        b, a = before_counts[sid], after_counts[sid]
        print('page 1 %s Planned words: %d -> %d' % (sid, b['planned'], a['planned']))
        print('page 1 %s h2 label: Planned %d -> %d, Beta %d -> %d'
              % (sid, b['label_planned'], a['label_planned'],
                 b['label_beta'], a['label_beta']))
        print('page 1 %s caption old opening: %d -> %d'
              % (sid, b['prefix_old'], a['prefix_old']))
        print('page 1 %s caption new opening: %d -> %d'
              % (sid, b['prefix_new'], a['prefix_new']))
        print('page 1 %s caption old ending: %d -> %d'
              % (sid, b['end_old'], a['end_old']))
        print('page 1 %s pin in the section: %d -> %d'
              % (sid, b['pin'], a['pin']))
    print('page 1 TOC links for the three ids: %d -> %d (unchanged)'
          % (len(P1_SIDS), len(P1_SIDS)))
    print('page 1 bytes before: %d' % before_len)
    print('page 1 bytes after: %d%s' % (after_len, ' (unchanged)' if already else ''))
    print('page 1 bytes delta: %+d' % (after_len - before_len))
    print('page 1 growth cap: after < before + %d: %s (headroom %+d)'
          % (GROWTH_LIMIT, after_len < before_len + GROWTH_LIMIT,
             before_len + GROWTH_LIMIT - after_len))
    print('page 1 bytes outside the three sections: byte-identical%s'
          % (' (unchanged)' if already else ''))
    print('page 1 sha256 before: %s' % before_sha)
    print('page 1 sha256 after: %s%s' % (after_sha, ' (unchanged)' if already else ''))


def report_p2(before_len, after_len, before_sha, after_sha, signout):
    print('page 2 sections: %d (unchanged)' % EXPECTED_P2_SECTIONS)
    print('page 2 %s h2 label: %s (unchanged)'
          % (P2_SIGNOUT, h2_label(signout, P2_SIGNOUT)))
    print('page 2 %s Planned words: %d (unchanged)'
          % (P2_SIGNOUT, signout.count('Planned')))
    print('page 2 %s caption keeps the pass-244 ending: True' % P2_SIGNOUT)
    print('page 2 bytes before: %d' % before_len)
    print('page 2 bytes after: %d (unchanged)' % after_len)
    print('page 2 bytes delta: %+d' % (after_len - before_len))
    print('page 2 byte-identical (never written): %s'
          % (before_len == after_len and before_sha == after_sha))
    print('page 2 sha256 before: %s' % before_sha)
    print('page 2 sha256 after: %s (unchanged)' % after_sha)


# ------------------------------------------------------------------------------------------------ write
assert page1_after_len < page1_len + GROWTH_LIMIT, (
    page1_after_len, page1_len, GROWTH_LIMIT)
if P1_APPLIED:
    print('page 1 already applied: nothing written')
    print('page 2 unchanged: %s (never written)' % READ2)
elif DRY:
    print('dry run: nothing written')
else:
    write_text(WRITE1, page1_after)
    print('page 1 updated: %s' % WRITE1)
    print('page 2 unchanged: %s (never written)' % READ2)

# The bytes on disk are the ones just computed, and nothing else moved.
if P1_APPLIED:
    with open(READ1, 'rb') as f:
        assert f.read() == page1_after_bytes, 'page 1 changed on a re-run'
    with open(READ2, 'rb') as f:
        assert f.read() == page2_bytes, 'page 2 changed without being written'
elif DRY:
    with open(READ1, 'rb') as f:
        assert f.read() == page1_bytes, 'page 1 changed on a dry run'
    with open(READ2, 'rb') as f:
        assert f.read() == page2_bytes, 'page 2 changed on a dry run'
else:
    with open(WRITE1, 'rb') as f:
        assert f.read() == page1_after_bytes, 'page 1 did not write back byte for byte'
    assert sha256(open(WRITE1, 'rb').read()) == page1_after_sha
    assert os.path.getsize(WRITE1) == page1_after_len
    with open(READ2, 'rb') as f:
        assert f.read() == page2_bytes, 'page 2 changed without being written'
    assert sha256(open(READ2, 'rb').read()) == page2_sha
    assert os.path.getsize(READ2) == page2_len

print('outside the three target sections: page 1 byte-identical')
print('page 2: byte-identical (host-picker-sign-out stays Planned)')
report_p1(counts1_before, counts1_after, P1_APPLIED, page1_len, page1_after_len,
          page1_sha, page1_after_sha, page1_after)
report_p2(page2_len, page2_after_len, page2_sha, page2_after_sha, signout_before)
print('page 1 sha256: %s' % page1_after_sha)
print('page 2 sha256: %s' % page2_after_sha)
if P1_APPLIED:
    print('second run: page 1 and page 2 byte-identical (nothing written)')
