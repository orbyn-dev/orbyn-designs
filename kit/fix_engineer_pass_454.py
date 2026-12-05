#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 454: a crew worker's question is answered in the worker's own thread (app PR #2826 raises the item; the answer surface is this design).
While a question is pending the worker thread shows the question card in place of the read-only 'Runs on its own' bar; answered or cleared, the bar returns.
The Inbox row keeps only Open thread. Six Planned frames: worker-question-pending, -several, -secret, -answered, -narrow (engineer-designs.html, cloned from
'question' and 'question-rich-narrow') and worker-question-inbox-row (crew-designs.html, cloned from 'needsyou-inbox-question').
Idempotent; --dry-run."""
import os, re, sys
from html.parser import HTMLParser
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P1=os.path.join(ROOT,'artifacts','engineer-designs.html')
P2=os.path.join(ROOT,'artifacts','engineer-designs-2.html')
PC=os.path.join(ROOT,'artifacts','crew-designs.html')
IDS=os.path.join(ROOT,'briefs','engineering-design-match','ids.txt')
PIN='Pass 454 (a crew worker’s question is answered in the worker’s thread; app PR #2826 raises the item).'
DRY='--dry-run' in sys.argv
t=open(P1,encoding='utf-8',newline='').read()
c=open(PC,encoding='utf-8',newline='').read()
ids_txt=open(IDS,encoding='utf-8',newline='').read()
if PIN in t or PIN in c: print('Pass 454: already applied'); sys.exit(0)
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
def sec(txt,i):
    m=re.findall(r'<section id="%s">.*?</section>'%i,txt,re.S); assert len(m)==1,i; return m[0]
def cap(s,text):
    a=s.index('<p>'); b=s.index('</p><div class="stage">'); return s[:a]+'<p>'+text+' '+PIN+s[b:]

WORKER='Tighten the redirect allow-list'
BRIEF='Make the redirect allow-list reject any target outside the app, and add the tests. This task was started by the lead thread “Fix login redirect”.'
SAY='I found two places that read the target: <code>next</code> from the query and <code>returnTo</code> from the new deep links. They can both be set at once.'
QTXT='Which target wins when both <span class="code">next</span> and <span class="code">returnTo</span> are set?'
APP='app PR #2826'
NA_TAIL='pixels, colours, motion; the app’s timing (the card polls the service about every 1.5 seconds and shows the first pending request); the stage’s sidebar, thread text and Changes panel.'
BUILT='Built today: the read-only “Runs on its own” bar (SubagentBar, shown when the thread’s relation is subagent) and the question card above the composer (QuestionCard, “The agent asks”, numbered choices, Other answer, Attach a file, Dismiss, Submit answers; frame “question”).'
BASE_NOT='Not asserted: '+NA_TAIL+' '+BUILT

def opt(n,label,desc,on=False):
    sh='box-shadow:inset 0 0 0 2px var(--t1)' if on else ''
    return ('<div style="display:grid;grid-template-columns:16px auto minmax(0,1fr);align-items:center;column-gap:10px;padding:10px 14px;border-radius:14px;background:var(--main);color:var(--t1);%s">'
            '<span class="mono t3">%d</span><span>%s</span><span class="t3" style="font-size:12px">%s</span></div>')%(sh,n,label,desc)
def card(extra='',body=None,files=True,secret=False,margin='0 28px 20px'):
    lab='The agent asks'+(' <span style="color:var(--t3);font-weight:400">%s</span>'%extra if extra else '')
    if body is None:
        body=('<p style="margin:4px 0 0;color:var(--t2)">'+QTXT+'</p><div style="display:flex;flex-direction:column;gap:6px;margin-top:0">'
              +opt(1,'next','The query parameter login already reads')+opt(2,'returnTo','The one the new deep links set')+'</div>'
              '<div class="field" style="border:0;background:var(--main);min-height:36px;margin-top:-2px">Other answer</div>')
    att=('<div style="display:flex;flex-wrap:wrap;align-items:center;gap:6px;margin-top:6px"><span style="display:inline-flex;align-items:center;gap:4px;color:var(--t3);font-size:12px"><svg class="ic sm"><use href="#i-clip"/></svg>Attach a file</span></div>' if files else '')
    return ('<div class="ask" role="group" aria-label="Question from the agent" style="flex-direction:column;align-items:stretch;gap:12px;margin:%s;max-width:660px;font-size:13px">'
            '<span class="lab" style="gap:8px"><span class="dot amber" style="width:6px;height:6px"></span>%s</span>'
            '<div class="pc-q" style="border:0;padding:0;background:none;border-radius:0;gap:8px">%s</div>%s'
            '<div style="display:flex;justify-content:flex-end;gap:8px"><span class="ghost sm" style="background:transparent">Dismiss</span><span class="btn sm">Submit answers</span></div></div>')%(margin,lab,body,att)
BAR=('<div class="ecomp" role="status" style="flex-direction:row;align-items:center;gap:12px;padding:12px 12px 12px 14px;font-size:12.5px;color:var(--t2)">'
     '<b style="font-weight:600;color:var(--t1)">Sonnet 5.5</b><span>Medium</span><span>Working</span><span style="flex:1"></span><span>Runs on its own</span>'
     '<span class="ghost sm"><svg class="ic sm" aria-hidden="true"><use href="#i-left"/></svg>Open parent</span></div>')

def worker(s,ask,bar=False,waiting=True,narrow=False):
    """Turn a clone of a question frame into the worker's thread."""
    a=s.index('<div class="ask"'); b=s.index('<div class="ecomp">'); e=s.index('</div></div>',s.index('<span class="send"',b))+len('</div></div>')
    s=s[:a]+ask+(BAR if bar else '')+s[e:]
    return s
