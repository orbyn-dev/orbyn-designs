#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 290: Repository row captions after the routes (app PR #2279). Stays Planned.

Edits ONLY artifacts/engineer-designs-2.html, the seven issue-tracker-repository-* sections: one caption
sentence each (the reads are built, the web row is not; the typed variant is drawn for a tracker that cannot
list, which no tracker is today) and the pin. Stages stay byte-identical. --out-page1/--out-page2/--out-crew
use working copies; --dry-run writes nothing; a second run prints "already applied"; a missing exact
string exits 1 with nothing written.
"""
import os, re, sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
BUILT = 'Beta. Built in app PR #2280 (web/src/features/issues/TrackerRepository.tsx and its test, Settings › Source control › Issue trackers) on the routes of #2279.'
OLD_START = ('Planned. Not built: Settings › Source control › Issue trackers shows no repository today. The service reads are built '
             '(app PR #2279: GET /api/issues/trackers/{tracker}/scopes answers the scopes, can_list and truncated, and '
             'GET /api/projects/{id}/issue-tracker answers the project’s current binding); the web row is not.')
OLD_PROJ = ('The binding belongs to a project, not to the tracker: which project this row speaks for (the one open, or a project '
            'picker) is for Engineering 1 and the Lead to settle; the frame draws one project’s row.')
NEW_PROJ = ('The binding belongs to a project: the row speaks for the open project, and is not drawn when no project is open, for '
            'GitHub (its scope comes from the project’s remote) or for a tracker that is not connected.')
CAVEAT = ' The tests use the mock API (jsdom): nothing was run in a browser or on a real tracker.'
PIN_PREV = {'empty': 'Pass 284', 'set': 'Pass 284', 'choose': 'Pass 284', 'refused': 'Pass 284', 'choose-cut': 'Pass 289',
            'type-empty': 'Pass 285', 'type-typed': 'Pass 285', 'type-refused': 'Pass 285'}
SHA_PREV = {'Pass 284': '72f1cf5a1', 'Pass 285': '01225fd51', 'Pass 289': '6cb0f8c99'}
IDS = ('empty', 'set', 'choose', 'refused', 'choose-cut', 'type-empty', 'type-typed', 'type-refused')
TESTS = {
    'empty': '‘draws a Repository row under a connected tracker: None chosen, Choose…, and the reason New issue is off’ and ‘draws no Repository row for GitHub, for a tracker that is not connected, or when no project is open’',
    'set': '‘a bound tracker shows its scope; Change… preselects it with Save off, and Remove unbinds with one write’',
    'choose': '‘chooses one repository from the list: Save is off until the pick changes, one bind write, then the row shows it with Change… and Remove’, ‘filters the list by what is typed’ and ‘one click is one bind: a second press while it is on its way sends nothing’',
    'refused': '‘a refused pick keeps the list open on the pick and says nothing changed’',
    'type-empty': '‘where the service cannot list, a text field takes owner/repo: Save is off while it is empty, and the helper says why’',
    'type-typed': '‘where the service cannot list, a text field takes owner/repo: Save is off while it is empty, and the helper says why’',
    'type-refused': '‘a refused typed scope keeps the text and says nothing changed’',
}
NEW = ' Pass 290 (app origin/main 129768f27).'
HIDE_ROW = ('<span class="mono" style="color:var(--t1)">group/app</span><span style="display:flex;gap:6px"><span class="ghost sm" role="button">'
            'Change…</span><span class="ghost sm" role="button">Remove</span></span></div><div class="menu"')
HIDE_ROW_NEW = '<span></span><span></span></div><div class="menu"'
HIDE_TYPED = '<span class="t3" style="font-size:12.5px">None chosen</span><span style="display:flex;gap:6px"></span></div><div role="group"'
HIDE_TYPED_NEW = '<span></span><span></span></div><div role="group"'
SAID = 'That scope is not part of this connection. Nothing changed.'
FOOT = ('<div style="display:flex;gap:6px;justify-content:flex-end;padding:6px 4px 2px"><span class="ghost sm" role="button">Cancel</span>'
        '<span class="btn sm" role="button">Save</span></div>')
ERR_OLD = '<div style="padding:2px 6px 4px"><span style="color:var(--red);font-size:12px">' + SAID + '</span></div>'
ERR_NEW = '<div style="padding:4px 4px 0"><span style="color:var(--red);font-size:12px" role="alert">' + SAID + '</span></div>'
EDITS = {}
for i in IDS:
    prev = PIN_PREV[i]
    pin_old = '%s (app origin/main %s).' % (prev, SHA_PREV[prev])
    if i == 'choose-cut':
        e = [('start', 'Planned. Not built. The choose frame', 'Planned. Built in app PR #2280 (TrackerRepository.tsx) but no test covers it, so it stays Planned until one does. The choose frame'),
             ('words', 'their own cut-short lists (“The list is cut short. One that is missing may still exist.”), here with the number.',
              'their own cut-short lists, in the build’s words (“The list is cut short. Filter to find one that is missing.”).'),
             ('line', 'Showing the first 100. Type to narrow the list.', 'The list is cut short. Filter to find one that is missing.'),
             ('tests', 'Nothing was run on a real tracker. ' + pin_old, 'Nothing was run on a real tracker. ' + pin_old + NEW)]
    else:
        e = [('label', '<span class="sbb-label">Planned</span>', '<span class="sbb-label">Beta</span>')]
        if i.startswith('type-'):
            e.append(('start', 'Planned. Not built. Today the service answers',
                      'Beta. Built in app PR #2280 (TrackerRepository.tsx), tested with a mock service that answers can_list false. Today the service answers'))
        else:
            e.append(('start', OLD_START, BUILT))
            e.append(('project', OLD_PROJ, NEW_PROJ))
        e.append(('tests', 'Nothing was run on a real tracker. ' + pin_old,
                  'The tests are TrackerRepository.test.tsx, ' + TESTS[i] + '.' + CAVEAT + ' ' + pin_old + NEW))
    if i in ('choose', 'refused', 'choose-cut'):
        e.append(('row', HIDE_ROW, HIDE_ROW_NEW))
    if i.startswith('type-'):
        e.append(('row', HIDE_TYPED, HIDE_TYPED_NEW))
    if i == 'refused':
        e.append(('refusal', FOOT + ERR_OLD, ERR_NEW + FOOT))
    EDITS[i] = tuple(e)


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
    print('Pass 290: ' + msg); sys.exit(1)


def main():
    page2 = rd(P2)
    spans = {}
    for i in IDS:
        m = re.search(r'<section id="issue-tracker-repository-%s">.*?</section>' % i, page2, re.S)
        if not m: fail('missing section issue-tracker-repository-' + i)
        spans[i] = m
    if all('Pass 290 (app origin/main' in spans[i].group(0) for i in IDS):
        print('Pass 290: already applied (engineer-designs-2.html %d bytes)' % len(page2.encode('utf-8'))); return
    out = page2
    for i in sorted(IDS, key=lambda k: -spans[k].start()):
        sec = spans[i].group(0)
        for name, old, new in EDITS[i]:
            if sec.count(old) != 1: fail('%s: %s %r expected once, found %d' % (i, name, old[:50], sec.count(old)))
            sec = sec.replace(old, new)
        out = out[:spans[i].start()] + sec + out[spans[i].end():]
    if bad(out) != bad(page2): fail('HTML balance changed')
    if dups(out) - dups(page2): fail('new duplicate ids')
    for p, name in ((P1, 'engineer-designs.html'), (PC, 'crew-designs.html')):
        print('%s %d (unchanged)' % (name, len(rd(p).encode('utf-8'))))
    print('engineer-designs-2.html %d -> %d' % (len(page2.encode('utf-8')), len(out.encode('utf-8'))))
    if DRY: print('dry run: nothing written'); return
    with open(P2, 'w', encoding='utf-8', newline='') as f: f.write(out)


main()
