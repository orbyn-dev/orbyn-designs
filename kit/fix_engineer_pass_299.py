#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 299: comment peek (4 frames) Planned -> Beta, add-project no-host Planned -> Beta, add-project options/publish
kept Planned with the reason. Edits ONLY artifacts/engineer-designs-2.html. The README note in the three add-project
stages now reads as built ("a first commit"). Evidence: Eng 1's audit and the Designer's read of app origin/main d237f2b0a.
--out-page1/--out-page2/--out-crew use working copies; --dry-run writes nothing; second run "already applied";
a missing exact string exits 1 with nothing written.
"""
import os, re, sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 299 (app origin/main d237f2b0a).'
FE = 'FileEditor.test.tsx'
PM = 'commentPeekModel.test.ts'
NOBR = 'Nothing was run in a browser: these are jsdom tests, and jsdom has no layout. '
OFF = ('Planned, built but off: the dialog draws the publish row only when PUBLISH_OFFERED is true (newProjectCreation.ts), '
       'and it is false, so the built web never draws this frame; today the dialog looks like add-project-new-no-host. '
       'The tests mock it on (AddProjectPalette.publish.test.tsx). ')
FRAMES = {
    'editor-comment-peek': ('Beta (jsdom-tested; app pull requests #1997 and #2061, ' + FE + ': ‘opens a comment peek card from the line’s dot, with the author, '
        'text and one Remove (D19)’, ‘opens the peek card from its dot with Enter and with Space, and Esc returns to the dot’, ‘keeps one peek card open at a '
        'time, and a line with several comments stacks them’ and ‘does not trap Tab in the peek card, and closes on an outside click’). ' + NOBR +
        'That the card sits under the line and covers the lines below it is not asserted. ', 'Planned. '),
    'editor-comment-peek-stale': ('Beta (jsdom-tested; app pull requests #1997 and #2061, ' + FE + ': ‘shows a stale comment on its original line with Out of date '
        'and Was, and only Remove as its act’ and ‘marks a file comment out of date when its text is edited, and never re-points it’). ' + NOBR +
        'The last sentence, that a comment whose lines are all still there follows them to new numbers, is not asserted by these tests. ', 'Planned. '),
    'editor-comment-peek-flip': ('Beta (tested as numbers only; app pull requests #1997 and #2061, ' + PM + ' peekPlacement: ‘flips above the line when below has '
        'less room than the card needs’, ‘keeps the card below when it exactly fills the room under the line’, ‘flips at one pixel past the exact fit’). '
        'No test renders the flipped card: nothing was run in a browser, and jsdom has no layout. ', 'Planned. '),
    'editor-comment-peek-narrow': ('Beta (tested as numbers only; app pull requests #1997 and #2061, ' + PM + ' peekBox: ‘starts at the code’s edge and is at most 420 px '
        'wide’ and ‘takes both 16 px margins when the body is too narrow for a 420 px card’). No test renders the card at a narrow width, so the wrapping '
        'of the Was line is not asserted; nothing was run in a browser. ', 'Planned. '),
    'add-project-new-no-host': ('Beta (jsdom-tested; app pull request #2059; NewProjectDialog.noPublish.test.tsx: ‘draws the Icon row and Create project, withholds the '
        'publish row, and still creates the project’; AddProjectPalette.publish.test.tsx: ‘leaves the publish row out when GitHub is not signed in’). This is what the '
        'built dialog draws today for everyone, because PUBLISH_OFFERED is false. Nothing was run in a browser; the “Created in … Change” line is not asserted. ', 'Planned. '),
    'add-project-new-options': (OFF, 'Planned. '),
    'add-project-new-publish': (OFF, 'Planned. '),
}
NOTE_OLD = 'Creates a folder with a README and an initial commit, so worktrees work.'
NOTE_NEW = 'Creates a folder with a README and a first commit, so worktrees work.'
BETA = {'editor-comment-peek', 'editor-comment-peek-stale', 'editor-comment-peek-flip', 'editor-comment-peek-narrow', 'add-project-new-no-host'}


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
    print('Pass 299: ' + msg); sys.exit(1)


def main():
    page2 = rd(P2)
    spans = {}
    for i in FRAMES:
        m = re.search(r'<section id="%s">.*?</section>' % i, page2, re.S)
        if not m: fail('missing section ' + i)
        spans[i] = m
    if all('Pass 299 (app origin/main' in spans[i].group(0) for i in FRAMES):
        print('Pass 299: already applied (engineer-designs-2.html %d bytes)' % len(page2.encode('utf-8'))); return
    out = page2
    for i in sorted(FRAMES, key=lambda k: -spans[k].start()):
        sec = spans[i].group(0)
        new, old = FRAMES[i]
        if sec.count('</h2><p>' + old) != 1: fail('%s: caption start expected once' % i)
        sec = sec.replace('</h2><p>' + old, '</h2><p>' + new)
        if i in BETA:
            if sec.count('<span class="sbb-label">Planned</span>') != 1: fail(i + ': label')
            sec = sec.replace('<span class="sbb-label">Planned</span>', '<span class="sbb-label">Beta</span>')
        if i.startswith('add-project'):
            if sec.count(NOTE_OLD) != 1: fail(i + ': README note expected once')
            sec = sec.replace(NOTE_OLD, NOTE_NEW)
        if sec.count('Sample data. Pass 229 note.') < 1: fail(i + ': pin anchor')
        sec = sec.replace('Pass 229 note.', 'Pass 229 note. ' + PIN, 1)
        out = out[:spans[i].start()] + sec + out[spans[i].end():]
    if bad(out) != bad(page2): fail('HTML balance changed')
    if dups(out) - dups(page2): fail('new duplicate ids')
    for p, name in ((P1, 'engineer-designs.html'), (PC, 'crew-designs.html')):
        print('%s %d (unchanged)' % (name, len(rd(p).encode('utf-8'))))
    print('engineer-designs-2.html %d -> %d' % (len(page2.encode('utf-8')), len(out.encode('utf-8'))))
    if DRY: print('dry run: nothing written'); return
    with open(P2, 'w', encoding='utf-8', newline='') as f: f.write(out)


main()
