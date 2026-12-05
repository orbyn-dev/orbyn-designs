#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 443: the Pull requests screen scoped to one repository of a multi-repository project (orbyn-engineering#2735, waits on #2684).
Seven Planned frames on page 2, built from page 1's pr-tb-project and pull-detail stages. Idempotent; --dry-run."""
import os, re, sys
from html.parser import HTMLParser
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P1=os.path.join(ROOT,'artifacts','engineer-designs.html'); P2=os.path.join(ROOT,'artifacts','engineer-designs-2.html')
IDS=os.path.join(ROOT,'briefs','engineering-design-match','ids.txt')
PIN='Pass 443 (per-repository pull requests).'
NEW=['pulls-repo-menu','pulls-repo-one','pulls-repo-many','pulls-repo-loading','pulls-repo-empty','pulls-repo-read-failed','pull-detail-repo']
DRY='--dry-run' in sys.argv
t=open(P2,encoding='utf-8',newline='').read(); p1=open(P1,encoding='utf-8',newline='').read()
def addids():
    it=open(IDS,encoding='utf-8').read(); add=[i for i in NEW if i not in it.split()]
    if add and not DRY: open(IDS,'w',encoding='utf-8').write(it+('' if it.endswith('\n') else '\n')+'\n'.join(add)+'\n'); print('ids.txt: +%d'%len(add))
if PIN in t: addids(); print('Pass 443: already applied'); sys.exit(0)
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
def stage(i):
    b=re.search(r'<section id="%s">(.*?)</section>'%i,p1,re.S).group(1); return b[b.index('</p>')+4:]
BASE=stage('pr-tb-project'); PREFIX=BASE[:BASE.index('<div class="tbx">')]
TAIL='</div></main></div></div></div>'   # ecol, main, ebody, app, stage
CAPT='Planned: waits on an app PR (orbyn-engineering#2684 makes the pull request route repository-aware; the screen is orbyn-engineering#2735). Today the Pull requests page is keyed by project and has no repository choice. A project can have several repositories (Settings · Projects: several repositories), and a thread can span them. '
SAMPLE='Sample names, numbers and branches. Designer-worded: the Repository menu, its counts and every sentence in this frame, since no app code draws them yet. '
GRID='grid-template-columns:24px minmax(0,1fr) 132px 118px 130px 44px 44px'
HEAD='<div class="tr h" style="%s"><span></span><span>Title and state</span><span>Checks</span><span>Reviewers</span><span>Your review</span><span aria-label="Comments"></span><span>Updated</span></div>'%GRID
def av(l,c): return '<span class="av2" style="background:var(--%s)">%s</span>'%(c,l)
def row(title,sub,res,rev,cm,age,draft=False):
    d='<span class="pillx" style="margin-left:8px;height:18px;font-size:11px;flex:none">Draft</span>' if draft else ''
    return '<div class="tr" style="%s;"><span></span><span style="display:block;min-width:0"><span style="display:flex;align-items:center;min-width:0"><b style="font-weight:500;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;min-width:0">%s</b>%s</span><span class="t3" style="font-size:12px;display:block;overflow:hidden;white-space:nowrap;text-overflow:ellipsis">%s</span></span><span class="tcell">%s</span><span class="tcell">%s</span><span><span class="t3">—</span></span><span class="tcell"><span class="t3" style="display:inline-flex;align-items:center;gap:4px">%s</span></span><span><span class="t3">%s</span></span></div>'%(GRID,title,d,sub,res,rev,cm,age)
RUN='<span class="res blue"><i class="spin" aria-label="Working"></i>Running · 2 of 4</span>'; FAIL='<span class="res red">Failing</span>'; PASS='<span class="res">Passing</span>'
AVS=av('RC','c1')+av('SR','c2'); AV1=av('SR','c2')
PRJ='<span class="sel"><span class="dots"><i style="background:var(--c1)"></i></span>&nbsp;&nbsp;orbyn-engineering</span>'
def bar(repo,on=False,counts=('4','1')):
    return ('<div class="tbx"><div class="tbp"><span class="pill on">Open · %s</span><span class="pill">Drafts · %s</span><span class="pill">Merged</span><span class="pill">Closed</span></div><div class="tbr"><div class="fld sr"><div class="inp"><span class="fph">Search, or label:bug</span><kbd>/</kbd></div></div>%s<span class="sel%s">%s</span><span class="sel">Filters</span><span class="sel">Sort: Updated</span></div></div>'%(counts[0],counts[1],PRJ,' on' if on else '',repo))
def table(rows): return '<div class="pad" style="padding-top:0"><div class="tbl">'+HEAD+''.join(rows)+'</div></div>'
def mi(name,k,checked=False,dot='c1',extra=''):
    return '<div class="mi" role="menuitemradio" aria-checked="%s"><span class="cs"></span><span class="sw" style="background:%s;width:9px;height:9px;border-radius:50%%;flex:none"></span>%s%s<span class="k">%s</span></div>'%('true' if checked else 'false','var(--%s)'%dot if dot else 'transparent;box-shadow:inset 0 0 0 1.5px var(--line2)',name,extra,k)
