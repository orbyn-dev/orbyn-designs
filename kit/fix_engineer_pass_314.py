#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 314: connect-planner, pair-phone, phone, conn-remote redrawn to the built sample/disabled copy ("Sample data. Available with Orbyn accounts."),
captioned "Not for the beta" (hosted accounts) and kept Planned; panel-launcher-crew redrawn to the built Crew Preview on state (one item, Background) and flipped to Beta.
Source: Eng 3's audit output/harness-crew/frames-audit-3-eng3.md. --out-page1/--out-page2; --dry-run; second run "already applied"; a missing exact string exits 1, nothing written."""
import os, re, sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 314 (app origin/main 4f216fefb).'
NOTE = '<span class="t3" style="font-size:12px">Sample data. Available with Orbyn accounts.</span>'
NOTE_P = '<span class="t3" style="font-size:12px;display:block;padding:0 16px 6px">Sample data. Available with Orbyn accounts.</span>'
TOP = '<div class="top"><span>9:41</span><span>●●●</span></div>'


def arg(n):
    return sys.argv[sys.argv.index(n) + 1] if n in sys.argv else None


DRY = '--dry-run' in sys.argv
P1 = os.path.abspath(arg('--out-page1') or os.path.join(ART, 'engineer-designs.html'))
P2 = os.path.abspath(arg('--out-page2') or os.path.join(ART, 'engineer-designs-2.html'))


def tests(name, file):
    return ('Not for the beta: hosted accounts are off in this build. The screen is built only as a sample with every control disabled and the note “Sample data. Available with Orbyn accounts.”, '
            'reachable at the route #/preview/' + name + ' in development builds only (the production build asserts it is absent); app features/platform/' + file + '. '
            'The only test is previews.test.tsx: ‘#/preview/' + name + ' renders its screen with every action disabled and explained’, which asserts the heading, the sample note and the disabled controls, not the strings below, so the frame stays Planned. ')


