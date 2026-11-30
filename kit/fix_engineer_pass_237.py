#!/usr/bin/env python3
"""Engineer, pass 237: the built closed and reopened activity rows, on pages 1 and 2.

The app built the closed and reopened events as Activity rows (pull request #2026,
app main 08c35d4ea): "sam closed this as not planned" (reason not_planned), "sam
closed this" (completed or no reason) and "sam reopened this" (never a reason), each
with its time right-aligned. A null actor reads "Someone closed this ..." or
"Someone reopened this". The Closed row in the facts shows only for a closed issue
with a date. The header meta line "closed 3 hours ago" and the not-planned glyph on
the state button are not built.

Page 1 (artifacts/engineer-designs.html) is patched in place, inside two sections:

  t3gap-issue-closed-date-detail  (Beta, label unchanged) the app-check sentence
                                  "the page draws no activity events (kept here as the
                                  target and marked Planned) and" becomes "the page
                                  draws the closed and reopened events as activity rows
                                  (#2026, built) and", and the caption gains the pin.
  t3gap-issue-detail-closed       (Planned, label unchanged) the caption gains the
                                  closed/reopened update sentence and the pin.

Page 2 (artifacts/engineer-designs-2.html), inside one section:

  t3gap-issue-detail-reopened     the label Planned becomes Beta. The caption's
                                  opening becomes the Beta opening: the state goes
                                  back to Open and the Closed row in the facts goes
                                  away, and a null actor reads "Someone reopened
                                  this". The rest of the caption is kept; the empty
                                  stale trailing marker "Pass 233 note." is removed.
                                  The caption gains the built sentence and the pin.
                                  The page-2 TOC link carries no Planned marker, so
                                  it is checked and left byte-identical.

The pin "Pass 237 (app origin/main bf6c67c97)" occurs twice on page 1 (once per
edited caption) and once on page 2. A second run prints "already applied" and writes
nothing. Every change is an exact string replacement inside the three sections: all
bytes outside them, and every newline, stay unchanged. Page 1 is asserted to grow by
less than 1,500 bytes and page 2 by less than 1,500 bytes.

--out-page1 PATH and --out-page2 PATH read and write those copies instead of the
artifacts; passing both leaves the artifacts untouched. --dry-run exercises every
assertion and writes nothing at all.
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

PIN = 'Pass 237 (app origin/main bf6c67c97)'
BUILT = 'Built in pull request #2026 (app main 08c35d4ea).'

CLOSED_DATE = 't3gap-issue-closed-date-detail'
DETAIL_CLOSED = 't3gap-issue-detail-closed'
REOPENED = 't3gap-issue-detail-reopened'
P1_SECTIONS = (CLOSED_DATE, DETAIL_CLOSED)
P2_SECTIONS = (REOPENED,)
EXPECTED_P1_SECTIONS = 1733
EXPECTED_P2_SECTIONS = 16
EXPECTED_OUTSIDE_P1 = EXPECTED_P1_SECTIONS - len(P1_SECTIONS)
EXPECTED_OUTSIDE_P2 = EXPECTED_P2_SECTIONS - len(P2_SECTIONS)
GROWTH_LIMIT = 1500
PAGE1_LIMIT = 16_777_216
PAGE2_LIMIT = 1_000_000

LABEL_PLANNED = '<span class="sbb-label">Planned</span>'
LABEL_BETA = '<span class="sbb-label">Beta</span>'
LABELS_RE = re.compile(r'<span class="sbb-label">([^<]*)</span>')

# Page 1, t3gap-issue-closed-date-detail.
PHRASE_OLD = ('the page draws no activity events (kept here as the target and marked '
              'Planned) and')
PHRASE_NEW = ('the page draws the closed and reopened events as activity rows (#2026, '
              'built) and')

# Page 1, t3gap-issue-detail-closed.
UPDATE = ('Update (pass 237): the activity rows for closed and reopened are built '
          '(#2026): “sam closed this as not planned”, “Someone closed this” when no '
          'actor is named, the time right-aligned. The header line “closed 3 hours '
          'ago” and the not-planned glyph on the state button stay Planned. '
          + PIN + '.')

# Page 2, t3gap-issue-detail-reopened.
CAP_START_OLD = ('Planned. When a closed issue is reopened, the activity shows who '
                 'reopened it and when, in the same row style as “closed this”. The '
                 'state goes back to Open and the “closed” line in the header goes '
                 'away.')
CAP_START_NEW = ('Beta. When a closed issue is reopened, the activity shows who '
                 'reopened it and when, in the same row style as “closed this”. The '
                 'state goes back to Open and the Closed row in the facts goes away. '
                 'When the tracker names no actor the row reads “Someone reopened '
                 'this”.')
STALE = ' Pass 233 note.'
STALE_TEXT = 'Pass 233 note.'

# Sanity checks on the strings built above.
assert PIN == 'Pass 237 (app origin/main bf6c67c97)'
assert BUILT == 'Built in pull request #2026 (app main 08c35d4ea).'
assert PHRASE_NEW != PHRASE_OLD
assert PHRASE_OLD.endswith(') and') and PHRASE_NEW.endswith(') and')
assert UPDATE.startswith('Update (pass 237): ')
assert UPDATE.endswith(PIN + '.') and UPDATE.count(PIN) == 1
assert CAP_START_OLD.startswith('Planned. When a closed issue is reopened')
assert CAP_START_NEW.startswith('Beta. When a closed issue is reopened')
assert CAP_START_NEW.endswith('“Someone reopened this”.')
assert '“closed” line in the header' in CAP_START_OLD
assert '“closed” line in the header' not in CAP_START_NEW
assert 'Closed row in the facts' in CAP_START_NEW
assert STALE == ' ' + STALE_TEXT
assert '“' in UPDATE and '”' in UPDATE


def arg(name):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else None


OUT1 = arg('--out-page1')
OUT2 = arg('--out-page2')
DRY = '--dry-run' in sys.argv
READ1 = os.path.abspath(OUT1) if OUT1 else PAGE1
READ2 = os.path.abspath(OUT2) if OUT2 else PAGE2
assert os.path.exists(READ1), READ1
assert os.path.exists(READ2), READ2
assert os.path.realpath(READ1) != os.path.realpath(READ2), (
    'page 1 and page 2 must not be the same file')
WRITE1 = None if DRY else READ1
WRITE2 = None if DRY else READ2


def read_text(path):
    with open(path, encoding='utf-8', newline='') as f:
        return f.read()


def load(path):
    text = read_text(path)
    data = text.encode('utf-8')
    with open(path, 'rb') as f:
        assert f.read() == data, ('read did not round-trip', path)
    return text, data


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


def heading_labels(sec, sid):
    h2_end = sec.index('</h2>') + len('</h2>')
    assert sec.count('<h2>', 0, h2_end) == 1, (sid, 'h2 count')
    labels = LABELS_RE.findall(sec[:h2_end])
    assert len(labels) == 1, (sid, 'heading label count', labels)
    return labels


def caption_of(sec, sid):
    h2_end = sec.index('</h2>') + len('</h2>')
    assert sec.count('<h2>', 0, h2_end) == 1, (sid, 'h2 count')
    assert sec[h2_end:h2_end + 3] == '<p>', (sid, 'caption is not the first paragraph')
    p_end = sec.index('</p>', h2_end)
    cap = sec[h2_end + len('<p>'):p_end]
    assert cap, (sid, 'empty caption')
    assert '<' not in cap and '>' not in cap, (sid, 'caption has markup')
    return cap


def set_caption(sec, sid, old_cap, new_cap):
    old = '<p>%s</p>' % old_cap
    assert sec.count(old) == 1, (sid, 'old caption count', sec.count(old))
    out = sec.replace(old, '<p>%s</p>' % new_cap, 1)
    assert out.count('<p>%s</p>' % new_cap) == 1, (sid, 'new caption count')
    assert out.count(old) == 0, (sid, 'old caption remains')
    return out


NAV_RE = re.compile(r'<nav class="toc".*?</nav>', re.S)


def nav_of(text, page):
    m = NAV_RE.search(text)
    assert m, (page, 'no TOC')
    return m.group(0)


def toc_link(nav, sid):
    at = nav.index('href="#%s"' % sid)
    start = nav.rfind('<a ', 0, at)
    end = nav.index('</a>', at) + len('</a>')
    link = nav[start:end]
    assert link.startswith('<a href="#%s">' % sid), (sid, link)
    return link


# ------------------------------------------------------------------------------------------------ verify sections
def verify_p1_closed_date(sec):
    sid = CLOSED_DATE
    assert sec.startswith('<section id="%s">' % sid), sid
    assert sec.endswith('</section>'), sid
    assert heading_labels(sec, sid) == ['Beta'], (sid, heading_labels(sec, sid))
    assert sec.count(LABEL_BETA) == 1, (sid, 'Beta label count')
    assert sec.count(LABEL_PLANNED) == 0, (sid, 'Planned heading label')
    cap = caption_of(sec, sid)
    assert cap.count(PHRASE_OLD) == 0, (sid, 'old phrase remains')
    assert cap.count(PHRASE_NEW) == 1, (sid, 'new phrase count', cap.count(PHRASE_NEW))
    assert cap.count(PIN) == 1, (sid, 'pin count in caption', cap.count(PIN))
    assert cap.endswith(' ' + PIN + '.'), (sid, 'caption does not end with the pin')
    assert sec.count(PIN) == 1, (sid, 'pin count in section', sec.count(PIN))
    assert sec.count(PHRASE_NEW) == 1, (sid, 'new phrase count in section')
    assert sec.count(BUILT) == 0, (sid, 'built sentence belongs to page 2')
    assert imbalance(sec) == (0, 0), (sid, 'section is unbalanced', imbalance(sec))


def verify_p1_detail_closed(sec):
    sid = DETAIL_CLOSED
    assert sec.startswith('<section id="%s">' % sid), sid
    assert sec.endswith('</section>'), sid
    assert heading_labels(sec, sid) == ['Planned'], (sid, 'label must stay Planned')
    assert sec.count(LABEL_PLANNED) == 1, (sid, 'Planned label count')
    assert sec.count(LABEL_BETA) == 0, (sid, 'Beta label count')
    cap = caption_of(sec, sid)
    assert cap.count(UPDATE) == 1, (sid, 'update sentence count', cap.count(UPDATE))
    assert cap.count(PIN) == 1, (sid, 'pin count in caption', cap.count(PIN))
    assert cap.endswith(' ' + UPDATE), (sid, 'caption does not end with the update')
    assert sec.count(PIN) == 1, (sid, 'pin count in section', sec.count(PIN))
    assert sec.count(UPDATE) == 1, (sid, 'update count in section')
    assert sec.count(BUILT) == 0, (sid, 'built sentence belongs to page 2')
    assert imbalance(sec) == (0, 0), (sid, 'section is unbalanced', imbalance(sec))


def verify_p2_reopened(sec):
    sid = REOPENED
    assert sec.startswith('<section id="%s">' % sid), sid
    assert sec.endswith('</section>'), sid
    assert heading_labels(sec, sid) == ['Beta'], (sid, heading_labels(sec, sid))
    assert sec.count(LABEL_BETA) == 1, (sid, 'Beta label count')
    assert sec.count(LABEL_PLANNED) == 0, (sid, 'Planned heading label')
    cap = caption_of(sec, sid)
    assert cap.startswith(CAP_START_NEW), (sid, 'caption opening')
    assert cap.count(CAP_START_OLD) == 0, (sid, 'old caption opening remains')
    assert cap.count(CAP_START_NEW) == 1, (sid, 'new caption opening count')
    assert cap.count('Someone reopened this') == 1, (sid, 'Someone reopened this')
    assert cap.count(STALE_TEXT) == 0, (sid, 'stale marker remains')
    assert cap.count(BUILT) == 1, (sid, 'built sentence count', cap.count(BUILT))
    assert cap.count(PIN) == 1, (sid, 'pin count in caption', cap.count(PIN))
    assert cap.endswith(BUILT + ' ' + PIN + '.'), (sid, 'caption does not end with built + pin')
    assert sec.count(BUILT) == 1, (sid, 'built sentence count in section')
    assert sec.count(PIN) == 1, (sid, 'pin count in section', sec.count(PIN))
    assert imbalance(sec) == (0, 0), (sid, 'section is unbalanced', imbalance(sec))


# ------------------------------------------------------------------------------------------------ before state
def verify_page1_before(text):
    assert text.count(PIN) == 0, ('pin without applying', text.count(PIN))
    assert text.count(BUILT) == 0, ('built sentence without applying', text.count(BUILT))
    assert text.count(PHRASE_NEW) == 0, ('new phrase without applying', text.count(PHRASE_NEW))
    assert text.count(UPDATE) == 0, ('update without applying', text.count(UPDATE))
    secs = {sid: read_section(text, sid) for sid in P1_SECTIONS}
    assert heading_labels(secs[CLOSED_DATE], CLOSED_DATE) == ['Beta']
    assert heading_labels(secs[DETAIL_CLOSED], DETAIL_CLOSED) == ['Planned']
    cap_a = caption_of(secs[CLOSED_DATE], CLOSED_DATE)
    cap_b = caption_of(secs[DETAIL_CLOSED], DETAIL_CLOSED)
    # The exact substring is required. If it is missing, print the caption and stop
    # with a nonzero exit before any generic count assertion can hide it.
    if cap_a.count(PHRASE_OLD) != 1:
        print('caption of %s:' % CLOSED_DATE)
        print(cap_a)
        sys.exit(1)
    assert text.count(PHRASE_OLD) == 1, ('old phrase count', text.count(PHRASE_OLD))
    assert cap_a.count(PHRASE_OLD) == 1, ('old phrase not in the caption', cap_a.count(PHRASE_OLD))
    assert cap_a.count(PHRASE_NEW) == 0
    assert cap_b.count(UPDATE) == 0
    assert cap_b.count(PIN) == 0
    for sid, sec in secs.items():
        assert imbalance(sec) == (0, 0), (sid, 'section is unbalanced', imbalance(sec))
    return secs


def verify_page2_before(text):
    assert text.count(PIN) == 0, ('pin without applying', text.count(PIN))
    assert text.count(BUILT) == 0, ('built sentence without applying', text.count(BUILT))
    assert text.count(STALE_TEXT) == 1, ('stale marker count', text.count(STALE_TEXT))
    sec = read_section(text, REOPENED)
    assert heading_labels(sec, REOPENED) == ['Planned']
    cap = caption_of(sec, REOPENED)
    assert cap.count(CAP_START_OLD) == 1, ('old caption opening count', cap.count(CAP_START_OLD))
    assert cap.count(CAP_START_NEW) == 0
    assert cap.count('Someone reopened this') == 0
    assert cap.count(BUILT) == 0 and cap.count(PIN) == 0
    assert cap.endswith(STALE_TEXT), ('stale marker is not trailing', cap[-80:])
    assert imbalance(sec) == (0, 0), (REOPENED, 'section is unbalanced', imbalance(sec))
    return sec


def verify_page1_applied(text):
    assert text.count(PIN) == len(P1_SECTIONS), ('pin count', text.count(PIN))
    assert text.count(BUILT) == 0, ('built sentence on page 1', text.count(BUILT))
    assert text.count(PHRASE_OLD) == 0, ('old phrase remains', text.count(PHRASE_OLD))
    assert text.count(PHRASE_NEW) == 1, ('new phrase count', text.count(PHRASE_NEW))
    assert text.count(UPDATE) == 1, ('update count', text.count(UPDATE))
    secs = {sid: read_section(text, sid) for sid in P1_SECTIONS}
    verify_p1_closed_date(secs[CLOSED_DATE])
    verify_p1_detail_closed(secs[DETAIL_CLOSED])
    return secs


def verify_page2_applied(text):
    assert text.count(PIN) == len(P2_SECTIONS), ('pin count', text.count(PIN))
    assert text.count(BUILT) == 1, ('built sentence count', text.count(BUILT))
    assert text.count(STALE_TEXT) == 0, ('stale marker remains', text.count(STALE_TEXT))
    sec = read_section(text, REOPENED)
    verify_p2_reopened(sec)
    return sec


# ------------------------------------------------------------------------------------------------ measurements
def measure_page1(text):
    secs = {sid: read_section(text, sid) for sid in P1_SECTIONS}
    cap_a = caption_of(secs[CLOSED_DATE], CLOSED_DATE)
    cap_b = caption_of(secs[DETAIL_CLOSED], DETAIL_CLOSED)
    return {
        'sections': len(section_ids(text)),
        'pin': sum(sec.count(PIN) for sec in secs.values()),
        'phrase_old': cap_a.count(PHRASE_OLD),
        'phrase_new': cap_a.count(PHRASE_NEW),
        'update': cap_b.count(UPDATE),
        'beta_label': secs[CLOSED_DATE].count(LABEL_BETA),
        'planned_label': secs[DETAIL_CLOSED].count(LABEL_PLANNED),
        'built': sum(sec.count(BUILT) for sec in secs.values()),
    }


def measure_page2(text):
    sec = read_section(text, REOPENED)
    cap = caption_of(sec, REOPENED)
    return {
        'sections': len(section_ids(text)),
        'label_beta': sec.count(LABEL_BETA),
        'label_planned': sec.count(LABEL_PLANNED),
        'pin': sec.count(PIN),
        'built': sec.count(BUILT),
        'start_old': cap.count(CAP_START_OLD),
        'start_new': cap.count(CAP_START_NEW),
        'someone': cap.count('Someone reopened this'),
        'stale': cap.count(STALE_TEXT),
    }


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


# ------------------------------------------------------------------------------------------------ report
def report_page1(before_counts, after_counts, already, before_len, after_len,
                 before_sha, after_sha):
    print('page 1: %s' % READ1)
    print('page 1 sections: %d' % after_counts['sections'])
    print('page 1 sections edited: 2 (%s, %s)' % (CLOSED_DATE, DETAIL_CLOSED))
    if already:
        print('page 1 pin count: %d (already applied)' % after_counts['pin'])
        print('page 1 old activity phrase: %d (already applied)' % after_counts['phrase_old'])
        print('page 1 closed/reopened activity phrase: %d (already applied)'
              % after_counts['phrase_new'])
        print('page 1 Update (pass 237) sentence: %d (already applied)'
              % after_counts['update'])
    else:
        print('page 1 pin count: %d -> %d' % (before_counts['pin'], after_counts['pin']))
        print('page 1 old activity phrase: %d -> %d'
              % (before_counts['phrase_old'], after_counts['phrase_old']))
        print('page 1 closed/reopened activity phrase: %d -> %d'
              % (before_counts['phrase_new'], after_counts['phrase_new']))
        print('page 1 Update (pass 237) sentence: %d -> %d'
              % (before_counts['update'], after_counts['update']))
    print('page 1 headings: %s Beta, %s Planned (labels unchanged)'
          % (CLOSED_DATE, DETAIL_CLOSED))
    print('page 1 heading counts: Beta %d, Planned %d'
          % (after_counts['beta_label'], after_counts['planned_label']))
    print('page 1 bytes: %d -> %d' % (before_len, after_len))
    print('page 1 delta: %+d (cap: < %d, headroom %+d)'
          % (after_len - before_len, GROWTH_LIMIT,
             before_len + GROWTH_LIMIT - after_len))
    print('page 1 sections outside the edit: %d byte-identical'
          % EXPECTED_OUTSIDE_P1)
    print('page 1 sha256 before: %s' % before_sha)
    print('page 1 sha256 after: %s%s'
          % (after_sha, ' (unchanged)' if already else ''))


def report_page2(before_counts, after_counts, already, before_len, after_len,
                 before_sha, after_sha):
    print('page 2: %s' % READ2)
    print('page 2 sections: %d' % after_counts['sections'])
    print('page 2 sections edited: 1 (%s)' % REOPENED)
    if already:
        print('page 2 heading label: Beta (already applied)')
        print('page 2 old caption opening: %d (already applied)'
              % after_counts['start_old'])
        print('page 2 Beta caption opening: %d (already applied)'
              % after_counts['start_new'])
        print('page 2 "Someone reopened this": %d (already applied)'
              % after_counts['someone'])
        print('page 2 stale "Pass 233 note.": %d (already applied)'
              % after_counts['stale'])
        print('page 2 built sentence: %d (already applied)' % after_counts['built'])
        print('page 2 pin count: %d (already applied)' % after_counts['pin'])
    else:
        print('page 2 heading label: Planned -> Beta')
        print('page 2 old caption opening: %d -> %d'
              % (before_counts['start_old'], after_counts['start_old']))
        print('page 2 Beta caption opening: %d -> %d'
              % (before_counts['start_new'], after_counts['start_new']))
        print('page 2 "Someone reopened this": %d -> %d'
              % (before_counts['someone'], after_counts['someone']))
        print('page 2 stale "Pass 233 note.": %d -> %d (stale marker removed)'
              % (before_counts['stale'], after_counts['stale']))
        print('page 2 built sentence: %d -> %d'
              % (before_counts['built'], after_counts['built']))
        print('page 2 pin count: %d -> %d' % (before_counts['pin'], after_counts['pin']))
    print('page 2 TOC link Planned markers: 0 (link unchanged)')
    print('page 2 bytes: %d -> %d' % (before_len, after_len))
    print('page 2 delta: %+d (cap: < %d, headroom %+d)'
          % (after_len - before_len, GROWTH_LIMIT,
             before_len + GROWTH_LIMIT - after_len))
    print('page 2 sections outside the edit: %d byte-identical'
          % EXPECTED_OUTSIDE_P2)
    print('page 2 sha256 before: %s' % before_sha)
    print('page 2 sha256 after: %s%s'
          % (after_sha, ' (unchanged)' if already else ''))


# ------------------------------------------------------------------------------------------------ edits
def edit_p1_closed_date(sec):
    sid = CLOSED_DATE
    assert heading_labels(sec, sid) == ['Beta']
    cap = caption_of(sec, sid)
    if cap.count(PHRASE_OLD) != 1:
        print('caption of %s:' % sid)
        print(cap)
        sys.exit(1)
    cap_new = cap.replace(PHRASE_OLD, PHRASE_NEW, 1) + ' ' + PIN + '.'
    out = set_caption(sec, sid, cap, cap_new)
    verify_p1_closed_date(out)
    return out, cap, cap_new


def edit_p1_detail_closed(sec):
    sid = DETAIL_CLOSED
    assert heading_labels(sec, sid) == ['Planned'], (sid, 'label must stay Planned')
    cap = caption_of(sec, sid)
    assert cap.count(UPDATE) == 0, (sid, 'update already present')
    assert cap.count(PIN) == 0, (sid, 'pin already present')
    cap_new = cap + ' ' + UPDATE
    out = set_caption(sec, sid, cap, cap_new)
    verify_p1_detail_closed(out)
    return out, cap, cap_new


def edit_p2_reopened(sec):
    sid = REOPENED
    assert heading_labels(sec, sid) == ['Planned'], (sid, 'heading label')
    cap = caption_of(sec, sid)
    assert cap.count(CAP_START_OLD) == 1, (sid, 'old caption opening count')
    assert cap.count(CAP_START_NEW) == 0, (sid, 'new caption opening already present')
    cap_mid = cap.replace(CAP_START_OLD, CAP_START_NEW, 1)
    stale_removed = cap_mid.endswith(STALE)
    if stale_removed:
        cap_mid = cap_mid[:-len(STALE)]
    # A "Pass 233 note." that is not trailing is not this stale marker; keep it.
    cap_new = cap_mid + ' ' + BUILT + ' ' + PIN + '.'
    out = sub1(sec, LABEL_PLANNED, LABEL_BETA, 'heading label')
    out = set_caption(out, sid, cap, cap_new)
    verify_p2_reopened(out)
    return out, cap, cap_new, stale_removed


# ------------------------------------------------------------------------------------------------ read both pages
page1_before, page1_bytes = load(READ1)
page2_before, page2_bytes = load(READ2)
page1_len, page2_len = len(page1_bytes), len(page2_bytes)
page1_sha_before, page2_sha_before = sha256(page1_bytes), sha256(page2_bytes)

# Page 1 is the unwrapped artifact; page 2 carries the platform skeleton.
assert page1_before.startswith('<title>Orbyn Engineer Designs</title>'), 'not page 1'
assert not page1_before.startswith('<!doctype html>'), 'page 1 must not carry a skeleton'
assert page2_before.startswith('<!doctype html><html><head><meta charset=utf8>'), 'not page 2'
assert page2_before.endswith('\n\n</body></html>'), 'page 2 skeleton tail'
assert not page2_before.endswith('\n'), 'page 2 has a trailing newline after </html>'
assert page2_before.count('<!doctype html>') == 1, 'page 2 doctype count'
assert page2_before.count('</body></html>') == 1, 'page 2 close count'
assert page2_before.count('<title>Orbyn Engineer Designs 2</title>') == 1, 'page 2 title'

ids1_before = section_ids(page1_before)
ids2_before = section_ids(page2_before)
assert len(ids1_before) == EXPECTED_P1_SECTIONS, len(ids1_before)
assert len(ids2_before) == EXPECTED_P2_SECTIONS, len(ids2_before)
assert len(set(ids1_before)) == EXPECTED_P1_SECTIONS, 'page 1 section ids are not unique'
assert len(set(ids2_before)) == EXPECTED_P2_SECTIONS, 'page 2 section ids are not unique'
assert not (set(ids1_before) & set(ids2_before)), 'an id is on both pages'
assert page1_before.count('<section id=') == EXPECTED_P1_SECTIONS
assert page1_before.count('</section>') == EXPECTED_P1_SECTIONS
assert page2_before.count('<section id=') == EXPECTED_P2_SECTIONS
assert page2_before.count('</section>') == EXPECTED_P2_SECTIONS
for sid in P1_SECTIONS:
    assert ids1_before.count(sid) == 1, (sid, 'page 1 section count')
    assert sid not in ids2_before, (sid, 'page 1 id on page 2')
for sid in P2_SECTIONS:
    assert ids2_before.count(sid) == 1, (sid, 'page 2 section count')
    assert sid not in ids1_before, (sid, 'page 2 id on page 1')
assert page1_len < PAGE1_LIMIT, (page1_len, PAGE1_LIMIT)
assert page2_len < PAGE2_LIMIT, (page2_len, PAGE2_LIMIT)
assert imbalance(page2_before) == (0, 0), ('page 2 is unbalanced', imbalance(page2_before))

# The two page-1 TOC links exist and are not changed: the closed-date frame is Beta,
# and the detail-closed frame stays Planned, so its "(Planned)" text stays.
nav1_before = nav_of(page1_before, 'page 1')
TOC1_CLOSED_DATE = '<a href="#%s">Issue: closed date</a>' % CLOSED_DATE
TOC1_DETAIL_CLOSED = ('<a href="#%s">Issue: closed as not planned (Planned)</a>'
                      % DETAIL_CLOSED)
assert nav1_before.count(TOC1_CLOSED_DATE) == 1, 'closed-date TOC link'
assert nav1_before.count(TOC1_DETAIL_CLOSED) == 1, 'detail-closed TOC link'
assert 'Planned' not in TOC1_CLOSED_DATE

# The page-2 TOC link for the reopened frame carries no Planned marker. There is
# nothing to update; the link is asserted and must stay byte-identical.
nav2_before = nav_of(page2_before, 'page 2')
TOC2_PLAIN = '<a href="#%s">Issue: closed, then reopened</a>' % REOPENED
TOC2_MARKED = '<a href="#%s">Issue: closed, then reopened (Planned)</a>' % REOPENED
assert nav2_before.count(TOC2_PLAIN) == 1, 'reopened TOC link'
assert nav2_before.count(TOC2_MARKED) == 0, 'reopened TOC link carries a Planned marker'
assert 'Planned' not in toc_link(nav2_before, REOPENED), 'reopened TOC link carries Planned'

P1_APPLIED = PIN in page1_before
P2_APPLIED = PIN in page2_before

if P1_APPLIED:
    page1_sections_before = verify_page1_applied(page1_before)
else:
    page1_sections_before = verify_page1_before(page1_before)
if P2_APPLIED:
    page2_section_before = verify_page2_applied(page2_before)
else:
    page2_section_before = verify_page2_before(page2_before)

# ------------------------------------------------------------------------------------------------ already applied
if P1_APPLIED and P2_APPLIED:
    with open(READ1, 'rb') as f:
        assert f.read() == page1_bytes, 'page 1 changed on a re-run'
    with open(READ2, 'rb') as f:
        assert f.read() == page2_bytes, 'page 2 changed on a re-run'
    assert os.path.getsize(READ1) == page1_len, 'page 1 size changed on a re-run'
    assert os.path.getsize(READ2) == page2_len, 'page 2 size changed on a re-run'
    assert nav_of(page1_before, 'page 1') == nav1_before
    assert nav_of(page2_before, 'page 2') == nav2_before
    counts1 = measure_page1(page1_before)
    counts2 = measure_page2(page2_before)
    assert counts1['sections'] == EXPECTED_P1_SECTIONS
    assert counts1['pin'] == len(P1_SECTIONS)
    assert counts1['phrase_old'] == 0 and counts1['phrase_new'] == 1
    assert counts1['update'] == 1
    assert counts1['beta_label'] == 1 and counts1['planned_label'] == 1
    assert counts1['built'] == 0
    assert counts2['sections'] == EXPECTED_P2_SECTIONS
    assert counts2['label_beta'] == 1 and counts2['label_planned'] == 0
    assert counts2['pin'] == 1 and counts2['built'] == 1
    assert counts2['start_old'] == 0 and counts2['start_new'] == 1
    assert counts2['someone'] == 1 and counts2['stale'] == 0
    print('already applied')
    report_page1(counts1, counts1, True, page1_len, page1_len, page1_sha_before,
                 page1_sha_before)
    report_page2(counts2, counts2, True, page2_len, page2_len, page2_sha_before,
                 page2_sha_before)
    print('second run: page 1 and page 2 byte-identical (nothing written)')
    sys.exit(0)

if P1_APPLIED:
    print('page 1 already applied: nothing written')
if P2_APPLIED:
    print('page 2 already applied: nothing written')

# ------------------------------------------------------------------------------------------------ page 1 edits
counts1_before = measure_page1(page1_before)
assert counts1_before == {
    'sections': EXPECTED_P1_SECTIONS,
    'pin': 2 if P1_APPLIED else 0,
    'phrase_old': 0 if P1_APPLIED else 1,
    'phrase_new': 1 if P1_APPLIED else 0,
    'update': 1 if P1_APPLIED else 0,
    'beta_label': 1,
    'planned_label': 1,
    'built': 0,
}, counts1_before

if not P1_APPLIED:
    old1 = {sid: page1_sections_before[sid] for sid in P1_SECTIONS}
    new1, cap1_old, cap1_new = {}, {}, {}
    new1[CLOSED_DATE], cap1_old[CLOSED_DATE], cap1_new[CLOSED_DATE] = (
        edit_p1_closed_date(old1[CLOSED_DATE]))
    new1[DETAIL_CLOSED], cap1_old[DETAIL_CLOSED], cap1_new[DETAIL_CLOSED] = (
        edit_p1_detail_closed(old1[DETAIL_CLOSED]))

    # Each edited section reverses exactly: nothing else inside it moved.
    for sid in P1_SECTIONS:
        rev = set_caption(new1[sid], sid, cap1_new[sid], cap1_old[sid])
        assert rev == old1[sid], (sid, 'section changed beyond the exact replacements')

    page1_after = page1_before
    for sid in P1_SECTIONS:
        page1_after = sub1(page1_after, old1[sid], new1[sid], 'page 1 ' + sid)
    assert page1_after != page1_before
    assert section_ids(page1_after) == ids1_before, 'page 1 section ids or order changed'
    assert page1_after.count('<section id=') == EXPECTED_P1_SECTIONS
    assert page1_after.count('</section>') == EXPECTED_P1_SECTIONS
    assert page1_after.count(PIN) == len(P1_SECTIONS), page1_after.count(PIN)
    assert page1_after.count(BUILT) == 0, page1_after.count(BUILT)
    assert page1_after.count(PHRASE_OLD) == 0
    assert page1_after.count(PHRASE_NEW) == 1
    assert page1_after.count(UPDATE) == 1
    assert page1_after.count(LABEL_PLANNED) == page1_before.count(LABEL_PLANNED), (
        'Planned heading labels changed')
    assert page1_after.count(LABEL_BETA) == page1_before.count(LABEL_BETA), (
        'Beta heading labels changed')
    assert nav_of(page1_after, 'page 1') == nav1_before, 'page 1 TOC changed'

    # Nothing outside the two page-1 sections moved: the three outside chunks are
    # equal, and reversing the section replacements restores the input byte for byte.
    assert outside_chunks(page1_after, new1) == outside_chunks(page1_before, old1), (
        'bytes outside the two page-1 sections changed')
    reverted1 = page1_after
    for sid in P1_SECTIONS:
        reverted1 = sub1(reverted1, new1[sid], old1[sid], 'reverse page 1 ' + sid)
    assert reverted1 == page1_before, 'page 1 changed outside the two sections'
    assert page1_before.count('\n') == page1_after.count('\n'), 'page 1 newline count changed'
    assert page1_before.count('\r') == page1_after.count('\r'), (
        'page 1 carriage-return count changed')
    assert page1_before.endswith('\n') == page1_after.endswith('\n'), (
        'page 1 trailing newline changed')
    for sid in P1_SECTIONS:
        if sid == CLOSED_DATE:
            verify_p1_closed_date(new1[sid])
        else:
            verify_p1_detail_closed(new1[sid])

    page1_after_bytes = page1_after.encode('utf-8')
    page1_after_len = len(page1_after_bytes)
    expected_delta1 = sum(len(new1[sid].encode('utf-8')) - len(old1[sid].encode('utf-8'))
                          for sid in P1_SECTIONS)
    assert page1_after_len - page1_len == expected_delta1, (
        page1_after_len - page1_len, expected_delta1)
    counts1_after = measure_page1(page1_after)
    assert counts1_after == {
        'sections': EXPECTED_P1_SECTIONS,
        'pin': 2,
        'phrase_old': 0,
        'phrase_new': 1,
        'update': 1,
        'beta_label': 1,
        'planned_label': 1,
        'built': 0,
    }, counts1_after
else:
    page1_after = page1_before
    page1_after_bytes = page1_bytes
    page1_after_len = page1_len
    counts1_after = counts1_before

page1_delta = page1_after_len - page1_len
assert 0 <= page1_delta < GROWTH_LIMIT, ('page 1 growth', page1_delta, GROWTH_LIMIT)
assert page1_after_len < PAGE1_LIMIT, (page1_after_len, PAGE1_LIMIT)
page1_sha_after = sha256(page1_after_bytes)

# ------------------------------------------------------------------------------------------------ page 2 edits
counts2_before = measure_page2(page2_before)
assert counts2_before == {
    'sections': EXPECTED_P2_SECTIONS,
    'label_beta': 1 if P2_APPLIED else 0,
    'label_planned': 0 if P2_APPLIED else 1,
    'pin': 1 if P2_APPLIED else 0,
    'built': 1 if P2_APPLIED else 0,
    'start_old': 0 if P2_APPLIED else 1,
    'start_new': 1 if P2_APPLIED else 0,
    'someone': 1 if P2_APPLIED else 0,
    'stale': 0 if P2_APPLIED else 1,
}, counts2_before

if not P2_APPLIED:
    old2 = page2_section_before
    new2, cap2_old, cap2_new, stale_removed = edit_p2_reopened(old2)

    # The section reverses exactly: the label and the whole caption are the only edits.
    rev2 = set_caption(new2, REOPENED, cap2_new, cap2_old)
    rev2 = sub1(rev2, LABEL_BETA, LABEL_PLANNED, 'reverse page 2 label')
    assert rev2 == old2, 'page 2 section changed beyond the label and the caption'

    page2_after = sub1(page2_before, old2, new2, 'page 2 ' + REOPENED)
    assert page2_after != page2_before
    assert section_ids(page2_after) == ids2_before, 'page 2 section ids or order changed'
    assert page2_after.count('<section id=') == EXPECTED_P2_SECTIONS
    assert page2_after.count('</section>') == EXPECTED_P2_SECTIONS
    assert page2_after.count(PIN) == 1, page2_after.count(PIN)
    assert page2_after.count(BUILT) == 1, page2_after.count(BUILT)
    assert page2_after.count(STALE_TEXT) == 0, page2_after.count(STALE_TEXT)
    assert page2_after.count(LABEL_PLANNED) == page2_before.count(LABEL_PLANNED) - 1, (
        'Planned heading labels changed beyond the frame')
    assert page2_after.count(LABEL_BETA) == page2_before.count(LABEL_BETA) + 1, (
        'Beta heading labels changed beyond the frame')
    assert nav_of(page2_after, 'page 2') == nav2_before, 'page 2 TOC changed'
    assert toc_link(nav_of(page2_after, 'page 2'), REOPENED) == TOC2_PLAIN

    # Nothing outside the reopened section moved: the two outside chunks are equal,
    # and reversing the section edit restores the input byte for byte.
    assert outside_chunks(page2_after, {REOPENED: new2}) == (
        outside_chunks(page2_before, {REOPENED: old2})), (
        'bytes outside the page-2 section changed')
    reverted2 = sub1(page2_after, new2, old2, 'reverse page 2 ' + REOPENED)
    assert reverted2 == page2_before, 'page 2 changed outside the reopened section'
    assert page2_before.count('\n') == page2_after.count('\n'), 'page 2 newline count changed'
    assert page2_before.count('\r') == page2_after.count('\r'), (
        'page 2 carriage-return count changed')
    assert page2_before.endswith('\n') == page2_after.endswith('\n'), (
        'page 2 trailing newline changed')
    verify_p2_reopened(new2)

    page2_after_bytes = page2_after.encode('utf-8')
    page2_after_len = len(page2_after_bytes)
    expected_delta2 = len(new2.encode('utf-8')) - len(old2.encode('utf-8'))
    assert page2_after_len - page2_len == expected_delta2, (
        page2_after_len - page2_len, expected_delta2)
    counts2_after = measure_page2(page2_after)
    assert counts2_after == {
        'sections': EXPECTED_P2_SECTIONS,
        'label_beta': 1,
        'label_planned': 0,
        'pin': 1,
        'built': 1,
        'start_old': 0,
        'start_new': 1,
        'someone': 1,
        'stale': 0,
    }, counts2_after
    assert stale_removed, 'the trailing stale "Pass 233 note." was not removed'
else:
    page2_after = page2_before
    page2_after_bytes = page2_bytes
    page2_after_len = page2_len
    counts2_after = counts2_before
    stale_removed = False

page2_delta = page2_after_len - page2_len
assert 0 <= page2_delta < GROWTH_LIMIT, ('page 2 growth', page2_delta, GROWTH_LIMIT)
assert page2_after_len < PAGE2_LIMIT, (page2_after_len, PAGE2_LIMIT)
assert imbalance(page2_after) == (0, 0), ('page 2 is unbalanced', imbalance(page2_after))
page2_sha_after = sha256(page2_after_bytes)

# ------------------------------------------------------------------------------------------------ write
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
    assert sha256(open(WRITE1, 'rb').read()) == page1_sha_after
    assert sha256(open(WRITE2, 'rb').read()) == page2_sha_after
    assert os.path.getsize(WRITE1) == page1_after_len
    assert os.path.getsize(WRITE2) == page2_after_len

print('outside-the-edit check: page 1 %d sections, page 2 %d sections byte-identical'
      % (EXPECTED_OUTSIDE_P1, EXPECTED_OUTSIDE_P2))
report_page1(counts1_before, counts1_after, P1_APPLIED, page1_len, page1_after_len,
             page1_sha_before, page1_sha_after)
report_page2(counts2_before, counts2_after, P2_APPLIED, page2_len, page2_after_len,
             page2_sha_before, page2_sha_after)