def side(s,waiting):
    old='<div class="nav sub on"><span class="nm">Fix login redirect</span><span class="n"><span class="dot amber"></span></span></div>'
    dot='<span class="dot amber"></span>' if waiting else '<i class="spin" aria-label="Working"></i>'
    new=('<div class="nav sub"><span class="nm">Fix login redirect</span><span class="n"><i class="spin" aria-label="Working"></i></span></div>'
         '<div class="nav sub on"><span class="nm">%s</span><span class="n">%s</span></div>')%(WORKER,dot)
    s=rep(s,old,new)
    if not waiting: s=rep(s,'<span class="n amber">2</span>','<span class="n amber">1</span>')
    return s
def head(s,waiting):
    s=rep(s,'<h3>Fix login redirect</h3>','<h3>%s</h3>'%WORKER)
    if not waiting:
        s=rep(s,'<span class="status" style="color:var(--amber-text)"><span class="dot amber"></span>Waiting for you</span>','<span class="status"><i class="spin" aria-label="Working"></i>Working</span>')
    return s
def wide(new_id,title,caption,ask,waiting=True,bar=False,say=SAY):
    s=sec(t,'question').replace('<section id="question">','<section id="%s">'%new_id,1)
    s=rep(s,'<h2>The agent asks a question<span class="sbb-label">Beta</span></h2>','<h2>%s<span class="sbb-label">Planned</span></h2>'%title)
    s=cap(s,caption)
    s=side(s,waiting); s=head(s,waiting)
    s=rep(s,'<div class="you">Find out why login sends people back to /home instead of the page they were on.</div><div class="say">The redirect ignores the <code>next</code> parameter, so everyone lands on /home. I changed it to use <code>next</code> when it points inside the app, and <code>/</code> otherwise.</div>','<div class="you">%s</div><div class="say">%s</div>'%(BRIEF,say))
    s=worker(s,ask,bar)
    assert 'class="ecomp">' not in s
    assert bal(s)==0,new_id
    return s

