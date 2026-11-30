#!/usr/bin/env python3
"""Engineer, pass 250: nine failed-tracker Issues frames leave Planned for Beta.

The app pull request #2088 merged (app main 69646dd82); app origin/main is now
fc102cccd. The pin "Pass 250 (app origin/main fc102cccd)" replaces the pass-249
pin once in each of the nine captions below.

Page 1 (artifacts/engineer-designs.html), five failed-strip sections:

  issues-list-failed-github, issues-list-failed-gitlab,
  issues-list-failed-azure, issues-list-failed-forgejo,
  issues-list-failed-linear

                      each h2 label "Planned" becomes "Beta". The caption opens
                      "Beta. Built in app pull request #2088 (app main
                      69646dd82). " instead of "Planned. ". The sentence about
                      the app ignoring failures and drawing only the trackers
                      that answered becomes "The app draws one strip per failed
                      tracker:", and "instead of a list that is silently short."
                      becomes "so the list is never silently short.". The page
                      header pill inside the Issues <span class="sub"> becomes
                      Beta, and the strip's own Planned pill is removed. The
                      Retry ghost, the toolbar pill after Sort, and every other
                      byte of the stage are unchanged. In gitlab, azure, forgejo
                      and linear the caption also gains, before the pin, "The
                      strip is built for every tracker; this tracker’s reader is
                      not merged, so its words stay a sample." Their existing
                      "reader is not merged" sentences are untouched.

Page 2 (artifacts/engineer-designs-2.html), four failed sections:

  issues-list-failed-all, issues-list-failed-all-several,
  issues-list-failed-filtered, issues-list-failed-narrow

                      each h2 label and caption opening change the same way, and
                      the pass-250 pin replaces the pass-249 pin. A stage header
                      pill "Planned" beside the h3 Issues, if present, becomes
                      Beta; the toolbar pill stays. None of these four stages
                      currently needs that switch.

The page-1 TOC links for the five strip frames carry a trailing " (Planned)";
it is dropped from the link text only. The four page-2 TOC links have no marker
and are printed and left unchanged.

Before the edits the Planned word counts inside the nine sections are 5, 5, 5,
5, 5 on page 1 and 3, 3, 3, 2 on page 2; after them they are 1, 1, 1, 1, 1 and
1, 1, 1, 0 (the toolbar pill is the only one left). Every change is an exact
replacement inside a target section or its page-1 TOC link: all bytes outside
them, every newline included, are unchanged. Page 1 shrinks by 85 bytes net
(the target sections shrink by 35 and the five TOC links by 50), well inside
its 600-byte growth cap. Page 2 grows by 196 bytes, inside 2,000. Both pages
stay balanced HTML.

--out-page1 PATH / --out-page2 PATH read and write those copies instead of the
artifacts. --dry-run exercises every assertion and writes nothing at all. A
second run prints "already applied" and writes nothing. If an exact string is
missing, the caption is printed and the script exits 1 without writing.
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

PIN = 'Pass 250 (app origin/main fc102cccd)'
END_OLD = 'Pass 249 (app origin/main 981f6414).'
BUILT = 'Built in app pull request #2088 (app main 69646dd82).'
END_NEW = PIN + '.'
OPEN_OLD = 'Planned. '
OPEN_NEW = 'Beta. ' + BUILT + ' '

A_OLD = ('The app ignores it and draws only the trackers that answered; this is '
         'the row it should draw:')
A_NEW = 'The app draws one strip per failed tracker:'
B_OLD = 'instead of a list that is silently short.'
B_NEW = 'so the list is never silently short.'
EXTRA = ('The strip is built for every tracker; this tracker\u2019s reader is '
         'not merged, so its words stay a sample.')

P1_SIDS = (
    'issues-list-failed-github',
    'issues-list-failed-gitlab',
    'issues-list-failed-azure',
    'issues-list-failed-forgejo',
    'issues-list-failed-linear',
)
P1_EXTRA_SIDS = P1_SIDS[1:]
P2_ALL = 'issues-list-failed-all'
P2_SEVERAL = 'issues-list-failed-all-several'
P2_FILTERED = 'issues-list-failed-filtered'
P2_NARROW = 'issues-list-failed-narrow'
P2_SIDS = (P2_ALL, P2_SEVERAL, P2_FILTERED, P2_NARROW)

LABEL_PLANNED = '<span class="sbb-label">Planned</span>'
LABEL_BETA = '<span class="sbb-label">Beta</span>'
PLAIN_PILL = '<span class="st planned"><i class="sd"></i>Planned</span>'
STAGE_HEADER_OLD = ('<span class="sub"><span class="st planned"><i class="sd">'
                    '</i>Planned</span></span>')
STAGE_HEADER_NEW = ('<span class="sub"><span class="st beta"><i class="sd">'
                    '</i>Beta</span></span>')
STRIP_PILL_OLD = ('<span class="st planned" style="margin-left:0"><i class="sd">'
                  '</i>Planned</span>')
RETRY_GHOST = ('<span class="ghost"><svg class="ic sm" aria-hidden="true">'
               '<use href="#i-refresh"/></svg>Retry</span>')
TOOLBAR_TAIL = ('Sort: Updated<svg class="ic sm" aria-hidden="true">'
                '<use href="#i-down"/></svg></span>'
                '<span class="st planned"><i class="sd"></i>Planned</span>')
TOC_SUFFIX = ' (Planned)'

# Real section counts in the two artifacts, asserted before anything is edited.
EXPECTED_P1_SECTIONS = 1733
EXPECTED_P2_SECTIONS = 25
P1_SECTION_DELTAS = {
    'issues-list-failed-github': -91,
    'issues-list-failed-gitlab': 14,
    'issues-list-failed-azure': 14,
    'issues-list-failed-forgejo': 14,
    'issues-list-failed-linear': 14,
}
P2_SECTION_DELTAS = {sid: 49 for sid in P2_SIDS}
P1_SECTION_NET = sum(P1_SECTION_DELTAS.values())
P1_TOC_NET = -10 * len(P1_SIDS)
P1_NET = P1_SECTION_NET + P1_TOC_NET
P2_NET = sum(P2_SECTION_DELTAS.values())
GROWTH_LIMIT = 600
P2_GROWTH_LIMIT = 2_000
PAGE1_LIMIT = 16_777_216
PAGE2_LIMIT = 1_000_000

# Sanity checks on the strings and counts built above.
assert PIN == 'Pass 250 (app origin/main fc102cccd)'
assert PIN.count('fc102cccd') == 1 and PIN.endswith(')')
assert not PIN.endswith('.') and PIN.count('Pass') == 1
assert END_OLD == 'Pass 249 (app origin/main 981f6414).'
assert END_OLD.count('981f6414') == 1 and END_OLD.endswith('.')
assert BUILT == 'Built in app pull request #2088 (app main 69646dd82).'
assert BUILT.count('2088') == 1 and BUILT.count('69646dd82') == 1
assert BUILT.endswith('.') and PIN not in BUILT and END_OLD not in BUILT
assert END_NEW == PIN + '.'
assert END_NEW.endswith(PIN + '.') and not END_NEW.startswith(' ')
assert END_OLD not in END_NEW and END_NEW.count('fc102cccd') == 1

assert OPEN_OLD == 'Planned. ' and OPEN_OLD.endswith(' ')
assert OPEN_NEW == 'Beta. ' + BUILT + ' '
assert OPEN_NEW.startswith('Beta. Built in app pull request #2088 ')
assert OPEN_NEW.endswith('69646dd82). ')
assert 'Planned' not in OPEN_NEW
assert len(OPEN_NEW) > len(OPEN_OLD)

assert A_OLD.startswith('The app ignores it and draws only the trackers ')
assert A_OLD.endswith('this is the row it should draw:')
assert A_NEW == 'The app draws one strip per failed tracker:'
assert A_NEW.endswith(':') and 'Planned' not in A_NEW
assert len(A_NEW) < len(A_OLD)
assert B_OLD == 'instead of a list that is silently short.'
assert B_NEW == 'so the list is never silently short.'
assert B_NEW.endswith('.') and 'Planned' not in B_NEW
assert len(B_NEW) < len(B_OLD)
assert EXTRA.startswith('The strip is built for every tracker; ')
assert EXTRA.endswith('so its words stay a sample.')
assert '\u2019' in EXTRA and "'" not in EXTRA
assert EXTRA.count('reader is not merged') == 1
assert '\n' not in EXTRA and '\r' not in EXTRA
assert '<' not in EXTRA and '>' not in EXTRA

assert LABEL_BETA == LABEL_PLANNED.replace('Planned', 'Beta')
assert STAGE_HEADER_NEW == STAGE_HEADER_OLD.replace('planned', 'beta').replace(
    'Planned', 'Beta')
assert STAGE_HEADER_OLD.count(PLAIN_PILL) == 1
assert STRIP_PILL_OLD.count('style="margin-left:0"') == 1
assert STRIP_PILL_OLD.count('Planned') == 1
assert RETRY_GHOST.count('class="ghost"') == 1
assert RETRY_GHOST.endswith('>Retry</span>')
assert TOOLBAR_TAIL.endswith(PLAIN_PILL)
assert TOOLBAR_TAIL.count(PLAIN_PILL) == 1
assert TOC_SUFFIX == ' (Planned)'

assert len(P1_SIDS) == 5 and len(set(P1_SIDS)) == 5
assert len(P2_SIDS) == 4 and len(set(P2_SIDS)) == 4
assert P1_SIDS[0] == 'issues-list-failed-github'
assert P1_SIDS[-1] == 'issues-list-failed-linear'
assert P1_EXTRA_SIDS == P1_SIDS[1:]
assert all(sid.startswith('issues-list-failed-') for sid in P1_SIDS + P2_SIDS)
assert not set(P1_SIDS) & set(P2_SIDS)
assert P1_SECTION_DELTAS['issues-list-failed-github'] == -91
assert P1_SECTION_DELTAS['issues-list-failed-gitlab'] == 14
assert P1_SECTION_DELTAS['issues-list-failed-azure'] == 14
assert P1_SECTION_DELTAS['issues-list-failed-forgejo'] == 14
assert P1_SECTION_DELTAS['issues-list-failed-linear'] == 14
assert P1_SECTION_NET == -35, P1_SECTION_NET
assert P1_TOC_NET == -50, P1_TOC_NET
assert P1_NET == -85, P1_NET
assert P2_NET == 196, P2_NET
assert abs(P1_NET) < GROWTH_LIMIT
assert abs(P2_NET) < P2_GROWTH_LIMIT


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
    WRITE2 = None
else:
    WRITE1 = os.path.abspath(OUT1) if OUT1 else PAGE1
    WRITE2 = os.path.abspath(OUT2) if OUT2 else PAGE2
assert WRITE1 is None or os.path.realpath(WRITE1) == os.path.realpath(READ1)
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


def toc_link(text, sid, page):
    """The TOC link for the id must exist exactly once in the nav."""
    m = re.search(r'<nav class="toc".*?</nav>', text, re.S)
    assert m, (page, 'no TOC')
    nav = m.group(0)
    links = re.findall(r'<a href="#%s">.*?</a>' % re.escape(sid), nav, re.S)
    assert len(links) == 1, (page, sid, 'TOC link count', len(links))
    link = links[0]
    assert text.count('href="#%s"' % sid) == 1, (page, sid, 'href count')
    assert text.count('id="%s"' % sid) == 1, (page, sid, 'id count')
    return link


def toc_dropped(link):
    if link.endswith(TOC_SUFFIX + '</a>'):
        return link[:-len(TOC_SUFFIX + '</a>')] + '</a>'
    return link


def measure_section(sec, sid):
    _, _, cap = caption_of(sec, sid)
    header = sec.count(STAGE_HEADER_OLD)
    return {
        'planned': sec.count('Planned'),
        'label_planned': sec.count(LABEL_PLANNED),
        'label_beta': sec.count(LABEL_BETA),
        'header': header,
        'header_beta': sec.count(STAGE_HEADER_NEW),
        'strip': sec.count(STRIP_PILL_OLD),
        'toolbar': sec.count(PLAIN_PILL) - header,
        'toolbar_tail': sec.count(TOOLBAR_TAIL),
        'cap_old_open': cap.count(OPEN_OLD),
        'cap_new_open': cap.count(OPEN_NEW),
        'end_old': sec.count(END_OLD),
        'pin': sec.count(PIN),
        'built': sec.count(BUILT),
        'a_old': sec.count(A_OLD),
        'a_new': sec.count(A_NEW),
        'b_old': sec.count(B_OLD),
        'b_new': sec.count(B_NEW),
        'extra': sec.count(EXTRA),
    }


def before_counts(page, sid):
    if page == 'page 1':
        return {
            'planned': 5,
            'label_planned': 1,
            'label_beta': 0,
            'header': 1,
            'header_beta': 0,
            'strip': 1,
            'toolbar': 1,
            'toolbar_tail': 1,
            'cap_old_open': 1,
            'cap_new_open': 0,
            'end_old': 1,
            'pin': 0,
            'built': 0,
            'a_old': 1,
            'a_new': 0,
            'b_old': 1,
            'b_new': 0,
            'extra': 0,
        }
    toolbar = 0 if sid == P2_NARROW else 1
    header_beta = 0 if sid == P2_NARROW else 1
    return {
        'planned': 2 + toolbar,
        'label_planned': 1,
        'label_beta': 0,
        'header': 0,
        'header_beta': header_beta,
        'strip': 0,
        'toolbar': toolbar,
        'toolbar_tail': toolbar,
        'cap_old_open': 1,
        'cap_new_open': 0,
        'end_old': 1,
        'pin': 0,
        'built': 0,
        'a_old': 0,
        'a_new': 0,
        'b_old': 0,
        'b_new': 0,
        'extra': 0,
    }


def after_counts(page, sid):
    if page == 'page 1':
        return {
            'planned': 1,
            'label_planned': 0,
            'label_beta': 1,
            'header': 0,
            'header_beta': 1,
            'strip': 0,
            'toolbar': 1,
            'toolbar_tail': 1,
            'cap_old_open': 0,
            'cap_new_open': 1,
            'end_old': 0,
            'pin': 1,
            'built': 1,
            'a_old': 0,
            'a_new': 1,
            'b_old': 0,
            'b_new': 1,
            'extra': 1 if sid in P1_EXTRA_SIDS else 0,
        }
    toolbar = 0 if sid == P2_NARROW else 1
    header_beta = 0 if sid == P2_NARROW else 1
    return {
        'planned': toolbar,
        'label_planned': 0,
        'label_beta': 1,
        'header': 0,
        'header_beta': header_beta,
        'strip': 0,
        'toolbar': toolbar,
        'toolbar_tail': toolbar,
        'cap_old_open': 0,
        'cap_new_open': 1,
        'end_old': 0,
        'pin': 1,
        'built': 1,
        'a_old': 0,
        'a_new': 0,
        'b_old': 0,
        'b_new': 0,
        'extra': 0,
    }


def build_caption(cap, sid, page):
    out = sub1(cap, OPEN_OLD, OPEN_NEW, page + ' caption opening ' + sid)
    if page == 'page 1':
        out = sub1(out, A_OLD, A_NEW, page + ' caption app sentence ' + sid)
        out = sub1(out, B_OLD, B_NEW, page + ' caption short-list sentence ' + sid)
    out = sub1(out, END_OLD, END_NEW, page + ' caption ending ' + sid)
    if page == 'page 1' and sid in P1_EXTRA_SIDS:
        out = sub1(out, ' ' + END_NEW, ' ' + EXTRA + ' ' + END_NEW,
                   page + ' caption reader sentence ' + sid)
    return out


def preflight_section(sec, sid, page):
    """Print the caption and stop before any write if an exact string is missing."""
    assert sec.startswith('<section id="%s">' % sid), sid
    assert sec.endswith('</section>'), sid
    _, _, cap = caption_of(sec, sid)

    n = sec.count(LABEL_PLANNED)
    if n != 1 or h2_label(sec, sid) != 'Planned':
        missing(page, sid, cap, 'Planned h2 label', LABEL_PLANNED, n)
    n = sec.count(LABEL_BETA)
    if n != 0:
        missing(page, sid, cap, 'Beta h2 label before the edit', 0, n)

    header = sec.count(STAGE_HEADER_OLD)
    if page == 'page 1':
        if header != 1:
            missing(page, sid, cap, 'stage header Planned pill', STAGE_HEADER_OLD,
                    header)
        if sec.count(STRIP_PILL_OLD) != 1:
            missing(page, sid, cap, 'strip Planned pill', STRIP_PILL_OLD,
                    sec.count(STRIP_PILL_OLD))
        if sec.count(RETRY_GHOST) != 1:
            missing(page, sid, cap, 'strip Retry ghost', RETRY_GHOST,
                    sec.count(RETRY_GHOST))
        if sec.count(TOOLBAR_TAIL) != 1:
            missing(page, sid, cap, 'toolbar Planned pill', TOOLBAR_TAIL,
                    sec.count(TOOLBAR_TAIL))
        if sec.count(PLAIN_PILL) != 2:
            missing(page, sid, cap, 'Planned pills before the edit', 2,
                    sec.count(PLAIN_PILL))
    else:
        if header not in (0, 1):
            missing(page, sid, cap, 'stage header Planned pill', STAGE_HEADER_OLD,
                    header)
        toolbar = 0 if sid == P2_NARROW else 1
        if sec.count(TOOLBAR_TAIL) != toolbar:
            missing(page, sid, cap, 'toolbar Planned pill', TOOLBAR_TAIL,
                    sec.count(TOOLBAR_TAIL))
        if sec.count(PLAIN_PILL) != toolbar + header:
            missing(page, sid, cap, 'Planned pills before the edit',
                    toolbar + header, sec.count(PLAIN_PILL))
    if page == 'page 1':
        if sec.count(STAGE_HEADER_NEW) != 0:
            missing(page, sid, cap, 'Beta stage header before the edit', 0,
                    sec.count(STAGE_HEADER_NEW))
    else:
        if header and sec.count(STAGE_HEADER_NEW):
            missing(page, sid, cap, 'both stage headers before the edit',
                    'one header or none', sec.count(STAGE_HEADER_NEW))
        if sec.count(STAGE_HEADER_NEW) > 1:
            missing(page, sid, cap, 'Beta stage header before the edit',
                    'at most one', sec.count(STAGE_HEADER_NEW))
    if not cap.startswith(OPEN_OLD) or cap.count(OPEN_OLD) != 1:
        missing(page, sid, cap, 'caption opening', OPEN_OLD, cap.count(OPEN_OLD))
    n = cap.count(END_OLD)
    if n != 1 or not cap.endswith(END_OLD):
        missing(page, sid, cap, 'caption ending', END_OLD, n)
    if page == 'page 1':
        for old, what in ((A_OLD, 'caption app sentence'),
                          (B_OLD, 'caption short-list sentence')):
            n = cap.count(old)
            if n != 1:
                missing(page, sid, cap, what, old, n)
        for new, what in ((A_NEW, 'new app sentence before the edit'),
                          (B_NEW, 'new short-list sentence before the edit')):
            n = cap.count(new)
            if n != 0:
                missing(page, sid, cap, what, 0, n)
    else:
        for old, what in ((A_OLD, 'app sentence on page 2'),
                          (B_OLD, 'short-list sentence on page 2')):
            n = cap.count(old)
            if n != 0:
                missing(page, sid, cap, what, 0, n)
    if cap.count(PIN) != 0 or cap.count(BUILT) != 0 or cap.count(EXTRA) != 0:
        missing(page, sid, cap, 'new caption text before the edit',
                'no pin, built sentence or extra sentence',
                cap.count(PIN) + cap.count(BUILT) + cap.count(EXTRA))

    planned = before_counts(page, sid)['planned']
    if page == 'page 2':
        planned += header
    n = sec.count('Planned')
    if n != planned:
        missing(page, sid, cap, 'Planned word count', planned, n)
    assert imbalance(sec) == (0, 0), (sid, 'section is unbalanced', imbalance(sec))
    return cap, build_caption(cap, sid, page)


def verify_section(sec, sid, page):
    assert sec.startswith('<section id="%s">' % sid), sid
    assert sec.endswith('</section>'), sid
    assert h2_label(sec, sid) == 'Beta', sid
    assert sec.count(LABEL_PLANNED) == 0, (sid, 'Planned label remains')
    assert sec.count(LABEL_BETA) == 1, (sid, 'Beta label', sec.count(LABEL_BETA))

    _, _, cap = caption_of(sec, sid)
    assert cap.startswith(OPEN_NEW), (sid, 'caption opening')
    assert cap.count(OPEN_OLD) == 0, (sid, 'old caption opening remains')
    assert cap.count(END_OLD) == 0, (sid, 'old caption ending remains')
    assert cap.count(BUILT) == 1, (sid, 'built sentence', cap.count(BUILT))
    assert cap.count(PIN) == 1, (sid, 'pin', cap.count(PIN))
    assert cap.count(END_NEW) == 1, (sid, 'new caption ending', cap.count(END_NEW))
    assert cap.endswith(' ' + END_NEW), (sid, 'caption does not end with the pin')
    assert cap.count(OPEN_NEW) == 1, (sid, 'new caption opening', cap.count(OPEN_NEW))

    if page == 'page 1':
        assert cap.count(A_OLD) == 0 and cap.count(A_NEW) == 1, (sid, 'app sentence')
        assert cap.count(B_OLD) == 0 and cap.count(B_NEW) == 1, (
            sid, 'short-list sentence')
        assert sec.count(STAGE_HEADER_OLD) == 0, (sid, 'Planned stage header remains')
        assert sec.count(STAGE_HEADER_NEW) == 1, (
            sid, 'Beta stage header', sec.count(STAGE_HEADER_NEW))
        assert sec.count(STRIP_PILL_OLD) == 0, (sid, 'strip Planned pill remains')
        assert sec.count(RETRY_GHOST) == 1, (sid, 'Retry ghost changed')
        assert sec.count(TOOLBAR_TAIL) == 1, (sid, 'toolbar pill changed')
        assert sec.count(PLAIN_PILL) == 1, (sid, 'Planned pill count',
                                           sec.count(PLAIN_PILL))
        assert sec.count(EXTRA) == (1 if sid in P1_EXTRA_SIDS else 0), (
            sid, 'reader sentence', sec.count(EXTRA))
        assert sec.count('Planned') == 1, (sid, 'Planned remains', sec.count('Planned'))
    else:
        assert cap.count(A_OLD) == 0 and cap.count(A_NEW) == 0, (sid, 'app sentence')
        assert cap.count(B_OLD) == 0 and cap.count(B_NEW) == 0, (
            sid, 'short-list sentence')
        assert sec.count(STAGE_HEADER_OLD) == 0, (sid, 'Planned stage header remains')
        assert sec.count(STAGE_HEADER_NEW) <= 1, (sid, 'Beta stage header count')
        assert sec.count(STRIP_PILL_OLD) == 0, (sid, 'strip Planned pill')
        assert sec.count(EXTRA) == 0, (sid, 'reader sentence')
        toolbar = 0 if sid == P2_NARROW else 1
        assert sec.count(TOOLBAR_TAIL) == toolbar, (sid, 'toolbar pill changed')
        assert sec.count(PLAIN_PILL) == toolbar, (sid, 'Planned pill count',
                                                  sec.count(PLAIN_PILL))
        assert sec.count('Planned') == toolbar, (sid, 'Planned remains',
                                                 sec.count('Planned'))
    assert sec.count('Pass ') == 1, (sid, 'pass pins', sec.count('Pass '))
    assert imbalance(sec) == (0, 0), (sid, 'section is unbalanced', imbalance(sec))


def edit_section(sec, sid, page):
    cap, cap_new = preflight_section(sec, sid, page)
    header_before = sec.count(STAGE_HEADER_OLD)

    out = sub1(sec, LABEL_PLANNED, LABEL_BETA, page + ' label ' + sid)
    if header_before:
        out = sub1(out, STAGE_HEADER_OLD, STAGE_HEADER_NEW,
                   page + ' stage header ' + sid)
    if page == 'page 1':
        out = sub1(out, STRIP_PILL_OLD, '', page + ' strip pill ' + sid)
    out = set_caption(out, sid, cap, cap_new)
    verify_section(out, sid, page)

    # Reversing the exact replacements restores the section byte for byte.
    rev = sub1(out, '<p>%s</p>' % cap_new, '<p>%s</p>' % cap,
               'reverse caption ' + sid)
    if header_before:
        rev = sub1(rev, STAGE_HEADER_NEW, STAGE_HEADER_OLD,
                   'reverse stage header ' + sid)
    rev = sub1(rev, LABEL_BETA, LABEL_PLANNED, 'reverse label ' + sid)
    if page == 'page 1':
        rev = sub1(rev, RETRY_GHOST, STRIP_PILL_OLD + RETRY_GHOST,
                   'reverse strip pill ' + sid)
    assert rev == sec, (sid, 'section changed beyond the exact replacements')
    return out, cap, cap_new


def section_state(sec, sid, page):
    cap = caption_of(sec, sid)[2]
    if h2_label(sec, sid) == 'Beta' and cap.startswith(OPEN_NEW) and cap.endswith(
            ' ' + END_NEW):
        return 'new'
    if h2_label(sec, sid) == 'Planned' and cap.startswith(OPEN_OLD) and cap.endswith(
            ' ' + END_OLD):
        return 'old'
    missing(page, sid, cap, 'section state',
            'a fully planned or fully applied section', 0)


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
for _sid in P2_SIDS:
    assert ids2_before.count(_sid) == 1, _sid
    assert ids1_before.count(_sid) == 0, (_sid, 'on page 1')
assert page1_len < PAGE1_LIMIT, (page1_len, PAGE1_LIMIT)
assert page2_len < PAGE2_LIMIT, (page2_len, PAGE2_LIMIT)
assert imbalance(page1_before) == (0, 0), ('page 1 is unbalanced', imbalance(page1_before))
assert imbalance(page2_before) == (0, 0), ('page 2 is unbalanced', imbalance(page2_before))

old = {sid: read_section(page1_before, sid) for sid in P1_SIDS}
old.update({sid: read_section(page2_before, sid) for sid in P2_SIDS})

# The TOC links exist once each. Page 1 carries the marker in the planned state;
# page 2 carries none, so those four are printed and left alone.
toc1_old = {}
for _sid in P1_SIDS:
    toc1_old[_sid] = toc_link(page1_before, _sid, 'page 1')
toc1_new = {sid: toc_dropped(link) for sid, link in toc1_old.items()}
toc2_old = {}
for _sid in P2_SIDS:
    _link = toc_link(page2_before, _sid, 'page 2')
    assert 'Planned' not in _link, ('page 2', _sid, 'TOC link carries Planned', _link)
    print('page 2 TOC link for %s has no Planned marker (left unchanged): %s'
          % (_sid, _link))
    toc2_old[_sid] = _link
assert toc2_old == {sid: toc_dropped(link) for sid, link in toc2_old.items()}

states = {sid: section_state(old[sid], sid, 'page 1') for sid in P1_SIDS}
states.update({sid: section_state(old[sid], sid, 'page 2') for sid in P2_SIDS})
old_count = sum(1 for state in states.values() if state == 'old')
new_count = sum(1 for state in states.values() if state == 'new')
assert old_count + new_count == 9, states
if old_count not in (0, 9):
    _sid = P1_SIDS[0]
    _cap = caption_of(old[_sid], _sid)[2]
    missing('page 1', _sid, _cap, 'all nine sections old or all nine applied',
            '9 old or 9 new sections', old_count)
APPLIED = old_count == 0
assert APPLIED == (new_count == 9)

if APPLIED:
    for _sid in P1_SIDS:
        if toc1_old[_sid] != toc1_new[_sid]:
            _cap = caption_of(old[_sid], _sid)[2]
            print('page 1 TOC link still carries the Planned marker: %s'
                  % toc1_old[_sid])
            print('caption: %s' % _cap)
            sys.exit(1)
        print('page 1 TOC link for %s: %s' % (_sid, toc1_old[_sid]))
        print('page 1 TOC Planned marker for %s: no (already dropped)' % _sid)
    for sid in P1_SIDS + P2_SIDS:
        verify_section(old[sid], sid, 'page 1' if sid in P1_SIDS else 'page 2')
        assert measure_section(old[sid], sid) == after_counts(
            'page 1' if sid in P1_SIDS else 'page 2', sid), (
            sid, measure_section(old[sid], sid))
    counts1_before = {sid: measure_section(old[sid], sid) for sid in P1_SIDS}
    counts1_after = dict(counts1_before)
    counts2_before = {sid: measure_section(old[sid], sid) for sid in P2_SIDS}
    counts2_after = dict(counts2_before)
    page1_after = page1_before
    page1_after_bytes = page1_bytes
    page1_after_len = page1_len
    page1_after_sha = page1_sha
    page2_after = page2_before
    page2_after_bytes = page2_bytes
    page2_after_len = page2_len
    page2_after_sha = page2_sha
else:
    for _sid in P1_SIDS:
        if toc1_old[_sid] == toc1_new[_sid]:
            _cap = caption_of(old[_sid], _sid)[2]
            print('page 1 TOC link for %s has no " (Planned)" marker: %s'
                  % (_sid, toc1_old[_sid]))
            print('caption: %s' % _cap)
            sys.exit(1)
        print('page 1 TOC link for %s: %s' % (_sid, toc1_old[_sid]))
        print('page 1 TOC Planned marker for %s: yes (will be dropped)' % _sid)
    counts1_before = {}
    for sid in P1_SIDS:
        preflight_section(old[sid], sid, 'page 1')
        counts1_before[sid] = measure_section(old[sid], sid)
        assert counts1_before[sid] == before_counts('page 1', sid), (
            sid, counts1_before[sid])
        assert page1_before.count('<p>%s</p>' % caption_of(old[sid], sid)[2]) == 1
    counts2_before = {}
    for sid in P2_SIDS:
        preflight_section(old[sid], sid, 'page 2')
        counts2_before[sid] = measure_section(old[sid], sid)
        assert counts2_before[sid] == before_counts('page 2', sid), (
            sid, counts2_before[sid])
        assert page2_before.count('<p>%s</p>' % caption_of(old[sid], sid)[2]) == 1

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
    page2_delta = 0
else:
    # -------------------------------------------------------------------------------------------- page 1 edit
    new = {}
    for sid in P1_SIDS:
        new[sid] = edit_section(old[sid], sid, 'page 1')[0]
    for sid in P2_SIDS:
        new[sid] = edit_section(old[sid], sid, 'page 2')[0]

    page1_after = page1_before
    for sid in P1_SIDS:
        page1_after = sub1(page1_after, old[sid], new[sid], 'page 1 ' + sid)
    for sid in P1_SIDS:
        if toc1_new[sid] != toc1_old[sid]:
            page1_after = sub1(page1_after, toc1_old[sid], toc1_new[sid],
                               'page 1 TOC ' + sid)
    assert page1_after != page1_before
    assert section_ids(page1_after) == ids1_before, 'page 1 section ids or order changed'
    assert page1_after.count('<section id=') == EXPECTED_P1_SECTIONS
    assert page1_after.count('</section>') == EXPECTED_P1_SECTIONS
    assert page1_after.count(PIN) == 5, page1_after.count(PIN)
    assert page1_after.count(BUILT) == 5, page1_after.count(BUILT)
    assert page1_after.count(END_NEW) == 5, page1_after.count(END_NEW)
    assert page1_after.count(END_OLD) == 0, page1_after.count(END_OLD)
    assert page1_after.count(LABEL_PLANNED) == page1_before.count(LABEL_PLANNED) - 5, (
        'Planned h2 labels outside the target sections changed')
    assert page1_after.count(LABEL_BETA) == page1_before.count(LABEL_BETA) + 5, (
        'Beta h2 labels outside the target sections changed')
    assert page1_after.count('Planned') == page1_before.count('Planned') - 25, (
        'Planned words outside the target sections and TOC links changed')
    assert page1_after.count(STAGE_HEADER_OLD) == page1_before.count(
        STAGE_HEADER_OLD) - 5, 'stage Planned headers outside the targets changed'
    assert page1_after.count(STAGE_HEADER_NEW) == page1_before.count(
        STAGE_HEADER_NEW) + 5, 'stage Beta headers outside the targets changed'
    assert page1_after.count(STRIP_PILL_OLD) == page1_before.count(
        STRIP_PILL_OLD) - 5, 'strip Planned pills outside the targets changed'
    assert page1_after.count(RETRY_GHOST) == page1_before.count(RETRY_GHOST), (
        'Retry ghosts changed')
    assert page1_after.count(PLAIN_PILL) == page1_before.count(PLAIN_PILL) - 5, (
        'Planned pills outside the targets changed')
    for _sid in P1_SIDS:
        assert page1_after.count(toc1_old[_sid]) == 0, (_sid, 'old TOC link remains')
        assert page1_after.count(toc1_new[_sid]) == 1, (_sid, 'new TOC link count')
        assert page1_after.count('href="#%s"' % _sid) == 1, (_sid, 'href count')
        assert page1_after.count('id="%s"' % _sid) == 1, (_sid, 'id count')

    for sid in P1_SIDS:
        verify_section(new[sid], sid, 'page 1')
        assert measure_section(new[sid], sid) == after_counts('page 1', sid), sid
    for sid in P2_SIDS:
        verify_section(new[sid], sid, 'page 2')
        assert measure_section(new[sid], sid) == after_counts('page 2', sid), sid

    # Nothing outside the nine sections and the five page-1 TOC links moved.
    _p1_old_pieces = [('page 1 ' + sid, old[sid]) for sid in P1_SIDS]
    _p1_old_pieces += [('page 1 TOC ' + sid, toc1_old[sid]) for sid in P1_SIDS]
    _p1_new_pieces = [('page 1 ' + sid, new[sid]) for sid in P1_SIDS]
    _p1_new_pieces += [('page 1 TOC ' + sid, toc1_new[sid]) for sid in P1_SIDS]
    assert outside_chunks(page1_after, _p1_new_pieces) == outside_chunks(
        page1_before, _p1_old_pieces), (
        'page 1 bytes outside the target sections and TOC links changed')
    reverted = page1_after
    for sid in reversed(P1_SIDS):
        reverted = sub1(reverted, new[sid], old[sid], 'reverse page 1 ' + sid)
    for sid in reversed(P1_SIDS):
        if toc1_new[sid] != toc1_old[sid]:
            reverted = sub1(reverted, toc1_new[sid], toc1_old[sid],
                            'reverse page 1 TOC ' + sid)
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
    actual1_toc_delta = sum(blen(toc1_new[sid]) - blen(toc1_old[sid])
                            for sid in P1_SIDS)
    assert actual1_toc_delta == P1_TOC_NET, (actual1_toc_delta, P1_TOC_NET)
    assert page1_delta == P1_NET, (page1_delta, P1_NET)
    assert abs(page1_delta) < GROWTH_LIMIT, (page1_delta, GROWTH_LIMIT)
    assert page1_after_len < PAGE1_LIMIT, (page1_after_len, PAGE1_LIMIT)
    assert page1_after_len < page1_len + GROWTH_LIMIT, (
        page1_after_len, page1_len, GROWTH_LIMIT)
    counts1_after = {sid: measure_section(new[sid], sid) for sid in P1_SIDS}
    for sid in P1_SIDS:
        assert counts1_after[sid] == after_counts('page 1', sid), sid
    page1_after_sha = sha256(page1_after_bytes)
    assert imbalance(page1_after) == (0, 0), (
        'page 1 is unbalanced after the edit', imbalance(page1_after))

    # -------------------------------------------------------------------------------------------- page 2 edit
    page2_after = page2_before
    for sid in P2_SIDS:
        page2_after = sub1(page2_after, old[sid], new[sid], 'page 2 ' + sid)
    assert page2_after != page2_before
    assert section_ids(page2_after) == ids2_before, 'page 2 section ids or order changed'
    assert page2_after.count('<section id=') == EXPECTED_P2_SECTIONS
    assert page2_after.count('</section>') == EXPECTED_P2_SECTIONS
    assert page2_after.count(PIN) == 4, page2_after.count(PIN)
    assert page2_after.count(BUILT) == 4, page2_after.count(BUILT)
    assert page2_after.count(END_NEW) == 4, page2_after.count(END_NEW)
    assert page2_after.count(END_OLD) == 0, page2_after.count(END_OLD)
    assert page2_after.count(LABEL_PLANNED) == page2_before.count(LABEL_PLANNED) - 4, (
        'Planned h2 labels outside the target sections changed')
    assert page2_after.count(LABEL_BETA) == page2_before.count(LABEL_BETA) + 4, (
        'Beta h2 labels outside the target sections changed')
    assert page2_after.count('Planned') == page2_before.count('Planned') - 8, (
        'Planned words outside the target sections changed')
    assert page2_after.count(STAGE_HEADER_OLD) == page2_before.count(
        STAGE_HEADER_OLD), 'stage Planned headers changed on page 2'
    assert page2_after.count(STAGE_HEADER_NEW) == page2_before.count(
        STAGE_HEADER_NEW), 'stage Beta headers changed on page 2'
    assert page2_after.count(STRIP_PILL_OLD) == page2_before.count(
        STRIP_PILL_OLD), 'strip Planned pills changed on page 2'
    assert page2_after.count(PLAIN_PILL) == page2_before.count(PLAIN_PILL), (
        'Planned toolbar pills changed on page 2')
    for sid in P2_SIDS:
        assert page2_after.count(toc2_old[sid]) == 1, (sid, 'page 2 TOC link changed')
        assert page2_after.count('href="#%s"' % sid) == 1, (sid, 'href count')
        assert page2_after.count('id="%s"' % sid) == 1, (sid, 'id count')

    _p2_old_pieces = [('page 2 ' + sid, old[sid]) for sid in P2_SIDS]
    _p2_old_pieces += [('page 2 TOC ' + sid, toc2_old[sid]) for sid in P2_SIDS]
    _p2_new_pieces = [('page 2 ' + sid, new[sid]) for sid in P2_SIDS]
    _p2_new_pieces += [('page 2 TOC ' + sid, toc2_old[sid]) for sid in P2_SIDS]
    assert outside_chunks(page2_after, _p2_new_pieces) == outside_chunks(
        page2_before, _p2_old_pieces), (
        'page 2 bytes outside the target sections changed')
    reverted2 = page2_after
    for sid in reversed(P2_SIDS):
        reverted2 = sub1(reverted2, new[sid], old[sid], 'reverse page 2 ' + sid)
    assert reverted2 == page2_before, 'page 2 changed outside the target sections'
    assert page2_before.count('\n') == page2_after.count('\n'), (
        'page 2 newline count changed')
    assert page2_before.count('\r') == page2_after.count('\r'), (
        'page 2 carriage-return count changed')
    assert page2_before.endswith('\n') == page2_after.endswith('\n'), (
        'page 2 trailing newline changed')

    page2_after_bytes = page2_after.encode('utf-8')
    page2_after_len = len(page2_after_bytes)
    page2_delta = page2_after_len - page2_len
    actual2_deltas = {sid: blen(new[sid]) - blen(old[sid]) for sid in P2_SIDS}
    assert actual2_deltas == P2_SECTION_DELTAS, actual2_deltas
    assert page2_delta == P2_NET, (page2_delta, P2_NET)
    assert abs(page2_delta) < P2_GROWTH_LIMIT, (page2_delta, P2_GROWTH_LIMIT)
    assert page2_after_len < PAGE2_LIMIT, (page2_after_len, PAGE2_LIMIT)
    counts2_after = {sid: measure_section(new[sid], sid) for sid in P2_SIDS}
    for sid in P2_SIDS:
        assert counts2_after[sid] == after_counts('page 2', sid), sid
    page2_after_sha = sha256(page2_after_bytes)
    assert imbalance(page2_after) == (0, 0), (
        'page 2 is unbalanced after the edit', imbalance(page2_after))

# ------------------------------------------------------------------------------------------------ reports
def report_p1(before_counts, after_counts, already, before_len, after_len,
              before_sha, after_sha, text):
    print('page 1 sections: %d%s'
          % (len(section_ids(text)), ' (unchanged)' if already else ''))
    for sid in P1_SIDS:
        b, a = before_counts[sid], after_counts[sid]
        print('page 1 %s Planned words: %d -> %d'
              % (sid, b['planned'], a['planned']))
        print('page 1 %s h2 label: Planned %d -> %d, Beta %d -> %d'
              % (sid, b['label_planned'], a['label_planned'],
                 b['label_beta'], a['label_beta']))
        print('page 1 %s stage header: Planned %d -> %d, Beta %d -> %d'
              % (sid, b['header'], a['header'], b['header_beta'], a['header_beta']))
        print('page 1 %s strip Planned pill: %d -> %d'
              % (sid, b['strip'], a['strip']))
        print('page 1 %s toolbar Planned pill: %d -> %d (unchanged)'
              % (sid, b['toolbar'], a['toolbar']))
        print('page 1 %s caption old opening: %d -> %d'
              % (sid, b['cap_old_open'], a['cap_old_open']))
        print('page 1 %s caption new opening: %d -> %d'
              % (sid, b['cap_new_open'], a['cap_new_open']))
        print('page 1 %s caption old ending: %d -> %d'
              % (sid, b['end_old'], a['end_old']))
        print('page 1 %s pin in the section: %d -> %d'
              % (sid, b['pin'], a['pin']))
        print('page 1 %s app sentence: old %d -> %d, new %d -> %d'
              % (sid, b['a_old'], a['a_old'], b['a_new'], a['a_new']))
        print('page 1 %s short-list sentence: old %d -> %d, new %d -> %d'
              % (sid, b['b_old'], a['b_old'], b['b_new'], a['b_new']))
        print('page 1 %s reader sentence appended: %d -> %d'
              % (sid, b['extra'], a['extra']))
    print('page 1 TOC links for the five ids: %d -> %d (%s)'
          % (len(P1_SIDS), len(P1_SIDS), 'unchanged' if already else 'marker dropped'))
    print('page 1 target section bytes delta: %+d' % P1_SECTION_NET)
    print('page 1 TOC link bytes delta: %+d' % P1_TOC_NET)
    print('page 1 bytes before: %d' % before_len)
    print('page 1 bytes after: %d%s' % (after_len, ' (unchanged)' if already else ''))
    print('page 1 bytes delta: %+d' % (after_len - before_len))
    print('page 1 growth cap: after < before + %d: %s (headroom %+d)'
          % (GROWTH_LIMIT, after_len < before_len + GROWTH_LIMIT,
             before_len + GROWTH_LIMIT - after_len))
    print('page 1 bytes outside the nine sections and five TOC links: byte-identical%s'
          % (' (unchanged)' if already else ''))
    print('page 1 sha256 before: %s' % before_sha)
    print('page 1 sha256 after: %s%s' % (after_sha, ' (unchanged)' if already else ''))


def report_p2(before_counts, after_counts, already, before_len, after_len,
              before_sha, after_sha, text):
    print('page 2 sections: %d%s'
          % (len(section_ids(text)), ' (unchanged)' if already else ''))
    for sid in P2_SIDS:
        b, a = before_counts[sid], after_counts[sid]
        print('page 2 %s Planned words: %d -> %d'
              % (sid, b['planned'], a['planned']))
        print('page 2 %s h2 label: Planned %d -> %d, Beta %d -> %d'
              % (sid, b['label_planned'], a['label_planned'],
                 b['label_beta'], a['label_beta']))
        print('page 2 %s stage header: Planned %d -> %d, Beta %d -> %d (toolbar stays)'
              % (sid, b['header'], a['header'], b['header_beta'], a['header_beta']))
        print('page 2 %s toolbar Planned pill: %d -> %d (unchanged)'
              % (sid, b['toolbar'], a['toolbar']))
        print('page 2 %s caption old opening: %d -> %d'
              % (sid, b['cap_old_open'], a['cap_old_open']))
        print('page 2 %s caption new opening: %d -> %d'
              % (sid, b['cap_new_open'], a['cap_new_open']))
        print('page 2 %s caption old ending: %d -> %d'
              % (sid, b['end_old'], a['end_old']))
        print('page 2 %s pin in the section: %d -> %d'
              % (sid, b['pin'], a['pin']))
    print('page 2 TOC links for the four ids: %d -> %d (no marker, unchanged)'
          % (len(P2_SIDS), len(P2_SIDS)))
    print('page 2 target section bytes delta: %+d' % P2_NET)
    print('page 2 bytes before: %d' % before_len)
    print('page 2 bytes after: %d%s' % (after_len, ' (unchanged)' if already else ''))
    print('page 2 bytes delta: %+d' % (after_len - before_len))
    print('page 2 growth cap: abs(delta) < %d: %s'
          % (P2_GROWTH_LIMIT, abs(after_len - before_len) < P2_GROWTH_LIMIT))
    print('page 2 bytes outside the four sections: byte-identical%s'
          % (' (unchanged)' if already else ''))
    print('page 2 sha256 before: %s' % before_sha)
    print('page 2 sha256 after: %s%s' % (after_sha, ' (unchanged)' if already else ''))


# ------------------------------------------------------------------------------------------------ write
if APPLIED:
    print('page 1 already applied: nothing written')
    print('page 2 already applied: nothing written')
elif DRY:
    print('dry run: nothing written')
else:
    write_text(WRITE1, page1_after)
    write_text(WRITE2, page2_after)
    print('page 1 updated: %s' % WRITE1)
    print('page 2 updated: %s' % WRITE2)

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
    with open(WRITE2, 'rb') as f:
        assert f.read() == page2_after_bytes, 'page 2 did not write back byte for byte'
    assert sha256(open(WRITE1, 'rb').read()) == page1_after_sha
    assert sha256(open(WRITE2, 'rb').read()) == page2_after_sha
    assert os.path.getsize(WRITE1) == page1_after_len
    assert os.path.getsize(WRITE2) == page2_after_len

report_p1(counts1_before, counts1_after, APPLIED, page1_len, page1_after_len,
          page1_sha, page1_after_sha, page1_after)
report_p2(counts2_before, counts2_after, APPLIED, page2_len, page2_after_len,
          page2_sha, page2_after_sha, page2_after)
print('outside the nine target sections and five page-1 TOC links: byte-identical')
print('page 1 bytes: %d -> %d (%+d)' % (page1_len, page1_after_len, page1_delta))
print('page 2 bytes: %d -> %d (%+d)' % (page2_len, page2_after_len, page2_delta))
print('page 1 sha256: %s' % page1_after_sha)
print('page 2 sha256: %s' % page2_after_sha)
if APPLIED:
    print('second run: page 1 and page 2 byte-identical (nothing written)')
