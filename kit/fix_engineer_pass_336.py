#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 336: Eng 2's merged Crew/ACP web work (app #2324, #2325, #2331, #2326).
Beta: acp-status-crew-writer-picker(+narrow), acp-status-crew-start-refused(+narrow), acp-status-picker-states(+narrow).
Stages redrawn to the build; reviewer-picker frames stay Planned (one stale sentence fixed).
Idempotent; --dry-run; --out-page1/--out-page2."""
import os, re, sys
from html.parser import HTMLParser
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 336 (app origin/main af1caa882).'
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
def fail(m): print('Pass 336: '+m); sys.exit(1)
def find(pages, i):
    for p,t in pages.items():
        for m in re.finditer(r'<section id="%s">((?:(?!</section>).)*)</section>' % i, t, re.S):
            if 'Moved to <a' not in m.group(0): return p, m
    fail('missing section '+i)

def rep(sec, old, new, fid, count=1):
    if sec.count(old) != count: fail('%s: expected %d of %r, found %d' % (fid, count, old[:80], sec.count(old)))
    return sec.replace(old, new)


KIMI_LINE = 'Kimi Code asks before it acts, so it is not refused for a brief that writes.'
NAMES = ['Kiro', 'Factory Droid', 'Oh My Pi', 'Mistral Vibe', 'GLM']
CARD = ('<div class="card" style="gap:8px"><b style="font-weight:500;color:var(--t1)">The service’s sentence for each engine that cannot be gated</b><div class="acs-cl">'
        + ''.join('<div><b>%s</b><small>%s can’t be gated by Orbyn, so it can’t write.</small></div>' % (n, n) for n in NAMES)
        + '</div><p class="acs-mu">' + KIMI_LINE + '</p></div>')
ANCHOR = '</div></div></div><div style="display:flex;gap:6px"><span class="ghost sm" role="button">Choose another engine</span></div>'
BUILT = ('The second card, “The service’s sentence for each engine that cannot be gated”, is built (app #2345; web only). Tests (jsdom, RoutePinnedRefused.test.tsx): “lists each installed engine whose capabilities say managed is false, '
         'in the engines\' order, with the router\'s sentence under its display name”, “says why Kimi Code is not in the list, only when it is installed and asks before it acts” and “draws no second card when no engine can be gated badly, '
         'or when the engines were not read”. It follows the considered list and comes before Choose another engine. Caveats: the web builds each sentence from core\'s text (crew/filters.rs); it is not read from the service, although the card title still says so; '
         'the Kimi Code line shows only when Kimi Code is installed and managed; the names here are display names, the list above uses ids. Not built: the Cursor block of host-cursor-crew-start-refused. ')
OLD_WIDE = ('Not built: the second card, “The service’s sentence for each engine that cannot be gated”, and the Kimi Code line under it; they need a service read that lists the unmanaged engines (Engineering 2 builds it next), '
            'so this frame no longer draws them. ')
OLD_NARROW = 'Not built here either: the second card and the Kimi Code line. '
def edit(sec, fid):
    sec = rep(sec, OLD_NARROW if fid.endswith('narrow') else OLD_WIDE, BUILT, fid)
    sec = rep(sec, ANCHOR, '</div></div></div>' + CARD + ANCHOR[len('</div></div></div>'):], fid)
    return sec
IDS = ['acp-status-crew-start-refused', 'acp-status-crew-start-refused-narrow']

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
    if done == len(IDS): print('Pass 336: already applied'); return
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
