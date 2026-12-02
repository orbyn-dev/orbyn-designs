#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 326: Lead ruling: the Crew writer/reviewer pickers, the Route card and the ACP status rows are "Not built: the service is ready, the web does not draw it yet".

- host-cursor-built-hidden(-narrow): "Built behind a flag; not in the beta default." (label stays Planned, no Not for the beta).
- t3gap-issues-loading/-empty/-no-match, t3gap-issue-detail-no-thread, t3gap-issues-phone: real-browser sentence from web/e2e/real/issues-states.spec.ts.
Edits whichever page holds each section. --out-page1/--out-page2; --dry-run; second run "already applied"; a missing exact string exits 1, nothing written."""
import os, re, sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 326 (app origin/main 36579c5d6).'


def arg(n):
    return sys.argv[sys.argv.index(n) + 1] if n in sys.argv else None


DRY = '--dry-run' in sys.argv
P1 = os.path.abspath(arg('--out-page1') or os.path.join(ART, 'engineer-designs.html'))
P2 = os.path.abspath(arg('--out-page2') or os.path.join(ART, 'engineer-designs-2.html'))
NB = 'Not built: the service is ready, the web does not draw it yet (Lead ruling, pass 326; Engineering 2 builds it). '
PREFIX = {i: NB for i in ('acp-status-crew-writer-picker', 'acp-status-crew-writer-picker-narrow', 'acp-status-crew-reviewer-picker', 'acp-status-crew-reviewer-picker-narrow', 'acp-status-crew-start-refused', 'acp-status-crew-start-refused-narrow', 'host-cursor-crew-start-refused', 'host-cursor-crew-start-refused-narrow', 'acp-status-picker-states', 'acp-status-picker-states-narrow')}
APPEND = {}
CURSOR_OLD = ''
CURSOR_NEW = ''
CURSORS = []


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
    print('Pass 326: ' + msg); sys.exit(1)


def sect(page, i):
    return re.search(r'<section id="%s">((?:(?!</section>).)*)</section>' % i, page)


def main():
    pages = {P1: rd(P1), P2: rd(P2)}
    orig = dict(pages)
    ids = list(PREFIX) + list(APPEND) + CURSORS
    owner = {}
    for i in ids:
        for p in pages:
            if sect(pages[p], i): owner[i] = p
        if i not in owner: fail('missing section ' + i)
    flags = [PIN in sect(pages[owner[i]], i).group(0) for i in ids]
    if all(flags): print('Pass 326: already applied'); return
    if any(flags): fail('partly applied')
    for i in ids:
        p = owner[i]; m = sect(pages[p], i); sec = m.group(0)
        a = sec.index('<p>', sec.index('</h2>')) + 3
        pe = sec.index('</p>', a)
        cap = sec[a:pe]
        if i in PREFIX:
            if cap.startswith('Not for the beta'): fail(i + ': already not for the beta')
            cap = PREFIX[i] + cap
        elif i in APPEND:
            cap = cap.rstrip() + ' ' + APPEND[i]
        else:
            if cap.count(CURSOR_OLD) != 1: fail(i + ': cursor sentence')
            cap = cap.replace(CURSOR_OLD, CURSOR_NEW)
        sec = sec[:a] + cap.rstrip() + ' ' + PIN + sec[pe:]
        pages[p] = pages[p][:m.start()] + sec + pages[p][m.end():]
    for p in pages:
        if bad(pages[p]) != bad(orig[p]): fail('HTML balance changed in ' + p)
        if dups(pages[p]) - dups(orig[p]): fail('new duplicate ids')
    if len(pages[P1].encode('utf-8')) >= 16600000: fail('page 1 over the size guard')
    for p in pages: print('%s %d -> %d' % (os.path.basename(p), len(orig[p].encode()), len(pages[p].encode())))
    if DRY: print('dry run: nothing written'); return
    for p in pages:
        if pages[p] != orig[p]:
            with open(p, 'w', encoding='utf-8', newline='') as fh: fh.write(pages[p])


main()
