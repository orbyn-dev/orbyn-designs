#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 301: the 34 Snap Shot frame sections (ids starting snapshot-), checked against Eng 3's read-only audit of app
origin/main d237f2b0a. Each frame becomes Beta (a test asserts the state and the drawn text matches the built text), stays
Planned with the reason (no test, or the stage draws text the built app does not), or says Not for the beta (Windows/Linux).
Edits the section whose id matches, on engineer-designs.html (or engineer-designs-2.html when the id is there). Captions only,
plus the label of a frame flipped to Beta; no stage is redrawn.
--out-page1/--out-page2/--out-crew use working copies; --dry-run writes nothing; second run "already applied";
a missing exact string exits 1 with nothing written.
"""
import os, re, sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 301 (app origin/main d237f2b0a).'
LIMIT1 = 16600000

HW = 'built on macOS 14+ in the desktop shell; drawn in jsdom tests and on the dev mock, not hardware-observed'
HWP = 'Built on macOS 14+ in the desktop shell; drawn in jsdom tests and on the dev mock, not hardware-observed. '
NOTEST = 'Planned, built on macOS 14+ but no test covers this state (jsdom has no layout for the narrow ones). '
NOTBETA = ('Not for the beta: Snap Shot capture exists only on macOS 14+; on Windows and Linux the shell answers supported:false '
           'and Snap Shot is hidden. ')
CS = 'ComposerSnapshot.test.tsx'
RT = 'runtime.test.ts'
SEC = 'SnapshotSection.test.tsx'
DLG = 'SnapshotSetupDialog.test.tsx'
PRV = 'SnapshotPreview.test.tsx'
DRF = 'DraftSnapshot.test.tsx'
OFFSENT = '“Off until you turn it on.”'
DIFF_ON = ('the Snap Shot row draws a second sentence, ' + OFFSENT + ', after the built description “Capture the window in front of Orbyn '
           'and add it to a draft. You send it yourself.”, which the built text does not have')
SETUP_DIFF = ('the dialog draws an Accessibility row with an Allow Accessibility button, which the built dialog does not have '
              '(' + DLG + ': ‘offers no Allow Accessibility button and no Accessibility row’), and several of its lines differ from the built ones '
              '(the test-capture line says the image is dropped, the built line says it is a draft in the composer)')
SAME = ' Before any click this frame and %s draw the same dialog in the mock, so the tests cannot tell them apart.'


def beta(tests, sentence, repl=()):
    return {'label': 'Beta', 'head': 'Beta (' + HW + '; ' + tests + '). ', 'repl': list(repl), 'tail': sentence}


def planned(head, tail='', repl=()):
    return {'label': None, 'head': head, 'repl': list(repl), 'tail': tail}


def failed_beta(reason, title, body_note):
    return beta(CS + ': ‘says what a ' + reason + ' failure means and keeps the draft unchanged’; ' + RT + ': ‘says what a ' + reason +
                ' failure means’',
                'The tests assert the title ' + title + ' only; ' + body_note)


FRAMES = {
    'snapshot-settings-off': beta(
        PRV + ': ‘draws a settings frame from the mock’; ' + SEC + ': ‘starts off with one switch, no shortcut and the contract default chord stored’',
        'The tests assert the Snap Shot switch is off, the Settings heading, the off description and no Shortcut row; the Accessibility and '
        'Screen Recording rows and the “Desktop app · applies to this computer” line are not asserted.',
        [(' Planned: no capture code exists yet.', '')]),
    'snapshot-settings': planned(
        NOTEST,
        'The frame also draws ' + OFFSENT + ' after the Snap Shot description and “2 added” for the apps list; the built page has no such '
        'sentence and says “None added” here.',
        [(' Planned: the app has no capture code yet, so none of these does anything today.', '')]),
    'snapshot-settings-shortcut': planned(
        'Planned: tests cover the recorder (' + SEC + ': ‘refuses a chord with no modifier and keeps recording’; ‘shows both Shift keys and the '
        'modifier pair as disabled choices marked Planned, with the reason’), but ' + DIFF_ON + '. ' + HWP,
        'The tests do not assert “Press the new shortcut”, Cancel or the Shortcut description.'),
    'snapshot-settings-conflict': planned(
        'Planned: a test covers this state (' + SEC + ': ‘shows a shortcut the shell could not register, its reason, and asks it to try again’), but ' +
        DIFF_ON + '. ' + HWP,
        'The test asserts the reason as “Another app uses Cmd+Shift+9.” and the Try again action; the frame draws “Another app uses ⌘⇧9.”, and '
        'the second sentence is not asserted.'),
    'snapshot-settings-excluded': planned(
        'Planned: tests cover the list (' + SEC + ': ‘shows the built-in apps as read-only and adds and removes a person\'s app’; ‘refuses a 65th '
        'entry and one over 255 characters’), but ' + DIFF_ON + '. ' + HWP,
        'The tests do not assert the intro line, “Added by you”, “No apps added.”, the count line or the “2 added” label.'),
    'snapshot-settings-accessibility': planned(
        'Planned: tests cover this state (' + PRV + ': ‘draws the settings accessibility frame without the setup dialog’; ' + SEC +
        ': ‘does not offer an Allow Accessibility action’), but the banner draws an Allow Accessibility button that these tests assert is not '
        'offered, it lacks the built second sentence “Turn Orbyn on under System Settings › Privacy & Security › Accessibility; Orbyn never grants it '
        'itself.”, and ' + DIFF_ON + '. ' + HWP,
        'The tests do not assert the Set up description or the permission rows.',
        [('The button opens System Settings and Orbyn reads the answer back; it never grants anything itself.',
          'There is no Allow Accessibility button: the banner says to turn Orbyn on under System Settings › Privacy & Security › Accessibility, '
          'and Orbyn never grants it itself.')]),
    'snapshot-settings-windows': planned(NOTBETA),
    'snapshot-settings-linux': planned(NOTBETA),
    'snapshot-settings-off-narrow': planned(NOTEST),
    'snapshot-settings-narrow': planned(NOTEST),
    'snapshot-settings-excluded-narrow': planned(NOTEST),
    'snapshot-composer-button': beta(
        CS + ': ‘calls snapshot_capture on the person\'s click’; ‘is not there with no shell’; ‘is not there when the shell answers supported:false’; '
        '‘is not there while the setting is off’',
        'The tests assert the button found by the name Snap Shot, that a click sends snapshot_capture, and that it is absent with no shell, with '
        'supported:false and while the setting is off; the title and the ⌘⇧9 hint are not asserted.'),
    'snapshot-composer-button-narrow': planned(NOTEST),
    'snapshot-draft': beta(
        PRV + ': ‘draws a captured draft chip from the mock\'s ready event’',
        'The test asserts the chip title Snap Shot · Safari and the line Not sent yet · Acme · Sign in on this frame; the size and time are not '
        'asserted. The Planned pill on the chip is what the built chip draws.'),
    'snapshot-details': planned(
        'Planned: a test opens this dialog (' + CS + ': ‘shows app name, title and accessible text as text only’), but it does not assert the row '
        'labels, and the frame draws an Accessibility text block (“14 elements, 2,310 characters”, Remove text) that the dev mock\'s capture '
        'does not produce, so the audit does not confirm those strings. ' + HWP,
        'The test asserts the values as text, the untrusted-text warning and no image or link.'),
    'snapshot-capturing': planned(
        'Planned: a test covers this state (' + CS + ': ‘cancels a capture with snapshot_discard and ignores its late ready’), but the frame titles '
        'the chip “Snap Shot · Safari” and the built capturing chip says only “Snap Shot”. ' + HWP,
        'The test asserts “Capturing · gives up after 10 seconds”, that Cancel capture sends snapshot_discard and that the text is gone after.'),
    'snapshot-captured': beta(
        RT + ': ‘takes the capture on ready and hands it to the target’; ' + CS + ': ‘takes, uploads, writes the source and shows a draft chip, and sends nothing’',
        'The tests assert the exact toast text and its done kind, the chip title Snap Shot · Safari and the line Not sent yet · Acme · Sign in; the '
        '120 ms flash, the sound and the chip’s Remove are not asserted. The built toast names the thread by its title; the preview hard-codes '
        'Fix login redirect.'),
    'snapshot-no-thread': beta(
        RT + ': ‘says the capture went to the new-thread composer’; ' + DRF + ': ‘holds a capture as a draft chip and uploads and sources it only when the person sends’',
        'The tests assert the exact toast text and the chip title Snap Shot · Safari; the chip’s second line is not asserted.'),
    'snapshot-excluded': beta(
        CS + ': ‘shows the exclusion text with the app name and no window’; ' + RT + ': ‘names only the excluded app, never the window’',
        'The tests assert “Not captured: 1Password” and that no window title appears; the sentence “Snap Shot keeps nothing from a window of a '
        'password manager or of Orbyn itself.” and the Open Settings action are not asserted.'),
    'snapshot-excluded-narrow': planned(NOTEST),
    'snapshot-failed': planned(
        'Planned: tests cover this toast (' + CS + ': ‘says what a permission failure means and keeps the draft unchanged’; ' + RT +
        ': ‘says what a permission failure means’; ‘offers Screen Recording setup from a permission failure now that setup is built’), but the frame '
        'draws two actions, Allow Screen Recording and Set up Snap Shot…, and the built toast has one, Allow Screen Recording. ' + HWP,
        'The tests assert the title Screen Recording is not allowed and the action label Allow Screen Recording; the body sentence is not asserted.'),
    'snapshot-failed-no-window': failed_beta('no_window', 'No window to capture', 'the body sentence is not asserted.'),
    'snapshot-failed-too-large': failed_beta('too_large', 'That window is too large', 'the body sentence is not asserted.'),
    'snapshot-failed-timeout': failed_beta('timeout', 'The capture timed out', 'the body sentence is not asserted.'),
    'snapshot-failed-error': failed_beta('capture_error', 'Could not capture',
                                         'the body sentence and the Set up Snap Shot… action are not asserted.'),
    'snapshot-failed-narrow': planned(NOTEST),
    'snapshot-setup-mac': planned(
        'Planned: a test covers this dialog (' + DLG + ': ‘has the mac rows, the test capture, and closes with Done’), but ' + SETUP_DIFF + '. ' + HWP,
        'The test asserts the Screen Recording row, no Accessibility row, no restart note, that Test capture sends test_capture and that Done closes.' + SAME % 'snapshot-setup-granted',
        [('It reads both permissions without asking for them. Screen Recording is required; Accessibility is optional and only matters for accessibility text.',
          'It reads Screen Recording without asking for it. Screen Recording is required; the built dialog has no Accessibility row.'),
         ('Shown with Screen Recording allowed, Accessibility not, and the shortcut registered.',
          'Shown with Screen Recording allowed and the shortcut registered.')]),
    'snapshot-setup-asked': planned(
        'Planned: tests cover this state (' + DLG + ': ‘calls snapshot_setup and only shows what the shell reads back’; ‘shows the restart note until '
        'Screen Recording is granted’), but ' + SETUP_DIFF + ', and it lacks the built restart note. ' + HWP,
        'The tests assert Not granted., that the click sends allow_screen_recording, Waiting and then Granted after a re-read; the waiting sentence is '
        'not asserted. Before the click this frame and snapshot-setup-denied are the same state in the mock.'),
    'snapshot-setup-denied': planned(
        'Planned: a test covers this state (' + DLG + ': ‘shows the restart note until Screen Recording is granted’), but ' + SETUP_DIFF +
        ', and its intro, Screen Recording line and note differ from the built ones. ' + HWP,
        'The test asserts the restart note and the Allow Screen Recording flow; “Available once Screen Recording is allowed.” and the disabled Test '
        'capture button are not asserted. Before any click this frame and snapshot-setup-asked are the same state in the mock.'),
    'snapshot-setup-accessibility': planned(
        'Planned: tests cover this dialog (' + DLG + ': ‘offers no Allow Accessibility button and no Accessibility row’; ' + SEC +
        ': ‘does not offer an Allow Accessibility action’), and they assert the opposite of the frame: it draws an Accessibility row with a Waiting '
        'state and a Turn off the text button, which the built dialog does not have. ' + HWP,
        'The tests also assert no Turn off the text button.',
        [('As with Screen Recording, Orbyn opens the pane, waits and reads the answer back.',
          'The built dialog shows only the Screen Recording, Shortcut and Test capture rows here, because its Accessibility row is behind a flag that is off.')]),
    'snapshot-setup-granted': planned(
        'Planned: a test covers this dialog (' + DLG + ': ‘has the mac rows, the test capture, and closes with Done’), but ' + SETUP_DIFF + '. ' + HWP,
        'The test asserts the Screen Recording row, no Accessibility row, no restart note, that Test capture sends test_capture and that Done closes; '
        'the strings after the click (Works, Test again, “Captured once…”) are not asserted by any test.' + SAME % 'snapshot-setup-mac',
        [('Nothing was added to a draft. ',
          'The built test capture adds a draft chip to the composer, and nothing is sent until the person sends it. ')]),
    'snapshot-setup-windows': planned(NOTBETA),
    'snapshot-setup-narrow': planned(NOTEST),
    'snapshot-narrow': planned(NOTEST),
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
    print('Pass 301: ' + msg); sys.exit(1)


SEC_RE = r'<section id="%s">(?:(?!</section>).)*</section>'
CAP_RE = re.compile(r'(</h2><p>)((?:(?!</p>).)*)(</p>)', re.S)


def locate(pages, i):
    for k, text in pages.items():
        m = re.search(SEC_RE % re.escape(i), text, re.S)
        if m: return k, m
    fail('missing section ' + i)


TOAST_PILLS = ('<span class="st planned" style="margin-left:8px"><i class="sd"></i>Planned</span>',
               '<span class="st planned" style="margin-left:8px;vertical-align:middle">Planned</span>')


def main():
    pages = {'p1': rd(P1), 'p2': rd(P2)}
    orig = dict(pages)
    spans = {i: locate(pages, i) for i in FRAMES}
    allids = re.findall(r'<section id="(snapshot-[^"]*)"', pages['p1'] + pages['p2'])
    if set(allids) != set(FRAMES): fail('snapshot ids on the pages differ from the table: %s' % sorted(set(allids) ^ set(FRAMES)))
    if all(PIN in spans[i][1].group(0) for i in FRAMES):
        print('Pass 301: already applied (engineer-designs.html %d bytes)' % len(pages['p1'].encode('utf-8'))); return
    for k in ('p1', 'p2'):
        todo = sorted((i for i in FRAMES if spans[i][0] == k), key=lambda i: -spans[i][1].start())
        out = pages[k]
        for i in todo:
            m = spans[i][1]
            sec = m.group(0)
            f = FRAMES[i]
            if PIN in sec: fail(i + ': pin present in a partly applied section')
            cm = CAP_RE.search(sec)
            if not cm: fail(i + ': caption paragraph missing')
            cap = cm.group(2)
            for old, new in f['repl']:
                if cap.count(old) != 1: fail('%s: caption text expected once: %s' % (i, old[:60]))
                cap = cap.replace(old, new)
            newcap = f['head'] + cap + (' ' + f['tail'] if f['tail'] else '') + ' ' + PIN
            newcap = re.sub(r'  +', ' ', newcap)
            sec = sec[:cm.start(2)] + newcap + sec[cm.end(2):]
            if f['label'] == 'Beta':
                if sec.count('<span class="sbb-label">Planned</span>') != 1: fail(i + ': label expected once')
                sec = sec.replace('<span class="sbb-label">Planned</span>', '<span class="sbb-label">Beta</span>')
                sec = re.sub(r'( \(Planned\))(</h2>)', r'\2', sec, count=1)
                # the built web draws a Planned pill only on the chip and the settings group, never on a toast or the new-thread empty state
                n_pill = sum(sec.count(x) for x in TOAST_PILLS)
                for x in TOAST_PILLS: sec = sec.replace(x, '')
                if n_pill:
                    sec = sec.replace(' ' + PIN, ' The stage drew a Planned pill on the toast (and on the new-thread empty state); the built web draws it only on the chip and the settings group, so the pill is removed here. ' + PIN, 1)
                out_toc = re.compile(r'(<a href="#%s">[^<]*?) \(Planned\)(</a>)' % re.escape(i))
            out = out[:m.start()] + sec + out[m.end():]
            if f['label'] == 'Beta':
                out = out_toc.sub(r'\1\2', out)
        pages[k] = out
    for k in ('p1', 'p2'):
        if bad(pages[k]) != bad(orig[k]): fail('HTML balance changed on ' + k)
        if dups(pages[k]) - dups(orig[k]): fail('new duplicate ids on ' + k)
    if len(pages['p1'].encode('utf-8')) >= LIMIT1: fail('page 1 over the size guard')
    print('crew-designs.html %d (unchanged)' % len(rd(PC).encode('utf-8')))
    for k, p in (('p1', P1), ('p2', P2)):
        print('%s %d -> %d' % (os.path.basename(p), len(orig[k].encode('utf-8')), len(pages[k].encode('utf-8'))))
    if DRY: print('dry run: nothing written'); return
    for k, p in (('p1', P1), ('p2', P2)):
        if pages[k] != orig[k]:
            with open(p, 'w', encoding='utf-8', newline='') as f: f.write(pages[k])


main()