F={}
F['worker-question-pending']=wide('worker-question-pending','Worker thread: a question is waiting',
 'Planned: a crew worker’s question is answered in the worker’s own thread, not in the Inbox; not built ('+APP+' raises the item; the answer surface is this design). While the worker waits on the person, its thread shows the existing question card in place of the read-only “Runs on its own” bar, with the same numbered choices, Other answer, Attach a file, Dismiss and Submit answers as any thread; the header says Waiting for you and the sidebar row is amber. The thread is the one the Inbox row’s Open thread opens (item.thread_id is the worker’s thread). The composer is not drawn: a worker thread has none, so nothing else sits under the card. '+BASE_NOT,
 card())
F['worker-question-several']=wide('worker-question-several','Worker thread: several questions are waiting',
 'Planned: several questions pending for one worker; not built ('+APP+' raises the item; the answer surface is this design). The card shows the first and says how many more wait, “first (and 2 more)”; answering or dismissing it brings the next one in. Not asserted: the “first (and N more)” words, which are Designer-worded: the built QuestionCard shows the first pending request and no count, and no string like it is in the app source, so the wording and the count need the app change; '+NA_TAIL+' '+BUILT,
 card(extra='first (and 2 more)'))
F['worker-question-secret']=wide('worker-question-secret','Worker thread: a question that is hidden',
 'Planned: a worker’s question whose text looked like a key or a token; not built ('+APP+' raises the item; the answer surface is this design). The service’s secret scan refused to show the question (question_hidden, as the Inbox row does, which then falls back to its fixed words), so the card shows one line saying so, never a part of the text, and the answer box is a password field (“Answer, not stored”, the built secret-question input) with no choices and no Attach a file. Dismiss and Submit answers are as in any question. Not asserted: the line “Hidden: it looked like a key or a token.”, which is Designer-worded (the app has the field and the Inbox fallback “The worker is waiting for your answer.”, and no thread-side line for a hidden question); the dots in the password field; '+NA_TAIL+' '+BUILT,
 card(body='<p style="margin:4px 0 0;color:var(--t2)">Hidden: it looked like a key or a token.</p><div class="field" style="border:0;background:var(--main);min-height:36px;margin-top:-2px"><svg class="ic sm" aria-hidden="true" style="margin-right:8px"><use href="#i-lock"/></svg>Answer, not stored</div>',files=False))
F['worker-question-answered']=wide('worker-question-answered','Worker thread: answered, the bar is back',
 'Planned: once the question is answered, dismissed or cleared by the service, the card goes and the read-only “Runs on its own” bar returns where it stood: the worker’s model, its effort, its run state, “Runs on its own” and Open parent (the lead thread). Not built ('+APP+' raises the item; the answer surface is this design). The header status goes back to Working and the sidebar row stops being amber. The bar is built (SubagentBar, same words); the swap back is the new part. Not asserted: pixels, colours, motion; the model and effort words, which are samples; the stage’s sidebar, thread text and Changes panel.',
 '',waiting=False,bar=True,say='Using <code>returnTo</code> when both are set, and falling back to <code>next</code>. Now updating the allow-list tests.')
# narrow
s=sec(t,'question-rich-narrow').replace('<section id="question-rich-narrow">','<section id="worker-question-narrow">',1)
s=rep(s,'<h2>Question: rich content, narrow window</h2>','<h2>Worker thread: a question is waiting, narrow window<span class="sbb-label">Planned</span></h2>')
s=cap(s,'Planned: the pending question in a 640 px window (the small layout), as in question-rich-narrow; not built ('+APP+' raises the item; the answer surface is this design). The left bar is a drawer, folded here; the card is the same as in worker-question-pending and uses the full width, and longer text wraps inside it. The read-only “Runs on its own” bar is not drawn while the question is pending. '+BASE_NOT)
s=rep(s,'<h3>Fix login redirect</h3>','<h3>Redirect allow-list</h3>')
s=rep(s,'<div class="you">Find out why login sends people back to /home instead of the page they were on.</div>','<div class="you">%s</div>'%BRIEF)
a=s.index('<div class="ask"'); b=s.index('<div class="ecomp">'); e=s.index('</div></div>',s.index('<span class="send"',b))+len('</div></div>')
s=s[:a]+card()+s[e:]
assert 'class="ecomp">' not in s and bal(s)==0
F['worker-question-narrow']=s