def menu(items,search=False,w=250,top=98,right=150):
    s=('<div class="field" style="height:28px;margin:2px 6px 6px;color:var(--t3);font-size:12.5px">Search repositories</div>' if search else '')
    return '<div class="menu" style="right:%dpx;top:%dpx;width:%dpx"><div class="mh2">Repository</div>%s%s</div>'%(right,top,w,s,''.join(items))
def centre(icon_col,title,body,extra=''): return '<div style="flex:1;display:flex;flex-direction:column;align-items:flex-start;justify-content:center;gap:8px;padding:0 28px 80px"><span style="color:%s"></span><b style="font-weight:500;font-size:15px;color:var(--t1)">%s</b><span class="t3" style="max-width:480px">%s</span>%s</div>'%(icon_col,title,body,extra)
def frame(i,h2,cap,inner): return '<section id="%s"><h2>%s<span class="sbb-label">Planned</span></h2><p>%s%s %s %s</p>%s</section>'%(i,h2,CAPT,cap,SAMPLE,PIN,inner)
R1,R2,R3='orbyn-engineering','orbyn-planner','orbyn-docs'
all_rows=[row('Return to the page people came from','#142 · fix/login · %s · riley'%R1,RUN,AVS,'3','4m'),
          row('Calendar feed token','#3 · feat/calendar · %s · sam'%R2,PASS,AV1,'2','1h'),
          row('Project icon picker','#139 · feat/icon-picker · %s · mika'%R1,FAIL,AVS,'12','2h'),
          row('Footer links','#57 · fix/footer · %s · mika'%R3,'<span class="t3">No checks</span>','','—','3d',True)]
# 1: menu open on the list
f1=frame('pulls-repo-menu','Pull requests: choose a repository','The Repository button sits beside the project button and appears only when the chosen project has more than one repository; with one repository there is no button and the page is as drawn in pr-tb-project. Its menu starts with All repositories (the total) and lists each repository with its count of open pull requests, the current one checked. Rows read the repository name in their second line when the list spans repositories. The choice is kept per project and the search, filters and sort apply inside it.',
   PREFIX+bar('All repositories',True)+table(all_rows)+'</div>'+menu([mi('All repositories','4',True,None),mi(R1,'2',False,'c1'),mi(R2,'1',False,'c2'),mi(R3,'1',False,'c3')])+'</main></div></div></div>')
# 2: one repository
one_rows=[row('Calendar feed token','#3 · feat/calendar · sam',PASS,AV1,'2','1h'),row('Reminder emails','#7 · feat/reminders · riley',RUN,AVS,'0','5h')]
f2=frame('pulls-repo-one','Pull requests: one repository','With a repository chosen the list shows only its pull requests; the button names it and the second line of each row drops the repository name, because the button says it. The counts on Open and Drafts are that repository’s. The detail of a row opens with the repository named (pull-detail-repo) and Merge, Review and Open on GitHub act on that repository only.',
   PREFIX+bar(R2,False,('2','0'))+table(one_rows)+TAIL)
# 3: many repositories
names=[('orbyn-engineering','c1','2'),('orbyn-planner','c2','1'),('orbyn-docs','c3','1'),('orbyn-web','c1','0'),('orbyn-service','c2','0'),('orbyn-mobile','c3','0'),('orbyn-brand','c1','0'),('orbyn-infra','c2','0'),('orbyn-sdk','c3','0')]
total=sum(int(k) for _,_,k in names)
f3=frame('pulls-repo-many','Pull requests: nine repositories','From seven repositories on, the menu gets a search field at the top, and the list scrolls inside the menu with All repositories always first. A repository with no open pull request stays in the list with a 0, muted, so the person can still open its merged and closed ones.',
   PREFIX+bar('All repositories',True,(str(total),'1'))+table(all_rows)+'</div>'+menu([mi('All repositories',str(total),True,None)]+[mi(n,k,False,c) for n,c,k in names],search=True,w=270,right=144)+'</main></div></div></div>')
# 4: loading
skel='<div class="tr" style="%s"><span><span class="skel" style="width:18px;height:18px;border-radius:6px"></span></span><span style="display:flex;flex-direction:column;gap:8px"><span class="skel" style="width:55%%;border-radius:6px"></span><span class="skel" style="width:30%%;border-radius:6px"></span></span><span><span class="skel" style="width:72px;border-radius:6px"></span></span><span></span><span><span class="skel" style="width:84px;border-radius:6px"></span></span><span></span><span><span class="skel" style="width:32px;border-radius:6px"></span></span></div>'%GRID
f4=frame('pulls-repo-loading','Pull requests: reading each repository','Choosing a repository, or opening a project with several, reads each repository’s pull requests on its own. The rows that have arrived are drawn at once; the repositories still being read show skeleton rows under them and the button counts only what has arrived (Open · 2 for now). Nothing else on the page moves.',
   PREFIX+bar('All repositories',False,('2','0'))+'<div class="pad" style="padding-top:0"><div class="tbl">'+HEAD+row('Return to the page people came from','#142 · fix/login · %s · riley'%R1,RUN,AVS,'3','4m')+row('Project icon picker','#139 · feat/icon-picker · %s · mika'%R1,FAIL,AVS,'12','2h')+skel+skel+'</div></div>'+TAIL)
