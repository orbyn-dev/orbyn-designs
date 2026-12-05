#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 434 (app origin/main ae51e8a06): preview-more-clear-confirm and preview-more-clear-done flip to Beta (app #2613). Idempotent; --dry-run."""
import os, re, sys
from html.parser import HTMLParser
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P1=os.path.join(ROOT,'artifacts','engineer-designs.html')
PIN='Pass 434 (app origin/main ae51e8a06).'
DRY='--dry-run' in sys.argv
t=open(P1,encoding='utf-8',newline='').read()
if PIN in t: print('Pass 434: already applied'); sys.exit(0)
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
def sec(i):
    m=re.search(r'<section id="'+i+r'">.*?</section>',t,re.S); return m.group(0)
BETA='<span class="sbb-label">Beta</span>'
F='web/src/features/panels/browser/BrowserPanel.more.test.tsx'
def para(s,txt):
    a=s.index('<p>'); b=s.index('</p>')+4
    return s[:a]+'<p>'+txt+' '+PIN+'</p>'+s[b:]
# confirm
s=sec('preview-more-clear-confirm'); o=s
s=rep(s,'<h2>Preview: clear cookies, confirm<span class="sbb-label">Planned</span></h2>','<h2>Preview: clear cookies, confirm'+BETA+'</h2>')
s=para(s,'Beta (jsdom-tested; '+F+', ‘preview-more-clear-confirm: Clear cookies asks first, with the profile named and the page reload said, and sends nothing until confirmed’, ‘preview-more-clear-confirm: Clear cache has its own dialog and sends only the cache’ and ‘preview-more-clear-confirm: Cancel closes the dialog and clears nothing’). Clear cookies and Clear cache each ask once, name the browser profile they affect and say what happens (sign-out, reload). Clear cache has the same dialog titled “Clear cache for this preview?” and says the page reloads without stored files. Neither touches the person’s own browser. The dialog holds while the clear runs. Not asserted: pixels, colours, motion; the busy look of the confirm button; focus order.')
s=rep(s,'<span class="st planned" style="margin-left:8px;vertical-align:middle"><i class="sd"></i>Planned</span></h3>','</h3>')
s=rep(s,'role="dialog" aria-label="Clear cookies"','role="dialog" aria-label="Clear cookies for this preview?"')
assert 'Planned' not in s[s.index('class="stage"'):],'stage still Planned'
assert bal(s)==0; t=t.replace(o,s)
# done
s=sec('preview-more-clear-done'); o=s
s=rep(s,'<h2>Preview: cleared<span class="sbb-label">Planned</span></h2>','<h2>Preview: cleared'+BETA+'</h2>')
s=para(s,'Beta (jsdom-tested; '+F+', ‘preview-more-clear-done: a cleared profile says what was cleared and that the page reloaded’ and ‘preview-more-clear-done: a failed clear gives a failed toast with the reason and Try again, which clears again’). After a clear a toast says what was cleared and that the page reloaded: “Cookies cleared · the page reloaded”, or “Cache cleared · the page reloaded” for the cache (drawn here: cookies). If the clear fails the toast is red, begins “Couldn’t clear cookies. ” (or cache) with the reason, offers Try again, which clears again, and the page is not reloaded. The failed toast is not drawn in this frame. Not asserted: pixels, colours, motion, how long a toast stays; the reason sentence after “Couldn’t clear cookies. ”.')
s=rep(s,'<span class="st planned" style="margin-left:8px"><i class="sd"></i>Planned</span></div></main>','</div></main>')
assert 'Planned' not in s[s.index('class="stage"'):],'stage still Planned'
assert bal(s)==0; t=t.replace(o,s)
ids=re.findall(r'<section id="([^"]+)"',t); assert len(ids)==len(set(ids)); assert len(t.encode())<16_600_000
if DRY: print('dry run ok'); sys.exit(0)
open(P1,'w',encoding='utf-8',newline='').write(t); print('Pass 434 applied')