new=''.join(F.values())
anchor=sec(t,'question-rich-narrow')
t=t.replace(anchor,anchor+new)
L='<a href="#question-rich-narrow">Question: rich content, narrow window</a>'
navs={'worker-question-pending':'Worker thread: a question is waiting','worker-question-several':'Worker thread: several questions are waiting','worker-question-secret':'Worker thread: a question that is hidden','worker-question-answered':'Worker thread: answered, the bar is back','worker-question-narrow':'Worker thread: a question is waiting, narrow window'}
t=rep(t,L,L+''.join('<a href="#%s">%s</a>'%(k,v) for k,v in navs.items()))

# Inbox row (crew-designs.html)
r=sec(c,'needsyou-inbox-question').replace('<section id="needsyou-inbox-question">','<section id="worker-question-inbox-row">',1)
r=rep(r,'<h2>Needs you inbox: questions as the app draws them (Beta)</h2>','<h2>Needs you inbox: a worker’s question leads to its thread<span class="sbb-label">Planned</span></h2>')
r=cap(r,'Planned: the existing “Asked you a question” row for a worker’s question, now answered in the worker’s thread; not built ('+APP+' raises the item; the answer surface is worker-question-pending). The row is the one the app draws today (kind task_needs_person; “Task” and the task id, the question line as plain text, or “The worker is waiting for your answer.” when the service hides it), with its one action, Open thread, which opens the worker’s thread (item.thread_id) where the question card waits. There is still no Answer here, no Yes or No and no inline reply on the Inbox row, as in the attention-inbox frames: answering stays in the thread. No Dismiss: the service clears the row when the question is answered. A task with no thread has no button. The count under Needs you and Questions is one, and the Crew number in the sidebar agrees. Not asserted: pixels, colours, motion; the second row of needsyou-inbox-question, which is left out here. Sample data: ids, question and times are examples.')
r=rep(r,'<span class="fil">Needs you 2</span><span class="fil on">Questions 2</span>','<span class="fil">Needs you 1</span><span class="fil on">Questions 1</span>')
m=re.search(r'<div class="nyi"><span class="rk">2</span>.*?The worker is waiting for your answer\.</div></div></div>',r,re.S); assert m
r=r.replace(m.group(0),'')
assert bal(r)==0
c=c.replace(sec(c,'needsyou-inbox-question'),sec(c,'needsyou-inbox-question')+r)
L='<a href="#needsyou-inbox-question">Needs you inbox: questions as the app draws them (Beta)</a>'
c=rep(c,L,L+'<a href="#worker-question-inbox-row">Needs you inbox: a worker’s question leads to its thread</a>')
NEW=list(F)+['worker-question-inbox-row']
for txt,name in ((t,'page 1'),(c,'crew')):
    i=re.findall(r'<section id="([^"]+)"',txt); assert len(i)==len(set(i)),'duplicate ids '+name
assert all(('<section id="%s">'%n) in (t+c) for n in NEW)
assert len(t.encode('utf-8'))<16.6e6,'page 1 size guard'
assert len(c.encode('utf-8'))<7.0e6,'crew size guard'
assert os.path.getsize(P2)<5e6,'page 2 size guard'
assert (t+c).count(PIN)==6
ids_new=ids_txt+('' if ids_txt.endswith('\n') else '\n')+''.join(n+'\n' for n in NEW if n not in ids_txt.split())
if DRY: print('dry run ok',len(t.encode('utf-8')),len(c.encode('utf-8'))); sys.exit(0)
open(P1,'w',encoding='utf-8',newline='').write(t); open(PC,'w',encoding='utf-8',newline='').write(c); open(IDS,'w',encoding='utf-8',newline='').write(ids_new); print('Pass 454 applied')