# 5: empty repository
f5=frame('pulls-repo-empty','Pull requests: a repository with none','A repository with no pull requests under the current pill says so in its own name and points to where one starts: a thread’s Git menu for that repository (t3gap-repos-git-menu-pr). Merged and Closed still list that repository’s history.',
   PREFIX+bar(R3,False,('0','0'))+centre('var(--t3)','No open pull requests in %s.'%R3,'Pull requests from this repository show up here, with checks and review state.','<span class="t3">Open one from the Git menu of %s in a thread that includes it.</span>'%R3)+TAIL)
# 6: one repository could not be read
banner='<div style="margin:10px 0 8px;padding:9px 12px;border-radius:8px;box-shadow:0 0 0 1px var(--line2);display:flex;align-items:center;gap:10px;font-size:12.5px"><span style="color:var(--red)">●</span><span class="t2"><b style="font-weight:500">%s’s pull requests could not be read.</b> The list below is the other repositories; its count is left out of Open.</span><span class="ghost" style="margin-left:auto;flex:none">Retry %s</span></div>'%(R3,R3)
f6=frame('pulls-repo-read-failed','Pull requests: one repository could not be read','When one repository’s read fails (a 404, a rate limit or a sign-in that lost access) the others still list. A line above the table names the repository, says what is missing and offers Retry for that one repository; the repository stays in the menu with a Could not read mark instead of a count. When every repository fails the page shows the existing Can’t reach GitHub state (pr-list-error). The words are designer-worded.',
   PREFIX+bar('All repositories',True,('3','0'))+'<div class="pad" style="padding-top:0">'+banner+'<div class="tbl">'+HEAD+''.join(all_rows[:3])+'</div></div></div>'+menu([mi('All repositories','3',True,None),mi(R1,'2',False,'c1'),mi(R2,'1',False,'c2'),mi(R3,'',False,'c3','')+'']).replace('<span class="k"></span>','<span class="k" style="color:var(--red)">Could not read</span>')+'</main></div></div></div>')
# 7: detail
d=stage('pull-detail')
d=rep(d,'<h3>Return to the page people came from</h3><span class="sub">#142 · orbyn-engineering<span class="pillx blue" style="margin-left:8px">Open</span></span>','<h3>Calendar feed token</h3><span class="sub">#3 · %s<span class="pillx blue" style="margin-left:8px">Open</span></span>'%R2)
d=rep(d,'<div class="kv"><span>Status</span><b>Open</b></div>','<div class="kv"><span>Repository</span><b>%s</b></div><div class="kv"><span>Status</span><b>Open</b></div>'%R2)
d=rep(d,'<b class="mono">fix/login → main</b>','<b class="mono">feat/calendar → main</b>')
d=rep(d,'<div class="kv"><span>Thread</span><b>Fix login redirect</b></div>','<div class="kv"><span>Thread</span><b>Fix login redirect · 3 repositories</b></div>')
d=rep(d,'<span class="t3" style="font-size:12px;margin-top:6px">Checks are still running.</span>','<span class="t3" style="font-size:12px;margin-top:6px">Checks are still running. Merge and Review act on %s only; the other repositories’ pull requests in this thread are not touched.</span>'%R2)
d=rep(d,'<span class="ghost">Open on GitHub</span>','<span class="ghost">Open on GitHub</span><span class="ghost">All %s pull requests</span>'%R2) if False else d
f7=frame('pull-detail-repo','Pull request: its repository named','The detail of a pull request in a multi-repository project names its repository twice: after the number under the title and as the first row of the side card. Merge, Review and Open on GitHub act on that repository’s pull request only; the line under the merge buttons says so. The merge and review dialogs are the ones already drawn for a thread (t3gap-repos-merge-dialog, t3gap-repos-review-dialog); only their target is now chosen by this screen as well as by the thread’s Git menu.',d)
out=f1+f2+f3+f4+f5+f6+f7
for s in (f1,f2,f3,f4,f5,f6,f7): assert bal(s)==0,s[:80]
i=t.rfind('</section>'); assert i>0
t=t[:i+10]+out+t[i+10:]
j=t.index('</nav>',t.index('aria-label="Screens"'))
t=t[:j]+''.join('<a href="#%s">%s</a>'%(a,b) for a,b in [('pulls-repo-menu','Pull requests: choose a repository'),('pulls-repo-one','Pull requests: one repository'),('pulls-repo-many','Pull requests: nine repositories'),('pulls-repo-loading','Pull requests: reading each repository'),('pulls-repo-empty','Pull requests: a repository with none'),('pulls-repo-read-failed','Pull requests: one repository could not be read'),('pull-detail-repo','Pull request: its repository named')])+t[j:]
ids=re.findall(r'<section id="([^"]+)"',t); assert len(ids)==len(set(ids)); assert len(t.encode())<5_000_000
if DRY: print('dry run ok'); sys.exit(0)
open(P2,'w',encoding='utf-8',newline='').write(t); addids(); print('Pass 443 applied')
