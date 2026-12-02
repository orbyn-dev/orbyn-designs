#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 343: device-tool-versions(+unavailable) cite the real-service spec (app #2330). Idempotent; --dry-run; --out-page1/--out-page2."""
import os, re, sys
from html.parser import HTMLParser
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 343 (app origin/main 1f7a0d0e6).'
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
def fail(m): print('Pass 343: '+m); sys.exit(1)
def find(pages, i):
    for p,t in pages.items():
        for m in re.finditer(r'<section id="%s">((?:(?!</section>).)*)</section>' % i, t, re.S):
            if 'Moved to <a' not in m.group(0): return p, m
    fail('missing section '+i)

def rep(sec, old, new, fid, count=1):
    if sec.count(old) != count: fail('%s: expected %d of %r, found %d' % (fid, count, old[:80], sec.count(old)))
    return sec.replace(old, new)









V_OLD = 'Beta (jsdom-tested with a stubbed fetch, not yet run against a real service; app pull request #2316,'
V_NEW = ('Beta (jsdom-tested with a stubbed fetch, and run in a real browser on the box against a real orbynd with stand-in adb, emulator and node scripts, not a real adb, emulator, SDK or xcrun, and not on Windows: '
         'web/e2e/real/device-tool-versions.spec.ts, app pull request #2330, ‘Ready rows show the version each stand-in prints and the Failed row shows the service’s note’, ‘a tool that is not on the computer says it was not found’ (skipped on a host that has its own xcrun), '
         '‘the Checked line shows a time, and the page claims no update, latest version or install steps’ and ‘Check again sends exactly one more tools read and redraws the same rows’; app pull request #2316,')
V_SAMPLE_OLD = 'The tool names and versions are samples.'
V_SAMPLE_NEW = ('The tool names and versions are samples. The real run reads adb Ready “Version 35.0.2-12147458”, emulator Ready “Version 35.1.20.0”, agent-device Failed “agent-device needs Node.js.” (the service’s sentence, never the stand-in’s error text; only agent-device can be Failed) '
                'and xcrun Missing “Not found on this computer”; “Checked” is drawn as hours and minutes (only its shape is asserted, not the time zone); Check again sends exactly one more GET /api/devices/tools; no Update available, latest, tested with, steps, Install or link is drawn; '
                'the page is a region named Devices. Not covered by the real run: a real adb, emulator, xcrun or Node.js, a tool that resolves but prints no readable version, and the offline wording.')
U_OLD = 'Where the service has no version check, which is every service today, the page shows'
U_NEW = 'Where the service has no version check (an older service that answers 404 for GET /api/devices/tools), the page shows'
U_SVC_OLD = 'The service has no tool version check, so no row can come from real data (device-tool-versions draws the rows against the mock). Nothing was run in a browser.'
U_SVC_NEW = ('The service has the tool version check since app pull request #2316, so a current service draws the rows of device-tool-versions; this frame is the older service. The 404 case is covered by the jsdom test only: '
             'the real-service spec (device-tool-versions.spec.ts, #2330) does not cover it. Nothing was run in a browser for this frame.')
def edit(sec, fid):
    if fid == 'device-tool-versions':
        sec = rep(sec, V_OLD, V_NEW, fid); sec = rep(sec, V_SAMPLE_OLD, V_SAMPLE_NEW, fid)
    else:
        sec = rep(sec, U_OLD, U_NEW, fid); sec = rep(sec, U_SVC_OLD, U_SVC_NEW, fid)
    return sec
IDS = ['device-tool-versions', 'device-tool-versions-unavailable']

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
    if done == len(IDS): print('Pass 343: already applied'); return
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
