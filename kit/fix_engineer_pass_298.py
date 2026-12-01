#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 298: Lead ruling, frames that are not for the beta keep the Planned label and say so first in the caption.

Frames: host-picker-sign-out, workflow-env-apply, workflow-readonly, and the hosted-account frames (ids starting
acct-, signout-, sync-, devices-, settings-acct, plus `account`; settings-account-gate-off is NOT touched: it draws what the
beta ships). Each gets "Not for the beta: <reason> " at the start of its first caption paragraph.
Edits engineer-designs.html and engineer-designs-2.html wherever the section is a full Planned section (stubs skipped).
--out-page1/--out-page2/--out-crew use working copies; --dry-run writes nothing; second run "already applied";
a section without a caption paragraph exits 1 with nothing written.
"""
import os, re, sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
MARK = 'Not for the beta:'
ACCT = ('Not for the beta: accounts are off in this beta build, so the hosted account service, sign-in, sync and the device list '
        'are not part of it (Lead ruling, pass 298). The frame is the target design.')
RULED = {
    'host-picker-sign-out': 'Not for the beta: the service has no per-host sign-in, sign-out or scan route (Lead ruling, pass 298; app origin/main audit by Eng 1). The frame is the target design.',
    'workflow-env-apply': 'Not for the beta: the service has no apply route in /api/library (Lead ruling, pass 298; app origin/main audit by Eng 1). The frame is the target design.',
    'workflow-readonly': 'Not for the beta: the service cannot list another worktree’s items (Lead ruling, pass 298; app origin/main audit by Eng 1). The frame is the target design.',
}
ACCT_ID = re.compile(r'^(acct-|signout-|sync-|devices-|settings-acct|account$)')
SKIP = {'settings-account-gate-off'}


def arg(n):
    return sys.argv[sys.argv.index(n) + 1] if n in sys.argv else None


DRY = '--dry-run' in sys.argv
P1 = os.path.abspath(arg('--out-page1') or os.path.join(ART, 'engineer-designs.html'))
P2 = os.path.abspath(arg('--out-page2') or os.path.join(ART, 'engineer-designs-2.html'))
PC = os.path.abspath(arg('--out-crew') or os.path.join(ART, 'crew-designs.html'))


def rd(p):
    with open(p, encoding='utf-8', newline='') as f:
        return f.read()


class Bal(HTMLParser):
    V = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'param', 'source', 'track', 'wbr'}

    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.st, self.bad = [], []

    def handle_starttag(self, t, a):
        if t not in self.V: self.st.append(t)

    def handle_endtag(self, t):
        if t in self.V: return
        if self.st and self.st[-1] == t: self.st.pop()
        else: self.bad.append(t)


def bad(text):
    b = Bal(); b.feed(text)
    return len(b.bad) + len(b.st)


def fail(msg):
    print('Pass 298: ' + msg); sys.exit(1)


def edit(page, name):
    n = skipped = done = 0
    out, pos = [], 0
    for m in re.finditer(r'<section id="([^"]+)"><h2>((?:(?!</h2>).)*?)<span class="sbb-label">Planned</span></h2>((?:(?!</section>).)*)</section>', page, re.S):
        i = m.group(1)
        if i in SKIP or not (i in RULED or ACCT_ID.match(i)): continue
        sec = m.group(0)
        if MARK in sec: done += 1; continue
        cm = re.search(r'</h2>(\s*<p[^>]*>)', sec)
        if not cm: fail('%s: %s has no caption paragraph' % (name, i))
        text = RULED.get(i, ACCT)
        sec2 = sec[:cm.end()] + text + ' ' + sec[cm.end():]
        out.append(page[pos:m.start()]); out.append(sec2); pos = m.end(); n += 1
    out.append(page[pos:])
    return ''.join(out), n, done


def main():
    p1, p2 = rd(P1), rd(P2)
    n1p, n1, d1 = edit(p1, 'page 1')
    n2p, n2, d2 = edit(p2, 'page 2')
    if n1 + n2 == 0:
        print('Pass 298: already applied (%d sections carry the line)' % (d1 + d2)); return
    if bad(n1p) != bad(p1) or bad(n2p) != bad(p2): fail('HTML balance changed')
    if len(n1p.encode('utf-8')) >= 16600000: fail('page 1 over the size guard')
    print('captioned: page 1 %d, page 2 %d (already had it: %d)' % (n1, n2, d1 + d2))
    print('engineer-designs.html %d -> %d; engineer-designs-2.html %d -> %d; crew unchanged %d' % (
        len(p1.encode()), len(n1p.encode()), len(p2.encode()), len(n2p.encode()), len(rd(PC).encode())))
    if DRY: print('dry run: nothing written'); return
    for p, t in ((P1, n1p), (P2, n2p)):
        with open(p, 'w', encoding='utf-8', newline='') as f: f.write(t)


main()
