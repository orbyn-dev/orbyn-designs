"""Engineer Designs: Engineering 2's logo decisions (2026-11-09). Idempotent. Run from the repo root.
1 no mark in the title bar; 2 empty project = new screen; 3 no PR footer; 4 'Updates available';
5 native About = name, version, mark, copyright; 6 white tray variant (assets built by logo_engineering.py);
7 contrast note on the dark tile."""
import re, sys
P = 'artifacts/engineer-designs.html'
s = open(P).read()
if 'data-logo-decisions' in s:
    sys.exit(0)

def sec(fid):
    m = re.search(r'<section id="%s">(.*?)</section>' % fid, s, re.S)
    return m.start(1), m.end(1), m.group(1)

def edit(fid, fn):
    global s
    a, b, t = sec(fid)
    n = fn(t)
    assert n != t, fid
    s = s[:a] + n + s[b:]

def rep(t, old, new):
    assert old in t, old
    return t.replace(old, new, 1)

# 1 small sizes: no title bar
def small(t):
    t = rep(t, 'Three drawings of the mark for the title bar and sidebar,', 'Three drawings of the mark for the sidebar, lists, dialog rows and the operating system’s window icon,')
    t = rep(t, '20 px · title bar, thread header', '20 px · lists, dialog rows')
    t = rep(t, 'The mark replaces no icon: it belongs in the title bar and in About, not in the thread list.', 'The mark replaces no icon: it belongs in About, the update rows and the blank states, not in the thread list. The unified 44 px title bar carries no mark on any platform.')
    return t
edit('logo-small-sizes', small)

# 2 blank state: a new screen
def blank(t):
    t = rep(t, 'The empty project (middle) uses the 48 px mark.', 'The empty project (middle) uses the 48 px mark and is a new screen: the app has none today. It reads “No threads yet”, “Start one in {project}.” and one primary button, New thread, which opens the new-thread composer for that project.')
    return t
edit('logo-blank-state', blank)

# 3 + 4 cards: no PR footer, 'Updates available'
def cards(t):
    t = rep(t, 'the update pill and dialog row, and the line at the foot of a pull request the app opens. It appears nowhere else on a card.', 'and the update pill and dialog row. It appears nowhere else on a card. The app adds no branding line to a pull request it opens.')
    t = rep(t, 'grid-template-columns:1.35fr 1fr 1fr', 'grid-template-columns:1.35fr 1fr')
    t = rep(t, 'Updates waiting · 2', 'Updates available · 2')
    m = re.search(r'<div class="bcol"><h3 class="bh3">Pull request created by the app</h3>.*?</div></div>', t, re.S)
    assert m
    return t[:m.start()] + t[m.end():]
edit('logo-cards', cards)

# 5 About
def about(t):
    t = rep(t, 'with the app icon, the name, the version and two links.', 'with the app icon, the name, the version and the copyright line. Licences and the orbyn.dev links are not in this panel; they live in Settings › About.')
    t = re.sub(r'<span style="display:flex;gap:14px;margin-top:12px;font-size:12px;color:var\(--t2\)"><span style="text-decoration:underline;text-underline-offset:2px">Licences</span><span style="text-decoration:underline;text-underline-offset:2px">orbyn\.dev</span></span>', '<span style="font-size:12px;color:var(--t3);margin-top:12px">© 2026 Orbyn</span>', t, 1)
    t = rep(t, '<b>Links</b><span>Licences (the same list as Settings › About) and orbyn.dev.</span>', '<b>Copyright</b><span>One line in the secondary colour. Licences and orbyn.dev stay in Settings › About; the system panel has no links.</span>')
    return t
edit('logo-about', about)

def sabout(t):
    return rep(t, 'Nothing else on the page changes.', 'Nothing else on the page changes. This page is the one place for Licences and the orbyn.dev links; the macOS About panel shows only the name, version, mark and copyright.')
edit('logo-settings-about', sabout)

# 6 tray
def tray(t):
    return rep(t, 'On Windows the same drawing is tinted white or black to match the taskbar.', 'A white version (tray-template-white.svg, tray-template-white.png, tray-template-white@2x.png) is for dark taskbars and menu bars: macOS uses the black template and tints it itself; Windows picks the black or the white file by the taskbar theme. The colour app icon is not used in the tray.')
edit('logo-mono-tray', tray)

# 7 contrast
def icon(t):
    return rep(t, '<b>Small sizes</b>', '<b>Dark tile contrast</b><span>The dark tile (#101010) on Dark and Dim backgrounds is only 1.03 to 1.15:1 by design. The 1 px border carries the edge, as it does for Apple’s own icons.</span><b>Small sizes</b>')
edit('logo-app-icon', icon)

s = s.replace('<main', '<main', 1)
a, b, t = sec('logo-mark')
s = s[:a] + '<!-- data-logo-decisions -->' + t + s[b:]
open(P, 'w').write(s)
