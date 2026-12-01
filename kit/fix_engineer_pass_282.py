#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 282: one-person Assignees picker for Azure DevOps and Linear (Planned).

Adds THREE frames to artifacts/engineer-designs-2.html with page2.insert_section (section and
table-of-contents link each), in this order, the first right after t3gap-issue-detail-reopened:
issue-write-assignee-single-none, -one and -replace. The stage is the stage of the page-1 frame
issue-write-assignees; only the tracker lines, the Assignees row and the picker change. The picker
is a single-select list (radio rows, heading "Assign one person"). Frame 3 is drawn on Linear.

Page 1 and the crew page are read only. --out-page1 PATH, --out-page2 PATH and
--out-crew PATH use those working copies (page 2 is also written there).
--dry-run writes nothing. A second run prints "already applied". A missing
anchor prints what is missing and exits 1 with nothing written.
"""
import os
import re
import sys
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import page2 as p2mod  # noqa: E402

ROOT = os.path.dirname(HERE)
ARTIFACTS = os.path.join(ROOT, 'artifacts')
AFTER = 't3gap-issue-detail-reopened'
SRC = 'issue-write-assignees'
PIN = 'Pass 282 (app origin/main 72f1cf5a1)'
SIZE_ROOM = 60 * 1024

CAP = (
    "Planned. Not built: the picker is the multiple-choice list of issue-write-assignees today. Lead ruling: "
    "on Azure DevOps and Linear an issue holds one assignee at most, so the picker takes one pick in the UI. "
    "Choosing a person replaces the current one (radio rows, heading \u201cAssign one person\u201d), an Unassign "
    "row clears it, and Apply writes the one candidate id. GitHub, GitLab and Forgejo keep the multiple-choice "
    "picker. The core refusal (400) stays as a backstop for a second assignee sent by anything else. {frame} "
    "Every name, number and label in the frame is a sample. Nothing was run on a real tracker. " + PIN + "."
)
FRAMES = (
    ('issue-write-assignee-single-none', 'Issue: assign one person, nobody assigned yet', 'none',
     'This frame: nobody assigned; nothing is selected, there is no Unassign row and Apply is off.'),
    ('issue-write-assignee-single-one', 'Issue: assign one person, one person assigned', 'one',
     'This frame: riley assigned; riley is selected, Unassign is offered and Apply is off until the pick changes.'),
    ('issue-write-assignee-single-replace', 'Issue: assign one person, replacing the assignee', 'replace',
     'This frame: sam picked in place of riley (Linear); the line under the list says so and Apply is on.'),
)
IDS = [f[0] for f in FRAMES]

OLD_SUB = '<span class="sub">#412 \u00b7 GitHub \u00b7 orbyn-dev/orbyn-engineering</span>'
OLD_TRK = '<div class="kv"><span>Tracker</span><b>GitHub \u00b7 github.com</b></div>'
OLD_OPEN = '<use href="#i-share"/></svg> Open on GitHub</span>'
OLD_AV = '<span class="avs"><span class="av2" style="background:var(--c1)">RC</span></span>'
PK_START = ('<div style="display:flex;flex-direction:column;gap:8px;border-top:1px solid var(--line);'
            'padding-top:8px;margin-top:4px"><b style="font-weight:500">Change assignees</b>')
PK_END = '<span class="btn sm dis">Apply</span></div></div>'
LIST_START = '<div style="display:flex;flex-direction:column;gap:1px;max-height:208px;overflow:hidden">'
WARN = '<span style="color:var(--red);font-size:12px">Orbyn cannot address riley yet. Uncheck it to continue.</span>'

TRACKER = {
    'azure': ('#57 \u00b7 Azure DevOps \u00b7 orbyn/app', 'Azure DevOps \u00b7 dev.azure.com', 'Azure DevOps'),
    'linear': ('#ORB-57 \u00b7 Linear \u00b7 Orbyn', 'Linear \u00b7 linear.app', 'Linear'),
}
ROW = ('<span role="radio" aria-checked="%s" style="display:flex;align-items:center;gap:8px;padding:3px 4px;'
       'border-radius:6px;font-size:12.5px;color:var(--t1)">%s%s</span>')
RADIO_ON = ('<span style="width:15px;height:15px;border-radius:50%;flex:none;display:grid;place-items:center;'
            'box-shadow:inset 0 0 0 1px var(--t1)"><i style="width:7px;height:7px;border-radius:50%;'
            'background:var(--t1)"></i></span>')
RADIO_OFF = '<span style="width:15px;height:15px;border-radius:50%;flex:none;box-shadow:inset 0 0 0 1px var(--line2)"></span>'
UNASSIGN = ('<span role="button" style="display:flex;align-items:center;gap:8px;padding:3px 4px;border-radius:6px;'
            'font-size:12.5px;color:var(--t2)"><svg class="ic sm" aria-hidden="true"><use href="#i-minus"/></svg>Unassign</span>')
PEOPLE = ('riley', 'sam \u00b7 Sam Rivera', 'mika \u00b7 Mika Tanaka', 'ada \u00b7 Ada Okafor')


def arg(name):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else None


DRY = '--dry-run' in sys.argv
READ1 = os.path.abspath(arg('--out-page1')) if arg('--out-page1') else os.path.join(ARTIFACTS, 'engineer-designs.html')
READ2 = os.path.abspath(arg('--out-page2')) if arg('--out-page2') else os.path.join(ARTIFACTS, 'engineer-designs-2.html')
READC = os.path.abspath(arg('--out-crew')) if arg('--out-crew') else os.path.join(ARTIFACTS, 'crew-designs.html')


def read_text(path):
    with open(path, encoding='utf-8', newline='') as f:
        return f.read()


def blen(t):
    return len(t.encode('utf-8'))


class Balance(HTMLParser):
    VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input',
            'link', 'meta', 'param', 'source', 'track', 'wbr'}

    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.stack, self.bad = [], []

    def handle_starttag(self, tag, attrs):
        if tag not in self.VOID:
            self.stack.append(tag)

    def handle_startendtag(self, tag, attrs):
        pass

    def handle_endtag(self, tag):
        if tag in self.VOID:
            return
        if not self.stack:
            self.bad.append(('extra', tag))
        elif self.stack[-1] != tag:
            self.bad.append(('mismatch', tag, self.stack[-1]))
        else:
            self.stack.pop()


def imbalance(text):
    p = Balance()
    p.feed(text)
    p.close()
    return len(p.bad), len(p.stack)


def dup_ids(text):
    seen, dups = set(), set()
    for v in re.findall(r'\bid="([^"]+)"', text):
        (dups if v in seen else seen).add(v)
    return dups


def missing(what, wanted, found):
    print('missing anchor: %s' % what)
    print('wanted: %s' % (wanted,))
    print('found: %s' % (found,))
    sys.exit(1)


def section_of(text, sid):
    m = '<section id="%s">' % sid
    if text.count(m) != 1:
        missing('section %s' % sid, 'exactly once', text.count(m))
    a = text.index(m)
    return text[a:text.index('</section>', a) + len('</section>')]


def picker(kind, tracker):
    on = {'none': None, 'one': 0, 'replace': 1}[kind]
    rows = ''.join(ROW % ('true' if i == on else 'false', RADIO_ON if i == on else RADIO_OFF, p)
                   for i, p in enumerate(PEOPLE))
    s = ('<div style="display:flex;flex-direction:column;gap:8px;border-top:1px solid var(--line);padding-top:8px;'
         'margin-top:4px"><b style="font-weight:500">Assign one person</b>'
         '<div class="fld"><div class="inp"><span class="ph">Filter assignees</span></div></div>')
    if kind != 'none':
        s += UNASSIGN
    s += ('<div role="radiogroup" aria-label="Assign one person" style="display:flex;flex-direction:column;gap:1px;'
          'max-height:208px;overflow:hidden">' + rows + '</div>')
    if kind == 'replace':
        s += ('<span style="color:var(--t3);font-size:12px">Choosing sam replaces riley. Only one person can be '
              'assigned on %s.</span>' % tracker)
    s += ('<div style="display:flex;justify-content:flex-end;gap:6px"><span class="ghost sm" role="button">Cancel</span>'
          '<span class="btn sm%s">Apply</span></div></div>' % (' dis' if kind != 'replace' else ''))
    return s


def build(page1, fid, title, kind, frame):
    src = section_of(page1, SRC)
    for what, old in (('tracker line', OLD_SUB), ('tracker row', OLD_TRK), ('open button', OLD_OPEN),
                      ('assignee avatar', OLD_AV), ('picker start', PK_START), ('picker end', PK_END),
                      ('warning', WARN), ('list start', LIST_START)):
        if src.count(old) != 1:
            missing('%s in %s' % (what, SRC), old, src.count(old))
    a = src.index(PK_START)
    b = src.index(PK_END, a) + len(PK_END)
    sub, trk, name = TRACKER['linear' if kind == 'replace' else 'azure']
    s = src[:a] + picker(kind, name) + src[b:]
    s = s.replace(OLD_SUB, '<span class="sub">%s</span>' % sub, 1)
    s = s.replace(OLD_TRK, '<div class="kv"><span>Tracker</span><b>%s</b></div>' % trk, 1)
    s = s.replace(OLD_OPEN, '<use href="#i-share"/></svg> Open on %s</span>' % name, 1)
    if kind == 'none':
        s = s.replace(OLD_AV, '<span class="t3">None</span>', 1)
    h = re.search(r'<h2>.*?</h2><p>.*?</p><div class="stage">', s, re.S)
    assert h, 'head'
    s = s[:h.start()] + '<h2>%s<span class="sbb-label">Planned</span></h2><p>%s</p><div class="stage">' % (
        title, CAP.format(frame=frame)) + s[h.end():]
    s = s.replace('<section id="%s">' % SRC, '<section id="%s">' % fid, 1)
    assert s.count(PIN) == 1 and s.count(' id="') == 1 and imbalance(s) == (0, 0)
    assert 'Orbyn cannot address' not in s and 'Open on GitHub' not in s and 'GitHub \u00b7' not in s
    assert s.count('role="radio"') == 4 and s.count('Assign one person') == 3
    assert s.count('Unassign</span>') == (0 if kind == 'none' else 1)
    assert s.count('btn sm dis">Apply') == (0 if kind == 'replace' else 1)
    assert s.count('<span class="t3">None</span>') == (1 if kind == 'none' else 0)
    return s


def main():
    page1, page2, crew = read_text(READ1), read_text(READ2), read_text(READC)
    n1, n2, nc = blen(page1), blen(page2), blen(crew)
    assert page2.startswith('<!doctype html>'), 'not page 2'
    assert imbalance(page2) == (0, 0) and dup_ids(page2) == set()
    have = [i for i in IDS if page2.count('<section id="%s">' % i) == 1]
    if len(have) == len(IDS):
        for i in IDS:
            assert section_of(page2, i).count(PIN) == 1 and page2.count('<a href="#%s">' % i) == 1
        print('Pass 282: already applied (engineer-designs-2.html %d bytes)' % n2)
        return
    if have:
        missing('all or none of the frames on page 2', IDS, have)
    for i in IDS:
        assert i not in page1 and i not in crew, i
    if page2.count('<section id="%s">' % AFTER) != 1:
        missing('section %s on page 2' % AFTER, 'exactly once', page2.count('<section id="%s">' % AFTER))
    out, prev = page2, AFTER
    ids_before = re.findall(r'<section id="([^"]+)">', page2)
    for fid, title, kind, frame in FRAMES:
        out = p2mod.insert_section(out, build(page1, fid, title, kind, frame), after_id=prev, toc_title=title)
        prev = fid
    ids_after = re.findall(r'<section id="([^"]+)">', out)
    k = ids_before.index(AFTER) + 1
    assert ids_after == ids_before[:k] + IDS + ids_before[k:]
    assert imbalance(out) == (0, 0) and dup_ids(out) == dup_ids(page2) == set()
    assert out.count('<section') == out.count('</section>') == page2.count('<section') + 3
    n2a = blen(out)
    assert n2a < n2 + SIZE_ROOM, (n2, n2a)
    if not DRY:
        with open(READ2, 'w', encoding='utf-8', newline='') as f:
            f.write(out)
        assert read_text(READ2) == out
    assert read_text(READ1) == page1 and read_text(READC) == crew
    print('Pass 282: %s' % ('dry run, nothing written' if DRY else 'applied'))
    print('frame ids: %s (after %s)' % (', '.join(IDS), AFTER))
    print('engineer-designs.html %d -> %d (unchanged)' % (n1, blen(read_text(READ1))))
    print('engineer-designs-2.html %d -> %d (+%d)' % (n2, n2a, n2a - n2))
    print('crew-designs.html %d -> %d (unchanged)' % (nc, blen(read_text(READC))))


main()
