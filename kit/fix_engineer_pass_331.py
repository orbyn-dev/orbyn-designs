#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 331: attention-answer and attention-answer-yesno captions say the service route is built (#2323), the web field is not.
--out-page1/--out-page2; --dry-run; rerun says "already applied"; a missing exact string exits 1 with nothing written."""
import os, re, sys
from html.parser import HTMLParser
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 331 (app origin/main 768b43b80).'
def arg(n): return sys.argv[sys.argv.index(n) + 1] if n in sys.argv else None
DRY = '--dry-run' in sys.argv
P1 = os.path.abspath(arg('--out-page1') or os.path.join(ART, 'engineer-designs.html'))
P2 = os.path.abspath(arg('--out-page2') or os.path.join(ART, 'engineer-designs-2.html'))
ROUTE = ('Service ready; the web field is not built yet (app pull request #2323: POST /api/threads/{id}/terminals/{terminal}/answer, Person class, answers 204; text only for a question item, yes or no for a yes_no item; a secret returns “Open the terminal to answer this one.”).')
IDS = {
 'attention-answer': ('Planned (W10): not built (the service has no answer route, and the web field is not built).', 'Planned (W10): ' + ROUTE),
 'attention-answer-yesno': ('Planned (W10): not built (the service has no answer route, and the web buttons are not built).', 'Planned (W10): ' + ROUTE.replace('web field', 'web buttons')),
}
RULING_OLD = 'Lead ruling, pass 315: the service answer route is to be added by core, and the frame stays Planned until the route and the field exist.'
RULING_NEW = 'Lead ruling, pass 331: the route is built; the frame stays Planned until the web field exists.'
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
def fail(m): print('Pass 331: '+m); sys.exit(1)
def find(pages, i):
    for p,t in pages.items():
        for m in re.finditer(r'<section id="%s">((?:(?!</section>).)*)</section>' % i, t):
            if 'Moved to <a' not in m.group(0): return p, m
    fail('missing section '+i)
def main():
    pages={P1:rd(P1),P2:rd(P2)}; orig=dict(pages)
    flags=[PIN in find(pages,i)[1].group(0) for i in IDS]
    if all(flags): print('Pass 331: already applied'); return
    if any(flags): fail('partly applied')
    for i,(old,new) in IDS.items():
        p,m=find(pages,i); sec=m.group(0)
        for o,n in ((old,new),(RULING_OLD,RULING_NEW)):
            if sec.count(o)!=1: fail(i+': missing '+o[:50])
            sec=sec.replace(o,n)
        a=sec.index('<p>',sec.index('</h2>'))+3; pe=sec.index('</p>',a)
        sec=sec[:pe].rstrip()+' '+PIN+sec[pe:]
        pages[p]=pages[p][:m.start()]+sec+pages[p][m.end():]
    for p in pages:
        if bad(pages[p])!=bad(orig[p]): fail('HTML balance changed')
        if dups(pages[p])-dups(orig[p]): fail('new duplicate ids')
    if len(pages[P1].encode())>=16600000: fail('size guard')
    for p in pages: print(os.path.basename(p),len(orig[p].encode()),'->',len(pages[p].encode()))
    if DRY: print('dry run: nothing written'); return
    for p in pages:
        if pages[p]!=orig[p]:
            with open(p,'w',encoding='utf-8',newline='') as fh: fh.write(pages[p])
main()
