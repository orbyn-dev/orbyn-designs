#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 312: two new Issues frames for the 600 to 899 px ("small") layout, from the real-browser spec web/e2e/real/issues-width.spec.ts (app PR #2249).

Edits ONLY artifacts/engineer-designs.html: adds sections issues-list-small and issues-list-small-filters after t3gap-issues-list-filtered and their two
nav links. --out-page1 working copy; --dry-run; a second run prints "already applied"; a missing anchor exits 1 with nothing written.
"""
import os, re, sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
APP = '7db805ded'
PIN = 'Pass 312 (app origin/main %s).' % APP


def arg(n):
    return sys.argv[sys.argv.index(n) + 1] if n in sys.argv else None


DRY = '--dry-run' in sys.argv
P1 = os.path.abspath(arg('--out-page1') or os.path.join(ART, 'engineer-designs.html'))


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
    print('Pass 312: ' + msg); sys.exit(1)


GLYPH = '<svg class="ic sm" aria-hidden="true"><use href="#i-rec"/></svg>'


def row(title, sub, state, age):
    return ('<div class="tr" style="grid-template-columns:minmax(0,1fr) auto;grid-template-areas:\'title age\' \'state age\';row-gap:2px">'
            '<span style="grid-area:title;display:block;min-width:0"><b style="font-weight:500;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;display:block">%s</b>'
            '<span class="t3" style="font-size:12px;display:block;overflow:hidden;white-space:nowrap;text-overflow:ellipsis">%s</span></span>'
            '<span style="grid-area:state"><span style="display:inline-flex;align-items:center;gap:6px;white-space:nowrap">%s %s</span></span>'
            '<span style="grid-area:age;align-self:center"><span class="t3">%s</span></span></div>' % (title, sub, GLYPH, state, age))


ROWS = ''.join([
    row('Retry the queue', '#7 · GitHub · opened by grace', 'Open', '4m'),
    row('Tidy the docs', '#12 · GitHub · opened by sam', 'Open', '2h'),
    row('Show Issues next to Pull requests', 'ORB-87 · Linear · opened by riley', 'Open <span class="t3">· In Progress</span>', '5h'),
    row('Install page link returns 404', '#220 · Azure DevOps · opened by mika', 'Open <span class="t3">· Active</span>', '4d'),
])

REAL = ('Real browser run by Engineering 4: web/e2e/real/issues-width.spec.ts, app pull request #2249, Chromium at 700 px against the real service with a stand-in gh '
        '(no real GitHub); no screenshot was attached for this frame.')
BASE = ('At 700 px the window is the “small” layout (600 to 899 px), not the phone layout, and two things decide the page and disagree on purpose. The code that picks pieces by width says wide: '
        'the page bar keeps its “Updated” line and Refresh, and the toolbar keeps the tracker button, Sort and the “/” hint. The stylesheet rule for windows up to 760 px says narrow: '
        'the column head, the Labels column and the Assignees column are hidden, and each row becomes one column with the title, then the tracker, key and author on a quiet line, then the state with the time at the end of the row '
        '(grid areas “title age” over “state age”). Neither the list nor the page scrolls sideways. The sidebar is a drawer at this width, so the frame draws it closed. '
        'Every name, number and label in the frame is a sample; the first two rows are the stand-in’s own issues.')
CAP1 = ('Beta (' + REAL + ' Test: ‘the list uses the one-column row grid with the wide toolbar, and Filters is a popover’). ' + BASE + ' ' + PIN)
CAP2 = ('Beta (' + REAL + ' Test: ‘the list uses the one-column row grid with the wide toolbar, and Filters is a popover’, second half). '
        'Filters opens as a popover, not the full-screen sheet of the phone layout: a dialog that is not modal, with State and Labels and no Tracker group (the tracker is chosen with the toolbar button), '
        'and Escape closes it. The spec asserts the groups State and Labels, that there is no Tracker group, that the dialog is not modal and that the page does not scroll sideways; '
        'the Assignee group, the counts beside the labels, Clear and Apply are drawn from the wide popover of t3gap-issues-list-filters (IssuesToolbar.tsx) and are not asserted at 700 px. '
        'The frame draws the popover open over the list in its default state. ' + PIN)


def toolbar(src):
    m = re.search(r'<div class="ph bar">.*?</div></div><div class="pad"', src, re.S)
    if not m: fail('toolbar source')
    t = m.group(0)[:-len('<div class="pad"')]
    t = re.sub(r'<span class="st planned"><i class="sd"></i>Planned</span>', '', t)
    t = t.replace('Open · 9', 'Open · 4').replace('Closed · 18', 'Closed · 7')
    t = t.replace('<span class="pill">Open · 4</span><span class="pill">Closed · 7</span><span class="pill on">All</span>',
                  '<span class="pill on">Open · 4</span><span class="pill">Closed · 7</span><span class="pill">All</span>')
    if t.count('<div class="tbx">') != 1 or t.count('<div class="tbr">') != 1: fail('toolbar classes')
    t = t.replace('<div class="tbx">', '<div class="tbx" style="flex-wrap:wrap;padding:4px 16px 10px">', 1).replace('<div class="tbr">', '<div class="tbr" style="margin-left:0;flex:1 1 100%;flex-wrap:wrap">', 1)
    return t


def frame(fid, title, cap, tb, menu):
    app = ('<div class="app uni has-side collapsed" style="width:700px;height:%dpx"><div class="tb"><div class="lights"><i></i><i></i><i></i></div>'
           '<span class="tbi" aria-label="Show sidebar"><svg class="ic" aria-hidden="true"><use href="#i-sidebar"/></svg></span>'
           '<span class="tbi" aria-label="Back"><svg class="ic" aria-hidden="true"><use href="#i-left"/></svg></span>'
           '<span class="tbi dim" aria-label="Forward"><svg class="ic" aria-hidden="true"><use href="#i-right"/></svg></span></div>'
           '<div class="ebody" style="grid-template-columns:minmax(0,1fr)"><main class="emain "><div class="ecol">%s<div class="pad" style="padding:0 16px"><div class="tbl">%s</div></div>%s</div></main></div></div>'
           % (470 if not menu else 560, tb, ROWS, menu))
    return '<section id="%s"><h2>%s<span class="sbb-label">Beta</span></h2><p>%s</p><div class="stage">%s</div></section>' % (fid, title, cap, app)


def main():
    page = rd(P1)
    if 'id="issues-list-small"' in page:
        print('Pass 312: already applied (engineer-designs.html %d bytes)' % len(page.encode('utf-8'))); return
    m = re.search(r'<section id="t3gap-issues-list-all">((?:(?!</section>).)*)</section>', page)
    f = re.search(r'<section id="t3gap-issues-list-filters">((?:(?!</section>).)*)</section>', page)
    after = re.search(r'<section id="t3gap-issues-list-filtered">((?:(?!</section>).)*)</section>', page)
    if not (m and f and after): fail('anchor section missing')
    tb = toolbar(m.group(1))
    mm = re.search(r'<div class="menu" role="dialog" aria-label="Filters".*?</div></div>(?=</main>)', f.group(1), re.S)
    if not mm: fail('filters popover source')
    menu = mm.group(0)
    menu = menu.replace('style="right:128px;top:132px;width:280px"', 'style="right:150px;top:150px;width:280px"', 1)
    if 'right:150px' not in menu: fail('menu position')
    # default state: nothing ticked; counts match the four sample rows (bug 1, docs 2, design 1); Anyone chosen
    ticked = re.search(r'<span style="width:16px;height:16px;border-radius:5px;flex:none;display:grid;place-items:center;background:var\(--t1\);color:var\(--main\)"><svg[^>]*><use href="#i-check2"/></svg></span>', menu)
    if not ticked: fail('menu tick')
    menu = menu.replace(ticked.group(0), '<span style="width:16px;height:16px;border-radius:5px;flex:none;box-shadow:inset 0 0 0 1px var(--line2)"></span>', 1)
    menu = menu.replace('bug<span style="margin-left:auto;font-size:12px;color:var(--t2)">2</span>', 'bug<span style="margin-left:auto;font-size:12px;color:var(--t2)">1</span>', 1)
    menu = menu.replace('>auth<span', '>docs<span', 1).replace('docs<span style="margin-left:auto;font-size:12px;color:var(--t2)">1</span>', 'docs<span style="margin-left:auto;font-size:12px;color:var(--t2)">2</span>', 1)
    radio_on = '<span style="width:16px;height:16px;border-radius:50%;flex:none;display:grid;place-items:center;box-shadow:inset 0 0 0 1px var(--t1)"><span style="width:8px;height:8px;border-radius:50%;background:var(--t1)"></span></span>Unassigned'
    radio_off = '<span style="width:16px;height:16px;border-radius:50%;flex:none;box-shadow:inset 0 0 0 1px var(--line2)"></span>'
    if radio_on not in menu: fail('menu radio')
    menu = menu.replace(radio_on, radio_off + 'Unassigned', 1)
    menu = menu.replace(radio_off + 'Anyone', radio_on.replace('Unassigned', 'Anyone'), 1)
    new = (frame('issues-list-small', 'Issues: in a 700 px window', CAP1, tb, '') +
           frame('issues-list-small-filters', 'Issues: filters in a 700 px window', CAP2, tb.replace('Filters</span>', 'Filters</span>'), menu))
    links = '<a href="#issues-list-small">Issues: in a 700 px window</a><a href="#issues-list-small-filters">Issues: filters in a 700 px window</a>'
    anchor = '<a href="#t3gap-issues-list-filtered">Issues: search and filters applied</a>'
    if page.count(anchor) != 1: fail('nav anchor')
    out = page[:after.end()] + new + page[after.end():]
    out = out.replace(anchor, anchor + links, 1)
    if bad(out) != bad(page): fail('HTML balance changed')
    if dups(out) - dups(page): fail('new duplicate ids')
    if len(out.encode('utf-8')) >= 16600000: fail('page 1 over the size guard')
    print('engineer-designs.html %d -> %d' % (len(page.encode('utf-8')), len(out.encode('utf-8'))))
    if DRY: print('dry run: nothing written'); return
    with open(P1, 'w', encoding='utf-8', newline='') as fh: fh.write(out)


main()
