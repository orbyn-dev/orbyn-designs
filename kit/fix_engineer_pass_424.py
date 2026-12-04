#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 424 (app origin/main 4241a355a, #2592): palette-go-to-file is Beta. Idempotent; --dry-run."""
import os, re, sys
from html.parser import HTMLParser
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P1=os.path.join(ROOT,'artifacts','engineer-designs.html')
PIN='Pass 424 (app origin/main 4241a355a).'
DRY='--dry-run' in sys.argv
t=open(P1,encoding='utf-8',newline='').read()
if PIN in t: print('Pass 424: already applied'); sys.exit(0)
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
TT='palette-go-to-file: Ctrl+P opens the palette as Go to file, its rows are the checkout\'s files from the search, and picking one opens it in a panel tab'
s=rep(s,'<h2>Command palette: go to file<span class="st planned" style="vertical-align:middle;margin-left:8px"><i class="sd"></i>Planned</span></h2>','<h2>Command palette: go to file<span class="sbb-label">Beta</span></h2>')
i=s.index('<p>')+3; j=s.index('</p>',i)
old=s[i:j]
a=old.index('Built in web ('); e=old.index('Tests: web/src/app/App.test.tsx')
built=old[a:e]
cap=('Beta (jsdom-tested; web/src/app/App.test.tsx, ‘'+TT+'’). It asserts that Ctrl+P opens the dialog named Command palette with the placeholder “Go to file”, that the rows are the paths api.searchFiles returned for the thread (the call is checked), and that picking a row closes the palette and opens that file in a panel tab. '
 'Not asserted: pixels, colours, motion; row ranking, highlighting, the file icon, the footer keys, “No results”, the note and trust offer for a repository that is not trusted, and ⌘ on a Mac (jsdom presses Ctrl). The rows here are samples from the thread’s checkout. '
 +built.rstrip()+' '+PIN)
s=s[:i]+cap+s[j:]
assert bal(s)==0; t=t.replace(M.group(0),s)
ids=re.findall(r'<section id="([^"]+)"',t); assert len(ids)==len(set(ids)); assert len(t.encode())<16_600_000
if DRY: print('dry run ok'); sys.exit(0)
open(P1,'w',encoding='utf-8',newline='').write(t); print('Pass 424 applied')
