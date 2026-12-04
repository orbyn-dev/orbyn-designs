#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 405: editor-large plain-words body lines and the service limit on the refusal (app #2543, #2544). Idempotent; --dry-run."""
import json, os, re, sys
from html.parser import HTMLParser
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 405 (app origin/main 8cabd74bd).'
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
def fail(m): print('Pass 405: '+m); sys.exit(1)
def find(pages, i):
    for p,t in pages.items():
        for m in re.finditer(r'<section id="%s">((?:(?!</section>).)*)</section>' % i, t, re.S):
            if 'Moved to <a' not in m.group(0): return p, m
    fail('missing section '+i)

def rep(sec, old, new, fid, count=1):
    if sec.count(old) != count: fail('%s: expected %d of %r, found %d' % (fid, count, old[:80], sec.count(old)))
    return sec.replace(old, new)

PAUSED = 'Open anyway</span></div></div><div class="pd-code" style="color:var(--t3);padding:14px">'
TRY = 'Try again</span></div></div><div class="pd-code" style="color:var(--t3);padding:14px">'
OLD = 'No content: the service answered truncated.'
EDITS = [
 (PAUSED + OLD, PAUSED + 'Nothing is shown until you open it in full.'),
 (TRY + OLD, TRY + 'Nothing is shown. Try again to open it in full.'),
 ('<div class="pd-code" style="color:var(--t3);padding:14px">No content.</div>', '<div class="pd-code" style="color:var(--t3);padding:14px">This file can’t be opened here.</div>'),
 ('The 32 MiB figure is a constant in the page today; the service is adding limit_bytes to the 413, after which the page shows the service’s own figure.',
  'The too-large banner shows the service’s own limit and size (limit_bytes and size on the 413) when both are positive numbers, and falls back to 32 MiB and the file’s own size when they are not; the stage draws the 32 MiB case, which is today’s figure. Under the banner the body line is plain words: “Nothing is shown until you open it in full.” when paused, “Nothing is shown. Try again to open it in full.” when an open in full failed, and “This file can’t be opened here.” when refused.'),
 ('an open in full that fails is shown with the reason and can be tried again”.',
  'an open in full that fails is shown with the reason and can be tried again”; “editor-large: the paused file’s body line points at Open anyway, in plain words”; “editor-large: the failed open’s body line points at Try again, and the paused line is gone”; “editor-large: a refusal that carries limit_bytes and size names the service\'s own limit, not 32 MiB”; “editor-large: a refusal with a limit_bytes that is not a positive number falls back to 32 MiB”. The titles “a file over 4 MiB opens nothing…”, “a file over 32 MiB is refused…” and “an open in full that fails…” now also check the body lines (“Nothing is shown until you open it in full.”; “This file can’t be opened here.” with no “No content” text; “Nothing is shown. Try again to open it in full.”). Not asserted: the stage draws only the 32 MiB case, not a service limit other than 32 MiB'),
]
def main():
    pages = {P: rd(P) for P in (P1, P2)}; orig = dict(pages)
    p, m = find(pages, 'editor-large'); sec = m.group(0)
    if PIN in sec: print('Pass 405: already applied'); return
    for o, n_ in EDITS: sec = rep(sec, o, n_, 'editor-large')
    a_ = sec.index('<p>', sec.index('</h2>')) + 3; pe = sec.index('</p>', a_)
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
