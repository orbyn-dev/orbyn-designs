#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 368: x-chat-slash-none flips to Beta (app #2456); kc10-notify-settings-denied-narrow flips to Beta (app #2453, stylesheet test). Crew Designs page too. Idempotent; --dry-run; --out-page1/--out-page2."""
import os, re, sys
from html.parser import HTMLParser
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 368 (app origin/main 3f649bebe).'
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
def fail(m): print('Pass 368: '+m); sys.exit(1)
def find(pages, i):
    for p,t in pages.items():
        for m in re.finditer(r'<section id="%s">((?:(?!</section>).)*)</section>' % i, t, re.S):
            if 'Moved to <a' not in m.group(0): return p, m
    fail('missing section '+i)

def rep(sec, old, new, fid, count=1):
    if sec.count(old) != count: fail('%s: expected %d of %r, found %d' % (fid, count, old[:80], sec.count(old)))
    return sec.replace(old, new)

PLANNED_CHIP = '<span class="st planned" style="vertical-align:middle;margin-left:8px"><i class="sd"></i>Planned</span>'
BETA_CHIP = '<span class="st beta" style="vertical-align:middle;margin-left:8px"><i class="sd"></i>Beta</span>'
OLD1 = 'Not for the beta: No match says so, and offers to send it as plain text. No such state is built. Typing / lists the commands, local commands and (when the setting is on) skills whose names contain the text after it (suggestions.ts), and when none matches the list is empty and the menu is not drawn: Composer.tsx opens it only while matches has rows (menuOpen), and MentionMenu.tsx draws rows and nothing else, so there is no row that says no command matched and no line offering to send it as text. No test asserts a no-match slash. The frame\'s Commands list with \u201cNo command called /deploy\u201d and \u201cPress Enter to send it as text.\u201d is the design only. Code read (app origin/main e306c7492): composer/Composer.tsx, composer/MentionMenu.tsx, composer/suggestions.ts.'
NEW1 = ('Beta: built (app #2456; jsdom only, no real-browser run). Typing / and a name that matches no command draws a Commands list with \u201cNo command called /deploy\u201d and \u201cPress Enter to send it as text.\u201d (composer/MentionMenu.tsx NoSlashMatch, drawn by Composer.tsx); the suggestion list is not drawn then, and Enter sends the text as typed. A bare / and a name that still matches a command draw no such line. '
        'Tests (web/src/features/thread/composer/Composer.test.tsx): \u201cx-chat-slash-none: says no command matched and sends it as text on Enter\u201d and \u201cx-chat-slash-none: draws no no-match line for a bare / or while a command still matches\u201d. The rest of the screen is drawn from the shared thread frame and is not asserted by these tests.')
def edit1(sec, fid):
    sec = rep(sec, PLANNED_CHIP, BETA_CHIP, fid)
    sec = rep(sec, OLD1, NEW1, fid)
    return sec
def edit3(sec, fid):
    sec = rep(sec, 'in a narrow window (640 px) (Planned)</h2>', 'in a narrow window (640 px)</h2>', fid)
    sec = rep(sec, '<p>Planned: the 640 px layout. ', '<p>Beta: the 640 px layout, read from the stylesheet (app #2453; jsdom only, no layout is measured and no real-browser run). ', fid)
    sec = rep(sec, 'and no test names a width, so the Planned pill stays on the row.', 'and web/src/features/crew/notify/narrow.test.ts reads those rules from autopilot.css: \u201cis one column at 640 px and below, and two columns above\u201d, \u201ckeeps the switch on the left on one line\u201d and \u201cdoes not push the status line\u2019s button to the right\u201d. The Digest notification row keeps its Planned pill.', fid)
    old = '<span class="cwpv" title="Planned: the 640 px layout comes from the app\u2019s CSS and no test names a width" style="margin-left:8px;flex:none;white-space:nowrap">Planned</span>'
    sec = rep(sec, old, '', fid)
    return sec
JOBS = [('x-chat-slash-none', edit1, (P1, P2)), ('kc10-notify-settings-denied-narrow', edit3, (P3,))]

def main():
    pages = {P: rd(P) for P in (P1, P2, P3)}; orig = dict(pages)
    done = 0
    for fid, fn, scope in JOBS:
        p, m = find({k: pages[k] for k in scope}, fid); sec = m.group(0)
        if PIN in sec: done += 1; continue
        sec = fn(sec, fid)
        a = sec.index('<p>', sec.index('</h2>')) + 3; pe = sec.index('</p>', a)
        sec = sec[:pe].rstrip() + ' ' + PIN + sec[pe:]
        pages[p] = pages[p][:m.start()] + sec + pages[p][m.end():]
    if done == len(JOBS): print('Pass 368: already applied'); return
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
