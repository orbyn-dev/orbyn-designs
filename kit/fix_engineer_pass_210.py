#!/usr/bin/env python3
"""Engineer, pass 210: the 16 device-* frames that still said "the service is not built, mock only" (listed as not judged in pass 208), the terminal-input
component (label Planned) and the GitLab detail's State row.

Read against the app (origin/main b253ab1e7, 29 Nov 2026, via git fetch and git show only; see audit/pass-210-device-frames.md for every verdict and its evidence).

  engineer-designs.html, 16 device frames:
    The service is built: crates/orbyn-core/src/devices (list, detail, typed actions, fixed argv table, one writer) and crates/orbynd/src/routes/devices.rs,
    tested against fake adb, emulator and xcrun programs. Every "not built, mock only" sentence is replaced by what is built and tested, with the tests named.
    device-launcher-disabled, -none, -running, -tabs, -platform-unavailable-ios, -platform-unavailable-both, -action-not-booted, -action-timeout, -action-too-large:
        stay Beta (the web draws it and a named web test covers it); three claims corrected (device-none, device-platform-unavailable-both, device-running).
    device-menu: Beta to Planned (the web draws the menu, no web test opens it).
    device-narrow-panel, device-panel-list-narrow: Beta to Planned for layout (jsdom measures no width).
    device-tool-versions-checking: kept (its claims hold; the page stays Planned).
    device-fold-working, device-fold-unfolded-again: Planned to Beta (fold and unfold are built in the service and the web, a named web test covers each);
        device-fold-narrow: Planned for layout. The three pictures are redrawn as the app draws the panel (tab row, posture beside Running, screenshot in the stage,
        the toolbar as a row under it, the Beta pill); they drew a rail beside the device and a Planned pill.
  components.html terminal-input: Planned to Beta; claims checked against TerminalInput.tsx, the picture redrawn with the app's words (Suggest, Shell, Engine; chip; History; hints).
  engineer-designs.html issues-gitlab-detail: the State row is a button with a menu (Open, Closed) and the page draws the edit controls, as the app does once the service
    offers them (docs/issues.md, "As built, GitLab (R15 PR4)"); the frame stays Planned (no web test draws a GitLab page).

Idempotent: does nothing once the pin "Pass 210 (app origin/main b253ab1e7)" is in engineer-designs.html. --out-eng PATH / --out-cmp PATH write there and leave the artifacts alone.
All counts asserted; bytes outside the changed sections identical; ids and order stable."""
import os
import re
import sys
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.join(os.path.dirname(HERE), 'artifacts')
P = {'engineer-designs': os.path.join(ART, 'engineer-designs.html'), 'components': os.path.join(ART, 'components.html')}


def arg(name):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else None


src = {k: open(p, encoding='utf-8').read() for k, p in P.items()}
PIN = 'Pass 210 (app origin/main b253ab1e7)'
if PIN in src['engineer-designs']:
    print('already applied: nothing to do')
    sys.exit(0)


def sec(text, sid):
    ms = list(re.finditer(r'<section id="%s">.*?</section>' % re.escape(sid), text, re.S))
    assert len(ms) == 1, (sid, len(ms))
    return ms[0]


def sub1(s, old, new):
    assert s.count(old) == 1, (old[:100], s.count(old))
    return s.replace(old, new)


def label(s, old, new):
    return sub1(s, '<span class="sbb-label">%s</span>' % old, '<span class="sbb-label">%s</span>' % new)


def caption(s, fn):
    m = re.search(r'<p>.*?</p>', s, re.S)
    return s[:m.start()] + fn(m.group(0)) + s[m.end():]


E = src['engineer-designs']
S = {m.group(1): m.group(0) for m in re.finditer(r'<section id="([^"]+)">.*?</section>', E, re.S)}
CHANGED = {}

# ---------------------------------------------------------------------------------------------- the device frames
OLD_BETA = ('Beta (built, mock only): orbyn-engineering #1203 and #1207 draw this against Engineering 1’s mock; the service (Engineering 4) is not built, '
            'so nothing here has run against a real device, adb or simctl.')
OLD_FOLD = 'Planned: the web panel is built hidden against a mock and Engineering 4’s service is not built.'
SVC = ('The service is built and tested against fake adb, emulator and xcrun programs (crates/orbyn-core/src/devices, tests.rs; crates/orbynd/tests/devices.rs; '
       'docs/devices.md, “As built”); the web tests run against the web’s mock service in jsdom, so nothing here has run against a real device, adb or simctl.')
