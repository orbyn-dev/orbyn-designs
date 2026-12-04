#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 427 (app origin/main c4f463421; app #2555 merged as 63406b1f1): the escape Dashboard frames are Beta, drawn as the built
LiveEscapeDashboard; escape-dashboard (Not measured everywhere) is marked superseded. Idempotent; --dry-run; --crew PATH."""
import argparse, re, sys
from html.parser import HTMLParser
ap=argparse.ArgumentParser(); ap.add_argument('--crew',default='artifacts/crew-designs.html'); ap.add_argument('--dry-run',action='store_true'); a=ap.parse_args()
P=a.crew; PIN='Pass 427 (app origin/main c4f463421).'
t=open(P,encoding='utf-8',newline='').read()
if PIN in t: print('Pass 427: already applied'); sys.exit(0)
class Bal(HTMLParser):
    V={'area','base','br','col','embed','hr','img','input','link','meta','param','source','track','wbr'}
    def __init__(s): super().__init__(convert_charrefs=False); s.st=[]; s.bad=0
    def handle_starttag(s,tg,at):
        if tg not in s.V: s.st.append(tg)
    def handle_endtag(s,tg):
        if tg in s.V: return
        if s.st and s.st[-1]==tg: s.st.pop()
        else: s.bad+=1
def bal(x): b=Bal(); b.feed(x); return b.bad+len(b.st)
def rep(s,x,y):
    assert s.count(x)==1,('mismatch',s.count(x),x[:90]); return s.replace(x,y)
def sec(src,i):
    m=re.findall(r'<section id="%s">.*?</section>'%i,src,re.S); assert len(m)==1,i; return m[0]
T='web/src/features/crew/escape/live/dashboard.test.tsx'
def q(*ts): return ', '.join('‘'+x+'’' for x in ts)
D='escape-dashboard: '
GATE=D+'draws nothing and reads no report while Crew Preview is off'
CHIP=('<span class="cwpv" style="height:16px;margin-left:6px;vertical-align:middle;white-space:nowrap" title="Planned: no web page reads GET /api/crew/escapes/report yet (the report is built on the service, app #2477)">Planned</span>')
NOWEB=' No web page reads GET /api/crew/escapes/report yet and no web test draws it; the service is built and tested (app #2477, wire shape in docs/crew/escapes.md, “As built: the report”).'
COMMON=('Not asserted: pixels, colours, motion; a real browser (the page is jsdom-tested only); the Crew tab strip and the Dashboard tab around the page, which are the design’s placement: the built page opens at #/settings/crew/escapes/dashboard (preview #/preview/crew/escape-dashboard), behind Crew Preview, and nothing links to it yet; the Sample data chip and the sample figures, which are examples.')
FR={
 'escape-dashboard-figures':(q(D+"reads the report for the log's window, counts the three states apart and draws no project-wide rate",D+'has the columns Merges, Confirmed and Rate, with one row per engine','escape-dashboard-figures: draws a bar for every week, oldest first, and the gaps, checks and reverts apart','escape-dashboard-figures: a row with enough merges and no confirmed escape shows 0.0%, one under the minimum shows no rate',GATE,'escape-dashboard-weeks: the chart\'s description gives every week\'s merges to assistive technology')+'; the mock’s ‘escape-dashboard-stored: the report mock takes the stored minimum, and the 90 day groups match its weeks’', ''),
 'escape-dashboard-low-sample':(q("escape-dashboard-low-sample: says the page's own banner when the window holds fewer merges than the minimum, and shows no rate",'escape-dashboard-low-sample: draws no banner when the window has the minimum sample'),''),
 'escape-dashboard-cut-list':(q('escape-dashboard-cut-list: says how many areas are shown when the report cut the list, and counts the whole window above it','escape-dashboard-cut-list: each list with its own cut says so with its own noun','escape-dashboard-cut-list: names engine and model groups, and does not claim more engines, when the engine list holds model rows'),''),
 'escape-dashboard-model-lane':(q('escape-dashboard-model-lane: groups a model under its engine, and reads Not measured on merges and rate where merges are not recorded'),''),
 'escape-dashboard-window':(q('escape-dashboard-window: offers only 30, 60 and 90 days, asks again for the one pressed and replaces the figures',"escape-dashboard-window: carries the log's stored window when the report takes it"),' This frame draws the weekly chart, the Escapes tile and the engine list of the 90 day window; the Gaps, Checks and Reverts tiles and the area list are as in escape-dashboard-figures.'),
 'escape-dashboard-loading':(q('escape-dashboard-loading: holds placeholders while the report is read, keeps nothing of the other window and keeps the switch usable'),''),
 'escape-dashboard-refused':(q('escape-dashboard-refused: a log window the report does not take marks no window, sends no read and offers 60 days'),''),
 'escape-dashboard-empty':(q('escape-dashboard-empty: one line, not an empty chart, when the window has no merge, and it offers the longer window','escape-dashboard-empty: merges and no escape is figures with zero escapes and a rate of 0.0% where the sample is enough'),''),
 'escape-dashboard-error':(q('escape-dashboard-error: a damaged log fails closed with dashes, copies the error and reads again on Try again','escape-dashboard-error: an unknown project reads as not on this device'),''),
 'escape-dashboard-narrow':(q('escape-dashboard-narrow: below 640 px each engine and area is a card with the same facts as its row'),' The card layout is drawn with the page’s own card classes only in spirit: the cards here are the design’s.'),
}
FR['escape-dashboard-narrow']=(FR['escape-dashboard-narrow'][0],'')
WEEKFOOT='Bar height is the week’s merges; the dark part is its confirmed escapes. Possible escapes are listed here, not in the bar. A dismissed escape is in no weekly column.'
def wk(zero,n): return WEEKFOOT+(' Weeks with no merges are drawn as zeros, as the report sends them.' if zero else '')+' %d weeks, each starting on a UTC Monday.'%n
# per-frame stage fixes
def fix_stage(i,s):
    if i=='escape-dashboard-figures':
        s=rep(s,'<span class="t10f">'+WEEKFOOT+'</span>','<span class="t10f">'+wk(0,9)+'</span>')
    if i=='escape-dashboard-low-sample':
        s=rep(s,'<span class="t10f">Weeks with no merges are drawn as zeros, as the report sends them.</span>','<span class="t10f">'+wk(1,9)+'</span>')
        s=rep(s,'<span class="t10f">Over this window’s escapes</span>','<span class="t10f">Over this window’s escapes. A withdrawn check is in none of these</span>')
        s=rep(s,'<span class="t10f">Also counted in their own state</span>','<span class="t10f">Also counted in their own state above</span>')
        s=rep(s,'1 merges of the 10 needed','1 merge of the 10 needed')
    if i=='escape-dashboard-cut-list':
        s=rep(s,'<div class="cwbn " style="margin:0"><svg class="ic sm" aria-hidden="true"><use href="#i-info"/></svg><span>Showing the 16 busiest areas. More areas had merges in this window and are left out. Busiest first: most merges, then most escapes, then name.</span></div>','<p class="t10f" role="note">Showing the 16 busiest areas. More areas had merges.</p>')
    if i=='escape-dashboard-window':
        s=rep(s,'<span class="t10f">14 weeks: a 90 day window touches fourteen UTC Mondays here (30 days touches five, 60 days nine).</span>','<span class="t10f">'+wk(0,14)+'</span>')
        s=rep(s,'<div class="t10c"><span class="t10l">Window</span><span class="t10b">90 days</span><span class="t10s">The switch asks again with days=90</span><span class="t10f">The figures above are for this window only. Nothing is added across windows</span></div>','')
        s=rep(s,'<span class="t10f">of 57 merges · last 90 days</span>','<span class="t10f">of 57 merges · last 90 days. Rates are per engine and per area, below</span>')
    if i=='escape-dashboard-narrow':
        s=rep(s,'<span class="t10f">Bar height is merges; the dark part is confirmed escapes.</span>','<span class="t10f">'+wk(0,9)+'</span>')
        s=rep(s,'2 possible · 1 dismissed, apart</span><span class="t10f">Of 38 merges · last 60 days</span>','2 possible · 1 dismissed, counted apart and never added</span><span class="t10f">of 38 merges · last 60 days. Rates are per engine and per area, below</span>')
        s=rep(s,'<small>of 6</small>','<small>of 6 escapes</small>')
        s=rep(s,'<span class="t10s">came from a revert</span><span class="t10f">Also counted in their own state</span>','<span class="t10s">came from a revert, in any state</span><span class="t10f">Also counted in their own state above</span>')
        s=rep(s,'<span class="t10f">Tooling gap 1 · Not set 0</span>','<div class="t10e"><span><i>Tooling gap</i><b>1</b></span><span><i>Not set</i><b>0</b></span></div><span class="t10f">Confirmed escapes only</span>')
        s=rep(s,'<span class="t10f">Being written 1 · Failed 0</span>','<div class="t10e"><span><i>Being written</i><b>1</b></span><span><i>Failed</i><b>0</b></span></div><span class="t10f">Over this window’s escapes. A withdrawn check is in none of these</span>')
        assert s.count('<h5 class="t10h5">By engine<span class="t10r"></span></h5>')==1 and s.count('<h5 class="t10h5">By area<span class="t10r"></span></h5>')==1
        s=s.replace('<span class="t10r"></span></h5>','<span class="t10r">Open the escape log</span></h5>')
        s=rep(s,'<small style="color:var(--t3);font-size:11.5px">Model and lane rows, a cut list and the other windows are in their own frames.</small>','<small style="color:var(--t3);font-size:11.5px">Model and lane rows, a cut list and the other windows are in their own frames.</small>')
    return s
for i,(titles,extra) in FR.items():
    o=sec(t,i); s=o
    s=rep(s,' (Planned)</h2>','</h2>')
    s=rep(s,CHIP,'')
    s=rep(s,'<p>Planned. ','<p>Beta (jsdom-tested; app pull request #2555, '+T+', '+titles+'). '+COMMON+extra+' ')
    s=rep(s,NOWEB,'')
    s=rep(s,' Pass 407 (app origin/main cfaae3a85).</p>',' Pass 407 (app origin/main cfaae3a85). '+PIN+'</p>')
    s=fix_stage(i,s)
    p=s[s.find('<p>'):s.find('</p>')]
    assert bal(s)==0,i
    t=t.replace(o,s)
# the first frame
o=sec(t,'escape-dashboard'); s=o
s=rep(s,'(the Dashboard page is Planned)</h2>','(superseded by escape-dashboard-figures)</h2>')
s=rep(s,'<p>The Dashboard would show','<p>Superseded: not built, and not planned in this form. The built Dashboard reads the report and draws the figures in escape-dashboard-figures and its sibling frames; a page that shows Not measured for every figure no longer exists. This frame is kept as the design before the page read the report. The Dashboard would show')
s=rep(s,' Pass 407 (app origin/main cfaae3a85).</p>',' Pass 407 (app origin/main cfaae3a85). '+PIN+'</p>')
assert bal(s)==0; t=t.replace(o,s)
ids=re.findall(r'<section id="([^"]+)"',t); assert len(ids)==len(set(ids))
for i in list(FR)+['escape-dashboard']:
    p=sec(t,i); p=p[p.find('<p>'):p.find('</p>')]
    for w in ('Planned','No web page reads','waits on'):
        if w in p and i!='escape-dashboard': print('NOTE',i,'still has',w,':',p[p.find(w)-80:p.find(w)+120])
if a.dry_run: print('dry run ok'); sys.exit(0)
open(P,'w',encoding='utf-8',newline='').write(t); print('Pass 427 applied')
