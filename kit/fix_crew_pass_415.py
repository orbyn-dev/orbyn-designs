#!/usr/bin/env python3
"""Pass 415: flow-artifact-diff drawn as the live DiffCard (web/src/features/crew/flow/live/TaskArtifacts.tsx).
Idempotent; --dry-run. Stays unflipped: the retitled test is not merged yet."""
import re, sys
from html.parser import HTMLParser
P='artifacts/crew-designs.html'
PIN='Pass 415 (app origin/main 9733bdd34).'
t=open(P,encoding='utf-8').read()
if PIN in t: print('Pass 415: already applied'); sys.exit(0)
m=re.search(r'<section id="flow-artifact-diff">.*?</section>',t,re.S); sec=m.group(0)
def rep(s,a,b):
    assert s.count(a)==1,('mismatch',a[:70]); return s.replace(a,b)
n=sec
n=rep(n,'<h2>Flow: click a line to see what it carries</h2>','<h2>Flow: the diff the checks read</h2>')
a=n[n.index('<p>')+3:n.index('The pull request parts')]
b=('The task’s Artifacts view (Task › Artifacts) draws the diff the checks read as a card: “Diff · Build → Checks”, “Pinned to” the base commit and “Changed”, as “N files · +A −R” (web/src/features/crew/flow/live/TaskArtifacts.tsx DiffCard; from GET /api/crew/flow/tasks/{id}/artifacts). Author, Branch and Lease are Planned rows: the read carries none of them. The card has no popover and no Open the diff or Copy commit button; those are Planned. The graph, Add reviewer and the timeline are on flow-task; the other cards of this view are on flow-artifacts. ')
n=n.replace(a,b,1)
i=n.index('<div class="flcr">')
crumb=('<div class="flcr"><span class="fil" style="display:inline-flex;align-items:center;gap:6px;height:26px;padding:0 10px;border-radius:8px;background:var(--raise)">Task</span><b>Artifacts</b><span style="color:var(--t3)">Use next in the auth redirect</span></div>')
card=('<div style="padding:20px 28px"><div class="fpop" style="width:320px;"><h6><svg class="ic sm" aria-hidden="true"><use href="#i-diff"/></svg>Diff · Build → Checks</h6><div class="fkv"><span>Pinned to</span><b>0b1e5f0</b><span>Changed</span><b>2 files · +18 −4</b>'
 '<span>Author</span><b><span class="cwpv" title="Planned: the artifacts read carries no author">Planned</span></b><span>Branch</span><b><span class="cwpv" title="Planned: the artifacts read carries no branch">Planned</span></b><span>Lease</span><b><span class="cwpv" title="Planned: the artifacts read carries no file lease">Planned</span></b></div></div></div>')
n=n[:i]+crumb+card+'</div>'+n[n.index('</main>',i):]
n=n.rstrip()
n=n.replace('Re-read at origin/main c19f895d9','Re-read at origin/main c19f895d9',1)
n=n.replace('</p><div class="stage">',' '+PIN+'</p><div class="stage">',1)
out=t.replace(sec,n)
class B(HTMLParser):
    V={'br','img','input','meta','link','hr','use','path','circle','rect','line','polyline'}
    def __init__(s): super().__init__(); s.st=[]; s.bad=0
    def handle_starttag(s,tg,a):
        if tg not in s.V: s.st.append(tg)
    def handle_startendtag(s,tg,a): pass
    def handle_endtag(s,tg):
        if tg in s.V: return
        if s.st and s.st[-1]==tg: s.st.pop()
        else: s.bad+=1
sb=B(); sb.feed(re.search(r'<section id="flow-artifact-diff">.*?</section>',out,re.S).group(0)); assert not sb.bad and not sb.st,(sb.bad,sb.st)
ids=re.findall(r'<section id="([^"]+)"',out); assert len(ids)==len(set(ids))
if '--dry-run' in sys.argv: print('dry run ok'); sys.exit(0)
open(P,'w',encoding='utf-8').write(out); print('Pass 415 applied')
