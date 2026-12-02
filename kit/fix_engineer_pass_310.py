#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 310: Maintenance and About frames after app pull request #2296 (Eng 3's tests; app origin/main 1dba9b717).

Page 1: s-x-maint-updates-states, s-x-maint-updates-notify (caption only), s-x-maint-updates-notify-edge,
updater-signed-refused, updater-signed-refused-narrow, s-x-about-triage-error (Beta; stage drops the Platform and
Third-party notices rows and draws the built toast), s-x-about (stays Planned; caption says what is built and tested).
Page 2: s-x-maint-pause-failed (redrawn to the built copy: one sentence for 404 and 409, shown in the Last action row).
Each edit is an exact-string replacement that must match the stated number of times, else exit 1 with nothing written.
--out-page1/--out-page2/--out-crew use working copies; --dry-run writes nothing; second run "already applied".
"""
import os, re, sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 310 (app origin/main 1dba9b717).'
PR = 'app pull request #2296'
NB = ' Nothing was run in a browser. '
MS = 'MaintenanceStates.test.tsx'
LBL_PLANNED = '<span class="sbb-label">Planned</span>'
LBL_BETA = '<span class="sbb-label">Beta</span>'

STATES_PREFIX = ('Beta (jsdom-tested; ' + PR + ', ' + MS + ': ‘shows the Checking… spinner in place of the check button while a check is running’, '
                 '‘offers explicit download consent and never treats received bytes as verified readiness’, '
                 '‘shows the download with its percentage and no button, then Restart to update’, '
                 '‘offers Restart to update once the update is downloaded’, '
                 '‘says a failed check with Retry, and offline without offering the check’; '
                 'App.test.tsx: ‘says when updates aren\'t set up for this build’).' + NB)
STATES_TAIL = (' Not asserted: the Version row text of the Offline card (“up to date”), the reason after “Couldn’t check for updates.” '
               '(the test uses the service’s own text), the sidebar pill, and “This build has no update channel.”')

EDGE_PREFIX = ('Beta (jsdom-tested; hidden until an updater is configured; ' + PR + ', ' + MS + ': '
               '‘says an available update is waiting for a connection when offline, and disables the download’, '
               '‘shows Installing… with a disabled Restart to update while the update installs’, '
               '‘says an install failure by version, and Restart to update tries the install again’, '
               '‘keeps ready state disabled during active runs and distinguishes install failure from a check error’, '
               '‘uses renewed consent after a changed release and keeps the failed release in failure copy’, '
               '‘shows unknown-size transfer without a percentage and only the ready phase unlocks offline installation’).' + NB)
EDGE_TAIL = (' Install failed: the banner reads “Couldn’t install 0.43.0. Try again.” and the same Restart to update button tries the install again; '
             'there is no Retry button for an install. Not asserted: the changed-release banner sentence (the test asserts the Download update button and no Retry download), '
             'and the Active runs card with an update found rather than ready.')

REFUSED_PREFIX = ('Beta (jsdom-tested; hidden until a signed feed exists: the unsigned beta has no pubkey or endpoints; ' + PR + ', ' + MS + ': '
                  '‘goes from Preparing to a refused download, then Retry download asks the service again’).' + NB)
REFUSED_TAIL = (' Not asserted: that no reason line is drawn under the banner, the “0.42.1 · 0.43.0 is available” row text, and the shell’s refusal itself (Rust side, not in this test).')

NARROW_PREFIX = ('Beta (jsdom-tested; hidden until a signed feed exists: the unsigned beta has no pubkey or endpoints; ' + PR + ', narrowFrames.test.tsx, '
                 'describe ‘updater-signed-refused-narrow’: ‘keeps the refused download\'s banner and Retry download reachable at %i px’ for 320, 520 and 640 px).' + NB)
NARROW_TAIL = (' Not asserted: the 560 px wrap itself (jsdom has no layout; the test checks the banner text, the row text, the Retry download button and that no inline width passes the viewport), '
               'and that no reason line is drawn.')

TRIAGE_PREFIX = ('Beta (jsdom-tested; ' + PR + ', DesignSections.test.tsx: ‘says why triage couldn\'t start and opens no draft’).' + NB)
TRIAGE_TAIL = (' The frame no longer draws a Platform line or a Third-party notices row: the build has neither (DesignSections.test.tsx: ‘lists the five About rows the design draws, and the orbyn.dev link, with no platform line’). '
               'Not asserted: the toast’s look and place, and that nothing is sent on this path (the success test asserts no writes).')

ABOUT_PREFIX = ('Planned. Built and tested (' + PR + ', DesignSections.test.tsx): ‘starts triage by opening a draft holding the playbook, and sends nothing’; '
                '‘lists the five About rows the design draws, and the orbyn.dev link, with no platform line’. Not built: the Platform line and the Third-party notices row, '
                'both drawn here as Planned, so this frame stays Planned. The failed-start state is s-x-about-triage-error. ')

PAUSE_OLD = ('Planned. When the process has ended the toast says “Couldn’t pause it. That process has ended.” When the process id now belongs to another process, it says '
             '“Couldn’t pause it. That isn’t the same process any more.” Resume says “Couldn’t resume it.” with the same two reasons. The list is read again after a failure so the row goes or changes. '
             'Wording was sent to Eng 4 (orbyn-engineering session) on 30 Nov 2026. ')
PAUSE_NEW = ('Beta (jsdom-tested; ' + PR + ', ' + MS + ': ‘says the process has ended when pause answers %i, and reads the list again’ (404 and 409), '
             '‘shows the service\'s own reason when a pause is refused’, ‘says a resume has ended too’).' + NB +
             'The build has one sentence for a 404 and a 409 alike: “Couldn’t pause it. That process has ended.” It has no separate sentence for a reused process id. '
             'Resume says “Couldn’t resume it.” and then the same ended sentence, or the service’s own reason for any other failure. The text shows in the Last action row below the process list, not as a toast. '
             'The list is read again after a failure so the row goes or changes. Not asserted: the row’s look, and that the read-again list is drawn in this exact moment (the test checks the Pause button goes). ')

# id -> dict(page, prefix, drop (caption start to remove), label: 'flip' | 'add' | None, subs [(old, new, count)], pin)
F = {
    's-x-maint-updates-states': dict(page=1, label='flip', prefix=STATES_PREFIX, drop=None, subs=[
        ('The other cards are the build that has a feed (Planned).', 'The other cards are the build that has a feed; the unsigned beta has none.' + STATES_TAIL, 1),
        ('Updates aren’t set up for this build.', 'Updates aren\'t set up for this build.', 2)]),
    's-x-maint-updates-notify': dict(page=1, label=None, prefix='', drop=None, pin=False, subs=[
        ('‘serializes download clicks…’). Nothing was run in a browser; the tests are jsdom only. Retry download is never asserted as present in any test. ',
         '‘serializes download clicks…’, ‘offers Retry download, not Download update, once a download has failed’; ' + PR + '). Nothing was run in a browser. ', 1),
        ('Pass 300 (app origin/main d237f2b0a).', PIN, 1)]),
    's-x-maint-updates-notify-edge': dict(page=1, label='flip', prefix=EDGE_PREFIX, drop=None, subs=[
        ('>not built</span>', '>refresh and edge not built</span>', 1),
        ('the app has no edge or channel concept.', 'the app has no edge or channel concept.' + EDGE_TAIL, 1)]),
    'updater-signed-refused': dict(page=1, label='flip', prefix=REFUSED_PREFIX, drop=None, subs=[
        ('Built, hidden: the unsigned beta has no update feed (pubkey and endpoints are empty), so this card is the build that has one, as in s-x-maint-updates-notify. ',
         'The unsigned beta has no update feed (pubkey and endpoints are empty), so this card is the build that has one, as in s-x-maint-updates-notify. ', 1),
        ('(docs/releasing.md). The restart is never offered for a refused release.', '(docs/releasing.md). The restart is never offered for a refused release.' + REFUSED_TAIL, 1)]),
    'updater-signed-refused-narrow': dict(page=1, label='flip', prefix=NARROW_PREFIX, drop=None, subs=[
        ('Built, hidden: the unsigned beta has no update feed (pubkey and endpoints are empty), so this card is the build that has one, as in s-x-maint-updates-notify. ',
         'The unsigned beta has no update feed (pubkey and endpoints are empty), so this card is the build that has one, as in s-x-maint-updates-notify. ', 1),
        ('Same states as updater-signed-refused.', 'Same states as updater-signed-refused.' + NARROW_TAIL, 1)]),
    's-x-about-triage-error': dict(page=1, label='add', prefix=TRIAGE_PREFIX, drop=None, subs=[
        ('<div class="kv"><span>Platform<span class="st planned" style="margin-left:8px"><i class="sd"></i>Planned</span></span><b>macOS 15.2</b></div>', '', 1),
        ('<div class="srow"><div class="lab2"><b>Third-party notices</b><span class="st planned"><i class="sd"></i>Planned</span><small>Terminal completions use open command specs (MIT).</small></div><span class="ghost">View</span></div>', '', 1),
        ('Couldn’t start triage: the service didn’t answer.', 'Couldn\'t start triage: The playbook is missing.', 1),
        ('No thread draft opens and nothing is sent.', 'No thread draft opens and nothing is sent.' + TRIAGE_TAIL, 1)]),
    's-x-about': dict(page=1, label=None, prefix=ABOUT_PREFIX, drop=None, subs=[]),
    's-x-maint-pause-failed': dict(page=2, label='flip', prefix='', drop=None, subs=[
        (PAUSE_OLD, PAUSE_NEW, 1),
        ('<div class="toast static" role="status" style="margin-top:14px"><span class="fail"><svg class="ic sm"><use href="#i-x"/></svg></span>Couldn’t pause it. That process has ended.</div>',
         '<div class="srow"><div class="lab2"><b>Last action</b></div><span class="t3" style="font-size:12px">Couldn’t pause it. That process has ended.</span></div>', 1)]),
}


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
    print('Pass 310: ' + msg); sys.exit(1)


def apply(page, pg):
    spans = {}
    for i, v in F.items():
        if v['page'] != pg: continue
        m = re.search(r'<section id="%s">.*?</section>' % re.escape(i), page, re.S)
        if not m: fail('missing section ' + i)
        spans[i] = m
    out = page
    for i in sorted(spans, key=lambda k: -spans[k].start()):
        sec = spans[i].group(0)
        v = F[i]
        hm = re.search(r'<h2>.*?</h2>', sec, re.S)
        h2 = hm.group(0)
        if v['label'] == 'flip':
            if h2.count(LBL_PLANNED) != 1: fail(i + ': Planned label expected once')
            h2n = h2.replace(LBL_PLANNED, LBL_BETA)
        elif v['label'] == 'add':
            if 'sbb-label">Planned' in h2 or 'sbb-label">Beta' in h2: fail(i + ': expected no status label')
            h2n = h2.replace('</h2>', LBL_BETA + '</h2>')
        else:
            h2n = h2
        h2n = h2n.replace(' (Planned)', '')
        sec = sec[:hm.start()] + h2n + sec[hm.end():]
        cm = re.search(r'</h2>\s*<p>', sec)
        if not cm: fail(i + ': caption paragraph')
        for a, b, n in v['subs']:
            if sec.count(a) != n: fail('%s: %r expected %d times, found %d' % (i, a[:70], n, sec.count(a)))
            sec = sec.replace(a, b)
        cm = re.search(r'</h2>\s*<p>', sec)
        if v['prefix']:
            sec = sec[:cm.end()] + v['prefix'] + sec[cm.end():]
        if v.get('pin', True):
            pe = sec.find('</p>', cm.end())
            if pe < 0: fail(i + ': no caption end')
            sec = sec[:pe] + ' ' + PIN + sec[pe:]
        out = out[:spans[i].start()] + sec + out[spans[i].end():]
    return out


def main():
    p1, p2 = rd(P1), rd(P2)
    def done(i, v):
        m = re.search(r'<section id="%s">.*?</section>' % re.escape(i), p1 if v['page'] == 1 else p2, re.S)
        return bool(m) and 'Pass 310 (app origin/main' in m.group(0)
    if all(done(i, v) for i, v in F.items()):
        print('Pass 310: already applied'); return
    if any(done(i, v) for i, v in F.items()): fail('partly applied; refusing to run')
    n1, n2 = apply(p1, 1), apply(p2, 2)
    for i, v in F.items():  # TOC link text on page 1 may carry (Planned)
        if v['page'] == 1 and v['label']:
            n1 = re.sub(r'(<a href="#%s">[^<]*?) \(Planned\)(</a>)' % re.escape(i), r'\1\2', n1)
    if bad(n1) != bad(p1) or bad(n2) != bad(p2): fail('HTML balance changed')
    if dups(n1) - dups(p1) or dups(n2) - dups(p2): fail('new duplicate ids')
    if len(n1.encode('utf-8')) >= 16600000: fail('page 1 over the size guard')
    print('crew-designs.html %d (unchanged)' % len(rd(PC).encode('utf-8')))
    print('engineer-designs.html %d -> %d; engineer-designs-2.html %d -> %d' % (len(p1.encode()), len(n1.encode()), len(p2.encode()), len(n2.encode())))
    if DRY: print('dry run: nothing written'); return
    for p, t in ((P1, n1), (P2, n2)):
        with open(p, 'w', encoding='utf-8', newline='') as f: f.write(t)
    print('written')


main()
