#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 280: Link an issue, one tracker could not be read (Planned).

Adds ONE frame, t3gap-thread-link-issue-partial, to artifacts/engineer-designs-2.html,
right after s-x-general-desktop-path-hint, with page2.insert_section (section and
table-of-contents link). The stage is the stage of t3gap-thread-link-issue-picker on
page 1. Only the dialog body changes: two failed-tracker strips drawn like the strip
of issues-list-failed-github sit under the search field and above the rows, and the
rows that name GitLab or Linear as their tracker are dropped.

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
SID = 't3gap-thread-link-issue-partial'
AFTER = 's-x-general-desktop-path-hint'
SRC = 't3gap-thread-link-issue-picker'
STRIP_SRC = 'issues-list-failed-github'
PIN = 'Pass 280 (app origin/main 7d2727fcb)'
PIN_SENTENCE = ' ' + PIN + '.'
SIZE_ROOM = 40 * 1024

TITLE = 'Link an issue: one tracker could not be read'
CAPTION = (
    "Planned. When some trackers could not be read while others answered, the picker lists what came "
    "back and says which ones failed: one line per failed tracker under the search field and above the "
    "rows, \u201c{Tracker} can\u2019t be reached: {message}\u201d, the message being the core sentence as the "
    "service sends it (for example \u201cThe tracker did not answer.\u201d), in the same strip as the Issues "
    "list (issues-list-failed-github), with a quiet Retry that asks again with the same query. "
    "\u201cNo such issue\u201d and \u201cNothing found\u201d stay answers, not failures. When every tracker failed and "
    "nothing came back, the existing \u201cCan\u2019t read your trackers\u201d block is drawn instead "
    "(t3gap-thread-link-issue-error). Core is app PR #2246 (GET /api/issues/find?detail=1 answers failed "
    "as a list of tracker and message); the web does not draw it yet. Every name, number and label in "
    "the frame is a sample." + PIN_SENTENCE
)
STRIP_TMPL = (
    '<div class="banner" style="display:flex;justify-content:space-between;margin:%s;border-radius:10px" '
    'role="alert"><svg class="ic sm" aria-hidden="true" style="color:var(--red)"><use href="#i-alert"/></svg>'
    '<div style="flex:1;min-width:0"><b style="font-weight:500">%s can\u2019t be reached:</b> %s</div>'
    '<span class="ghost"><svg class="ic sm" aria-hidden="true"><use href="#i-refresh"/></svg>Retry</span></div>')
MSG = 'The tracker did not answer.'
STRIPS = (STRIP_TMPL % ('6px 0 0', 'GitLab', MSG)) + (STRIP_TMPL % ('4px 0 2px', 'Linear', MSG))

OLD_H2 = '<h2>Thread: link an issue<span class="sbb-label">Beta</span></h2>'
FIELD_END = '<span class="v">icon</span></div>'
ROWS_START = '<div style="padding-top:4px">'
OLD_STRIP = ('<div class="banner" style="display:flex;justify-content:space-between;margin:10px 0 4px;'
             'border-radius:10px" role="status"><svg class="ic sm" aria-hidden="true" style="color:var(--red)">'
             '<use href="#i-alert"/></svg><div style="flex:1;min-width:0"><b style="font-weight:500">GitHub '
             'can\u2019t be reached:</b>')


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


