#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 306 (flip): s-x-keys-reset-narrow and s-x-keys-remove-narrow Planned -> Beta after the stage redraw (fix_engineer_pass_306.py).

Run fix_engineer_pass_306.py first. This rewrites the stale opening of each caption (built, real run, caveats) and flips the label.
--out-page1/--out-page2/--out-crew working copies; --dry-run; second run "already applied"; missing exact string exits 1, nothing written.
"""
import os, re, sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
MARK = 'Pass 306 flip'
CAVEAT = ('The run was on Linux Chromium (Ctrl key caps, the mock scenario); the frame keeps the desktop ⌘ caps. The frame draws rows about half the height of the real ones (the real rows are about 89 px tall), '
          'the heading as the wide frames draw it (the real page draws a Settings › Keybindings breadcrumb above a larger heading), a menu 102 px high (99 measured) and toasts about 319 px wide (about 338 measured): none of these was measured closely enough to match. ')
RESET_OLD = ('Planned, not built: Eng 1 builds it after this frame (issue #1122). Today the row’s More menu has one item, Copy id; no row carries a Custom marker, and the service’s rule (key, command, when, remove) says nothing about a default, '
             'so the page cannot yet tell a rebound rule from a default one (open question 1 in the audit note). Here a rebound rule is one whose key differs from its built-in key. '
             'The older Keybindings frames draw the pencil only; the app has the pencil and the More button, so these frames draw both and the older ones are left as they are. The same menu in a 640x720 window.')
RESET_NEW = ('Beta (real Chromium run at 640x720 by Eng 1: web/e2e/keybindings-narrow.spec.ts, ‘at 640 px the keybindings table scrolls inside its own box and the row menu stays inside the window’, app pull request #2297, '
             'which asserts the table box overflows and scrolls and the row menu stays inside the window; Reset to default and Remove shortcut themselves are built in app pull requests #1440, #1431 and #2180 and jsdom-tested in Keybindings.test.tsx, as in s-x-keys-reset-menu). '
             + CAVEAT + 'The same menu in a 640x720 window.')
REMOVE_OLD = ('Planned, kept Planned after app pull request #2180: the row, the Not set line, the Undo toast and the menu are built and jsdom-tested at the default width (s-x-keys-remove-done, s-x-keys-remove-menu), '
              'but no test covers this 640 px window, and nothing in #2180 touches its layout (the settings sidebar at 640 px, the table scrolling inside its own box, the toast placement), so it is not confirmed from the source; '
              'app pull request #2195 (read at 3dd2f4251) changes the Custom marker and the real Remove spec only, no layout or CSS, so the frame stays Planned. The lead approved Remove shortcut for the beta (R8 removeKeybinding).')
REMOVE_NEW = ('Beta (real Chromium run at 640x720 by Eng 1: web/e2e/keybindings-narrow.spec.ts, ‘at 640 px the keybindings table scrolls inside its own box and the row menu stays inside the window’, app pull request #2297, asserts the layout and the menu; '
              'the Not set row and the two toasts are from the screenshot Eng 1 captured after Remove shortcut, not from an assertion; Remove shortcut itself is jsdom-tested at the default width, app pull request #2180, Keybindings.test.tsx: '
              '‘removes a built-in key with one save, no confirm, and a toast with Undo’). The lead approved Remove shortcut for the beta (R8 removeKeybinding). ' + CAVEAT)
FRAMES = {'s-x-keys-reset-narrow': (1, RESET_OLD, RESET_NEW), 's-x-keys-remove-narrow': (2, REMOVE_OLD, REMOVE_NEW)}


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


def fail(msg):
    print('Pass 306 flip: ' + msg); sys.exit(1)


def edit(page, pg):
    out = page
    for i, (p, old, new) in FRAMES.items():
        if p != pg: continue
        m = re.search(r'<section id="%s">.*?</section>' % i, out, re.S)
        if not m: fail('missing ' + i)
        sec = m.group(0)
        if ' (Planned)<span class="sbb-label">' in sec:  # the h2 title carries the same suffix
            sec = sec.replace(' (Planned)<span class="sbb-label">', '<span class="sbb-label">', 1)
            out = out[:m.start()] + sec + out[m.end():]
            m = re.search(r'<section id="%s">.*?</section>' % i, out, re.S)
        if '<span class="sbb-label">Beta</span>' in sec: continue
        if sec.count(old) != 1: fail(i + ': stale opening expected once')
        if sec.count('<span class="sbb-label">Planned</span>') != 1: fail(i + ': label')
        sec = sec.replace(old, new).replace('<span class="sbb-label">Planned</span>', '<span class="sbb-label">Beta</span>')
        out = out[:m.start()] + sec + out[m.end():]
        out = re.sub(r'(<a href="#%s">[^<]*?) \(Planned\)(</a>)' % re.escape(i), r'\1\2', out)
    return out


def main():
    p1, p2 = rd(P1), rd(P2)
    n1, n2 = edit(p1, 1), edit(p2, 2)
    if n1 == p1 and n2 == p2: print('Pass 306 flip: already applied'); return
    if bad(n1) != bad(p1) or bad(n2) != bad(p2): fail('HTML balance changed')
    if len(n1.encode('utf-8')) >= 16600000: fail('page 1 over the size guard')
    print('engineer-designs.html %d -> %d; engineer-designs-2.html %d -> %d; crew unchanged %d' % (len(p1.encode()), len(n1.encode()), len(p2.encode()), len(n2.encode()), len(rd(PC).encode())))
    if DRY: print('dry run: nothing written'); return
    for p, t in ((P1, n1), (P2, n2)):
        with open(p, 'w', encoding='utf-8', newline='') as f: f.write(t)


main()
