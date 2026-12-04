#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 401: pb-k26-cadence: the cadence hint drops the 0-turns-the-job-off clause (the field minimum is 1). Idempotent; --dry-run."""
import json, os, re, sys
from html.parser import HTMLParser
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 401 (app origin/main 87575a375).'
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
def fail(m): print('Pass 401: '+m); sys.exit(1)
def find(pages, i):
    for p,t in pages.items():
        for m in re.finditer(r'<section id="%s">((?:(?!</section>).)*)</section>' % i, t, re.S):
            if 'Moved to <a' not in m.group(0): return p, m
    fail('missing section '+i)

def rep(sec, old, new, fid, count=1):
    if sec.count(old) != count: fail('%s: expected %d of %r, found %d' % (fid, count, old[:80], sec.count(old)))
    return sec.replace(old, new)
FID = 'pb-k26-cadence'
OLD_H = 'Saver waits 3 times longer, Performance half as long, never under one minute; a time set to 0 turns that job off.'
NEW_H = 'Saver waits 3 times longer, Performance half as long, never under one minute.'
OLD = 'never under one minute, and a stored 0 turns the job off.'
NEW = ('never under one minute. The page cannot turn a job off: each interval field has a minimum of 1 and the service refuses 0, so the hint under the profile no longer says that a time set to 0 turns the job off (decided by the Lead; no 0 = off behaviour in the beta). The hint reads exactly: \u201cSaver waits 3 times longer, Performance half as long, never under one minute.\u201d The two rows keep their own hints, \u201cBackground git fetch period\u201d and \u201cHow often providers are checked\u201d. Built (app #2529, merge 87575a375): BackgroundPauseBlock.tsx prints this sentence. Tests (vitest, jsdom only; no layout or colour is measured): BackgroundIntervals.test.tsx \u201cunder Saver the interval rows keep the stored 5 and the hint says Saver waits 3 times longer\u201d; the sentence is also the CADENCE constant in BackgroundPauseBlock.test.tsx, asserted by \u201cprints the cadence sentence and the fixed pause rules verbatim\u201d.')
def main():
    pages = {P: rd(P) for P in (P1, P2)}; orig = dict(pages)
    p, m = find(pages, FID); sec = m.group(0)
    if PIN in sec: print('Pass 401: already applied'); return
    sec = rep(sec, OLD, NEW, FID)
    sec = rep(sec, OLD_H, NEW_H, FID, count=sec.count(OLD_H))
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
