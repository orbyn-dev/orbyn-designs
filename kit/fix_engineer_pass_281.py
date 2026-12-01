#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 281: Link an issue, one tracker could not be read (Planned -> Beta).

Edits ONLY artifacts/engineer-designs-2.html, section t3gap-thread-link-issue-partial:
label Planned -> Beta, caption start, the "No issue matches" sentence, the build
sentence (app PR #2251 on core PR #2246) and the Pass 281 pin. The stage, page 1
and the crew page stay byte-identical.

--out-page1 PATH, --out-page2 PATH and --out-crew PATH use those working copies
(page 2 is also written there). --dry-run writes nothing. A second run prints
"already applied". A missing anchor prints the caption and exits 1 with nothing written.
"""
import os
import re
import sys
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ARTIFACTS = os.path.join(ROOT, 'artifacts')
SID = 't3gap-thread-link-issue-partial'
PIN280 = 'Pass 280 (app origin/main 7d2727fcb).'
PIN281 = 'Pass 281 (app origin/main 3971f303f).'

EDITS = (
    ('label', '<span class="sbb-label">Planned</span>', '<span class="sbb-label">Beta</span>'),
    ('caption start', 'Planned. When some trackers', 'Beta. When some trackers'),
    ('no-issue sentence',
     '“No such issue” and “Nothing found” stay answers, not failures.',
     'The strips sit with “No issue matches.” (“No open issue to link.” when the search is empty) '
     'and do not replace it.'),
    ('build sentence',
     'Core is app PR #2246 (GET /api/issues/find?detail=1 answers failed as a list of tracker and message); '
     'the web does not draw it yet.',
     'Built in app PR #2251 on core PR #2246 (GET /api/issues/find?detail=1 answers failed as a list of tracker '
     'and message): web/src/features/issues/LinkIssueDialog.tsx and LinkIssueDialog.test.tsx, '
     '‘says each tracker that did not answer above the rows, with the core sentence and a quiet Retry, and '
     'keeps the rows’, ‘one line for each failed tracker, and the line sits with No issue matches rather '
     'than replacing it’, ‘keeps the Can’t read your trackers block when every connected tracker '
     'failed and nothing came back’, ‘shows no strip when every tracker answered’ and ‘Retry on a '
     'strip asks the search again’. The tests use the mock API: nothing ran against a real service or tracker, '
     'and nothing was run in a browser. The tracker names and messages drawn here are samples; the service '
     'decides them.'),
    ('pin', PIN280, PIN280 + ' ' + PIN281),
)


def arg(name):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else None


DRY = '--dry-run' in sys.argv
READ1 = os.path.abspath(arg('--out-page1')) if arg('--out-page1') else os.path.join(ARTIFACTS, 'engineer-designs.html')
READ2 = os.path.abspath(arg('--out-page2')) if arg('--out-page2') else os.path.join(ARTIFACTS, 'engineer-designs-2.html')
READC = os.path.abspath(arg('--out-crew')) if arg('--out-crew') else os.path.join(ARTIFACTS, 'crew-designs.html')


def read_text(path):
    with open(path, encoding='utf-8', newline='') as f:
        return f.read()


def blen(t):
    return len(t.encode('utf-8'))


class Balance(HTMLParser):
    VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input',
            'link', 'meta', 'param', 'source', 'track', 'wbr'}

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


def dup_ids(text):
    seen, dups = set(), set()
    for v in re.findall(r'\bid="([^"]+)"', text):
        (dups if v in seen else seen).add(v)
    return dups


def caption_of(sec):
    a = sec.index('</h2><p>') + 8
    return sec[a:sec.index('</p><div class="stage">')]


def missing(what, wanted, caption):
    print('missing anchor: %s' % what)
    print('wanted: %s' % (wanted,))
    print('caption: %s' % caption)
    sys.exit(1)


def section_span(text):
    m = '<section id="%s">' % SID
    if text.count(m) != 1:
        print('missing anchor: section %s (found %d)' % (SID, text.count(m)))
        sys.exit(1)
    a = text.index(m)
    return a, text.index('</section>', a) + len('</section>')


def main():
    page1, page2, crew = read_text(READ1), read_text(READ2), read_text(READC)
    n1, n2, nc = blen(page1), blen(page2), blen(crew)
    assert page2.startswith('<!doctype html>'), 'not page 2'
    assert imbalance(page2) == (0, 0) and dup_ids(page2) == set()
    a, b = section_span(page2)
    sec = page2[a:b]
    if sec.count(PIN281) == 1 and sec.count('<span class="sbb-label">Beta</span>') == 1 \
            and sec.count('Planned') == 0:
        print('Pass 281: already applied (engineer-designs-2.html %d bytes)' % n2)
        return
    cap = caption_of(sec)
    new = sec
    for what, old, rep in EDITS:
        if new.count(old) != 1:
            missing(what, old, cap)
        new = new.replace(old, rep, 1)
    stage = lambda s: s[s.index('<div class="stage">'):]
    assert stage(new) == stage(sec), 'stage changed'
    assert new.count('Planned') == 0 and new.count(PIN281) == 1 and new.count(PIN280) == 1
    out = page2[:a] + new + page2[b:]
    assert imbalance(out) == (0, 0) and dup_ids(out) == dup_ids(page2) == set()
    assert out.count('<section') == out.count('</section>') == page2.count('<section')
    assert re.findall(r'<section id="([^"]+)">', out) == re.findall(r'<section id="([^"]+)">', page2)
    assert out.count('<a href="#%s">' % SID) == 1
    n2a = blen(out)
    if not DRY:
        with open(READ2, 'w', encoding='utf-8', newline='') as f:
            f.write(out)
        assert read_text(READ2) == out
    assert read_text(READ1) == page1 and read_text(READC) == crew
    print('Pass 281: %s' % ('dry run, nothing written' if DRY else 'applied'))
    print('engineer-designs.html %d -> %d (unchanged)' % (n1, blen(read_text(READ1))))
    print('engineer-designs-2.html %d -> %d (%+d)' % (n2, n2a, n2a - n2))
    print('crew-designs.html %d -> %d (unchanged)' % (nc, blen(read_text(READC))))


main()
