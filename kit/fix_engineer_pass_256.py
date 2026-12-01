#!/usr/bin/env python3
"""Engineer, pass 256: sixteen built text-generator, command-block and Issue frames leave Planned for Beta.

App origin/main is ad0229f5d. The pin "Pass 256 (app origin/main ad0229f5d)" is appended once to
each changed caption.

Page 1 (artifacts/engineer-designs.html), sixteen sections:

  textgen-list, textgen-default, textgen-picker, textgen-picker-chosen, textgen-no-models,
  textgen-empty, textgen-loading, textgen-error, textgen-save-refused,
  textgen-project-inherited, textgen-project-own, textgen-project-picker,
  textgen-project-cleared

                      each h2 label span "Planned" becomes "Beta". The caption opens
                      "Beta. Built in the app (Settings › Threads,
                      web/src/features/settings/pages/TextGenerators.tsx, tested in
                      TextGenerators.test.tsx)." instead of the long "Planned, not built: the
                      route is in (Eng 4) ..." first sentence; the rest of each caption is
                      unchanged. The page-1 TOC links for the thirteen drop their trailing
                      " (Planned)" from the link text only.

  block-run-new-tab, block-run-new-tab-off

                      each h2 label becomes Beta. block-run-new-tab's opening "Planned, not
                      built. docs/command-blocks.md lists “Run again in a new tab” ..." becomes
                      "Beta. Built in the app (BlockCard.tsx, tested in CommandBlocks.test.tsx
                      “run again in a new tab”).". block-run-new-tab-off opens "Planned, not
                      built. When the row is off."; the differing opening is printed, and only
                      its "Planned, not built." first sentence is replaced with the same Beta
                      sentence, leaving "When the row is off." and the rest. Its stage also loses its one
                      Planned pill, the pill beside "Run again in a new tab"; exactly one is
                      asserted in the stage before it is removed. Neither TOC link carries a
                      marker; both are printed and left unchanged.

  issue-create-template-error

                      h2 label becomes Beta. The caption's first sentence "Planned design."
                      becomes "Beta. Built in the app (IssueCreate.tsx, tested in
                      IssueCreate.test.tsx)." and "Today the dialog reads the templates"
                      becomes "Before this was built the dialog read the templates". Its TOC
                      link drops " (Planned)".

Not touched: textgen-narrow and textgen-project-own-narrow (the layout is not asserted by a
test), and block-run-new-tab-failed and issue-write-reactions (their features are not both built
and tested). No title or picture changes; the only pill edit is block-run-new-tab-off's stage
Planned pill. No caption text besides the listed replacements changes.

The sixteen target sections change by -71, -52, +36 and +108 bytes (the thirteen textgen, the
two blocks, the Issue), -831 in all; the fourteen page-1 TOC links drop 140 bytes. Page 1 is
therefore 971 bytes smaller net, well inside 3,000. Page 2 (artifacts/engineer-designs-2.html) is
read only and stays byte-identical: its 29 sections are checked for balance and size, and its
sha256 is printed before and after.

--out-page1 PATH / --out-page2 PATH read those copies instead of the artifacts. Page 1 is
written to --out-page1 when given, or to the artifact; page 2 is never written. --dry-run
exercises every assertion and writes nothing at all. A second run prints "already applied" and
writes nothing. If an exact string is missing, the caption is printed and the script exits 1
without writing.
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

PIN = 'Pass 256 (app origin/main ad0229f5d)'
PIN_SENTENCE = ' ' + PIN + '.'

TEXTGEN_OLD = (
    'Planned, not built: the route is in (Eng 4), the web page is not (Eng 1 '
    'builds it after this frame): no client, page or Settings entry for it '
    'exists in web/src today, and the Settings list in SettingsPage.tsx has no '
    'Text generators entry.'
)
TEXTGEN_NEW = (
    'Beta. Built in the app (Settings \u203a Threads, '
    'web/src/features/settings/pages/TextGenerators.tsx, tested in '
    'TextGenerators.test.tsx).'
)
TEXTGEN_TAIL = (
    ' So no nav entry is drawn: the group sits on the Threads page, under the '
    'Title model row it comes before in the order the service resolves (a '
    'choice per engine, then Title model, then the engine\u2019s small model, '
    'then the thread\u2019s model); whether it becomes a page of its own is a '
    'question for Eng 1.'
)

BLOCK_MAIN_OLD = (
    'Planned, not built. docs/command-blocks.md lists \u201cRun again in a new '
    'tab\u201d as not in this version and says nothing more about it, so this '
    'frame is a proposal that Engineering 1 rules on.'
)
BLOCK_NEW = (
    'Beta. Built in the app (BlockCard.tsx, tested in CommandBlocks.test.tsx '
    '\u201crun again in a new tab\u201d).'
)
BLOCK_OFF_OLD = 'Planned, not built.'
BLOCK_OFF_SENTENCE = 'Planned, not built. When the row is off.'
BLOCK_OFF_TAIL = 'Run again in a new tab is off in the same cases as Run again'

BLOCK_OFF_PILL = (
    '<span class="st planned" style="margin-left:auto"><i class="sd"></i>'
    'Planned</span>'
)
BLOCK_OFF_MENU_OLD = (
    'Run again in a new tab' + BLOCK_OFF_PILL
    + '</div><div class="msep"></div>'
)
BLOCK_OFF_MENU_NEW = 'Run again in a new tab</div><div class="msep"></div>'

ISSUE_OPEN_OLD = 'Planned design.'
ISSUE_OPEN_NEW = (
    'Beta. Built in the app (IssueCreate.tsx, tested in '
    'IssueCreate.test.tsx).'
)
ISSUE_TODAY_OLD = 'Today the dialog reads the templates'
ISSUE_TODAY_NEW = 'Before this was built the dialog read the templates'
ISSUE_TAIL = (
    ' while it is open and, when that read fails, draws no Template field and '
    'says nothing'
)

LABEL_PLANNED = '<span class="sbb-label">Planned</span>'
LABEL_BETA = '<span class="sbb-label">Beta</span>'
TOC_SUFFIX = ' (Planned)'

TEXTGEN_SIDS = (
    'textgen-list',
    'textgen-default',
    'textgen-picker',
    'textgen-picker-chosen',
    'textgen-no-models',
    'textgen-empty',
    'textgen-loading',
    'textgen-error',
    'textgen-save-refused',
    'textgen-project-inherited',
    'textgen-project-own',
    'textgen-project-picker',
    'textgen-project-cleared',
)
BLOCK_MAIN = 'block-run-new-tab'
BLOCK_OFF = 'block-run-new-tab-off'
BLOCK_SIDS = (BLOCK_MAIN, BLOCK_OFF)
ISSUE = 'issue-create-template-error'
P1_SIDS = TEXTGEN_SIDS + BLOCK_SIDS + (ISSUE,)
TOC_WITH_MARKER = TEXTGEN_SIDS + (ISSUE,)
TOC_WITHOUT_MARKER = BLOCK_SIDS

# Real section counts in the two artifacts, asserted before anything is edited.
EXPECTED_P1_SECTIONS = 1733
EXPECTED_P2_SECTIONS = 29
P1_SECTION_DELTAS = {
    **{sid: -71 for sid in TEXTGEN_SIDS},
    BLOCK_MAIN: -52,
    BLOCK_OFF: 36,
    ISSUE: 108,
}
P1_SECTION_NET = sum(P1_SECTION_DELTAS.values())
P1_TOC_NET = -10 * len(TOC_WITH_MARKER)
P1_NET = P1_SECTION_NET + P1_TOC_NET
GROWTH_LIMIT = 3_000
PAGE1_LIMIT = 16_777_216
PAGE2_LIMIT = 1_000_000

# Sanity checks on the strings and counts built above.
assert PIN == 'Pass 256 (app origin/main ad0229f5d)'
assert PIN.count('ad0229f5d') == 1 and PIN.endswith(')')
assert not PIN.endswith('.') and PIN.count('Pass') == 1
assert PIN.count('app origin/main') == 1
assert len(PIN.encode('utf-8')) == 36, len(PIN.encode('utf-8'))
assert PIN_SENTENCE == ' ' + PIN + '.'
assert PIN_SENTENCE.startswith(' ') and PIN_SENTENCE.endswith(PIN + '.')
assert PIN_SENTENCE.count(PIN) == 1
assert len(PIN_SENTENCE.encode('utf-8')) == 38, len(PIN_SENTENCE.encode('utf-8'))

assert TEXTGEN_OLD.startswith('Planned, not built: the route is in (Eng 4)')
assert TEXTGEN_OLD.endswith('has no Text generators entry.')
assert TEXTGEN_OLD.count('Text generators entry') == 1
assert TEXTGEN_OLD.count('\u2019') == 0 and TEXTGEN_OLD.count('\u201c') == 0
assert len(TEXTGEN_OLD.encode('utf-8')) == 238, len(TEXTGEN_OLD.encode('utf-8'))
assert TEXTGEN_NEW == (
    'Beta. Built in the app (Settings \u203a Threads, '
    'web/src/features/settings/pages/TextGenerators.tsx, tested in '
    'TextGenerators.test.tsx).'
)
assert TEXTGEN_NEW.startswith('Beta. Built in the app (Settings \u203a Threads')
assert TEXTGEN_NEW.endswith('TextGenerators.test.tsx).')
assert TEXTGEN_NEW.count('\u203a') == 1 and TEXTGEN_NEW.count('Planned') == 0
assert len(TEXTGEN_NEW.encode('utf-8')) == 133, len(TEXTGEN_NEW.encode('utf-8'))
assert len(TEXTGEN_NEW.encode('utf-8')) - len(TEXTGEN_OLD.encode('utf-8')) == -105
assert TEXTGEN_TAIL.startswith(' So no nav entry is drawn:')
assert TEXTGEN_TAIL.endswith('question for Eng 1.')
assert '\u2019' in TEXTGEN_TAIL and len(TEXTGEN_TAIL.encode('utf-8')) > 0

assert BLOCK_MAIN_OLD.startswith('Planned, not built. docs/command-blocks.md')
assert BLOCK_MAIN_OLD.endswith('Engineering 1 rules on.')
assert '\u201c' in BLOCK_MAIN_OLD and '\u201d' in BLOCK_MAIN_OLD
assert '"' not in BLOCK_MAIN_OLD
assert len(BLOCK_MAIN_OLD.encode('utf-8')) == 189, len(BLOCK_MAIN_OLD.encode('utf-8'))
assert BLOCK_NEW.startswith('Beta. Built in the app (BlockCard.tsx')
assert BLOCK_NEW.endswith('\u201crun again in a new tab\u201d).')
assert '\u201c' in BLOCK_NEW and '\u201d' in BLOCK_NEW and '"' not in BLOCK_NEW
assert BLOCK_NEW.count('Planned') == 0
assert len(BLOCK_NEW.encode('utf-8')) == 102, len(BLOCK_NEW.encode('utf-8'))
assert len(BLOCK_NEW.encode('utf-8')) - len(BLOCK_MAIN_OLD.encode('utf-8')) == -87
assert BLOCK_OFF_OLD == 'Planned, not built.'
assert not BLOCK_OFF_OLD.endswith(' ') and BLOCK_OFF_OLD.count('Planned') == 1
assert len(BLOCK_OFF_OLD.encode('utf-8')) == 19
assert BLOCK_OFF_SENTENCE == 'Planned, not built. When the row is off.'
assert BLOCK_OFF_SENTENCE.startswith(BLOCK_OFF_OLD + ' ')
assert BLOCK_OFF_SENTENCE.endswith('When the row is off.')
assert BLOCK_OFF_TAIL.startswith('Run again in a new tab is off')
assert len(BLOCK_NEW.encode('utf-8')) - len(BLOCK_OFF_OLD.encode('utf-8')) == 83
assert BLOCK_OFF_PILL.count('Planned') == 1 and 'style="margin-left:auto"' in BLOCK_OFF_PILL
assert BLOCK_OFF_MENU_OLD.count(BLOCK_OFF_PILL) == 1
assert BLOCK_OFF_MENU_OLD.startswith('Run again in a new tab')
assert BLOCK_OFF_MENU_OLD.endswith('</div><div class="msep"></div>')
assert BLOCK_OFF_MENU_NEW == 'Run again in a new tab</div><div class="msep"></div>'
assert BLOCK_OFF_MENU_OLD.replace(BLOCK_OFF_PILL, '') == BLOCK_OFF_MENU_NEW
assert BLOCK_OFF_PILL not in BLOCK_OFF_MENU_NEW

assert ISSUE_OPEN_OLD == 'Planned design.'
assert len(ISSUE_OPEN_OLD.encode('utf-8')) == 15
assert ISSUE_OPEN_NEW.startswith('Beta. Built in the app (IssueCreate.tsx')
assert ISSUE_OPEN_NEW.endswith('IssueCreate.test.tsx).')
assert ISSUE_OPEN_NEW.count('Planned') == 0
assert len(ISSUE_OPEN_NEW.encode('utf-8')) == 73
assert len(ISSUE_OPEN_NEW.encode('utf-8')) - len(ISSUE_OPEN_OLD.encode('utf-8')) == 58
assert ISSUE_TODAY_OLD == 'Today the dialog reads the templates'
assert len(ISSUE_TODAY_OLD.encode('utf-8')) == 36
assert ISSUE_TODAY_NEW == 'Before this was built the dialog read the templates'
assert len(ISSUE_TODAY_NEW.encode('utf-8')) == 51
assert len(ISSUE_TODAY_NEW.encode('utf-8')) - len(ISSUE_TODAY_OLD.encode('utf-8')) == 15
assert ISSUE_TAIL.startswith(' while it is open')
assert 'Planned' not in ISSUE_OPEN_NEW + ISSUE_TODAY_NEW

assert LABEL_BETA == LABEL_PLANNED.replace('Planned', 'Beta')
assert TOC_SUFFIX == ' (Planned)'
assert len(TEXTGEN_SIDS) == 13 and len(set(TEXTGEN_SIDS)) == 13
assert TEXTGEN_SIDS[0] == 'textgen-list'
assert TEXTGEN_SIDS[-1] == 'textgen-project-cleared'
assert len(P1_SIDS) == 16 and len(set(P1_SIDS)) == 16
assert P1_SIDS[-3:] == BLOCK_SIDS + (ISSUE,)
assert TOC_WITH_MARKER == TEXTGEN_SIDS + (ISSUE,)
assert TOC_WITHOUT_MARKER == BLOCK_SIDS
assert not set(TEXTGEN_SIDS) & set(BLOCK_SIDS + (ISSUE,))
assert 'textgen-narrow' not in P1_SIDS
assert 'textgen-project-own-narrow' not in P1_SIDS
assert 'block-run-new-tab-failed' not in P1_SIDS
assert 'issue-write-reactions' not in P1_SIDS
assert P1_SECTION_DELTAS[BLOCK_MAIN] == -52
assert P1_SECTION_DELTAS[BLOCK_OFF] == 36
assert P1_SECTION_DELTAS[ISSUE] == 108
assert all(P1_SECTION_DELTAS[sid] == -71 for sid in TEXTGEN_SIDS)
assert P1_SECTION_NET == -831, P1_SECTION_NET
assert len(TOC_WITH_MARKER) == 14
assert P1_TOC_NET == -140, P1_TOC_NET
assert P1_NET == -971, P1_NET
assert abs(P1_NET) < GROWTH_LIMIT
assert EXPECTED_P1_SECTIONS == 1733 and EXPECTED_P2_SECTIONS == 29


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


def opening_old(sid):
    if sid in TEXTGEN_SIDS:
        return TEXTGEN_OLD
    if sid == BLOCK_MAIN:
        return BLOCK_MAIN_OLD
    if sid == BLOCK_OFF:
        return BLOCK_OFF_OLD
    if sid == ISSUE:
        return ISSUE_OPEN_OLD
    raise AssertionError(sid)


def opening_new(sid):
    if sid in TEXTGEN_SIDS:
        return TEXTGEN_NEW
    if sid in BLOCK_SIDS:
        return BLOCK_NEW
    if sid == ISSUE:
        return ISSUE_OPEN_NEW
    raise AssertionError(sid)


def before_counts(sid):
    if sid in TEXTGEN_SIDS:
        planned = 3
    elif sid == BLOCK_MAIN:
        planned = 2
    elif sid == BLOCK_OFF:
        planned = 3
    elif sid == ISSUE:
        planned = 2
    else:
        raise AssertionError(sid)
    return {
        'planned': planned,
        'label_planned': 1,
        'label_beta': 0,
        'pin': 0,
        'old_open': 1,
        'new_open': 0,
        'pill_off': 1 if sid == BLOCK_OFF else 0,
        'issue_today_old': 1 if sid == ISSUE else 0,
        'issue_today_new': 0,
    }


def after_counts(sid):
    if sid in TEXTGEN_SIDS:
        planned = 1
    elif sid in BLOCK_SIDS or sid == ISSUE:
        planned = 0
    else:
        raise AssertionError(sid)
    return {
        'planned': planned,
        'label_planned': 0,
        'label_beta': 1,
        'pin': 1,
        'old_open': 0,
        'new_open': 1,
        'pill_off': 0,
        'issue_today_old': 0,
        'issue_today_new': 1 if sid == ISSUE else 0,
    }


def measure_section(sec, sid):
    cap = caption_of(sec, sid)[2]
    return {
        'planned': sec.count('Planned'),
        'label_planned': sec.count(LABEL_PLANNED),
        'label_beta': sec.count(LABEL_BETA),
        'pin': sec.count(PIN),
        'old_open': cap.count(opening_old(sid)),
        'new_open': cap.count(opening_new(sid)),
        'pill_off': sec.count(BLOCK_OFF_PILL),
        'issue_today_old': cap.count(ISSUE_TODAY_OLD),
        'issue_today_new': cap.count(ISSUE_TODAY_NEW),
    }


def build_caption(cap, sid):
    if sid in TEXTGEN_SIDS:
        out = sub1(cap, TEXTGEN_OLD, TEXTGEN_NEW, 'caption textgen ' + sid)
    elif sid == BLOCK_MAIN:
        out = sub1(cap, BLOCK_MAIN_OLD, BLOCK_NEW, 'caption block ' + sid)
    elif sid == BLOCK_OFF:
        out = sub1(cap, BLOCK_OFF_OLD, BLOCK_NEW, 'caption block off ' + sid)
        assert out.startswith(BLOCK_NEW + ' When the row is off.'), sid
    elif sid == ISSUE:
        out = sub1(cap, ISSUE_OPEN_OLD, ISSUE_OPEN_NEW, 'caption issue opening ' + sid)
        out = sub1(out, ISSUE_TODAY_OLD, ISSUE_TODAY_NEW, 'caption issue today ' + sid)
    else:
        raise AssertionError(sid)
    assert out.count(PIN) == 0, sid
    # The textgen captions end with one space; replacing it with the pin's
    # leading space keeps exactly one space before the pin.
    out = out.rstrip(' ') + PIN_SENTENCE
    assert out.count(PIN) == 1 and out.endswith(PIN_SENTENCE), sid
    return out


def preflight_section(sec, sid):
    """Print the caption and stop before any write if an exact string is missing."""
    assert sec.startswith('<section id="%s">' % sid), sid
    assert sec.endswith('</section>'), sid
    assert sec.count('<section') == 1, (sid, 'nested section')
    assert sec.count('</section>') == 1, (sid, 'nested section close')
    _, _, cap = caption_of(sec, sid)

    n = sec.count(LABEL_PLANNED)
    if n != 1 or h2_label(sec, sid) != 'Planned':
        missing('page 1', sid, cap, 'Planned h2 label', LABEL_PLANNED, n)
    n = sec.count(LABEL_BETA)
    if n != 0:
        missing('page 1', sid, cap, 'Beta h2 label before the edit', 0, n)
    n = sec.count(PIN)
    if n != 0:
        missing('page 1', sid, cap, 'pin before the edit', 0, n)
    if cap.count(PIN) != 0:
        missing('page 1', sid, cap, 'pin in the caption before the edit', 0,
                cap.count(PIN))
    if not cap.rstrip(' ').endswith('.') or cap.endswith('  '):
        missing('page 1', sid, cap, 'caption ending',
                'a caption ending in "." with at most one trailing space', cap[-20:])

    if sid in TEXTGEN_SIDS:
        if not cap.startswith(TEXTGEN_OLD) or cap.count(TEXTGEN_OLD) != 1:
            missing('page 1', sid, cap, 'textgen opening', TEXTGEN_OLD,
                    cap.count(TEXTGEN_OLD))
        if cap.count(TEXTGEN_NEW) != 0:
            missing('page 1', sid, cap, 'new textgen opening before the edit', 0,
                    cap.count(TEXTGEN_NEW))
    elif sid == BLOCK_MAIN:
        if not cap.startswith(BLOCK_MAIN_OLD) or cap.count(BLOCK_MAIN_OLD) != 1:
            missing('page 1', sid, cap, 'block opening', BLOCK_MAIN_OLD,
                    cap.count(BLOCK_MAIN_OLD))
        if cap.count(BLOCK_NEW) != 0:
            missing('page 1', sid, cap, 'new block opening before the edit', 0,
                    cap.count(BLOCK_NEW))
    elif sid == BLOCK_OFF:
        if not cap.startswith(BLOCK_OFF_SENTENCE):
            missing('page 1', sid, cap, 'block-off opening', BLOCK_OFF_SENTENCE,
                    cap[:len(BLOCK_OFF_SENTENCE)])
        if cap.count(BLOCK_OFF_OLD) != 1:
            missing('page 1', sid, cap, 'block-off prefix', BLOCK_OFF_OLD,
                    cap.count(BLOCK_OFF_OLD))
        if cap.count(BLOCK_NEW) != 0:
            missing('page 1', sid, cap, 'new block-off opening before the edit', 0,
                    cap.count(BLOCK_NEW))
        stage = sec[sec.index('<div class="stage">'):]
        n = stage.count(BLOCK_OFF_PILL)
        if n != 1:
            missing('page 1', sid, cap, 'stage Planned pill', BLOCK_OFF_PILL, n)
        n = sec.count(BLOCK_OFF_MENU_OLD)
        if n != 1:
            missing('page 1', sid, cap, 'menu row around the Planned pill',
                    BLOCK_OFF_MENU_OLD, n)
        if sec.count(BLOCK_OFF_MENU_NEW) != 0:
            missing('page 1', sid, cap, 'menu row before the edit', 0,
                    sec.count(BLOCK_OFF_MENU_NEW))
    elif sid == ISSUE:
        if not cap.startswith(ISSUE_OPEN_OLD) or cap.count(ISSUE_OPEN_OLD) != 1:
            missing('page 1', sid, cap, 'Issue opening', ISSUE_OPEN_OLD,
                    cap.count(ISSUE_OPEN_OLD))
        if cap.count(ISSUE_TODAY_OLD) != 1:
            missing('page 1', sid, cap, 'Issue templates sentence', ISSUE_TODAY_OLD,
                    cap.count(ISSUE_TODAY_OLD))
        if cap.count(ISSUE_OPEN_NEW) != 0 or cap.count(ISSUE_TODAY_NEW) != 0:
            missing('page 1', sid, cap, 'new Issue sentences before the edit', 0,
                    cap.count(ISSUE_OPEN_NEW) + cap.count(ISSUE_TODAY_NEW))
    else:
        raise AssertionError(sid)

    if sid != ISSUE and cap.count(ISSUE_TODAY_NEW) != 0:
        missing('page 1', sid, cap, 'Issue sentence on another frame', 0,
                cap.count(ISSUE_TODAY_NEW))

    assert measure_section(sec, sid) == before_counts(sid), (
        sid, measure_section(sec, sid), before_counts(sid))
    assert imbalance(sec) == (0, 0), (sid, 'section is unbalanced', imbalance(sec))
    return cap, build_caption(cap, sid)


def verify_section(sec, sid):
    assert sec.startswith('<section id="%s">' % sid), sid
    assert sec.endswith('</section>'), sid
    assert sec.count('<section') == 1, (sid, 'nested section')
    assert sec.count('</section>') == 1, (sid, 'nested section close')
    assert h2_label(sec, sid) == 'Beta', sid
    assert sec.count(LABEL_PLANNED) == 0, (sid, 'Planned label remains')
    assert sec.count(LABEL_BETA) == 1, (sid, 'Beta label', sec.count(LABEL_BETA))

    _, _, cap = caption_of(sec, sid)
    assert cap.startswith(opening_new(sid)), (sid, 'caption opening')
    assert cap.count(opening_old(sid)) == 0, (sid, 'old opening remains')
    assert cap.count(opening_new(sid)) == 1, (sid, 'new opening', cap.count(opening_new(sid)))
    assert cap.count(PIN) == 1, (sid, 'pin', cap.count(PIN))
    assert cap.count(PIN_SENTENCE) == 1, (sid, 'pin sentence', cap.count(PIN_SENTENCE))
    assert cap.endswith(PIN_SENTENCE), (sid, 'caption does not end with the pin')
    assert sec.count(PIN) == 1, (sid, 'pin in the section', sec.count(PIN))

    if sid == BLOCK_OFF:
        assert sec.count(BLOCK_OFF_PILL) == 0, (sid, 'stage Planned pill remains')
        assert sec.count(BLOCK_OFF_MENU_OLD) == 0, (sid, 'old menu row remains')
        assert sec.count(BLOCK_OFF_MENU_NEW) == 1, (sid, 'new menu row',
                                                    sec.count(BLOCK_OFF_MENU_NEW))
    elif sid == ISSUE:
        assert cap.count(ISSUE_TODAY_OLD) == 0, (sid, 'old templates sentence remains')
        assert cap.count(ISSUE_TODAY_NEW) == 1, (sid, 'new templates sentence',
                                                cap.count(ISSUE_TODAY_NEW))
    else:
        assert cap.count(ISSUE_TODAY_OLD) == 0, (sid, 'Issue sentence on another frame')
        assert cap.count(ISSUE_TODAY_NEW) == 0, (sid, 'Issue sentence on another frame')

    assert measure_section(sec, sid) == after_counts(sid), (
        sid, measure_section(sec, sid), after_counts(sid))
    assert imbalance(sec) == (0, 0), (sid, 'section is unbalanced', imbalance(sec))


def edit_section(sec, sid):
    cap, cap_new = preflight_section(sec, sid)

    out = sub1(sec, LABEL_PLANNED, LABEL_BETA, 'label ' + sid)
    if sid == BLOCK_OFF:
        out = sub1(out, BLOCK_OFF_MENU_OLD, BLOCK_OFF_MENU_NEW, 'stage pill ' + sid)
    out = set_caption(out, sid, cap, cap_new)
    verify_section(out, sid)

    # Reversing the exact replacements restores the section byte for byte.
    rev = sub1(out, '<p>%s</p>' % cap_new, '<p>%s</p>' % cap,
               'reverse caption ' + sid)
    if sid == BLOCK_OFF:
        rev = sub1(rev, BLOCK_OFF_MENU_NEW, BLOCK_OFF_MENU_OLD,
                   'reverse stage pill ' + sid)
    rev = sub1(rev, LABEL_BETA, LABEL_PLANNED, 'reverse label ' + sid)
    assert rev == sec, (sid, 'section changed beyond the exact replacements')
    return out, cap, cap_new


def section_state(sec, sid):
    cap = caption_of(sec, sid)[2]
    if (h2_label(sec, sid) == 'Beta' and cap.startswith(opening_new(sid))
            and cap.count(PIN) == 1 and cap.endswith(PIN_SENTENCE)):
        return 'new'
    if (h2_label(sec, sid) == 'Planned' and cap.startswith(opening_old(sid))
            and cap.count(PIN) == 0):
        return 'old'
    missing('page 1', sid, cap, 'section state',
            'a fully planned or a fully applied section',
            'neither (label %s, pin %d)' % (h2_label(sec, sid), cap.count(PIN)))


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
assert ids1_before.count('textgen-narrow') == 1
assert ids1_before.count('textgen-project-own-narrow') == 1
assert ids1_before.count('block-run-new-tab-failed') == 1
assert ids1_before.count('issue-write-reactions') == 1
assert page1_before.count('Pass 256') in (0, 16), page1_before.count('Pass 256')
assert page1_before.count(PIN) in (0, 16), page1_before.count(PIN)
assert page2_before.count('Pass 256') == 0, page2_before.count('Pass 256')
assert page2_before.count(PIN) == 0, page2_before.count(PIN)
assert page1_len < PAGE1_LIMIT, (page1_len, PAGE1_LIMIT)
assert page2_len < PAGE2_LIMIT, (page2_len, PAGE2_LIMIT)
assert imbalance(page1_before) == (0, 0), ('page 1 is unbalanced', imbalance(page1_before))
assert imbalance(page2_before) == (0, 0), ('page 2 is unbalanced', imbalance(page2_before))

old = {sid: read_section(page1_before, sid) for sid in P1_SIDS}

# The TOC links exist once each. Fourteen carry the marker; the two block links
# carry none, so each is printed and left unchanged.
toc1_old = {}
for _sid in P1_SIDS:
    toc1_old[_sid] = toc_link(page1_before, _sid, 'page 1')
toc1_new = {sid: toc_dropped(link) for sid, link in toc1_old.items()}
assert sum(1 for sid in TOC_WITH_MARKER if toc1_new[sid] != toc1_old[sid]) in (0, 14)
assert all(toc1_new[sid] == toc1_old[sid] for sid in TOC_WITHOUT_MARKER)

states = {sid: section_state(old[sid], sid) for sid in P1_SIDS}
old_count = sum(1 for state in states.values() if state == 'old')
new_count = sum(1 for state in states.values() if state == 'new')
assert old_count + new_count == 16, states
if old_count not in (0, 16):
    _sid = P1_SIDS[0]
    _cap = caption_of(old[_sid], _sid)[2]
    missing('page 1', _sid, _cap, 'all sixteen sections old or all sixteen applied',
            '16 old or 16 new sections', old_count)
APPLIED = old_count == 0
assert APPLIED == (new_count == 16)

print('page 1 block-run-new-tab-off caption opening differs from block-run-new-tab:')
print('  block-run-new-tab:     %s' % BLOCK_MAIN_OLD)
print('  block-run-new-tab-off: %s' % BLOCK_OFF_SENTENCE)
print('  only %r is replaced in block-run-new-tab-off' % BLOCK_OFF_OLD)

if APPLIED:
    for _sid in P1_SIDS:
        if _sid in TOC_WITH_MARKER:
            if toc1_new[_sid] != toc1_old[_sid]:
                _cap = caption_of(old[_sid], _sid)[2]
                print('page 1 TOC link still carries the Planned marker: %s'
                      % toc1_old[_sid])
                print('caption: %s' % _cap)
                sys.exit(1)
            print('page 1 TOC link for %s: %s' % (_sid, toc1_old[_sid]))
            print('page 1 TOC Planned marker for %s: no (already dropped)' % _sid)
        else:
            print('page 1 TOC link for %s: %s' % (_sid, toc1_old[_sid]))
            print('page 1 TOC Planned marker for %s: no (left unchanged)' % _sid)
    for sid in P1_SIDS:
        verify_section(old[sid], sid)
        assert measure_section(old[sid], sid) == after_counts(sid), (
            sid, measure_section(old[sid], sid))
    counts1_before = {sid: before_counts(sid) for sid in P1_SIDS}
    counts1_after = {sid: after_counts(sid) for sid in P1_SIDS}
    page1_after = page1_before
    page1_after_bytes = page1_bytes
    page1_after_len = page1_len
    page1_after_sha = page1_sha
    page1_delta = 0
    assert page1_before.count(LABEL_PLANNED) == 332, page1_before.count(LABEL_PLANNED)
    assert page1_before.count(LABEL_BETA) == 616, page1_before.count(LABEL_BETA)
    assert page1_before.count('Planned') == 2923, page1_before.count('Planned')
    assert page1_before.count(PIN) == 16, page1_before.count(PIN)
    assert page1_before.count(TOC_SUFFIX + '</a>') == 155
else:
    for _sid in P1_SIDS:
        if _sid in TOC_WITH_MARKER:
            if toc1_new[_sid] == toc1_old[_sid]:
                _cap = caption_of(old[_sid], _sid)[2]
                print('page 1 TOC link for %s has no " (Planned)" marker: %s'
                      % (_sid, toc1_old[_sid]))
                print('caption: %s' % _cap)
                sys.exit(1)
            print('page 1 TOC link for %s: %s' % (_sid, toc1_old[_sid]))
            print('page 1 TOC Planned marker for %s: yes (will be dropped)' % _sid)
        else:
            print('page 1 TOC link for %s: %s' % (_sid, toc1_old[_sid]))
            print('page 1 TOC Planned marker for %s: no (left unchanged)' % _sid)
    assert page1_before.count(LABEL_PLANNED) == 348, page1_before.count(LABEL_PLANNED)
    assert page1_before.count(LABEL_BETA) == 600, page1_before.count(LABEL_BETA)
    assert page1_before.count('Planned') == 2970, page1_before.count('Planned')
    assert page1_before.count(TOC_SUFFIX + '</a>') == 169
    assert page1_before.count(BLOCK_OFF_PILL) == 4
    counts1_before = {}
    for sid in P1_SIDS:
        preflight_section(old[sid], sid)
        counts1_before[sid] = measure_section(old[sid], sid)
        assert counts1_before[sid] == before_counts(sid), (
            sid, counts1_before[sid])
        assert page1_before.count('<p>%s</p>' % caption_of(old[sid], sid)[2]) == 1
    counts1_after = {sid: after_counts(sid) for sid in P1_SIDS}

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
        new[sid] = edit_section(old[sid], sid)[0]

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
    assert page1_after.count(PIN) == 16, page1_after.count(PIN)
    assert page1_after.count(PIN_SENTENCE) == 16, page1_after.count(PIN_SENTENCE)
    assert page1_after.count(LABEL_PLANNED) == page1_before.count(LABEL_PLANNED) - 16, (
        'Planned h2 labels outside the target sections changed')
    assert page1_after.count(LABEL_BETA) == page1_before.count(LABEL_BETA) + 16, (
        'Beta h2 labels outside the target sections changed')
    assert page1_after.count('Planned') == page1_before.count('Planned') - 47, (
        'Planned words outside the target sections and TOC links changed')
    assert page1_after.count(BLOCK_OFF_PILL) == page1_before.count(BLOCK_OFF_PILL) - 1, (
        'Planned stage pills outside the target section changed')
    assert page1_after.count(TOC_SUFFIX + '</a>') == page1_before.count(
        TOC_SUFFIX + '</a>') - 14, 'TOC markers outside the fourteen links changed'
    for _sid in P1_SIDS:
        if _sid in TOC_WITH_MARKER:
            assert page1_after.count(toc1_old[_sid]) == 0, (_sid, 'old TOC link remains')
            assert page1_after.count(toc1_new[_sid]) == 1, (_sid, 'new TOC link count')
        else:
            assert page1_after.count(toc1_old[_sid]) == 1, (_sid, 'block TOC link changed')
        assert page1_after.count('href="#%s"' % _sid) == 1, (_sid, 'href count')
        assert page1_after.count('id="%s"' % _sid) == 1, (_sid, 'id count')

    for sid in P1_SIDS:
        verify_section(new[sid], sid)
        assert measure_section(new[sid], sid) == after_counts(sid), sid

    # Nothing outside the sixteen sections and the sixteen TOC links moved.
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
    page1_after_sha = sha256(page1_after_bytes)
    assert imbalance(page1_after) == (0, 0), (
        'page 1 is unbalanced after the edit', imbalance(page1_after))

# ------------------------------------------------------------------------------------------------ page 2 read only
page2_after = page2_before
page2_after_bytes = page2_bytes
page2_after_len = page2_len
page2_after_sha = page2_sha
page2_delta = 0
assert page2_after == page2_before
assert page2_after_bytes == page2_bytes
assert page2_after_len == page2_len
assert page2_after_sha == page2_sha
assert page2_after.count('<section id=') == EXPECTED_P2_SECTIONS
assert page2_after.count('</section>') == EXPECTED_P2_SECTIONS
assert page2_after.count(PIN) == 0
assert page2_after_len < PAGE2_LIMIT, (page2_after_len, PAGE2_LIMIT)
assert imbalance(page2_after) == (0, 0), (
    'page 2 is unbalanced after the read', imbalance(page2_after))


# ------------------------------------------------------------------------------------------------ reports
def report_p1(already, before_len, after_len, before_sha, after_sha):
    print('page 1 sections: %d%s'
          % (EXPECTED_P1_SECTIONS, ' (unchanged)' if already else ''))
    for sid in P1_SIDS:
        b, a = counts1_before[sid], counts1_after[sid]
        print('page 1 %s h2 label: Planned -> Beta (Planned %d -> %d, Beta %d -> %d)'
              % (sid, b['label_planned'], a['label_planned'],
                 b['label_beta'], a['label_beta']))
        print('page 1 %s Planned words: %d -> %d'
              % (sid, b['planned'], a['planned']))
        print('page 1 %s caption opening: old %d -> %d, new %d -> %d'
              % (sid, b['old_open'], a['old_open'],
                 b['new_open'], a['new_open']))
        print('page 1 %s pin in the section: %d -> %d'
              % (sid, b['pin'], a['pin']))
        if sid == BLOCK_OFF:
            print('page 1 %s stage Planned pill: %d -> %d'
                  % (sid, b['pill_off'], a['pill_off']))
        if sid == ISSUE:
            print('page 1 %s templates sentence: old %d -> %d, new %d -> %d'
                  % (sid, b['issue_today_old'], a['issue_today_old'],
                     b['issue_today_new'], a['issue_today_new']))
    for sid in P1_SIDS:
        if sid in TOC_WITH_MARKER:
            print('page 1 %s TOC Planned marker: yes -> no%s'
                  % (sid, ' (already dropped)' if already else ''))
        else:
            print('page 1 %s TOC Planned marker: no (left unchanged)' % sid)
    print('page 1 target section bytes delta: %+d' % P1_SECTION_NET)
    print('page 1 TOC link bytes delta: %+d' % P1_TOC_NET)
    print('page 1 bytes before: %d' % before_len)
    print('page 1 bytes after: %d%s'
          % (after_len, ' (unchanged)' if already else ''))
    print('page 1 bytes delta: %+d' % (after_len - before_len))
    print('page 1 growth cap: abs(delta) < %d: %s (headroom %+d)'
          % (GROWTH_LIMIT, abs(after_len - before_len) < GROWTH_LIMIT,
             before_len + GROWTH_LIMIT - after_len))
    print('page 1 bytes outside the sixteen sections and TOC links: byte-identical%s'
          % (' (unchanged)' if already else ''))
    print('page 1 sha256 before: %s' % before_sha)
    print('page 1 sha256 after: %s%s' % (after_sha, ' (unchanged)' if already else ''))


def report_p2(already, before_len, after_len, before_sha, after_sha, text):
    print('page 2 sections: %d (read only)' % len(section_ids(text)))
    print('page 2 has none of the sixteen ids: %d'
          % sum(text.count('id="%s"' % sid) for sid in P1_SIDS))
    print('page 2 bytes before: %d' % before_len)
    print('page 2 bytes after: %d (unchanged)' % after_len)
    print('page 2 bytes delta: %+d' % (after_len - before_len))
    print('page 2 growth cap: abs(delta) < %d: %s'
          % (GROWTH_LIMIT, abs(after_len - before_len) < GROWTH_LIMIT))
    print('page 2 bytes outside the listed edits: byte-identical')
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

report_p1(APPLIED, page1_len, page1_after_len, page1_sha, page1_after_sha)
report_p2(APPLIED, page2_len, page2_after_len, page2_sha, page2_after_sha,
          page2_after)
print('outside the sixteen target sections and TOC links: byte-identical')
print('page 1 bytes: %d -> %d (%+d)'
      % (page1_len, page1_after_len, page1_after_len - page1_len))
print('page 2 bytes: %d -> %d (%+d)'
      % (page2_len, page2_after_len, page2_after_len - page2_len))
print('page 1 sha256: %s' % page1_after_sha)
print('page 2 sha256: %s' % page2_after_sha)
if APPLIED:
    print('second run: page 1 and page 2 byte-identical (nothing written)')
