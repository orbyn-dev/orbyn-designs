#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 293: Repository list states (app PR #2283 tests) Planned -> Beta, four frames.

Edits ONLY artifacts/engineer-designs-2.html, sections issue-tracker-repository-loading/-read-failed/-no-match/-none:
label, caption (tested, jsdom caveat) and pin. choose-cut stays Planned: its line is not built yet (app #2282 is open).
--out-page1/--out-page2/--out-crew use working copies; --dry-run writes nothing; a second run prints "already
applied"; a missing exact string exits 1 with nothing written.
"""
import os, re, sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
IDS = ('loading', 'read-failed', 'no-match', 'none')
TESTS = {
    'loading': '‘says Loading repositories… while the read is on its way, and offers no Save yet’',
    'read-failed': '‘a failed read says it could not read, with the service’s words, and Retry reads again’',
    'no-match': '‘says No repository matches. when the filter finds nothing, and keeps the filter’',
    'none': '‘says No repository to choose from. when the connection has none, and Save stays off’',
}
OLD_START = 'Planned. Built in app PR #2280 (web/src/features/issues/TrackerRepository.tsx) but no test covers this state, so it stays Planned until one does.'
PIN = 'Pass 291 (app origin/main 129768f27).'
EDITS = {i: (
    ('label', '<span class="sbb-label">Planned</span>', '<span class="sbb-label">Beta</span>'),
    ('start', OLD_START, 'Beta. Built in app PR #2280 (web/src/features/issues/TrackerRepository.tsx) and tested in app PR #2283 (TrackerRepository.test.tsx, ' + TESTS[i] + ').'),
    ('caveat', 'Nothing was run in a browser or on a real tracker. ' + PIN,
     'The tests use the mock API (jsdom): nothing was run in a browser or on a real tracker. ' + PIN + ' Pass 293 (app origin/main e8cd6f1ed).'),
) for i in IDS}


def arg(n):
    return sys.argv[sys.argv.index(n) + 1] if n in sys.argv else None


DRY = '--dry-run' in sys.argv
P1 = os.path.abspath(arg('--out-page1') or os.path.join(ART, 'engineer-designs.html'))
P2 = os.path.abspath(arg('--out-page2') or os.path.join(ART, 'engineer-designs-2.html'))
PC = os.path.abspath(arg('--out-crew') or os.path.join(ART, 'crew-designs.html'))


def rd(p):
    with open(p, encoding='utf-8', newline='') as f:
        return f.read()


class Bal(HTMLParser):
    V = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'param', 'source', 'track', 'wbr'}

    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.st, self.bad = [], []

    def handle_starttag(self, t, a):
        if t not in self.V: self.st.append(t)

    def handle_endtag(self, t):
        if t in self.V: return
        if self.st and self.st[-1] == t: self.st.pop()
        else: self.bad.append(t)


def bad(text):
    b = Bal(); b.feed(text)
    return len(b.bad) + len(b.st)


def dups(text):
    ids = re.findall(r'\sid="([^"]+)"', text)
    return {i for i in ids if ids.count(i) > 1}


def fail(msg):
    print('Pass 293: ' + msg); sys.exit(1)


def main():
    page2 = rd(P2)
    spans = {}
    for i in IDS:
        m = re.search(r'<section id="issue-tracker-repository-%s">.*?</section>' % i, page2, re.S)
        if not m: fail('missing section issue-tracker-repository-' + i)
        spans[i] = m
    if all('Pass 293 (app origin/main' in spans[i].group(0) for i in IDS):
        print('Pass 293: already applied (engineer-designs-2.html %d bytes)' % len(page2.encode('utf-8'))); return
    out = page2
    for i in sorted(IDS, key=lambda k: -spans[k].start()):
        sec = spans[i].group(0)
        for name, old, new in EDITS[i]:
            if sec.count(old) != 1: fail('%s: %s %r expected once, found %d' % (i, name, old[:50], sec.count(old)))
            sec = sec.replace(old, new)
        out = out[:spans[i].start()] + sec + out[spans[i].end():]
    if bad(out) != bad(page2): fail('HTML balance changed')
    if dups(out) - dups(page2): fail('new duplicate ids')
    for p, name in ((P1, 'engineer-designs.html'), (PC, 'crew-designs.html')):
        print('%s %d (unchanged)' % (name, len(rd(p).encode('utf-8'))))
    print('engineer-designs-2.html %d -> %d' % (len(page2.encode('utf-8')), len(out.encode('utf-8'))))
    if DRY: print('dry run: nothing written'); return
    with open(P2, 'w', encoding='utf-8', newline='') as f: f.write(out)


main()
