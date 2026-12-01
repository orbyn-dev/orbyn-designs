#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 295: issue-write-title (app PR #2290) Planned -> Beta.

Edits ONLY artifacts/engineer-designs.html (page 1), section issue-write-title: label, the whole caption (built,
tests named, jsdom caveat, pin) and the Save button drawn off, because the built Save is off until the draft differs
from the title and the frame shows the opened editor with the title unchanged. Page 2 and the crew page are read only.
--out-page1/--out-page2/--out-crew use working copies; --dry-run writes nothing; a second run prints "already
applied"; a missing exact string exits 1 with nothing written. Page-1 size guard: fail at 16,600,000 bytes.
"""
import os, re, sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
SID = 'issue-write-title'
PIN = 'Pass 295 (app origin/main 8f818d136).'
LIMIT = 16_600_000
CAPTION = (
    'Beta. Built in app PR #2290 (web/src/features/issues/IssueEdit.tsx, IssueTitle). The title is the page bar’s heading; '
    'its pencil turns that heading into an input in the same bar, with Save and Cancel beside it, so no card and no dialog is '
    'added and the rest of the page does not move. Save is off until the draft differs from the title, and while the draft is '
    'empty (“The title cannot be empty.”), more than one line (“The title must be one line.”) or over 256 characters (“The title '
    'is over 256 characters.”): the sentence is a red line under the field. Save is one POST /api/issues/item/update with the title '
    'field through the page-wide one-write guard, so a second click, or another control’s write, sends nothing; the page shows the '
    'issue the service answered, so the heading changes only when the tracker stored it. Cancel or Escape sends nothing. A failed '
    'write keeps the draft in the bar and says why, then “Nothing changed.”; a first “no such route” says “This service does not '
    'offer editing yet. Nothing changed.”, keeps the draft, and the pencil goes back to a Planned pill. A title is text, never '
    'markup. The frame shows the opened editor with the title unchanged, so Save is off. Tests: IssueEdit.test.tsx, ‘edits the '
    'title: one write with the new title, and the page shows what the service answered’, ‘a failed title write loses nothing: the '
    'draft stays as typed, and the heading is as it was’, ‘cancel leaves the title alone and sends nothing’, ‘refuses an empty or '
    'over 256 character title on this side, before anything is sent’, ‘a title is text, never markup: it goes back as typed and is '
    'drawn as text’, ‘while the service does not offer the writes the title pencil is a Planned pill and nothing is sent’ and ‘a '
    'first title write that meets “no such route” says so, keeps the draft, and the pencil goes back to Planned’. The tests use the '
    'mock API (jsdom): nothing was run in a browser or on a real tracker. Every name, number and label in the frame is a sample. '
    'Source: app origin/main 8f818d136 (web/src/features/issues/IssueEdit.tsx, IssueDetail.tsx, IssueEdit.test.tsx; docs/issues.md, '
    '“Issue writes and list controls”). ' + PIN)
SAVE_OLD = '<span class="btn sm" role="button">Save</span><span class="ghost sm" role="button">Cancel</span><span class="sub">#412'
SAVE_NEW = '<span class="btn sm dis" role="button" aria-disabled="true">Save</span><span class="ghost sm" role="button">Cancel</span><span class="sub">#412'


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
    print('Pass 295: ' + msg); sys.exit(1)


def main():
    page1 = rd(P1)
    m = re.search(r'<section id="%s">.*?</section>' % SID, page1, re.S)
    if not m: fail('missing section ' + SID)
    sec = m.group(0)
    if PIN in sec:
        print('Pass 295: already applied (engineer-designs.html %d bytes)' % len(page1.encode('utf-8'))); return
    for name, old, new in (('label', '<span class="sbb-label">Planned</span>', '<span class="sbb-label">Beta</span>'),
                           ('save', SAVE_OLD, SAVE_NEW)):
        if sec.count(old) != 1: fail('%s expected once, found %d' % (name, sec.count(old)))
        sec = sec.replace(old, new)
    ps = re.findall(r'<p>.*?</p>', sec, re.S)
    if len(ps) != 1: fail('caption paragraph expected once, found %d' % len(ps))
    sec = sec.replace(ps[0], '<p>' + CAPTION + '</p>')
    out = page1[:m.start()] + sec + page1[m.end():]
    if bad(out) != bad(page1): fail('HTML balance changed')
    if dups(out) - dups(page1): fail('new duplicate ids')
    n = len(out.encode('utf-8'))
    if n >= LIMIT: fail('page 1 would be %d bytes, over the guard %d' % (n, LIMIT))
    for p, name in ((P2, 'engineer-designs-2.html'), (PC, 'crew-designs.html')):
        print('%s %d (unchanged)' % (name, len(rd(p).encode('utf-8'))))
    print('engineer-designs.html %d -> %d' % (len(page1.encode('utf-8')), n))
    if DRY: print('dry run: nothing written'); return
    with open(P1, 'w', encoding='utf-8', newline='') as f: f.write(out)


main()
