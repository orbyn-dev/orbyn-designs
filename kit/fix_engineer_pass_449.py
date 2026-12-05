#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 449 (app origin/main 732dfc50a): runpage-stale (app #2661) and runpage-plan-long (app #2731) flip from Planned to Beta on page 1.
Each caption cites the tests, character for character. The stale banner loses its "Run the checks again" button (no route can clear it yet),
its checks summary reads "Passed on a41c9e2" and a Pull request section shows the address and the published head; the plan's steps name the
engine id and say Done. Idempotent; --dry-run."""
import os, re, sys
from html.parser import HTMLParser
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P1=os.path.join(ROOT,'artifacts','engineer-designs.html')
PIN='Pass 449 (runpage-stale and runpage-plan-long Beta).'
DRY='--dry-run' in sys.argv
t=open(P1,encoding='utf-8',newline='').read()
if PIN in t: print('Pass 449: already applied'); sys.exit(0)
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
    assert s.count(a)==1,('mismatch',a[:90],s.count(a)); return s.replace(a,b)
def sec(i):
    m=re.findall(r'<section id="%s">.*?</section>'%i,t,re.S); assert len(m)==1,i; return m[0]
APP='app origin/main 732dfc50a'
TS=[
  'runpage-stale: names both short heads in the banner when the pull request moved on',
  'runpage-stale: draws no Run the checks again button while no route can clear the banner',
  "runpage-stale: the checks' summary reads Passed on the proof's head instead of a count",
  'runpage-stale: every check carries its own Stale label',
  "runpage-stale: shows the pull request's address and published head from the run read",
  'runpage-stale: shows nothing stale when the heads match, full or short',
  "runpage-stale: shows nothing stale when the pull request's current head is unknown",
  'runpage-stale: keeps the Planned line and invents nothing when the publish recorded neither the address nor the head',
  'runpage-stale: a failed run says Did not pass on the head',
  'runpage-stale: compares a short head with a full one by prefix and rejects anything that is not a hash'
]
TP=[
  'runpage-plan-long: a long plan shows its first eight steps with their engine and state',
  'runpage-plan-long: the button names the real step count, not a fixed one',
  'runpage-plan-long: show all reveals the rest in the same list',
  'runpage-plan-long: eight or fewer steps are all shown and there is no button',
  'runpage-plan-long: a plan of nine steps gets the button',
  'runpage-plan-long: no plan from the engine says so and draws no steps',
  'runpage-plan-long: an empty plan is no plan',
  'runpage-plan-long: the page keeps at most 30 steps of 200 characters, drops an empty one and cleans each again',
  'runpage-plan-long: the Plan section is not Planned any more, and no run read keeps the old line'
]
def q(xs): return ', '.join('‘%s’'%x for x in xs[:-1])+' and ‘%s’'%xs[-1]
BETA='<span class="st beta" style="vertical-align:middle;margin-left:8px"><i class="sd"></i>Beta</span>'
PLANNED='<span class="st planned" style="vertical-align:middle;margin-left:8px"><i class="sd"></i>Planned</span>'
def cap(s,newcap):
    a=s.index('</h2><p>')+8; b=s.index('</p>',a); return s[:a]+newcap+' '+PIN+s[b:]
def steps(s,want):
    n=[0]
    def step(m):
        n[0]+=1
        eng={'Claude Code':'claude','Codex':'codex','OpenCode':'opencode'}[m.group(2)]
        return '<li class="pf-step" style="grid-template-columns:22px minmax(0,1fr) auto auto">'+m.group(1)+'<span class="pf-w">'+eng+'</span><span class="pf-w">Done</span></li>'
    s=re.sub(r'<li class="pf-step">(<span class="pf-i">\d+</span><span>[^<]*</span>)<span class="pf-w">([^<]*)</span><svg class="ic sm" aria-hidden="true"><use href="#i-check2"/></svg></li>',step,s)
    assert n[0]==want,n[0]; return s
# ---- runpage-stale
s=o=sec('runpage-stale')
s=rep(s,PLANNED,BETA)
s=steps(s,6)
s=rep(s,'<span class="pf-r"><span class="ghost sm">Run the checks again</span></span></div><div class="tabs2">','</div><div class="tabs2">')
s=rep(s,'<b>Login redirect crew <span class="st "><i class="sd"></i>Passed on a41c9e2</span></b>','<b>Login redirect crew <span class="st ok"><i class="sd"></i>Passed</span></b>')
s=rep(s,'<span class="pf-n">3 checks · 3 passed on a41c9e2, not run on e7d03bb</span>','<span class="pf-n">Passed on a41c9e2</span>')
PR=('<div class="pf-sec"><div class="pf-sh"><b>Pull request</b><span class="pf-n">#142 · crew/task-redirect</span></div><div class="pf-kv"><span>Address</span><b><code>https://forge.example/acme/app/pull/142</code></b><span>Published head</span><b><code>a41c9e20000000000000000000000000000000000</code></b></div></div>')
PR=PR.replace('a41c9e20000000000000000000000000000000000','a41c9e2'+'0'*33)
s=rep(s,'<div class="pf-sec"><div class="pf-sh"><b>Signed proof</b>',PR+'<div class="pf-sec"><div class="pf-sh"><b>Signed proof</b>')
SC=('Beta (jsdom-tested; app pull request #2661; web/src/features/crew/runpage/RunPage.stale.test.tsx, '+q(TS)+'). '
 'Not asserted: pixels, colours, the banner’s icon and place, the Pull request section’s layout and its #142 · crew/task-redirect line, the Signed proof column (still an example, Planned), the six-step plan and the three checks the frame draws (the test fixture has two checks with commands), the Stale chip’s look. '
 'Not built: “Run the checks again”. The banner has no button, because the only re-run route runs the key’s checks in the task’s own checkout and stores no proof, so it could not move the proof onto the new commit and the banner would stay until the heads agree; the frame draws none. '
 'When the pull request moves on after the run, the page keeps what the run did, says in a banner that the proof covers a41c9e2 and the pull request is now at e7d03bb, reads the checks’ summary “Passed on a41c9e2” (or “Did not pass on a41c9e2” for a failed run) in place of the count, and labels every check Stale. Nothing is hidden and nothing is re-labelled as passed. The address and the published head show as plain text, never a link. Equal heads, a head missing on either side or text that is not a hash show nothing stale, and a pull request published without its address and head keeps the Planned line. This is built for pull requests published after #2661; an older one keeps the Planned line. '
 'The plain line “Workers run as you, with your machine’s permissions.” sits next to the Preview label: Orbyn keeps the answer key out of the worker’s tools, and that is all Preview promises. %s.')%APP
s=cap(s,SC); assert bal(s)==0; t=t.replace(o,s)
# ---- runpage-plan-long
s=o=sec('runpage-plan-long')
s=rep(s,PLANNED,BETA)
s=steps(s,8)
PC=('Beta (jsdom-tested; app pull request #2731; web/src/features/crew/runpage/RunPage.plan.test.tsx, '+q(TP)+'). '
 'Not asserted: pixels, colours, the step numbers’ column, the Route section and the Signed proof column drawn beside the plan, that the plan sits under Prompt, the 14-step example text. '
 'Not built: the saved HTML file and the PR comment do not carry the plan yet. '
 'A long plan shows the first eight steps and one button, “Show all 14 steps”, naming the real count (at most 30; the page keeps 200 characters of each step and drops an empty one). Each step shows the engine’s id (claude, codex), not a display name, and its state in words: Done, Working or Waiting. Opening the list shows the rest in the same list, and the button becomes “Show fewer steps”; eight or fewer steps show no button. The plan is the engine’s own last report: an engine that sent none gets “No plan was reported.” and no steps, never an invented list. '
 'The plain line “Workers run as you, with your machine’s permissions.” sits next to the Preview label: Orbyn keeps the answer key out of the worker’s tools, and that is all Preview promises. %s.')%APP
s=cap(s,PC); assert bal(s)==0; t=t.replace(o,s)
ids=re.findall(r'<section id="([^"]+)"',t); assert len(ids)==len(set(ids)),'duplicate ids'
assert len(t.encode('utf-8'))<16.6e6,'page 1 size guard'
if DRY: print('dry run ok',len(t.encode('utf-8'))); sys.exit(0)
open(P1,'w',encoding='utf-8',newline='').write(t); print('Pass 449 applied')
