#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 317: Device and host frames against the app's tests (Designer's own source audit, app origin/main 36579c5d6).
Flips device-setup-unavailable and device-tool-versions-unavailable to Beta (jsdom tests of the production-visible states); corrects the Devices-tab wording in
device-agent-off/-permission-revoked and the stale device-menu caption; corrects the Claude rewind notes in host-claude-history-outcomes(-narrow) to the build's words.
Edits whichever page holds each section. --out-page1/--out-page2; --dry-run; second run "already applied"; a missing exact string exits 1, nothing written."""
import os, re, sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 317 (app origin/main 36579c5d6).'


def arg(n):
    return sys.argv[sys.argv.index(n) + 1] if n in sys.argv else None


DRY = '--dry-run' in sys.argv
P1 = os.path.abspath(arg('--out-page1') or os.path.join(ART, 'engineer-designs.html'))
P2 = os.path.abspath(arg('--out-page2') or os.path.join(ART, 'engineer-designs-2.html'))
NATIVE_OLD = 'the same dialog and the same note, “Rewound to an earlier point.”.'
NATIVE_NEW = ('the same dialog, and the thread says “Went back to before this message. Claude Code continues in its own session from there.” '
              '(web/src/product/timeline/projection.ts; projection.test.ts: ‘says went back only for a native rewind, naming the engine’).')
HANDOFF_OLD = 'a handoff, as today. No message says so.'
HANDOFF_NEW = 'a handoff, as today: the thread says “Continued from before this message in a new session. Claude Code was given the earlier conversation as text, not its own history.” (same test).'
HOST_OLD = 'Host or not: the same thread, the same dialog, the same note.'
HOST_NEW = 'Host or not: the same thread and the same dialog; the note says “Went back…” only for a native rewind and the handoff sentence otherwise.'
HOST_EDITS = [(NATIVE_OLD, NATIVE_NEW, 1), (HANDOFF_OLD, HANDOFF_NEW, 1), (HOST_OLD, HOST_NEW, 1)]
AGENT_NEW = 'Turn on Agent access in the Devices tab ⋯ › Agent access'
EDITS = {  # id -> [(old, new, count)], Beta flips listed in BETA
    'device-setup-unavailable': [(
        'Planned (H21): no tool check, install or access route exists.',
        'Beta (jsdom-tested; app pull request #2157, SetupHub.test.tsx: ‘says the setup is Planned and keeps Continue shut when the service has no tool route either’): the test asserts the first clause of the Planned line and that Continue stays shut, run on Android; '
        'the Check again answer “Tool checks are Planned. The service has no such route yet.” is not asserted. No tool check, install or access route exists. Nothing was run in a browser.', 1)],
    'device-tool-versions-unavailable': [(
        'Planned (H31): the service has no tool version check, so no row here can come from real data (device-tool-versions draws the rows against the mock).',
        'Beta (jsdom-tested; app pull request #1203, SetupHub.test.tsx: ‘says tool versions are Planned without drawing rows in production’): the test asserts the first clause of the line and no rows; the Planned pill and the disabled Check now are not asserted. '
        'The service has no tool version check, so no row can come from real data (device-tool-versions draws the rows against the mock). Nothing was run in a browser.', 1)],
    'device-agent-off': [('Turn on Agent access in the Device tab, or open', AGENT_NEW + ', or open', 1)],
    'device-agent-permission-revoked': [
        ('Turn access on in the Device tab if you want me to continue.', AGENT_NEW + ' if you want me to continue.', 1),
        ('“Turn access on in the Device tab”', '“' + AGENT_NEW + '”', 1)],
    'device-menu': [(
        'but no web test opens the Devices menu or chooses Setup and tools…, Tool versions… or All devices, so the frame stays Planned',
        'and a test opens it (DevicesPanel.test.tsx: ‘opens the setup hub on step 1 from Setup and tools, and on Agent access from the menu entry’), but no test chooses Tool versions… or All devices, so the frame stays Planned', 1)],
    'host-claude-history-outcomes': HOST_EDITS,
    'host-claude-history-outcomes-narrow': HOST_EDITS,
}
BETA = {'device-setup-unavailable', 'device-tool-versions-unavailable'}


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
    print('Pass 317: ' + msg); sys.exit(1)


def sect(page, i):
    return re.search(r'<section id="%s">((?:(?!</section>).)*)</section>' % i, page)


def main():
    pages = {P1: rd(P1), P2: rd(P2)}
    orig = dict(pages)
    owner = {}
    for i in EDITS:
        for p in pages:
            if sect(pages[p], i): owner[i] = p
        if i not in owner: fail('missing section ' + i)
    flags = [PIN in sect(pages[owner[i]], i).group(0) for i in EDITS]
    if all(flags): print('Pass 317: already applied'); return
    if any(flags): fail('partly applied')
    for i, edits in EDITS.items():
        p = owner[i]; m = sect(pages[p], i); sec = m.group(0)
        for old, new, c in edits:
            if sec.count(old) != c: fail('%s: %r expected %d, found %d' % (i, old[:70], c, sec.count(old)))
            sec = sec.replace(old, new)
        if i in BETA:
            if sec.count('<span class="sbb-label">Planned</span>') != 1: fail(i + ': label')
            sec = sec.replace('<span class="sbb-label">Planned</span>', '<span class="sbb-label">Beta</span>')
        a = sec.index('<p>', sec.index('</h2>')) + 3
        pe = sec.index('</p>', a)
        sec = sec[:pe].rstrip() + ' ' + PIN + sec[pe:]
        pages[p] = pages[p][:m.start()] + sec + pages[p][m.end():]
    for p in pages:
        if bad(pages[p]) != bad(orig[p]): fail('HTML balance changed in ' + p)
        if dups(pages[p]) - dups(orig[p]): fail('new duplicate ids')
    if len(pages[P1].encode('utf-8')) >= 16600000: fail('page 1 over the size guard')
    for p in pages: print('%s %d -> %d' % (os.path.basename(p), len(orig[p].encode()), len(pages[p].encode())))
    if DRY: print('dry run: nothing written'); return
    for p in pages:
        if pages[p] != orig[p]:
            with open(p, 'w', encoding='utf-8', newline='') as fh: fh.write(pages[p])


main()
