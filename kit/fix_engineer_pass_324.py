#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 324 (Lead ruling): t3gap-tracker-token-rejected and t3gap-tracker-host-unreachable are redrawn as the built state: the row chip is "Needs attention" and the service's own
sentence says why; the service sends no rejected/unreachable kind. Both -> Beta (TrackerTokens.test.tsx). Edits whichever page holds each section. --out-page1/--out-page2; --dry-run;
second run "already applied"; a missing exact string exits 1, nothing written."""
import os, re, sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 324 (app origin/main 3e08c3306).'
PLANNED = '<span class="sbb-label">Planned</span>'
BETA = '<span class="sbb-label">Beta</span>'


def arg(n):
    return sys.argv[sys.argv.index(n) + 1] if n in sys.argv else None


DRY = '--dry-run' in sys.argv
P1 = os.path.abspath(arg('--out-page1') or os.path.join(ART, 'engineer-designs.html'))
P2 = os.path.abspath(arg('--out-page2') or os.path.join(ART, 'engineer-designs-2.html'))
TEST = 'web/src/features/issues/TrackerTokens.test.tsx: ‘lists the five trackers with the state and the one action that fits each’'
EDITS = {
    't3gap-tracker-token-rejected': [
        ('Planned: the app has no Rejected chip. The rows come from the keychain alone (see issues-linear-connect-needs-attention for what is built); a token the tracker refuses can only show once reading is built. The tracker answered that the token is no good. The banner says what happened and what to do, in two actions: Replace… and Remove….',
         'Beta (jsdom-tested; app ' + TEST + '). The service sends one reason sentence for a tracker that is not working and no kind, so the row chip is “Needs attention” and the service’s own words say why (the test uses “Linear did not accept the token.”; here GitLab’s). '
         'There is no Rejected chip. The row offers Replace… and the saved connection keeps Remove…. The sentence is the service’s and is drawn as text.'),
        ('The Issues list shows the same state in that tracker’s section while the other trackers still list.',
         'The Issues list draws a tracker that cannot be read as a strip above the rows while the other trackers still list (issues-list-failed-github).'),
        ('GitLab didn’t accept the saved token. Replace it or remove it.', 'GitLab did not accept the token.'),
        ('Saved in your keychain · gitlab.com. GitLab rejected the token.', 'Saved in your keychain · gitlab.com'),
        ('<i class="sd"></i>Rejected</span>', '<i class="sd"></i>Needs attention</span>'),
    ],
    't3gap-tracker-host-unreachable': [
        ('Planned: the app has no Can’t reach chip. The rows come from the keychain alone (see issues-linear-connect-needs-attention for what is built); an address that does not answer can only show once reading is built. When the address of a Forgejo, self-hosted GitLab or Azure DevOps tracker does not answer (a typo, a server that is down, no network to it), the row says Can’t reach instead of Rejected, because the token may be fine. The banner names the address. Retry asks again; Replace… edits the address or the token. The Issues list shows that tracker as Unavailable while the others still list.',
         'Beta (jsdom-tested; app ' + TEST + '). When the address of a Forgejo, self-hosted GitLab or Azure DevOps tracker does not answer (a typo, a server that is down, no network to it), the service says so in one sentence that names the address (“Orbyn could not reach git.orbyn.dev. Check the address, or try again.”, the sentence the test asserts) and sends no kind, so the row chip is “Needs attention”, not “Can’t reach”, and the row offers Retry. '
         'The Issues list draws a tracker that cannot be read as a strip above the rows while the others still list (issues-list-failed-github).'),
        ('Saved in your keychain · git.orbyn.dev. No answer from that address.', 'Saved in your keychain · git.orbyn.dev'),
        ('<i class="sd"></i>Can’t reach</span>', '<i class="sd"></i>Needs attention</span>'),
    ],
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
    print('Pass 324: ' + msg); sys.exit(1)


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
    if all(flags): print('Pass 324: already applied'); return
    if any(flags): fail('partly applied')
    for i, edits in EDITS.items():
        p = owner[i]; m = sect(pages[p], i); sec = m.group(0)
        for old, new in edits:
            if sec.count(old) != 1: fail('%s: %r expected once, found %d' % (i, old[:70], sec.count(old)))
            sec = sec.replace(old, new)
        if sec.count(PLANNED) != 1: fail(i + ': label')
        sec = sec.replace(PLANNED, BETA)
        a = sec.index('<p>', sec.index('</h2>')) + 3
        pe = sec.index('</p>', a)
        sec = sec[:pe].rstrip() + ' ' + PIN + sec[pe:]
        pages[p] = pages[p][:m.start()] + sec + pages[p][m.end():]
    for p in pages:
        for i in EDITS:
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