BETA = 'Beta. orbyn-engineering #1203 and #1207 draw this. ' + SVC
TAB_HIDDEN = 'The Devices tab stays hidden until the service answers GET /api/devices.'
DP = 'DevicesPanel.test.tsx'
DPS = 'DevicesPanel.states.test.tsx'
PH = 'PanelHost.devices.test.tsx'
FAIL_EACH = '“shows the service\'s own sentence for a failed action (%s)”'
FAIL_NOTE = ('The test fails a Fold write and the picture a different write; the sentence is built the same way for every write (“Couldn’t &lt;verb&gt; &lt;device&gt;. &lt;the service’s sentence&gt;”).')
FOLD_SVC = ('Service built and tested (devices/tests.rs: fold_runs_the_emulator_command_and_reads_the_posture_back, unfold_runs_the_emulator_command_and_reads_the_posture_back, '
            'hinge_sets_the_angle, hinge_presets_use_their_fixed_values; docs/devices.md, “As built”) against fake adb and emulator programs; nothing has run against a real emulator.')
PICTURE_FOLD = ('The picture is redrawn as the app draws the panel: the Beta pill, a tab row, the posture beside Running, the last screenshot in the stage (a sketch; the live screen is Planned, '
                'so the stage shows a screenshot only after Screenshot is pressed) and the toolbar as a row under it. It drew a rail beside the device and a Planned pill.')


def device(sid, new_head, subs, flip=None):
    """subs: [(old, new)] applied to the caption; flip: (old label, new label)."""
    s = S[sid]
    cap_old = re.sub(r'<[^>]+>', '', re.search(r'<p>.*?</p>', s, re.S).group(0))

    def cap(p):
        for old, new in subs:
            p = sub1(p, old, new)
        return p[:-len('</p>')] + ' ' + PIN + '.</p>'

    s = caption(s, cap)
    if flip:
        s = label(s, *flip)
    CHANGED[sid] = s
    return cap_old


