#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 352: plain label on the Planned frames left without one: Not for the beta, or Needs owner decision (Lead rulings). Idempotent; --dry-run; --out-page1/--out-page2."""
import os, re, sys
from html.parser import HTMLParser
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 352 (app origin/main e306c7492).'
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
def fail(m): print('Pass 352: '+m); sys.exit(1)
def find(pages, i):
    for p,t in pages.items():
        for m in re.finditer(r'<section id="%s">((?:(?!</section>).)*)</section>' % i, t, re.S):
            if 'Moved to <a' not in m.group(0): return p, m
    fail('missing section '+i)

def rep(sec, old, new, fid, count=1):
    if sec.count(old) != count: fail('%s: expected %d of %r, found %d' % (fid, count, old[:80], sec.count(old)))
    return sec.replace(old, new)

















NFTB='Not for the beta: '
DEC='Needs owner decision: '
NF=['runpage-verify', 'engine-new-list', 'engine-new-list-planned', 'engine-new-list-narrow', 'engine-new-found', 'engine-new-not-found', 'engine-new-error', 'engine-new-opencode-serve', 'engine-new-opencode-serve-stopped', 'engine-new-kiro', 'engine-new-droid', 'engine-new-droid-error', 'engine-new-omp', 'engine-new-vibe', 'engine-new-glm', 'engine-new-pi', 'engine-new-muse', 'engine-acp-host-group', 'engine-acp-codex-not-installed', 'engine-acp-codex-installed', 'engine-acp-codex-ready', 'engine-acp-codex-failed', 'engine-acp-kiro-states', 'engine-acp-droid-states', 'engine-acp-omp-states', 'engine-acp-vibe-states', 'engine-acp-glm-states', 'engine-acp-kimi-states', 'enginehost-states', 'enginehost-list', 'enginehost-list-narrow', 'enginehost-detail-running', 'enginehost-detail-restarting', 'enginehost-detail-mismatch', 'enginehost-card-states', 'enginehost-thread-crash', 'enginehost-thread-crash-narrow', 'enginehost-thread-crash-approval', 'enginehost-thread-restarted', 'enginehost-thread-unavailable', 'enginehost-error-details', 'enginehost-error-details-narrow', 'enginehost-error-deep', 'enginehost-error-kinds', 'enginehost-picker-states', 'enginehost-picker-missing', 'enginehost-picker-narrow', 'enginehost-gaps-list', 'enginehost-gaps-list-narrow', 'enginehost-gaps-cards', 'enginehost-thread-fallback', 'enginehost-thread-fallback-narrow', 'enginehost-thread-send-disabled', 'enginehost-thread-send-disabled-narrow', 'cursor-thread-run-without-approvals-failed', 'cursor-thread-run-without-approvals-failed-narrow', 'unmanaged-thread-open', 'unmanaged-thread-open-narrow', 'unmanaged-thread-first-action', 'unmanaged-thread-first-action-narrow', 'host-picker-accounts', 'scopes-list', 'scopes-editor', 'scopes-request', 'scopes-revoked', 'x-chat-voice']
DE=['changes-staged', 'mcpaccess-allow', 'mcpaccess-form', 'mcpaccess-form-error', 'mcpaccess-url', 'mcpaccess-queued', 'mcpaccess-sending', 'mcpaccess-resolved', 'mcpaccess-expired', 'mcpaccess-error', 'mcpaccess-narrow', 'tc-timeout', 'tc-denied', 'tc-denied-resolved', 'tc-output-file', 'tc-binary', 'tc-terminal', 'tc-fetch', 'tc-image', 'tc-side-needs-you', 'tc-phone-needs-you', 's-about-notices', 'profile-picker-crew', 'engine-new-signin', 'engine-new-kiro-signed-out', 'engine-new-muse-signed-out', 'engine-acp-codex-signed-out', 'engine-picker-open-states', 'engine-picker-open-narrow', 'engine-picker-project-default', 'engine-picker-welcome-agents', 'engine-picker-thread-header', 'engine-picker-thread-history', 'engine-picker-host-rows', 's-x-about', 'x-chat-code', 'x-chat-context', 'x-chat-model-switch', 'x-chat-edit', 'x-chat-long', 'x-chat-offline', 'x-chat-slash-none', 'x-term-agent', 'update-sources', 'dialog-sent-files', 'codemode-paused-completed', 'codemode-setting-not-offered', 'codemode-tools-listed', 'codemode-worker-tools', 'codemode-worker-tools-narrow', 'codemode-worker-search', 'codemode-worker-refused', 'transcript-attach-dropped-count']
M={i:NFTB for i in NF}
M.update({i:DEC for i in DE})
LABELS=(NFTB,DEC,'Needs owner hardware:','Needs Windows:','Waits on an app PR:')
def edit(sec, fid):
    a = sec.index('<p>', sec.index('</h2>')) + 3
    if sec[a:].startswith(LABELS): fail(fid+': already labelled without pin')
    return sec[:a]+M[fid]+sec[a:]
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
    if done == len(IDS): print('Pass 352: already applied'); return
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
