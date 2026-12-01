#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 287: New issue with no stored repository (app PR #2278) Planned -> Beta, two frames.

Edits ONLY artifacts/engineer-designs-2.html, sections issue-write-new-no-scope and -with-scope: label,
caption (built, tests named, caveat, pin). Stages stay byte-identical. --out-page1/--out-page2/--out-crew use
working copies; --dry-run writes nothing; a second run prints "already applied"; a missing exact string
exits 1 with nothing written.
"""
import os, re, sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 283 (app origin/main 72f1cf5a1).'
PIN2 = PIN + ' Pass 287 (app origin/main d90d6ca37).'
IDS = ('no-scope', 'with-scope')
TESTS = ('The tests are IssueCreate.test.tsx, ‘a connected tracker with no stored scope: New issue stays in place, dimmed, '
         'and a quiet line says where to fix it’ (the button is disabled and described by the line), ‘with a stored scope '
         'New issue is the normal button and there is no line’, ‘only GitHub connected, no scope: nothing is said, since its '
         'scope comes from the project’s remote’ and ‘a tab with no desktop shell is offered neither the button nor the '
         'line’. The Designer did not observe it in a browser, and nothing ran against a real tracker.')
COMMON = (
    ('label', '<span class="sbb-label">Planned</span>', '<span class="sbb-label">Beta</span>'),
    ('tests sentence', 'Nothing was run on a real tracker.', TESTS),
    ('pin', PIN, PIN2),
)
EDITS = {
    'no-scope': COMMON + (
        ('caption start', 'Planned. Not built: today the New issue button is simply absent when no connected tracker has a stored scope (IssueCreate.tsx NewIssue returns nothing; a person who connected GitLab or Forgejo sees no button and no reason). Lead ruling: say it.',
         'Beta. Built in app PR #2278 (IssueCreate.tsx, IssuesPage.tsx, issues.css). Before it the New issue button was simply absent when no connected tracker had a stored scope: a person who connected GitLab or Forgejo saw no button and no reason. Lead ruling: say it.'),
        ('repository row sentence', 'which is not built yet either; Engineering 1 builds that row first, then this state.',
         'which is not built yet (it waits on Engineering 2’s routes), so until then the line points at a place that cannot do it.'),
    ),
    'with-scope': COMMON + (
        ('caption start', 'Planned. The connected-with-scope state of the same page:', 'Beta. Built in app PR #2278. The connected-with-scope state of the same page:'),
        ('behaviour sentence', 'This is today’s built behaviour for a tracker with a scope; the frame is Planned only because it sits beside the unbuilt no-scope state above.',
         'It is the behaviour the page had before and keeps.'),
    ),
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
    print('Pass 287: ' + msg); sys.exit(1)


def main():
    page2 = rd(P2)
    spans = {}
    for i in IDS:
        m = re.search(r'<section id="issue-write-new-%s">.*?</section>' % i, page2, re.S)
        if not m: fail('missing section issue-write-new-' + i)
        spans[i] = m
    if all('Pass 287 (app origin/main' in spans[i].group(0) for i in IDS):
        print('Pass 287: already applied (engineer-designs-2.html %d bytes)' % len(page2.encode('utf-8'))); return
    out = page2
    for i in IDS[::-1]:
        sec = spans[i].group(0)
        for name, old, new in EDITS[i]:
            if sec.count(old) != 1: fail('%s: %s expected once, found %d' % (i, name, sec.count(old)))
            sec = sec.replace(old, new)
        out = out[:spans[i].start()] + sec + out[spans[i].end():]
    if bad(out) != bad(page2): fail('HTML balance changed')
    if dups(out) - dups(page2): fail('new duplicate ids')
    for p, name in ((P1, 'engineer-designs.html'), (PC, 'crew-designs.html')):
        print('%s %d (unchanged)' % (name, len(rd(p).encode('utf-8'))))
    print('engineer-designs-2.html %d -> %d' % (len(page2.encode('utf-8')), len(out.encode('utf-8'))))
    if DRY: print('dry run: nothing written'); return
    with open(P2, 'w', encoding='utf-8', newline='') as f: f.write(out)


main()
