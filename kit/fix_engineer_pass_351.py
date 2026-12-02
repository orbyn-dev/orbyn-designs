#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 351: add-project-new-options and -publish are Not for the beta (Lead ruling). Label stays Planned. Idempotent; --dry-run; --out-page1/--out-page2."""
import os, re, sys
from html.parser import HTMLParser
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 351 (app origin/main e306c7492).'
def arg(n): return sys.argv[sys.argv.index(n) + 1] if n in sys.argv else None
DRY = '--dry-run' in sys.argv
P1 = os.path.abspath(arg('--out-page1') or os.path.join(ART, 'engineer-designs.html'))
P2 = os.path.abspath(arg('--out-page2') or os.path.join(ART, 'engineer-designs-2.html'))

def rd(p):
    with open(p, encoding='utf-8', newline='') as f: return f.read()
class Bal(HTMLParser):
    V = {'area','base','br','col','embed','hr','img','input','link','meta','param','source','track','wbr'}
    def __init__(s): super().__init__(convert_charrefs=False); s.st=[]; s.bad=[]
    def handle_starttag(s,t,a):
        if t not in s.V: s.st.append(t)
    def handle_endtag(s,t):
        if t in s.V: return
        if s.st and s.st[-1]==t: s.st.pop()
        else: s.bad.append(t)
def bad(x): b=Bal(); b.feed(x); return len(b.bad)+len(b.st)
def dups(x):
    ids=re.findall(r'\sid="([^"]+)"',x); return {i for i in ids if ids.count(i)>1}
def fail(m): print('Pass 351: '+m); sys.exit(1)
def find(pages, i):
    for p,t in pages.items():
        for m in re.finditer(r'<section id="%s">((?:(?!</section>).)*)</section>' % i, t, re.S):
            if 'Moved to <a' not in m.group(0): return p, m
    fail('missing section '+i)

def rep(sec, old, new, fid, count=1):
    if sec.count(old) != count: fail('%s: expected %d of %r, found %d' % (fid, count, old[:80], sec.count(old)))
    return sec.replace(old, new)

















NFTB='Not for the beta: '
HW='Needs owner hardware: '
WIN='Needs Windows: needs a Windows run, and none exists yet. '
APP='Waits on an app PR: '
M={}
for i in ['windows-integrated-toolbar','windows-integrated-toolbar-compact','windows-integrated-toolbar-menu','windows-integrated-toolbar-menu-edit','windows-integrated-toolbar-menu-view','windows-integrated-toolbar-menu-window','windows-controls-states','windows-drag-regions','windows-high-contrast-dpi','device-setup-platform-windows']: M[i]=WIN
for i in ['review-comments-narrow','host-codex-differences','host-codex-differences-narrow','host-claude-history-outcomes','host-claude-history-outcomes-narrow','s-x-maint-updates','update-tracks-switch','update-tracks-nightly','update-tracks-back','t3gap-issue-detail-closed','t3gap-issue-closed-date-not-planned','issue-create-template-picker','issues-gitlab-detail','issues-azure-detail','issues-forgejo-detail','device-setup-hub','device-input-touch','device-input-text','device-agent-tools','device-agent-permission','device-agent-permission-lead','device-agent-permission-granted','device-agent-permission-revoked','device-agent-off']: M[i]=APP
M['s-x-about-update-downloaded']=HW
for i in ['host-cursor-built-hidden','host-cursor-built-hidden-narrow','host-cursor-continue-failed','host-cursor-continue-failed-narrow','host-cursor-override-running','host-cursor-override-running-narrow','t-memory-detail','t-memory-states','t-gate','t-gate-log','t-diagrams-new','t-audit-start','t-audit','t-audit-finding','t-inspect','t-inspect-empty','snapshot-setup-accessibility','block-empty']: M[i]=NFTB
M['cursor-NONE']=None; del M['cursor-NONE']
for i in ['cursor-thread-mode-picker','cursor-thread-mode-refused','cursor-thread-first-run','cursor-thread-first-run-engine','cursor-thread-mode-picker-narrow','cursor-thread-mode-refused-narrow','cursor-thread-first-run-narrow','cursor-thread-first-run-engine-narrow','cursor-thread-acknowledged','cursor-thread-acknowledged-details','cursor-thread-mode-refused-auto-edits','cursor-thread-mode-refused-auto-edits-narrow','cursor-thread-refused-engine','cursor-thread-refused-engine-narrow','cursor-thread-details-other-engine']: M[i]=NFTB
NB=['acp-status-crew-reviewer-picker','acp-status-crew-reviewer-picker-narrow','host-cursor-crew-start-refused','host-cursor-crew-start-refused-narrow']
LABELS=(NFTB,HW,'Needs Windows:',APP)
def edit(sec, fid):
    a = sec.index('<p>', sec.index('</h2>')) + 3
    if fid in NB:
        old='Not built: '
        if sec[a:a+len(old)]!=old: fail(fid+': caption does not start with Not built')
        return sec[:a]+APP+sec[a+len(old):]
    if sec[a:].startswith(LABELS): fail(fid+': already labelled without pin')
    return sec[:a]+M[fid]+sec[a:]
IDS = list(M)+NB

def main():
    pages = {P1: rd(P1), P2: rd(P2)}; orig = dict(pages)
    done = 0
    for fid in IDS:
        p, m = find(pages, fid); sec = m.group(0)
        if PIN in sec: done += 1; continue
        sec = edit(sec, fid)
        a = sec.index('<p>', sec.index('</h2>')) + 3; pe = sec.index('</p>', a)
        sec = sec[:pe].rstrip() + ' ' + PIN + sec[pe:]
        pages[p] = pages[p][:m.start()] + sec + pages[p][m.end():]
    if done == len(IDS): print('Pass 351: already applied'); return
    if done: fail('partly applied')
    for q in pages:
        if bad(pages[q]) != bad(orig[q]): fail('HTML balance changed')
        if dups(pages[q]) - dups(orig[q]): fail('new duplicate ids')
    if len(pages[P1].encode()) >= 16600000: fail('size guard')
    for q in pages: print(os.path.basename(q), len(orig[q].encode()), '->', len(pages[q].encode()))
    if DRY: print('dry run: nothing written'); return
    for q in pages:
        if pages[q] != orig[q]:
            with open(q, 'w', encoding='utf-8', newline='') as fh: fh.write(pages[q])
main()
