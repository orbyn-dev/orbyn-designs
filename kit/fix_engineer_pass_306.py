#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 306: the stages of the two narrow Keybindings frames are redrawn to what the real page draws at 640x720 (Eng 1, real Chromium).

Edits ONLY the stage and the first caption paragraph of:
- artifacts/engineer-designs.html   s-x-keys-reset-narrow  (stage built from s-x-keys-reset-menu)
- artifacts/engineer-designs-2.html s-x-keys-remove-narrow (stage built from s-x-keys-remove-done)
The app sidebar is hidden (collapsed shell), the settings sidebar stays open (260 px), the content column is 324 px wide, the table is
532 px wide (tracks 150 120 150 72) inside a clipping box and is drawn at scrollLeft 0 (Shortcut cut at the box edge, actions column off to the right).
The old sn-narrow row of names is removed. Labels stay as they are. --out-page1/--out-page2/--out-crew working copies; --dry-run;
a second run says "already applied"; a missing exact string exits 1 with nothing written.
"""
import os, re, sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 306 (app origin/main 1f4748a93).'
MENU_TOP = 319  # menu y measured by Eng 1 (x=472, w=158, h=99)
RUN = ('Real run by Eng 1 (web/e2e/keybindings-narrow.spec.ts: ‘at 640 px the keybindings table scrolls inside its own box and the row menu stays inside the window’, '
       'real Chromium at 640x720, app pull request #2297; screenshot output/frame-evidence/s-x-keys-reset-narrow.png in the app workspace).')
LAYOUT = ('The app’s left bar is hidden at 640 px (the title bar keeps only the sidebar toggle, Back and Forward) and the settings sidebar stays open on the left, about 260 px wide. '
          'The content column starts at x=288 and is 324 px wide (to x=612). The table does not fit: it is 532 px wide (Action 150 px, When 120 px, Shortcut 150 px, the pencil and More column 72 px) '
          'and scrolls sideways inside its own box (kb-scroll, overflow-x: auto), not the page. The frame shows it at scroll 0: Action, When and the start of Shortcut are visible, the Shortcut key caps are cut off at the box edge and the pencil and More column is off to the right. ')
NOTE = '⌘W is reserved: it never closes the window.'

OLD_RESET = ('The same menu in a 640 px window: the left bar is folded and the settings list is the row of names under the search field. '
             'The table keeps the page’s own track widths (Action and When keep a minimum, Shortcut 150 px, last column 72 px), so it fits at this width; '
             'narrower than about 590 px it scrolls sideways inside the page (kb-scroll), which is built and not drawn. '
             'The menu opens under the More button and is kept 8 px inside the window (Menu’s placed()), so it ends 8 px from the right edge. Nothing in the menu wraps.')
NEW_RESET = ('The same menu in a 640x720 window. ' + LAYOUT +
             'The menu is the one opened from the More button of the first row (Toggle sidebar). At scroll 0 that button is off to the right, so the menu is kept inside the window: it sits at x=472, y=319, about 158 px wide and 99 px high, over the Shortcut column, so its right edge is about 9 to 10 px from the window edge (measured; the app keeps it at least 8 px in, Menu’s placed()). '
             'It lists three items: Copy id, Remove shortcut and Reset to default; Toggle sidebar is on its built-in key, so Reset to default is off with the title “Already the default” (the on form with its built-in key is drawn at the default width in s-x-keys-reset-menu). Nothing in the menu wraps. ' + RUN)
OLD_RESET_TAIL = 'Not seen in a running app: read from the code.</p>'
NEW_RESET_TAIL = 'The 640 px layout was run in real Chromium (above); the rest is read from the code. ' + PIN + '</p>'

OLD_REMOVE_PAREN = '(the folded left bar, the settings list as a row of names, the table fitting, the toast placement)'
NEW_REMOVE_PAREN = '(the settings sidebar at 640 px, the table scrolling inside its own box, the toast placement)'
OLD_REMOVE = ('The result of Remove shortcut in a 640 px window, as s-x-keys-reset-narrow draws the menu: the left bar is folded and the settings list is the row of names under the search field. '
              'Toggle terminal reads “Not set” with “Default: ⌘J” beside it in the Shortcut cell, and the toast “Removed the shortcut for Toggle terminal” with Undo sits 18 px from the right and bottom edges in the frame '
              '(the app’s toast stack is 16 px from both: .toasts in base.css); the toast is 300 px wide at least and does not wrap here. ')
NEW_REMOVE = ('The result of Remove shortcut in a 640x720 window, in the layout s-x-keys-reset-narrow draws. ' + LAYOUT +
              'Toggle sidebar reads “Not set” in the Shortcut cell (with “Default: ⌘B” beside it; the box cuts the cell off after about 26 px, so the real run shows “Not”). '
              'The toasts stack at the bottom left, over the settings sidebar, 15 px from the left edge: “Removed the shortcut for Toggle sidebar” with Undo, and below it a second toast, “Keybindings reloaded”. ')
OLD_REMOVE_FIT = ('The table keeps the page’s own track widths, so it fits at this width; narrower than about 590 px it scrolls sideways inside the page (kb-scroll), which is built and not drawn. ')
NEW_REMOVE_FIT = RUN.replace('output/frame-evidence/s-x-keys-reset-narrow.png', 'output/frame-evidence/s-x-keys-remove-narrow-done.png') + ' '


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
    print('Pass 306: ' + msg); sys.exit(1)


def once(sec, old, new, i):
    if sec.count(old) != 1: fail('%s: %r expected once, found %d' % (i, old[:70], sec.count(old)))
    return sec.replace(old, new)


def section(page, i):
    m = re.search(r'<section id="%s">.*?</section>' % i, page, re.S)
    if not m: fail('missing section ' + i)
    return m


def stage_of(page, i):
    s = section(page, i).group(0)
    k = s.find('<div class="stage">')
    if k < 0: fail(i + ': no stage')
    return s[k:s.rfind('</section>')]


TRACKS_OLD = 'grid-template-columns:minmax(0,1fr) 215px 160px 64px'
TRACKS_NEW = 'grid-template-columns:150px 120px 150px 72px'
APP_OLD = '<div class="app uni has-side" style="height:784px">'
APP_NEW = '<div class="app uni has-side collapsed" style="width:640px;height:720px">'
SEARCH = '<div class="search" style="margin:4px 0 8px"><svg class="ic sm"><use href="#i-search"/></svg>Find a shortcut</div>'
TBL_OPEN = '<div class="tbl" role="table" aria-label="Keybindings">'
TBL_END = '</div><div style="display:flex;gap:10px;align-items:center;padding-top:12px"><span class="t3" style="font-size:12px;display:inline-flex;gap:6px;align-items:center"><svg class="ic sm"><use href="#i-lock"/></svg>'
EBODY_OLD = '<div class="ebody" style="grid-template-columns:224px minmax(0,1fr)">'
EBODY_NEW = '<div class="ebody" style="grid-template-columns:minmax(0,1fr)">'


def narrow(stage, i, menu):
    s = stage
    s = once(s, APP_OLD, APP_NEW, i)
    s = once(s, 'aria-label="Hide sidebar"', 'aria-label="Show sidebar"', i)
    s = once(s, EBODY_OLD, EBODY_NEW, i)
    a = s.find('<aside class="side">'); b = s.find('</aside>')
    if a < 0 or b < a or s.count('<aside') != 1: fail(i + ': aside expected once')
    s = s[:a] + s[b + len('</aside>'):]
    n = s.count(TRACKS_OLD)
    if n < 9: fail('%s: %d track rows, expected at least 9' % (i, n))
    s = s.replace(TRACKS_OLD, TRACKS_NEW)
    s = once(s, SEARCH, SEARCH + '<div class="t3" style="font-size:12px;margin:0 0 8px">' + NOTE + '</div>', i)
    s = once(s, TBL_OPEN, '<div class="kb-scroll" style="width:324px;overflow:hidden"><div class="tbl" role="table" aria-label="Keybindings" style="width:532px">', i)
    s = once(s, TBL_END, '</div></div><div style="display:flex;gap:10px;align-items:center;padding-top:12px"><span class="t3" style="font-size:12px;display:inline-flex;gap:6px;align-items:center"><svg class="ic sm"><use href="#i-lock"/></svg>', i)
    if menu:
        s = once(s, '<span class="icb on" role="button" aria-label="More for Command palette" aria-haspopup="menu" aria-expanded="true">', '<span class="icb" role="button" aria-label="More for Command palette" aria-haspopup="menu">', i)
        m = re.search(r'<div class="menu" role="menu" aria-label="Keybinding actions"[^>]*>.*?</div></div>', s, re.S)
        if not m or s.count('class="menu"') != 1: fail(i + ': menu expected once')
        s = s[:m.start()] + menu + s[m.end():]
    else:
        if 'class="menu"' in s: fail(i + ': unexpected menu')
        s = once(s, NOTSET_J, CAPS_J, i)
        s = once(s, CAPS_B, NOTSET_B, i)
        s = once(s, OLD_TOAST, TOASTS, i)
    if 'sn-narrow' in s or 'sn-row' in s: fail(i + ': sn-narrow left')
    return s


def mitem(t, extra=''):
    return '<div class="mi" role="menuitem" tabindex="0">' + t + extra + '</div>'


MENU = ('<div class="menu" role="menu" aria-label="Keybinding actions" style="left:472px;top:%dpx;width:158px">' % MENU_TOP
        + '<div class="mi on" role="menuitem" tabindex="0">Copy id</div>' + mitem('Remove shortcut')
        + '<div class="mi" role="menuitem" aria-disabled="true" title="Already the default" style="opacity:.45">Reset to default</div></div>')
TOASTS = ('<div style="position:absolute;left:15px;bottom:15px;display:flex;flex-direction:column;gap:8px;z-index:6">'
          '<div class="toast" role="status" style="position:static"><span>Removed the shortcut for Toggle sidebar</span><span class="ta"><span class="ghost sm" role="button">Undo</span></span></div>'
          '<div class="toast" role="status" style="position:static"><span>Keybindings reloaded</span></div></div>')
CAPS_B = '<span class="kc">⌘</span> <span class="kc">B</span>'
CAPS_J = '<span class="kc">⌘</span> <span class="kc">J</span>'
NOTSET_J = '<span class="t3">Not set</span><span class="t3" style="font-size:11.5px">Default: ⌘J</span>'
NOTSET_B = '<span class="t3">Not set</span><span class="t3" style="font-size:11.5px">Default: ⌘B</span>'
OLD_TOAST = '<div class="toast" role="status"><span>Removed the shortcut for Toggle terminal</span><span class="ta"><span class="ghost sm" role="button">Undo</span></span></div>'


def replace_stage(page, i, new_stage, caption_edits):
    m = section(page, i)
    sec = m.group(0)
    k = sec.find('<div class="stage">'); e = sec.rfind('</section>')
    p = sec[:k]
    for old, new in caption_edits:
        p = once(p, old, new, i)
    return page[:m.start()] + p + new_stage + sec[e:] + page[m.end():]


def main():
    p1, p2 = rd(P1), rd(P2)
    s1, s2 = section(p1, 's-x-keys-reset-narrow').group(0), section(p2, 's-x-keys-remove-narrow').group(0)
    d1, d2 = PIN in s1, PIN in s2
    if d1 and d2:
        print('Pass 306: already applied (engineer-designs.html %d bytes, engineer-designs-2.html %d bytes)' % (len(p1.encode()), len(p2.encode()))); return
    if d1 != d2: fail('only one of the two frames carries the pin; refusing to continue')
    if MENU_TOP <= 0: fail('menu position not set')
    st1 = narrow(stage_of(p1, 's-x-keys-reset-menu'), 's-x-keys-reset-menu', MENU)
    st2 = narrow(stage_of(p2, 's-x-keys-remove-done'), 's-x-keys-remove-done', None)
    o1 = replace_stage(p1, 's-x-keys-reset-narrow', st1, [(OLD_RESET, NEW_RESET), (OLD_RESET_TAIL, NEW_RESET_TAIL)])
    # the remove caption ends with its own pass pins; the new pin goes at the end of the first paragraph
    pe_old = '</p>'
    o2 = replace_stage(p2, 's-x-keys-remove-narrow', st2, [(OLD_REMOVE_PAREN, NEW_REMOVE_PAREN), (OLD_REMOVE, NEW_REMOVE), (OLD_REMOVE_FIT, NEW_REMOVE_FIT)])
    m = section(o2, 's-x-keys-remove-narrow'); sec = m.group(0)
    h = re.search(r'</h2>\s*<p[^>]*>', sec); pe = sec.find('</p>', h.end())
    sec = sec[:pe] + ' ' + PIN + sec[pe:]
    o2 = o2[:m.start()] + sec + o2[m.end():]
    for name, a, b in (('engineer-designs.html', p1, o1), ('engineer-designs-2.html', p2, o2)):
        if bad(b) != bad(a): fail(name + ': HTML balance changed')
        if dups(b) - dups(a): fail(name + ': new duplicate ids')
    if len(o1.encode('utf-8')) >= 16600000: fail('page 1 over the size guard')
    for i, o in (('s-x-keys-reset-narrow', o1), ('s-x-keys-remove-narrow', o2)):
        sec = section(o, i).group(0)
        print('%s: stage %d bytes, section %d bytes, sn-narrow %d, menus %d' % (i, len(stage_of(o, i).encode()), len(sec.encode()), sec.count('sn-narrow'), sec.count('class="menu"')))
    print('crew-designs.html %d (unchanged)' % len(rd(PC).encode()))
    print('engineer-designs.html %d -> %d' % (len(p1.encode()), len(o1.encode())))
    print('engineer-designs-2.html %d -> %d' % (len(p2.encode()), len(o2.encode())))
    if DRY: print('dry run: nothing written'); return
    with open(P1, 'w', encoding='utf-8', newline='') as f: f.write(o1)
    with open(P2, 'w', encoding='utf-8', newline='') as f: f.write(o2)


main()
