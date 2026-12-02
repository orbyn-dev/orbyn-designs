#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 309: the Snap Shot frame sections (ids starting snapshot-) after app pull request #2295 (merge commit 59a389dd9, app
origin/main 1dba9b717), which added web/src/features/snapshot/SnapshotPreviewFrames.test.tsx and made the mock draw
snapshot-setup-mac with Screen Recording allowed and Accessibility not. Each frame still Planned from pass 301 becomes Beta when a
named test asserts its state and the stage text now matches the built text (stage differences are fixed by plain text/markup
replacements, the setup dialogs are rebuilt from the built dialog's rows), or stays Planned with the exact remaining reason.
Four frames already Beta get their "not asserted" sentences corrected. The Windows/Linux frames and the other Planned frames are
not touched.
Edits the section whose id matches, on engineer-designs.html (or engineer-designs-2.html when the id is there).
--out-page1/--out-page2/--out-crew use working copies; --dry-run writes nothing; second run "already applied";
a missing exact string exits 1 with nothing written.
"""
import os, re, sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 309 (app origin/main 1dba9b717).'
OLDPIN = 'Pass 301 (app origin/main d237f2b0a).'
LIMIT1 = 16600000

HW = 'built on macOS 14+ in the desktop shell; drawn in jsdom tests and on the dev mock, not hardware-observed'
NOTEST = 'Planned, built on macOS 14+ but no test covers this state (jsdom has no layout for the narrow ones). '
HWMARK = 'not hardware-observed. '
PRF = 'SnapshotPreviewFrames.test.tsx'
SEC = 'SnapshotSection.test.tsx'
CS = 'ComposerSnapshot.test.tsx'
DLG = 'SnapshotSetupDialog.test.tsx'
PRV = 'SnapshotPreview.test.tsx'


def pr(title):
    return 'app pull request #2295, ' + PRF + ': ‘' + title + '’'


NARROW = (' This narrow frame is asserted by the same text as the wide frame plus its id in the document title; jsdom has no layout, '
          'so widths, margins and wrapping are not asserted.')
NOHEAD = ' The narrow stage has no “Settings” heading, which the preview page draws above the group.'
OFFSENT = ' Off until you turn it on.'
APOS_OLD = ('Also read the window’s text and attach it. Off by default: it sends what is in another app’s window. Needs Accessibility.')
APOS_NEW = ("Also read the window's text and attach it. Off by default: it sends what is in another app's window. Needs Accessibility.")
STAGE_ON = [(OFFSENT, '', 1), (APOS_OLD, APOS_NEW, 1)]
STAGE_FIX = ('In pass 309 the stage lost the sentence “Off until you turn it on.” after the Snap Shot description, which the build does '
             'not draw, and its curly apostrophes became the straight ones the build uses.')
CHROME = ('The Command line tool row belongs to the app’s own Desktop app group; the preview page does not draw it and the test does not '
          'assert it.')
CUT_BELOW = 'The stage ends after the %s row; the rows below it are not drawn in this frame.'

TOAST_PILL = '<span class="st planned" style="margin-left:8px"><i class="sd"></i>Planned</span>'


# ---- the built setup dialog, from SnapshotSetupDialog.tsx ----
def _row(icon, title, small, right, rr=''):
    return ('<div class="pb-row"><span class="pb-ri"><svg class="ic sm" aria-hidden="true"><use href="#%s"/></svg></span>'
            '<div class="pb-rl"><b>%s</b><small>%s</small></div><div class="pb-rr"%s>%s</div></div>' % (icon, title, small, rr, right))


D_H3 = '<h3 style="margin:0;font-size:16px;font-weight:600">Set up Snap Shot</h3>'
D_INTRO = ('<p style="margin:0;font-size:12.5px;color:var(--t3);line-height:1.5">Snap Shot captures the window in front of Orbyn and '
           'adds it to your draft. macOS has to allow Screen Recording; Orbyn only opens System Settings and checks the answer.</p>')
D_COL = ' style="flex-direction:column;align-items:flex-end;gap:6px"'
D_SR_OK = _row('i-scan', 'Screen Recording', 'Granted by macOS',
               '<span class="pillx"><svg class="ic sm" aria-hidden="true"><use href="#i-check"/></svg>Granted</span>')
D_SR_NO = _row('i-scan', 'Screen Recording', 'Not granted.', '<span class="pillx">Not granted</span><span class="btn">Allow Screen Recording</span>', D_COL)
D_SR_WAIT = _row('i-scan', 'Screen Recording',
                 'System Settings is open. Turn Orbyn on under Privacy &amp; Security, then come back. Orbyn checks again when you do.',
                 '<span style="display:flex;align-items:center;gap:6px;white-space:nowrap"><i class="spin" aria-label="Waiting"></i>Waiting</span>')
D_SHORT = _row('i-keyboard', 'Shortcut', '⌘⇧9 is registered.', '<span class="pb-keys"><kbd>⌘</kbd><kbd>⇧</kbd><kbd>9</kbd></span>')
D_TEST_OK = _row('i-play', 'Test capture',
                 'Captures the window behind Orbyn once to check that it works. The image is a draft, not sent.',
                 '<span class="ghost">Test capture</span>')
D_TEST_BLOCKED = _row('i-play', 'Test capture', 'Available once Screen Recording is allowed.',
                      '<span class="ghost dis" aria-disabled="true">Test capture</span>')
D_NOTE = ('<div class="banner" style="margin:6px 0"><svg class="ic sm" aria-hidden="true"><use href="#i-info"/></svg><div>After you allow '
          'Screen Recording in System Settings, restart Orbyn. macOS usually needs that before a capture works.</div></div>')
D_FOOT = '<div style="display:flex;gap:8px;justify-content:flex-end;margin-top:4px"><span class="ghost">Not now</span><span class="btn">Done</span></div>'
D_FOOT_WAIT = ('<div style="display:flex;gap:8px;justify-content:flex-end;margin-top:4px"><span class="ghost">Not now</span>'
               '<span class="btn" aria-disabled="true" style="opacity:.45">Done</span></div>')
DIALOGS = {
    'granted': D_H3 + D_INTRO + D_SR_OK + D_SHORT + D_TEST_OK + D_FOOT,
    'denied': D_H3 + D_INTRO + D_SR_NO + D_SHORT + D_TEST_BLOCKED + D_NOTE + D_FOOT,
    'asked': D_H3 + D_INTRO + D_SR_WAIT + D_SHORT + D_TEST_BLOCKED + D_NOTE + D_FOOT_WAIT,
}
DLG_FIX = ('In pass 309 the stage dialog was rebuilt from the built dialog: the Planned pill on its title and the Accessibility row with '
           'its Allow Accessibility button are removed (the build has neither: SNAPSHOT_ACCESSIBILITY_SETUP_AVAILABLE is false), and the '
           'Screen Recording, Shortcut, Test capture and restart-note lines use the built strings.')


def beta(head_tests, tail, old_tail='', repl=(), stage=(), dialog=None, notest=False):
    return {'mode': 'flip', 'head': 'Beta (' + HW + '; ' + head_tests + '). ', 'tail': tail, 'old_tail': old_tail, 'repl': list(repl),
            'stage': list(stage), 'dialog': dialog, 'notest': notest}


def edit(pairs):
    return {'mode': 'edit', 'pairs': list(pairs)}


FRAMES = {}


# --- settings, on and both permissions granted ---
SET_TAIL = ('The test asserts the on switch, the “Settings” heading and the “Desktop app · applies to this computer” line, the description of '
            'every row (Snap Shot, Shortcut, Include accessibility text, Sound, Flash, Animations, Apps to skip), “None added”, the Set up '
            'line “Screen Recording is allowed. Check the shortcut and try a capture.”, two “Granted by macOS” rows with two Granted pills, '
            'no Open System Settings button, and the Set up Snap Shot… and Edit list… buttons. '
            'In pass 309 the stage lost the sentence “Off until you turn it on.” after the Snap Shot description, the label “2 added” became '
            '“None added”, and its curly apostrophes became the straight ones the build uses. ' + CHROME)
SET_STAGE = STAGE_ON + [('>2 added<', '>None added<', 1)]
T_SET = ' draws every settings row with both permissions granted'
FRAMES['snapshot-settings'] = beta(pr('snapshot-settings' + T_SET), SET_TAIL,
                                   old_tail='The frame also draws “Off until you turn it on.” after the Snap Shot description and “2 added” for the apps list; '
                                            'the built page has no such sentence and says “None added” here.', stage=SET_STAGE, notest=True)
FRAMES['snapshot-settings-narrow'] = beta(pr('snapshot-settings-narrow' + T_SET), SET_TAIL + NOHEAD + NARROW, stage=SET_STAGE, notest=True)

# --- settings, off ---
OFF_TAIL = ('The test asserts the “Settings” heading, the “Desktop app · applies to this computer” line, the unchecked Snap Shot switch, the off '
            'description “Off. Orbyn registers no shortcut and asks macOS for nothing until you turn this on.”, “Not granted. Needed to capture '
            'the screen for a thread.”, two Not granted pills with two Open System Settings buttons, and no Shortcut row and no Set up Snap '
            'Shot… button.')
FRAMES['snapshot-settings-off-narrow'] = beta(pr('snapshot-settings-off-narrow draws the off text and both permission rows as not granted'),
                                              OFF_TAIL + NOHEAD + NARROW, notest=True)

# --- settings, excluded apps ---
EXC_TAIL = ('The test asserts the label “2 added”, then opens Edit list… and asserts the dialog “Apps to skip”, its line “Snap Shot skips these '
            'apps. It says so and keeps nothing.”, “Added by you”, com.example.vault and com.example.notes-secure, the line “2 of 64 added. The '
            'built-in apps stay on the list.” and no “No apps added.”; the stage draws the dialog already open. The built-in rows and the '
            'Remove buttons are not asserted by this test. ' + STAGE_FIX)
T_EXC = ' counts two added apps and lists them in the dialog'
FRAMES['snapshot-settings-excluded'] = beta(
    pr('snapshot-settings-excluded' + T_EXC) + '; ' + SEC + ': ‘shows the built-in apps as read-only and adds and removes a person\'s app’',
    EXC_TAIL, old_tail='The tests do not assert the intro line, “Added by you”, “No apps added.”, the count line or the “2 added” label.',
    stage=STAGE_ON)
FRAMES['snapshot-settings-excluded-narrow'] = beta(pr('snapshot-settings-excluded-narrow' + T_EXC), EXC_TAIL + NOHEAD + NARROW,
                                                   stage=STAGE_ON, notest=True)

# --- settings, shortcut recorder / conflict / accessibility (older tests, stage now matches) ---
FRAMES['snapshot-settings-shortcut'] = beta(
    SEC + ': ‘refuses a chord with no modifier and keeps recording’; ‘shows both Shift keys and the modifier pair as disabled choices marked '
          'Planned, with the reason’',
    'The tests assert the shortcut recorder group, the alert “Press the keys you want, with at least one modifier. Escape cancels.” after a '
    'chord with no modifier, and the disabled Both Shift keys and Modifier pair choices with Planned and “Both Shift keys, or one modifier '
    'pair. Planned.”; they do not assert “Press the new shortcut” or Cancel. ' + STAGE_FIX + ' ' + CUT_BELOW % 'Sound',
    old_tail='The tests do not assert “Press the new shortcut”, Cancel or the Shortcut description.', stage=STAGE_ON)
FRAMES['snapshot-settings-conflict'] = beta(
    SEC + ': ‘shows a shortcut the shell could not register, its reason, and asks it to try again’',
    'The test asserts the reason “Another app uses Cmd+Shift+9.” (the mock’s text) and that Try again sends retry_shortcut; the sentence after '
    'it is not asserted. ' + STAGE_FIX + ' The stage drew “Another app uses ⌘⇧9.”; the mock and the test say “Cmd+Shift+9”, so the stage now says '
    'the same. ' + CUT_BELOW % 'Sound',
    old_tail='The test asserts the reason as “Another app uses Cmd+Shift+9.” and the Try again action; the frame draws “Another app uses ⌘⇧9.”, and '
             'the second sentence is not asserted.',
    repl=[('“Another app uses ⌘⇧9”', '“Another app uses Cmd+Shift+9.”')],
    stage=STAGE_ON + [('Another app uses ⌘⇧9. Snap Shot cannot start', 'Another app uses Cmd+Shift+9. Snap Shot cannot start', 1)])
FRAMES['snapshot-settings-accessibility'] = beta(
    PRV + ': ‘draws the settings accessibility frame without the setup dialog’; ' + SEC + ': ‘does not offer an Allow Accessibility action’',
    'The tests assert the banner “Accessibility is not allowed for Orbyn…”, no Allow Accessibility action and no setup dialog; they do not '
    'assert the Set up description or the permission rows. ' + STAGE_FIX + ' The banner drew an Allow Accessibility button and lacked the '
    'built second sentence “Turn Orbyn on under System Settings › Privacy & Security › Accessibility; Orbyn never grants it itself.”; the '
    'button is removed and the sentence added. ' + CUT_BELOW % 'Flash',
    old_tail='The tests do not assert the Set up description or the permission rows.',
    stage=STAGE_ON + [('<div>Accessibility is not allowed for Orbyn, so no text is read. Captures still work without it.</div><div class="end"><span class="btn">Allow Accessibility</span></div>',
                       '<div>Accessibility is not allowed for Orbyn, so no text is read. Captures still work without it. Turn Orbyn on under '
                       'System Settings › Privacy &amp; Security › Accessibility; Orbyn never grants it itself.</div>', 1)])

# --- composer button, narrow ---
FRAMES['snapshot-composer-button-narrow'] = beta(
    pr('snapshot-composer-button-narrow draws the Snap Shot button with its shortcut title and hint and no chip'),
    'The test asserts the Snap Shot button with the title “Snap Shot · ⌘⇧9” and the ⌘⇧9 hint text, no chip, and the preview composer’s '
    '“How can Orbyn help you today?” placeholder with its Attach files and Send buttons; the stage draws the thread’s own composer around the '
    'button (“Type a reply to decline with feedback”, a Stop button), so only the Snap Shot button is compared. Whether only the icon shows at '
    '640 px is layout and not asserted.' + NARROW, notest=True)

# --- capturing ---
FRAMES['snapshot-capturing'] = beta(
    CS + ': ‘cancels a capture with snapshot_discard and ignores its late ready’',
    'The test asserts “Capturing · gives up after 10 seconds”, that Cancel capture sends snapshot_discard and that the text is gone after. '
    'In pass 309 the stage chip is titled “Snap Shot” and its Planned pill is removed, as the built capturing chip draws neither the app name '
    'nor a pill. The test does not assert the thumbnail spinner or the composer around the chip.',
    old_tail='The test asserts “Capturing · gives up after 10 seconds”, that Cancel capture sends snapshot_discard and that the text is gone after.',
    stage=[('<b>Snap Shot · Safari<span style="margin-left:8px;display:inline-block;vertical-align:middle"><span class="st planned"><i class="sd"></i>Planned</span></span></b><small>Capturing ·',
            '<b>Snap Shot</b><small>Capturing ·', 1)])

# --- toasts ---
T_FAIL = ' draws the permission failure toast with its action and no chip'
FAIL_TAIL = ('The test asserts the title “Screen Recording is not allowed”, the sentence “macOS has not allowed Screen Recording for Orbyn. Allow it in '
             'System Settings, then try again.”, the Allow Screen Recording button and no chip. The stage drew a second action, Set up Snap Shot…, and a '
             'Planned pill on the toast; the built toast has one action and no pill, so both are removed in pass 309.')
FAIL_STAGE = [(TOAST_PILL, '', 1), ('<span class="ghost">Set up Snap Shot…</span>', '', 1)]
FRAMES['snapshot-failed'] = beta(
    pr('snapshot-failed' + T_FAIL) + '; ' + CS + ': ‘says what a permission failure means and keeps the draft unchanged’',
    FAIL_TAIL, old_tail='The tests assert the title Screen Recording is not allowed and the action label Allow Screen Recording; the body sentence is not asserted.',
    stage=FAIL_STAGE)
FRAMES['snapshot-failed-narrow'] = beta(pr('snapshot-failed-narrow' + T_FAIL), FAIL_TAIL + NARROW, stage=FAIL_STAGE, notest=True,
                                        repl=[(' and keeps its buttons on one line when they fit', '')])
FRAMES['snapshot-excluded-narrow'] = beta(
    pr('snapshot-excluded-narrow draws the excluded toast with its action and no chip'),
    'The test asserts “Not captured: 1Password”, the sentence “Snap Shot keeps nothing from a window of a password manager or of Orbyn itself. Add or '
    'review apps in Settings.”, the Open Settings button and no chip. The stage drew a Planned pill on the toast, which the built toast does not; it is '
    'removed in pass 309.' + NARROW, stage=[(TOAST_PILL, '', 1)], notest=True)

# --- draft chip, narrow ---
FRAMES['snapshot-narrow'] = beta(
    pr('snapshot-narrow draws the draft chip with its source line'),
    'The test asserts the chip title “Snap Shot · Safari”, the line “Not sent yet · Acme · Sign in · 1280 × 800” and the Remove Snap Shot · Safari '
    'button; the capture time and the Remove button’s accessible name in the stage are not compared. The stage drew the shorter line “Not sent yet · '
    'Acme · 14:32”; the build’s narrow rule changes only the chip margin, so it now draws the same line as the wide frame.' + NARROW,
    stage=[('<small>Not sent yet · Acme · 14:32</small>', '<small>Not sent yet · Acme · Sign in · 1280 × 800 · 14:32</small>', 1)], notest=True)

# --- setup dialogs ---
SAME_LOOK = (' This frame and snapshot-setup-%s look the same drawn (the dialog has no Accessibility row, because '
             'SNAPSHOT_ACCESSIBILITY_SETUP_AVAILABLE is false); the test tells them apart by the mock’s state.')
FRAMES['snapshot-setup-mac'] = beta(
    pr('snapshot-setup-mac draws Screen Recording granted with Accessibility not granted in the state and no restart note') +
    '; ' + DLG + ': ‘has the mac rows, the test capture, and closes with Done’',
    'The test asserts “Granted by macOS”, “⌘⇧9 is registered.”, no restart note, no Allow Screen Recording button, an enabled Test capture button, '
    'and, from the mock’s state, Screen Recording allowed with Accessibility not allowed and nothing left to set up; the older test also asserts that '
    'Test capture sends test_capture and that Done closes. The intro and the footer are not asserted.' + SAME_LOOK % 'granted' + ' ' + DLG_FIX,
    old_tail='The test asserts the Screen Recording row, no Accessibility row, no restart note, that Test capture sends test_capture and that Done closes. '
             'Before any click this frame and snapshot-setup-granted draw the same dialog in the mock, so the tests cannot tell them apart.',
    repl=[('Shown with Screen Recording allowed and the shortcut registered.',
           'Shown with Screen Recording allowed, Accessibility not allowed and the shortcut registered; the dialog has no Accessibility row to show it.')],
    dialog='granted')
FRAMES['snapshot-setup-granted'] = beta(
    pr('snapshot-setup-granted draws every permission granted') + '; ' + DLG + ': ‘has the mac rows, the test capture, and closes with Done’',
    'The test asserts “Granted by macOS”, no restart note and, from the mock’s state, both permissions granted; the older test also asserts that Test '
    'capture sends test_capture and that Done closes. The Shortcut row and the strings after a Test capture click (Works, Test again, “Captured once…”) '
    'are not asserted by any test, and the stage draws the dialog before that click.' + SAME_LOOK % 'mac' + ' ' + DLG_FIX,
    old_tail='The test asserts the Screen Recording row, no Accessibility row, no restart note, that Test capture sends test_capture and that Done closes; '
             'the strings after the click (Works, Test again, “Captured once…”) are not asserted by any test. Before any click this frame and '
             'snapshot-setup-mac draw the same dialog in the mock, so the tests cannot tell them apart.',
    repl=[('Screen Recording granted, the shortcut registered, and a test capture that worked.', 'Screen Recording granted and the shortcut registered.'),
          ('The built test capture adds a draft chip to the composer, and nothing is sent until the person sends it.',
           'The built test capture then adds a draft chip to the composer, and nothing is sent until the person sends it; this frame is the dialog before it.')],
    dialog='granted')
DENIED_TAIL = ('The test starts from Not granted. and asserts the Not granted pill, the Allow Screen Recording button, “Available once Screen Recording '
               'is allowed.” with a disabled Test capture button, the restart note “After you allow Screen Recording in System Settings, restart Orbyn. '
               'macOS usually needs that before a capture works.”, and the Not now and Done buttons, with no waiting sentence. Before any click this frame '
               'and snapshot-setup-asked are the same state in the mock. ' + DLG_FIX)
FRAMES['snapshot-setup-denied'] = beta(
    pr('snapshot-setup-denied draws Screen Recording not granted with the blocked test and the restart note') + '; ' + DLG +
    ': ‘shows the restart note until Screen Recording is granted’',
    DENIED_TAIL,
    old_tail='The test asserts the restart note and the Allow Screen Recording flow; “Available once Screen Recording is allowed.” and the disabled Test '
             'capture button are not asserted. Before any click this frame and snapshot-setup-asked are the same state in the mock.',
    repl=[('If Screen Recording is not granted the dialog says capture does not work yet and makes Allow Screen Recording the primary action.',
           'If Screen Recording is not granted the dialog shows Not granted. with Allow Screen Recording as the primary action, blocks Test capture and '
           'says macOS usually needs Orbyn to restart after the permission is allowed.')],
    dialog='denied')
FRAMES['snapshot-setup-narrow'] = beta(
    pr('snapshot-setup-narrow draws Screen Recording not granted with the blocked test and the restart note'),
    DENIED_TAIL.replace(' Before any click this frame and snapshot-setup-asked are the same state in the mock.', '') + NARROW,
    dialog='denied', notest=True)
FRAMES['snapshot-setup-asked'] = beta(
    pr('snapshot-setup-asked starts as not granted and shows Waiting with the System Settings sentence after Allow Screen Recording') + '; ' + DLG +
    ': ‘calls snapshot_setup and only shows what the shell reads back’',
    'The test starts from Not granted. (the state snapshot-setup-denied draws before any click), clicks Allow Screen Recording and asserts the System '
    'Settings sentence, Waiting, no Allow Screen Recording button and a disabled Done; the stage draws the state after that click. The Shortcut and Test '
    'capture rows and the restart note follow the built dialog and are not asserted by these tests. ' + DLG_FIX,
    old_tail='The tests assert Not granted., that the click sends allow_screen_recording, Waiting and then Granted after a re-read; the waiting sentence is '
             'not asserted. Before the click this frame and snapshot-setup-denied are the same state in the mock.',
    dialog='asked')

# --- already Beta: sentences the new test makes false ---
FRAMES['snapshot-composer-button'] = edit([
    ('Beta (' + HW + '; ', 'Beta (' + HW + '; ' + pr('snapshot-composer-button draws the Snap Shot button with its shortcut title and hint and no chip') + '; '),
    ('; the title and the ⌘⇧9 hint are not asserted.',
     '. The new test also asserts the title “Snap Shot · ⌘⇧9”, the ⌘⇧9 hint text, no chip, and the preview composer’s “How can Orbyn help you today?” '
     'placeholder with its Attach files and Send buttons; the stage draws the thread’s own composer around the button, so only the Snap Shot button is compared.')])
FRAMES['snapshot-settings-off'] = edit([
    ('Beta (' + HW + '; ', 'Beta (' + HW + '; ' + pr('snapshot-settings-off draws the off text and both permission rows as not granted') + '; '),
    ('; the Accessibility and Screen Recording rows and the “Desktop app · applies to this computer” line are not asserted.',
     '. The new test also asserts the “Desktop app · applies to this computer” line, “Not granted.” and “Not granted. Needed to capture the screen for a '
     'thread.” with two Not granted pills and two Open System Settings buttons, and no Set up Snap Shot… button.')])
FRAMES['snapshot-excluded'] = edit([
    ('Beta (' + HW + '; ', 'Beta (' + HW + '; ' + pr('snapshot-excluded draws the excluded toast with its action and no chip') + '; '),
    ('; the sentence “Snap Shot keeps nothing from a window of a password manager or of Orbyn itself.” and the Open Settings action are not asserted.',
     '. The new test also asserts the sentence “Snap Shot keeps nothing from a window of a password manager or of Orbyn itself. Add or review apps in '
     'Settings.”, the Open Settings button and no chip.')])
FRAMES['snapshot-draft'] = edit([
    ('Beta (' + HW + '; ', 'Beta (' + HW + '; ' + pr('snapshot-draft draws the draft chip with its source line') + '; '),
    ('the size and time are not asserted.',
     'the new test also asserts the size 1280 × 800 in that line and the Remove Snap Shot · Safari button; the capture time is not asserted.')])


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
    print('Pass 309: ' + msg); sys.exit(1)


SEC_RE = r'<section id="%s">(?:(?!</section>).)*</section>'
CAP_RE = re.compile(r'(</h2><p>)((?:(?!</p>).)*)(</p>)', re.S)
DLG_RE = re.compile(r'(<div class="dlg" role="dialog" aria-label="Set up Snap Shot"[^>]*>)(.*?Done</span></div>)', re.S)


def locate(pages, i):
    for k, text in pages.items():
        m = re.search(SEC_RE % re.escape(i), text, re.S)
        if m: return k, m
    fail('missing section ' + i)


def new_caption(i, f, cap):
    if cap.endswith(' ' + OLDPIN): cap = cap[:-len(OLDPIN) - 1]
    else: fail(i + ': caption does not end with the pass 301 pin')
    if f['mode'] == 'edit':
        for old, new in f['pairs']:
            if cap.count(old) != 1: fail('%s: caption text expected once: %s' % (i, old[:70]))
            cap = cap.replace(old, new)
        return cap + ' ' + PIN
    if f['notest']:
        if not cap.startswith(NOTEST): fail(i + ': caption does not start with the no-test sentence')
        core = cap[len(NOTEST):]
    else:
        k = cap.find(HWMARK)
        if k < 0: fail(i + ': hardware sentence not found')
        core = cap[k + len(HWMARK):]
    if f['old_tail']:
        if not core.endswith(' ' + f['old_tail']): fail(i + ': old closing sentence not found')
        core = core[:-len(f['old_tail']) - 1]
    for old, new in f['repl']:
        if core.count(old) != 1: fail('%s: caption text expected once: %s' % (i, old[:70]))
        core = core.replace(old, new)
    return re.sub(r'  +', ' ', f['head'] + core + ' ' + f['tail'] + ' ' + PIN)


def main():
    pages = {'p1': rd(P1), 'p2': rd(P2)}
    orig = dict(pages)
    spans = {i: locate(pages, i) for i in FRAMES}
    if all(PIN in spans[i][1].group(0) for i in FRAMES):
        print('Pass 309: already applied (engineer-designs.html %d bytes)' % len(pages['p1'].encode('utf-8'))); return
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
            newcap = new_caption(i, f, cm.group(2))
            head_part, rest = sec[:cm.start(2)], sec[cm.end(2):]
            if f['mode'] == 'flip':
                for old, new, n in f['stage']:
                    if rest.count(old) != n: fail('%s: stage text expected %d time(s): %s' % (i, n, old[:70]))
                    rest = rest.replace(old, new)
                if f['dialog']:
                    dm = DLG_RE.search(rest)
                    if not dm or len(DLG_RE.findall(rest)) != 1: fail(i + ': setup dialog not found once')
                    rest = rest[:dm.start(2)] + DIALOGS[f['dialog']] + rest[dm.end(2):]
                if head_part.count('<span class="sbb-label">Planned</span>') != 1: fail(i + ': label expected once')
                head_part = head_part.replace('<span class="sbb-label">Planned</span>', '<span class="sbb-label">Beta</span>')
                head_part = re.sub(r'( \(Planned\))(</h2>)', r'\2', head_part, count=1)
            sec = head_part + newcap + rest
            out = out[:m.start()] + sec + out[m.end():]
            if f['mode'] == 'flip':
                out = re.sub(r'(<a href="#%s">[^<]*?) \(Planned\)(</a>)' % re.escape(i), r'\1\2', out)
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
