#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 366: t3gap-issue-detail-closed draws the closed time in the header line (app #2379). Idempotent; --dry-run; --out-page1/--out-page2."""
import os, re, sys
from html.parser import HTMLParser
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 366 (app origin/main 120e2b0d2).'
def arg(n): return sys.argv[sys.argv.index(n) + 1] if n in sys.argv else None
DRY = '--dry-run' in sys.argv
P1 = os.path.abspath(arg('--out-page1') or os.path.join(ART, 'engineer-designs.html'))
P2 = os.path.abspath(arg('--out-page2') or os.path.join(ART, 'engineer-designs-2.html'))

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
def fail(m): print('Pass 366: '+m); sys.exit(1)
def find(pages, i):
    for p,t in pages.items():
        for m in re.finditer(r'<section id="%s">((?:(?!</section>).)*)</section>' % i, t, re.S):
            if 'Moved to <a' not in m.group(0): return p, m
    fail('missing section '+i)

def rep(sec, old, new, fid, count=1):
    if sec.count(old) != count: fail('%s: expected %d of %r, found %d' % (fid, count, old[:80], sec.count(old)))
    return sec.replace(old, new)

















EDITS = [
 ('</svg>Closed as not planned</span></span></div><div class="cols">',
  '</svg>Closed as not planned</span><span style="margin-left:12px">closed 3 hr. ago</span></span></div><div class="cols">'),
 ('and the state word with its glyph, “Closed as not planned”, with no close time. The time sits in the Facts card,',
  'and the state word with its glyph, “Closed as not planned”, then “closed 3 hr. ago” (app pull request #2379; the header drew no close time before it). The time also sits in the Facts card,'),
 ('the header line holding the state word and no “ago”,',
  'the header line holding the state word (written before #2379, which adds “closed … ago” after it; Engineering 4 is updating the spec),'),
 ('Withdrawn: “the header meta line adds closed 3 hours ago”, which the app never drew;', 'Withdrawn in pass 362 and drawn again since #2379: “the header meta line adds closed 3 hours ago”;'),
 ("jsdom, IssueDetail.test.tsx: ‘keeps a closed issue",
  "jsdom, IssueDetail.test.tsx: ‘says when a closed issue was closed in the header line, after its state, and only for a closed issue with a date’ (the item “closed 2 days ago” follows the “Closed” item in the header line) and ‘says nothing of a close time in the header line when the tracker gives no date, or the issue is open’; ‘keeps a closed issue"),
]
def edit(sec, fid):
    for old, new in EDITS: sec = rep(sec, old, new, fid)
    return sec
IDS = ['t3gap-issue-detail-closed']

def main():
    pages = {P1: rd(P1), P2: rd(P2)}; orig = dict(pages)
    done = 0
    for fid in IDS:
        p, m = find(pages, fid); sec = m.group(0)
        if PIN in sec: done += 1; continue
        sec = edit(sec, fid)
        a = sec.index('<p>', sec.index('</h2>')) + 3; pe = sec.index('</p>', a)
        sec = sec[:pe].rstrip() + ' ' + PIN + sec[pe:]
        pages[p] = pages[p][:m.start()] + sec + pages[p][m.end():]
    if done == len(IDS): print('Pass 366: already applied'); return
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
