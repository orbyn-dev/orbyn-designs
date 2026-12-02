#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 342: attention-thread and attention-narrow redrawn for Answer here (app #2338); attention-many(+narrow) noted unchanged. Idempotent; --dry-run; --out-page1/--out-page2."""
import os, re, sys
from html.parser import HTMLParser
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 342 (app origin/main 1f7a0d0e6).'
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
def fail(m): print('Pass 342: '+m); sys.exit(1)
def find(pages, i):
    for p,t in pages.items():
        for m in re.finditer(r'<section id="%s">((?:(?!</section>).)*)</section>' % i, t, re.S):
            if 'Moved to <a' not in m.group(0): return p, m
    fail('missing section '+i)

def rep(sec, old, new, fid, count=1):
    if sec.count(old) != count: fail('%s: expected %d of %r, found %d' % (fid, count, old[:80], sec.count(old)))
    return sec.replace(old, new)








DRIFT = (' Since app pull request #2338 an item that waits on a question also draws Answer here, and one that waits on a yes or no draws Yes and No, before Open terminal (attention-answer, attention-answer-yesno); a secret keeps Open terminal and Dismiss only. This frame has not been redrawn for that.')
QOLD = '<span class="ta-ln ta-q">&gt; Overwrite auth/redirect.ts with the new version? (y/N)</span>'
QNEW = '<span class="ta-ln ta-q">&gt; Which test command should I run to check the fix?</span>'
THREAD_ACTS_OLD = '<div class="pe-acts"><span class="btn">Open terminal</span><span class="ghost">Dismiss</span><span class="pe-r">Told you at 14:12</span></div>'
THREAD_ACTS_NEW = '<div class="pe-acts"><span class="btn">Answer here</span><span class="ghost">Open terminal</span><span class="ghost">Dismiss</span><span class="pe-r">Told you at 14:12</span></div>'
NARROW_ACTS_OLD = '<div class="pe-acts"><span class="btn">Open terminal</span><span class="ghost">Dismiss</span></div>'
NARROW_ACTS_NEW = '<div class="pe-acts"><span class="btn">Answer here</span><span class="ghost">Open terminal</span><span class="ghost">Dismiss</span></div>'
THREAD_NOTE = (' Redrawn in pass 342 for app pull request #2338 (AnswerControls.test.tsx, jsdom): the item here waits on a question, so its actions are Answer here, Open terminal and Dismiss, and “Told you at” stays; '
               'an item that waits on a yes or no draws Yes and No and “Sent to the terminal as y or n” instead (attention-answer-yesno), and a secret keeps Open terminal and Dismiss only.')
NARROW_NOTE = (' Redrawn in pass 342 for app pull request #2338: the item waits on a question, so Answer here comes first; “Told you at” stays hidden at this width (the container rule .ta-told); '
               'a yes or no item would draw Yes and No and its hint instead. No test measures the buttons at this width.')
MANY_NOTE = (' The item for several terminals draws one row each with Open only (TerminalAttention.tsx); Answer here and Yes and No (app pull request #2338) appear only on the item for a single waiting terminal, so this frame is unchanged.')
PLAN_OLD = 'Planned: Answer here, Yes and No (attention-answer, attention-answer-yesno: the service has no answer route) and an item for a terminal that'
PLAN_NEW = 'Built since app pull request #2338: Answer here and Yes and No (attention-answer, attention-answer-yesno). Planned: an item for a terminal that'
NAR_OLD = 'and Open terminal and Dismiss stay on one row.'
NAR_NEW = 'and Answer here, Open terminal and Dismiss stay on one row.'
def edit(sec, fid):
    if fid in ('attention-thread', 'attention-narrow'):
        sec = rep(sec, QOLD, QNEW, fid)
        if fid == 'attention-thread':
            sec = rep(sec, THREAD_ACTS_OLD, THREAD_ACTS_NEW, fid)
            sec = rep(sec, DRIFT, THREAD_NOTE, fid)
            sec = rep(sec, PLAN_OLD, PLAN_NEW, fid)
        else:
            sec = rep(sec, NARROW_ACTS_OLD, NARROW_ACTS_NEW, fid)
            sec = rep(sec, DRIFT, NARROW_NOTE, fid)
            sec = rep(sec, NAR_OLD, NAR_NEW, fid)
    else:
        sec = rep(sec, DRIFT, MANY_NOTE, fid)
    return sec
IDS = ['attention-thread', 'attention-narrow', 'attention-many', 'attention-many-narrow']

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
    if done == len(IDS): print('Pass 342: already applied'); return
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
