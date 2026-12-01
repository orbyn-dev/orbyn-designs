#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 296: move old Beta frames from page 1 to page 2 to win headroom under the 16 MiB cap.

A page-1 section MOVES only when all of these hold: its state label is Beta; no "Pass N" in it has N >= 250; it holds
no inline <style>; it is not already a stub. Sections are taken in document order (oldest groups first) until
TARGET bytes are reached. Each moved section is copied byte for byte to the end of a new page-2 group
"Earlier screens (moved from page 1)", with its table-of-contents link (the page-1 link text). On page 1 it is
replaced by a stub: same id, same title, same state label and a "Moved to page 2" link. Page 1's own table of
contents is unchanged (every link still lands on the id). The crew page is read only.

Checks: every section id of the two pages before is present after (zero lost, none new); each moved id is on page 1
once (the stub) and on page 2 once; balanced HTML; no new duplicate ids; page 1 under the guard, both under the cap.
--out-page1/--out-page2/--out-crew use working copies; --dry-run writes nothing and prints the numbers; a second run
prints "already applied"; a missing anchor exits 1 with nothing written.
"""
import os, re, sys
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ART = os.path.join(ROOT, 'artifacts')
sys.path.insert(0, HERE)
import page2 as p2mod  # noqa: E402

TARGET = 2_600_000
GROUP = 'Earlier screens (moved from page 1)'
CAP = 16_777_216
GUARD = 16_600_000
MIN_PASS = 250
STUB = ('<section id="{id}"><h2>{title}<span class="sbb-label">{label}</span></h2>'
        '<p>Moved to <a href="engineer-designs-2.html#{id}">page 2</a>.</p></section>')


def arg(n):
    return sys.argv[sys.argv.index(n) + 1] if n in sys.argv else None


DRY = '--dry-run' in sys.argv
P1 = os.path.abspath(arg('--out-page1') or os.path.join(ART, 'engineer-designs.html'))
P2 = os.path.abspath(arg('--out-page2') or os.path.join(ART, 'engineer-designs-2.html'))
PC = os.path.abspath(arg('--out-crew') or os.path.join(ART, 'crew-designs.html'))


def rd(p):
    with open(p, encoding='utf-8', newline='') as f:
        return f.read()


def blen(t):
    return len(t.encode('utf-8'))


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
    print('Pass 296: ' + msg); sys.exit(1)


def label_of(t):
    m = re.search(r'<h2>.*?<span class="sbb-label">(.*?)</span></h2>', t, re.S)
    return m.group(1) if m else None


def movable(t):
    if label_of(t) != 'Beta': return False
    if '<style' in t: return False
    if 'Moved to <a href="engineer-designs-2.html#' in t: return False
    return all(int(n) < MIN_PASS for n in re.findall(r'Pass (\d+)', t))


def main():
    page1, page2 = rd(P1), rd(P2)
    if 'Moved to <a href="engineer-designs-2.html#' in page1:
        print('Pass 296: already applied (engineer-designs.html %d bytes, engineer-designs-2.html %d bytes)' % (blen(page1), blen(page2))); return
    s1 = p2mod.read_sections(page1)
    s2 = p2mod.read_sections(page2)
    ids_before = set(s1) | set(s2)
    if set(s1) & set(s2): fail('ids already on both pages: %s' % sorted(set(s1) & set(s2))[:5])
    nav1 = re.search(r'<nav class="toc".*?</nav>', page1, re.S).group(0)
    move, total = [], 0
    for sid, t in s1.items():
        if total >= TARGET: break
        if movable(t):
            move.append(sid); total += blen(t)
    if not move: fail('nothing to move')
    # page 1: stubs in place
    out1 = page1
    for sid in reversed(move):
        t = s1[sid]
        h2 = re.search(r'<h2>(.*?)<span class="sbb-label">', t, re.S).group(1)
        stub = STUB.format(id=sid, title=h2, label='Beta')
        at = out1.index(t)
        if out1.count(t) != 1: fail('section text not unique: ' + sid)
        out1 = out1[:at] + stub + out1[at + len(t):]
    # page 2: new group, sections and links
    out2 = p2mod.add_group(GROUP, page2)
    for sid in move:
        link = re.search(r'<a href="#%s">(.*?)</a>' % re.escape(sid), nav1)
        title = link.group(1) if link else None
        out2 = p2mod.insert_section(out2, s1[sid], after_id=None, toc_title=title)
    # checks
    n1, n2 = p2mod.read_sections(out1), p2mod.read_sections(out2)
    if set(n1) | set(n2) != ids_before: fail('section ids changed: lost %s, new %s' % (sorted(ids_before - set(n1) - set(n2))[:5], sorted((set(n1) | set(n2)) - ids_before)[:5]))
    if len(n1) != len(s1) or len(n2) != len(s2) + len(move): fail('section counts wrong')
    for sid in move:
        if n1[sid].count('Moved to') != 1 or sid not in n2 or n2[sid] != s1[sid]: fail('moved section not exact: ' + sid)
    if bad(out1) != bad(page1) or bad(out2) != bad(page2): fail('HTML balance changed')
    if dups(out1) - dups(page1): fail('new duplicate ids on page 1')
    if dups(out2) - dups(page2) - dups(page1): fail('new duplicate ids on page 2')
    if blen(out1) >= GUARD or blen(out2) >= GUARD: fail('over the guard')
    if blen(out1) >= CAP or blen(out2) >= CAP: fail('over the cap')
    if '<nav class="toc"' not in out1 or re.search(r'<nav class="toc".*?</nav>', out1, re.S).group(0) != nav1: fail('page 1 table of contents changed')
    print('moved %d sections (%d bytes of 1 original): first %s, last %s' % (len(move), total, move[0], move[-1]))
    print('section ids: before %d (page 1 %d + page 2 %d) after %d (page 1 %d + page 2 %d); moved ids on both pages once each; lost 0, new 0' % (
        len(ids_before), len(s1), len(s2), len(set(n1) | set(n2)), len(n1), len(n2)))
    print('engineer-designs.html %d -> %d (cap %d, room %d)' % (blen(page1), blen(out1), CAP, CAP - blen(out1)))
    print('engineer-designs-2.html %d -> %d (cap %d, room %d)' % (blen(page2), blen(out2), CAP, CAP - blen(out2)))
    print('crew-designs.html %d (unchanged)' % blen(rd(PC)))
    if DRY: print('dry run: nothing written'); return
    with open(P1, 'w', encoding='utf-8', newline='') as f: f.write(out1)
    with open(P2, 'w', encoding='utf-8', newline='') as f: f.write(out2)


main()
