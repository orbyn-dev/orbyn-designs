#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 300: Maintenance and Updates frames Planned -> Beta, ten frames (Eng 3's audit of app origin/main d237f2b0a).

Page 1: s-x-maint-updates-notify, update-tracks, update, update-current, update-notes, update-notes-library.
Page 2: s-x-maint-requests, s-x-maint-requests-empty, s-x-maint-requests-error, s-x-maint-process-paused.
Each: label Beta, evidence sentence at the start of the caption (tests named, jsdom-only caveat), pin at the end of the first
caption paragraph. update-current: the row shows a short commit id as built, not a version. update-tracks: Nightly is always
drawn dimmed. The text "(Planned)" after "has a feed" becomes "the unsigned beta has none".
--out-page1/--out-page2/--out-crew use working copies; --dry-run writes nothing; second run "already applied";
a missing exact string exits 1 with nothing written.
"""
import os, re, sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 300 (app origin/main d237f2b0a).'
MS = 'MaintenanceStates.test.tsx'
AP = 'App.test.tsx'
J = 'Nothing was run in a browser; the tests are jsdom only. '
FEED = 'This frame is the build that has a feed (Planned).'
FEED_NEW = 'This frame is the build that has a feed; the unsigned beta has none.'
# id -> (page, caption evidence prefix, old caption start or None, extra (old, new) replacements)
F = {
    's-x-maint-updates-notify': (1, 'Beta (jsdom-tested; hidden until an updater is configured: the unsigned beta has no pubkey or endpoints; ' + MS + ': ‘offers explicit download consent and never treats received bytes as verified readiness’, ‘waits for verified readiness even at 100 percent…’, ‘serializes download clicks…’). ' + J + 'Retry download is never asserted as present in any test. ', 'Built in #514. ', []),
    'update-tracks': (1, 'Beta (jsdom-tested; ' + MS + ': ‘shows Stable as the only live update track, with Nightly dimmed and Planned’; narrowFrames.test.tsx at 320, 520 and 640 px). ' + J + 'Built as drawn here: Nightly is always shown dimmed and Planned today; it does not wait for the feed to have a nightly track. ', None, [(FEED, FEED_NEW)]),
    'update': (1, 'Beta (jsdom-tested; ' + AP + ': ‘shows the button only when something is available’, ‘lists each item with its versions and kind, and disables with the reason’, ‘keeps the Skills library row, saying it is up to date, when nothing newer exists’). ' + J, None, [(FEED, FEED_NEW)]),
    'update-current': (1, 'Beta (jsdom-tested; ' + AP + ': ‘keeps the Skills library row, saying it is up to date, when nothing newer exists’, which asserts “8ede3c40 · Up to date”). ' + J + 'The row shows the library’s short commit id, not a version number; the frame drew “0.15” and now draws a sample short id. ', None,
        [(FEED, FEED_NEW), ('reads “0.15 · Up to date”', 'reads “8ede3c40 · Up to date” (a sample short commit id)'), ('>0.15 · Up to date</span>', '>8ede3c40 · Up to date</span>')]),
    'update-notes': (1, 'Beta (jsdom-tested; ' + AP + ': ‘expands What’s new for rows with an update: app notes and the incoming library changes’). ' + J, None, [(FEED, FEED_NEW)]),
    'update-notes-library': (1, 'Beta (jsdom-tested; ' + AP + ': ‘expands What’s new for rows with an update: app notes and the incoming library changes’). ' + J, None, [(FEED, FEED_NEW)]),
    's-x-maint-requests': (2, 'Beta (jsdom-tested; ' + MS + ': ‘keeps recent requests closed by default, then lists their duration, time and outcome’). ' + J, 'Planned. ', []),
    's-x-maint-requests-empty': (2, 'Beta (jsdom-tested; ' + MS + ': ‘says there are no recent requests and leaves out the count’). ' + J, 'Planned. ', []),
    's-x-maint-requests-error': (2, 'Beta (jsdom-tested; ' + MS + ': ‘says recent requests couldn’t be read, and Try again reads them’). ' + J, 'Planned. ', []),
    's-x-maint-process-paused': (2, 'Beta (jsdom-tested; ' + MS + ': ‘pauses then resumes a process, before Stop and with its own start time’, ‘draws no Pause or Resume button on Windows’). ' + J + 'Not asserted: the Windows refusal sentences. ', 'Planned. ', []),
}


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
    print('Pass 300: ' + msg); sys.exit(1)


def apply(page, pg):
    spans = {}
    for i, v in F.items():
        if v[0] != pg: continue
        m = re.search(r'<section id="%s">.*?</section>' % i, page, re.S)
        if not m: fail('missing section ' + i)
        spans[i] = m
    out = page
    for i in sorted(spans, key=lambda k: -spans[k].start()):
        sec = spans[i].group(0)
        _, ev, old, extra = F[i]
        if sec.count('<span class="sbb-label">Planned</span>') != 1: fail(i + ': Planned label expected once')
        sec = sec.replace('<span class="sbb-label">Planned</span>', '<span class="sbb-label">Beta</span>')
        cm = re.search(r'</h2>\s*<p>', sec)
        if not cm: fail(i + ': caption paragraph')
        if old:
            if not sec[cm.end():].startswith(old): fail('%s: caption does not start with %r' % (i, old))
            sec = sec[:cm.end()] + ev + sec[cm.end() + len(old):]
        else:
            sec = sec[:cm.end()] + ev + sec[cm.end():]
        for a, b in extra:
            if sec.count(a) != 1: fail('%s: %r expected once, found %d' % (i, a, sec.count(a)))
            sec = sec.replace(a, b)
        pe = sec.find('</p>', cm.end())
        sec = sec[:pe] + ' ' + PIN + sec[pe:]
        out = out[:spans[i].start()] + sec + out[spans[i].end():]
    return out


def main():
    p1, p2 = rd(P1), rd(P2)
    if all('Pass 300 (app origin/main' in re.search(r'<section id="%s">.*?</section>' % i, p1 if v[0] == 1 else p2, re.S).group(0) for i, v in F.items()):
        print('Pass 300: already applied'); return
    n1, n2 = apply(p1, 1), apply(p2, 2)
    for i, v in F.items():  # TOC link text on page 1 may carry (Planned)
        if v[0] == 1:
            n1 = re.sub(r'(<a href="#%s">[^<]*?) \(Planned\)(</a>)' % re.escape(i), r'\1\2', n1)
    if bad(n1) != bad(p1) or bad(n2) != bad(p2): fail('HTML balance changed')
    if dups(n1) - dups(p1) or dups(n2) - dups(p2): fail('new duplicate ids')
    if len(n1.encode('utf-8')) >= 16600000: fail('page 1 over the size guard')
    print('crew-designs.html %d (unchanged)' % len(rd(PC).encode('utf-8')))
    print('engineer-designs.html %d -> %d; engineer-designs-2.html %d -> %d' % (len(p1.encode()), len(n1.encode()), len(p2.encode()), len(n2.encode())))
    if DRY: print('dry run: nothing written'); return
    for p, t in ((P1, n1), (P2, n2)):
        with open(p, 'w', encoding='utf-8', newline='') as f: f.write(t)


main()