device('device-launcher-disabled', None, [
    (OLD_BETA, BETA + ' Web tests: ' + PH + ' “draws no Devices tab, and a disabled launcher entry with the reason, when the service answers 404”, '
               '“disables the entry with the platform\'s sentence when no tool is found and no setup service answers”, “leaves the launcher entry out when the list read fails” and '
               '“does not show the Devices entry on a phone”; PanelHost.tabs.test.tsx “shows Crew views in the launcher as Planned, before Open file…, and opens nothing”.'),
    ('When GET /api/devices answers 404 (a service without the devices route)',
     'When GET /api/devices answers 404 (a service older than the devices route: the service built here always answers it, with no feature flag)'),
    ('and “No device tools were found on this computer.” when no platform sent one.',
     'and “No device tools were found on this computer.” when no platform sent a sentence (api.ts; no test reads that line).'),
])
device('device-none', None, [
    (OLD_BETA, BETA + ' Web tests: ' + DPS + ' “shows the no-device state, without a Create a device button”; ' + DP + ' “shows the platform message when no device is listed and a platform is unavailable”.'),
    ('When a platform’s tools are missing the panel says that instead (device-platform-unavailable).',
     'When a platform’s tools are missing the panel draws that platform’s sentence above “No devices are listed.” (device-platform-unavailable-both); the line stays.'),
])
device('device-running', None, [
    (OLD_BETA, BETA + ' Web tests: ' + DPS + ' “draws a running device with the toolbar the service lists”; ' + DP + ' “offers only screenshot and power off on iOS, marks Rotate and Home Planned, and has no fold or hinge control”; '
               'DeviceLive.test.tsx “keeps the live screen Planned in production while the built toolbar keeps working”.'),
    ('There is no Record and no Back, Home or Recents on iOS.',
     'There is no Record and no Back, Home or Recents on iOS. The service itself refuses Rotate on iOS (devices/tests.rs rotate_on_ios_is_action_unsupported) and does press Home there '
     '(button_sends_home_on_ios; its detail lists screenshot, button and power_off); the web keeps Home disabled and Planned.'),
])
device('device-tabs', None, [
    (OLD_BETA, BETA + ' Web tests: ' + DPS + ' “opens two devices as tabs and switches between them with +”, “closes a tab without shutting the device down and keeps the other tab open”, '
               '“renames a tab inline, saves on Return and goes back to the device name when empty” and “floats the active device over the chat and docks it back in the panel”. '
               'No test chooses Setup and tools… or Shut down from the tab menu; Float over chat is the only menu item a test opens.'),
])
device('device-menu', None, [
    (OLD_BETA, 'Planned. The menu is drawn (DevicesPanel.tsx; orbyn-engineering #1203 and #1207) and All devices works, but no web test opens the Devices menu or chooses Setup and tools…, '
               'Tool versions… or All devices, so the frame stays Planned; the service half of the list it shows is built and tested (' + SVC[0].lower() + SVC[1:] + ')'),
], flip=('Beta', 'Planned'))
device('device-narrow-panel', None, [
    (OLD_BETA, 'Planned for layout. ' + SVC + ' The layout below is the stylesheet’s (devices.css: the tab row is overflow-x auto, the toolbar flex-wrap, names overflow-wrap anywhere); '
               'no test measures a width (jsdom): ' + DP + ' “keeps the controls inside a phone-width panel” sets 320 px but only asserts the toolbar is visible.'),
], flip=('Beta', 'Planned'))
device('device-panel-list-narrow', None, [
    (OLD_BETA, 'Planned for layout. ' + SVC + ' The row layout is the stylesheet’s (devices.css: a grid, the name column wraps, platform, tag and state do not); no test measures a width (jsdom). '
               'The list itself is tested (' + DP + ' “lists each device with its name, platform, version and state, and tags only the foldable ones”).'),
], flip=('Beta', 'Planned'))
device('device-platform-unavailable-ios', None, [
    (OLD_BETA, BETA + ' Web tests: ' + DPS + ' “shows the iOS sentence while Android devices stay listed”; ' + DP + ' “shows the platform\'s own sentence when an action on its missing tools fails” '
               '(the web test runs the Android case). Service: a_missing_xcrun_leaves_android_working.'),
    ('Actions on iOS would answer 409 tool_missing with the same sentence.',
     'Actions on iOS answer 409 tool_missing with the same sentence (the same tool_missing_message function; the service test runs the Android case, an_action_on_a_missing_tool_is_tool_missing).'),
])
device('device-platform-unavailable-both', None, [
    (OLD_BETA, BETA + ' Web test: ' + DPS + ' “keeps the list and both platform sentences when no platform is available and setup is Planned”. Service: a_missing_android_tool_leaves_ios_working and a_missing_xcrun_leaves_android_working.'),
    ('The service answered, so the Devices tab is there.',
     'In production the launcher row for this state is disabled with the first platform’s sentence (device-launcher-disabled), because the setup client that would open the setup hub answers nothing; '
     'so this list is what an already open panel draws, or what Back to devices shows after the setup hub.'),
])
device('device-action-not-booted', None, [
    (OLD_BETA, BETA + ' Service: a_shutdown_device_is_not_booted (409). Web tests: ' + DP + ' ' + FAIL_EACH + ' (device_not_booted), “shows the service\'s message on a failure, and Try again repeats the same write once”. ' + FAIL_NOTE),
])
device('device-action-timeout', None, [
    (OLD_BETA, BETA + ' Service: a_timed_out_action_is_tool_timeout (504). Web tests: ' + DP + ' ' + FAIL_EACH + ' (tool_timeout), “shows the service\'s message on a failure, and Try again repeats the same write once”. ' + FAIL_NOTE),
])
device('device-action-too-large', None, [
    (OLD_BETA, BETA + ' Service: an_output_over_one_mib_is_tool_output_too_large (413), a_screenshot_over_sixteen_mib_is_tool_output_too_large. Web tests: ' + DP + ' ' + FAIL_EACH + ' (tool_output_too_large). ' + FAIL_NOTE),
])

# ---- the three fold frames: caption, label and a redrawn panel
Y = S['device-action-timeout']
_a = Y.index('<div class="phd2">')
_b = Y.rindex('</aside>')
_panel = Y[_a:_b]
_k = _panel.index('<div style="display:flex;flex-direction:column;gap:8px;min-width:0">')
PANEL_HEAD = sub1(_panel[:_k], 'Pixel 8<span class="pb-x"', 'Pixel Fold<span class="pb-x"')
assert _panel.endswith('</span></div></div></div></div>'), 'timeout panel tail'
PILLS = _panel[_panel.rindex('<div style="display:flex;flex-wrap:wrap;gap:6px"><span class="st planned"'):-len('</div></div></div>')]
assert PILLS.count('class="st planned"') == 4 and PILLS.endswith('</div>')
FOLD_ICON = '<svg class="ic sm" aria-hidden="true" viewBox="0 0 24 24"><rect x="3.5" y="5" width="17" height="14" rx="2.5"/><path d="M12 5v14M7.5 10.5l2 1.5-2 1.5M16.5 10.5l-2 1.5 2 1.5"/></svg>'
HINGE_ICON = '<svg class="ic sm" aria-hidden="true" viewBox="0 0 24 24"><path d="M4 19h13M4 19 15 6M9.5 19a5.5 5.5 0 0 0-1.9-4.1"/></svg>'