# id -> (caption prefix, caption extra sentence, [(old, new, count)])
PLAT = {
    'connect-planner': (tests('connect-planner', 'ConnectPlanner.tsx'),
        'Drawn to the built copy: “sees only the lists you pick”, the hint with commas and its last sentence, and a straight apostrophe in “calendar\'s” (Engineering 3 audit, from the source). The build draws a stripped frame (title bar and a short settings list with Labs current) where this frame draws the full app shell.',
        [('<span class="sbb-note">Target design: the account is off in this beta build.</span>', '', 1),
         ('and sees the lists you pick.', 'and sees only the lists you pick.', 1),
         ('calendar’s busy times', 'calendar\'s busy times', 1),
         ('<span class="t3" style="font-size:12px">You can see its activity or disconnect it in Planner · Settings · Connected apps.</span>',
          '<span class="t3" style="font-size:12px">You can see its activity or disconnect it in Planner, Settings, Connected apps. Disconnecting removes Engineering from those lists; the tasks it added stay.</span>' + NOTE, 1)]),
    'pair-phone': (tests('pair-phone', 'PairPhone.tsx'),
        'Drawn to the built copy: a straight apostrophe in “Sam\'s iPhone” and the sample note. The pairing code is a sample and is not scannable. The build draws a stripped frame with a ten-row settings list (General, Appearance, Chat, Providers, Threads, Projects, Source control, Remote access, Labs, About) and no search or close button; this frame draws the full list.',
        [('<span class="sbb-note">Target design: the account is off in this beta build.</span>', '', 1),
         ('Sam’s iPhone', 'Sam\'s iPhone', 1),
         ('<span class="ghost" style="color:var(--red)">Remove</span></span></div></div>', '<span class="ghost" style="color:var(--red)">Remove</span></span></div></div>' + NOTE, 1)]),
    'phone': (tests('phone', 'PhoneView.tsx'),
        'Drawn to the built copy: no status bar, the approval card has only “Needs you”, the command, the reason line without a “Why” label, Deny and Allow (the sample has no “· command”, “Waiting for approval”, More or Always allow this command). '
        'The target design with those parts is the paired-phone design for when accounts exist.',
        [(TOP, '', 2),
         ('Needs you · command', 'Needs you', 1),
         ('<span class="apr-wait">Waiting for approval</span>', '', 1),
         ('<div class="apr-kv"><span>Why</span><b>Adds 1 package (48 kB)</b></div>', '<div class="apr-kv"><b>Adds 1 package (48 kB)</b></div>', 1),
         ('<span class="ghost" role="button" aria-haspopup="menu">More</span><span class="ghost apr-al" role="button">Always allow this command</span>', '', 1),
         ('<div class="sub">2 need you</div>', '<div class="sub">2 need you</div>' + NOTE_P, 1),
         ('<div class="sub">orbyn-engineering · run 3</div>', '<div class="sub">orbyn-engineering · run 3</div>' + NOTE_P, 1)]),
    'conn-remote': (tests('phone-offline', 'PhoneOffline.tsx').replace('#/preview/phone-offline', '#/preview/phone-offline'),
        'The frame id is conn-remote; the route is phone-offline and no parity row exists. Drawn to the built copy: no status bar and no bottom tab bar (Threads, Pull requests, Settings), which the preview does not draw; the banner, rows and “Message queued for MacBook Pro” match the build.',
        [('<span class="sbb-note">', '<span class="sbb-note">', 0),
         (TOP, '', 2),
         ('<div class="tabbar" style="grid-template-columns:repeat(3,1fr)"><span class="on"><svg class="ic" aria-hidden="true"><use href="#i-chat"/></svg>Threads</span><span class=""><svg class="ic" aria-hidden="true"><use href="#i-pr"/></svg>Pull requests</span><span class=""><svg class="ic" aria-hidden="true"><use href="#i-gear"/></svg>Settings</span></div>', '', 1),
         ('Planned: remote access needs an account, which is off in this build.', '', 1),
         ('<div class="sub">MacBook Pro is offline</div><div class="list pbody2"><div class="banner"', '<div class="sub">MacBook Pro is offline</div>' + NOTE_P + '<div class="list pbody2"><div class="banner"', 1)]),
}
LAUNCH_NEW_H2 = 'Side panel: Crew views with Crew Preview on'
LAUNCH_CAP = ('Beta (jsdom-tested; app PanelHost.tabs.test.tsx: ‘opens or focuses the one Crew tab on Background from the live Crew views submenu’; with Crew Preview off the row is the disabled Planned row of panel-launcher-menu, test ‘shows Crew views in the launcher as Planned while Crew Preview is off, and opens nothing’). '
              'With Crew Preview on, Crew views is an enabled row with an arrow and a submenu that holds one item, Background, which opens or focuses the one Crew tab. The other views the earlier frame drew (Flow, Crew map, Taskboard, Conversation lanes, Needs you, Task report) and the line “This thread has no crew. Start one from the engine picker.” are not built: nothing reads a thread’s crew for the launcher yet. '
              'The test does not assert where the submenu opens. The launcher also lists Devices after Review and comments when the service offers them (not drawn); shortcuts read Ctrl on Windows and Linux. ' + PIN)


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
    print('Pass 314: ' + msg); sys.exit(1)


def sect(page, i):
    return re.search(r'<section id="%s">((?:(?!</section>).)*)</section>' % i, page)


def rep(sec, old, new, count, label):
    if count and sec.count(old) != count: fail('%s: %r expected %d, found %d' % (label, old[:70], count, sec.count(old)))
    return sec.replace(old, new) if count else sec


