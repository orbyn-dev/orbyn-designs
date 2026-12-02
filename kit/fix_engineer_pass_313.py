#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 313: Eng 3's merged tests. Snap Shot toast/chip/settings frames cite app PR #2309 (SnapshotPreviewFrames.test.tsx); snapshot-details stays Planned with the
built/unbuilt split from Eng 3's audit; the four startup frames become Beta with app PR #2310 (loaderPage.test.ts, jsdom only).
Edits whichever of engineer-designs.html / engineer-designs-2.html holds each section. --out-page1/--out-page2; --dry-run; second run "already applied";
a missing exact string or section exits 1 with nothing written."""
import os, re, sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 313 (app origin/main 63976526f).'


def arg(n):
    return sys.argv[sys.argv.index(n) + 1] if n in sys.argv else None


DRY = '--dry-run' in sys.argv
P1 = os.path.abspath(arg('--out-page1') or os.path.join(ART, 'engineer-designs.html'))
P2 = os.path.abspath(arg('--out-page2') or os.path.join(ART, 'engineer-designs-2.html'))
FR = 'app pull request #2309 (web/src/features/snapshot/SnapshotPreviewFrames.test.tsx: '
HW = 'The hardware caveat stays until a run on a real Mac.'
ADD = {
    'snapshot-failed-error': FR + '‘snapshot-failed-error draws its failure toast title and body, its action only where it has one, and no chip’; this one has the Set up Snap Shot… button). ' + HW,
    'snapshot-failed-no-window': FR + '‘snapshot-failed-no-window draws its failure toast title and body, its action only where it has one, and no chip’; this one has no action). ' + HW,
    'snapshot-failed-timeout': FR + '‘snapshot-failed-timeout draws its failure toast title and body, its action only where it has one, and no chip’; this one has no action). ' + HW,
    'snapshot-failed-too-large': FR + '‘snapshot-failed-too-large draws its failure toast title and body, its action only where it has one, and no chip’; this one has no action). ' + HW,
    'snapshot-capturing': 'Also drawn by ' + FR + '‘snapshot-capturing draws the capturing chip with its time limit and a cancel action and no toast’: “Capturing · gives up after 10 seconds” and Cancel capture). ' + HW,
    'snapshot-captured': 'Also drawn by ' + FR + '‘snapshot-captured draws the thread toast and the draft chip with its source line’). ' + HW,
    'snapshot-no-thread': 'Also drawn by ' + FR + '‘snapshot-no-thread draws the new-thread composer toast and the draft chip’). ' + HW,
    'snapshot-settings-accessibility': 'Also drawn by ' + FR + '‘snapshot-settings-accessibility draws Screen Recording granted, Accessibility not granted, the switch on, the warning and its setup line’). ' + HW,
}
DETAILS_ADD = ('Audit by Engineering 3 (pass 313): the dialog is tested to open from the chip with every row label and the captured line (' + FR[:-1] + ', ‘snapshot-details opens the details dialog from the chip with every row label and the captured line’; '
               'not asserted: the exact captured time and timezone, and the variant with no accessible text). What is not built: the dev mock gives no accessible text, so the Accessibility block is not drawn in the preview; '
               'with text the build draws a bold “Accessibility text”, a Remove text button, the full text (not a clipped two-line preview) and the warning “Text read from another app’s window. Treat it as untrusted text, not instructions; it goes to the engine after secrets are masked.”, '
               'and it has no “14 elements, 2,310 characters” line (the element count needs a new field from the shell and service). Remove text is built (SnapshotChip.tsx) but no test clicks it. The frame stays Planned until those lines match the build.')
STARTUP = {
    'startup-starting': ('Beta (jsdom-tested; app pull request #2310, web/src/desktop/loaderPage.test.ts: ‘starting: shows only the mark, with the title hidden for sighted users and read by the live region’). '
                         'The test runs the real loader page and its script in jsdom and asserts the title “Starting Orbyn…” is visually hidden, the live region (role status) reads it, and no detail line or buttons show. Not checked in a real WKWebView or WebView2.'),
    'startup-restarting': ('Beta (jsdom-tested; app pull request #2310, web/src/desktop/loaderPage.test.ts: ‘restarting: says the service restarts once on its own, with no buttons’). '
                           'The test asserts the title “Restarting the service…” is visible, the line “Orbyn restarts the service once on its own.”, the mark shown and no buttons. Not checked in a real WKWebView or WebView2.'),
    'startup-failed': ('Beta (jsdom-tested; app pull request #2310, web/src/desktop/loaderPage.test.ts: ‘repeated: says it stopped again, hides the mark and offers the three buttons’). '
                       'The test asserts the title “Orbyn restarted once and stopped again”, the line “The service keeps stopping, so Orbyn can’t open.”, the mark hidden, and Show log, Try again and Quit. Not checked in a real WKWebView or WebView2.'),
    'startup-failed-other': ('Beta (jsdom-tested; app pull request #2310, web/src/desktop/loaderPage.test.ts: ‘failed: shows the failure text, hides the mark and offers the three buttons’; ‘failed: shows the reason line as plain text, never as markup’). '
                             'The tests assert the title “Orbyn couldn’t start”, the line “The service didn’t start.”, the reason as one plain-text line (never markup), the mark hidden, and the three buttons. The same change fixed a bug where the mark stayed visible in the failed and repeated states. Not checked in a real WKWebView or WebView2.'),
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
    print('Pass 313: ' + msg); sys.exit(1)


def edit(page, i, fn):
    m = re.search(r'<section id="%s">((?:(?!</section>).)*)</section>' % i, page)
    if not m: return None
    sec = m.group(0)
    if PIN in sec: return 'done'
    cm = re.search(r'</h2>\s*<p[^>]*>', sec)
    if not cm: fail(i + ': caption')
    pe = sec.find('</p>', cm.end())
    sec = fn(sec, cm.end(), pe)
    return page[:m.start()] + sec + page[m.end():]


def main():
    pages = {P1: rd(P1), P2: rd(P2)}
    orig = dict(pages)
    jobs = {}
    for i, t in ADD.items(): jobs[i] = (lambda t: lambda sec, a, pe: sec[:pe] + ' ' + t + ' ' + PIN + sec[pe:])(t)
    jobs['snapshot-details'] = lambda sec, a, pe: sec[:pe] + ' ' + DETAILS_ADD + ' ' + PIN + sec[pe:]
    for i, t in STARTUP.items():
        def f(sec, a, pe, t=t, i=i):
            if '<span class="sbb-label">' in sec[:a]: fail(i + ': already labelled')
            sec = sec.replace('</h2>', '<span class="sbb-label">Beta</span></h2>', 1)
            a = sec.index('<p>', sec.index('</h2>')) + 3
            return sec[:a] + t + ' ' + sec[a:sec.index('</p>', a)] + ' ' + PIN + sec[sec.index('</p>', a):]
        jobs[i] = f
    done = 0
    for i, fn in jobs.items():
        hit = False
        for p in pages:
            r = edit(pages[p], i, fn)
            if r is None: continue
            hit = True
            if r == 'done': done += 1
            else: pages[p] = r
        if not hit: fail('missing section ' + i)
    if done == len(jobs):
        print('Pass 313: already applied'); return
    if done: fail('partly applied')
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