def tool(name, icon, disabled, popup=''):
    dis = ' style="opacity:.45" aria-disabled="true"' if disabled else ''
    svg = icon if icon.startswith('<svg') else '<svg class="ic sm" aria-hidden="true"><use href="#%s"/></svg>' % icon
    return '<span class="icb" role="button"%s aria-label="%s" title="%s"%s>%s</span>' % (popup, name, name, dis, svg)


def fold_panel(phone_w, busy):
    bar = ('<div style="display:flex;align-items:baseline;flex-wrap:wrap;gap:4px 10px"><b style="color:var(--t1)">Pixel Fold</b><span class="t3" style="font-size:12px">Running</span>'
           '<span aria-label="Posture" style="font-size:12px;color:var(--t1);font-variant-numeric:tabular-nums">Open · 180°</span></div>')
    phone = ('<div class="pb-phone and" style="width:%dpx;height:262px;border-radius:18px" role="img" aria-label="Last screenshot, unfolded"><div class="pb-app"><div class="pb-sb"><span>9:41</span>'
             '<span class="pb-punch"></span></div><div class="pb-ttl">Sign in</div><span class="pb-f">Email</span><span class="pb-f">Password</span><span class="pb-b">Sign in</span>'
             '<span class="pb-lnk">Forgot your password?</span></div><span class="pb-home"></span></div>') % phone_w
    stage = '<div style="display:flex;align-items:center;justify-content:center;padding:8px;border:1px solid var(--line);border-radius:8px;overflow:hidden">' + phone + '</div>'
    rail = ('<div role="toolbar" aria-label="Device controls" style="display:flex;flex-wrap:wrap;align-items:center;gap:4px">'
            + tool('Back', 'i-left', busy) + tool('Home', 'i-home', busy) + tool('Recents', 'i-layers', busy) + tool('Rotate', 'i-refresh', busy)
            + tool('Screenshot', 'i-scan', busy) + tool('Power off', 'i-bolt', busy)
            + '<span aria-hidden="true" style="width:1px;height:18px;margin:0 4px;background:var(--line)"></span>'
            + tool('Fold', FOLD_ICON, busy) + tool('Hinge angle', HINGE_ICON, busy, ' aria-haspopup="dialog"') + '</div>')
    working = ('<p role="status" style="margin:0;color:var(--t2);font-size:12px;overflow-wrap:anywhere;line-height:1.4">Working on Pixel Fold…</p>' if busy else '')
    return (PANEL_HEAD + '<div style="display:flex;flex-direction:column;gap:8px;min-width:0">' + bar + stage + rail + working + PILLS + '</div></div></div>')


def fold(sid, new_head, subs, flip, phone_w, busy, extra_assert=None):
    s = S[sid]

    def cap(p):
        p = sub1(p, OLD_FOLD, new_head)
        for old, new in subs:
            p = sub1(p, old, new)
        return p[:-len('</p>')] + ' ' + PICTURE_FOLD + ' ' + PIN + '.</p>'

    s = caption(s, cap)
    s = label(s, *flip)
    a = s.index('<div class="phd2">')
    b = s.rindex('</aside>')
    s = s[:a] + fold_panel(phone_w, busy) + s[b:]
    CHANGED[sid] = s


fold('device-fold-working',
     'Beta. ' + FOLD_SVC + ' Web tests (' + DP + '): “disables every control while a write runs”, “sends one write per click, and a second click while one runs sends nothing” and '
     '“guards against two clicks in the same tick: one write, even before the panel redraws”; no test reads the “Working on …” line itself (DeviceView.tsx).',
     [], ('Planned', 'Beta'), 280, True)
fold('device-fold-unfolded-again',
     'Beta. ' + FOLD_SVC + ' Web test (' + DP + '): “folds and unfolds with one write each and shows the posture the service returned” (Open · 180° after Unfold).',
     [('and Fold is back; keyboard focus stays on the button. Nothing else confirms it: the spoken line drawn here before is not in the app.',
       'and Fold is back (DeviceView.tsx shows Fold unless the posture is Closed; no test asserts that button). The Unfold button leaves the row, so the app does not keep focus on it and no test asserts focus; '
       'the picture’s focus ring is removed. Nothing else confirms it: the spoken line drawn here before is not in the app.')],
     ('Planned', 'Beta'), 280, False)
