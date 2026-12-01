#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 288: Repository row captions after the routes (app PR #2279). Stays Planned.

Edits ONLY artifacts/engineer-designs-2.html, the seven issue-tracker-repository-* sections: one caption
sentence each (the reads are built, the web row is not; the typed variant is drawn for a tracker that cannot
list, which no tracker is today) and the pin. Stages stay byte-identical. --out-page1/--out-page2/--out-crew
use working copies; --dry-run writes nothing; a second run prints "already applied"; a missing exact
string exits 1 with nothing written.
"""
import os, re, sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 284 (app origin/main 72f1cf5a1).'
PIN_T = 'Pass 285 (app origin/main 01225fd51).'
NEW = ' Pass 288 (app origin/main 6cb0f8c99).'
IDS = ('empty', 'set', 'choose', 'refused', 'type-empty', 'type-typed', 'type-refused')
READS = (' The service reads are built (app PR #2279: GET /api/issues/trackers/{tracker}/scopes answers the scopes, '
         'can_list and truncated, and GET /api/projects/{id}/issue-tracker answers the project’s current binding); '
         'the web row is not.')
CAN = (' Today the service answers can_list true for all five trackers (app PR #2279), so no tracker shows this '
       'variant yet: it is drawn for a tracker that cannot list.')
LIST_START = 'Planned. Not built: Settings › Source control › Issue trackers shows no repository today.'
TYPE_START = 'Planned. Not built. A tracker whose service answers can_list:false'
EDITS = {}
for i in IDS:
    if i.startswith('type-'):
        EDITS[i] = ((TYPE_START, 'Planned. Not built.' + CAN + ' A tracker whose service answers can_list:false'),
                    (PIN_T, PIN_T + NEW))
    else:
        EDITS[i] = ((LIST_START, LIST_START + READS), (PIN, PIN + NEW))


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
    print('Pass 288: ' + msg); sys.exit(1)


def main():
    page2 = rd(P2)
    spans = {}
    for i in IDS:
        m = re.search(r'<section id="issue-tracker-repository-%s">.*?</section>' % i, page2, re.S)
        if not m: fail('missing section issue-tracker-repository-' + i)
        spans[i] = m
    if all('Pass 288 (app origin/main' in spans[i].group(0) for i in IDS):
        print('Pass 288: already applied (engineer-designs-2.html %d bytes)' % len(page2.encode('utf-8'))); return
    out = page2
    for i in IDS[::-1]:
        sec = spans[i].group(0)
        for old, new in EDITS[i]:
            if sec.count(old) != 1: fail('%s: %r expected once, found %d' % (i, old[:50], sec.count(old)))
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
