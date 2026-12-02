#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 320: Review and comments frames to the built send button (app 7cad37cbd: "Send all to engine" when every draft shows, "Send N to engine" when a filter hides some,
no button when the filter shows no draft); Planned label dropped from seven of them (review-comments-narrow keeps Planned: CSS only, no test); x-browser-start-profile and
x-browser-start-private flipped to Beta (StartView.test.tsx). Edits whichever page holds each section. --out-page1/--out-page2; --dry-run; second run "already applied";
a missing exact string exits 1, nothing written."""
import os, re, sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 320 (app origin/main ee01c18a1).'
PLANNED = '<span class="sbb-label">Planned</span>'
BETA = '<span class="sbb-label">Beta</span>'


def arg(n):
    return sys.argv[sys.argv.index(n) + 1] if n in sys.argv else None


DRY = '--dry-run' in sys.argv
P1 = os.path.abspath(arg('--out-page1') or os.path.join(ART, 'engineer-designs.html'))
P2 = os.path.abspath(arg('--out-page2') or os.path.join(ART, 'engineer-designs-2.html'))
OLD_SENT = ('Planned until Eng 1’s app change merges: the button reads Send N to engine, N being the drafts the filter shows, and sends only those; '
            'today the app reads Send all to engine and sends every draft, the ones a filter hides too.')
NEW_SENT = ('Built (app commit 7cad37cbd; web/src/features/panels/review/ReviewPanel.test.tsx: ‘sends only the drafts the file filter shows, and says how many’): the button reads Send all to engine when every draft shows '
            'and Send N to engine when a filter hides some, and sends only the drafts shown.')
RP = 'web/src/features/panels/review/ReviewPanel.test.tsx'
FC = 'web/src/features/panels/review/ForgeComments.test.tsx'
EXTRA = {
    'review-comments-drafts': ('Tests (jsdom): ' + RP + ' ‘lists drafts from files and diffs together and marks an out-of-date one’. The Not sent and Draft badges and the Edit and Delete text are not asserted.', True),
    'review-comments-mixed': ('Tests (jsdom): ' + RP + ' ‘shows the linked pull request’s unresolved and resolved threads, the resolved ones closed until asked’ and ' + FC + ' ‘lists unresolved threads on the pull request and keeps resolved ones behind a disclosure’; the mixed render is not tested as one screen, and “Waiting for the agent” is asserted nowhere.', True),
    'review-comments-narrow': ('No test asserts this layout: the path cut with an ellipsis and the buttons on their own row are CSS (review.css, a viewport media query, not the panel width) and jsdom cannot check them, so the frame stays Planned.', False),
    'review-comments-send-confirm': ('Tests (jsdom): ' + RP + ' ‘never sends on open: the confirm shows the one message and Cancel leaves every draft’ and ‘sends all drafts as ONE message in written order, then moves them to Open’; they assert “2 comments in 2 files”, the Cancel and Send 3 comments buttons and one message in written order. '
                                     'The dialog title, its paragraph and the per-file lines are not asserted. The sentence “Secrets in those lines are hidden first.” is in no source and is removed from the frame.', True),
    'review-forge-threads': ('Tests (jsdom): ' + FC + ' ‘cuts a long body at 400 characters and shows the rest behind Show more’, ‘lists a thread without a path or line…’ and ' + RP + ' ‘reads at most five linked pull requests, the open ones first’; the path-only README.md case and the Unknown author fallback are not asserted.', True),
    'review-forge-filtered': ('Tests (jsdom): ' + RP + ' ‘filters the forge comments by the file filter’ and ‘sends only the drafts the file filter shows, and says how many’; the head counts staying at the totals are not asserted.', True),
    'review-forge-loading': ('Test (jsdom): ' + RP + ' ‘waits for the forge read before saying there are no comments’; the drafts staying visible while the read is pending is not asserted.', True),
    'review-forge-error': ('Tests (jsdom): ' + RP + ' ‘says quietly when the pull request comments could not be read, keeps the drafts and reads again’ and ' + FC + ' ‘says quietly that the pull request comments could not be read and offers Try again’; the Drafts and Open groups beside the line are not asserted.', True),
}
SEND_OFF = 'With the filter showing no draft the button is disabled and reads Send 0 to engine.'
SEND_OFF_NEW = 'With the filter showing no draft the button is not drawn (ReviewPanel.test.tsx: ‘offers no send when the filter shows no draft’).'
SECRETS = ' Secrets in those lines are hidden first.'
STARTS = {
    'x-browser-start-profile': (
        'Planned: built in the web, no test names it (a Profile select is not in any test’s text), so it is labelled Planned until one does.',
        'Beta (jsdom-tested; app web/src/features/panels/browser/StartView.test.tsx: ‘offers the saved profiles, disables one in use, and reports the one chosen’, which asserts the Profile select, the option “None, ends with the tab”, a profile in use disabled, another enabled and the one chosen reported; '
        'also run in a real browser: web/e2e/real/browser-profile-choice.spec.ts ‘a named profile is chosen for a tab, held while it is open and released when it closes’).'),
    'x-browser-start-private': (
        'Planned: built in the web, no test asserts the private line (parity H40 is checked; its tests are SiteIcon.test.tsx “never remembers private icons or restores a public icon into a private tab” for the icon part only), so it is labelled Planned until one does.',
        'Beta (jsdom-tested; app web/src/features/panels/browser/StartView.test.tsx: ‘says a private tab keeps its pages out of history, and says nothing otherwise’, which asserts the line “This tab is private: its pages stay out of your history.”; '
        'that the page is created private and kept out of Recent pages is not asserted here; SiteIcon.test.tsx covers the icon part).'),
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
    print('Pass 320: ' + msg); sys.exit(1)


def sect(page, i):
    return re.search(r'<section id="%s">((?:(?!</section>).)*)</section>' % i, page)


def main():
    pages = {P1: rd(P1), P2: rd(P2)}
    orig = dict(pages)
    ids = list(EXTRA) + list(STARTS)
    owner = {}
    for i in ids:
        for p in pages:
            if sect(pages[p], i): owner[i] = p
        if i not in owner: fail('missing section ' + i)
    flags = [PIN in sect(pages[owner[i]], i).group(0) for i in ids]
    if all(flags): print('Pass 320: already applied'); return
    if any(flags): fail('partly applied')
    for i in ids:
        p = owner[i]; m = sect(pages[p], i); sec = m.group(0)
        if i in EXTRA:
            text, drop_planned = EXTRA[i]
            if sec.count(OLD_SENT) != 1: fail(i + ': planned sentence')
            sec = sec.replace(OLD_SENT, NEW_SENT)
            if i != 'review-forge-filtered':
                sec = re.sub(r'Send \d+ to engine', 'Send all to engine', sec)
            else:
                if sec.count(SEND_OFF) != 1: fail(i + ': send-off sentence')
                sec = sec.replace(SEND_OFF, SEND_OFF_NEW)
            if i == 'review-comments-send-confirm':
                if sec.count(SECRETS) != 1: fail(i + ': secrets sentence')
                sec = sec.replace(SECRETS, '')
            if sec.count(BETA + PLANNED) != 1: fail(i + ': labels')
            sec = sec.replace(BETA + PLANNED, BETA if drop_planned else PLANNED)
            extra = text
        else:
            old, new = STARTS[i]
            if sec.count(old) != 1: fail(i + ': caption sentence')
            sec = sec.replace(old, new)
            if sec.count(PLANNED) != 1: fail(i + ': label')
            sec = sec.replace(PLANNED, BETA)
            extra = ''
        a = sec.index('<p>', sec.index('</h2>')) + 3
        pe = sec.index('</p>', a)
        sec = sec[:pe].rstrip() + (' ' + extra if extra else '') + ' ' + PIN + sec[pe:]
        pages[p] = pages[p][:m.start()] + sec + pages[p][m.end():]
    for p in pages:
        for i in STARTS:
            pages[p] = re.sub(r'(<a href="#%s">[^<]*?) \(Planned\)(</a>)' % re.escape(i), r'\1\2', pages[p])
        if bad(pages[p]) != bad(orig[p]): fail('HTML balance changed in ' + p)
        if dups(pages[p]) - dups(orig[p]): fail('new duplicate ids')
    if len(pages[P1].encode('utf-8')) >= 16600000: fail('page 1 over the size guard')
    for p in pages: print('%s %d -> %d' % (os.path.basename(p), len(orig[p].encode()), len(pages[p].encode())))
    if DRY: print('dry run: nothing written'); return
    for p in pages:
        if pages[p] != orig[p]:
            with open(p, 'w', encoding='utf-8', newline='') as fh: fh.write(pages[p])


main()
