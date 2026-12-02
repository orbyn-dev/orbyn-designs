#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 340: real-run (box) evidence from Eng 4: updater-signed-reasons (#2355), issue-write-assignee-single-none (#2336), terminal attention frames (terminal-attention.spec.ts). Idempotent; --dry-run; --out-page1/--out-page2."""
import os, re, sys
from html.parser import HTMLParser
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 340 (app origin/main 77020fb6b).'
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
def fail(m): print('Pass 340: '+m); sys.exit(1)
def find(pages, i):
    for p,t in pages.items():
        for m in re.finditer(r'<section id="%s">((?:(?!</section>).)*)</section>' % i, t, re.S):
            if 'Moved to <a' not in m.group(0): return p, m
    fail('missing section '+i)

def rep(sec, old, new, fid, count=1):
    if sec.count(old) != count: fail('%s: expected %d of %r, found %d' % (fid, count, old[:80], sec.count(old)))
    return sec.replace(old, new)






BOX = 'Run on the box (Chromium on a Linux host) against a real orbynd and the fake engine binary orbyn-fake-engine in the engine console, not a real Claude Code or Codex; not run on Windows or on hardware. '
SPEC = 'web/e2e/real/terminal-attention.spec.ts'
NYO = 'Not yet observed against the real service or an engine console.'
EDITS = {
 'issue-write-assignee-single-none': [(
   'Nothing was run on a real tracker and nothing in a browser: the tests are jsdom only (IssueEdit.test.tsx:',
   'Also run in a real browser (box run, Chromium against a real orbynd and the Linear stand-in, not a real Linear; app pull request #2336): web/e2e/real/linear-assignee-none.spec.ts ‘an unassigned issue’s picker offers no Unassign row, '
   'and the first pick is written as one user id’; it asserts the heading “Assign one person”, radios with none chosen, no Unassign row, Apply disabled until a person is picked, no “replaces” sentence for a first pick, and one update with one user id. '
   'It writes frame evidence issue-write-assignee-single-none; that file is not in output/frame-evidence yet. Nothing was run on a real tracker. The jsdom tests (IssueEdit.test.tsx:')],
 'updater-signed-reasons': [(
   'The sub-labels over each card (Unsigned, No version in the signature, Another version) are this page’s, not the app’s.',
   'The sub-labels over each card (Unsigned, No version in the signature, Another version) are this page’s, not the app’s. Also driven in a real browser (box run; app pull request #2355): '
   'web/e2e/real/maintenance-signature.spec.ts ‘the Maintenance banner names the shell’s signature reason and keeps any other message out’, on a real orbynd started with --parent-stdin so the test writes the desktop shell’s own JSON lines. '
   'The desktop shell and the signature check itself (version_binding in app_update.rs) are stand-ins: its three sentences are sent as the shell sends them. Not covered: the real signature check, a real download or install, the packaged app, Windows. '
   'The test’s version is 99.0.0, not this frame’s 0.43.0. It writes frame evidence maintenance-signature-unsigned and maintenance-signature-other-version; neither file is in output/frame-evidence yet.')],
 'updater-signed-reasons-narrow': [(
   ' no test measures that wrap, the jsdom test is the same as for the wide frame.',
   ' no test measures that wrap, the jsdom test is the same as for the wide frame, and the real-browser run (maintenance-signature.spec.ts, app pull request #2355) is at desktop width.')],
 'attention-thread': [(NYO, BOX + SPEC + ' ‘a waiting engine console raises the notice toast, and a later window draws the item from the open-items read’: a later window reads the open item once when the thread’s terminal opens and draws “Claude Code in the terminal “Claude console” is waiting for an answer.”; the item is a yes_no wait with the excerpt “Overwrite auth/redirect.ts”. The silence strip under the tab row shows “Waiting for you · Claude Code has been silent for…” with no Answer here.')],
 'attention-toast': [(NYO, BOX + SPEC + ' ‘a waiting engine console raises the notice toast, and a later window draws the item from the open-items read’ and ‘two terminals waiting at once are each attributed to their own thread, row and tab’: with In-app notifications on and the window in another thread, the toast reads “Claude Code needs you in “Claude console”” (with the thread’s title after it in the two-thread test). The password toast is not covered here.')],
 'attention-badge': [('not yet observed against the real service or an engine console.', 'observed in a real browser on the box (' + SPEC + ' ‘two terminals waiting at once are each attributed to their own thread, row and tab’: both waiting threads’ sidebar rows carry the amber “Terminal” mark and the thread with no console carries none; the waiting console’s tab is named “Claude console, waiting for you” and carries one dot). Real orbynd and the fake engine binary, not a real Claude Code or Codex; not run on Windows or on hardware.')],
 'attention-settings': [('not yet observed against the real service.', 'observed in a real browser on the box (' + SPEC + ' ‘both terminal-agent settings rows follow the service, and the switch stops a console that is already open’: the switch is on and the quiet time is 20 by default; the field keeps 10 to 120 and saves the value it kept; with the switch off no item is made, and turning it back on reports the wait that was already there). Real orbynd and the fake engine binary; not run on Windows or on hardware.')],
 'attention-notification': [(NYO, BOX + SPEC + ' ‘a waiting console in another thread raises a system notification that names the terminal and the question’: the title is the thread’s title and the body contains “Claude Code in “Claude console” ·” followed by the thread’s title, and the question, with no “Answer here”. Stand-ins: the page replaces the Notification constructor and reports a hidden window, because a headless page cannot take the background state itself; the permission is granted for real. The password notification is not covered.')],
}
APPEND = {
 'attention-settings-off': ' Real-browser run on the box (' + SPEC + ' ‘both terminal-agent settings rows follow the service, and the switch stops a console that is already open’): with the switch off the quiet-time row is gone (zero matches), the service makes no item past the quiet time, and turning the switch back on reports the wait that was already there. Real orbynd and the fake engine binary; not run on Windows or on hardware.',
 'attention-many': ' Not covered by a real run: several terminals in one thread, which the service cannot hold (a thread has one engine console); terminal-attention.spec.ts (‘two terminals waiting at once are each attributed to their own thread, row and tab’) covers two threads, each with its own item.',
 'attention-password': ' Real-run caveat: the secret kind is decided by the pty’s no-echo flag, which the fake console never sets, so no real run reaches it; terminal-attention.spec.ts ‘a password prompt is a question on this host, and the service writes no secret value anywhere observable’ shows the other half: a password prompt is a question and no typed value or secret-shaped text leaves the pty (excerpt redacted, thread log clean).',
}
def edit(sec, fid):
    for o, n in EDITS.get(fid, []): sec = rep(sec, o, n, fid)
    if fid in APPEND:
        a = sec.index('<p>', sec.index('</h2>')) + 3; pe = sec.index('</p>', a)
        sec = sec[:pe].rstrip() + APPEND[fid] + sec[pe:]
    return sec
IDS = list(EDITS) + list(APPEND)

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
    if done == len(IDS): print('Pass 340: already applied'); return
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
