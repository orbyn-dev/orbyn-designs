#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 410: one skills count (37) in t-skills, t-skills-empty, t-skills-no-match and t-skill. Idempotent; --dry-run."""
import os, re, subprocess, sys
from html.parser import HTMLParser
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
APP = '/Users/anhdang/Documents/Github/orbyn-engineering/repo/orbyn-engineering'
def arg(n): return sys.argv[sys.argv.index(n) + 1] if n in sys.argv else None
DRY = '--dry-run' in sys.argv
P1 = os.path.abspath(arg('--out-page1') or os.path.join(ART, 'engineer-designs.html'))
PIN = 'Pass 410 (skills sample count 37 in every t-skills frame).'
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
def fail(m): print('Pass 410: '+m); sys.exit(1)
def main():
    pages = {P: rd(P) for P in (P1,)}; orig = dict(pages); t = pages[P1]
    if PIN in t: print('Pass 410: already applied'); return
    for fid, edits in (('t-skills', [('Skills<span class="n">39</span>', 'Skills<span class="n">37</span>')]), ('t-skills-no-match', [('0 of 41', '0 of 37')]), ('t-skill', [('Skills<span class="n">39</span>', 'Skills<span class="n">37</span>')])):
        m = re.search(r'<section id="%s">((?:(?!</section>).)*)</section>' % fid, t, re.S)
        if not m: fail('missing '+fid)
        sec = m.group(0)
        for o, n_ in edits:
            if o not in sec: fail('%s: %r not found' % (fid, o))
            sec = sec.replace(o, n_)
        if fid == 't-skills-no-match':
            a_ = sec.index('<p>', sec.index('</h2>')); pe = sec.index('</p>', a_)
            sec = sec[:pe].rstrip() + ' ' + PIN + sec[pe:]
        t = t[:m.start()] + sec + t[m.end():]
    if bad(t) != bad(orig[P1]): fail('HTML balance changed')
    if dups(t) - dups(orig[P1]): fail('new duplicate ids')
    if len(t.encode()) > 16600000: fail('page 1 too large')
    print('engineer-designs.html', len(orig[P1].encode()), '->', len(t.encode()))
    if DRY: print('dry run: nothing written'); return
    with open(P1, 'w', encoding='utf-8', newline='') as fh: fh.write(t)
main()
