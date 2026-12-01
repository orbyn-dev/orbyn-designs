#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 286: one-assignee picker (app PR #2277) Planned -> Beta, three frames.

Edits ONLY artifacts/engineer-designs-2.html, sections issue-write-assignee-single-none/-one/-replace:
label, caption (built, tests named, jsdom-only caveat, pin) and, in -one and -replace, the Unassign row
drawn as the first radio row of the list (as built) instead of a separate row above it.
--out-page1/--out-page2/--out-crew use working copies; --dry-run writes nothing; a second run prints
"already applied"; a missing exact string prints which and exits 1 with nothing written.
"""
import os, re, sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 282 (app origin/main 72f1cf5a1).'
PIN2 = PIN + ' Pass 286 (app origin/main 2d7155141).'
IDS = ('none', 'one', 'replace')
RADIO = ('<span role="radio" aria-checked="false" style="display:flex;align-items:center;gap:8px;padding:3px 4px;'
         'border-radius:6px;font-size:12.5px;color:var(--t1)"><span style="width:15px;height:15px;border-radius:50%;'
         'flex:none;box-shadow:inset 0 0 0 1px var(--line2)"></span>%s</span>')
GROUP = ('<div role="radiogroup" aria-label="Assign one person" style="display:flex;flex-direction:column;gap:1px;'
         'max-height:208px;overflow:hidden">')
OLD_UN = ('<span role="button" style="display:flex;align-items:center;gap:8px;padding:3px 4px;border-radius:6px;'
          'font-size:12.5px;color:var(--t2)"><svg class="ic sm" aria-hidden="true"><use href="#i-minus"/></svg>Unassign</span>')
TESTS = ('Nothing was run on a real tracker and nothing in a browser: the tests are jsdom only (IssueEdit.test.tsx: '
         '‘on Linear with nobody assigned: radio rows, no Unassign row, nothing selected and Apply off’, ‘choosing a '
         'person selects only that one and Apply writes the one candidate id’, ‘with one assigned: that person is '
         'selected, Unassign is offered, Apply is off until the pick changes, and a new pick says it replaces’ and '
         '‘GitHub keeps the multiple-choice picker’).')
EDITS = (
    ('label', '<span class="sbb-label">Planned</span>', '<span class="sbb-label">Beta</span>'),
    ('caption start', 'Planned. Not built: the picker is the multiple-choice list of issue-write-assignees today. Lead ruling:',
     'Beta. Built in app PR #2277 (web/src/features/issues/IssueEdit.tsx): the multiple-choice list of issue-write-assignees '
     'stays for GitHub, GitLab and Forgejo, and Azure DevOps and Linear get a one-pick list. Lead ruling:'),
    ('unassign sentence', 'an Unassign row clears it,',
     'Unassign, the first radio row of the list when someone is assigned, clears it,'),
    ('tests sentence', 'Nothing was run on a real tracker.', TESTS),
    ('pin', PIN, PIN2),
)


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
    print('Pass 286: ' + msg); sys.exit(1)


def main():
    page2 = rd(P2)
    spans = {}
    for i in IDS:
        m = re.search(r'<section id="issue-write-assignee-single-%s">.*?</section>' % i, page2, re.S)
        if not m: fail('missing section issue-write-assignee-single-' + i)
        spans[i] = m
    if all('Pass 286 (app origin/main' in spans[i].group(0) for i in IDS):
        print('Pass 286: already applied (engineer-designs-2.html %d bytes)' % len(page2.encode('utf-8'))); return
    out = page2
    for i in IDS[::-1]:
        sec = spans[i].group(0)
        for name, old, new in EDITS:
            if sec.count(old) != 1: fail('%s: %s expected once, found %d' % (i, name, sec.count(old)))
            sec = sec.replace(old, new)
        if i != 'none':
            if sec.count(OLD_UN) != 1 or sec.count(GROUP) != 1: fail(i + ': Unassign row or radiogroup not found once')
            sec = sec.replace(OLD_UN, '').replace(GROUP, GROUP + RADIO.replace('%s', 'Unassign'))
        else:
            if 'Unassign' in sec.split('<div class="stage">')[1]: fail('none: stage has an Unassign row')
        out = out[:spans[i].start()] + sec + out[spans[i].end():]
    if bad(out) != bad(page2): fail('HTML balance changed')
    if dups(out) - dups(page2): fail('new duplicate ids')
    for p, name in ((P1, 'engineer-designs.html'), (PC, 'crew-designs.html')):
        print('%s %d (unchanged)' % (name, len(rd(p).encode('utf-8'))))
    print('engineer-designs-2.html %d -> %d' % (len(page2.encode('utf-8')), len(out.encode('utf-8'))))
    if DRY: print('dry run: nothing written'); return
    with open(P2, 'w', encoding='utf-8', newline='') as f: f.write(out)


main()
