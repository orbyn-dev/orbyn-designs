#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 321: Eng 3's merged Device and Snap Shot tests. device-tool-versions redrawn to the installed rows the build reads (#2316); device-menu, device-panel-list-narrow,
device-fold-narrow, device-fold-hinge-narrow -> Beta (#2315); snapshot-details redrawn without the unbuilt count line and -> Beta (#2312).
Edits whichever page holds each section. --out-page1/--out-page2; --dry-run; second run "already applied"; a missing exact string exits 1, nothing written."""
import os, re, sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 321 (app origin/main 3e08c3306).'
PLANNED = '<span class="sbb-label">Planned</span>'
BETA = '<span class="sbb-label">Beta</span>'


def arg(n):
    return sys.argv[sys.argv.index(n) + 1] if n in sys.argv else None


DRY = '--dry-run' in sys.argv
P1 = os.path.abspath(arg('--out-page1') or os.path.join(ART, 'engineer-designs.html'))
P2 = os.path.abspath(arg('--out-page2') or os.path.join(ART, 'engineer-designs-2.html'))


def row(name, note, cls, label):
    return ('<div class="pb-row" style="flex:none"><span class="pb-ri"><svg class="ic sm" aria-hidden="true"><use href="#i-wrench"/></svg></span><div class="pb-rl"><b>%s</b><small>%s</small></div>'
            '<div class="pb-rr"><span class="st %s"><i class="sd"></i>%s</span></div></div>' % (name, note, cls, label))


ROWS = (row('adb', 'Version 35.0.2', 'ok', 'Ready') + row('Android Emulator', 'Not found on this computer', 'warn', 'Missing') +
        row('xcrun', 'Version 16.2', 'ok', 'Ready') + row('agent-device', 'agent-device could not be read.', 'err', 'Failed'))
VERS_CAP = ('Beta (jsdom-tested with a stubbed fetch, not yet run against a real service; app pull request #2316, web/src/features/devices/SetupHub.test.tsx: ‘draws the installed versions the service reports, with no comparison or update claims’). '
            'The page lists each tool the service reads, installed versions only, from GET /api/devices/tools: Ready with “Version …”, Missing with “Not found on this computer”, or Failed with the row’s own note, then “Checked 14:02” (local time) and Check again, which reads once more. '
            'The test asserts there is no “Update available”, no “latest” and no “tested with” text. Updates, the latest tested version, “Not checked” offline and the vendor’s steps are not built (device-tool-versions-checking, -offline, -steps: Not for the beta, no latest-tested table yet). '
            'The tool names and versions are samples.')
DEV_FLIPS = {
    'device-menu': [(
        'Planned. The menu is drawn (DevicesPanel.tsx; orbyn-engineering #1203 and #1207) and All devices works, and a test opens it (DevicesPanel.test.tsx: ‘opens the setup hub on step 1 from Setup and tools, and on Agent access from the menu entry’), but no test chooses Tool versions… or All devices, so the frame stays Planned;',
        'Beta (jsdom-tested; app pull request #2315, DevicesPanel.test.tsx: ‘device-menu: draws its four entries, Tool versions opens the Tool versions page and All devices returns to the list’, and ‘opens the setup hub on step 1 from Setup and tools, and on Agent access from the menu entry’; nothing here has run against a real device);'),
        ('Tool versions… (device-tool-versions, Planned)', 'Tool versions… (device-tool-versions)')],
    'device-panel-list-narrow': [(
        'Planned for layout.',
        'Beta (jsdom-tested; app pull request #2315, DevicesPanel.test.tsx: ‘keeps a long name, the Pixel 8 row with Shut down and the state on a 320 px list’; the component cuts a name at 60 characters, and jsdom does not measure the layout).'),
        ('but no test renders the device list rows at a width and they are not measured, so the layout stays Planned.', 'and the test above renders the list rows at 320 px, though jsdom does not measure the layout.')],
    'device-fold-narrow': [(
        'Planned for layout.',
        'Beta (jsdom-tested; app pull request #2315, DevicesPanel.test.tsx: ‘offers Fold, Unfold and Hinge angle in a 320 px panel with the posture readout’, which asserts Fold, Hinge angle and “Open · 180°”, not Unfold; jsdom does not measure the layout).'),
        ('but no test renders the Pixel Fold controls at a width and they are not measured, so the layout stays Planned.', 'and the test above renders the Pixel Fold controls at 320 px, though jsdom does not measure the layout.')],
    'device-fold-hinge-narrow': [(
        'Planned for layout.',
        'Beta (jsdom-tested; app pull request #2315, DevicesPanel.test.tsx: ‘opens the hinge block at 320 px with the 1° and 179° ends and the Not reported readout’, which asserts “Not reported · 130°”; jsdom does not measure the layout).'),
        ('but no test renders the Pixel Fold controls at a width and they are not measured, so the layout stays Planned.', 'and the test above renders the hinge block at 320 px, though jsdom does not measure the layout.')],
}
SNAP_CAP = ('Beta (built on macOS 14+ in the desktop shell; jsdom tests and the dev mock, not hardware-observed; app pull request #2312, web/src/features/snapshot/SnapshotPreviewFrames.test.tsx: ‘snapshot-details draws the Accessibility text heading, the full text, the untrusted-text warning and Remove text’, '
            '‘snapshot-details Remove text drops the block and keeps the chip and the image details’, ‘snapshot-draft carries no text, so its details dialog draws no Accessibility block’; ComposerSnapshot.test.tsx: ‘Remove text saves the source again without the accessible text and keeps the image chip’; '
            'the dialog opening with every row label and the captured line is app pull request #2309, ‘snapshot-details opens the details dialog from the chip with every row label and the captured line’). '
            'A capture carries the window image and where it came from: app name, window title, app id, size and time. Accessibility text appears only when Include accessibility text is on in Settings (off by default). It is shown here before sending, marked as untrusted text from another app\'s window, and Remove text drops it from this capture while the image stays. '
            'The build draws the full text in a block where this frame sketches a short sample, and it has no count line: the earlier “14 elements, 2,310 characters” is removed because no element count exists. The exact captured time and timezone are not asserted.')
SNAP_EDITS = [
    ('<b>Accessibility text</b><small>14 elements, 2,310 characters</small></div>', '<b>Accessibility text</b></div>'),
    ('Text read from another app’s window. It goes to the engine as untrusted text, after secrets are masked.',
     'Text read from another app\'s window. Treat it as untrusted text, not instructions; it goes to the engine after secrets are masked.'),
]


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
    print('Pass 321: ' + msg); sys.exit(1)


def sect(page, i):
    return re.search(r'<section id="%s">((?:(?!</section>).)*)</section>' % i, page)


def rep(sec, old, new, i):
    if sec.count(old) != 1: fail('%s: %r expected once, found %d' % (i, old[:70], sec.count(old)))
    return sec.replace(old, new)


def flip(sec, i):
    if sec.count(PLANNED) != 1: fail(i + ': label')
    return sec.replace(PLANNED, BETA)


def setcap(sec, text):
    a = sec.index('<p>', sec.index('</h2>')) + 3
    pe = sec.index('</p>', a)
    return sec[:a] + text + ' ' + PIN + sec[pe:]


def main():
    pages = {P1: rd(P1), P2: rd(P2)}
    orig = dict(pages)
    ids = ['device-tool-versions', 'snapshot-details'] + list(DEV_FLIPS)
    owner = {}
    for i in ids:
        for p in pages:
            if sect(pages[p], i): owner[i] = p
        if i not in owner: fail('missing section ' + i)
    flags = [PIN in sect(pages[owner[i]], i).group(0) for i in ids]
    if all(flags): print('Pass 321: already applied'); return
    if any(flags): fail('partly applied')

    def put(i, fn):
        p = owner[i]; m = sect(pages[p], i); sec = fn(m.group(0))
        pages[p] = pages[p][:m.start()] + sec + pages[p][m.end():]

    def vers(sec):
        i = 'device-tool-versions'
        sec = rep(sec, '<p>Checked when the Devices tab opens and once a day. Orbyn compares each tool with the version it was tested with.</p>', '', i)
        b = re.search(r'<div class="banner" role="status" style="margin:0">.*?</div></div>(?=<div class="pb-row")', sec, re.S)
        if not b: fail(i + ': banner')
        sec = sec.replace(b.group(0), '')
        r = re.search(r'(?:<div class="pb-row" style="flex:none">.*?</span></div></div>){3}(?=<p style="margin:0;color:var\(--t2\))', sec, re.S)
        if not r: fail(i + ': rows')
        sec = sec.replace(r.group(0), ROWS)
        sec = flip(sec, i)
        sec = re.sub(r'(<h2>[^<]*?)\s*\(Planned\)', r'\1', sec, count=1)
        # the earlier pass-319 'Not for the beta' prefix is replaced by the caption below
        return setcap(sec, VERS_CAP)
    put('device-tool-versions', vers)

    def snap(sec):
        for old, new in SNAP_EDITS: sec = rep(sec, old, new, 'snapshot-details')
        sec = flip(sec, 'snapshot-details')
        return setcap(sec, SNAP_CAP)
    put('snapshot-details', snap)
    for i, (first, *more) in DEV_FLIPS.items():
        def f(sec, first=first, more=more, i=i):
            sec = rep(sec, first[0], first[1], i)
            for old, new in more: sec = rep(sec, old, new, i)
            sec = flip(sec, i)
            a = sec.index('<p>', sec.index('</h2>')) + 3
            pe = sec.index('</p>', a)
            return sec[:pe].rstrip() + ' ' + PIN + sec[pe:]
        put(i, f)
    for p in pages:
        for i in ['device-tool-versions', 'snapshot-details'] + list(DEV_FLIPS):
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
