#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 425 (app origin/main ff57ffa7d, #2593): palette-go-to-file cites four more tests and trims its not-asserted list. Idempotent; --dry-run."""
import os, re, sys
from html.parser import HTMLParser
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P1=os.path.join(ROOT,'artifacts','engineer-designs.html')
PIN='Pass 425 (app origin/main ff57ffa7d).'
DRY='--dry-run' in sys.argv
t=open(P1,encoding='utf-8',newline='').read()
if PIN in t: print('Pass 425: already applied'); sys.exit(0)
class Bal(HTMLParser):
    V={'area','base','br','col','embed','hr','img','input','link','meta','param','source','track','wbr'}
    def __init__(s): super().__init__(convert_charrefs=False); s.st=[]; s.bad=0
    def handle_starttag(s,tg,a):
        if tg not in s.V: s.st.append(tg)
    def handle_endtag(s,tg):
        if tg in s.V: return
        if s.st and s.st[-1]==tg: s.st.pop()
        else: s.bad+=1
def bal(x): b=Bal(); b.feed(x); return b.bad+len(b.st)
def rep(s,a,b):
    assert s.count(a)==1,('mismatch',a[:90]); return s.replace(a,b)
M=re.search(r'<section id="palette-go-to-file">.*?</section>',t,re.S); s=M.group(0)
T1='palette-go-to-file: Ctrl+P opens the palette as Go to file, its rows are the checkout\'s files from the search, and picking one opens it in a panel tab'
T2='palette-go-to-file: each row is a file icon and the path, under the Go to file heading, and nothing else'
T3='palette-go-to-file: Enter opens the highlighted file in a panel tab and closes the palette'
T4='palette-go-to-file: a search that finds nothing says No results'
T5='palette-go-to-file: a repository that is not trusted gets a note instead of an empty list'
s=rep(s,'‘'+T1+'’). It asserts','‘'+T1+'’, ‘'+T2+'’, ‘'+T3+'’, ‘'+T4+'’ and ‘'+T5+'’). The first asserts')
s=rep(s,'Not asserted: pixels, colours, motion; row ranking, highlighting, the file icon, the footer keys, “No results”, the note and trust offer for a repository that is not trusted, and ⌘ on a Mac (jsdom presses Ctrl).','The others assert that each row is one file icon and the path under the Go to file heading and nothing else, that Enter on the highlighted row (the second, after ArrowDown) opens it in a panel tab and closes the palette, that a search that finds nothing says “No results”, and that a repository that is not trusted shows a note with the service’s message and no “No results” and no rows. Not asserted: pixels, colours, motion; row ranking, highlighting, the footer keys, the trust offer’s own buttons, and ⌘ on a Mac (jsdom presses Ctrl).')
s=s.replace('</p>',' '+PIN+'</p>',1)
assert bal(s)==0; t=t.replace(M.group(0),s)
ids=re.findall(r'<section id="([^"]+)"',t); assert len(ids)==len(set(ids)); assert len(t.encode())<16_600_000
if DRY: print('dry run ok'); sys.exit(0)
open(P1,'w',encoding='utf-8',newline='').write(t); print('Pass 425 applied')
