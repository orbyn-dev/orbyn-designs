#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 307: issues-linear-list-narrow redrawn to the built phone row and flipped Planned -> Beta (app PR #2298).

Edits ONLY the section issues-linear-list-narrow in artifacts/engineer-designs.html. Built phone row (issues.css under 760 px, IssueRows.tsx):
the title alone, the line under it "KEY · Linear · opened by X[ · closed N days ago]", the state as glyph + word + the tracker's own state name,
the age at the end; no labels (the labels column is hidden under 760 px). The stage had the key before the title and a label pill beside
the state. --out-page1/--out-page2/--out-crew working copies; --dry-run; second run "already applied"; missing exact string exits 1.
"""
import os, re, sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 307 (app origin/main e5f0fb883).'
SUB_STYLE = 'font-size:12px;display:block;max-width:100%;overflow:hidden;white-space:nowrap;text-overflow:ellipsis'
ROW_RE = re.compile(
    r'<div class="prow"><b style="font-weight:500"><span class="t3" style="font-weight:400;margin-right:6px">([^<]+)</span>([^<]+)</b>'
    r'<span class="t3" style="' + re.escape(SUB_STYLE) + r'">([^<]+)</span>'
    r'<span style="display:flex;gap:6px;align-items:center"><span class="pillx">([^<]+)</span>'
    r'<span class="pillx"[^>]*><i[^>]*></i>[^<]+</span><span class="t3" style="font-size:12px;margin-left:auto">([^<]+)</span></span></div>')
CAPTION = ('Beta (jsdom-tested; app pull request #2298, TrackerRows.test.tsx: ‘draws Linear rows on a phone: the state word, Linear\'s own state name and the label’; '
           'IssuesPage.test.tsx: ‘keeps one column on a phone and moves the tracker and filters into one Filters sheet’, viewport 390 px). '
           'Nothing was run in a browser, and jsdom loads no CSS: the test asserts “ORB-87 · Linear · opened by riley”, the state cell “Open · In Progress” and the label “design” in the page, '
           'while issues.css hides the labels column under 760 px, so the phone shows no label and the frame draws none. '
           'On a phone the tracker joins the filters in one sheet. Each row is the title, the line under it with the key, the tracker and who opened it (and “closed N days ago” on a closed one), '
           'the state (the glyph, the word and, after it, Linear’s own state name) and the age at the end. '
           'Service built and tested (crates/orbyn-core/src/issues/linear.rs, linear_tests.rs: a_list_maps_fields_states_labels_and_assignee; docs/issues.md, “Linear as built”) against a local fake server: '
           'no real Linear was contacted. Every name, number and label in the frame is a sample. ' + PIN)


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
    print('Pass 307: ' + msg); sys.exit(1)


def row(m):
    key, title, sub, state, age = m.groups()
    glyph = 'i-ok' if state.startswith('Closed') else 'i-rec'
    return ('<div class="prow"><b style="font-weight:500">' + title + '</b><span class="t3" style="' + SUB_STYLE + '">' + key + ' · ' + sub + '</span>'
            '<span style="display:flex;gap:6px;align-items:center"><span style="display:inline-flex;align-items:center;gap:6px;white-space:nowrap">'
            '<svg class="ic sm" aria-hidden="true"><use href="#' + glyph + '"/></svg> ' + state + '</span>'
            '<span class="t3" style="font-size:12px;margin-left:auto">' + age + '</span></span></div>')


def main():
    page = rd(P1)
    m = re.search(r'<section id="issues-linear-list-narrow">.*?</section>', page, re.S)
    if not m: fail('missing section')
    sec = m.group(0)
    if PIN in sec:
        print('Pass 307: already applied (engineer-designs.html %d bytes)' % len(page.encode('utf-8'))); return
    rows = ROW_RE.findall(sec)
    if len(rows) != 3: fail('expected 3 phone rows, found %d' % len(rows))
    sec = ROW_RE.sub(row, sec)
    if sec.count('<span class="sbb-label">Planned</span>') != 1: fail('label expected once')
    sec = sec.replace('<span class="sbb-label">Planned</span>', '<span class="sbb-label">Beta</span>')
    cm = re.search(r'(</h2>\s*<p[^>]*>)(.*?)(</p>)', sec, re.S)
    if not cm: fail('caption paragraph')
    sec = sec[:cm.start(2)] + CAPTION + sec[cm.end(2):]
    out = page[:m.start()] + sec + page[m.end():]
    out = re.sub(r'(<a href="#issues-linear-list-narrow">[^<]*?) \(Planned\)(</a>)', r'\1\2', out)
    if bad(out) != bad(page): fail('HTML balance changed')
    if dups(out) - dups(page): fail('new duplicate ids')
    if len(out.encode('utf-8')) >= 16600000: fail('page 1 over the size guard')
    print('engineer-designs-2.html %d, crew-designs.html %d (unchanged)' % (len(rd(P2).encode()), len(rd(PC).encode())))
    print('engineer-designs.html %d -> %d' % (len(page.encode('utf-8')), len(out.encode('utf-8'))))
    if DRY: print('dry run: nothing written'); return
    with open(P1, 'w', encoding='utf-8', newline='') as f: f.write(out)


main()
