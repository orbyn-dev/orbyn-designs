#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 347: tracker detail frames cite TrackerRows.test.tsx (#2317); issues-gitlab-not-readable is superseded. Idempotent; --dry-run; --out-page1/--out-page2."""
import os, re, sys
from html.parser import HTMLParser
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 347 (app origin/main ac3edfd37).'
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
def fail(m): print('Pass 347: '+m); sys.exit(1)
def find(pages, i):
    for p,t in pages.items():
        for m in re.finditer(r'<section id="%s">((?:(?!</section>).)*)</section>' % i, t, re.S):
            if 'Moved to <a' not in m.group(0): return p, m
    fail('missing section '+i)

def rep(sec, old, new, fid, count=1):
    if sec.count(old) != count: fail('%s: expected %d of %r, found %d' % (fid, count, old[:80], sec.count(old)))
    return sec.replace(old, new)













import re as _re
TR = 'TrackerRows.test.tsx'
def detail_new(name):
    return ('and the web tests now draw it (app pull request #2317, ' + TR + ', jsdom): ‘opens a ' + name + ' issue’s page: its title, the link Open on ' + name + ' to the tracker’s own address, and the open state’ (one parametrized test, a run for each of GitLab, Azure DevOps and Forgejo)'
            + (' and, for GitLab, ‘opens a GitLab issue’s page: the key, tracker and scope’' if name == 'GitLab' else '')
            + '. The comments, the Facts card and the edit controls of this frame are the GitHub detail code and are covered by IssueDetail.test.tsx for GitHub only, so this frame stays Planned in part.')
NAMES = {'issues-gitlab-detail': 'GitLab', 'issues-azure-detail': 'Azure DevOps', 'issues-forgejo-detail': 'Forgejo'}
NR_OLD = 'Planned. Today a saved GitLab (or Azure DevOps, Forgejo, Linear) token connects the tracker but nothing reads it: the service answers'
NR_NEW = ('Superseded: the service now reads GitLab, Azure DevOps, Forgejo and Linear, so this sentence no longer comes back; a tracker the service cannot read draws its own message in the failed entry '
          '(IssuesFailed.test.tsx, jsdom: ‘draws the failed block, not the empty block, when the one selected tracker failed’, with “GitHub did not answer.” as its sample message) and the strip of issues-list-failed-gitlab. '
          'This frame no longer matches the build and carries no label. It showed that, once, a saved GitLab (or Azure DevOps, Forgejo, Linear) token connected the tracker but nothing read it: the service answered')
def edit(sec, fid):
    if fid in NAMES:
        name = NAMES[fid]
        sec = rep(sec, 'Planned. Service built and tested', 'Planned in part. Service built and tested', fid)
        pat = _re.compile(r'but no web test draws a ' + _re.escape(name) + r' row or page \(.*?\), so this frame stays Planned\.', _re.S)
        if len(pat.findall(sec)) != 1: fail(fid + ': web-test sentence')
        return pat.sub(lambda m: 'and ' + detail_new(name)[len('and '):] if False else detail_new(name), sec, count=1).replace('with the same code, ' + detail_new(name), 'with the same code, ' + detail_new(name))
    sec = rep(sec, NR_OLD, NR_NEW, fid)
    return rep(sec, '<span class="sbb-label">Planned</span>', '', fid)
IDS = list(NAMES) + ['issues-gitlab-not-readable']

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
    if done == len(IDS): print('Pass 347: already applied'); return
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
