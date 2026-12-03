#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 374: 25 chip-less frames the app does not draw get a Planned chip and a plain label. Idempotent; --dry-run; --out-page1/--out-page2."""
import os, re, sys
from html.parser import HTMLParser
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 374 (app origin/main 346b24852).'
def arg(n): return sys.argv[sys.argv.index(n) + 1] if n in sys.argv else None
DRY = '--dry-run' in sys.argv
P1 = os.path.abspath(arg('--out-page1') or os.path.join(ART, 'engineer-designs.html'))
P2 = os.path.abspath(arg('--out-page2') or os.path.join(ART, 'engineer-designs-2.html'))
P3 = os.path.abspath(arg('--out-crew') or os.path.join(ART, 'crew-designs.html'))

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
def fail(m): print('Pass 374: '+m); sys.exit(1)
def find(pages, i):
    for p,t in pages.items():
        for m in re.finditer(r'<section id="%s">((?:(?!</section>).)*)</section>' % i, t, re.S):
            if 'Moved to <a' not in m.group(0): return p, m
    fail('missing section '+i)

def rep(sec, old, new, fid, count=1):
    if sec.count(old) != count: fail('%s: expected %d of %r, found %d' % (fid, count, old[:80], sec.count(old)))
    return sec.replace(old, new)
NFTB = ['x-browser-console','redact-off-indicator','redact-ledger','runpage-other-device']
WAITS = {
 'pr-detail-checks': 'parity rows F (pull requests) and R12 (checks)',
 'explorer-filter': 'parity rows D (Files view)',
 'preview-more-clear-confirm': 'the browser profile clear route /api/browser-profiles/.../clear already exists',
 'preview-more-clear-done': 'the browser profile clear route /api/browser-profiles/.../clear already exists',
 'preview-more-window': 'the browser panel’s separate-window item',
}
for _k in ('collapsed','expanded','running','failed','stale','empty','narrow'):
    WAITS['summary-crew-' + _k] = 'the Crew summary card in a thread; Engineering 1 confirms the service serves its data'
IDS = NFTB + list(WAITS) + ['tc-phone-sheet']
OLDP = 'Needs owner decision: '
def edit(sec, fid):
    if fid == 'tc-phone-sheet':  # chip-less phone frame: Planned chip and Not for the beta (Lead: phone frames are out)
        h1 = sec.index('</h2>')
        if 'sbb-label' in sec[:h1] or 'class="st ' in sec[:h1]: fail('tc-phone-sheet: title already has a chip')
        sec = sec[:h1] + '<span class="sbb-label">Planned</span>' + sec[h1:]
        a = sec.index('<p>', sec.index('</h2>')) + 3
        return sec[:a] + 'Not for the beta: a phone frame; phone screens are out of the beta. ' + sec[a:]
    if OLDP not in sec: fail('%s: label not found' % fid)
    a = sec.index('<p>', sec.index('</h2>')) + 3
    if not sec[a:].startswith(OLDP): fail('%s: caption does not start with the old label' % fid)
    if fid in NFTB: new = 'Not for the beta: '
    else: new = 'Waits on an app PR (' + WAITS[fid] + '): '
    return sec[:a] + new + sec[a + len(OLDP):]
def main():
    pages = {P: rd(P) for P in (P1, P2)}; orig = dict(pages)
    done = 0
    for fid in IDS:
        p, m = find(pages, fid); sec = m.group(0)
        if PIN in sec: done += 1; continue
        sec = edit(sec, fid)
        a = sec.index('<p>', sec.index('</h2>')) + 3; pe = sec.index('</p>', a)
        sec = sec[:pe].rstrip() + ' ' + PIN + sec[pe:]
        pages[p] = pages[p][:m.start()] + sec + pages[p][m.end():]
    if done == len(IDS): print('Pass 374: already applied'); return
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