fold('device-fold-narrow',
     'Planned for layout. ' + FOLD_SVC + ' Web test (' + DP + '): “folds and unfolds with one write each and shows the posture the service returned”.',
     [('wraps instead of cutting a button off; Fold and Hinge angle follow the separator, and the Planned pills wrap under it.',
       'wraps instead of cutting a button off (devices.css: the toolbar is flex-wrap); Fold and Hinge angle follow the separator, and the Planned pills wrap under it. '
       'No test measures a width (jsdom): ' + DP + ' “keeps the controls inside a phone-width panel” opens Pixel Fold at 320 px but only asserts the toolbar is visible, so the layout stays Planned.')],
     ('Planned', 'Planned'), 220, False)

# ---- device-tool-versions-checking: kept. Nothing changes.
KEPT = ['device-tool-versions-checking']

# ---------------------------------------------------------------------------------------------- GitLab detail: the State row and the edit controls
gh = S['issues-detail-built']
GH_STATE = re.search(r'<span style="display:inline-flex;align-items:center"><span class="sel" style="flex:none" aria-haspopup="menu" aria-label="State: Open">.*?</span></span>', gh, re.S).group(0)
GH_PENCIL = re.search(r'<span style="margin-left:auto"><span class="icb" role="button" aria-label="Edit description" title="Edit description">.*?</span></span>', gh, re.S).group(0)
GH_PLUS_A = re.search(r'<span class="icb" role="button" aria-label="Change assignees" style="width:20px;height:20px">.*?</span>', gh, re.S).group(0)
GH_PLUS_L = re.search(r'<span class="icb" role="button" aria-label="Change labels" style="width:20px;height:20px">.*?</span>', gh, re.S).group(0)
g = S['issues-gitlab-detail']
OLD_STATE = ('<span style="display:inline-flex;align-items:center;gap:8px" aria-label="Issue state, Open"><svg class="ic sm" aria-hidden="true"><use href="#i-rec"/></svg> Open'
             '<span class="st planned"><i class="sd"></i>Planned</span></span>')
g = sub1(g, OLD_STATE, GH_STATE)
OLD_HEAD = ('<b style="font-weight:500">riley</b><span class="t3" style="font-size:12px">opened 2 days ago</span></div><span class="t2">Type in the search box')
g = sub1(g, OLD_HEAD, '<b style="font-weight:500">riley</b><span class="t3" style="font-size:12px">opened 2 days ago</span>' + GH_PENCIL + '</div><span class="t2">Type in the search box')
OLD_AV = '<span class="avs"><span class="av2" style="background:var(--c1)">RC</span></span></b></div><div class="kv"><span>Labels</span>'
g = sub1(g, OLD_AV, '<span class="avs"><span class="av2" style="background:var(--c1)">RC</span></span>' + GH_PLUS_A + '</b></div><div class="kv"><span>Labels</span>')
OLD_LB = '<i style="width:7px;height:7px;border-radius:50%;background:var(--c2);flex:none"></i>ux</span></b></div><div class="kv"><span>Opened</span>'
g = sub1(g, OLD_LB, '<i style="width:7px;height:7px;border-radius:50%;background:var(--c2);flex:none"></i>ux</span>' + GH_PLUS_L + '</b></div><div class="kv"><span>Opened</span>')
GL_SVC = ('crates/orbyn-core/src/issues/gitlab_tests.rs a_detail_offers_both_states_and_a_closed_issue_names_the_one_it_is_in, a_state_write_closes_and_reopens_and_answers_the_issue_read_back, '
          'an_edit_writes_only_the_fields_present_and_answers_the_issue_read_back, candidates_are_the_projects_labels_and_members_with_the_ids_a_write_takes')


def gl_cap(p):
    p = sub1(p, 'The State row says Open (this tracker has no other state name).',
             'The State row is a button, “State: Open”, with the chevron: its menu, “Change the state”, lists Open (marked) and Closed, GitLab’s two states in its own words (docs/issues.md, “As built, GitLab (R15 PR4)”: '
             '`states` is Open and Closed on every GitLab detail), and choosing Closed is one write of state_event close through the page’s one-write guard (IssueStateMenu.tsx). '
             'GitLab has one closed state and stores no reason, so there is no “Closed as not planned”. The description gets its Edit pencil and Assignees and Labels their + pickers, '
             'the same edits the service builds for GitLab (update, state and candidates: ' + GL_SVC + '). The picture drew the State row with a Planned pill and none of the edit controls, which is what the app draws only while the service does not offer them.')
    p = sub1(p, 'The page is the GitHub detail (issues-detail-built) with this tracker’s name:', 'The page is the GitHub detail (issues-detail-built) with this tracker’s name and the same edit controls:')
    p = sub1(p, 'no web test draws a GitLab row or page (the only web tests that draw another tracker’s list or detail use Linear), so this frame stays Planned.',
             'no web test draws a GitLab row or page (the only web tests that draw another tracker’s list or detail use Linear; the state and edit tests, IssueEdit.test.tsx “a state change is one write with the state\'s name, and the page shows the issue the service answered” '
             'and “edits the description: one write with the new body, and the page shows what the service answered”, draw a GitHub issue against the web’s mock service), so this frame stays Planned.')
    return p[:-len('</p>')] + ' ' + PIN + '.</p>'


