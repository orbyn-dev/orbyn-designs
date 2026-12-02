#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 328: x-panel-tabs-more redrawn to the build (Eng 3's audit): the More menu is "More tabs", lists only the hidden tabs (Activity, notes.md), has no heading and no Reset tab order
(that is in the + menu); the open tab is Side chat, not Gate (the gate is not for the beta). Beta (PanelHost.tabs.test.tsx). Edits whichever page holds the section.
--out-page1/--out-page2; --dry-run; second run "already applied"; a missing exact string exits 1, nothing written."""
import os, re, sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 328 (app origin/main 36579c5d6).'
ID = 'x-panel-tabs-more'


def arg(n):
    return sys.argv[sys.argv.index(n) + 1] if n in sys.argv else None


DRY = '--dry-run' in sys.argv
P1 = os.path.abspath(arg('--out-page1') or os.path.join(ART, 'engineer-designs.html'))
P2 = os.path.abspath(arg('--out-page2') or os.path.join(ART, 'engineer-designs-2.html'))
CAP = ('Beta (jsdom-tested; app web/src/features/panels/PanelHost.tabs.test.tsx: ‘folds the last tabs into a ... menu that names them, and keeps the open tab visible’, and ‘puts a tab chosen from the menu in the last visible slot, and leaves the other slots where they were’). '
       'When the panel is narrow, the last tabs fold into the More tabs button. The tab that is open always stays visible (here Side chat); the menu lists only the hidden tabs, by name (here Activity and a file tab, notes.md), with no heading. '
       'Reset tab order is in the + menu, once the order has changed, not in this menu. Redrawn to the build by Engineering 3’s audit: the earlier frame drew a Gate tab (not for the beta), a “Hidden tabs” heading and Reset tab order in this menu. '
       'The panel body is left empty here.')
EDITS = [
    ('aria-label="Gate" title="Gate"><svg class="ic sm" aria-hidden="true"><use href="#i-gate"/></svg>', 'aria-label="Side chat" title="Side chat"><svg class="ic sm" aria-hidden="true"><use href="#i-side"/></svg>'),
    ('<div class="phd2"><b>Gate</b>', '<div class="phd2"><b>Side chat</b>'),
    ('<b style="font-weight:500;font-size:15px;color:var(--t1)">Review gate</b><span class="t3">Reviews run before each commit.</span>', ''),
    ('<div class="menu" style="right:12px;top:52px;width:210px"><div class="mh2">Hidden tabs</div>', '<div class="menu" role="menu" aria-label="More tabs" style="right:12px;top:52px;width:210px">'),
    ('<div class="mi"><svg class="ic sm" aria-hidden="true"><use href="#i-side"/></svg>Side chat</div><div class="msep"></div><div class="mi"><svg class="ic sm" aria-hidden="true"><use href="#i-refresh"/></svg>Reset tab order</div>',
     '<div class="mi"><svg class="ic sm" aria-hidden="true"><use href="#i-doc"/></svg>notes.md</div>'),
]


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


def dups(text):
    ids = re.findall(r'\sid="([^"]+)"', text)
    return {i for i in ids if ids.count(i) > 1}


def fail(msg):
    print('Pass 328: ' + msg); sys.exit(1)


def sect(page, i):
    return re.search(r'<section id="%s">((?:(?!</section>).)*)</section>' % i, page)


def main():
    pages = {P1: rd(P1), P2: rd(P2)}
    orig = dict(pages)
    owner = None
    for p in pages:
        if sect(pages[p], ID): owner = p
    if not owner: fail('missing section ' + ID)
    m = sect(pages[owner], ID); sec = m.group(0)
    if PIN in sec: print('Pass 328: already applied'); return
    for old, new in EDITS:
        if sec.count(old) != 1: fail('%r expected once, found %d' % (old[:70], sec.count(old)))
        sec = sec.replace(old, new)
    lab = '<span class="sbb-label">Planned</span>'
    if sec.count(lab) != 1: fail('label')
    sec = sec.replace(lab, '<span class="sbb-label">Beta</span>')
    cm = re.search(r'</h2><p>.*?</p>', sec, re.S)
    sec = sec[:cm.start()] + '</h2><p>' + CAP + ' ' + PIN + '</p>' + sec[cm.end():]
    pages[owner] = pages[owner][:m.start()] + sec + pages[owner][m.end():]
    for p in pages:
        pages[p] = re.sub(r'(<a href="#%s">[^<]*?) \(Planned\)(</a>)' % ID, r'\1\2', pages[p])
        if bad(pages[p]) != bad(orig[p]): fail('HTML balance changed in ' + p)
        if dups(pages[p]) - dups(orig[p]): fail('new duplicate ids')
    if len(pages[P1].encode('utf-8')) >= 16600000: fail('page 1 over the size guard')
    for p in pages: print('%s %d -> %d' % (os.path.basename(p), len(orig[p].encode()), len(pages[p].encode())))
    if DRY: print('dry run: nothing written'); return
    for p in pages:
        if pages[p] != orig[p]:
            with open(p, 'w', encoding='utf-8', newline='') as fh: fh.write(pages[p])


main()
