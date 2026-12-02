#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 353: relabel by the Lead rulings (mcpaccess and no-code frames Not for the beta, signed-in provider, hardware, parity rows). Idempotent; --dry-run; --out-page1/--out-page2."""
import os, re, sys
from html.parser import HTMLParser
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 353 (app origin/main e306c7492).'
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
def fail(m): print('Pass 353: '+m); sys.exit(1)
def find(pages, i):
    for p,t in pages.items():
        for m in re.finditer(r'<section id="%s">((?:(?!</section>).)*)</section>' % i, t, re.S):
            if 'Moved to <a' not in m.group(0): return p, m
    fail('missing section '+i)

def rep(sec, old, new, fid, count=1):
    if sec.count(old) != count: fail('%s: expected %d of %r, found %d' % (fid, count, old[:80], sec.count(old)))
    return sec.replace(old, new)

















NFTB='Not for the beta: '
SIP='Needs a signed-in provider: '
HW='Needs owner hardware: '
FROW='Waits on an app PR: parity F67 and F68. '
M={}
for i in ['mcpaccess-allow', 'mcpaccess-form', 'mcpaccess-form-error', 'mcpaccess-url', 'mcpaccess-queued', 'mcpaccess-sending', 'mcpaccess-resolved', 'mcpaccess-expired', 'mcpaccess-error', 'mcpaccess-narrow', 'tc-timeout', 'tc-output-file', 'tc-binary', 'tc-terminal', 'tc-image', 'x-chat-model-switch', 'x-chat-offline', 'x-term-agent', 'dialog-sent-files', 'changes-staged', 's-about-notices', 'host-codex-differences', 'host-codex-differences-narrow', 'host-claude-history-outcomes', 'host-claude-history-outcomes-narrow', 'update-tracks-switch', 'update-tracks-nightly', 'update-tracks-back']: M[i]=NFTB
for i in ['engine-picker-open-states', 'engine-picker-open-narrow', 'engine-picker-project-default', 'engine-picker-welcome-agents', 'engine-picker-thread-header', 'engine-picker-thread-history', 'engine-picker-host-rows', 'engine-new-signin', 'engine-new-kiro-signed-out', 'engine-new-muse-signed-out', 'engine-acp-codex-signed-out']: M[i]=SIP
for i in ['device-setup-hub', 'device-input-touch', 'device-input-text', 'device-agent-tools', 'device-agent-permission', 'device-agent-permission-lead', 'device-agent-permission-granted', 'device-agent-permission-revoked']: M[i]=HW
for i in ['issues-gitlab-detail', 'issues-azure-detail', 'issues-forgejo-detail']: M[i]=FROW
LABELS=('Not for the beta: ','Needs owner decision: ','Needs owner hardware: ','Needs Windows: ','Waits on an app PR: ','Needs a signed-in provider: ')
def edit(sec, fid):
    a = sec.index('<p>', sec.index('</h2>')) + 3
    old = next((l for l in LABELS if sec[a:].startswith(l)), None)
    if old is None: fail(fid+': no label to replace')
    return sec[:a]+M[fid]+sec[a+len(old):]
IDS = list(M)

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
    if done == len(IDS): print('Pass 353: already applied'); return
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
