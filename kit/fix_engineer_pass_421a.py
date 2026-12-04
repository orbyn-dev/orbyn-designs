#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 421a (app origin/main fcd315bfb): the seven issues-views-* frames (page 2) flip to Beta, stages matched to the built
saved-views menu (web/src/features/issues/IssueViews.tsx, views.ts, views.css; tests IssueViews.test.tsx, views.test.ts; app #2553).
Idempotent; --dry-run; --page1 PATH / --page2 PATH (page 1 is only read, to check the pin and ids; page 2 is written)."""
import os, re, sys
from html.parser import HTMLParser
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def arg(name,default):
    if name in sys.argv:
        i=sys.argv.index(name); assert i+1<len(sys.argv),name; return sys.argv[i+1]
    return default
P1=arg('--page1',os.path.join(ROOT,'artifacts','engineer-designs.html'))
P2=arg('--page2',os.path.join(ROOT,'artifacts','engineer-designs-2.html'))
PIN='Pass 421a (app origin/main fcd315bfb).'
DRY='--dry-run' in sys.argv
rd=lambda p: open(p,encoding='utf-8',newline='').read()
class Bal(HTMLParser):
    V={'area','base','br','col','embed','hr','img','input','link','meta','param','source','track','wbr'}
    def __init__(s): super().__init__(convert_charrefs=False); s.st=[]; s.bad=0
    def handle_starttag(s,t,a):
        if t not in s.V: s.st.append(t)
    def handle_endtag(s,t):
        if t in s.V: return
        if s.st and s.st[-1]==t: s.st.pop()
        else: s.bad+=1
def bal(x): b=Bal(); b.feed(x); return b.bad+len(b.st)
def sec(t,i):
    m=re.search(r'<section id="'+re.escape(i)+r'">.*?</section>',t,re.S); assert m,i; return m
def rep(s,a,b,n=1):
    assert s.count(a)==n,('mismatch',s.count(a),n,a[:90]); return s.replace(a,b)
t1,t2=rd(P1),rd(P2)
if PIN in t2: print('Pass 421a: already applied'); sys.exit(0)
assert PIN not in t1 and PIN not in t2
N0=len(t2)

APP='web/src/features/issues/IssueViews.test.tsx'
UNIT='web/src/features/issues/views.test.ts'
LAYERS='<svg class="ic sm" aria-hidden="true"><use href="#i-layers"/></svg>'
SUM_OLD='Open · label bug · assignee riley · sort Updated'
SUM_NEW='Open · label bug · assigned to me · sort Updated'
RED=lambda x:'<span style="color:var(--red);font-size:12px">'+x+'</span>'
SUMSPAN=lambda: '<span class="t3" style="font-size:12px;line-height:1.4">'+SUM_NEW+'</span>'
EXTRA='The Views control has no icon and the menu no heading above its rows, as built.'
TAIL=' Not built, and no tests exist. Every name and number in the frame is a sample.  Pass 406 (app origin/main 8cabd74bd).'
q=lambda x:'‘'+x+'’'

# counts of each stage change per frame: (chip, summary, heading Saved views, heading Views, layers, more-about, check rows, group)
def stage(s,fid,c):
    """c: expected counts. chip, summ, h1, h2, lay, more, f1, f0, hp, sel1, sel2, menus"""
    s=rep(s,'assignee:riley <span class="icb" role="button" aria-label="Remove assignee:riley"','Assigned to me <span class="icb" role="button" aria-label="Remove Assigned to me"',c['chip'])
    s=rep(s,SUM_OLD,SUM_NEW,c['summ']) if c['summ'] else s
    assert s.count('assignee riley')==0 and s.count('assignee:riley')==0
    if c['h1']: s=rep(s,'<div class="mh2">Saved views</div>','',c['h1'])
    if c['h2']: s=rep(s,'<div class="mh2">Views</div>','',c['h2'])
    s=rep(s,LAYERS,'',c['lay'])
    s=rep(s,'aria-haspopup="menu" aria-label="Views"','aria-haspopup="dialog" aria-label="Views"',c['lay'])
    nm='<span style="max-width:150px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">'
    if c.get('named'): s=rep(s,'aria-label="Views">'+nm+'My open bugs</span>','aria-label="Views: My open bugs">'+nm+'My open bugs</span>',c['named'])
    if c.get('edited'): s=rep(s,'aria-label="Views">'+nm+'My open bugs · edited</span>','aria-label="Views: My open bugs, edited">'+nm+'My open bugs · edited</span>',c['edited'])
    if c['more']:
        s=rep(s,'aria-label="More about ','aria-label="More actions for ',c['more'])
        s=rep(s,'role="menuitemradio" aria-checked="true"','role="button" aria-pressed="true"',c['f1'])
        s=rep(s,'role="menuitemradio" aria-checked="false"','role="button" aria-pressed="false"',c['f0'])
        # the check sits after the name and summary, before the “⋯”, and only on the applied row
        pat=re.compile(r'<span class="cs">(<svg class="ic sm" aria-hidden="true"><use href="#i-check2"/></svg>)?</span>(<span style="display:flex;flex-direction:column;line-height:1.25;min-width:0;flex:1">(?:(?!</small>).)*</small></span>)(?=<span class="icb)',re.S)
        s,k=pat.subn(lambda m:m.group(2)+('<span class="cs">'+m.group(1)+'</span>' if m.group(1) else ''),s)
        assert k==c['more'],('rows',k,c['more'])
        assert 'class="cs"></span>' not in s
    return s

def head(h,fid,gaps,titles,add,extra=EXTRA):
    m=re.fullmatch(r'<section id="'+re.escape(fid)+r'"><h2>(.*?)<span class="sbb-label">Planned</span></h2><p>(.*?)</p>',h,re.S); assert m,fid
    old=m.group(2)
    assert old.startswith('Planned. ') and old.endswith(TAIL),fid
    old=old[len('Planned. '):-len(TAIL)]
    for a,b in add: old=rep(old,a,b)
    cite=titles
    cap=('Beta (jsdom-tested; '+cite+'). Not asserted: pixels, colours, motion; '+gaps+', and that it was not run in a real browser. '
         +old+' Every name and number in the frame is a sample. '+extra+' '+PIN)
    return '<section id="'+fid+'"><h2>'+m.group(1)+'<span class="sbb-label">Beta</span></h2><p>'+cap+'</p>'

def frame(t,fid,c,gaps,titles,add,extra=EXTRA,extra_stage=None):
    S=sec(t,fid); s=S.group(0)
    i=s.index('<div class="stage">'); h,b=s[:i],s[i:]
    h=head(h,fid,gaps,titles,add,extra)
    b=stage(b,fid,c)
    if extra_stage: b=extra_stage(b)
    return t.replace(S.group(0),h+b)

DEF=dict(more=0,f1=0,f0=0)
# ---- 1 empty
T=APP+', '+q('the menu says there are no saved views and Save is off with the reason while there is nothing to save')+' and '+q('a sort other than Updated counts as something to save')
G=('the Views control’s chevron and its place beside Sort (the test finds the control by its name); that Save also turns on for search text, a label or an assignee (the test covers the tab and the sort); '
   'the Sort control, which is live only once the service offers sorting (the test’s mock does; issue-write-not-offered draws it Planned); the sample issue list and sidebar')
t2=frame(t2,'issues-views-empty',dict(chip=0,summ=0,h1=1,h2=0,lay=1,**DEF),G,T,[])

# ---- 2 menu
T=APP+', '+q('choosing a row sets the tab, label, assignee, search and sort, keeps the tracker, and the list follows')+' and '+q('on a phone the views sit at the top of the Filters sheet')+'; '+UNIT+', '+q('the summary names the tab, labels, assignee, search and sort')
G=('the check mark and the “⋯” on each row (the test reads only whether a row is pressed); that Save current filters… comes after the rows; the rest of the Filters sheet on a phone (the test asserts only that the views come first) and that sheet’s Close button; '
   'the sample names and the closed, unassigned and Created words on the stage (the unit test covers the summary words)')
t2=frame(t2,'issues-views-menu',dict(chip=1,summ=2,h1=1,h2=1,lay=1,more=6,f1=2,f0=4,named=1),G,T,[])

# ---- 3 save
T=APP+', '+q('Save adds the view, stores the filters and not the tracker, and the control then reads its name')+'; '+UNIT+', '+q('a search over the stored limits is cut so the saved view stays readable')+' and '+q('a view cut or deduped on save still matches the query it was saved from, so it is not shown as edited')
G=('the form’s place and look under the Views control; the form on a phone (the test opens the desktop form only); the red refusal lines (issues-views-save-refused); the keyboard focus on the Name field')
def save_stage(b):
    b=rep(b,'<div class="menu" role="dialog" aria-label="Save current filters"','<div class="menu" role="dialog" aria-label="Views"')
    old=('<div class="bsheet" style="height:330px" role="dialog" aria-label="Save current filters"><div class="grab"></div><div class="sh"><b style="font-weight:500">Save current filters</b></div>'
         '<div class="sbody" style="padding:6px 8px 0;overflow:hidden;display:flex;flex-direction:column;gap:1px"><div style="display:flex;flex-direction:column;gap:10px;padding:8px"><div class="fld focus"><label>Name</label><div class="inp" style="height:40px"><span class="v">My open bugs</span></div></div>'
         +SUMSPAN()+'</div></div><div style="padding:12px 16px 22px;border-top:1px solid var(--line);display:flex;justify-content:flex-end;gap:8px"><span class="ghost">Cancel</span><span class="btn">Save</span></div></div>')
    new=('<div class="bsheet" style="height:330px" role="dialog" aria-label="Filters"><div class="grab"></div><div class="sh"><b style="font-weight:500">Filters</b></div>'
         '<div class="sbody" style="padding:6px 8px 0;overflow:hidden;display:flex;flex-direction:column;gap:1px"><div style="display:flex;flex-direction:column;gap:10px;padding:8px"><div class="fld focus"><label>Name</label><div class="inp" style="height:40px"><span class="v">My open bugs</span></div></div>'
         +SUMSPAN()+'<div style="display:flex;justify-content:flex-end;gap:8px"><span class="ghost sm" role="button">Cancel</span><span class="btn sm" role="button">Save</span></div></div></div></div>')
    return rep(b,old,new)
t2=frame(t2,'issues-views-save',dict(chip=1,summ=2,h1=0,h2=0,lay=1,**DEF),G,T,
  [('(here “Open · label bug · assignee riley · sort Updated”)','(here “'+SUM_NEW+'”)'),
   ('On a phone the same form opens as a sheet over the list.','On a phone the form opens at the top of the Filters sheet, above the sheet’s own filters (not redrawn).')],
  'The Views control has no icon, as built.',save_stage)

# ---- 4 save-refused
T=APP+', '+q('a name that is taken (ignoring case), empty or over 40 characters is said in one sentence and Save stays off')+' and '+q('at 20 views the form stays open with the limit sentence and Save off')+'; '+UNIT+', '+q('names are unique ignoring case, at most 40 characters, and a rename may change its own case')
G=('the red colour and place of the sentence; that the empty-name sentence is said only once the person has typed in the field (the stage draws it after the name was cleared); the four refusals drawn side by side (the build shows one at a time); the phone, where the same form sits at the top of the Filters sheet')
def refused_stage(b):
    b=rep(b,'<div class="menu" role="dialog" aria-label="Save current filters"','<div class="menu" role="dialog" aria-label="Views"',4)
    for x in ('A view with this name already exists.','You have 20 saved views. Delete one to save another.','The name cannot be empty.','The name is over 40 characters.'):
        b=rep(b,RED(x)+'</div>'+SUMSPAN(),'</div>'+SUMSPAN()+RED(x))
    return rep(b,'<span class="ph">Name</span>','<span class="v"></span>')
t2=frame(t2,'issues-views-save-refused',dict(chip=2,summ=4,h1=0,h2=0,lay=2,**DEF),G,T,
  [('one red sentence under the field, in the style of the title editor','one red sentence under the line that says what is saved, in the style of the title editor'),
   ('Not drawn: the phone sheet, which shows the same sentence under its field.','Not drawn: the phone, where the same form sits at the top of the Filters sheet.')],
  'The Views control has no icon, as built.',refused_stage)

# ---- 5 applied
T=APP+', '+q('removing a chip marks the view edited, and the menu offers Update this view and Save as new view')+' and '+q('Save as new view opens the name form, and changing the tracker does not mark the view edited')
G=('removing a chip other than Assigned to me, or changing the search or sort (the test removes the assignee chip and changes the tab and the tracker; the sort counts only while the service offers it); the ellipsis on a long name; the check mark on the applied row; the phone')
t2=frame(t2,'issues-views-applied',dict(chip=1,summ=1,h1=1,h2=0,lay=2,more=3,f1=1,f0=2,named=1,edited=1),G,T,
  [('Any change to the tab, label, assignee, search text or sort marks the view as edited;','Any change to the tab, label, assignee, search text or sort marks the view as edited (the sort counts only while the service offers it);')])

# ---- 6 row-menu
T=APP+', '+q('Rename puts a name field in place of the row, with the same name rules')+' and '+q('Delete asks first, Cancel keeps the view, Delete removes only the saved view and leaves the filters')
G=('the row menu’s place under the row’s “⋯” and its look; the place of the rename form and the delete question inside the list; renaming or deleting the applied view (the build then renames or clears the applied name; no test); the phone')
def row_stage(b):
    old=('<div class="menu" role="dialog" aria-label="Row menu" style="right:36px;top:208px;width:140px"><div class="mi" role="menuitem" style="gap:9px"><svg class="ic sm" aria-hidden="true"><use href="#i-edit"/></svg>Rename</div>'
         '<div class="mi red" role="menuitem" style="gap:9px"><svg class="ic sm" aria-hidden="true"><use href="#i-trash"/></svg>Delete</div></div>')
    new=('<div class="menu" role="menu" aria-label="Needs triage actions" style="right:36px;top:208px;width:140px"><div class="mi" role="menuitem">Rename</div>'
         '<div class="mi" role="menuitem">Delete</div></div>')
    return rep(b,old,new)
t2=frame(t2,'issues-views-row-menu',dict(chip=3,summ=3,h1=3,h2=0,lay=3,more=7,f1=3,f0=4,named=3),G,T,[],extra_stage=row_stage)

# ---- 7 failed
T=APP+', '+q('when the browser refuses to keep the view the form stays open as typed, says so, and adds nothing')+', '+q('an unreadable stored view is left out, the others work, and Forget it removes only that entry')+' and '+q('stored text that is not a list is one unreadable view, never overwritten by a save, and Forget it clears it')+'; '+UNIT+', '+q('parseView accepts exactly a view and nothing else, whatever was stored')+' and '+q('a list that is not JSON, or not a list, reads as one unreadable entry and none when nothing is stored')
G=('the red wording’s colour and place; that the stage draws one unreadable entry where the test seeds three, and does not draw stored text that is not a list; Forget it when the browser refuses to write (the build says the same sentence; no test); the phone')
def failed_stage(b):
    b=rep(b,'<div class="menu" role="dialog" aria-label="Save current filters"','<div class="menu" role="dialog" aria-label="Views"')
    old=('<div class="msep"></div><div class="banner warn" style="margin:4px 2px 2px;padding:8px 10px;font-size:12px;gap:8px"><svg class="ic sm" aria-hidden="true"><use href="#i-alert"/></svg>'
         '<div style="flex:1;min-width:0">1 saved view couldn’t be read and was left out.</div><div class="end"><span class="ghost sm" role="button">Forget it</span></div></div>')
    new=('<div role="status" style="display:flex;flex-wrap:wrap;align-items:center;gap:6px;padding:6px 8px;color:var(--t3);font-size:12px">1 saved view couldn’t be read and was left out.<span class="ghost sm" role="button">Forget it</span></div>')
    return rep(b,old,new)
t2=frame(t2,'issues-views-failed',dict(chip=2,summ=2,h1=1,h2=0,lay=2,more=2,f1=1,f0=1,named=1),G,T,
  [('“Forget it” removes that stored entry from this browser. The views that can be read still work.','“Forget it” removes that stored entry from this browser. The views that can be read still work. Stored text that is not a list at all counts as one unreadable view: a save never overwrites it, and Forget it clears it (not drawn).')],
  EXTRA,failed_stage)

# ---- checks
IDS=['issues-views-empty','issues-views-menu','issues-views-save','issues-views-save-refused','issues-views-applied','issues-views-row-menu','issues-views-failed']
ids=re.findall(r'<section id="([^"]+)"',t2); assert len(ids)==len(set(ids))
assert len(t2.encode())<4_000_000 and abs(len(t2)-N0)<60_000,(N0,len(t2))
BAD=('assignee riley','assignee:riley','#i-layers','More about','menuitemradio','Not built, and no tests exist','Pass 406','Saved views</div>','<div class="mh2">Views</div>','class="banner warn"','Row menu')
for i in IDS:
    x=sec(t2,i).group(0); hd=x.split('<div class="stage">')[0]
    assert bal(x)==0,i
    assert x.count(PIN)==1 and 'sbb-label">Beta</span>' in hd and 'Planned</span>' not in hd and hd.count('Beta (jsdom-tested; web/src/features/issues/')==1,i
    for b in BAD: assert b not in x,(i,b)
assert t2.count(PIN)==7
if DRY: print('dry run ok'); sys.exit(0)
open(P2,'w',encoding='utf-8',newline='').write(t2); print('Pass 421a applied')
