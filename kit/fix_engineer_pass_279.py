#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 279: t3gap-issue-linked-error was observed against a real service.

App PR #2232 (web/e2e/real/linked-threads-failure.spec.ts, F69, app origin/main
1fecc76e6) runs a real orbynd with a stand-in gh. The caption of section
t3gap-issue-linked-error said "Not observed against a real tracker."; it now
says what was observed, and adds the pass pin. Only that caption <p> of
artifacts/engineer-designs.html is edited (no stage change). Page 2 and the
crew page are read only and stay byte-identical.

--out-page1 PATH, --out-page2 PATH and --out-crew PATH use those working
copies. --dry-run writes nothing. A second run prints "already applied". A
missing exact string prints the caption and exits 1 with nothing written.
"""
import os
import re
import sys
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ARTIFACTS = os.path.join(ROOT, 'artifacts')
SID = 't3gap-issue-linked-error'
PIN = 'Pass 279 (app origin/main 1fecc76e6)'
PIN_SENTENCE = ' ' + PIN + '.'
OLD_PIN_SENTENCE = ' Pass 196 (app origin/main 7ee25e61f).'
PAGE1_LIMIT = 16600000

OLD = 'Not observed against a real tracker.'
NEW = (
    'Observed against a real service, not a real tracker: app PR #2232 '
    '(web/e2e/real/linked-threads-failure.spec.ts, F69) runs a real orbynd with a '
    'stand-in gh and makes the links read answer an error by renaming a column in '
    'the service’s own store, then asserts the notice “Couldn’t read the linked '
    'threads. Nothing changed.”, that the issue page still loads, that the card '
    'lists no thread and keeps Start a thread from this issue and Link to a '
    'thread…, that Retry while the read still fails is a second failing request '
    '(status 500 or above) with the notice kept, and that Retry once the store '
    'reads again answers 200, lists the thread without a reload and clears the '
    'notice. The sample here is not a real tracker, and the failure is made by '
    'damaging the store, not by a product route.'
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


def fail(cap, what, wanted, found):
    print('missing exact string in section %s: %s' % (SID, what))
    print('wanted: %s' % (wanted,))
    print('found: %s' % (found,))
    print('caption: %s' % cap)
    sys.exit(1)


def main():
    page1, page2, crew = read_text(READ1), read_text(READ2), read_text(READC)
    n1, n2, nc = blen(page1), blen(page2), blen(crew)
    m = '<section id="%s">' % SID
    if page1.count(m) != 1:
        print('section %s not found exactly once (%d)' % (SID, page1.count(m)))
        sys.exit(1)
    a = page1.index(m)
    b = page1.index('</section>', a) + len('</section>')
    sec = page1[a:b]
    ca = sec.index('</h2><p>') + len('</h2><p>')
    cap = sec[ca:sec.index('</p><div class="stage">')]
    if PIN in cap:
        assert page1.count(PIN) == 1 and cap.count(NEW) == 1 and OLD not in cap
        assert cap.endswith(OLD_PIN_SENTENCE + PIN_SENTENCE)
        print('Pass 279: already applied (engineer-designs.html %d bytes)' % n1)
        return
    if cap.count(OLD) != 1:
        fail(cap, 'old sentence', OLD, cap.count(OLD))
    if not cap.endswith(OLD_PIN_SENTENCE) or cap.count(OLD_PIN_SENTENCE) != 1:
        fail(cap, 'Pass 196 pin at the end', OLD_PIN_SENTENCE, cap.count(OLD_PIN_SENTENCE))
    if not cap.startswith('Beta.'):
        fail(cap, 'caption starts with Beta', 'Beta.', cap[:10])
    new_cap = cap.replace(OLD, NEW, 1) + PIN_SENTENCE
    assert sec.count('<p>%s</p>' % cap) == 1
    new_sec = sec.replace('<p>%s</p>' % cap, '<p>%s</p>' % new_cap, 1)
    assert new_sec.split('<div class="stage">', 1)[1] == sec.split('<div class="stage">', 1)[1]
    out = page1[:a] + new_sec + page1[b:]
    assert out.count(PIN) == 1 and page1.count(PIN) == 0
    assert out.count('<section') == page1.count('<section')
    assert imbalance(out) == imbalance(page1)
    assert dup_ids(out) == dup_ids(page1)
    n1a = blen(out)
    assert n1a < PAGE1_LIMIT, 'page 1 size guard: %d >= %d' % (n1a, PAGE1_LIMIT)
    if not DRY:
        with open(READ1, 'w', encoding='utf-8', newline='') as f:
            f.write(out)
        assert read_text(READ1) == out
    assert read_text(READ2) == page2 and read_text(READC) == crew
    print('Pass 279: %s' % ('dry run, nothing written' if DRY else 'applied'))
    print('engineer-designs.html %d -> %d (+%d)' % (n1, n1a if not DRY else n1, n1a - n1) if not DRY else
          'engineer-designs.html %d -> %d (+%d) if written' % (n1, n1a, n1a - n1))
    print('engineer-designs-2.html %d -> %d (unchanged)' % (n2, blen(read_text(READ2))))
    print('crew-designs.html %d -> %d (unchanged)' % (nc, blen(read_text(READC))))
    print('new caption: %s' % new_cap)


main()
