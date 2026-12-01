#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 291: Repository choose list, four built states (Planned): loading, could not read, no match, nothing to choose.

Adds FOUR frames to artifacts/engineer-designs-2.html (page 2 only) after issue-tracker-repository-choose-cut, each with
page2.insert_section (section and table-of-contents link). The stage is the choose frame with its list replaced by the
state, drawn as TrackerRepository.tsx (app PR #2280) draws it. --out-page1/--out-page2/--out-crew use working copies;
--dry-run writes nothing; a second run prints "already applied"; a missing anchor exits 1, nothing written.
"""
import os, re, sys
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ART = os.path.join(ROOT, 'artifacts')
sys.path.insert(0, HERE)
import page2 as p2mod  # noqa: E402

SRC, AFTER = 'issue-tracker-repository-choose', 'issue-tracker-repository-choose-cut'
PIN = 'Pass 291 (app origin/main 129768f27).'
FOOT = ('<div style="display:flex;gap:6px;justify-content:flex-end;padding:6px 4px 2px"><span class="ghost sm" role="button">Cancel</span>'
        '<span class="btn sm dis" role="button" aria-disabled="true">Save</span></div>')
MENU = '<div class="menu" style="position:static;margin:2px 0 10px 40px;width:360px;padding:8px" %s>'
Q = 'font-size:12px;padding:4px 4px 6px'
FIELD = '<div class="fld sr" style="padding:0 0 6px"><div class="inp"><svg class="ic sm" aria-hidden="true"><use href="#i-search"/></svg>%s</div></div>'
FRAMES = (
    ('loading', 'Issue trackers: choose a repository, loading',
     MENU % 'role="group" aria-label="Repository"' + '<div class="t3" style="%s" role="status">Loading repositories…</div>' % Q + FOOT + '</div>',
     'The list is being read: no filter field and no rows yet, one quiet “Loading repositories…” line, Save off, Cancel works.'),
    ('read-failed', 'Issue trackers: choose a repository, could not read',
     MENU % 'role="group" aria-label="Repository"' + '<div role="alert" style="display:flex;align-items:center;gap:8px;font-size:12px;color:var(--red);padding:4px 4px 6px"><span>Couldn’t read the repositories. The tracker did not answer.</span><span class="ghost sm" role="button">Retry</span></div>' + FOOT + '</div>',
     'The read failed: “Couldn’t read the repositories.” followed by the service’s own sentence (the sentence drawn here is a sample; the service decides it) and Retry, which reads again. The editor stays open, Save is off.'),
    ('no-match', 'Issue trackers: choose a repository, no match',
     MENU % 'role="radiogroup" aria-label="Repository"' + FIELD % '<span class="v">zzz</span>' + '<div class="t3" style="%s">No repository matches.</div>' % Q + FOOT + '</div>',
     'The filter text matches none of the connection’s repositories: the filter field keeps what was typed and the list reads “No repository matches.”; Save is off.'),
    ('none', 'Issue trackers: choose a repository, nothing to choose',
     MENU % 'role="radiogroup" aria-label="Repository"' + FIELD % '<span class="fph">Filter repositories</span>' + '<div class="t3" style="%s">No repository to choose from.</div>' % Q + FOOT + '</div>',
     'The connection has no repository to offer (an empty list with no filter text): the list reads “No repository to choose from.”; Save is off.'),
)
CAP = ('Planned. Built in app PR #2280 (web/src/features/issues/TrackerRepository.tsx) but no test covers this state, so it stays Planned '
       'until one does. {what} The editor is the choose frame’s (issue-tracker-repository-choose) and the Repository row hides its value '
       'and buttons while it is open. Every name, number and label in the frame is a sample. Nothing was run in a browser or on a real tracker. ' + PIN)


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
    sids = ['issue-tracker-repository-' + f[0] for f in FRAMES]
    if all('<section id="%s">' % x in page2 for x in sids):
        print('Pass 291: already applied (engineer-designs-2.html %d bytes)' % len(page2.encode('utf-8'))); return
    if any('<section id="%s">' % x in page2 for x in sids): fail('some but not all frames exist')
    src = p2mod.read_sections(page2).get(SRC)
    if not src or AFTER not in p2mod.read_sections(page2): fail('missing anchor ' + SRC + ' or ' + AFTER)
    m0 = src.find('<div class="menu"')
    end = src.find(FOOT + '</div>', m0)
    if m0 < 0 or end < 0 or src.count(FOOT) != 1: fail('menu or footer not found once in ' + SRC)
    out, prev = page2, AFTER
    for key, title, menu, what in FRAMES:
        sec = src[:m0] + menu + src[end + len(FOOT) + len('</div>'):]
        sid = 'issue-tracker-repository-' + key
        for name, old, new in (('id', '<section id="%s">' % SRC, '<section id="%s">' % sid),
                               ('title', 'Issue trackers: choose a repository<span class="sbb-label">Beta</span>', title + '<span class="sbb-label">Planned</span>')):
            if sec.count(old) != 1: fail('%s: %s expected once, found %d' % (key, name, sec.count(old)))
            sec = sec.replace(old, new)
        p = re.search(r'<p>(.*?)</p>', sec, re.S).group(1)
        sec = sec.replace('<p>' + p + '</p>', '<p>' + CAP.format(what=what) + '</p>')
        out = p2mod.insert_section(out, sec, after_id=prev, toc_title=title)
        prev = sid
    if bad(out) != bad(page2): fail('HTML balance changed')
    if dups(out) - dups(page2): fail('new duplicate ids')
    for sid in sids:
        if out.count('<section id="%s">' % sid) != 1 or out.count('<a href="#%s">' % sid) != 1: fail('id or link count ' + sid)
    for pth, name in ((P1, 'engineer-designs.html'), (PC, 'crew-designs.html')):
        print('%s %d (unchanged)' % (name, len(rd(pth).encode('utf-8'))))
    print('engineer-designs-2.html %d -> %d' % (len(page2.encode('utf-8')), len(out.encode('utf-8'))))
    if DRY: print('dry run: nothing written'); return
    with open(P2, 'w', encoding='utf-8', newline='') as f: f.write(out)


main()
