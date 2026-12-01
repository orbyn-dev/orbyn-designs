#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 283: Issues, New issue with and without a stored repository scope (Planned).

Adds TWO frames to artifacts/engineer-designs-2.html, in order after
t3gap-thread-link-issue-partial, each with page2.insert_section (section and
table-of-contents link): issue-write-new-no-scope and issue-write-new-with-scope.
The stage is the stage of issue-write-new on page 1 (the Issues list) without its
New issue dialog, so the list shows. The tracker is GitLab (group/app) in both.
In the first frame the New issue button is drawn dimmed and not clickable with one
quiet line under the page bar; in the second it is the normal button.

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
AFTER = 't3gap-thread-link-issue-partial'
SRC = 'issue-write-new'
SID1 = 'issue-write-new-no-scope'
SID2 = 'issue-write-new-with-scope'
PIN = 'Pass 283 (app origin/main 72f1cf5a1)'
PIN_SENTENCE = ' ' + PIN + '.'
SIZE_ROOM = 40 * 1024

TITLE1 = 'Issues: New issue, no repository chosen'
TITLE2 = 'Issues: New issue, repository chosen'
CAPTION1 = (
    "Planned. Not built: today the New issue button is simply absent when no connected tracker has a stored "
    "scope (IssueCreate.tsx NewIssue returns nothing; a person who connected GitLab or Forgejo sees no button "
    "and no reason). Lead ruling: say it. The button stays in its place, dimmed and not clickable, with one "
    "quiet line under the page bar that names where to fix it. GitHub is not affected: its scope comes from the "
    "project\u2019s remote. Nothing here is a tracker error, so no red and no alert role. The line points at the "
    "Repository row of Settings \u203a Source control \u203a Issue trackers (issue-tracker-repository-empty, -set, "
    "-choose, -refused), which is not built yet either; Engineering 1 builds that row first, then this state. "
    "Every name and label in the frame is a sample. Nothing was run on a real tracker." + PIN_SENTENCE
)
CAPTION2 = (
    "Planned. The connected-with-scope state of the same page: a tracker is connected and has a stored scope "
    "(group/app), so New issue is the normal button and opens the create dialog as drawn in "
    "issue-write-new-template. This is today\u2019s built behaviour for a tracker with a scope; the frame is "
    "Planned only because it sits beside the unbuilt no-scope state above. Every name and label in the frame is "
    "a sample. Nothing was run on a real tracker." + PIN_SENTENCE
)
LINE = ('<div class="t3" style="font-size:12px;padding:0 20px 10px;margin-top:-8px">'
        'Choose a repository in Settings \u203a Source control to create issues here.</div>')

OLD_H2 = '<h2>Issue: new issue<span class="sbb-label">Beta</span></h2>'
OLD_BTN = '<span class="btn" role="button"><svg class="ic sm" aria-hidden="true"><use href="#i-plus"/></svg>New issue</span>'
DIS_BTN = ('<span class="btn dis" role="button" aria-disabled="true"><svg class="ic sm" aria-hidden="true">'
           '<use href="#i-plus"/></svg>New issue</span>')
SCRIM_START = '<div class="scrim"><div class="dlg" style="width:560px"><h4>New issue</h4>'
SCRIM_END = '<span class="btn dis">Create issue</span></div></div></div>'
BAR_END = '</div></div><div class="tbx">'
OLD_TRK = ' \u00b7 GitHub \u00b7 '
NEW_TRK = ' \u00b7 GitLab \u00b7 group/app \u00b7 '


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


