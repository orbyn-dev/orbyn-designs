#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 337: updater-signed-reasons(+narrow) are Beta (app #2347); s-x-maint-updates-notify-edge cites #2344. Idempotent; --dry-run; --out-page1/--out-page2."""
import os, re, sys
from html.parser import HTMLParser
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 337 (app origin/main 473f021d5).'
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
def fail(m): print('Pass 337: '+m); sys.exit(1)
def find(pages, i):
    for p,t in pages.items():
        for m in re.finditer(r'<section id="%s">((?:(?!</section>).)*)</section>' % i, t, re.S):
            if 'Moved to <a' not in m.group(0): return p, m
    fail('missing section '+i)

def rep(sec, old, new, fid, count=1):
    if sec.count(old) != count: fail('%s: expected %d of %r, found %d' % (fid, count, old[:80], sec.count(old)))
    return sec.replace(old, new)



PL = '<span class="sbb-label">Planned</span>'
BE = '<span class="sbb-label">Beta</span>'
OLD_OPEN = ('Planned: the reason line. The shell’s three sentences reach the service as update_error and are never drawn, because Maintenance shows its own sentence whenever a download failed (failed_phase is set), '
            'so a person cannot tell an unsigned release from a flaky network. This frame adds the reason under the same banner, one line of web code on data the service already holds.')
NEW_OPEN = ('Beta (jsdom-tested; app pull request #2347, MaintenanceStates.test.tsx: it.each ‘says why the signature check refused the download’ for each of the three sentences below, and ‘keeps other update errors out of the failed-download banner’). '
            'The shell’s three sentences reach the service as update_error; Maintenance draws one of them under the “Couldn’t download 0.43.0. Try again.” banner, beside Retry download, only when it is exactly one of the three. '
            'Any other update error (a network error, say) stays out of the banner, so a person can tell an unsigned release from a flaky network. The test uses 0.41.0 in the third sentence where this frame draws 0.42.9. '
            'The sub-labels over each card (Unsigned, No version in the signature, Another version) are this page’s, not the app’s.')
NARROW_SUFFIX = ' At 560 px the reason wraps under the sentence inside the banner.'
NARROW_NEW = ' At 560 px the reason wraps under the sentence inside the banner; no test measures that wrap, the jsdom test is the same as for the wide frame.'
EDGE_TESTS_OLD = '‘uses renewed consent after a changed release and keeps the failed release in failure copy’, ‘shows unknown-size transfer'
EDGE_TESTS_NEW = ('‘uses renewed consent after a changed release and keeps the failed release in failure copy’ (app pull request #2344: it now also asserts the banner sentence and “0.44.0 is available”), '
                  '‘says to wait for active runs when an update is found but not yet downloaded’ (#2344), ‘shows unknown-size transfer')
EDGE_REFRESH_OLD = 'Not built: any refresh action after the release changes (the button becomes Download update, nothing refreshes), an Update failed pill'
EDGE_REFRESH_NEW = ('There is no separate refresh control: the shell announces the new candidate at check time and the service revokes the old consent, so the version row and the Download update button follow (app_update.rs). '
                    'Not built: an Update failed pill')
EDGE_NOTASSERTED_OLD = ' Not asserted: the changed-release banner sentence (the test asserts the Download update button and no Retry download), and the Active runs card with an update found rather than ready.'
EDGE_NOTASSERTED_NEW = ' The changed-release banner sentence, the 0.44.0 row and the Active runs card with an update found rather than ready are asserted since #2344.'
EDGE_CHIP_OLD = '>refresh and edge not built<'
EDGE_CHIP_NEW = '>edge not built<'
def edit(sec, fid):
    if fid == 's-x-maint-updates-notify-edge':
        sec = rep(sec, EDGE_TESTS_OLD, EDGE_TESTS_NEW, fid)
        sec = rep(sec, EDGE_REFRESH_OLD, EDGE_REFRESH_NEW, fid)
        sec = rep(sec, EDGE_NOTASSERTED_OLD, EDGE_NOTASSERTED_NEW, fid)
        sec = rep(sec, EDGE_CHIP_OLD, EDGE_CHIP_NEW, fid)
        return sec
    sec = sec.replace(' (Planned)' + PL, PL)
    sec = rep(sec, PL, BE, fid)
    sec = rep(sec, OLD_OPEN, NEW_OPEN, fid)
    if fid.endswith('narrow'): sec = rep(sec, NARROW_SUFFIX, NARROW_NEW, fid)
    return sec
IDS = ['updater-signed-reasons', 'updater-signed-reasons-narrow', 's-x-maint-updates-notify-edge']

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
    if done == len(IDS): print('Pass 337: already applied'); return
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
