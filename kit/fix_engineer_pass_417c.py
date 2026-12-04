#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 417c (app origin/main 292ae670c): x-chat-context Beta caption cites ComposerExtras.frames.test.tsx.
Page 2 is accepted for symmetry and left untouched. Idempotent; --dry-run; --page1 PATH --page2 PATH."""
import os, re, sys
from html.parser import HTMLParser
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def arg(n,d):
    return sys.argv[sys.argv.index(n)+1] if n in sys.argv else d
P1=arg('--page1',os.path.join(ROOT,'artifacts','engineer-designs.html'))
P2=arg('--page2',os.path.join(ROOT,'artifacts','engineer-designs-2.html'))
PIN='Pass 417c (app origin/main 292ae670c).'
DRY='--dry-run' in sys.argv
rd=lambda p: open(p,encoding='utf-8',newline='').read()
class Bal(HTMLParser):
    V={'area','base','br','col','embed','hr','img','input','link','meta','param','source','track','wbr'}
    def __init__(s): super().__init__(convert_charrefs=False); s.st=[]; s.bad=0
    def handle_starttag(s,t,a):
        if t not in s.V: s.st.append(t)
    def handle_endtag(s,t):
        if t in s.V: return
        if s.st and s.st[-1]==t: s.st.pop()
        else: s.bad+=1
def bal(x): b=Bal(); b.feed(x); return b.bad+len(b.st)
def sec(t,i):
    m=re.search(r'<section id="'+re.escape(i)+r'">.*?</section>',t,re.S); assert m,i; return m
def rep(s,a,b):
    assert s.count(a)==1,('mismatch',a[:80]); return s.replace(a,b)
t1=rd(P1); t2=rd(P2)
if PIN in t1: print('Pass 417c: already applied'); sys.exit(0)
assert PIN not in t2
S=sec(t1,'x-chat-context'); s=S.group(0); before=bal(s)
T='x-chat-context: the composer ring names 86% used and offers /compact, beside the expired-cache Compact offer'
s=rep(s,'<p>Built in the app (web/src/features/thread/composer/ComposerExtras.tsx, ContextMeter and CompactOffer; composer/compactOffer.ts). ',
 '<p>Beta (jsdom-tested; web/src/features/thread/composer/ComposerExtras.frames.test.tsx, ‘'+T+'’). Not asserted: pixels, colours, motion; the ring’s arc length and stroke, the percent’s type size; the chip’s spacing and shape; the sidebar, title bar and side panel around the composer; the order of the chip and the ring on the page (the test renders them side by side). Built in the app (web/src/features/thread/composer/ComposerExtras.tsx, ContextMeter and CompactOffer; composer/compactOffer.ts). ')
s=rep(s,'Pass 355 (app origin/main e306c7492).',PIN)
s=rep(s,'<h2>Context nearly full<','<h2>Context ring and compact offer<')
t1=t1.replace(S.group(0),s)
t1=rep(t1,'<a href="#x-chat-context">Context nearly full</a>','<a href="#x-chat-context">Context ring and compact offer</a>')
ids=re.findall(r'<section id="([^"]+)"',t1); assert len(ids)==len(set(ids))
assert len(t1.encode())<16_600_000
assert bal(sec(t1,'x-chat-context').group(0))==before==0
if DRY: print('dry run ok'); sys.exit(0)
open(P1,'w',encoding='utf-8',newline='').write(t1); print('Pass 417c applied')