def main():
    pages = {P1: rd(P1), P2: rd(P2)}
    orig = dict(pages)
    todo = list(PLAT) + ['panel-launcher-crew', 'panel-launcher-menu']
    owner = {}
    for i in todo:
        for p in pages:
            if sect(pages[p], i): owner[i] = p
        if i not in owner: fail('missing section ' + i)
    flags = [PIN in sect(pages[owner[i]], i).group(0) for i in todo]
    if all(flags): print('Pass 314: already applied'); return
    if any(flags): fail('partly applied')
    for i, (pre, extra, edits) in PLAT.items():
        p = owner[i]; m = sect(pages[p], i); sec = m.group(0)
        for old, new, c in edits: sec = rep(sec, old, new, c, i)
        a = sec.index('<p>') + 3
        pe = sec.index('</p>', a)
        sec = sec[:a] + pre + sec[a:pe].rstrip() + ' ' + extra + ' ' + PIN + sec[pe:]
        pages[p] = pages[p][:m.start()] + sec + pages[p][m.end():]
    # panel-launcher-crew
    p = owner['panel-launcher-crew']; m = sect(pages[p], 'panel-launcher-crew'); sec = m.group(0)
    sub = re.search(r'<div class="menu" role="menu" aria-label="Crew views".*?</div></div>(?=</main>)', sec, re.S)
    if not sub: fail('crew submenu')
    sec = sec.replace(sub.group(0), '<div class="menu" role="menu" aria-label="Crew views" style="left:400px;top:286px;width:200px"><div class="mi" role="menuitem" tabindex="0"><svg class="ic sm" aria-hidden="true"><use href="#i-users"/></svg>Background<span class="k"></span></div></div>', 1)
    old_row = '<span class="st planned" style="margin-left:auto;height:18px;padding:0 7px;font-size:10.5px;"><i class="sd"></i>Planned</span></div>'
    sec = rep(sec, old_row, '<span class="k"><svg class="ic sm" aria-hidden="true"><use href="#i-right"/></svg></span></div>', 1, 'launcher row')
    sec = rep(sec, '<div class="mi on" role="menuitem" tabindex="0"><svg class="ic sm" aria-hidden="true"><use href="#i-users"/></svg>Crew views', '<div class="mi on" role="menuitem" aria-haspopup="menu" tabindex="0"><svg class="ic sm" aria-hidden="true"><use href="#i-users"/></svg>Crew views', 1, 'launcher row 2')
    sec = rep(sec, '<h2>Side panel: Crew views submenu<span class="sbb-label">Planned</span></h2>', '<h2>%s<span class="sbb-label">Beta</span></h2>' % LAUNCH_NEW_H2, 1, 'h2')
    cm = re.search(r'</h2><p>.*?</p>', sec, re.S)
    sec = sec[:cm.start()] + '</h2><p>' + LAUNCH_CAP + '</p>' + sec[cm.end():]
    pages[p] = pages[p][:m.start()] + sec + pages[p][m.end():]
    # panel-launcher-menu cross reference
    p = owner['panel-launcher-menu']; m = sect(pages[p], 'panel-launcher-menu'); sec = m.group(0)
    sec = rep(sec, 'The next frame draws the submenu that Crew views will open once it is built.', 'The next frame draws the Crew views submenu as built with Crew Preview on: one item, Background; the other views are not built. ' + PIN, 1, 'launcher menu')
    pages[p] = pages[p][:m.start()] + sec + pages[p][m.end():]
    for p in pages:
        pages[p] = pages[p].replace('>Side panel: Crew views submenu</a>', '>%s</a>' % LAUNCH_NEW_H2)
        if bad(pages[p]) != bad(orig[p]): fail('HTML balance changed in ' + p)
        if dups(pages[p]) - dups(orig[p]): fail('new duplicate ids')
    if len(pages[P1].encode('utf-8')) >= 16600000: fail('page 1 over the size guard')
    for p in pages: print('%s %d -> %d' % (os.path.basename(p), len(orig[p].encode()), len(pages[p].encode())))
    if DRY: print('dry run: nothing written'); return
    for p in pages:
        if pages[p] != orig[p]:
            with open(p, 'w', encoding='utf-8', newline='') as fh: fh.write(pages[p])


main()
