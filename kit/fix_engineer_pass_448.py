#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 448: per-repository choices, orbyn-engineering#1052. Seven frames on page 2, built from page 1's multi-repository Changes,
header, explorer and hunk-error stages: the Repository chip beside the header Git button and its open menu, the chip in the
explorer header, the Trust repository… notice on a refused hunk revert, the 200 shown cap note, and the turn picker's
"repo not counted" caption (one repository Beta, several Planned). Idempotent; --dry-run."""
import os, re, sys
from html.parser import HTMLParser
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P1=os.path.join(ROOT,'artifacts','engineer-designs.html'); P2=os.path.join(ROOT,'artifacts','engineer-designs-2.html')
IDS=os.path.join(ROOT,'briefs','engineering-design-match','ids.txt')
PIN='Pass 448 (per-repository choices, orbyn-engineering#1052).'
NEW=['repo-choice-header','repo-choice-header-menu','repo-choice-explorer','repo-choice-untrusted-write','repo-choice-cap-200','repo-choice-turn-one','repo-choice-turn-many']
DRY='--dry-run' in sys.argv
t=open(P2,encoding='utf-8',newline='').read(); p1=open(P1,encoding='utf-8',newline='').read()
def addids():
    it=open(IDS,encoding='utf-8').read(); add=[i for i in NEW if i not in it.split()]
    if add and not DRY: open(IDS,'w',encoding='utf-8').write(it+('' if it.endswith('\n') else '\n')+'\n'.join(add)+'\n'); print('ids.txt: +%d'%len(add))
if PIN in t: addids(); print('Pass 448: already applied'); sys.exit(0)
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
SVG=r'<svg.*?</svg>'
def svgs(s): return re.findall(SVG,s,re.S)
G=stage('t3gap-repos-changes-groups'); H=stage('t3gap-repos-thread-git-menu'); T=stage('changes-turn-picker')
X=stage('explorer-default'); R=stage('hunk-revert-error'); GIT=stage('git')
FOLDER=svgs(re.search(r'aria-label="Repositories">(.*?)Repos 2',H,re.S).group(0))[0]
gb=re.search(r'aria-label="Git">(.*?)</span>',GIT,re.S).group(1); GITI,CHEV=svgs(gb)[0],svgs(gb)[1]
CHK=svgs(re.search(r'<div class="mi on" role="menuitemradio" tabindex="0">(.*?)Turn 2',T,re.S).group(0))[0]
ALERT=svgs(re.search(r'<div class="banner err" style="margin:6px 0">(.*?)<div>',R,re.S).group(0))[0]
APP='app origin/main db339275e'
def frame(i,h2,label,cap,st): return '<section id="%s"><h2>%s<span class="sbb-label">%s</span></h2><p>%s %s</p>%s</section>'%(i,h2,label,cap,PIN,st)
SAMPLE='Names, paths, branches, counts and times are samples.'
def chip(name,open_=False,style=''):
    return '<span class="prchip" role="button" aria-haspopup="menu" aria-expanded="%s" aria-label="Repository: %s"%s>%s%s%s</span>'%('true' if open_ else 'false',name,(' style="%s"'%style) if style else '',FOLDER,name,CHEV)
GITBTN='<span class="dbtn" role="button" aria-haspopup="menu" aria-expanded="false" aria-label="Git">%sGit%s</span>'%(GITI,CHEV)
def mrow(name,checked,mark=''):
    lead=CHK if checked else '<span style="width:14px"></span>'
    k='<span class="k">%s</span>'%mark if mark else ''
    return '<div class="mi%s" role="menuitem"%s tabindex="0">%s%s%s</div>'%(' on' if checked else '',' aria-current="true"' if checked else '',lead,name,k)
def repomenu(rows,left,top,w=250): return '<div class="menu" role="menu" aria-label="Repository" style="left:%dpx;top:%dpx;width:%dpx"><div class="mh2">Act on repository</div>%s</div>'%(left,top,w,''.join(rows))
def header(n,open_=False,second='orbyn-engineering'):
    """The multi-repository thread of t3gap-repos-thread-git-menu, with the chip and the Git button first in the header, and no Git menu."""
    s=H; i=s.index('<div class="menu" role="menu" aria-label="Git menu for orbyn-planner"'); j=s.index('</main>',i); s=s[:i]+'@MENU@'+s[j:]
    s=rep(s,'<div class="acts"><span class="prchip" role="button" aria-haspopup="dialog" aria-expanded="false" aria-label="Repositories">','<div class="acts">'+chip(second,open_)+GITBTN+'<span class="prchip" role="button" aria-haspopup="dialog" aria-expanded="false" aria-label="Repositories">')
    return rep(s,'</svg>Repos 2</span>','</svg>Repos %d</span>'%n)
TESTS_GIT='web/src/features/thread/GitControl.repos.test.tsx'
# 1: the chip beside the Git button
f1=frame('repo-choice-header','Thread header: the Repository chip beside Git','Beta',
 ('Beta (jsdom-tested; %s, %s, ‘a multi-repository thread defaults to the primary and sends no repo_id for it, then the chosen repository\'s id’, ‘an ordinary thread (404 on the repositories) has no chooser and sends no repo_id’; web/src/features/repos/choice.test.tsx, ‘draws nothing when the repositories answer 404’, ‘a thread with no list (404), or in one repository, has no choice and no repo_id’). '
  'Not asserted: pixels, the chip’s place left of Git, its icon, the order of the other header buttons. '
  'A thread in two or more repositories draws one chip, “Repository: &lt;name&gt;”, in front of the Git button; an ordinary thread, or one in a single repository, draws none and the header is as every other frame draws it. The chip names the repository the Git menu acts on, the primary (the project’s own repository) until the person picks another, and sends no repo_id for the primary. '
  'The same choice is shared by the header Git menu, the branch dialog, the commit picker and the Commit and Branch scopes under Changes (docs/multi-repo.md, “Repository choice”); it is kept in memory for the thread. Its open menu is in repo-choice-header-menu. '
  'Differences: the Repos and PR chips and Details keep their places after Git; the name is cut to one line like any service name. %s')%(APP,TESTS_GIT,SAMPLE),
 header(3).replace('@MENU@',''))
# 2: its open menu
MENU=repomenu([mrow('orbyn-engineering',True),mrow('orbyn-planner',False),mrow('orbyn-docs',False,'Not trusted')],42,40)
f2=frame('repo-choice-header-menu','Thread header: the Repository menu','Beta',
 ('Beta (jsdom-tested; %s, web/src/features/repos/choice.test.tsx, ‘draws the chooser with the primary selected, switches on a pick and checks the chosen one’; %s, ‘keeps the chooser when the chosen repository can\'t answer Git questions, so another can be picked’). '
  'Not asserted: pixels, the menu’s width, the heading “Act on repository”, the “Not trusted” mark. '
  'The chip opens a menu of the thread’s repositories, the current one checked. A pick changes the chip and every read and write that follows (branches, commits, Git actions, the diff of a commit or branch scope) carries that repository’s id. A repository that is not trusted can still be picked: its actions are then refused, so its row says Not trusted instead of hiding it (the Git menu stays so another repository can be chosen, with its Git items off). See t3gap-repos-git-menu-untrusted for what the person sees there. %s')%(APP,TESTS_GIT,SAMPLE),
 header(3,True).replace('@MENU@',MENU))
# 3: explorer header
TX='web/src/features/workspace/explorer/Explorer.repos.test.tsx'
xs=X; k=xs.index('<div class="x2tree"')
xchip='<div style="display:flex;align-items:center;min-width:0;padding:0 8px 6px">'+chip('orbyn-engineering',False,'min-width:0;max-width:100%;overflow:hidden')+'</div>'
xs=xs[:k]+xchip+xs[k:]
f3=frame('repo-choice-explorer','Left bar, Files: the Repository chip','Beta',
 ('Beta (jsdom-tested; %s, %s, ‘offers the repository chooser, opens the primary repository\'s tree, and sends no repo_id for it’, ‘an ordinary thread draws no chooser and asks for no repository tree’, ‘a thread in one repository keeps today\'s explorer: no chooser and no repository tree read’). '
  'Not asserted: pixels, the chip’s row height or padding, that it sits between the title line and the tree. '
  'docs/multi-repo.md (“The thread’s repository tree”) listed this chip as undrawn. In the Files view of a thread in two or more repositories it sits under the Threads | Files switch and its tools, above the tree, and names the repository the tree shows. It is the same choice as the header chip (repo-choice-header) and the Changes panel: picking another repository here changes them too, and the tree is read with that repository’s id (none for the primary). A thread in one repository, and an ordinary thread, draw no chip and keep explorer-default as it is. '
  'Differences: the app draws a “Filter files in this worktree” field under the chip; explorer-default does not draw it either, so it is left out here. %s')%(APP,TX,SAMPLE),
 xs)
# 4 and later: Changes of the multi-repository thread
def groups(n=3): return rep(G,'</svg>Repos 2</span>','</svg>Repos %d</span>'%n)
# 3: 409 repo_untrusted on a hunk revert
TD='web/src/features/panels/diff/DiffPanel.repos.test.tsx'; TH='web/src/features/panels/diff/DiffPanel.hunks.test.tsx'
g=groups(3)
banner=('<div class="banner err" style="margin:6px 0;flex-wrap:wrap">%s<div style="flex:1 1 150px"><b style="font-weight:500">Couldn’t revert the hunk.</b> Trust this repository before using it. Nothing was changed.</div><div class="end" style="flex:1 1 100%%;margin-left:0"><span class="btn sm" role="button">Trust repository…</span><span class="btn sm" role="button">Refresh diff</span></div></div>'%ALERT)
g=rep(g,'<div class="fl2">',banner+'<div class="fl2">')
i=g.index('<div class="d2">'); j=g.index('</div></aside>',i)
HUNK=('<div class="d2"><div class="hh2 pd-hh"><span>@@ feed(token)</span><span class="pd-ha"><span class="pd-hb">'+svgs(R)[-1]+'Revert hunk</span></span></div>'
 '<div class="l "><i>8</i><b></b><code>export function feed(user) {</code></div><div class="l add"><i>9</i><b>+</b><code>  const token = tokenFor(user)</code></div><div class="l add"><i>10</i><b>+</b><code>  return url(user, token)</code></div><div class="l "><i>11</i><b></b><code>}</code></div></div>')
g=g[:i]+HUNK+g[j:]
f4=frame('repo-choice-untrusted-write','Changes: a hunk revert refused because the repository is not trusted','Beta',
 ('Beta (jsdom-tested; %s, %s, ‘a 409 repo_untrusted on a hunk revert offers the trust dialog; trusting is one write and the revert is not repeated’, ‘offers no trust dialog on an ordinary thread\'s refused write’; %s:439, ‘shows the service\'s words for repo_untrusted (409) and not the changed-file message’). '
  'Not asserted: pixels, the order of the two buttons, their style, the icon. '
  'Reverting a hunk of orbyn-planner is refused with 409 repo_untrusted. The notice under the scope row is the existing one (hunk-revert-error), with the service’s sentence and “Nothing was changed.”, and gets one more button, “Trust repository…”, beside Refresh diff. The button opens the same trust dialog the repository’s Git menu opens (t3gap-repos-git-menu-untrusted; no new dialog is drawn): one click is one write, and trusting clears the notice and reads again. The refused revert is not repeated; the person presses Revert hunk again. '
  'The notice is offered for a multi-repository thread only: an ordinary thread’s refused write keeps the plain notice without the button. docs/multi-repo.md says an undo and a line edit refused the same way show it too; the cited tests drive a hunk revert only. How the repository came to be untrusted after its diff was read is not drawn. %s')%(APP,TD,TH,SAMPLE),
 g)
# 5: the 200-file cap
g=groups(3)
cap=('<span class="fl-cap" style="color:var(--t3);font-weight:400;white-space:nowrap;font-size:12px" title="The service lists at most 200 files for a repository.">200 shown</span>')
g=rep(g,'<span class="num" style="margin-left:auto">+15 <span class="r">−0</span></span>','<span class="num" style="margin-left:auto">+2,114 <span class="r">−388</span></span>'+cap)
g=rep(g,'<span class="nm">calendar/feed.test.ts</span><span class="num">+12 −0</span></div>','<span class="nm">calendar/feed.test.ts</span><span class="num">+12 −0</span></div><div class="fli"><span class="xm m">M</span><span class="nm">calendar/ics.ts</span><span class="num">+9 −4</span></div><div class="fli"><span class="xm m">M</span><span class="nm">calendar/range.ts</span><span class="num">+6 −2</span></div>')
g=rep(g,'+20 <span class="r">−3</span>','+2,118 <span class="r">−391</span>')
f5=frame('repo-choice-cap-200','Changes: a repository at the 200-file cap','Beta',
 ('Beta (tested against a real service, not jsdom; %s, web/e2e/real/multi-repo-changes.spec.ts:276, ‘a repository at the 200-file cap says 200 shown, and one below it says nothing’). '
  'Not asserted: pixels, the note’s colour and weight, its place between the +/− counts and the Git menu, the sample rows. '
  'The service lists at most 200 files for a repository. When a repository’s list is that long its group header says “200 shown”, quietly, after the counts, with the title “The service lists at most 200 files for a repository.”; a repository below the cap (orbyn-engineering here) says nothing, and a repository with no changed file has no group. The figure is the service’s, not a count of the rows drawn. '
  'The list draws 50 rows at a time and Show more files draws the rest, and the groups are built from the rows drawn, so a repository whose first changed file falls past the first page has no group header, and no note, until the person presses Show more files (docs/multi-repo.md, “The 200-file cap”). %s')%(APP,SAMPLE),
 g)
# 6 and 7: the turn picker's caption
def turn(n,rows):
    gg=groups(n); pre=gg[:gg.index('<div class="ch2">')]
    mid=T[T.index('<div class="ch2">'):T.index('<div class="menu"')]
    one='<div class="fli on"><span class="xm m">M</span><span class="nm">auth/redirect.test.ts</span><span class="num">+2 −2</span></div></div>'
    head='<div role="group" aria-label="orbyn-engineering changes"><div style="display:flex;align-items:center;gap:8px;padding:8px 8px 3px;min-width:0"><b style="font-weight:500;color:var(--t1);font-size:12.5px;flex:none">orbyn-engineering</b><span class="mono t3" style="font-size:11.5px">fix/login</span><span class="num" style="margin-left:auto">+2 <span class="r">−2</span></span></div>'
    mid=rep(mid,one,head+one+'</div>')
    m=('<div class="menu" role="menu" aria-label="Turn" style="right:20px;top:112px;width:430px"><div class="mh2">Turns in this thread</div>%s</div>'%rows)
    return pre+mid+m+'</main></div></div></div>'
def trow(label,cap,on): return '<div class="mi%s" role="menuitemradio" tabindex="0">%s%s<span class="k">%s</span></div>'%(' on' if on else '',CHK if on else '<span style="width:14px"></span>',label,cap)
f6=frame('repo-choice-turn-one','Changes: the turn picker names a repository it did not count','Beta',
 ('Beta (jsdom-tested; %s, %s, ‘sums a turn\'s totals over the trusted repositories, names the one it did not count, and asks each repository with its own repo_id’, ‘a repository whose turn read fails is not counted as zero changes’; web/src/features/panels/diff/pickers.tsx:30). '
  'Not asserted: pixels, the menu’s width, the caption’s colour, the figures of Turn 2. '
  'In a thread across repositories a turn’s totals are summed over the trusted repositories, one read each. A repository that is not trusted (orbyn-docs here), or whose read fails, is left out of the sum, and the row says so at the end of its caption, “14:12 · +3 −3 · 3 files · 1 repo not counted”, instead of counting it as zero changes. If no repository could be read the row has no figures. An ordinary thread’s row is as changes-turn-picker draws it. %s')%(APP,TD,SAMPLE),
 turn(3,trow('Turn 2','14:31 · +2 −2 · 1 file · 1 repo not counted',True)+trow('Turn 1','14:12 · +3 −3 · 3 files · 1 repo not counted',False)))
f7=frame('repo-choice-turn-many','Changes: the turn picker, two repositories not counted','Planned',
 ('Planned: a copy change in the #1052 pull request, not built. Today the app writes the count and the word “repo” whatever the number (web/src/features/panels/diff/pickers.tsx:30, “${own.skipped} repo not counted”), so two repositories would read “2 repo not counted”. The caption takes the plural from the count: “1 repo not counted”, “2 repos not counted”. The singular is drawn as built in repo-choice-turn-one. Everything else on the row stays. The sample is a thread with four repositories, two of them not trusted (orbyn-docs, orbyn-web); the wording of the plural is designer-worded. %s')%SAMPLE,
 turn(4,trow('Turn 2','14:31 · +2 −2 · 1 file · 2 repos not counted',True)+trow('Turn 1','14:12 · +3 −3 · 3 files · 2 repos not counted',False)))
FR=[f1,f2,f3,f4,f5,f6,f7]
for s in FR: assert bal(s)==0,s[:90]
assert [re.match(r'<section id="([^"]+)"',s).group(1) for s in FR]==NEW
out=''.join(FR)
i=t.rfind('</section>'); assert i>0
t=t[:i+10]+out+t[i+10:]
j=t.index('</nav>',t.index('aria-label="Screens"'))
NAV=[('repo-choice-header','Header: Repository chip'),('repo-choice-header-menu','Header: Repository menu'),('repo-choice-explorer','Left bar: Repository chip'),('repo-choice-untrusted-write','Changes: hunk revert refused, not trusted'),('repo-choice-cap-200','Changes: 200 shown'),('repo-choice-turn-one','Changes: turn picker, 1 repo not counted'),('repo-choice-turn-many','Changes: turn picker, 2 repos not counted')]
t=t[:j]+''.join('<a href="#%s">%s</a>'%a for a in NAV)+t[j:]
ids=re.findall(r'<section id="([^"]+)"',t); assert len(ids)==len(set(ids)); assert len(t.encode())<5_000_000
if DRY: print('dry run ok, size',len(t.encode())); sys.exit(0)
open(P2,'w',encoding='utf-8',newline='').write(t); addids(); print('Pass 448 applied')
