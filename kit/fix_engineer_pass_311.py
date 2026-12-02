#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 311: Issues paging real-run caveats (app PR #2301, Eng 4) and t3gap-issues-list-all Planned -> Beta (app PR #2302, Eng 1).

Edits ONLY artifacts/engineer-designs.html, eight sections: t3gap-issues-list-all (Beta, TrackerList.test.tsx), t3gap-issues-list-tracker-menu (fixed
badges GH/GL/FJ/AZ/LN as built; real run), issues-list-built-more, t3gap-issues-paging-more/-loading/-last/-error/-phone (real-browser spec
web/e2e/real/issues-paging.spec.ts, #2301). --out-page1/--out-page2/--out-crew working copies; --dry-run; second run "already applied";
a missing exact string exits 1 with nothing written.
"""
import os, re, sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
APP = 'a6a2a5690'
PIN = 'Pass 311 (app origin/main %s).' % APP
OLD_RUN = ('Real run by Eng 4 (issues-paging.spec.ts: Chromium against the real service, a GitLab stand-in with 130 issues and a stand-in gh; '
           'screenshots output/frame-evidence/, named by frame id, in the app workspace).')
NEW_RUN = ('Real run by Eng 4 (web/e2e/real/issues-paging.spec.ts, app pull request #2301: Chromium against the real service, a GitLab stand-in with 130 issues and a stand-in gh; '
           'screenshots output/frame-evidence/, named by frame id; 12 of 12 passed on the box).')
NOT_RERUN = 'it was not re-run in a browser.'
RERUN = ('it also passes in the real-browser spec: the failed state keeps the rows, shows “GitLab can’t be reached: GitLab did not answer.” with Retry and Load more below, '
         'and a second Load more asks page 2 again with the same cursor and appends (t3gap-issues-paging-error-retried.png).')
ALL_OLD = ('Planned (not covered by one test: no test merges GitHub, Azure DevOps, Forgejo and Linear rows with a GitLab token that was turned down in one list; '
           'each tracker’s rows are tested alone in TrackerRows.test.tsx, app pull request #2298).')
ALL_NEW = ('Beta (jsdom-tested; app pull request #2302, TrackerList.test.tsx: ‘draws five trackers\' rows in one list, newest update first, with the closed wording, and a strip for the tracker that is turned down’; '
           'each tracker’s rows are also tested alone in TrackerRows.test.tsx, app pull request #2298). Nothing was run in a browser.')
GI_OLD = ('The frame draws the badges GH, GL, FJ, AZ and LN; the build draws the first two letters of the name today (GI for both GitHub and GitLab) until the change asked of Engineering 1 merges.')
GI_NEW = ('The frame draws the badges GH, GL, FJ, AZ and LN, as built since app pull request #2302 (TrackerList.test.tsx: ‘draws one fixed two-letter badge per tracker, and the five are distinct (GitHub and GitLab are not both GI)’).')
MENU_NB_OLD = 'Nothing was run in a browser. The test asserts'
MENU_NB_NEW = 'The test is jsdom; the menu itself was run in a real browser (see the real-run sentence below). The test asserts'
# id -> list of (old, new); the pin is appended to each section's first caption paragraph
EDITS = {
    't3gap-issues-list-all': [(ALL_OLD, ALL_NEW), ('(here GitLab: the saved token was rejected)', '(here GitLab: “GitLab did not answer.”, as in the test)'),
                              ('</b> GitLab didn’t accept the saved token.</div>', '</b> GitLab did not answer.</div>')],
    't3gap-issues-list-tracker-menu': [(GI_OLD, GI_NEW), (MENU_NB_OLD, MENU_NB_NEW), (OLD_RUN, NEW_RUN)],
    'issues-list-built-more': [(OLD_RUN, NEW_RUN), (NOT_RERUN, RERUN),
                               ('Both are jsdom-tested; the second was not re-run in a browser.', 'Both are jsdom-tested; the second also passes in the real-browser spec (issues-paging.spec.ts, app pull request #2301).')],
    't3gap-issues-paging-more': [(OLD_RUN, NEW_RUN)],
    't3gap-issues-paging-loading': [],
    't3gap-issues-paging-last': [],
    't3gap-issues-paging-error': [(OLD_RUN, NEW_RUN), (NOT_RERUN, RERUN)],
    't3gap-issues-paging-phone': [(OLD_RUN, NEW_RUN), (NOT_RERUN, RERUN)],
}
ADD = {  # sentences appended to frames that had no real-run sentence
    't3gap-issues-paging-loading': NEW_RUN + ' The Load more button is busy with aria-busy while the page loads and a second press sends nothing (t3gap-issues-paging-loading.png).',
    't3gap-issues-paging-last': NEW_RUN + ' The list ends after the last page: no Load more row and no empty row (t3gap-issues-paging-last.png).',
}
BETA = {'t3gap-issues-list-all'}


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
    print('Pass 311: ' + msg); sys.exit(1)


def main():
    page = rd(P1)
    spans = {}
    for i in EDITS:
        m = re.search(r'<section id="%s">.*?</section>' % i, page, re.S)
        if not m: fail('missing section ' + i)
        spans[i] = m
    if all(PIN in spans[i].group(0) for i in EDITS):
        print('Pass 311: already applied (engineer-designs.html %d bytes)' % len(page.encode('utf-8'))); return
    out = page
    for i in sorted(EDITS, key=lambda k: -spans[k].start()):
        sec = spans[i].group(0)
        for old, new in EDITS[i]:
            if sec.count(old) != 1: fail('%s: %r expected once, found %d' % (i, old[:60], sec.count(old)))
            sec = sec.replace(old, new)
        cm = re.search(r'</h2>\s*<p[^>]*>', sec)
        if not cm: fail(i + ': caption paragraph')
        pe = sec.find('</p>', cm.end())
        sec = sec[:pe] + (' ' + ADD[i] if i in ADD else '') + ' ' + PIN + sec[pe:]
        if i in BETA:
            if sec.count('<span class="sbb-label">Planned</span>') != 1: fail(i + ': label')
            sec = sec.replace('<span class="sbb-label">Planned</span>', '<span class="sbb-label">Beta</span>')
            sec = re.sub(r' \(Planned\)(<span class="sbb-label">)', r'\1', sec, count=1)
        out = out[:spans[i].start()] + sec + out[spans[i].end():]
    for i in BETA:
        out = re.sub(r'(<a href="#%s">[^<]*?) \(Planned\)(</a>)' % re.escape(i), r'\1\2', out)
    if bad(out) != bad(page): fail('HTML balance changed')
    if dups(out) - dups(page): fail('new duplicate ids')
    if len(out.encode('utf-8')) >= 16600000: fail('page 1 over the size guard')
    print('engineer-designs-2.html %d, crew-designs.html %d (unchanged)' % (len(rd(P2).encode()), len(rd(PC).encode())))
    print('engineer-designs.html %d -> %d' % (len(page.encode('utf-8')), len(out.encode('utf-8'))))
    if DRY: print('dry run: nothing written'); return
    with open(P1, 'w', encoding='utf-8', newline='') as f: f.write(out)


main()
