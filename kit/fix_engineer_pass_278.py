#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 278: crew-board-reassign-menu lists every installed engine.

App pull request #2223 (app origin/main 1fecc76e6). The "Start on <engine>"
items are now every INSTALLED engine the service reports (the composer picker's
list), minus the card's own, not only the engines the board has chips for. The
card is on codex, so the open menu gains "Start on claude" directly above
"Start on opencode" (web reassign.test.tsx "offers every installed engine the
service lists, routed or not, and none that is not installed" and "stays
unreachable only when the service lists no other installed engine").

Only artifacts/crew-designs.html, section crew-board-reassign-menu, is written.
Page 1 and page 2 are read only and must stay byte-identical. --out-page1 PATH,
--out-page2 PATH and --out-crew PATH use those working copies. --dry-run writes
nothing. A second run prints "already applied". A missing exact string prints
the caption and exits 1 with nothing written.
"""
import os
import re
import sys
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ARTIFACTS = os.path.join(ROOT, 'artifacts')
SID = 'crew-board-reassign-menu'
PIN = 'Pass 278 (app origin/main 1fecc76e6)'
PIN_SENTENCE = ' ' + PIN + '.'

ITEM_OPENCODE = '<div class="it" role="menuitem"><div><b>Start on opencode</b></div></div>'
ITEM_CLAUDE = '<div class="it" role="menuitem"><div><b>Start on claude</b></div></div>'

OLD_LIST = ('then one “Start on &lt;engine&gt;” for each engine the board’s chips name other than the '
            'card’s own (the card is on codex, so only “Start on opencode”; the test asserts there is '
            'no “Start on codex”)')
NEW_LIST = ('then one “Start on &lt;engine&gt;” for each installed engine the service reports (the '
            'composer picker’s list, routed or not) other than the card’s own (the card is on codex, '
            'so “Start on claude” and “Start on opencode”; the tests assert no “Start on codex” and '
            'none for an engine that is not installed, here gemini)')
OLD_NONE = 'with no other engine on the board it says “No other engine is listed” (in the code, not asserted)'
NEW_NONE = 'with no other installed engine it says “No other engine is listed” (asserted)'
OLD_PRS = 'app pull requests #2174 and #2176'
NEW_PRS = 'app pull requests #2174, #2176 and #2223'
OLD_T1 = '‘offers the other engines on a task that could not start, and sends nothing before the confirm’'
NEW_T1 = (OLD_T1 + ', ‘offers every installed engine the service lists, routed or not, and none that is '
          'not installed’ and ‘stays unreachable only when the service lists no other installed engine’')


def arg(name):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else None


DRY = '--dry-run' in sys.argv
P1 = os.path.abspath(arg('--out-page1')) if arg('--out-page1') else os.path.join(ARTIFACTS, 'engineer-designs.html')
P2 = os.path.abspath(arg('--out-page2')) if arg('--out-page2') else os.path.join(ARTIFACTS, 'engineer-designs-2.html')
CREW = os.path.abspath(arg('--out-crew')) if arg('--out-crew') else os.path.join(ARTIFACTS, 'crew-designs.html')


def read(path):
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


def strip(s):
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', s)).strip()


def fail(cap, what, wanted, found):
    print('missing exact string in section %s: %s' % (SID, what))
    print('wanted: %s' % (wanted,))
    print('found: %s' % (found,))
    print('caption: %s' % cap)
    sys.exit(1)


def main():
    p1, p2, text = read(P1), read(P2), read(CREW)
    n1, n2, before = blen(p1), blen(p2), blen(text)
    m = '<section id="%s">' % SID
    if text.count(m) != 1:
        print('section %s not found exactly once' % SID)
        sys.exit(1)
    a = text.index(m)
    b = text.index('</section>', a) + len('</section>')
    sec = text[a:b]
    cap = sec[sec.index('</h2><p>') + len('</h2><p>'):sec.index('</p><div class="stage">')]
    if PIN in cap:
        assert text.count(PIN) == 1 and sec.count(ITEM_CLAUDE) == 1 and cap.endswith(PIN_SENTENCE)
        assert NEW_LIST in cap and NEW_NONE in cap and NEW_PRS in cap and NEW_T1 in cap
        print('Pass 278: already applied (crew-designs.html %d bytes)' % before)
        return
    for what, old in (('menu item', ITEM_OPENCODE), ('engine list clause', OLD_LIST),
                      ('no other engine clause', OLD_NONE), ('pull requests', OLD_PRS),
                      ('first test name', OLD_T1)):
        n = sec.count(old)
        if n != 1:
            fail(cap, what, old, n)
    assert sec.count('Start on claude') == 0 and cap.endswith('.')
    new_cap = (cap.replace(OLD_LIST, NEW_LIST, 1).replace(OLD_NONE, NEW_NONE, 1)
               .replace(OLD_PRS, NEW_PRS, 1).replace(OLD_T1, NEW_T1, 1)) + PIN_SENTENCE
    new_sec = sec.replace('<p>%s</p>' % cap, '<p>%s</p>' % new_cap, 1)
    new_sec = new_sec.replace(ITEM_OPENCODE, ITEM_CLAUDE + ITEM_OPENCODE, 1)
    out = text[:a] + new_sec + text[b:]
    assert new_sec.count(ITEM_CLAUDE + ITEM_OPENCODE) == 1 and new_sec.count('Start on opencode') == 2
    assert new_sec.count('Start on claude') == 2 and out.count(PIN) == 1
    assert out.count('<section') == text.count('<section') and out.count('</section>') == text.count('</section>')
    assert imbalance(new_sec) == imbalance(sec) and dup_ids(out) == dup_ids(text)
    assert out[:a] == text[:a] and out[a + len(new_sec):] == text[b:]
    after = blen(out)
    if not DRY:
        with open(CREW, 'w', encoding='utf-8', newline='') as f:
            f.write(out)
        assert read(CREW) == out
    assert read(P1) == p1 and read(P2) == p2
    print('Pass 278: %s' % ('dry run, nothing written' if DRY else 'applied'))
    print('engineer-designs.html %d -> %d (unchanged)' % (n1, blen(read(P1))))
    print('engineer-designs-2.html %d -> %d (unchanged)' % (n2, blen(read(P2))))
    print('crew-designs.html %d -> %d (+%d)' % (before, after if not DRY else after, after - before))
    print('new caption: %s' % strip(new_cap))


main()
