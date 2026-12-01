#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 289: Repository row, the cut-short list (Planned).

Adds ONE frame to artifacts/engineer-designs-2.html (page 2 only), right after issue-tracker-repository-choose,
with page2.insert_section (section and table-of-contents link): issue-tracker-repository-choose-cut. The stage
is the choose frame plus one quiet line under the list. --out-page1/--out-page2/--out-crew use working copies;
--dry-run writes nothing; a second run prints "already applied"; a missing anchor exits 1, nothing written.
"""
import os, re, sys
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ART = os.path.join(ROOT, 'artifacts')
sys.path.insert(0, HERE)
import page2 as p2mod  # noqa: E402

SRC, SID = 'issue-tracker-repository-choose', 'issue-tracker-repository-choose-cut'
PIN = 'Pass 289 (app origin/main 6cb0f8c99).'
LINE = 'Showing the first 100. Type to narrow the list.'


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


def dups(text):
    ids = re.findall(r'\sid="([^"]+)"', text)
    return {i for i in ids if ids.count(i) > 1}


def fail(msg):
    print('Pass 289: ' + msg); sys.exit(1)


def main():
    page2 = rd(P2)
    if '<section id="%s">' % SID in page2:
        print('Pass 289: already applied (engineer-designs-2.html %d bytes)' % len(page2.encode('utf-8'))); return
    src = p2mod.read_sections(page2).get(SRC)
    if not src: fail('missing section ' + SRC)
    sec = src
    def sub(name, old, new):
        nonlocal sec
        if sec.count(old) != 1: fail('%s: expected once, found %d' % (name, sec.count(old)))
        sec = sec.replace(old, new)
    sub('id', '<section id="%s">' % SRC, '<section id="%s">' % SID)
    sub('title', 'Issue trackers: choose a repository<span', 'Issue trackers: choose a repository, list cut short<span')
    # the quiet line goes right under the radio list, before the footer (Cancel / Save)
    foot = '<div style="display:flex;gap:6px;justify-content:flex-end;padding:6px 4px 2px"><span class="ghost sm" role="button">Cancel</span>'
    if sec.count(foot) != 1: fail('footer anchor not found once')
    sec = sec.replace(foot, '<div class="t3" style="font-size:12px;padding:4px 4px 0">%s</div>' % LINE + foot)
    p = re.search(r'<p>(.*?)</p>', sec, re.S).group(1)
    cap = ('Planned. Not built. The choose frame when the connection has more repositories than the list holds: the service '
           'returns at most 100 scopes and sets truncated (app PR #2279, GET /api/issues/trackers/{tracker}/scopes), and a '
           'quiet line under the list says so, so a missing repository is not read as absent. The filter field above the list '
           'narrows it: the same read takes the typed text as its search (at most 64 characters, no control characters), so '
           'typing is the way to reach a repository that was cut. The line is the one the label and assignee pickers use for '
           'their own cut-short lists (“The list is cut short. One that is missing may still exist.”), here with the number. '
           'Everything else is as issue-tracker-repository-choose. Every name, number and label in the frame is a sample. '
           'Nothing was run on a real tracker. ' + PIN)
    sec = sec.replace('<p>' + p + '</p>', '<p>' + cap + '</p>')
    out = p2mod.insert_section(page2, sec, after_id=SRC, toc_title='Issue trackers: choose a repository, list cut short')
    if bad(out) != bad(page2): fail('HTML balance changed')
    if dups(out) - dups(page2): fail('new duplicate ids')
    if out.count('<section id="%s">' % SID) != 1 or out.count('<a href="#%s">' % SID) != 1: fail('id or link count')
    for pth, name in ((P1, 'engineer-designs.html'), (PC, 'crew-designs.html')):
        print('%s %d (unchanged)' % (name, len(rd(pth).encode('utf-8'))))
    print('engineer-designs-2.html %d -> %d' % (len(page2.encode('utf-8')), len(out.encode('utf-8'))))
    if DRY: print('dry run: nothing written'); return
    with open(P2, 'w', encoding='utf-8', newline='') as f: f.write(out)


main()
