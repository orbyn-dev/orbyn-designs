#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 292: issue-tracker-repository-choose-cut, final wording (Planned).

Edits ONLY artifacts/engineer-designs-2.html, section issue-tracker-repository-choose-cut: the quiet line becomes
"Showing the first 100. Type to narrow the list." (Lead ruling; Eng 1 builds it with a test), the caption says so, and
the pin. --out-page1/--out-page2/--out-crew use working copies; --dry-run writes nothing; a second run prints
"already applied"; a missing exact string exits 1 with nothing written.
"""
import os, re, sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
IDS = ('choose-cut',)
NEW = ' Pass 292 (app origin/main 129768f27).'
EDITS = {'choose-cut': (
    ('line', '>The list is cut short. Filter to find one that is missing.</div>', '>Showing the first 100. Type to narrow the list.</div>'),
    ('start', 'Planned. Built in app PR #2280 (TrackerRepository.tsx) but no test covers it, so it stays Planned until one does. The choose frame',
     'Planned. Not built in these words: app PR #2280 draws “The list is cut short. Filter to find one that is missing.” with no test; the Lead has settled the line drawn here and Engineering 1 builds it, with a test, in a new PR. The choose frame'),
    ('words', 'their own cut-short lists, in the build’s words (“The list is cut short. Filter to find one that is missing.”).',
     'their own cut-short lists (“The list is cut short. One that is missing may still exist.”), here with the number.'),
    ('pin', 'Pass 290 (app origin/main 129768f27).', 'Pass 290 (app origin/main 129768f27).' + NEW),
)}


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
    print('Pass 292: ' + msg); sys.exit(1)


def main():
    page2 = rd(P2)
    spans = {}
    for i in IDS:
        m = re.search(r'<section id="issue-tracker-repository-%s">.*?</section>' % i, page2, re.S)
        if not m: fail('missing section issue-tracker-repository-' + i)
        spans[i] = m
    if all('Pass 292 (app origin/main' in spans[i].group(0) for i in IDS):
        print('Pass 292: already applied (engineer-designs-2.html %d bytes)' % len(page2.encode('utf-8'))); return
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