g = caption(g, gl_cap)
CHANGED['issues-gitlab-detail'] = g

# ---------------------------------------------------------------------------------------------- assemble engineer-designs
out_e = E
for sid, new in CHANGED.items():
    m = sec(out_e, sid)
    out_e = out_e[:m.start()] + new + out_e[m.end():]

# ---------------------------------------------------------------------------------------------- components.html: terminal-input
C = src['components']
t = sec(C, 'terminal-input').group(0)
OLD_CAP = re.search(r'<p>.*?</p>', t, re.S).group(0)
assert 'Planned: terminal for commands you type.</p>' in OLD_CAP
TI = 'TerminalInput.test.tsx'
NEW_CAP = ('<p>Beta. The line at the bottom of the terminal drawer, mounted by TerminalPanel.tsx under a terminal that is connected and not just watched (TerminalInput.tsx; 12 test files in its folder, '
           'run in jsdom against fake terminal controls and the web’s mock service, not in a real terminal). It is a text field with its colour painted beneath it, a decision line and small lists; '
           'the cursor and selection are the browser’s own. Head: three modes, Suggest (the default), Shell and Engine, a chip that says where Enter goes (Shell, Prompt to the engine, or Not sent) and a History button; '
           '⌘/ or Ctrl+/ steps through the modes. Shell lines are monospace after a $; a line going to the engine is a sentence in the interface font after a sparkle. '
           'Colour: the command is bold; flags, strings and variables are coloured; operators and comments are muted; a grey suggestion from this terminal’s history follows the cursor and → accepts it. '
           'Lists (history search, completions) open above the line, and Tab or Enter on a row puts it in: they change the line only then. '
           'The note under the line always says where Enter sends the line, and the hints beside it read “Enter runs · Shift+Enter new line · Tab complete · Ctrl+R history · Ctrl+/ mode” (“Enter sends” for an engine line). '
           'Never silent: a secret never goes to the engine; in Engine mode a line that looks like a command needs a second Enter; with the engine signed out or offline a sentence is not sent and is not run in the shell either '
           '(the chip says Not sent, with Try again or Sign in, and Run in the shell instead is a button). A paste of more than four lines or 2000 characters is held aside (“Pasted N lines, M characters”) and runs on a second Enter. '
           'Web tests: ' + TI + ' “runs a command in the shell with one write and sends nothing to the engine”, “says where a sentence goes before it is sent, then sends it as a prompt and runs nothing in the shell”, '
           '“never sends a secret to the engine, even in Engine mode”, “asks twice before sending something that looks like a command to the engine”, “does not run a question in the shell when the engine is signed out, and says so”, '
           '“holds a long paste aside and runs it only on a second Enter” and “shows history as text, masked, and puts the real command in the line”; highlight.test.ts “colours the command, its flags, strings and variables”; '
           'completions.test.ts “completes subcommands and flags”; TerminalInput.followups.test.tsx “Sign in copies the engine\'s own sign-in command, as the Welcome page does, and sends nothing”. '
           'Not in the app and removed from the picture: the shell name and branch at the right of the head, the key-chip footer, the options header, docs line and key row of the completion list, '
           'and the locked, lock-icon switch. Not measured: the contrast of the app’s colours (the picture uses this page’s tokens). The 20 input-* and english-* frames in Engineer Designs were not judged here. '
           + PIN + '.</p>')
t2 = t.replace(OLD_CAP, NEW_CAP)
t2 = label(t2, 'Planned', 'Beta')
# picture: the demo
a = t2.index('<div class="stage">')
b = t2.index('<div class="cmp-spec">')
PRE_DEMO = '<div class="stage"><div class="cmp-demo"><div class="app" data-th="light" style="padding:14px;display:flex;flex-direction:column;gap:14px;height:auto;width:560px">'
assert t2[a:].startswith(PRE_DEMO)
KEY = lambda s: '<span class="pe-key">%s</span>' % s


def modes(on):
    return ('<span class="pe-mode" role="group" aria-label="Where Enter sends the line">'
            + ''.join('<span class="%s" role="button" aria-pressed="%s">%s</span>' % ('on' if m == on else '', 'true' if m == on else 'false', m) for m in ('Suggest', 'Shell', 'Engine')) + '</span>')


