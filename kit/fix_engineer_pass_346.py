#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 346: closed-date frames against the build (Eng 1): the list frame is redrawn flat and Beta; the two detail frames stay Planned with the built Closed row cited. Idempotent; --dry-run; --out-page1/--out-page2."""
import os, re, sys
from html.parser import HTMLParser
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 346 (app origin/main ac3edfd37).'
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
def fail(m): print('Pass 346: '+m); sys.exit(1)
def find(pages, i):
    for p,t in pages.items():
        for m in re.finditer(r'<section id="%s">((?:(?!</section>).)*)</section>' % i, t, re.S):
            if 'Moved to <a' not in m.group(0): return p, m
    fail('missing section '+i)

def rep(sec, old, new, fid, count=1):
    if sec.count(old) != count: fail('%s: expected %d of %r, found %d' % (fid, count, old[:80], sec.count(old)))
    return sec.replace(old, new)












import sys as _sys
_ns = {'__file__': os.path.join(ROOT, 'kit', 'fix_engineer_pass_305.py'), '__name__': 'p305'}
_argv = _sys.argv; _sys.argv = ['x']
with open(os.path.join(ROOT, 'kit', 'fix_engineer_pass_305.py'), encoding='utf-8') as _f:
    _s = _f.read()
exec(compile(_s[:_s.index('def main():')], 'p305', 'exec'), _ns)
_sys.argv = _argv
LEAD = _ns['LEAD']; APPCHECK = _ns['APPCHECK']; RULING = _ns['RULING']

IP = 'IssuesPage.test.tsx'; ID = 'IssueDetail.test.tsx'
LIST_BETA = ('Beta (jsdom-tested, app origin/main ' + PIN.split()[-1].rstrip('.).') + '; ' + IP + ': ‘adds when a closed issue was closed to the line under its title, from closed_at, and only then’, ‘never says an open issue was closed, even when a tracker sends a closed_at for it’ and ‘shows the closed tab with the closed word and the not planned word’; Sort: Updated is drawn as a Planned control, as the test asserts).')
BUILT_ROW = (' Built and jsdom-tested (' + ID + '): the Facts card draws a Closed row with its date between Opened and Updated, only for a closed issue that has one: ‘shows Opened under the facts, and a Closed row with its date only for a closed issue that has one’, '
             '‘draws no Closed row for a closed issue the tracker gives no date for’ and ‘draws no Closed row for an open issue even when the tracker sends a date’; ‘keeps a closed issue’s page and says how it closed’ finds “Closed as not planned” on the page of a closed GitHub issue.')
EDITS_DETAIL = {
 't3gap-issue-detail-closed': [
   ('Planned. Closed as not planned is its own state', 'Planned in part. Closed as not planned is its own state'),
   ('<div class="kv"><span>Opened</span><b>2 days ago · closed 3 hours ago</b></div><div class="kv"><span>Updated</span>',
    '<div class="kv"><span>Opened</span><b>2 days ago</b></div><div class="kv"><span>Closed</span><b>3 hours ago</b></div><div class="kv"><span>Updated</span>'),
   ('The header line “closed 3 hours ago” and the not-planned glyph on the state button stay Planned.',
    'The header line “closed 3 hours ago” and the not-planned glyph on the state button stay Planned; the date itself is the Closed row in Facts, drawn as the build draws it.' + BUILT_ROW)],
 't3gap-issue-closed-date-not-planned': [
   ('Planned. Closed as not planned shows the same Closed row with its date,', 'Planned in part. Closed as not planned shows the same Closed row with its date,'),
   ('Closed as not planned needs the service to report the reason.', 'Closed as not planned needs the service to report the reason.' + BUILT_ROW)],
}
_DEDUP = re.compile(r'(opened by [^<·]+ · closed [^<·]+?) · closed [^<]+?(?=<)')
def edit(sec, fid):
    if fid in EDITS_DETAIL:
        for o, n in EDITS_DETAIL[fid]: sec = rep(sec, o, n, fid)
        return sec
    out, _n = _ns['flatten'](sec, fid)
    sec = _DEDUP.sub(r'\1', out)
    sec = rep(sec, LEAD, LIST_BETA, fid)
    sec = rep(sec, APPCHECK, ' ' + RULING + ' See issues-list-built.', fid)
    sec = rep(sec, PL, BE, fid)
    return sec
PL = '<span class="sbb-label">Planned</span>'
BE = '<span class="sbb-label">Beta</span>'
IDS = ['t3gap-issue-closed-date'] + list(EDITS_DETAIL)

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
    if done == len(IDS): print('Pass 346: already applied'); return
    if done: fail('partly applied')
    pages[P1] = pages[P1].replace('<a href="#t3gap-issue-closed-date">Issues: closed date in the list (Planned)</a>', '<a href="#t3gap-issue-closed-date">Issues: closed date in the list</a>')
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
