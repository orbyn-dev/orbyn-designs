#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 397: s-worktrees: Delete settled worktrees is drawn on the page (app #2521). Idempotent; --dry-run; --out-page1/--out-page2."""
import json, os, re, sys
from html.parser import HTMLParser
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 397 (app origin/main d87007daa).'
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
def fail(m): print('Pass 397: '+m); sys.exit(1)
def find(pages, i):
    for p,t in pages.items():
        for m in re.finditer(r'<section id="%s">((?:(?!</section>).)*)</section>' % i, t, re.S):
            if 'Moved to <a' not in m.group(0): return p, m
    fail('missing section '+i)

def rep(sec, old, new, fid, count=1):
    if sec.count(old) != count: fail('%s: expected %d of %r, found %d' % (fid, count, old[:80], sec.count(old)))
    return sec.replace(old, new)
FID = 's-worktrees'
CAP_OLD = ' then the Delete settled worktrees action (Planned on this page: today the same deletion is Delete now on Maintenance, which lists the settled worktrees in its dialog).'
CAP_NEW = ' then the Delete settled worktrees row, beside the cleanup rule (the same deletion is also Delete now on Maintenance).'
CV_OLD = 'Caveats: Not asserted: the setup-script row (absent in app; Planned in stage); Days field.'
CV_NEW = ('Caveats: Not asserted: the setup-script row (absent in app; Planned in stage); Days field. #2521 adds one line to the same test: “Delete settled worktrees” is visible in the Worktrees section. That is only the row title; its Delete… button, the confirm step and the held-reasons text are not asserted there (they are covered in DeleteWorktreesRow.test.tsx and DeleteWorktrees.test.tsx, whose row line reads “Removes N worktrees that match a cleanup rule (size) from disk. 1 more has uncommitted changes and is kept.”).')
CHIP_OLD = 'Delete settled worktrees<span class="st planned" style="margin-left:8px;vertical-align:middle"><i class="sd"></i>Planned</span></b><small>Removes 4 settled worktrees (2.1 GB) from disk.'
CHIP_NEW = 'Delete settled worktrees</b><small>Removes 4 worktrees that match a cleanup rule (2.1 GB) from disk.'
def main():
    pages = {P: rd(P) for P in (P1, P2)}; orig = dict(pages)
    p, m = find(pages, FID); sec = m.group(0)
    if PIN in sec: print('Pass 397: already applied'); return
    sec = rep(sec, CAP_OLD, CAP_NEW, FID)
    sec = rep(sec, CV_OLD, CV_NEW, FID)
    sec = rep(sec, CHIP_OLD, CHIP_NEW, FID, count=sec.count(CHIP_OLD) or 1)
    a = sec.index('<p>', sec.index('</h2>')) + 3; pe = sec.index('</p>', a)
    sec = sec[:pe].rstrip() + ' ' + PIN + sec[pe:]
    pages[p] = pages[p][:m.start()] + sec + pages[p][m.end():]
    for q in pages:
        if bad(pages[q]) != bad(orig[q]): fail('HTML balance changed')
        if dups(pages[q]) - dups(orig[q]): fail('new duplicate ids')
    if len(pages[P1].encode()) > 16600000: fail('page 1 too large')
    for q in pages: print(os.path.basename(q), len(orig[q].encode()), '->', len(pages[q].encode()))
    if DRY: print('dry run: nothing written'); return
    for q in pages:
        if pages[q] != orig[q]:
            with open(q, 'w', encoding='utf-8', newline='') as fh: fh.write(pages[q])
main()