CHIP = '<span style="padding:1px 8px;border-radius:8px;background:var(--raise);color:var(--t2)">%s</span>'
HIST = '<span class="pe-r"><span style="display:inline-flex;align-items:center;gap:4px"><svg class="ic xs" aria-hidden="true"><use href="#i-clock"/></svg>History</span></span>'
HINTS = '<span class="pe-sp">%s · Shift+Enter new line · Tab complete · Ctrl+R history · Ctrl+/ mode</span>'
VAR = 'color:color-mix(in srgb,var(--amber) 62%,var(--t1))'
shell = ('<div class="pe-in"><div class="pe-ihead">' + modes('Shell') + CHIP % 'Shell' + HIST + '</div>'
         '<div class="pe-ibody"><span class="pe-pg">$</span><div class="pe-lines"><div class="pe-line"><span class="pe-lt"><span class="pe-vr">git</span> <span class="pe-vr">commit</span> <span class="pe-fl">-m</span> '
         '<span class="pe-st">"Fix redirect"</span> <span class="pe-op">&amp;&amp;</span> <span class="pe-vr">git</span> push origin <span style="' + VAR + '">$BR</span><span class="pd-caret"></span>'
         '<span class="pe-ghost">ANCH</span></span></div></div></div>'
         '<div class="pe-ifoot"><span>Runs in the shell as typed. Nothing is sent to Claude Code.</span>' + HINTS % 'Enter runs' + '</div></div>')
engine = ('<div class="pe-in"><div class="pe-ihead">' + modes('Suggest') + CHIP % 'Prompt to Claude Code' + HIST + '</div>'
          '<div class="pe-ibody pe-nl"><span class="pe-pg"><svg class="ic sm" aria-hidden="true"><use href="#i-sparkle"/></svg></span><div class="pe-lines"><div class="pe-line"><span class="pe-lt">'
          '<span>why does the npm test fail on the redirect test?</span><span class="pd-caret"></span></span></div></div></div>'
          '<div class="pe-ifoot"><span>Reads like a question. Enter sends it as a prompt to Claude Code (Sonnet 5.5); Esc keeps it in the shell.</span>' + HINTS % 'Enter sends' + '</div></div>')
pop = ('<div class="pe-pop" role="listbox" aria-label="Completions">'
       '<div class="pe-opt on" role="option" aria-selected="true"><span class="pe-n">status</span><span class="pe-d">Show changed files</span></div>'
       '<div class="pe-opt" role="option" aria-selected="false"><span class="pe-n">stash</span><span class="pe-d">Set changes aside</span></div></div>')
t2 = t2[:a] + PRE_DEMO + shell + engine + pop + '</div></div></div>' + t2[b:]
# spec block
OLD_SPEC = t2[t2.index('<div class="cmp-spec">'):]
NEW_SPEC = ('<div class="cmp-spec"><b>Head</b><span>the three modes at the left (a 2 px frame, segments of 2 by 8 px padding), the route chip, History at the right</span>'
            '<b>Line</b><span>mono, 20 px lines, after a $; a line going to the engine uses the interface font after a sparkle; the field’s rows follow the line count, 1 to 6</span>'
            '<b>Colours</b><span>command bold, flags --color-info, strings --color-success, variables --color-warn, operators, comments and the suggestion muted (the picture uses this page’s --c3, --c2 and --amber)</span>'
            '<b>Foot</b><span>one line: the note, always shown, and the hints at its right; it wraps when narrow</span>'
            '<b>List</b><span>opens above the line, the field’s width, up to 8 rows of the word and its one-line description, selected row --sel; a folder read that takes longer than 400 ms shows “Reading files…”</span>'
            '<b>Modes</b><span>Suggest, Shell, Engine; the chip reads Shell, Prompt to the engine, or Not sent (warn colour) when the engine is signed out or offline or the line looks like a secret</span>'
            '<b>Never silent</b><span>a line the check reads as a prompt is not run in the shell unless the person chooses it (Shell mode, or Run in the shell instead)</span></div></section>')
t2 = t2.replace(OLD_SPEC, NEW_SPEC)
out_c = C[:sec(C, 'terminal-input').start()] + t2 + C[sec(C, 'terminal-input').end():]


# ---------------------------------------------------------------------------------------------- checks
class Balance(HTMLParser):
    VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'param', 'source', 'track', 'wbr'}

    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.stack, self.bad = [], []

    def handle_starttag(self, tag, attrs):
        if tag not in self.VOID:
            self.stack.append(tag)

    def handle_startendtag(self, tag, attrs):
        pass

    def handle_endtag(self, tag):
        if tag in self.VOID:
            return
        if not self.stack:
            self.bad.append(('extra', tag))
        elif self.stack[-1] != tag:
            self.bad.append(('mismatch', tag, self.stack[-1]))
        else:
            self.stack.pop()


