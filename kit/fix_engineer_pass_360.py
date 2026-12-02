#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 360: transcript-attach-dropped-count Beta on app #2373. Idempotent; --dry-run; --out-page1/--out-page2."""
import os, re, sys
from html.parser import HTMLParser
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 360 (app origin/main ee467ce20).'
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
def fail(m): print('Pass 360: '+m); sys.exit(1)
def find(pages, i):
    for p,t in pages.items():
        for m in re.finditer(r'<section id="%s">((?:(?!</section>).)*)</section>' % i, t, re.S):
            if 'Moved to <a' not in m.group(0): return p, m
    fail('missing section '+i)

def rep(sec, old, new, fid, count=1):
    if sec.count(old) != count: fail('%s: expected %d of %r, found %d' % (fid, count, old[:80], sec.count(old)))
    return sec.replace(old, new)

















HEAD_OLD = 'Composer: transcript attached, some messages left out<span class="st planned" style="vertical-align:middle;margin-left:8px"><i class="sd"></i>Planned</span>'
HEAD_NEW = 'Composer: transcript attached, some messages left out<span class="sbb-label">Beta</span>'
CAP_OLD_START = '<p>Waits on an app PR: the service already answers how many messages it dropped; the web chip shows only the message count (no open parity row; B43 is closed). Planned: the service answers how many messages it dropped from the file '
CAP_NEW_START = ('<p>Beta (jsdom-tested; app #2373, web/src/features/thread/composer/TranscriptShelf.test.tsx: ‘says how many messages the service left out of the file, and nothing when it left none out’ asserts the chip text “· 212 messages · 2 left out” and “· 40 messages” with nothing after it when none were dropped, and no “0 left out”; TranscriptShelf.tsx). Not asserted: the line “Attached to your next message only.” is covered by ‘says a kept transcript rides on the next message only’, and the chip’s placement in the composer is not asserted by this test. The service answers how many messages it dropped from the file '
 )
CAP_REP2 = ('The chip would say how many were left out: “· 212 messages · 2 left out”', 'The chip says how many were left out: “· 212 messages · 2 left out”')
CAP_REP3 = ('Not built: the composer keeps the count and drops the rest of the answer. Only the left-out count is planned; the line under the chip, “Attached to your next message only.”, is built.', 'The codes and message places in the answer are not shown; only the left-out count is drawn.')
def edit(sec, fid):
    sec = rep(sec, HEAD_OLD, HEAD_NEW, fid)
    sec = rep(sec, CAP_OLD_START + '(TranscriptAttachAnswer.dropped', CAP_NEW_START + '(TranscriptAttachAnswer.dropped', fid)
    sec = rep(sec, CAP_REP2[0], CAP_REP2[1], fid)
    sec = rep(sec, CAP_REP3[0], CAP_REP3[1], fid)
    return sec
IDS = ['transcript-attach-dropped-count']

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
    if done == len(IDS): print('Pass 360: already applied'); return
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
