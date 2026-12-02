#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 319: Lead rulings on the Device frames (account rename, tool versions): "Not for the beta" captions.

- host-cursor-built-hidden(-narrow): "Built behind a flag; not in the beta default." (label stays Planned, no Not for the beta).
- t3gap-issues-loading/-empty/-no-match, t3gap-issue-detail-no-thread, t3gap-issues-phone: real-browser sentence from web/e2e/real/issues-states.spec.ts.
Edits whichever page holds each section. --out-page1/--out-page2; --dry-run; second run "already applied"; a missing exact string exits 1, nothing written."""
import os, re, sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 319 (app origin/main 36579c5d6).'


def arg(n):
    return sys.argv[sys.argv.index(n) + 1] if n in sys.argv else None


DRY = '--dry-run' in sys.argv
P1 = os.path.abspath(arg('--out-page1') or os.path.join(ART, 'engineer-designs.html'))
P2 = os.path.abspath(arg('--out-page2') or os.path.join(ART, 'engineer-designs-2.html'))
NB_RENAME = 'Not for the beta: the Engine has no rename call yet (docs/account.md:586), so the Account page cannot rename a device; a test asserts there is no Rename button there. The per-device rename in the Devices tab is built and tested and is not this frame (Lead ruling, pass 319). '
NB_VERS = 'Not for the beta: no latest-tested table yet (Lead ruling, pass 319). Only the installed versions are built, from GET /api/devices/tools; the Update available rows, the latest version, “Not checked” offline and the vendor’s steps are not. '
PREFIX = {'devices-rename': NB_RENAME}
for _i in ('device-tool-versions', 'device-tool-versions-checking', 'device-tool-versions-offline', 'device-tool-versions-steps'):
    PREFIX[_i] = NB_VERS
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
    print('Pass 319: ' + msg); sys.exit(1)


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
    if all(flags): print('Pass 319: already applied'); return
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