def build(page1, sid, title, caption, scoped):
    src = section_of(page1, SRC)
    for what, old, n in (('h2', OLD_H2, 1), ('New issue button', OLD_BTN, 1), ('dialog start', SCRIM_START, 1),
                         ('dialog end', SCRIM_END, 1), ('page bar end', SCRIM_END + '</div></div><div class="tbx">', 1),
                         ('tracker line', OLD_TRK, 5)):
        if src.count(old) != n:
            missing('%s in %s' % (what, SRC), old, '%d (wanted %d)' % (src.count(old), n))
    cap_old = src[src.index('</h2><p>') + 8:src.index('</p><div class="stage">')]
    s = src.replace(OLD_H2, '<h2>%s<span class="sbb-label">Planned</span></h2>' % title, 1)
    s = s.replace('<p>%s</p>' % cap_old, '<p>%s</p>' % caption, 1)
    a = s.index(SCRIM_START)
    b = s.index(SCRIM_END) + len(SCRIM_END)
    s = s[:a] + s[b:]
    s = s.replace(OLD_TRK, NEW_TRK)
    if not scoped:
        s = s.replace(OLD_BTN, DIS_BTN, 1)
        assert s.count('</div></div><div class="tbx">') == 1
        s = s.replace('</div></div><div class="tbx">', '</div></div>' + LINE + '<div class="tbx">', 1)
    s = s.replace('<section id="%s">' % SRC, '<section id="%s">' % sid, 1)
    assert s.count(PIN) == 1 and s.count(' id="') == 1 and imbalance(s) == (0, 0)
    assert s.count('class="dlg"') == 0 and s.count('class="scrim"') == 0
    assert s.count(' \u00b7 GitLab \u00b7 group/app \u00b7 ') == 5 and 'GitHub' not in s[s.index('<div class="stage">'):]
    assert s.count('All trackers') == 1 and s.count('role="alert"') == 0
    if scoped:
        assert s.count('aria-disabled') == 0 and s.count('class="btn dis"') == 0 and LINE not in s
        assert s.count(OLD_BTN) == 1
    else:
        assert s.count('class="btn dis" role="button" aria-disabled="true"') == 1 and s.count(LINE) == 1
        assert s.index(LINE) < s.index('<div class="tbx">')
    return s


def done_check(page2):
    for sid in (SID1, SID2):
        sec = section_of(page2, sid)
        assert sec.count(PIN) == 1, sid
        assert page2.count('<a href="#%s">' % sid) == 1, sid
    assert page2.count(PIN) == 2


def main():
    page1, page2, crew = read_text(READ1), read_text(READ2), read_text(READC)
    n1, n2, nc = blen(page1), blen(page2), blen(crew)
    assert page2.startswith('<!doctype html>'), 'not page 2'
    assert imbalance(page2) == (0, 0) and dup_ids(page2) == set()
    have = [page2.count('<section id="%s">' % s) for s in (SID1, SID2)]
    if have == [1, 1]:
        done_check(page2)
        print('Pass 283: already applied (engineer-designs-2.html %d bytes)' % n2)
        return
    if have != [0, 0]:
        missing('both frames or neither on page 2', [0, 0], have)
    assert SID1 not in page1 and SID2 not in page1 and SID1 not in crew and SID2 not in crew
    if page2.count('<section id="%s">' % AFTER) != 1:
        missing('section %s on page 2' % AFTER, 'exactly once', page2.count('<section id="%s">' % AFTER))
    sec1 = build(page1, SID1, TITLE1, CAPTION1, False)
    sec2 = build(page1, SID2, TITLE2, CAPTION2, True)
    ids_before = re.findall(r'<section id="([^"]+)">', page2)
    out = p2mod.insert_section(page2, sec1, after_id=AFTER, toc_title=TITLE1)
    out = p2mod.insert_section(out, sec2, after_id=SID1, toc_title=TITLE2)
    ids_after = re.findall(r'<section id="([^"]+)">', out)
    k = ids_before.index(AFTER) + 1
    assert ids_after == ids_before[:k] + [SID1, SID2] + ids_before[k:]
    assert imbalance(out) == (0, 0) and dup_ids(out) == set() == dup_ids(page2)
    assert out.count('<section') == out.count('</section>') == page2.count('<section') + 2
    assert out.count(SID1) == 2 and out.count(SID2) == 2  # section id + one toc link each
    done_check(out)
    n2a = blen(out)
    assert n2a < n2 + SIZE_ROOM, (n2, n2a)
    if not DRY:
        with open(READ2, 'w', encoding='utf-8', newline='') as f:
            f.write(out)
        assert read_text(READ2) == out
    assert read_text(READ1) == page1 and read_text(READC) == crew
    print('Pass 283: %s' % ('dry run, nothing written' if DRY else 'applied'))
    print('frame ids: %s, %s (after %s)' % (SID1, SID2, AFTER))
    print('engineer-designs.html %d -> %d (unchanged)' % (n1, blen(read_text(READ1))))
    print('engineer-designs-2.html %d -> %d (+%d)' % (n2, n2a, n2a - n2))
    print('crew-designs.html %d -> %d (unchanged)' % (nc, blen(read_text(READC))))


main()