def build(page1):
    src = section_of(page1, SRC)
    strip = section_of(page1, STRIP_SRC)
    if strip.count(OLD_STRIP) != 1 or strip.count('<svg class="ic sm" aria-hidden="true"><use href="#i-refresh"/></svg>Retry</span></div>') != 1:
        missing('failed strip in %s' % STRIP_SRC, OLD_STRIP, strip.count(OLD_STRIP))
    for what, old in (('h2', OLD_H2), ('field end', FIELD_END), ('rows start', ROWS_START)):
        if src.count(old) != 1:
            missing('%s in %s' % (what, SRC), old, src.count(old))
    if not (src.index(FIELD_END) < src.index(ROWS_START)):
        missing('rows after field in %s' % SRC, 'field then rows', None)
    cap_old = src[src.index('</h2><p>') + 8:src.index('</p><div class="stage">')]
    s = src.replace(OLD_H2, '<h2>%s<span class="sbb-label">Planned</span></h2>' % TITLE, 1)
    s = s.replace('<p>%s</p>' % cap_old, '<p>%s</p>' % CAPTION, 1)
    s = s.replace(FIELD_END, FIELD_END + STRIPS, 1)
    # drop rows whose tracker is GitLab or Linear
    a = s.index(ROWS_START) + len(ROWS_START)
    b = s.index('</div><div class="acts"><span class="ghost">Cancel', a)
    rows = s[a:b]
    parts = re.split(r'(?=<div class="prr")', rows)
    keep = [p for p in parts if p and '<span class="mt"><span>GitHub</span>' in p]
    dropped = [p for p in parts if p and p not in keep]
    if not keep or not dropped or any(('GitLab' in p or 'Linear' in p) for p in keep):
        missing('rows in %s' % SRC, 'GitHub rows to keep and others to drop', (len(keep), len(dropped)))
    s = s[:a] + ''.join(keep) + s[b:]
    s = s.replace('<section id="%s">' % SRC, '<section id="%s">' % SID, 1)
    assert s.count('GitLab can\u2019t be reached:</b> ' + MSG) == 1 and s.count('Linear can\u2019t be reached:</b> ' + MSG) == 1
    assert s.count('role="alert"') == 2 and s.count(PIN) == 1 and s.count('>Retry<') == 2
    assert s.count(' id="') == 1 and imbalance(s) == (0, 0)
    return s


def main():
    page1, page2, crew = read_text(READ1), read_text(READ2), read_text(READC)
    n1, n2, nc = blen(page1), blen(page2), blen(crew)
    assert page2.startswith('<!doctype html>'), 'not page 2'
    assert imbalance(page2) == (0, 0) and dup_ids(page2) == set()
    if page2.count('<section id="%s">' % SID) == 1:
        sec = section_of(page2, SID)
        assert page2.count(PIN) >= 1 and sec.count(PIN) == 1
        assert page2.count('<a href="#%s">' % SID) == 1
        print('Pass 280: already applied (engineer-designs-2.html %d bytes)' % n2)
        return
    assert SID not in page1 and SID not in crew, SID
    if page2.count('<section id="%s">' % AFTER) != 1:
        missing('section %s on page 2' % AFTER, 'exactly once', page2.count('<section id="%s">' % AFTER))
    sec = build(page1)
    ids_before = re.findall(r'<section id="([^"]+)">', page2)
    out = p2mod.insert_section(page2, sec, after_id=AFTER, toc_title=TITLE)
    ids_after = re.findall(r'<section id="([^"]+)">', out)
    assert ids_after == ids_before[:ids_before.index(AFTER) + 1] + [SID] + ids_before[ids_before.index(AFTER) + 1:]
    assert imbalance(out) == (0, 0) and dup_ids(out) == set()
    assert dup_ids(out) == dup_ids(page2)
    assert out.count('<section') == out.count('</section>') == page2.count('<section') + 1
    n2a = blen(out)
    assert n2a < n2 + SIZE_ROOM, (n2, n2a)
    if not DRY:
        with open(READ2, 'w', encoding='utf-8', newline='') as f:
            f.write(out)
        assert read_text(READ2) == out
    assert read_text(READ1) == page1 and read_text(READC) == crew
    print('Pass 280: %s' % ('dry run, nothing written' if DRY else 'applied'))
    print('frame id: %s (after %s)' % (SID, AFTER))
    print('engineer-designs.html %d -> %d (unchanged)' % (n1, blen(read_text(READ1))))
    print('engineer-designs-2.html %d -> %d (+%d)' % (n2, n2a if not DRY else n2a, n2a - n2))
    print('crew-designs.html %d -> %d (unchanged)' % (nc, blen(read_text(READC))))


main()
