#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 426 (app origin/main cbbb10d99): x-browser-loading and x-browser-error flip to Beta; new frame x-browser-error-unknown. Idempotent; --dry-run."""
import os, re, sys
from html.parser import HTMLParser
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P1=os.path.join(ROOT,'artifacts','engineer-designs.html')
PIN='Pass 426 (app origin/main cbbb10d99).'
DRY='--dry-run' in sys.argv
t=open(P1,encoding='utf-8',newline='').read()
IDS=os.path.join(ROOT,'briefs','engineering-design-match','ids.txt')
if PIN in t:
    it=open(IDS,encoding='utf-8').read()
    if 'x-browser-error-unknown' not in it.split() and not DRY:
        open(IDS,'w',encoding='utf-8').write(it+('' if it.endswith('\n') else '\n')+'x-browser-error-unknown\n'); print('Pass 426: ids.txt line added')
    else: print('Pass 426: already applied')
    sys.exit(0)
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
CHIP='<span class="st planned" style="vertical-align:middle;margin-left:8px"><i class="sd"></i>Planned</span>'
BETA='<span class="sbb-label">Beta</span>'
LEAD='Waits on an app PR (the service sends no page-load events and the Browser panel has no %s: both are new work; Eng 4 takes it after a design check with the Lead). '
RS='crates/orbynd/tests/preview.rs'
def sec(i):
    m=re.search(r'<section id="'+i+r'">.*?</section>',t,re.S); return m.group(0)
# loading
s=sec('x-browser-loading'); o=s
s=rep(s,'Browser: loading a page'+CHIP,'Browser: loading a page'+BETA)
s=rep(s,'<p>'+LEAD%'loading state','<p>Beta (jsdom-tested; web/src/features/panels/browser/BrowserPanel.load.test.tsx, ‘x-browser-loading: a load that outlasts 400 ms shows the address with Stop, and Stop is sent for this tab’ and ‘x-browser-loading: a page that is not loading draws no indicator’; '+RS+', ‘a_slow_page_is_loading_until_it_answers_or_is_stopped’ for the service state). Not asserted: pixels, colours, motion, the spinner’s look. ')
s=rep(s,' Pass 419 (app origin/main a7828c4ba).',' '+PIN)
t=t.replace(o,s)
# error
s=sec('x-browser-error'); o=s
s=rep(s,'Browser: page error'+CHIP,'Browser: page error'+BETA)
s=rep(s,'<p>'+LEAD%'error page','<p>Beta (jsdom-tested; web/src/features/panels/browser/BrowserPanel.load.test.tsx, ‘x-browser-error: a failed load says Can’t reach the address with its reason and offers Reload only’; '+RS+', ‘a_page_nobody_answers_is_failed_with_its_reason_and_an_error_status_is_not’ and ‘an_agent_is_told_when_a_page_does_not_load’). Not asserted: pixels, colours, motion; a click on a link to a dead host in a real browser; the reason sentences for codes other than a refused localhost (unit-tested in the service); Start npm run dev, which is not built. ')
s=rep(s,'Start npm run dev is Planned: v1 offers Reload only.','Start npm run dev is Planned: v1 offers Reload only. When the failing address is not known the card reads “Can’t load this page” and offers no Reload (frame x-browser-error-unknown).')
s=rep(s,' Pass 419 (app origin/main a7828c4ba).',' '+PIN)
t=t.replace(o,s)
# unknown
src=sec('x-browser-error')
n=src
n=rep(n,'<section id="x-browser-error">','<section id="x-browser-error-unknown">')
n=rep(n,'Browser: page error'+BETA,'Browser: page error, address unknown'+BETA)
a=n.index('<p>'); b=n.index('</p>')+4
n=n[:a]+'<p>Beta (jsdom-tested; web/src/features/panels/browser/BrowserPanel.load.test.tsx, ‘x-browser-error: a failure whose address is not known says so and offers no Reload’). The browser reported a failed load without saying which page, so there is nothing safe to retry: the card reads “Can’t load this page” with the reason line and no button. Not asserted: pixels, colours, motion; the reason sentence shown here, which is a sample. '+PIN+'</p>'+n[b:]
n=rep(n,'Can’t reach localhost:5173</span><span class="t3">Nothing is listening on this port. The dev server may have stopped.</span>','Can’t load this page</span><span class="t3">The page couldn’t be loaded.</span>')
a=n.index('<div style="display:flex;gap:6px;margin-top:4px">'); b=n.index('</div>',a)+6
n=n[:a]+n[b:]
assert bal(n)==0, bal(n)
t=t.replace(sec('x-browser-error'),sec('x-browser-error')+n)
t=rep(t,'<a href="#x-browser-error">Browser: page error</a>','<a href="#x-browser-error">Browser: page error</a><a href="#x-browser-error-unknown">Browser: page error, address unknown</a>')
for i in ('x-browser-loading','x-browser-error','x-browser-error-unknown'): assert bal(sec(i))==0
ids=re.findall(r'<section id="([^"]+)"',t); assert len(ids)==len(set(ids)); assert len(t.encode())<16_600_000
if DRY: print('dry run ok'); sys.exit(0)
it=open(IDS,encoding='utf-8').read()
if 'x-browser-error-unknown' not in it.split(): open(IDS,'w',encoding='utf-8').write(it+('' if it.endswith('\n') else '\n')+'x-browser-error-unknown\n')
open(P1,'w',encoding='utf-8',newline='').write(t); print('Pass 426 applied')
