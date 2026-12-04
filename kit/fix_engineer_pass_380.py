#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 380: 25 chip-less frames the app does not draw get a Planned chip and a plain label. Idempotent; --dry-run; --out-page1/--out-page2."""
import os, re, sys
from html.parser import HTMLParser
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 380 (app origin/main be68c06d8).'
def arg(n): return sys.argv[sys.argv.index(n) + 1] if n in sys.argv else None
DRY = '--dry-run' in sys.argv
P1 = os.path.abspath(arg('--out-page1') or os.path.join(ART, 'engineer-designs.html'))
P2 = os.path.abspath(arg('--out-page2') or os.path.join(ART, 'engineer-designs-2.html'))
P3 = os.path.abspath(arg('--out-crew') or os.path.join(ART, 'crew-designs.html'))

def rd(p):
    with open(p, encoding='utf-8', newline='') as f: return f.read()
class Bal(HTMLParser):
    V = {'area','base','br','col','embed','hr','img','input','link','meta','param','source','track','wbr'}
    def __init__(s): super().__init__(convert_charrefs=False); s.st=[]; s.bad=[]
    def handle_starttag(s,t,a):
        if t not in s.V: s.st.append(t)
    def handle_endtag(s,t):
        if t in s.V: return
        if s.st and s.st[-1]==t: s.st.pop()
        else: s.bad.append(t)
def bad(x): b=Bal(); b.feed(x); return len(b.bad)+len(b.st)
def dups(x):
    ids=re.findall(r'\sid="([^"]+)"',x); return {i for i in ids if ids.count(i)>1}
def fail(m): print('Pass 380: '+m); sys.exit(1)
def find(pages, i):
    for p,t in pages.items():
        for m in re.finditer(r'<section id="%s">((?:(?!</section>).)*)</section>' % i, t, re.S):
            if 'Moved to <a' not in m.group(0): return p, m
    fail('missing section '+i)

def rep(sec, old, new, fid, count=1):
    if sec.count(old) != count: fail('%s: expected %d of %r, found %d' % (fid, count, old[:80], sec.count(old)))
    return sec.replace(old, new)
IDS = ['welcome-history-none', 'welcome-reopen']
CHIP = '<span class="sbb-label">Beta</span>'
H = 'web/src/features/onboarding/WelcomeHistoryNone.test.tsx'
R = 'web/src/features/onboarding/WelcomeReopen.test.tsx'
CAPS = {
 'welcome-history-none': ('Beta: built (app #2487, merge be68c06d8; jsdom only, no real-browser run). When the scan finds no past sessions, step 3 of 3 says \u201cBring in your agent history\u201d and \u201cOrbyn didn\u2019t find past sessions from Claude Code or Codex on this computer. You can look again later in Settings \u203a Providers.\u201d with Back, Scan again and Finish. '
  'Tests (' + H + '): \u201cwelcome-history-none: an empty scan says so plainly instead of closing the welcome\u201d (the stage), \u201cwelcome-history-none: Scan again reads the scan once more and opens the import step when it finds sessions\u201d, \u201cwelcome-history-none: Scan again that finds nothing stays on the empty step\u201d and \u201cwelcome-history-none: Finish ends the welcome, and Back returns to the access step\u201d. Not asserted: the window around the step. '),
 'welcome-reopen': ('Beta: built (app #2487, merge be68c06d8; jsdom only, no real-browser run). Settings \u203a General has a Welcome steps row: \u201cTwo steps are unfinished: Add a project and Agent history.\u201d, the button Continue where I left off, and a Finished steps row listing Agents. '
  'Tests (' + R + '): \u201cwelcome-reopen: Settings General lists the unfinished steps and the finished ones with a check\u201d (the stage), \u201cwelcome-reopen: Continue where I left off opens the first unfinished step on home\u201d, \u201cwelcome-reopen: reopened at the history step the steps read the scan before saying anything\u201d, \u201cwelcome-reopen: skipping never marks a step done, so a closed welcome still lists every step it left\u201d, \u201cwelcome-reopen: the command palette has a Welcome steps command, and the Welcome command still opens the page\u201d, \u201cwelcome-reopen: a failed scan on reopening says it could not look, not that nothing exists, and Scan again recovers\u201d, \u201cwelcome-reopen: reopening after an import that left sessions behind scans again so they can be retried\u201d, \u201cwelcome-reopen: the skills library alone does not finish the project step\u201d and \u201cwelcome-reopen: Back after a failed reopened scan, then Continue with a successful empty scan, says nothing was found rather than that it could not look\u201d. Not drawn in this frame: the command palette item and the reopened welcome steps. Not asserted: the rest of the Settings page around the row. '),
}
def edit(sec, fid):
    h1 = sec.index('</h2>')
    if 'sbb-label' in sec[:h1] or 'class="st ' in sec[:h1]: fail('%s: title already has a chip' % fid)
    sec = sec[:h1] + CHIP + sec[h1:]
    a = sec.index('<p>', sec.index('</h2>')) + 3
    return sec[:a] + CAPS[fid][0] + sec[a:]
def main():
    pages = {P: rd(P) for P in (P1, P2)}; orig = dict(pages)
    done = 0
    for fid in IDS:
        p, m = find(pages, fid); sec = m.group(0)
        if PIN in sec: done += 1; continue
        sec = edit(sec, fid)
        a = sec.index('<p>', sec.index('</h2>')) + 3; pe = sec.index('</p>', a)
        sec = sec[:pe].rstrip() + ' ' + PIN + sec[pe:]
        pages[p] = pages[p][:m.start()] + sec + pages[p][m.end():]
    if done == len(IDS): print('Pass 380: already applied'); return
    if done: fail('partly applied')
    for q in pages:
        if bad(pages[q]) != bad(orig[q]): fail('HTML balance changed')
        if dups(pages[q]) - dups(orig[q]): fail('new duplicate ids')
    if len(pages[P1].encode()) >= 16600000: fail('size guard')
    for q in pages: print(os.path.basename(q), len(orig[q].encode()), '->', len(pages[q].encode()))
    if DRY: print('dry run: nothing written'); return
    for q in pages:
        if pages[q] != orig[q]:
            with open(q, 'w', encoding='utf-8', newline='') as fh: fh.write(pages[q])
main()
