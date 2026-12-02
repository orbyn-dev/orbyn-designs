#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 304: a page answered with a failed tracker (app PR #2300) is built.

Edits ONLY artifacts/engineer-designs.html:
- issues-list-built-more (Beta): the caption says both failure paths as built (a rejected read: the line beside Load more; a page the
  service answers with a failed tracker: the strip with its own Retry above Load more, rows kept, same cursor) and cites the jsdom tests;
  the pass 302 "not as built" note becomes "fixed in #2300".
- t3gap-issues-paging-error (stays Planned in part: sections per tracker and the comment count are target): its failure is redrawn as the
  built strip above Load more; the note says so.
- t3gap-issues-paging-phone (Beta): the second-phone note says the bug is fixed in #2300 (jsdom, not re-run in a browser).
--out-page1/--out-page2/--out-crew working copies; --dry-run; second run "already applied"; a missing exact string exits 1, nothing written.
"""
import os, re, sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 304 (app origin/main e5f0fb883).'
T = 'IssuesPage.test.tsx'
BUG = ('Not as built: when the next page fails and the service answers 200 with the tracker in failed and no cursor, the page draws no '
       'failure line and no Load more, so the person has no retry and no hint that the list is cut short; the line is drawn only when '
       'the read itself is rejected (IssuesPage.test.tsx ‘Couldn’t load more. GitHub did not answer.’). The frame is the intended '
       'behaviour; the fix is reported to Eng 1. ')
BUG_PHONE = BUG[0].lower() + BUG[1:]
FIXED = ('The bug that run found (a page answered with a failed tracker drew no line and no Load more) is fixed in app pull request #2300 and '
         'tested in jsdom (' + T + ': ‘a page the service answers with the tracker in failed keeps the rows, says why, and Load more is the retry with the same cursor’); '
         'it was not re-run in a browser. The built answer is a strip above Load more, “GitHub can’t be reached: GitHub did not answer.” with its own Retry, '
         'rows kept, Load more keeping the same cursor. ')
BOTH = ('When a page read is rejected, the words sit beside the button and the button is the retry (' + T + ': ‘Couldn’t load more. GitHub did not answer.’). '
        'When the service answers the page with a tracker in failed (app pull request #2300; ' + T + ': ‘a page the service answers with the tracker in failed keeps the rows, '
        'says why, and Load more is the retry with the same cursor’), the rows stay and a strip above Load more says “GitHub can’t be reached: GitHub did not answer.” '
        'with its own Retry; Load more keeps the same cursor. Both are jsdom-tested; the second was not re-run in a browser.')
OLD_BOTH = 'When a page fails, the service’s words sit beside the button and the button is the retry.'
BANNER = ('<div class="banner" style="display:flex;justify-content:space-between;margin:10px 0 4px;border-radius:10px" role="alert">'
          '<svg class="ic sm" aria-hidden="true" style="color:var(--red)"><use href="#i-alert"/></svg><div style="flex:1;min-width:0">'
          '<b style="font-weight:500">GitHub can’t be reached:</b> GitHub did not answer.</div><span class="ghost">'
          '<svg class="ic sm" aria-hidden="true"><use href="#i-refresh"/></svg>Retry</span></div>')
LINE_RE = re.compile(r'<span role="alert" style="[^"]*"><span[^>]*><svg[^>]*>.*?</svg></span>Couldn’t load more\. GitHub did not answer\.</span>', re.S)
ROW_OPEN = '<div style="padding:10px 4px 4px;display:flex;align-items:center;gap:10px;flex-wrap:wrap"><span class="ghost sm" role="button">Load more</span>'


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
    print('Pass 304: ' + msg); sys.exit(1)


def once(sec, old, new, i):
    if sec.count(old) != 1: fail('%s: %r expected once, found %d' % (i, old[:60], sec.count(old)))
    return sec.replace(old, new)


def main():
    page = rd(P1)
    ids = ('issues-list-built-more', 't3gap-issues-paging-error', 't3gap-issues-paging-phone')
    spans = {}
    for i in ids:
        m = re.search(r'<section id="%s">.*?</section>' % i, page, re.S)
        if not m: fail('missing section ' + i)
        spans[i] = m
    if all(PIN in spans[i].group(0) for i in ids):
        print('Pass 304: already applied (engineer-designs.html %d bytes)' % len(page.encode('utf-8'))); return
    out = page
    for i in sorted(ids, key=lambda k: -spans[k].start()):
        sec = spans[i].group(0)
        if i == 'issues-list-built-more':
            sec = once(sec, OLD_BOTH, BOTH, i)
            sec = once(sec, BUG, FIXED, i)
        elif i == 't3gap-issues-paging-error':
            sec = once(sec, BUG, FIXED + 'The frame draws that strip. ', i)
            if len(LINE_RE.findall(sec)) != 1: fail(i + ': beside-line expected once')
            sec = LINE_RE.sub('', sec)
            sec = once(sec, ROW_OPEN, BANNER + ROW_OPEN, i)
        else:
            sec = once(sec, 'The second phone is ' + BUG_PHONE, 'The second phone shows a failed page. ' + FIXED + 'The phone frame still draws a line beside Load more. ', i)
        pe = sec.find('</p>', re.search(r'</h2>\s*<p[^>]*>', sec).end())
        sec = sec[:pe] + ' ' + PIN + sec[pe:]
        out = out[:spans[i].start()] + sec + out[spans[i].end():]
    if bad(out) != bad(page): fail('HTML balance changed')
    if dups(out) - dups(page): fail('new duplicate ids')
    if len(out.encode('utf-8')) >= 16600000: fail('page 1 over the size guard')
    print('engineer-designs-2.html %d, crew-designs.html %d (unchanged)' % (len(rd(P2).encode()), len(rd(PC).encode())))
    print('engineer-designs.html %d -> %d' % (len(page.encode('utf-8')), len(out.encode('utf-8'))))
    if DRY: print('dry run: nothing written'); return
    with open(P1, 'w', encoding='utf-8', newline='') as f: f.write(out)


main()
