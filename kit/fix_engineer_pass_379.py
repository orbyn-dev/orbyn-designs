#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 379: 25 chip-less frames the app does not draw get a Planned chip and a plain label. Idempotent; --dry-run; --out-page1/--out-page2."""
import os, re, sys
from html.parser import HTMLParser
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 379 (app origin/main db2162f2d).'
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
def fail(m): print('Pass 379: '+m); sys.exit(1)
def find(pages, i):
    for p,t in pages.items():
        for m in re.finditer(r'<section id="%s">((?:(?!</section>).)*)</section>' % i, t, re.S):
            if 'Moved to <a' not in m.group(0): return p, m
    fail('missing section '+i)

def rep(sec, old, new, fid, count=1):
    if sec.count(old) != count: fail('%s: expected %d of %r, found %d' % (fid, count, old[:80], sec.count(old)))
    return sec.replace(old, new)
IDS = ['pr-detail-none']
CHIP = '<span class="sbb-label">Beta</span>'
CAP = ('Beta: built (app #2488, merge db2162f2d; jsdom only, no real-browser run). A branch with no pull request opens a page that says \u201cNo pull request for fix/login\u201d with the project name, a drafted Title, the line \u201c2 files changed, +4 \u22123, not pushed.\u201d, and the buttons Open a pull request and Push (web/src/features/pulls/detail/BranchNoPull.tsx, read through GET /api/projects/{id}/branches/detail). '
       'Tests (web/src/features/pulls/detail/BranchNoPull.test.tsx): \u201cpr-detail-none: names the branch and project, drafts the title and counts what changed\u201d (the stage), \u201cpr-detail-none: Open a pull request opens the git dialog with the title as typed\u201d, \u201cpr-detail-none: Push opens the push dialog, and closing it reads the branch again\u201d, \u201cpr-detail-none: with no thread on the branch there is nothing to push from\u201d, \u201cpr-detail-none: a thread in the project checkout does not claim the branch\u201d, \u201cpr-detail-none: the change summary shows loading, then the counts\u201d, \u201cpr-detail-none: a failed diff read offers a retry and keeps the push state\u201d, \u201cpr-detail-none: a successful empty diff is not an error\u201d and \u201cpr-detail-none: a failed read offers a retry\u201d; and, in PullsPage.test.tsx, \u201cpr-detail-none: the branch address opens the page for a branch with no pull request\u201d. Not drawn in this frame: the loading, failed, empty-diff and no-thread states, and the git dialogs. Not asserted: the Pull requests tab and the left bar around the page. The sentence about GitHub in the old caption is not tested. ')
def edit(sec, fid):
    h1 = sec.index('</h2>')
    if 'sbb-label' in sec[:h1] or 'class="st ' in sec[:h1]: fail('title already has a chip')
    sec = sec[:h1] + CHIP + sec[h1:]
    a = sec.index('<p>', sec.index('</h2>')) + 3
    return sec[:a] + CAP + sec[a:]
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
    if done == len(IDS): print('Pass 379: already applied'); return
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
