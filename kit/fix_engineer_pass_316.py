#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 316: Eng 4's real-browser runs written into the frames. issue-tracker-repository-* (9 frames, tracker-repository.spec.ts, app #2308), issue-write-title (#2292),
issue-write-assignee-single-one/-replace (#2272, #2285), t3gap-thread-link-issue-partial (#2259). read-failed names the tracker as built.
Edits whichever page holds each section. --out-page1/--out-page2; --dry-run; second run "already applied"; a missing exact string exits 1, nothing written."""
import os, re, sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 316 (app origin/main 36579c5d6).'


def arg(n):
    return sys.argv[sys.argv.index(n) + 1] if n in sys.argv else None


DRY = '--dry-run' in sys.argv
P1 = os.path.abspath(arg('--out-page1') or os.path.join(ART, 'engineer-designs.html'))
P2 = os.path.abspath(arg('--out-page2') or os.path.join(ART, 'engineer-designs-2.html'))
MOCK = 'The tests use the mock API (jsdom): nothing was run in a browser or on a real tracker.'
SPEC = 'web/e2e/real/tracker-repository.spec.ts'
REPO = {
    'empty': ('empty: Repository, None chosen, Choose…, and the reason New issue is off; no row for GitHub or an unconnected tracker', ''),
    'set': ('set: choosing one writes one bind, then the row shows it with Change… and Remove; Change… preselects it with Save off; Remove unbinds with a 204', ''),
    'choose': ('choose: the list is the connection\'s repositories, one pick, Save is off until the pick changes; Cancel writes nothing', ' The fixture lists two repositories where this frame draws three.'),
    'no-match': ('no-match: a filter that finds nothing keeps its text, says No repository matches. and Save is off', ' The build also draws a clear (×) button in the filter.'),
    'none': ('none: a connection with no repository says No repository to choose from. with the filter drawn and Save off', ''),
    'refused': ('refused: the service refuses a pick that left the list, the editor stays open on it and says nothing changed', ' The red line reads “That scope is not part of this connection. Nothing changed.” (the service’s 400 sentence and the page’s own), under the radios, with Save enabled again.'),
    'choose-cut': ('choose-cut: 100 repositories and a quiet line say the list is cut; the filter (at most 64 characters) reaches one that was cut', ' The list scrolls (about eight rows are visible at once) with “Showing the first 100. Type to narrow the list.” under it.'),
    'loading': ('loading: one quiet Loading repositories… line, no filter and no rows yet, Save off, and Cancel works', ''),
    'read-failed': ('read-failed: a tracker that does not answer reads Couldn’t read the repositories. with the service\'s words and Retry; Save is off and the editor stays open', ' The service’s sentence names the tracker (here GitLab: “GitLab did not answer.”; the real run used Linear), and the editor keeps Retry, Cancel and an off Save.'),
}
EDITS = {}  # id -> [(old, new, count)]
for k, (title, extra) in REPO.items():
    new = ('The jsdom tests use the mock API. Also run in a real browser by Engineering 4: ' + SPEC + ', app pull request #2308 (Chromium against a real orbynd with stand-in trackers, not a real tracker), test ‘' + title + '’; '
           'the screenshot is output/frame-evidence/issue-tracker-repository-' + k + '.png in the app workspace; the words match the frame.' + extra)
    EDITS['issue-tracker-repository-' + k] = [(MOCK, new, 1)]
EDITS['issue-tracker-repository-read-failed'].append(('Couldn’t read the repositories. The tracker did not answer.', 'Couldn’t read the repositories. GitLab did not answer.', 1))
EDITS['issue-write-title'] = [(MOCK, 'The jsdom tests use the mock API. Also run in a real browser by Engineering 4: web/e2e/real/issues-title.spec.ts, app pull request #2292 (Chromium against a real orbynd with a stand-in gh, not a real tracker): '
                               '‘the title pencil saves one update carrying only the title’, ‘a blank or whitespace-only title is refused on the page and nothing is sent’, ‘a 257 character title is refused on the page, and exactly 256 characters is saved’, '
                               '‘Cancel and Escape restore the heading and send nothing’, ‘a refused write keeps the draft, sends nothing by itself, and a second Save once the refusal is gone succeeds’ and ‘an unchanged title cannot be saved and sends nothing’. No screenshot is saved yet.', 1)]
ASSIGN_OLD = 'Nothing was run on a real tracker and nothing in a browser: the tests are jsdom only (IssueEdit.test.tsx:'
ASSIGN_NEW = 'The jsdom tests (IssueEdit.test.tsx:'
ASSIGN_REAL = ('Also run in a real browser by Engineering 4 against a real orbynd with a stand-in tracker, not a real Linear or Azure DevOps: web/e2e/real/linear-issue-page.spec.ts and web/e2e/real/azure-issue-page.spec.ts, app pull requests #2272 and #2285: '
               '‘the assignee picker moves the one assignee, and one issueUpdate carries the user id’ and ‘the assignee picker offers one person at a time with an Unassign row, and Unassign clears the assignee in one issueUpdate’ (the Azure DevOps titles say “one write” and “the person\'s unique name”). No screenshot is saved yet.')
for k in ('one', 'replace'):
    EDITS['issue-write-assignee-single-' + k] = [(ASSIGN_OLD, ASSIGN_NEW, 1), ('and ‘GitHub keeps the multiple-choice picker’).', 'and ‘GitHub keeps the multiple-choice picker’) use the mock API. ' + ASSIGN_REAL, 1)]
EDITS['t3gap-thread-link-issue-partial'] = [('The tests use the mock API: nothing ran against a real service or tracker, and nothing was run in a browser.',
                                             'The jsdom tests use the mock API. The strip, Retry and the all-failed block also ran in a real browser by Engineering 4 against a real orbynd with a stand-in tracker: web/e2e/real/issue-find-failed-tracker.spec.ts, app pull request #2259 '
                                             '(‘find names the tracker that did not answer, and the Link dialog shows one strip, Retry and the all-failed block’). No screenshot is saved yet.', 1)]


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
    print('Pass 316: ' + msg); sys.exit(1)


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
    if all(flags): print('Pass 316: already applied'); return
    if any(flags): fail('partly applied')
    for i, edits in EDITS.items():
        p = owner[i]; m = sect(pages[p], i); sec = m.group(0)
        for old, new, c in edits:
            if sec.count(old) != c: fail('%s: %r expected %d, found %d' % (i, old[:70], c, sec.count(old)))
            sec = sec.replace(old, new)
        a = sec.index('<p>', sec.index('</h2>')) + 3
        pe = sec.index('</p>', a)
        sec = sec[:pe].rstrip() + ' ' + PIN + sec[pe:]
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