def imbalance(text):
    p = Balance()
    p.feed(text)
    p.close()
    return len(p.bad), len(p.stack)


def sections(text):
    return {m.group(1): m.group(0) for m in re.finditer(r'<section id="([^"]+)">.*?</section>', text, re.S)}


def outside(text):
    return re.sub(r'\s+', '', re.sub(r'<section id="[^"]+">.*?</section>', '', text, flags=re.S))


a, b = sections(E), sections(out_e)
assert imbalance(out_e) == imbalance(E) == (0, 0), (imbalance(out_e), imbalance(E))
assert list(a) == list(b)
assert sorted(i for i in a if a[i] != b[i]) == sorted(CHANGED), sorted(set(CHANGED) ^ {i for i in a if a[i] != b[i]})
assert len(CHANGED) == 16 - len(KEPT) + 1, len(CHANGED)  # 15 device frames and issues-gitlab-detail
assert outside(E) == outside(out_e), 'bytes outside the changed sections differ'
for i in CHANGED:
    assert imbalance(b[i]) == (0, 0), i
DEVICE = [i for i in CHANGED if i.startswith('device-')]
assert len(DEVICE) == 15
for i in DEVICE:
    cap = re.search(r'<p>.*?</p>', b[i], re.S).group(0)
    assert 'Engineering 4' not in cap and 'mock only' not in cap and 'service is not built' not in cap, i
    assert 'devices/tests.rs' in cap or 'crates/orbyn-core/src/devices' in cap, i
    assert cap.count(PIN) == 1, i
expect = {'device-launcher-disabled': 'Beta', 'device-none': 'Beta', 'device-running': 'Beta', 'device-tabs': 'Beta', 'device-menu': 'Planned', 'device-narrow-panel': 'Planned',
          'device-panel-list-narrow': 'Planned', 'device-platform-unavailable-ios': 'Beta', 'device-platform-unavailable-both': 'Beta', 'device-action-not-booted': 'Beta',
          'device-action-timeout': 'Beta', 'device-action-too-large': 'Beta', 'device-fold-working': 'Beta', 'device-fold-unfolded-again': 'Beta', 'device-fold-narrow': 'Planned'}
for i, want in expect.items():
    got = re.findall(r'sbb-label">([^<]*)', b[i])
    assert got == [want], (i, got)
assert re.findall(r'sbb-label">([^<]*)', b['device-tool-versions-checking']) == ['Planned'] and b['device-tool-versions-checking'] == a['device-tool-versions-checking']
for i in ('device-fold-working', 'device-fold-unfolded-again', 'device-fold-narrow'):
    assert 'class="pb-rail"' not in b[i] and 'class="st beta"' in b[i] and 'Pixel Fold<span class="pb-x"' in b[i] and 'Planned</span><span class="pha">' not in b[i], i
assert b['device-fold-working'].count('aria-disabled="true"') == 8 and b['device-fold-unfolded-again'].count('aria-disabled="true"') == 0
assert 'Working on Pixel Fold…' in b['device-fold-working'] and 'Working on' not in b['device-fold-unfolded-again']
assert 'outline:2px solid var(--t1)' not in b['device-fold-unfolded-again']
gl = b['issues-gitlab-detail']
assert 'State: Open' in gl and 'Issue state, Open' not in gl and gl.count('aria-label="Edit description"') == 1 and 'aria-label="Change assignees"' in gl and 'aria-label="Change labels"' in gl
assert 'Planned</span></span></b></div><div class="kv"><span>Tracker' not in gl and re.findall(r'sbb-label">([^<]*)', gl) == ['Planned']
ca, cb = sections(C), sections(out_c)
assert imbalance(out_c) == imbalance(C), (imbalance(out_c), imbalance(C))
assert list(ca) == list(cb) and [i for i in ca if ca[i] != cb[i]] == ['terminal-input']
assert outside(C) == outside(out_c)
assert imbalance(cb['terminal-input']) == (0, 0)
ti = cb['terminal-input']
assert re.findall(r'sbb-label">([^<]*)', ti) == ['Beta'] and 'Planned: terminal' not in ti and 'zsh · fix/login' not in ti and 'Ask engine' not in ti and '#i-lock' not in ti

open(arg('--out-eng') or P['engineer-designs'], 'w', encoding='utf-8').write(out_e)
open(arg('--out-cmp') or P['components'], 'w', encoding='utf-8').write(out_c)
print('changed (%d): %s; components: terminal-input' % (len(CHANGED), ', '.join(CHANGED)))
