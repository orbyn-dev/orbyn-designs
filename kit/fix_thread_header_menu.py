#!/usr/bin/env python3
"""Thread header ⋯ menu gets Settle and Snooze… (the open thread's own actions); adds the snooze submenu frame.
Menu items otherwise stay exactly as drawn (Rename, Copy folder path, Archive, Delete thread).
Idempotent: does nothing if the marker exists. Run from the repo root."""
import re
P = 'artifacts/engineer-designs.html'
s = open(P, encoding='utf-8').read()
if 'id="thread-header-menu-snooze"' in s:
    print('already applied'); raise SystemExit

def mi(icon, label, k='', cls='', extra='', style=''):
    return ('<div class="mi%s" role="menuitem"%s><svg class="ic sm" aria-hidden="true"><use href="#i-%s"/></svg>%s<span class="k">%s</span></div>'
            % (cls, (' style="%s"' % style) if style else '', icon, label, k))
def sub_mi(label, hint):
    return '<div class="mi" role="menuitem"><span style="flex:1;min-width:0;white-space:nowrap">%s</span><span class="k" style="flex:none">%s</span></div>' % (label, hint)

CHEV = '<svg class="ic sm" aria-hidden="true"><use href="#i-right"/></svg>'
def menu_html(snooze_open):
    snooze = ('<div class="mi" role="menuitem" aria-haspopup="menu" aria-expanded="%s"%s><svg class="ic sm" aria-hidden="true"><use href="#i-clock"/></svg>Snooze…<span class="k">%s</span></div>'
              % ('true' if snooze_open else 'false', ' style="background:var(--sel)"' if snooze_open else '', CHEV))
    return ('<div class="menu" role="menu" aria-label="Thread menu" style="left:520px;top:92px;width:230px">'
            + mi('check', 'Settle') + snooze
            + '<div class="msep"></div>'
            + mi('edit', 'Rename', 'F2') + mi('copy', 'Copy folder path')
            + mi('archive', 'Archive', '⌘⌫')
            + '<div class="msep"></div>'
            + mi('x', 'Delete thread', '', ' red') + '</div>')
def snooze_html():
    return ('<div class="menu" role="menu" aria-label="Snooze until" style="left:754px;top:120px;width:230px">'
            + sub_mi('An hour', '1 hour') + sub_mi('Later today', '4 hours') + sub_mi('Tomorrow morning', '09:00')
            + '</div>')

a = s.index('<section id="thread-header-menu">'); b = s.index('</section>', a) + len('</section>')
sec = s[a:b]
assert 'Delete thread' in sec and 'Rename' in sec
# The .menu element is the last child before the two outer closes; replace it whole.
start = sec.index('<div class="menu" role="menu" aria-label="Thread menu"')
end = sec.index('</div></div></div></div>', start)  # last item close + menu close + 2 outer closes
menu_end = end + len('</div></div>')  # up to and including menu's closing tag
sec1 = sec[:start] + menu_html(False) + sec[menu_end:]

txt = ('The … button at the right of the thread header opens the thread’s own menu: Settle and Snooze… for the open thread, then Rename, Copy folder path, Archive and Delete thread (the only red item, which asks first). '
       'Settle files the thread away now; Snooze… opens the same choices as the Snooze button on a sidebar row (see Snooze choices). '
       'The details card holds only its nine rows; the engine is shown in the composer’s model pill, side chats live in the Side chat tab and “This run” lives in the Activity tab.')
sec1 = re.sub(r'<p>.*?</p>', '<p>' + txt + '</p>', sec1, count=1, flags=re.S)

sec2 = sec.replace('<section id="thread-header-menu">', '<section id="thread-header-menu-snooze">', 1)
start2 = sec2.index('<div class="menu" role="menu" aria-label="Thread menu"')
end2 = sec2.index('</div></div></div></div>', start2) + len('</div></div>')
sec2 = sec2[:start2] + menu_html(True) + snooze_html() + sec2[end2:]
sec2 = re.sub(r'<h2>.*?</h2>', '<h2>Thread header menu, Snooze choices</h2>', sec2, count=1, flags=re.S)
txt2 = ('Snooze… opens a second menu beside the first with the same choices as the Snooze button on a sidebar row: the snooze presets from Settings › Threads (An hour, Later today, Tomorrow morning), each with its length or time on the right. '
        'Choosing one closes both menus, hides the thread until then and shows a notice with Undo. Escape closes the submenu first, then the menu. '
        'The open thread’s row in the sidebar shows Snooze and Settle only on hover or focus (see Sidebar thread rows), so this menu is where they are always reachable.')
sec2 = re.sub(r'<p>.*?</p>', '<p>' + txt2 + '</p>', sec2, count=1, flags=re.S)

s = s[:a] + sec1 + sec2 + s[b:]

# toc link + count
link = '<a href="#thread-header-menu">Thread header menu</a>'
assert link in s
s = s.replace(link, link + '<a href="#thread-header-menu-snooze">Thread header menu, Snooze choices</a>', 1)
m = re.search(r'(\d+) screens', s)
s = s[:m.start()] + '%d screens' % (int(m.group(1)) + 1) + s[m.end():]

# note on the row-actions frame
old = 'For the open thread, Snooze and Settle are also meant to sit in the thread header’s ⋯ menu; that menu is not drawn in these frames yet. '
new = 'For the open thread, Snooze and Settle also live in the thread header’s ⋯ menu (see Thread header menu), so they are always reachable without the strip. '
assert old in s
s = s.replace(old, new, 1)
open(P, 'w', encoding='utf-8').write(s)
print('ok')
