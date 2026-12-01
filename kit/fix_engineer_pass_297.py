#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 297: Settings > Keybindings Reset to default (app PR #1440 web, #1431 service) Planned -> Beta, five frames.

Edits ONLY artifacts/engineer-designs.html, sections s-x-keys-reset-menu/-menu-default/-done/-undone/-clash:
label, title suffix, caption start (built, tests named, jsdom-only caveat, pin), and in -menu-default the built
Remove shortcut item between Copy id and the off Reset to default (tip moved down one 30 px item).
s-x-keys-reset-narrow and s-x-keys-remove-narrow stay Planned (no test at 640 px).
--out-page1/--out-page2/--out-crew use working copies; --dry-run writes nothing; a second run prints "already applied";
a missing exact string prints which and exits 1 with nothing written.
"""
import os, re, sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 297 (app origin/main d237f2b0a).'
OLD_START = ('Planned, not built: Eng 1 builds it after this frame (issue #1122). Today the row’s More menu has one item, Copy id; '
             'no row carries a Custom marker, and the service’s rule (key, command, when, remove) says nothing about a default, '
             'so the page cannot yet tell a rebound rule from a default one (open question 1 in the audit note). Here a rebound rule is')
T = 'Keybindings.test.tsx '
BUILT = ('Beta (jsdom-tested; app pull requests #1440 web and #1431 service, issue #1122; %s). The row’s More menu, the Custom marker, '
         'Reset to default, its toast with Undo and the clash banner are built. Nothing was run in a browser. Here a rebound rule is')
TESTS = {
    's-x-keys-reset-menu': T + '‘marks only a rule that differs from its built-in with a Custom chip’ and ‘offers Reset to default with the built-in key only on a changed rule’',
    's-x-keys-reset-menu-default': T + '‘offers Reset to default with the built-in key only on a changed rule’ (the item is off with the title “Already the default” on an unchanged rule)',
    's-x-keys-reset-done': T + '‘resets a changed rule to its built-in key at once and offers Undo in a toast’',
    's-x-keys-reset-undone': T + '‘undoes a reset with one save of the rule’s previous key’',
    's-x-keys-reset-clash': T + '‘shows a reset’s clash in the amber banner and caps, and Undo clears it’',
}
OLD_MENU = ('<div class="mi" role="menuitem" tabindex="0">Copy id</div><div class="mi" role="menuitem" aria-disabled="true" '
            'title="Already the default" style="opacity:.45">Reset to default</div></div><div class="tip" role="tooltip" '
            'style="left:740px;top:287px">Already the default</div>')
NEW_MENU = ('<div class="mi" role="menuitem" tabindex="0">Copy id</div><div class="mi" role="menuitem" tabindex="0">Remove shortcut</div>'
            '<div class="mi" role="menuitem" aria-disabled="true" title="Already the default" style="opacity:.45">Reset to default</div></div>'
            '<div class="tip" role="tooltip" style="left:740px;top:317px">Already the default</div>')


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
    print('Pass 297: ' + msg); sys.exit(1)


def main():
    page1 = rd(P1)
    spans = {}
    for i in TESTS:
        m = re.search(r'<section id="%s">.*?</section>' % i, page1, re.S)
        if not m: fail('missing section ' + i)
        spans[i] = m
    if all('Pass 297 (app origin/main' in spans[i].group(0) for i in TESTS):
        print('Pass 297: already applied (engineer-designs.html %d bytes)' % len(page1.encode('utf-8'))); return
    out = page1
    for i in sorted(TESTS, key=lambda k: -spans[k].start()):
        sec = spans[i].group(0)
        edits = [('label', '<span class="sbb-label">Planned</span>', '<span class="sbb-label">Beta</span>'),
                 ('title', ' (Planned)<span class="sbb-label">', '<span class="sbb-label">'),
                 ('caption', OLD_START, BUILT % TESTS[i] + OLD_START.split('Here a rebound rule is')[1]),
                 ('pin', 'issue #1122, #1251). Not seen in a running app: read from the code.',
                  'issue #1122, #1251). ' + PIN + ' Not seen in a running app: read from the code and the jsdom tests.')]
        if i == 's-x-keys-reset-menu-default': edits.append(('menu', OLD_MENU, NEW_MENU))
        for name, old, new in edits:
            if sec.count(old) != 1: fail('%s: %s expected once, found %d' % (i, name, sec.count(old)))
            sec = sec.replace(old, new)
        out = out[:spans[i].start()] + sec + out[spans[i].end():]
    for i in TESTS:  # the page-1 TOC link text carries the same '(Planned)' suffix
        m = re.search(r'(<a href="#%s">[^<]*?) \(Planned\)(</a>)' % i, out)
        if not m: fail('TOC link for %s not found with (Planned)' % i)
        out = out[:m.start()] + m.group(1) + m.group(2) + out[m.end():]
    if bad(out) != bad(page1): fail('HTML balance changed')
    if dups(out) - dups(page1): fail('new duplicate ids')
    if len(out.encode('utf-8')) >= 16600000: fail('page 1 over the size guard')
    for p, name in ((P2, 'engineer-designs-2.html'), (PC, 'crew-designs.html')):
        print('%s %d (unchanged)' % (name, len(rd(p).encode('utf-8'))))
    print('engineer-designs.html %d -> %d' % (len(page1.encode('utf-8')), len(out.encode('utf-8'))))
    if DRY: print('dry run: nothing written'); return
    with open(P1, 'w', encoding='utf-8', newline='') as f: f.write(out)


main()
