#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 348: issue-create-template-picker (description lines built, #2366) and review-comments-send-confirm-message (built, #2367). Idempotent; --dry-run; --out-page1/--out-page2."""
import os, re, sys
from html.parser import HTMLParser
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 348 (app origin/main e306c7492).'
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
def fail(m): print('Pass 348: '+m); sys.exit(1)
def find(pages, i):
    for p,t in pages.items():
        for m in re.finditer(r'<section id="%s">((?:(?!</section>).)*)</section>' % i, t, re.S):
            if 'Moved to <a' not in m.group(0): return p, m
    fail('missing section '+i)

def rep(sec, old, new, fid, count=1):
    if sec.count(old) != count: fail('%s: expected %d of %r, found %d' % (fid, count, old[:80], sec.count(old)))
    return sec.replace(old, new)














RC = 'ReviewPanel.test.tsx'
E = {
 'issue-create-template-picker': [
   ('Planned design on top of a built field.', 'Planned in part, on top of a built field.'),
   ('What the web does not draw yet is therefore the description lines and the question;',
    'What the web does not draw yet is therefore the question; the description lines are built (app pull request #2366, IssueCreate.test.tsx, jsdom: ‘shows each template’s one line under its name in the Template menu, and nothing under a template the tracker gave none’, run on GitLab with a template that has a line and one that has none; the test does not run on Linear, whose sample this frame draws);'),
   ('Not observed against a real tracker.', 'Not observed against a real tracker. State 4 (the Replace or Keep my text question) is not built: the web still keeps typed text silently, so the frame stays Planned.')],
 'review-comments-send-confirm-message': [
   ('<span class="sbb-label">Beta</span><span class="sbb-label">Planned</span>', '<span class="sbb-label">Beta</span>'),
   ('Planned until Eng 1’s app change merges: the button reads Send N to engine, N being the drafts the filter shows, and sends only those; today the app reads Send all to engine and sends every draft, the ones a filter hides too.',
    'Built (jsdom, ' + RC + ', app pull request #2367): ‘shows the exact message the engine receives, word for word what is then sent’ (the message sits in a disclosure that starts closed; the test opens it, asserts it starts with “Review comments on fix/login (2)” and that the text sent is that same text), and ‘never sends on open: the confirm shows the one message and Cancel leaves every draft’. '
    'The toolbar button reads Send all to engine, and Send N to engine when a file filter hides some drafts, and sends only the drafts the filter shows (‘sends only the drafts the file filter shows, and says how many’); this frame has no filter, so it reads Send all to engine. The disclosure is drawn open here. The test checks that the message contains the first comment, not the exact line format.'),
   ('Send 2 to engine', 'Send all to engine')],
}
def edit(sec, fid):
    for o, n in E[fid]: sec = rep(sec, o, n, fid)
    return sec
IDS = list(E)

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
    if done == len(IDS): print('Pass 348: already applied'); return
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
