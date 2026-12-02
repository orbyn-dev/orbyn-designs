#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 323 (Lead ruling): the device setup frames draw the tool rows the service reads (adb, Android Emulator, xcrun, agent-device; GET /api/devices/tools, app #2316).
device-setup-tools-ios, -tools-ios-missing and -done: "Xcode command line tools" becomes xcrun, the dev-mock "iOS Simulator runtime" row is removed, counts follow. Frames stay Planned:
the setup page runs only on the dev mock. Edits whichever page holds each section. --out-page1/--out-page2; --dry-run; second run "already applied"; a missing exact string exits 1."""
import os, re, sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 323 (app origin/main 3e08c3306).'


def arg(n):
    return sys.argv[sys.argv.index(n) + 1] if n in sys.argv else None


DRY = '--dry-run' in sys.argv
P1 = os.path.abspath(arg('--out-page1') or os.path.join(ART, 'engineer-designs.html'))
P2 = os.path.abspath(arg('--out-page2') or os.path.join(ART, 'engineer-designs-2.html'))
CAP = ('Redrawn to the tool rows the service reads (Lead ruling, pass 323): xcrun here, and agent-device, with adb and Android Emulator on the Android frames (GET /api/devices/tools; app pull request #2316). '
       'The “Xcode command line tools” name and the “iOS Simulator runtime” row come from the dev mock and are not in production, so they are gone from this frame. '
       'The setup page itself still runs only against the dev mock (no production setup client), so the frame stays Planned.')
RUNTIME = re.compile(r'<div class="pb-row" style="flex:none"><span class="pb-ri"><svg[^>]*><use href="#i-wrench"/></svg></span><div class="pb-rl"><b>iOS Simulator runtime</b>.*?</span></div></div>', re.S)
COMMON = [('<b>Xcode command line tools</b>', '<b>xcrun</b>')]
EDITS = {
    'device-setup-tools-ios': COMMON + [('Version 16.2 · found at /Library/Developer', 'Version 16.2'), ('2 of 3 ready · agent-device is optional', '1 of 2 ready · agent-device is optional')],
    'device-setup-tools-ios-missing': COMMON + [('0 of 3 ready · agent-device is optional', '0 of 2 ready · agent-device is optional')],
    'device-setup-done': COMMON + [('Version 16.2 · found at /Library/Developer', 'Version 16.2')],
}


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
    print('Pass 323: ' + msg); sys.exit(1)


def sect(page, i):
    return re.search(r'<section id="%s">((?:(?!</section>).)*)</section>' % i, page)


def main():
    pages = {P1: rd(P1), P2: rd(P2)}
    orig = dict(pages)
    owner = {}
    for i in EDITS:
        for p in pages:
            if sect(pages[p], i): owner[i] = p
        if i not in owner: fail('missing section ' + i)
    flags = [PIN in sect(pages[owner[i]], i).group(0) for i in EDITS]
    if all(flags): print('Pass 323: already applied'); return
    if any(flags): fail('partly applied')
    for i, edits in EDITS.items():
        p = owner[i]; m = sect(pages[p], i); sec = m.group(0)
        for old, new in edits:
            if sec.count(old) != 1: fail('%s: %r expected once, found %d' % (i, old[:70], sec.count(old)))
            sec = sec.replace(old, new)
        rt = RUNTIME.findall(sec)
        if len(rt) != 1: fail(i + ': runtime row count %d' % len(rt))
        sec = sec.replace(rt[0], '')
        a = sec.index('<p>', sec.index('</h2>')) + 3
        pe = sec.index('</p>', a)
        sec = sec[:pe].rstrip() + ' ' + CAP + ' ' + PIN + sec[pe:]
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
