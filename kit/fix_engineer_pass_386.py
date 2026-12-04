#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 386: flip x-activity-failed to Beta (app #2515, merge 1604e5b98) (app origin/main 1604e5b98). Idempotent; --dry-run; --out-page1/--out-page2."""
import json, os, re, sys
from html.parser import HTMLParser
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 386 (app origin/main 1604e5b98).'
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
def fail(m): print('Pass 386: '+m); sys.exit(1)
def find(pages, i):
    for p,t in pages.items():
        for m in re.finditer(r'<section id="%s">((?:(?!</section>).)*)</section>' % i, t, re.S):
            if 'Moved to <a' not in m.group(0): return p, m
    fail('missing section '+i)

def rep(sec, old, new, fid, count=1):
    if sec.count(old) != count: fail('%s: expected %d of %r, found %d' % (fid, count, old[:80], sec.count(old)))
    return sec.replace(old, new)
import html as _h
DATA = json.loads(r'''{"x-activity-failed": {"tests": [["web/src/features/panels/activity/FailedCall.test.tsx", "x-activity-failed: a failed call is red with its time and exit code, and its log is open beneath it"], ["web/src/features/panels/activity/FailedCall.test.tsx", "x-activity-failed: a call that succeeded shows no log or actions"], ["web/src/features/panels/activity/FailedCall.test.tsx", "x-activity-failed: Copy log puts the log on the clipboard"], ["web/src/features/panels/activity/FailedCall.test.tsx", "x-activity-failed: Send to the agent adds the log to the next message with its exit code"], ["web/src/features/panels/activity/FailedCall.test.tsx", "x-activity-failed: shows the streamed output when the final result is empty"]], "caveat": "The app does not draw the per-row kind and subject icons the other rows show here; it still labels entries “Tool: X”, as the earlier activity frames left it. There is no retry: Activity is projected from the thread stream, not read from an API. The tests do not measure layout or colour."}}''')
def esc(s): return _h.escape(s, quote=False)
def tests_sentence(fid):
    d = DATA[fid]; by = {}
    for f, t in d['tests']: by.setdefault(os.path.basename(f), []).append(t)
    parts = ['%s %s' % (f, ' and '.join('\u201c%s\u201d' % esc(t) for t in ts)) for f, ts in by.items()]
    s = ' Tests (vitest, jsdom only; no layout or colour is measured): ' + '; '.join(parts) + '.'
    s += ' Caveats: ' + esc(d['caveat'].strip())
    return s
IDS = list(DATA)
def main():
    pages = {P: rd(P) for P in (P1, P2)}; orig = dict(pages)
    done = 0
    for fid in IDS:
        p, m = find(pages, fid); sec = m.group(0)
        if PIN in sec: done += 1; continue
        h = re.match(r'<section id="%s"><h2>([^<]*)</h2><p>' % re.escape(fid), sec)
        if not h: fail(fid + ': h2 is not chip-less plain text')
        sec = rep(sec, h.group(0), '<section id="%s"><h2>%s<span class="sbb-label">Beta</span></h2><p>Beta. ' % (fid, h.group(1)), fid)
        a = sec.index('<p>', sec.index('</h2>')) + 3; pe = sec.index('</p>', a)
        sec = sec[:pe].rstrip() + tests_sentence(fid) + ' ' + PIN + sec[pe:]
        pages[p] = pages[p][:m.start()] + sec + pages[p][m.end():]
    if done == len(IDS): print('Pass 386: already applied'); return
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
