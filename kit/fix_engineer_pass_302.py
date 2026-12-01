#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 302: real-run evidence for the Issues paging frames (Eng 4, issues-paging.spec.ts, batch 1).

Edits ONLY artifacts/engineer-designs.html, five sections: issues-list-built-more, t3gap-issues-paging-phone,
t3gap-issues-paging-more, t3gap-issues-paging-error, t3gap-issues-list-tracker-menu. Appends one sentence to the first caption
paragraph (what the real run showed, what differs, pin); paging-more also says 50 issues per page, not 100 (the build's service
default). Labels do not change. --out-page1/--out-page2/--out-crew working copies; --dry-run; second run "already applied";
a missing exact string exits 1 with nothing written.
"""
import os, re, sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 302 (app origin/main d237f2b0a).'
RUN = ('Real run by Eng 4 (issues-paging.spec.ts: Chromium against the real service, a GitLab stand-in with 130 issues and a stand-in gh; '
       'screenshots output/frame-evidence/, named by frame id, in the app workspace). ')
BUG = ('Not as built: when the next page fails and the service answers 200 with the tracker in failed and no cursor, the page draws no '
       'failure line and no Load more, so the person has no retry and no hint that the list is cut short; the line is drawn only when '
       'the read itself is rejected (IssuesPage.test.tsx ‘Couldn’t load more. GitHub did not answer.’). The frame is the intended '
       'behaviour; the fix is reported to Eng 1. ')
ADD = {
    'issues-list-built-more': (RUN + 'A page is 50 issues (the page sends no limit; the service default): 130 issues arrive as 50, 50 and 30. One Load more follows the last row; '
                               'while it loads the button is busy with aria-busy and a second press sends nothing; the next page lands under the rows without a jump; '
                               'no Load more once the last page is in. ' + BUG, []),
    't3gap-issues-paging-phone': (RUN + 'The first phone matched at 390 px: the merged list ends in Load more, no sideways overflow. The second phone is ' + BUG[0].lower() + BUG[1:], []),
    't3gap-issues-paging-more': (RUN + 'The build pages 50 issues, not 100: 130 issues arrive as 50, 50 and 30; the behaviour otherwise matched. The frame stays Planned in part for the sections and the comment count.',
                                 [('A tracker lists up to 100 issues per project at a time.', 'A tracker lists up to 50 issues per project at a time (the service default; the page sends no limit).')]),
    't3gap-issues-paging-error': (RUN + BUG, []),
    't3gap-issues-list-tracker-menu': (RUN + 'The menu matched for five trackers: All trackers with “2 connected”, a connected tracker with “Connected”, and one with “Not connected” and Connect. Nit: the build draws the badge “GI” for both GitHub and GitLab (it takes the first two letters), so the two rows are not told apart by badge.', []),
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
    print('Pass 302: ' + msg); sys.exit(1)


def main():
    page = rd(P1)
    spans = {}
    for i in ADD:
        m = re.search(r'<section id="%s">.*?</section>' % i, page, re.S)
        if not m: fail('missing section ' + i)
        spans[i] = m
    if all(PIN in spans[i].group(0) for i in ADD):
        print('Pass 302: already applied (engineer-designs.html %d bytes)' % len(page.encode('utf-8'))); return
    out = page
    for i in sorted(ADD, key=lambda k: -spans[k].start()):
        sec = spans[i].group(0)
        text, repl = ADD[i]
        for a, b in repl:
            if sec.count(a) != 1: fail('%s: %r expected once, found %d' % (i, a[:50], sec.count(a)))
            sec = sec.replace(a, b)
        cm = re.search(r'</h2>\s*<p[^>]*>', sec)
        if not cm: fail(i + ': caption paragraph')
        pe = sec.find('</p>', cm.end())
        sec = sec[:pe] + ' ' + text + PIN + sec[pe:]
        out = out[:spans[i].start()] + sec + out[spans[i].end():]
    if bad(out) != bad(page): fail('HTML balance changed')
    if dups(out) - dups(page): fail('new duplicate ids')
    if len(out.encode('utf-8')) >= 16600000: fail('page 1 over the size guard')
    print('engineer-designs-2.html %d, crew-designs.html %d (unchanged)' % (len(rd(P2).encode()), len(rd(PC).encode())))
    print('engineer-designs.html %d -> %d' % (len(page.encode('utf-8')), len(out.encode('utf-8'))))
    if DRY: print('dry run: nothing written'); return
    with open(P1, 'w', encoding='utf-8', newline='') as f: f.write(out)


main()
