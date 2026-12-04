#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 423 (app origin/main 93faa0053): new frame palette-go-to-file (the ⌘P file list, built, no id-titled test yet); explorer-filter caption stops calling ⌘P Planned. Idempotent; --dry-run."""
import os, re, sys
from html.parser import HTMLParser
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P1=os.path.join(ROOT,'artifacts','engineer-designs.html')
PIN='Pass 423 (app origin/main 93faa0053).'
DRY='--dry-run' in sys.argv
t=open(P1,encoding='utf-8',newline='').read()
if 'id="palette-go-to-file"' in t: print('Pass 423: already applied'); sys.exit(0)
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
m=re.search(r'<section id="palette-prs-title">.*?</section>',t,re.S); src=m.group(0)
h=src.index('<h2>'); k=src.index('<div class="stage">')
CHIP='<span class="st planned" style="vertical-align:middle;margin-left:8px"><i class="sd"></i>Planned</span>'
head='<section id="palette-go-to-file"><h2>Command palette: go to file'+CHIP+'</h2><p>Waits on an app PR (an id-titled test for the rows, Enter, No results and the trust note; the palette itself is built, so it flips to Beta when that test merges). Built in web (web/src/features/workspace/palette/CommandPalette.tsx, the files start; ⌘P, or Ctrl+P on Windows and Linux, and Open file… in the panel menu). The palette opens with the placeholder “Go to file” and reads the open thread’s checkout through api.searchFiles as you type; it lists the paths it finds under a “Go to file” heading, one row each with a file icon and the path, and nothing else on the row. Enter opens the highlighted file in a panel tab. With no result it says “No results”. A repository that is not trusted gets a note and the trust offer instead of an empty list. Tests: web/src/app/App.test.tsx ‘opens the file picker while saved keybindings are still loading’ (Ctrl+P opens the palette named Command palette with the placeholder “Go to file”); no test with this frame’s id reads the rows yet. Not asserted: pixels, colours, motion; the file rows, Enter opening the file, No results and the trust note. The rows here are samples from the thread’s checkout. '+PIN+'</p>'
st=src[k:]
# palette dialog body: keep scrim/menu shell, replace the contents
a=st.index('<div class="mh2">Threads</div>'); b=st.index('<div style="display:flex;gap:14px;padding:8px 9px 2px')
rows=('<div class="mh2">Go to file</div>'
 '<div class="mi on"><svg class="ic sm" aria-hidden="true"><use href="#i-doc"/></svg><span style="min-width:0;overflow:hidden;text-overflow:ellipsis">auth/redirect.ts</span></div>'
 '<div class="mi"><svg class="ic sm" aria-hidden="true"><use href="#i-doc"/></svg><span style="min-width:0;overflow:hidden;text-overflow:ellipsis">auth/redirect.test.ts</span></div>'
 '<div class="mi"><svg class="ic sm" aria-hidden="true"><use href="#i-doc"/></svg><span style="min-width:0;overflow:hidden;text-overflow:ellipsis">web/pages/redirectNotice.tsx</span></div>')
st=st[:a]+rows+st[b:]
st=rep(st,'<span style="color:var(--t1)">icon</span>','<span style="color:var(--t1)">redir</span>')
new=head+st
assert bal(new)==0
ids=re.findall(r'id="palette-go-to-file"',t); 
t=t.replace(src,src+new)
IDS=os.path.join(ROOT,'briefs','engineering-design-match','ids.txt')
ids_t=open(IDS,encoding='utf-8').read()
assert 'palette-go-to-file' not in ids_t.split()
if not ids_t.endswith('\n'): ids_t+='\n'
t=rep(t,'<a href="#palette-prs-title">Command palette: pull requests found by title</a>','<a href="#palette-prs-title">Command palette: pull requests found by title</a><a href="#palette-go-to-file">Command palette: go to file</a>')
# explorer-filter caption
M=re.search(r'<section id="explorer-filter">.*?</section>',t,re.S); s=M.group(0)
s=rep(s,'The quick-open list (⌘P) is Planned: waits on an app PR (the app has no ⌘P list). ','The ⌘P quick-open list is built and has its own frame, palette-go-to-file. ')
assert bal(s)==0; t=t.replace(M.group(0),s)
ids=re.findall(r'<section id="([^"]+)"',t); assert len(ids)==len(set(ids)); assert len(t.encode())<16_600_000
if DRY: print('dry run ok'); sys.exit(0)
open(P1,'w',encoding='utf-8',newline='').write(t); open(IDS,'w',encoding='utf-8').write(ids_t+'palette-go-to-file\n'); print('Pass 423 applied')
