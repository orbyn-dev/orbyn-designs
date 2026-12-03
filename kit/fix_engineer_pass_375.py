#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 375: two new frames: the delete row with a partial measurement, and the dialog with two kinds of kept worktree. Idempotent. Idempotent; --dry-run; --out-page1/--out-page2."""
import os, re, sys
from html.parser import HTMLParser
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 375 (app origin/main 346b24852).'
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
def fail(m): print('Pass 375: '+m); sys.exit(1)
def find(pages, i):
    for p,t in pages.items():
        for m in re.finditer(r'<section id="%s">((?:(?!</section>).)*)</section>' % i, t, re.S):
            if 'Moved to <a' not in m.group(0): return p, m
    fail('missing section '+i)

def rep(sec, old, new, fid, count=1):
    if sec.count(old) != count: fail('%s: expected %d of %r, found %d' % (fid, count, old[:80], sec.count(old)))
    return sec.replace(old, new)
SRC = 's-x-worktrees-delete-reasons'
LINE = 'Removes 4 worktrees that match a cleanup rule (2.1 GB) from disk. 1 more has uncommitted changes and is kept.'
KEPT = '<div class="kv"><span>Kept</span><b>1 with uncommitted changes</b></div>'
VARIANTS = {
 'worktrees-delete-reasons-partial': (
  'Settings · Worktrees: delete row, size measured only in part',
  'Waits on an app PR: orbyn-engineering #2481 builds the delete row. When some worktrees could not be sized, the row says so on the same line: “Removes 4 worktrees that match a cleanup rule (at least 2.1 GB) from disk; measured only in part.” and the kept sentence follows it. The figure becomes a floor, so the dialog does not repeat a size. Sample data. ',
  {LINE: 'Removes 4 worktrees that match a cleanup rule (at least 2.1 GB) from disk; measured only in part. 1 more has uncommitted changes and is kept.'}),
 'worktrees-delete-reasons-kept-split': (
  'Settings · Worktrees: kept worktrees, two reasons',
  'Waits on an app PR: orbyn-engineering #2481 builds the delete row. A worktree is kept when it has uncommitted changes and also when another thread uses it, so the row names both: “1 more has uncommitted changes and 1 more is in use by another thread; both are kept.” Wording by count: one kind only is “1 more has uncommitted changes and is kept.” or “2 more have uncommitted changes and are kept.”, and “1 more is in use by another thread and is kept.” or “2 more are in use by another thread and are kept.”; with both kinds each half takes its own singular or plural and the sentence ends “; both are kept.”. The dialog’s Kept line lists the same two groups. A single eligible worktree reads “Removes 1 worktree that matches a cleanup rule”. With nothing eligible the row draws nothing. Sample data. ',
  {LINE: 'Removes 4 worktrees that match a cleanup rule (2.1 GB) from disk. 1 more has uncommitted changes and 1 more is in use by another thread; both are kept.',
   KEPT: '<div class="kv"><span>Kept</span><b>1 with uncommitted changes, 1 in use by another thread</b></div>'}),
}
IDS = ['s-x-' + k for k in VARIANTS]
def build(fid, srcsec):
    title, cap, reps = VARIANTS[fid[4:]]
    sec = srcsec.replace('id="%s"' % SRC, 'id="%s"' % fid, 1)
    for old, new in reps.items():
        if sec.count(old) != 1: fail('%s: expected one %r' % (fid, old[:60]))
        sec = sec.replace(old, new)
    h0 = sec.index('<h2>') + 4; h1 = sec.index('<span class="sbb-label">')
    sec = sec[:h0] + title + sec[h1:]
    a = sec.index('<p>', sec.index('</h2>')) + 3; pe = sec.index('</p>', a)
    sec = sec[:a] + cap + 'Pass 375 (app origin/main 346b24852).' + sec[pe:]
    return sec
def main():
    pages = {P: rd(P) for P in (P1, P2)}; orig = dict(pages)
    p, m = find(pages, SRC)
    if all(('id="%s"' % f) in pages[p] for f in IDS): print('Pass 375: already applied'); return
    if any(('id="%s"' % f) in pages[p] for f in IDS): fail('partly applied')
    t = pages[p]
    new = ''.join(build(f, m.group(0)) for f in IDS)
    t = t[:m.end()] + new + t[m.end():]
    toc = re.search(r'<nav class="toc".*?</nav>', t, re.S)
    link = re.search(r'<a href="#%s">[^<]*</a>' % re.escape(SRC), toc.group(0))
    entries = ''.join('<a href="#%s">%s</a>' % (f, VARIANTS[f[4:]][0]) for f in IDS)
    t = t[:toc.start()] + toc.group(0)[:link.end()] + entries + toc.group(0)[link.end():] + t[toc.end():]
    pages[p] = t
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
