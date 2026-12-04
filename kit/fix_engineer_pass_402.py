#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 402: editor-large: a fourth state (open in full failed, Try again), status bar without LF when nothing was read, CSV note. Idempotent; --dry-run."""
import json, os, re, sys
from html.parser import HTMLParser
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 402 (app origin/main 87575a375).'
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
def fail(m): print('Pass 402: '+m); sys.exit(1)
def find(pages, i):
    for p,t in pages.items():
        for m in re.finditer(r'<section id="%s">((?:(?!</section>).)*)</section>' % i, t, re.S):
            if 'Moved to <a' not in m.group(0): return p, m
    fail('missing section '+i)

def rep(sec, old, new, fid, count=1):
    if sec.count(old) != count: fail('%s: expected %d of %r, found %d' % (fid, count, old[:80], sec.count(old)))
    return sec.replace(old, new)
FID = 'editor-large'
CAP_OLD = 'Three states are drawn, top to bottom in the order the person meets them: paused over the limit (Open anyway), opened in full, and too large to open here.'
CAP_NEW = ('Four states are drawn, top to bottom in the order the person meets them: paused over the limit (Open anyway), opened in full, too large to open here, and an open in full that failed (the reason, and Try again). Pass 402 rulings for the web build (Eng 1, app PR #2534): a failed open shows an error banner with the service’s reason and a Try again button, and the file stays unopened; when nothing was read the status bar reads “CSV · UTF-8”, without a line-ending, because none is known; a CSV opened in full keeps its Preview, Source and Edit views and wears the same notice above them. The 32 MiB figure is a constant in the page because the 413 carries no limit field.')
LF = '<span>CSV · UTF-8 · LF</span>'
def main():
    pages = {P: rd(P) for P in (P1, P2)}; orig = dict(pages)
    p, m = find(pages, FID); sec = m.group(0)
    if PIN in sec: print('Pass 402: already applied'); return
    sec = rep(sec, CAP_OLD, CAP_NEW, FID)
    k = sec.index('<div class="stage">') + len('<div class="stage">')
    end = sec.rindex('</div></section>')
    inner = sec[k:end + len('</div>') - len('</div>')]
    marker = '<div class="app uni has-side"'
    parts = inner.split(marker)
    if len(parts) != 4: fail('expected 3 apps, found %d' % (len(parts) - 1))
    pre, paused, full, large = parts
    if LF not in paused or LF not in large: fail('status bar not found')
    paused2 = paused.replace(LF, '<span>CSV · UTF-8</span>')
    large2 = large.replace(LF, '<span>CSV · UTF-8</span>')
    BAN = '<div class="banner " style="margin:6px 0"><svg class="ic sm" aria-hidden="true"><use href="#i-info"/></svg><div><b style="font-weight:500">Not opened · 14.2 MiB.</b> Over the 4 MiB limit, so nothing was read. Open anyway loads the whole file.</div><div class="end"><span class="ghost sm">Open anyway</span></div></div>'
    if BAN not in paused: fail('paused banner not found')
    failed = paused2.replace(BAN, '<div class="banner err" style="margin:6px 0"><svg class="ic sm" aria-hidden="true"><use href="#i-info"/></svg><div><b style="font-weight:500">Could not open the whole file · 14.2 MiB.</b> The service could not read it just now. Sample reason.</div><div class="end"><span class="ghost sm">Try again</span></div></div>').replace('No content: the service answered truncated.', 'No content.')
    new_inner = pre + marker + paused2 + marker + full + marker + large2 + marker + failed
    sec = sec[:k] + new_inner + sec[end:]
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
