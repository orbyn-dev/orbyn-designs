#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 277: Settings · General on Windows when the command is not on PATH.

App pull request #2241 (app origin/main 1fecc76e6). Adds ONE frame,
s-x-general-desktop-path-hint, to artifacts/engineer-designs-2.html, right after
s-x-keys-remove-narrow, with page2.insert_section (section and table-of-contents
link). The stage is the stage of s-x-general-desktop on page 1 with Windows chrome
copied from page 1 section acct-settings-signed-in-windows (app class
"app uni has-side win wn-set" and its winc window-controls block after .tb).
Only the command row changes, the Accessibility and Screen Recording rows and
the macOS-only banner under them are dropped.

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
SID = 's-x-general-desktop-path-hint'
AFTER = 's-x-keys-remove-narrow'
SRC = 's-x-general-desktop'
WIN = 'acct-settings-signed-in-windows'
PIN = 'Pass 277 (app origin/main 1fecc76e6)'
PIN_SENTENCE = ' ' + PIN + '.'
SIZE_ROOM = 40 * 1024

TITLE = 'Settings · General: desktop app, command line tool not on PATH'
CAPTION = (
    "Beta: built in the app (app PR #2241). Shown on Windows only, when the command is installed "
    "but its folder is not on PATH: the line sits under 'Installed at …' in the same grey, the "
    "folder is the real folder, and the row keeps its one Remove button. macOS never shows the line "
    "(an app started from Finder does not know the terminal's PATH), and it is hidden when the "
    "folder is on PATH or the command is not installed. Not run on real Windows." + PIN_SENTENCE
)
LINE1 = r'Installed at C:\Users\sam\AppData\Local\Orbyn\bin\orbyn.exe.'
LINE2 = (r"C:\Users\sam\AppData\Local\Orbyn\bin isn't on your PATH yet, so a new terminal "
         r"won't find orbyn. Add it to PATH, then open a new terminal.")
NEW_CMD_ROW = ('<div class="srow"><div class="lab2"><b>Command line tool</b><small>%s</small>'
               '<small>%s</small></div><span class="btn">Remove</span></div>' % (LINE1, LINE2))

OLD_APP = '<div class="app uni has-side" style="height:784px">'
NEW_APP = '<div class="app uni has-side win wn-set" style="height:784px">'
OLD_H2 = '<h2>Settings · General: desktop app</h2>'
OLD_CMD_ROW = ('<div class="srow"><div class="lab2"><b>Command line tool</b>'
               '<small>Not installed. Installs orbyn into /usr/local/bin.</small></div>'
               '<span class="btn">Install</span></div>')
OLD_PERMS_START = '<div class="srow"><div class="lab2"><b>Accessibility</b>'
OLD_PERMS_END = ('<div class="banner " style="margin:10px 0"><svg class="ic sm"><use href="#i-info"/></svg>'
                 '<div>macOS asks once, when a thread needs one. Changes in System Settings can need '
                 'the app to restart.</div></div>')
EBODY = '<div class="ebody"'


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
    win = section_of(page1, WIN)
    wm = re.search(r'<div class="winc" aria-label="Window controls">.*?</div>(?=<div class="ebody")', win, re.S)
    if not wm or win.count('class="winc"') != 1:
        missing('winc block in %s' % WIN, 'one winc before ebody', win.count('class="winc"'))
    winc = wm.group(0)
    if '<div class="app uni has-side win wn-set"' not in win:
        missing('app class in %s' % WIN, 'win wn-set', None)
    for what, old in (('app', OLD_APP), ('h2', OLD_H2), ('command row', OLD_CMD_ROW),
                      ('permission rows start', OLD_PERMS_START), ('banner', OLD_PERMS_END),
                      ('ebody', EBODY)):
        if src.count(old) != 1:
            missing('%s in %s' % (what, SRC), old, src.count(old))
    cap_old = src[src.index('</h2><p>') + 8:src.index('</p><div class="stage">')]
    s = src.replace(OLD_APP, NEW_APP, 1)
    s = s.replace(OLD_H2, '<h2>%s<span class="sbb-label">Beta</span></h2>' % TITLE, 1)
    s = s.replace('<p>%s</p>' % cap_old, '<p>%s</p>' % CAPTION, 1)
    s = s.replace(EBODY, winc + EBODY, 1)
    a = s.index(OLD_PERMS_START)
    b = s.index(OLD_PERMS_END) + len(OLD_PERMS_END)
    s = s[:a] + s[b:]
    s = s.replace(OLD_CMD_ROW, NEW_CMD_ROW, 1)
    s = s.replace('<section id="%s">' % SRC, '<section id="%s">' % SID, 1)
    for gone in ('Accessibility', 'Screen Recording', 'System Settings', 'Install<', '/usr/local/bin'):
        assert gone not in s, gone
    assert s.count(PIN) == 1 and 'lights' in s and s.count('class="winc"') == 1
    assert 'Desktop app · applies to this computer' in s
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
        print('Pass 277: already applied (engineer-designs-2.html %d bytes)' % n2)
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
    print('Pass 277: %s' % ('dry run, nothing written' if DRY else 'applied'))
    print('frame id: %s (after %s)' % (SID, AFTER))
    print('engineer-designs.html %d -> %d (unchanged)' % (n1, blen(read_text(READ1))))
    print('engineer-designs-2.html %d -> %d (+%d)' % (n2, n2a if not DRY else n2a, n2a - n2))
    print('crew-designs.html %d -> %d (unchanged)' % (nc, blen(read_text(READC))))


main()
