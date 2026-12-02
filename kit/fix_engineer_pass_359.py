#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 359: review-comments-narrow Beta on Eng 1 real-browser spec (#2369); device-agent-off caption prefix. Idempotent; --dry-run; --out-page1/--out-page2."""
import os, re, sys
from html.parser import HTMLParser
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 359 (app origin/main 44c172373).'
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
def fail(m): print('Pass 359: '+m); sys.exit(1)
def find(pages, i):
    for p,t in pages.items():
        for m in re.finditer(r'<section id="%s">((?:(?!</section>).)*)</section>' % i, t, re.S):
            if 'Moved to <a' not in m.group(0): return p, m
    fail('missing section '+i)

def rep(sec, old, new, fid, count=1):
    if sec.count(old) != count: fail('%s: expected %d of %r, found %d' % (fid, count, old[:80], sec.count(old)))
    return sec.replace(old, new)

















SPEC = ("Beta (real layout at 320 px, mock Playwright spec web/e2e/review-comments-narrow.spec.ts, app #2369: ‘review-comments-narrow: at 320 px the actions wrap under the text, the path shortens from the left and Send all to engine has its own row’; "
 "it asserts the path is cut from the left with an ellipsis (direction rtl, text-overflow ellipsis, overflowing its box), the draft’s Edit and Delete sit under its text, nothing scrolls sideways, and Send all to engine takes its own row under the Drafts heading; sent (Open) comments carry no actions, as the frame draws; "
 "the own-row rule is CSS under max-width 360px, a viewport query, and at a phone width the panel is put away on resize and reached through Details). ")
OLD_NOT = "Not covered: the 320 px layout. The path cut with an ellipsis and the buttons on their own row are CSS (review.css, a viewport media query, not the panel width), and jsdom cannot check them. They need a real-browser spec (Engineering 1), so the frame stays Planned."
NEW_NOT = "The jsdom tests do not check layout; the spec above does."
def edit(sec, fid):
    if fid == 'review-comments-narrow':
        sec = rep(sec, 'Review and comments: narrow panel<span class="sbb-label">Planned</span>', 'Review and comments: narrow panel<span class="sbb-label">Beta</span>', fid)
        sec = rep(sec, '<p>Waits on an app PR: At the 320 px minimum', '<p>' + SPEC + 'At the 320 px minimum', fid)
        sec = rep(sec, OLD_NOT, NEW_NOT, fid)
    else:
        sec = rep(sec, '<p>Planned (Needs owner hardware: the thread is', '<p>Needs owner hardware: Planned (the thread is', fid)
    return sec
IDS = ['review-comments-narrow', 'device-agent-off']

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
    if done == len(IDS): print('Pass 359: already applied'); return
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
