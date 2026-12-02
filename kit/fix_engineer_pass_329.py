#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 329: Eng 3's merged tests #2318, #2320, #2321. s-x-about and s-x-about-update-downloaded redrawn to the build's logo card with the Platform row (macOS, Windows or Linux, from GET /api/info);
s-x-about-update-downloaded cites the AboutUpdate tests; device-setup-done / -tools-ios / -tools-ios-missing -> Beta and device-setup-unavailable cites its #2318 test.
Edits whichever page holds each section. --out-page1/--out-page2; --dry-run; second run "already applied"; a missing exact string exits 1, nothing written."""
import os, re, sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 329 (app origin/main 5d79dd5e0).'
PLANNED = '<span class="sbb-label">Planned</span>'
BETA = '<span class="sbb-label">Beta</span>'


def arg(n):
    return sys.argv[sys.argv.index(n) + 1] if n in sys.argv else None


DRY = '--dry-run' in sys.argv
P1 = os.path.abspath(arg('--out-page1') or os.path.join(ART, 'engineer-designs.html'))
P2 = os.path.abspath(arg('--out-page2') or os.path.join(ART, 'engineer-designs-2.html'))
KV_OLD_PLAIN = '<div class="kv"><span>Version</span><b>0.42.1</b></div><div class="kv"><span>Platform<span class="st planned" style="margin-left:8px"><i class="sd"></i>Planned</span></span><b>macOS 15.2</b></div>'
KV_OLD_UPD = '<div class="kv"><span>Version</span><b>0.42.1</b></div><div class="kv"><span>Update 0.43.0 downloaded</span></div><div class="kv"><span>Platform<span class="st planned" style="margin-left:8px"><i class="sd"></i>Planned</span></span><b>macOS 15.2</b></div>'
KV_NEW_PLAIN = '<b>Orbyn Engineering 0.42.1</b>'
KV_NEW_UPD = '<b>Orbyn Engineering 0.42.1</b><span class="t3" style="font-size:12px">Update 0.43.0 downloaded</span>'
PLATFORM_ROW = '<div class="srow"><div class="lab2"><b>Platform</b></div><span class="t3">macOS</span></div>'
FIRST_ROW = '<div class="srow"><div class="lab2"><b>Check for updates automatically</b></div>'
ABOUT_TEST = ('web/src/features/settings/sections/AboutPlatform.test.tsx: ‘draws macos as macOS’, ‘draws windows as Windows’, ‘draws linux as Linux’, ‘draws an unknown platform as text, never as markup’, ‘draws no Platform row before the info is read’ and ‘keeps the logo card beside the row’')
UPD_TESTS = ('web/src/features/settings/sections/AboutUpdate.test.tsx (app pull request #2320, jsdom): ‘shows the failure on the About card and re-enables Restart to update and Later when the restart fails’, ‘clears an earlier failure when Restart to update is tried again’, '
             '‘disables Restart to update while the restart is in flight and leaves Later enabled’, ‘disables Restart to update while the update is installing’, ‘disables Restart to update when the app cannot apply the update here’, '
             '‘draws no downloaded-update notice while the update is still downloading’, ‘hides the notice on Later and brings it back when About is opened again’. Later is not stored: the notice returns when About is opened again.')
ABOUT_OLD = ('Planned. Built and tested (app pull request #2296, DesignSections.test.tsx): ‘starts triage by opening a draft holding the playbook, and sends nothing’; ‘lists the five About rows the design draws, and the orbyn.dev link, with no platform line’. '
             'Not built: the Platform line and the Third-party notices row, both drawn here as Planned, so this frame stays Planned.')
ABOUT_NEW = ('Planned. Built and tested (app pull request #2296, DesignSections.test.tsx): ‘starts triage by opening a draft holding the playbook, and sends nothing’; ‘lists the five About rows the design draws, and the orbyn.dev link, with no platform line’. '
             'The Platform row is built too (app pull request #2321, ' + ABOUT_TEST + '): the first row of the settings group under the logo card “Orbyn Engineering {version}”, with the value macOS, Windows or Linux from GET /api/info (the service reports the OS name only, no version or architecture), '
             'an unknown value drawn as text capped at 80 characters, and no row until the info is read. Not built: the Third-party notices row, drawn here as Planned, so this frame stays Planned.')
ABOUT_PLAT_OLD = 'Platform is Planned: the service reports the operating system, but the About card draws only the version.'
ABOUT_PLAT_NEW = 'Platform is the first row under the logo card.'
H21 = re.compile(r'Planned \(H21\):.*?(?=Orbyn installs no toolchain)', re.S)
TAIL_OLD = 'The setup page itself still runs only against the dev mock (no production setup client), so the frame stays Planned.'
SETUP = {
    'device-setup-done': '‘draws the done page’s Off line and a Change button when agent access is off’',
    'device-setup-tools-ios': '‘draws the iOS tools step with the service’s xcrun row, the ready count and Continue open while agent-device is missing’',
    'device-setup-tools-ios-missing': '‘keeps Continue shut and draws the vendor-installer note on a Missing xcrun row, even with agent-device ready’',
}
UNAVAIL_OLD = 'the Check again answer “Tool checks are Planned. The service has no such route yet.” is not asserted.'
UNAVAIL_NEW = 'the Check again answer “Tool checks are Planned. The service has no such route yet.” is asserted by app pull request #2318, SetupHubStates.test.tsx: ‘answers Check again with the Planned sentence when the service has no tool route’.'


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
    print('Pass 329: ' + msg); sys.exit(1)


def sect(page, i):
    return re.search(r'<section id="%s">((?:(?!</section>).)*)</section>' % i, page)


def rep(sec, old, new, i):
    if sec.count(old) != 1: fail('%s: %r expected once, found %d' % (i, old[:70], sec.count(old)))
    return sec.replace(old, new)


def pin(sec):
    a = sec.index('<p>', sec.index('</h2>')) + 3
    pe = sec.index('</p>', a)
    return sec[:pe].rstrip() + ' ' + PIN + sec[pe:]


def main():
    pages = {P1: rd(P1), P2: rd(P2)}
    orig = dict(pages)
    ids = ['s-x-about', 's-x-about-update-downloaded', 'device-setup-unavailable'] + list(SETUP)
    owner = {}
    for i in ids:
        for p in pages:
            if sect(pages[p], i): owner[i] = p
        if i not in owner: fail('missing section ' + i)
    flags = [PIN in sect(pages[owner[i]], i).group(0) for i in ids]
    if all(flags): print('Pass 329: already applied'); return
    if any(flags): fail('partly applied')

    def put(i, fn):
        p = owner[i]; m = sect(pages[p], i); sec = fn(m.group(0))
        pages[p] = pages[p][:m.start()] + sec + pages[p][m.end():]

    def about(sec):
        sec = rep(sec, KV_OLD_PLAIN, KV_NEW_PLAIN, 's-x-about')
        sec = rep(sec, FIRST_ROW, PLATFORM_ROW + FIRST_ROW, 's-x-about')
        sec = rep(sec, ABOUT_OLD, ABOUT_NEW, 's-x-about')
        sec = rep(sec, ABOUT_PLAT_OLD, ABOUT_PLAT_NEW, 's-x-about')
        return pin(sec)
    put('s-x-about', about)

    def upd(sec):
        sec = rep(sec, KV_OLD_UPD, KV_NEW_UPD, 's-x-about-update-downloaded')
        sec = rep(sec, FIRST_ROW, PLATFORM_ROW + FIRST_ROW, 's-x-about-update-downloaded')
        a = sec.index('<p>', sec.index('</h2>')) + 3
        pe = sec.index('</p>', a)
        sec = sec[:pe].rstrip() + ' Tests: ' + UPD_TESTS + ' The Platform row is the first row under the logo card (app pull request #2321: ' + ABOUT_TEST + '); Third-party notices stays Planned.' + sec[pe:]
        return pin(sec)
    put('s-x-about-update-downloaded', upd)
    for i, title in SETUP.items():
        def f(sec, title=title, i=i):
            if len(H21.findall(sec)) != 1: fail(i + ': H21 sentence')
            sec = H21.sub('Beta (jsdom-tested; app pull request #2318, web/src/features/devices/SetupHubStates.test.tsx: ' + title + '; the rows are the service’s production rows, xcrun and agent-device; the strings the test does not assert follow the setup design and are not asserted). ', sec)
            sec = rep(sec, TAIL_OLD, 'The test renders the setup step with the service’s rows in jsdom; nothing was run in a browser.', i)
            if sec.count(PLANNED) != 1: fail(i + ': label')
            sec = sec.replace(PLANNED, BETA)
            return pin(sec)
        put(i, f)
    put('device-setup-unavailable', lambda sec: pin(rep(sec, UNAVAIL_OLD, UNAVAIL_NEW, 'device-setup-unavailable')))
    for p in pages:
        for i in SETUP:
            pages[p] = re.sub(r'(<a href="#%s">[^<]*?) \(Planned\)(</a>)' % re.escape(i), r'\1\2', pages[p])
        if bad(pages[p]) != bad(orig[p]): fail('HTML balance changed in ' + p)
        if dups(pages[p]) - dups(orig[p]): fail('new duplicate ids')
    if len(pages[P1].encode('utf-8')) >= 16600000: fail('page 1 over the size guard')
    for p in pages: print('%s %d -> %d' % (os.path.basename(p), len(orig[p].encode()), len(pages[p].encode())))
    if DRY: print('dry run: nothing written'); return
    for p in pages:
        if pages[p] != orig[p]:
            with open(p, 'w', encoding='utf-8', newline='') as fh: fh.write(pages[p])


main()
