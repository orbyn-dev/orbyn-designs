#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 315 (Lead rulings): review-gate frames x-gate-running/-passed/-selected/-error are "Not for the beta: no spec yet"; explorer-op-drag-large Planned -> Beta
(app PR #2311, 446cfc176); attention-answer and attention-answer-yesno stay Planned with the ruling (core adds the route; a secret prompt is not answerable there).
Edits whichever page holds each section. --out-page1/--out-page2; --dry-run; second run "already applied"; a missing exact string exits 1, nothing written."""
import os, re, sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 315 (app origin/main 446cfc176).'


def arg(n):
    return sys.argv[sys.argv.index(n) + 1] if n in sys.argv else None


DRY = '--dry-run' in sys.argv
P1 = os.path.abspath(arg('--out-page1') or os.path.join(ART, 'engineer-designs.html'))
P2 = os.path.abspath(arg('--out-page2') or os.path.join(ART, 'engineer-designs-2.html'))
GATE = 'Not for the beta: no spec yet for what the review gate reviews or who runs the review (Lead ruling, pass 315); nothing in the app draws it. '
GATES = ['x-gate-running', 'x-gate-passed', 'x-gate-selected', 'x-gate-error']
ATT = (' Lead ruling, pass 315: the service answer route is to be added by core, and the frame stays Planned until the route and the field exist. '
       'A prompt for a secret is never answerable here: the item would say “Open the terminal to answer this one.” with Open terminal, and has no field or Yes and No.')
ATTS = ['attention-answer', 'attention-answer-yesno']
DRAG_EDITS = [
    ('Planned: the service looks through a folder', 'Beta (service and real-browser tested; app pull request #2311): the service looks through a folder', 1),
    ('a folder over 20,000 entries (“This folder is too large to move here.”; no test)',
     'a folder with more than 20,000 entries inside, counted exactly over all levels and not counting the folder itself (“This folder is too large to move here.”, 400 invalid_input; orbynd test a_folder_above_twenty_thousand_entries_is_refused_and_stays_in_place against the real service, and core test a_folder_of_exactly_the_cap_moves_and_one_more_is_refused_in_place)', 1),
    ('The service’s 20,000-entry limit (write.rs) has no test of its own, so this frame stays Planned until one exists.',
     'The toast form on the web side is checked in a real browser by web/e2e/real/explorer-drag-move.spec.ts; the 20,000-entry refusal itself is covered by the two service tests above, not by that spec.', 1),
]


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
    print('Pass 315: ' + msg); sys.exit(1)


def sect(page, i):
    return re.search(r'<section id="%s">((?:(?!</section>).)*)</section>' % i, page)


def main():
    pages = {P1: rd(P1), P2: rd(P2)}
    orig = dict(pages)
    ids = GATES + ATTS + ['explorer-op-drag-large']
    owner = {}
    for i in ids:
        for p in pages:
            if sect(pages[p], i): owner[i] = p
        if i not in owner: fail('missing section ' + i)
    flags = [PIN in sect(pages[owner[i]], i).group(0) for i in ids]
    if all(flags): print('Pass 315: already applied'); return
    if any(flags): fail('partly applied')

    def apply(i, fn):
        p = owner[i]; m = sect(pages[p], i); sec = fn(m.group(0))
        pages[p] = pages[p][:m.start()] + sec + pages[p][m.end():]

    def cap(sec, pre='', post=''):
        a = sec.index('<p>', sec.index('</h2>')) + 3
        pe = sec.index('</p>', a)
        return sec[:a] + pre + sec[a:pe].rstrip() + post + ' ' + PIN + sec[pe:]
    for i in GATES: apply(i, lambda s: cap(s, GATE))
    for i in ATTS: apply(i, lambda s: cap(s, '', ATT))

    def drag(sec):
        for old, new, c in DRAG_EDITS:
            if sec.count(old) != c: fail('drag: %r expected %d, found %d' % (old[:60], c, sec.count(old)))
            sec = sec.replace(old, new)
        if sec.count('<span class="sbb-label">Planned</span>') != 1: fail('drag label')
        sec = sec.replace('<span class="sbb-label">Planned</span>', '<span class="sbb-label">Beta</span>')
        return cap(sec)
    apply('explorer-op-drag-large', drag)
    for p in pages:
        pages[p] = re.sub(r'(<a href="#explorer-op-drag-large">[^<]*?) \(Planned\)(</a>)', r'\1\2', pages[p])
        if bad(pages[p]) != bad(orig[p]): fail('HTML balance changed in ' + p)
        if dups(pages[p]) - dups(orig[p]): fail('new duplicate ids')
    if len(pages[P1].encode('utf-8')) >= 16600000: fail('page 1 over the size guard')
    for p in pages: print('%s %d -> %d' % (os.path.basename(p), len(orig[p].encode()), len(pages[p].encode())))
    if DRY: print('dry run: nothing written'); return
    for p in pages:
        if pages[p] != orig[p]:
            with open(p, 'w', encoding='utf-8', newline='') as fh: fh.write(pages[p])


main()
