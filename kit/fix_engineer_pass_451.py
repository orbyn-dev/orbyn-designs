#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 451 (app origin/main 629893adc): hunk-revert-staged and hunk-revert-partial (app #2645, merge 80ec0b37c) flip from Planned to Beta on page 1.
Each caption cites the tests, character for character. The hunk header now draws what the app draws for a held hunk: Revert hunk and the Edit a line
pencil off with their reason, Copy hunk on, and no per-line pencil. The runpage-stale frame's Pull request section takes the app's format:
a "Commit and pull request" section with Commit, then Pull request "#142 · branch · commit", then Address and Published head. Idempotent; --dry-run."""
import os, re, sys
from html.parser import HTMLParser
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P1=os.path.join(ROOT,'artifacts','engineer-designs.html')
P2=os.path.join(ROOT,'artifacts','engineer-designs-2.html')
PIN='Pass 451 (hunk-revert-staged and hunk-revert-partial Beta; runpage-stale pull request line in the app’s format).'
DRY='--dry-run' in sys.argv
t=open(P1,encoding='utf-8',newline='').read()
if PIN in t: print('Pass 451: already applied'); sys.exit(0)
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
APP='app origin/main 629893adc'
F='web/src/features/panels/diff/DiffPanel.hunks.test.tsx'
T={
 'staged':'hunk-revert-staged: a staged hunk turns Revert hunk and Edit a line off with the reason, and Copy hunk stays on',
 'partial':'hunk-revert-partial: a partly staged hunk is off as well, with its own tip',
 'none':'hunk-revert-staged: a hunk with nothing staged keeps both on',
 'unknown':'hunk-revert-staged: a diff without hunk_staging, or one that stops short of the hunk, keeps both on',
 'two':'hunk-revert-staged: two hunks of one file each take their own state',
 'never':'hunk-revert-staged: the revert is never sent from a staged hunk',
 'dialog':'hunk-revert-staged: a revert dialog opened before the hunk was staged closes when the staging update arrives and sends nothing',
 'editor':'hunk-revert-staged: a line editor opened before the hunk was staged closes when the staging update arrives and saves nothing',
}
def q(xs): return ', '.join('‘%s’'%x for x in xs[:-1])+' and ‘%s’'%xs[-1]
BETA='<span class="st beta" style="vertical-align:middle;margin-left:8px"><i class="sd"></i>Beta</span>'
PLANNED='<span class="st planned" style="vertical-align:middle;margin-left:8px"><i class="sd"></i>Planned</span>'
def newcap(s,text):
    a=s.index('</h2><p>')+8; b=s.index('</p>',a); return s[:a]+text+' '+PIN+s[b:]
def header(tip,suffix):
    dis='aria-disabled="true" style="opacity:.45"'
    return ('<span class="pd-ha"><span class="pd-hb" '+dis+' aria-label="Revert hunk ('+suffix+')" title="'+tip+'"><svg class="ic xs" aria-hidden="true"><use href="#i-left"/></svg>Revert hunk</span>'
      '<span class="pd-hb ic1" '+dis+' aria-label="Edit a line ('+suffix+')" title="'+tip+'"><svg class="ic xs" aria-hidden="true"><use href="#i-edit"/></svg></span>'
      '<span class="pd-hb ic1" aria-label="Copy hunk" title="Copy hunk"><svg class="ic xs" aria-hidden="true"><use href="#i-copy"/></svg></span></span>')
OLDH='<span class="pd-ha"><span class="pd-hb" aria-disabled="true" style="opacity:.45"><svg class="ic xs" aria-hidden="true"><use href="#i-left"/></svg>Revert hunk</span></span>'
def pen(tip,suffix): return '<span class="pd-hb ic1 pd-pen" role="button" aria-disabled="true" aria-label="Edit this line ('+suffix+')" title="'+tip+'" style="opacity:.5"><svg class="ic xs" aria-hidden="true"><use href="#i-edit"/></svg></span>'
def held(i,tip,suffix,text):
    global t
    s=o=sec(i)
    s=rep(s,PLANNED,BETA); s=rep(s,OLDH,header(tip,suffix)); s=rep(s,pen(tip,suffix),'')
    s=newcap(s,text); assert bal(s)==0; t=t.replace(o,s)
COMMON=('The reason is the hunk’s own tip, also its accessible description, and the buttons’ names carry it: “Revert hunk (%s)” and “Edit a line (%s)”. Revert hunk and Edit a line are disabled; Copy hunk stays on. '
 'No line of a held hunk has its own “Edit this line” pencil and a double-click on its text opens no editor; nothing is sent. '
 'The service sends a state for each hunk (“none”, “partial”, “staged”); absent, empty or short of the hunk means unknown (other scopes, untracked files, jj) and the hunk keeps both actions on, as does a hunk with nothing staged. Each hunk of a file takes its own state. '
 'A revert dialog or a line editor opened before the hunk was staged closes when the staging update arrives and sends or saves nothing. Orbyn’s Changes tab has no unstage button, so the tip points to the Git tool. Nothing here is red: a held hunk is not an error. ')
NOTA='Not asserted: pixels, colours, opacity, where the tip floats, the Hunk actions menu (a narrow panel shows Revert hunk, Edit a line and Copy hunk in it, with the same disabled state and tip), the second hunk drawn below, the thread, sidebar and composer around the panel. '
held('hunk-revert-staged','Staged: unstage it in your Git tool first','staged: unstage it first',
 'Beta (jsdom-tested; app pull request #2645, merge 80ec0b37c; '+F+', '+q([T[k] for k in ('staged','none','unknown','two','never','dialog','editor')])+'). '+NOTA+
 'A hunk that is staged shows the tip “Staged: unstage it in your Git tool first”. '+COMMON%('staged: unstage it first','staged: unstage it first')+APP+'.')
held('hunk-revert-partial','Partly staged: unstage it in your Git tool first','partly staged: unstage it first',
 'Beta (jsdom-tested; app pull request #2645, merge 80ec0b37c; '+F+', '+q([T[k] for k in ('partial','two')])+'). '+NOTA+
 'When some of a hunk’s changed lines are staged and some are not, the tip reads “Partly staged: unstage it in your Git tool first”. Reverting only the unstaged part would leave a half-reverted hunk that Git then shows as a new change, so the answer is to unstage first. '+COMMON%('partly staged: unstage it first','partly staged: unstage it first')+APP+'.')
# ---- JOB 2: runpage-stale pull request section in the app's format
s=o=sec('runpage-stale')
OLDPR=('<div class="pf-sec"><div class="pf-sh"><b>Pull request</b><span class="pf-n">#142 · crew/task-redirect</span></div><div class="pf-kv"><span>Address</span><b><code>https://forge.example/acme/app/pull/142</code></b><span>Published head</span><b><code>a41c9e2'+'0'*33+'</code></b></div></div>')
NEWPR=('<div class="pf-sec"><div class="pf-sh"><b>Commit and pull request</b></div><div class="pf-kv"><span>Commit</span><b><code>a41c9e2</code></b><span>Pull request</span><b>#142 · <code>crew/task-redirect</code> · <code>a41c9e2</code></b><span>Address</span><b><code>https://forge.example/acme/app/pull/142</code></b><span>Published head</span><b><code>a41c9e2'+'0'*33+'</code></b></div></div>')
s=rep(s,OLDPR,NEWPR)
s=rep(s,'the Pull request section’s layout and its #142 · crew/task-redirect line','the Commit and pull request section’s layout, with its Commit line and the number, branch and commit of the pull request as the app prints them (#142 · crew/task-redirect · a41c9e2)')
assert bal(s)==0; t=t.replace(o,s)
ids=re.findall(r'<section id="([^"]+)"',t); assert len(ids)==len(set(ids)),'duplicate ids'
assert len(t.encode('utf-8'))<16.6e6,'page 1 size guard'
assert os.path.getsize(P2)<5e6,'page 2 size guard'
assert t.count(PIN)==2,t.count(PIN)
if DRY: print('dry run ok',len(t.encode('utf-8'))); sys.exit(0)
open(P1,'w',encoding='utf-8',newline='').write(t); print('Pass 451 applied')
