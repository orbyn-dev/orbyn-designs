#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 417a (app origin/main 292ae670c): x-panel-tabs-more, x-browser-empty and x-chat-long take the Beta caption
format with the exact jsdom test titles. The stages already match the build, so only the three captions change.
Idempotent; --dry-run; --page1 PATH; --page2 PATH."""
import os, re, sys
from html.parser import HTMLParser
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def arg(name, default):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default
P1 = arg('--page1', os.path.join(ROOT, 'artifacts', 'engineer-designs.html'))
P2 = arg('--page2', os.path.join(ROOT, 'artifacts', 'engineer-designs-2.html'))
PIN = 'Pass 417a (app origin/main 292ae670c).'
DRY = '--dry-run' in sys.argv
rd = lambda p: open(p, encoding='utf-8', newline='').read()
class Bal(HTMLParser):
    V = {'area','base','br','col','embed','hr','img','input','link','meta','param','source','track','wbr'}
    def __init__(s): super().__init__(convert_charrefs=False); s.st = []; s.bad = 0
    def handle_starttag(s, t, a):
        if t not in s.V: s.st.append(t)
    def handle_endtag(s, t):
        if t in s.V: return
        if s.st and s.st[-1] == t: s.st.pop()
        else: s.bad += 1
def bal(x): b = Bal(); b.feed(x); return b.bad + len(b.st)
def sec(t, i):
    ms = list(re.finditer(r'<section id="' + re.escape(i) + r'">.*?</section>', t, re.S)); assert len(ms) == 1, i; return ms[0]
def rep(s, a, b):
    assert s.count(a) == 1, ('mismatch', a[:80]); return s.replace(a, b)
def caption(s):
    m = re.search(r'</h2><p>(.*?)</p><div class="stage">', s, re.S); assert m; return m
t1, t2 = rd(P1), rd(P2)
if PIN in t1 and PIN in t2: print('Pass 417a: already applied'); sys.exit(0)
assert PIN not in t1 and PIN not in t2
NOT = 'Not asserted: pixels, colours, motion; '

# 1 x-panel-tabs-more (page 1)
S = sec(t1, 'x-panel-tabs-more'); s = S.group(0)
OLD = ('Beta (jsdom-tested; app web/src/features/panels/PanelHost.tabs.test.tsx: ‘folds the last tabs into a ... menu that names them, and keeps the open tab visible’, and ‘puts a tab chosen from the menu in the last visible slot, and leaves the other slots where they were’). '
       'When the panel is narrow, the last tabs fold into the More tabs button. The tab that is open always stays visible (here Side chat); the menu lists only the hidden tabs, by name (here Activity and a file tab, notes.md), with no heading. '
       'Reset tab order is in the + menu, once the order has changed, not in this menu. Redrawn to the build by Engineering 3’s audit: the earlier frame drew a Gate tab (not for the beta), a “Hidden tabs” heading and Reset tab order in this menu. '
       'The panel body is left empty here. Pass 328 (app origin/main 36579c5d6).')
T = 'x-panel-tabs-more: keeps the open Side chat visible, and the More tabs menu lists only the hidden tabs by name, with no heading and no Reset tab order'
T2 = 'puts a tab chosen from the menu in the last visible slot, and leaves the other slots where they were'
NEW = ('Beta (jsdom-tested; web/src/features/panels/PanelHost.tabs.test.tsx, ‘' + T + '’; and ‘' + T2 + '’). '
       + NOT + 'the menu’s place and width, the sidebar, the thread and its header, the Tab menu, and the empty panel body. '
       'When the panel is narrow, the last tabs fold into the More tabs button. The tab that is open always stays visible (here Side chat); the menu lists only the hidden tabs, by name (here Activity and a file tab, notes.md), with no heading. '
       'Reset tab order is in the + menu, once the order has changed, not in this menu. The build has no Gate tab (not for the beta). ' + PIN)
s2 = rep(s, '<p>' + OLD + '</p>', '<p>' + NEW + '</p>')
st = s2[s2.index('<div class="stage">'):]
assert 'Hidden tabs' not in st and 'Reset tab order' not in st and 'Gate' not in st
assert st.count('role="menuitem"') == 0 and st.count('class="mi"') == 2
t1 = t1.replace(s, s2)

# 2 x-chat-long (page 1)
S = sec(t1, 'x-chat-long'); s = S.group(0)
OLD = ('Beta (jsdom-tested; Transcript.test.tsx: ‘Jump to latest returns to the end from a far scroll’ scrolls a 300-turn thread up, finds the button, presses it, and asserts the view is back at the end, the button gone and the last answer in view; '
       '‘lets go of the end for a jump to the top even when no earlier scroll event was seen’ and ‘follows a growing last row while pinned, and lets go once you scroll up’ assert the button appears once you leave the end). '
       'Transcript.tsx draws one small button, Jump to latest, with a down arrow before the words, at the bottom centre of the thread whenever the view is not following the end, and nothing when it is (thread.css, .jump). '
       'The thread keeps every message and mounts its rows as you scroll, so there is no “load earlier” step. Earlier versions drew a “Load 126 earlier messages” row at the top and “Jump to latest · 3 new” on the pill; the build draws neither. '
       'Not asserted: the button\'s place and look (CSS), the thin rail on the right, the Running word in the header, and the sample messages. '
       'Not for the beta: older messages loading on demand, and a count of the new messages on the pill. Pass 352 (app origin/main e306c7492). Pass 358 (app origin/main e306c7492).')
T = 'x-chat-long: a very long thread draws one Jump to latest button only away from the end, with no load-earlier row or new count'
T2 = 'Jump to latest returns to the end from a far scroll'
NEW = ('Beta (jsdom-tested; web/src/features/thread/Transcript.test.tsx, ‘' + T + '’; and ‘' + T2 + '’). '
       + NOT + 'the button’s place and look (CSS), the thin rail on the right, the Running word in the header, the Changes panel and the sample messages. '
       'Transcript.tsx draws one small button, Jump to latest, with a down arrow before the words, at the bottom centre of the thread whenever the view is not following the end, and nothing when it is. '
       'The thread keeps every message and mounts its rows as you scroll. Not for the beta: a “Load N earlier messages” row, and a count of new messages on the button (“N new”); the build draws neither, and the stage shows neither. ' + PIN)
s2 = rep(s, '<p>' + OLD + '</p>', '<p>' + NEW + '</p>')
st = s2[s2.index('<div class="stage">'):]
assert 'earlier messages' not in st and ' new<' not in st and st.count('Jump to latest') == 1
t1 = t1.replace(s, s2)

# 3 x-browser-empty (page 2); page 1 keeps its stub
assert 'Moved to <a href="engineer-designs-2.html#x-browser-empty">page 2</a>' in sec(t1, 'x-browser-empty').group(0)
S = sec(t2, 'x-browser-empty'); s = S.group(0)
OLD = ('Beta. The Browser panel with no page open and nothing listed: the same screen as x-browser-start, kept under this id so existing links stay valid. '
       'The heading “No preview yet”, the line “Type a URL above, or run a dev script. Browser-ready localhost servers running when you open this tab are listed here.” and nothing else. '
       'Tests: StartView.test.tsx “says servers running when the tab opened are listed, and never says automatically”. App: orbyn-engineering #1957. Read from the source with git show; the app was not run. Pass 224 (app origin/main 931d17153).')
T = 'x-browser-empty: with no page open and nothing listed, the heading and the two-sentence line are all it draws'
NEW = ('Beta (jsdom-tested; web/src/features/panels/browser/StartView.test.tsx, ‘' + T + '’). '
       + NOT + 'the Browser panel’s own tab chips and address bar above the start view (BrowserPanel draws them), the panel strip and the thread beside it. '
       'The Browser panel with no page open and nothing listed: the same screen as x-browser-start, kept under this id so existing links stay valid. '
       'The start view draws the heading “No preview yet” and the line “Type a URL above, or run a dev script. Browser-ready localhost servers running when you open this tab are listed here.” and nothing else: no list, no button, no Profile picker. ' + PIN)
s2 = rep(s, '<p>' + OLD + '</p>', '<p>' + NEW + '</p>')
i = s2.index('<div class="browser-start"'); j = s2.index('</div>', i)
inner = s2[i:j]
assert inner.count('<h3') == 1 and inner.count('<p ') == 1 and '<ul' not in inner and '<button' not in inner and 'role="button"' not in inner
assert 'No preview yet</h3>' in inner and 'Type a URL above, or run a dev script. Browser-ready localhost servers running when you open this tab are listed here.</p>' in inner
t2 = t2.replace(s, s2)

for x in (t1, t2):
    for i in re.findall(r'<section id="([^"]+)"', x): pass
    ids = re.findall(r'<section id="([^"]+)"', x); assert len(ids) == len(set(ids))
assert len(t1.encode()) < 16_600_000
for i in ('x-panel-tabs-more', 'x-chat-long'): assert bal(sec(t1, i).group(0)) == 0
assert bal(sec(t2, 'x-browser-empty').group(0)) == 0
if DRY: print('dry run ok'); sys.exit(0)
open(P1, 'w', encoding='utf-8', newline='').write(t1); open(P2, 'w', encoding='utf-8', newline='').write(t2); print('Pass 417a applied')
