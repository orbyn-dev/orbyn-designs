#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 330: Eng 3's merged #2319 (DevicesInputFrames.test.tsx). Four device frames (already Beta) cite their tests; device-fold-working drops the stale "no test reads the Working line" sentence.
--out-page1/--out-page2; --dry-run; rerun says "already applied"; a missing exact string exits 1 with nothing written."""
import os, re, sys
from html.parser import HTMLParser
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 330 (app origin/main 8d76b1f69).'
def arg(n): return sys.argv[sys.argv.index(n) + 1] if n in sys.argv else None
DRY = '--dry-run' in sys.argv
P1 = os.path.abspath(arg('--out-page1') or os.path.join(ART, 'engineer-designs.html'))
P2 = os.path.abspath(arg('--out-page2') or os.path.join(ART, 'engineer-designs-2.html'))
T = 'web/src/features/devices/DevicesInputFrames.test.tsx (app pull request #2319, jsdom with the dev mock and a stub DevicesApi; no real adb or foldable)'
ADD = {
 'device-input-android-touch': ' Test: ' + T + ': ‘draws the Android touch frame: a tap and a swipe land on the live screen as fractions with a touch ring’. The “Record · Planned” pill is drawn as the test asserts it.',
 'device-input-android-type': ' Test: ' + T + ': ‘draws the Android type frame: the field under the device, the typed text, Send, and the field cleared once sent’. The “Record · Planned” pill is drawn as the test asserts it.',
 'device-input-android-type-refused': ' Tests: ' + T + ': ‘draws the Android type-refused frame for text the client refuses, and sends nothing’ (the red sentence “Couldn’t type on Pixel 8. Only letters, digits, space and . , _ - @ : / + = can be typed on a device.”) and ‘draws the Android type-refused frame for text the service refuses, keeping the typed text’.',
 'device-fold-working': None,
}
FOLD_OLD = 'no test reads the “Working on …” line itself (DeviceView.tsx).'
FOLD_NEW = 'and, in ' + T + ', ‘draws the fold working state: the status sentence and every control disabled while Fold is pending’ (“Working on Pixel Fold…”; the test holds the Fold response, then the posture reads “Closed · 0°”).'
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
def fail(m): print('Pass 330: '+m); sys.exit(1)
def find(pages, i):
    for p,t in pages.items():
        for m in re.finditer(r'<section id="%s">((?:(?!</section>).)*)</section>' % i, t):
            if 'Moved to <a' not in m.group(0): return p, m
    fail('missing section '+i)
def main():
    pages={P1:rd(P1),P2:rd(P2)}; orig=dict(pages)
    flags=[PIN in find(pages,i)[1].group(0) for i in ADD]
    if all(flags): print('Pass 330: already applied'); return
    if any(flags): fail('partly applied')
    for i,add in ADD.items():
        p,m=find(pages,i); sec=m.group(0)
        a=sec.index('<p>',sec.index('</h2>'))+3; pe=sec.index('</p>',a)
        if add is None:
            if sec.count(FOLD_OLD)!=1: fail(i+': stale sentence')
            sec=sec.replace(FOLD_OLD,FOLD_NEW); pe=sec.index('</p>',a)
        else:
            sec=sec[:pe].rstrip()+add+sec[pe:]; pe=sec.index('</p>',a)
        sec=sec[:pe].rstrip()+' '+PIN+sec[pe:]
        pages[p]=pages[p][:m.start()]+sec+pages[p][m.end():]
    for p in pages:
        if bad(pages[p])!=bad(orig[p]): fail('HTML balance changed')
        if dups(pages[p])-dups(orig[p]): fail('new duplicate ids')
    if len(pages[P1].encode())>=16600000: fail('size guard')
    for p in pages: print(os.path.basename(p),len(orig[p].encode()),'->',len(pages[p].encode()))
    if DRY: print('dry run: nothing written'); return
    for p in pages:
        if pages[p]!=orig[p]:
            with open(p,'w',encoding='utf-8',newline='') as fh: fh.write(pages[p])
main()
