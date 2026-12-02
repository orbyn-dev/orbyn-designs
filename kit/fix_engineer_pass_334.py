#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 334: issue-create-template-narrow is Not for the beta (the phone page bar has no New issue entry). Label stays Planned. Idempotent; --dry-run; --out-page1/--out-page2."""
import os, re, sys
from html.parser import HTMLParser
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 334 (app origin/main a2bc39d7a).'
def arg(n): return sys.argv[sys.argv.index(n) + 1] if n in sys.argv else None
DRY = '--dry-run' in sys.argv
P1 = os.path.abspath(arg('--out-page1') or os.path.join(ART, 'engineer-designs.html'))
P2 = os.path.abspath(arg('--out-page2') or os.path.join(ART, 'engineer-designs-2.html'))
ID = 'issue-create-template-narrow'
OLD = 'Planned design; the Template field is built, the description lines under each name are not.'
NEW = 'Not for the beta: the phone page bar draws no New issue button (t3gap-issues-phone), so the dialog has no way in at 390 px and no test can open it there. Planned design; the Template field is built, the description lines under each name are not.'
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
def fail(m): print('Pass 334: '+m); sys.exit(1)
def find(pages, i):
    for p,t in pages.items():
        for m in re.finditer(r'<section id="%s">((?:(?!</section>).)*)</section>' % i, t, re.S):
            if 'Moved to <a' not in m.group(0): return p, m
    fail('missing section '+i)
def main():
    pages={P1:rd(P1),P2:rd(P2)}; orig=dict(pages)
    p,m=find(pages,ID); sec=m.group(0)
    if PIN in sec: print('Pass 334: already applied'); return
    if sec.count(OLD)!=1: fail('caption opener')
    sec=sec.replace(OLD,NEW)
    a=sec.index('<p>',sec.index('</h2>'))+3; pe=sec.index('</p>',a)
    sec=sec[:pe].rstrip()+' '+PIN+sec[pe:]
    pages[p]=pages[p][:m.start()]+sec+pages[p][m.end():]
    for q in pages:
        if bad(pages[q])!=bad(orig[q]): fail('HTML balance changed')
        if dups(pages[q])-dups(orig[q]): fail('new duplicate ids')
    if len(pages[P1].encode())>=16600000: fail('size guard')
    for q in pages: print(os.path.basename(q),len(orig[q].encode()),'->',len(pages[q].encode()))
    if DRY: print('dry run: nothing written'); return
    for q in pages:
        if pages[q]!=orig[q]:
            with open(q,'w',encoding='utf-8',newline='') as fh: fh.write(pages[q])
main()
