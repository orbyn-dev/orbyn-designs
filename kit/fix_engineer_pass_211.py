#!/usr/bin/env python3
"""Engineer, pass 211: the other 25 device-* frames that still said "the service (Engineering 4) is not built, mock only" (listed as not judged in pass 210).

Read against the app (origin/main 20661e3fe, 29 Nov 2026, via git fetch and git show only; see audit/pass-211-device-rest.md for every verdict and its evidence).
Nothing under crates/orbyn-core/src/devices, crates/orbynd/{src/routes,tests}/devices.rs, docs/devices.md, web/src/features/{devices,panels} changed between b253ab1e7 (pass 210) and 20661e3fe.

  engineer-designs.html, 25 device frames:
    The service is built: crates/orbyn-core/src/devices (list, detail, typed actions, fixed argv table, one writer) and crates/orbynd/src/routes/devices.rs, tested against
    fake adb, emulator and xcrun programs. Every "not built, mock only" sentence is replaced by what is built and tested, with the tests named, and each claim was read
    against DevicesPanel.tsx, DeviceView.tsx, DeviceTabs.tsx, FloatingDevice.tsx, PanelHost.tsx and the web tests.
    Stay Beta, caption only: device-launcher, -panel-list, -platform-unavailable, -reading-actions, -reading-failed, -reading-actions-failed, -panel-screenshot,
      -action-failed, -input-android, -rotate-landscape, -fold-picker (wrong claims corrected in several, see the audit).
    Stay Beta, caption and picture: device-picker, -tab-rename, -float-docked-hint (the real service sends no orientation for an iOS simulator, so the picture draws none),
      -shutdown (caption only: "the same note for any state" was wrong), -gone, -float (caption: the float window never shows a screenshot).
    Planned to Beta, picture redrawn (the web draws it and a named web test covers it): device-fold-unfolded, -fold-folded, -fold-none, -fold-unreported, -fold-error,
      -fold-hinge. The fold family drew the older rail-beside-device picture and a Planned pill; they now draw the panel as device-fold-working does (pass 210).
    Planned for layout, picture redrawn: device-fold-hinge-narrow (no width test), device-narrow-window (Beta to Planned for layout: the app opens the panel as an overlay
      at 380 px, and a Devices sheet does not exist on a phone).
    Wrong claims fixed in captions: the hinge block is not a popover (it sits under the toolbar, in the panel's column); a missing posture with a known angle reads
    "Not reported · 130°", not "130° alone"; the float window never shows a screenshot; any state that is not booted does not show the shut down note.

Idempotent: does nothing once the pin "Pass 211 (app origin/main 20661e3fe)" is in engineer-designs.html. --out-eng PATH writes there and leaves the artifact alone.
All counts asserted; bytes outside the changed sections identical; ids and order stable."""
import os
import re
import sys
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.join(os.path.dirname(HERE), 'artifacts')
P_ENG = os.path.join(ART, 'engineer-designs.html')


def arg(name):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else None


E = open(P_ENG, encoding='utf-8').read()
PIN = 'Pass 211 (app origin/main 20661e3fe)'
if PIN in E:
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


S = {m.group(1): m.group(0) for m in re.finditer(r'<section id="([^"]+)">.*?</section>', E, re.S)}
CHANGED = {}

OLD_BETA = ('Beta (built, mock only): orbyn-engineering #1203 and #1207 draw this against Engineering 1’s mock; the service (Engineering 4) is not built, '
            'so nothing here has run against a real device, adb or simctl.')
OLD_FOLD = 'Planned: the web panel is built hidden against a mock and Engineering 4’s service is not built.'
SVC = ('The service is built and tested against fake adb, emulator and xcrun programs (crates/orbyn-core/src/devices, tests.rs; crates/orbynd/tests/devices.rs; '
       'docs/devices.md, “As built”); the web tests run against the web’s mock service in jsdom, so nothing here has run against a real device, adb or simctl.')
BETA = 'Beta. orbyn-engineering #1203 and #1207 draw this. ' + SVC
FOLD_SVC = ('Service built and tested (devices/tests.rs: fold_runs_the_emulator_command_and_reads_the_posture_back, unfold_runs_the_emulator_command_and_reads_the_posture_back, '
            'hinge_sets_the_angle, hinge_presets_use_their_fixed_values; docs/devices.md, “As built”) against fake adb and emulator programs; nothing has run against a real emulator.')
PICTURE_FOLD = ('The picture is redrawn as the app draws the panel (as device-fold-working): the Beta pill, a tab row, the posture beside Running, the last screenshot in the stage '
                '(a sketch; the live screen is Planned, so the stage shows a screenshot only after Screenshot is pressed) and the toolbar as a row under it. '
                'It drew a rail beside the device and a Planned pill.')
DP = 'DevicesPanel.test.tsx'
DPS = 'DevicesPanel.states.test.tsx'
PH = 'PanelHost.devices.test.tsx'
PHT = 'PanelHost.tabs.test.tsx'
IOS_NOTE = ('The real service sends no orientation for an iOS simulator (devices/tests.rs the_list_reports_both_platforms_with_states_versions_and_orientation asserts none), '
            'so the bar shows none; the picture drew “Portrait” beside the iPhone and does not now.')


def stamp(p):
    return p[:-len('</p>')] + ' ' + PIN + '.</p>'


def beta(sid, head, subs=(), flip=None, picture=None, extra=''):
    """Replace the stale sentence by `head`; apply `subs` to the caption; `picture` edits the section after the caption."""
    s = S[sid]

    def cap(p):
        p = sub1(p, OLD_BETA, head)
        for old, new in subs:
            p = sub1(p, old, new)
        return stamp(p[:-len('</p>')] + extra + '</p>')

    s = caption(s, cap)
    if flip:
        s = label(s, *flip)
    if picture:
        s = picture(s)
    CHANGED[sid] = s


# ---------------------------------------------------------------------------------------------- caption-only Beta frames
beta('device-launcher',
     BETA + ' Web tests: ' + PHT + ' “always draws the plus; it lists everything that can be opened, and Reset tab order only once the order has changed” '
     '(the order Linked threads, Review and comments, Devices Beta, Crew views Planned, Open file…) and “shows Crew views in the launcher as Planned, before Open file…, and opens nothing”; '
     + PH + ' “shows a Devices tab and its list once the service reports devices, and the launcher can open it”, “opens the setup hub when no platform is available and the Planned setup client answers”, '
     '“draws no Devices tab, and a disabled launcher entry with the reason, when the service answers 404” and “does not show the Devices entry on a phone”.')

beta('device-panel-list',
     BETA + ' Web tests: ' + DP + ' “lists each device with its name, platform, version and state, and tags only the foldable ones”; ' + DPS + ' “lists every device and opens the chosen one as a tab; '
     'nothing is selected until a row is chosen”; model.test.ts “writes the two states the service sends, the postures and a missing angle” (a word it does not know reads Unknown). '
     'Service: the_list_reports_both_platforms_with_states_versions_and_orientation and an_adb_device_list_keeps_running_emulators_only.',
     [('(the service sends only booted and shutdown; any other word shows as Unknown, there is no Starting)',
       '(the service sends only booted and shutdown; the app also words frozen and crashed, which no service sends yet, and shows any other word as Unknown; there is no Starting)'),
      ('Refresh devices reads the list again.', 'Refresh devices reads the list again (no test presses it).')])

beta('device-platform-unavailable',
     BETA + ' Web tests: ' + DP + ' “shows the platform message when no device is listed and a platform is unavailable” (an Android sentence) and “shows the platform\'s own sentence when an action on its missing tools fails”; '
     'service: a_missing_android_tool_leaves_ios_working and an_action_on_a_missing_tool_is_tool_missing.')

beta('device-reading-actions',
     BETA + ' Web tests: ' + DPS + ' “says it is reading a device\'s actions and draws no toolbar while the read is open”; ' + DP + ' “offers Back, Home, Recents and Rotate on Android, and no fold control on a device that does not fold”. '
     'Service: detail_lists_the_actions_a_booted_android_supports and detail_hides_every_action_on_a_shutdown_device.')

beta('device-reading-failed',
     BETA + ' Web test: ' + DPS + ' “shows a platform read failure beside the other platform\'s devices”. Service: a_platform_tool_failure_is_available_false_with_fixed_copy and a_list_timeout_does_not_fail_the_other_platform.',
     [('Refresh devices reads the list again.', 'Refresh devices reads the list again (no test presses it).')])

beta('device-reading-actions-failed',
     BETA + ' Web tests: ' + DPS + ' “says so and draws no toolbar when reading a device\'s actions fails”, “uses the app\'s own sentence for every failed actions read, whatever the service code” (tool_timeout) '
     'and “removes a device the detail read no longer knows and reads the list again”. Service: detail_on_a_missing_tool_is_tool_missing and detail_for_an_unknown_id_is_device_not_found.',
     [('Refresh devices reads the list again.', 'Refresh devices reads the list again (no test presses it).')])

beta('device-panel-screenshot',
     BETA + ' Web tests: ' + DP + ' “shows a screenshot as an image and takes only a PNG” and “says so when the screenshot is not a PNG, and shows no image” (the test reads the sentence; none presses Try again); '
     'model.test.ts “takes a PNG within the cap and nothing else”; api.http.test.ts “treats every action write as Person-class and the reads as not”. Service: screenshot_answers_base64_png_and_reads_the_device_back, '
     'a_screenshot_that_is_not_a_png_is_tool_failed, a_screenshot_over_sixteen_mib_is_tool_output_too_large; crates/orbynd/tests/devices.rs device_reads_are_local_and_every_action_is_person_class.')

FAIL_NOTE = ('The web tests fail a Fold write and the picture shows a screenshot write; the sentence is built the same way for every write (“Couldn’t verb device. The service’s sentence”). '
             'No web test names person_required (the web shows its message like any other).')
beta('device-action-failed',
     BETA + ' Service: a_second_action_on_one_device_is_device_busy and, over HTTP, a_second_action_while_one_runs_is_device_busy_and_starts_no_tool; device_errors_have_the_fixed_copy. '
     'Web tests (' + DP + '): “shows the service\'s own sentence for a failed action (%s)” runs invalid_action, device_busy, device_not_booted, not_foldable, action_unsupported, tool_failed, tool_timeout and tool_output_too_large; '
     '“shows the service\'s message on a failure, and Try again repeats the same write once”; “drops a device the service no longer knows and reads the list again” (device_not_found). ' + FAIL_NOTE)

beta('device-input-android',
     BETA + ' Web tests: ' + DP + ' “offers Back, Home, Recents and Rotate on Android, and no fold control on a device that does not fold”, “shows the orientation the service reports and rotates to the next one in the contract\'s order” '
     'and “sends the first next orientation when none is reported, and shows none it did not receive”. Service: button_sends_back_and_recents_on_android, rotate_sets_the_value_and_reads_the_orientation_back, '
     'detail_lists_the_actions_a_booted_android_supports.',
     [('Touch and swipe need the live screen, which is not built (device-input-touch).',
       'Touch and swipe need the live screen, which is Planned: the production client has none (planned.test.ts “sends nothing for the Planned live screen, pointer, typing or agent state either”; '
       'DeviceLive.test.tsx “keeps the live screen Planned in production while the built toolbar keeps working”; device-input-touch).')])

beta('device-rotate-landscape',
     BETA + ' Web tests: ' + DP + ' “shows the orientation the service reports and rotates to the next one in the contract\'s order” (landscape_left, portrait_upside_down, landscape_right, portrait) and '
     '“sends the first next orientation when none is reported, and shows none it did not receive”. Service: rotate_sets_the_value_and_reads_the_orientation_back and surface_orientation_maps_the_four_rotations.')

beta('device-fold-picker',
     BETA + ' Web tests: ' + DP + ' “lists each device with its name, platform, version and state, and tags only the foldable ones” and “offers Back, Home, Recents and Rotate on Android, and no fold control on a device that does not fold”; '
     'model.test.ts “gives Android what the service lists, and fold only on a foldable that is running” and “gives iOS screenshot and power off only, with Rotate and Home planned and no fold or hinge”. '
     'Service: foldable_detection_is_true_from_the_device_state_rows, foldable_detection_is_false_for_a_flat_device, a_shutdown_foldable_avd_is_detected_from_its_config, '
     'a_foldable_name_in_the_avd_config_alone_is_not_foldable, an_ios_simulator_is_never_foldable, detail_adds_the_fold_actions_only_for_a_foldable.')

# ---------------------------------------------------------------------------------------------- caption fixes that need a wrong claim corrected
beta('device-gone',
     BETA + ' Web tests (' + DP + ' and ' + DPS + '): “drops a device the service no longer knows and reads the list again” (a write) and “removes a device the detail read no longer knows and reads the list again” (the read); '
     'both also check that the old “That device is gone. The list is up to date.” is not shown. Service: an_unlisted_id_is_device_not_found, detail_for_an_unknown_id_is_device_not_found, device_errors_have_the_fixed_copy.',
     [('With another tab open the panel stays on that tab; with none it is the list, as here.',
       'With another tab open the panel goes to the first tab still open (goneDevice in DevicesPanel.tsx; no test opens two tabs here); with none it is the list, as here.')])

beta('device-shutdown',
     BETA + ' Web tests: ' + DPS + ' “gives a shut-down device no controls and says where to start it”; ' + DP + ' “offers nothing to do on a device that is shut down”. '
     'Service: detail_hides_every_action_on_a_shutdown_device and a_shutdown_device_is_not_booted.',
     [('The same note shows for any state that is not booted; only a booted device gets a toolbar.',
       'The note is drawn for a shut down device only (DeviceView.tsx). The service sends only booted and shutdown; a state word the app does not know gets no toolbar and no note, '
       'and frozen and crashed, which no service sends yet, draw their own Planned overlays instead (device-frozen, device-crashed). Only a booted device gets a toolbar.'),
      ('Shut down is in the tab menu only for a booted device (device-float-docked-hint); the toolbar’s Power off is the same action.',
       'Shut down is in the tab menu only for a booted device (device-float-docked-hint; no test opens the menu of a shut down device); the toolbar’s Power off is the same action.')])


def _drop_orientation(s):
    return sub1(s, '<span aria-label="Orientation" style="font-size:12px;color:var(--t1);font-variant-numeric:tabular-nums">Portrait</span>', '')


beta('device-picker',
     BETA + ' Web tests: ' + DPS + ' “opens two devices as tabs and switches between them with +” (chooses iPhone 17 Pro from the menu), “gives a shut-down device no controls and says where to start it” and '
     '“shows the no-device state, without a Create a device button”. No test reads the state words in the menu, opens the menu when every device is open, or chooses All devices from the Devices menu. ' + IOS_NOTE,
     picture=_drop_orientation)

beta('device-tab-rename',
     BETA + ' Web tests: ' + DPS + ' “renames a tab inline, saves on Return and goes back to the device name when empty” (also checks the preference store) and “cancels a rename on Escape”. '
     'No test chooses Rename from the tab menu, leaves the field to save it, checks the 60 character limit or reads the bar after a rename. ' + IOS_NOTE,
     picture=_drop_orientation)

beta('device-float',
     BETA + ' Web test: ' + DPS + ' “floats the active device over the chat and docks it back in the panel” (the panel closes, the window is labelled with the device, Dock reopens the Devices tab; width 360 is stored). '
     'Not tested: dragging the title, resizing, the close ×, the not-booted sentence and the window closing when the device is no longer listed (all in FloatingDevice.tsx).',
     [('The window shows the last screenshot or “No screenshot yet. The live screen is Planned.”, and a device that is not booted says “Shut down. Start this device in its own tools to use the controls.” Not built: the live screen, and the window has no toolbar of its own (use Dock).',
       'The window never shows a screenshot: its stage is the note “No screenshot yet. The live screen is Planned.” for a booted device, and “Shut down. Start this device in its own tools to use the controls.” for one that is not (FloatingDevice.tsx). '
       'Not built: the live screen and the screenshot, and the window has no toolbar of its own (use Dock).')])

beta('device-float-docked-hint',
     BETA + ' Web test: ' + DPS + ' “opens the tab menu for the dev-only device-float-docked-hint frame” (Float over chat, Rename and Shut down are present; the frame opens the menu through a dev-only prop) and '
     '“floats the active device over the chat and docks it back in the panel” (chooses Float over chat). No test chooses Shut down from this menu; the toolbar’s Power off is tested instead '
     '(' + DP + ' “powers a device off and then offers nothing to do on it”). Service: power_off_reads_the_device_as_shutdown. ' + IOS_NOTE,
     picture=_drop_orientation)


# ---------------------------------------------------------------------------------------------- the fold family: redrawn panels
Y = S['device-action-timeout']
_a = Y.index('<div class="phd2">')
_b = Y.rindex('</aside>')
_panel = Y[_a:_b]
_k = _panel.index('<div style="display:flex;flex-direction:column;gap:8px;min-width:0">')
HEAD8 = _panel[:_k]                                      # header, tab row "Pixel 8"
HEADF = sub1(HEAD8, 'Pixel 8<span class="pb-x"', 'Pixel Fold<span class="pb-x"')
assert _panel.endswith('</span></div></div></div></div>'), 'timeout panel tail'
PILLS = _panel[_panel.rindex('<div style="display:flex;flex-wrap:wrap;gap:6px"><span class="st planned"'):-len('</div></div></div>')]
assert PILLS.count('class="st planned"') == 4 and PILLS.endswith('</div>')
ALERT = re.search(r'<div role="alert" style="display:flex;align-items:flex-start;gap:8px;padding:10px 12px;border-radius:12px;background:var\(--red-bg\).*?Try again</span></div>', _panel, re.S).group(0)
FOLD_ICON = '<svg class="ic sm" aria-hidden="true" viewBox="0 0 24 24"><rect x="3.5" y="5" width="17" height="14" rx="2.5"/><path d="M12 5v14M7.5 10.5l2 1.5-2 1.5M16.5 10.5l-2 1.5 2 1.5"/></svg>'
UNFOLD_ICON = '<svg class="ic sm" aria-hidden="true" viewBox="0 0 24 24"><rect x="3.5" y="5" width="17" height="14" rx="2.5"/><path d="M12 5v14M9.5 10.5l-2 1.5 2 1.5M14.5 10.5l2 1.5-2 1.5"/></svg>'
HINGE_ICON = '<svg class="ic sm" aria-hidden="true" viewBox="0 0 24 24"><path d="M4 19h13M4 19 15 6M9.5 19a5.5 5.5 0 0 0-1.9-4.1"/></svg>'


def tool(name, icon, popup='', on=False):
    svg = icon if icon.startswith('<svg') else '<svg class="ic sm" aria-hidden="true"><use href="#%s"/></svg>' % icon
    return '<span class="icb%s" role="button"%s aria-label="%s" title="%s">%s</span>' % (' on' if on else '', popup, name, name, svg)


ANDROID = [('Back', 'i-left'), ('Home', 'i-home'), ('Recents', 'i-layers'), ('Rotate', 'i-refresh'), ('Screenshot', 'i-scan'), ('Power off', 'i-bolt')]
SEP = '<span aria-hidden="true" style="width:1px;height:18px;margin:0 4px;background:var(--line)"></span>'


def toolbar(fold=(), hinge=False, hinge_on=False):
    """fold: 'Fold' and/or 'Unfold', in the order the app draws them (DeviceView.tsx)."""
    out = ''.join(tool(n, i) for n, i in ANDROID)
    if fold or hinge:
        out += SEP
        out += ''.join(tool(n, FOLD_ICON if n == 'Fold' else UNFOLD_ICON) for n in fold)
        if hinge:
            out += tool('Hinge angle', HINGE_ICON, ' aria-haspopup="dialog"', hinge_on)
    return '<div role="toolbar" aria-label="Device controls" style="display:flex;flex-wrap:wrap;align-items:center;gap:4px">' + out + '</div>'


def bar(name, posture=None, orientation=None):
    out = '<div style="display:flex;align-items:baseline;flex-wrap:wrap;gap:4px 10px"><b style="color:var(--t1)">%s</b><span class="t3" style="font-size:12px">Running</span>' % name
    if orientation:
        out += '<span aria-label="Orientation" style="font-size:12px;color:var(--t1);font-variant-numeric:tabular-nums">%s</span>' % orientation
    if posture:
        out += '<span aria-label="Posture" style="font-size:12px;color:var(--t1);font-variant-numeric:tabular-nums">%s</span>' % posture
    return out + '</div>'


def phone(w, aria, h=262):
    return ('<div class="pb-phone and" style="width:%dpx;height:%dpx;border-radius:18px" role="img" aria-label="%s"><div class="pb-app"><div class="pb-sb"><span>9:41</span>'
            '<span class="pb-punch"></span></div><div class="pb-ttl">Sign in</div><span class="pb-f">Email</span><span class="pb-f">Password</span><span class="pb-b">Sign in</span>'
            '<span class="pb-lnk">Forgot your password?</span></div><span class="pb-home"></span></div>') % (w, h, aria)


def stage(inner):
    return '<div style="display:flex;align-items:center;justify-content:center;padding:8px;border:1px solid var(--line);border-radius:8px;overflow:hidden">' + inner + '</div>'


def fold_panel(head, header_bar, stage_html, tools_html, blocks=''):
    return head + '<div style="display:flex;flex-direction:column;gap:8px;min-width:0">' + header_bar + stage_html + tools_html + blocks + PILLS + '</div></div></div>'


def replace_panel(s, new_panel, to_main_end=False):
    a = s.index('<div class="phd2">')
    b = s.rindex('</aside>')
    if to_main_end:
        # the hinge frames hung the popover after the panel, inside </main>: drop it
        end = s.index('</main>', b)
        return s[:a] + new_panel + '</aside>' + s[end:]
    return s[:a] + new_panel + s[b:]


def fold(sid, head, subs, flip, make_panel, to_main_end=False):
    s = S[sid]

    def cap(p):
        p = sub1(p, OLD_FOLD, head)
        for old, new in subs:
            p = sub1(p, old, new)
        return stamp(p)

    s = caption(s, cap)
    s = label(s, *flip)
    s = replace_panel(s, make_panel(s), to_main_end)
    CHANGED[sid] = s


UNFOLDED_BAR = 'Open · 180°'
fold('device-fold-unfolded',
     'Beta. ' + FOLD_SVC + ' Web tests (' + DP + '): “folds and unfolds with one write each and shows the posture the service returned” (Open · 180° at the start) and “offers Back, Home, Recents and Rotate on Android, '
     'and no fold control on a device that does not fold”.',
     [],
     ('Planned', 'Beta'),
     lambda s: fold_panel(HEADF, bar('Pixel Fold', UNFOLDED_BAR), stage(phone(280, 'Last screenshot, unfolded')), toolbar(['Fold'], True)))
# the picture note goes at the end of the caption, once
CHANGED['device-fold-unfolded'] = caption(CHANGED['device-fold-unfolded'], lambda p: p[:-len(' ' + PIN + '.</p>')] + ' ' + PICTURE_FOLD + ' ' + PIN + '.</p>')

fold('device-fold-folded',
     'Beta. ' + FOLD_SVC + ' Web test (' + DP + '): “folds and unfolds with one write each and shows the posture the service returned” (Closed · 0° after Fold, then Unfold is there to press); '
     'that the Fold button leaves the row while the posture is Closed, and that Hinge angle stays, is in DeviceView.tsx and not asserted by a test.',
     [('The narrow outer screen is a sketch; the panel is 420 px wide in the fold frames.',
       'The narrow outer screen is a sketch of a screenshot taken while closed. The panel is drawn 420 px wide in the fold frames; the app opens it at 380 px and the person can drag it between 320 px and 60% of the window (panelWidth.ts).')],
     ('Planned', 'Beta'),
     lambda s: fold_panel(HEADF, bar('Pixel Fold', 'Closed · 0°'), stage(phone(150, 'Last screenshot, closed', 292)), toolbar(['Unfold'], True)))
CHANGED['device-fold-folded'] = caption(CHANGED['device-fold-folded'], lambda p: p[:-len(' ' + PIN + '.</p>')] + ' ' + PICTURE_FOLD + ' ' + PIN + '.</p>')

fold('device-fold-none',
     'Beta. ' + SVC + ' Web tests: ' + DP + ' “offers Back, Home, Recents and Rotate on Android, and no fold control on a device that does not fold” and “offers only screenshot and power off on iOS, marks Rotate and Home Planned, '
     'and has no fold or hinge control”; model.test.ts “gives Android what the service lists, and fold only on a foldable that is running”. Service: detail_adds_the_fold_actions_only_for_a_foldable, '
     'fold_actions_on_a_flat_device_are_not_foldable, an_ios_simulator_is_never_foldable.',
     [],
     ('Planned', 'Beta'),
     lambda s: fold_panel(HEAD8, bar('Pixel 8', None, 'Portrait'), stage(phone(170, 'Last screenshot', 300)), toolbar()))
CHANGED['device-fold-none'] = caption(CHANGED['device-fold-none'], lambda p: p[:-len(' ' + PIN + '.</p>')]
                                      + ' The picture is redrawn as the app draws the panel (as device-fold-working): the Beta pill, a tab row, the orientation beside Running, the last screenshot in the stage '
                                      '(a sketch; the live screen is Planned) and the Android toolbar as a row under it with no separator. It drew a rail beside the device and a Planned pill. ' + PIN + '.</p>')

fold('device-fold-unreported',
     'Beta. ' + FOLD_SVC + ' Web test (' + DP + '): “renders whatever posture the service answers, not the one it asked for” (an answer with posture and angle null reads “Not reported”). '
     'Not asserted by a test: that Fold and Unfold are both shown then (DeviceView.tsx draws Unfold when the posture is null and Fold unless it is closed), and that the service reaches this state '
     '(parse::fold_from_states builds fold with both null when the two reads fail; the unit test passes a state id and an angle).',
     [('The same rule applies when only the angle is known: the bar shows the angle alone and no posture name (device-fold-hinge).',
       'When only the angle is known the bar reads “Not reported · 130°” (device-fold-hinge): the app writes the posture word first and “Not reported” when there is none, so it never shows an angle alone.')],
     ('Planned', 'Beta'),
     lambda s: fold_panel(HEADF, bar('Pixel Fold', 'Not reported'), stage(phone(280, 'Last screenshot')), toolbar(['Fold', 'Unfold'], True)))
CHANGED['device-fold-unreported'] = caption(CHANGED['device-fold-unreported'], lambda p: p[:-len(' ' + PIN + '.</p>')] + ' ' + PICTURE_FOLD + ' ' + PIN + '.</p>')

fold('device-fold-error',
     'Beta. ' + FOLD_SVC + ' Web tests (' + DP + '): “shows the service\'s message on a failure, and Try again repeats the same write once” (a Fold write, tool_failed, “Couldn’t fold Pixel Fold. The device tool could not do that. Try again.”, '
     'the posture is unchanged and Try again then folds) and “shows the service\'s own sentence for a failed action (%s)”. Service: device_errors_have_the_fixed_copy and a_screenshot_that_is_not_a_png_is_tool_failed '
     '(no service test makes a fold itself fail).',
     [],
     ('Planned', 'Beta'),
     lambda s: fold_panel(HEADF, bar('Pixel Fold', UNFOLDED_BAR), stage(phone(280, 'Last screenshot, unfolded')), toolbar(['Fold'], True),
                          sub1(ALERT, 'Couldn’t rotate Pixel 8. The device did not answer in time.', 'Couldn’t fold Pixel Fold. The device tool could not do that. Try again.')))
CHANGED['device-fold-error'] = caption(CHANGED['device-fold-error'], lambda p: p[:-len(' ' + PIN + '.</p>')] + ' ' + PICTURE_FOLD + ' The red line sits under the toolbar, which is enabled again. ' + PIN + '.</p>')

# ---- the hinge frames: the app draws the hinge control as a block under the toolbar (role dialog), not a popover; a missing posture with a known angle reads "Not reported · 130°"
HINGE_OLD = {sid: S[sid] for sid in ('device-fold-hinge', 'device-fold-hinge-narrow')}


def hinge_parts(sid):
    s = HINGE_OLD[sid]
    sketch = s[s.index('<div class="pb-phone and"'):s.index('<div class="pb-rail"')]
    assert sketch.endswith('</div></div></div>') or sketch.endswith('</div>'), sid
    m = re.search(r'<div class="menu" role="dialog" aria-label="Hinge angle"[^>]*>(.*)</div></main>', s, re.S)
    return sketch, m.group(1)


def hinge_panel(sid):
    sketch, inner = hinge_parts(sid)
    block = ('<div role="dialog" aria-label="Hinge angle" style="display:flex;flex-direction:column;gap:6px;padding:10px;border:1px solid var(--line);border-radius:8px">' + inner + '</div>')
    return fold_panel(HEADF, bar('Pixel Fold', 'Not reported · 130°'), stage(sketch), toolbar(['Fold'], True, True), block)


HINGE_BAR = ('so the bar shows 130° alone: a posture name',
             'so the bar reads “Not reported · 130°” (DeviceView.tsx writes the posture word before the angle, and “Not reported” when there is none; no test draws that pair): a posture name')
fold('device-fold-hinge',
     'Beta. ' + FOLD_SVC + ' Web tests (' + DP + '): “sets the hinge from a slider bounded 1 to 179 and sends one write on Set angle” and “sends a named preset, never a raw number, and closes the popover with the answer” '
     '(its title says popover; the block closes with the answer); “renders whatever posture the service answers, not the one it asked for”. Service: hinge_angles_outside_one_to_179_are_invalid_action. '
     'Not asserted by a test: that the slider starts at the reported angle.',
     [('The Hinge angle button opens a popover with a slider',
       'The Hinge angle button opens a block under the toolbar (role dialog, in the panel’s own column, not a floating popover) with a slider'),
      HINGE_BAR,
      ('The device is drawn in two halves split by the hinge as a sketch of the hinge at 130°.',
       'The two halves split by the hinge in the stage are a sketch of a screenshot taken at 130° (the app draws whatever image the device sent; the live screen is Planned). '
       'The Planned pills stay under the block, as in the app.')],
     ('Planned', 'Beta'),
     lambda s: hinge_panel('device-fold-hinge'), to_main_end=True)
CHANGED['device-fold-hinge'] = caption(CHANGED['device-fold-hinge'], lambda p: p[:-len(' ' + PIN + '.</p>')]
                                       + ' The picture is redrawn as the app draws the panel: the Beta pill, a tab row, the toolbar as a row with Hinge angle pressed and the hinge block under it. '
                                       'It drew a rail beside the device, a Planned pill and a floating popover. ' + PIN + '.</p>')

fold('device-fold-hinge-narrow',
     'Planned for layout. ' + FOLD_SVC + ' Web test (' + DP + '): “sets the hinge from a slider bounded 1 to 179 and sends one write on Set angle”.',
     [('At 320 px the popover (270 px wide) opens in the space above the device. It has the same slider, Set angle, the three presets and the one-line note as the wide frame; the toolbar is a row under the device.',
       'At 320 px the hinge block is the same full-width block under the toolbar (DeviceView.tsx and devices.css: .dev-hinge is in the column, nothing floats, nothing opens above the device). It has the same slider, '
       'Set angle, the three presets and the one-line note as the wide frame, and the toolbar wraps (flex-wrap). No test measures a width (jsdom): “keeps the controls inside a phone-width panel” opens Pixel Fold at 320 px '
       'but only asserts the toolbar is visible, so the layout stays Planned.'),
      ('The bar shows the angle alone, 130°, because the service answered no posture; a name is never worked out from the angle.',
       'The bar reads “Not reported · 130°” because the service answered no posture (the app writes the posture word first); a name is never worked out from the angle.')],
     ('Planned', 'Planned'),
     lambda s: hinge_panel('device-fold-hinge-narrow'), to_main_end=True)
CHANGED['device-fold-hinge-narrow'] = caption(CHANGED['device-fold-hinge-narrow'], lambda p: p[:-len(' ' + PIN + '.</p>')]
                                              + ' The picture is redrawn as the app draws the panel (as device-fold-hinge, at 320 px): it drew a rail beside the device, a Planned pill and a floating popover. ' + PIN + '.</p>')

# ---------------------------------------------------------------------------------------------- device-narrow-window: an overlay, not a docked 320 px panel
NW = S['device-narrow-window']


def nw_picture(s):
    s = _drop_orientation(s)
    s = sub1(s, '<main class="emain">', '<main class="emain" style="grid-template-columns:minmax(0,1fr);position:relative">')
    s = sub1(s, '<aside class="panel" style="width:320px;padding-top:44px">', '<aside class="panel ov" style="width:380px">')
    return s


beta('device-narrow-window',
     'Planned for layout. ' + SVC + ' The panel contents are the Beta ones (device-input-android, device-shutdown); the window layout is the shell’s: useLayout.test.tsx covers the widths (600 to 899 px is small, the panel an overlay) '
     'but no test draws the Devices panel at 800 px.',
     [('In an 800 px window the left bar is folded and the Devices tab is the whole side panel at 320 px; the thread keeps its width. Below 600 px the panel becomes a sheet from the right with a back arrow, like the Browser.',
       'In an 800 px window (the small layout) the left bar is a drawer and the side panel an overlay: it floats over the right of the thread, under the header, opens at 380 px (narrowest 320 px, widest 60% of the window) and moves nothing; '
       'the thread keeps its width (thread-panels.css, panelWidth.ts). The picture drew it docked beside the thread at 320 px. Below 600 px there is no Devices sheet: the launcher does not offer Devices on a phone '
       '(PanelHost.devices.test.tsx “does not show the Devices entry on a phone”).'),
      ('The panel is the built one: the tab row, then the device’s bar, stage and a toolbar that wraps.',
       'The panel is the built one: the tab row, then the device’s bar, stage and a toolbar that wraps. ' + IOS_NOTE)],
     flip=('Beta', 'Planned'), picture=nw_picture)

# ---------------------------------------------------------------------------------------------- assemble
out_e = E
for sid, new in CHANGED.items():
    m = sec(out_e, sid)
    out_e = out_e[:m.start()] + new + out_e[m.end():]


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
assert len(CHANGED) == 25, len(CHANGED)
assert outside(E) == outside(out_e), 'bytes outside the changed sections differ'
for i in CHANGED:
    assert imbalance(b[i]) == (0, 0), i
    cap = re.search(r'<p>.*?</p>', b[i], re.S).group(0)
    assert 'Engineering 4' not in cap and 'mock only' not in cap and 'service is not built' not in cap and 'not built, mock' not in cap, i
    assert cap.count(PIN) == 1, i
    assert 'devices/tests.rs' in cap or 'crates/orbyn-core/src/devices' in cap or i in ('device-float', 'device-float-docked-hint', 'device-tab-rename'), i
expect = {'device-launcher': 'Beta', 'device-panel-list': 'Beta', 'device-platform-unavailable': 'Beta', 'device-reading-actions': 'Beta', 'device-reading-failed': 'Beta',
          'device-reading-actions-failed': 'Beta', 'device-panel-screenshot': 'Beta', 'device-action-failed': 'Beta', 'device-gone': 'Beta', 'device-picker': 'Beta', 'device-shutdown': 'Beta',
          'device-input-android': 'Beta', 'device-rotate-landscape': 'Beta', 'device-fold-picker': 'Beta', 'device-fold-unfolded': 'Beta', 'device-fold-folded': 'Beta', 'device-fold-none': 'Beta',
          'device-fold-unreported': 'Beta', 'device-fold-error': 'Beta', 'device-fold-hinge': 'Beta', 'device-fold-hinge-narrow': 'Planned', 'device-tab-rename': 'Beta', 'device-float': 'Beta',
          'device-float-docked-hint': 'Beta', 'device-narrow-window': 'Planned'}
assert sorted(expect) == sorted(CHANGED)
for i, want in expect.items():
    got = re.findall(r'sbb-label">([^<]*)', b[i])
    assert got == [want], (i, got)
for i in ('device-fold-unfolded', 'device-fold-folded', 'device-fold-none', 'device-fold-unreported', 'device-fold-error', 'device-fold-hinge', 'device-fold-hinge-narrow'):
    assert 'class="pb-rail"' not in b[i] and 'class="st beta"' in b[i] and 'class="st planned" style="margin-left:8px' not in b[i], i
    assert b[i].count('aria-disabled="true"') == 0 and 'Working on' not in b[i], i
assert 'Not reported' in b['device-fold-unreported'] and b['device-fold-unreported'].count('aria-label="Unfold"') == 1 and b['device-fold-unreported'].count('aria-label="Fold"') == 1
assert b['device-fold-folded'].count('aria-label="Fold"') == 0 and b['device-fold-folded'].count('aria-label="Unfold"') == 1 and 'Closed · 0°' in b['device-fold-folded']
assert 'aria-label="Fold"' not in b['device-fold-none'] and 'aria-label="Hinge angle"' not in b['device-fold-none']
for i in ('device-fold-hinge', 'device-fold-hinge-narrow'):
    assert 'class="menu"' not in b[i] and b[i].count('role="dialog" aria-label="Hinge angle"') == 1 and 'Not reported · 130°' in b[i], i
assert 'role="alert"' in b['device-fold-error'] and 'Couldn’t fold Pixel Fold' in b['device-fold-error']
for i in ('device-picker', 'device-tab-rename', 'device-float-docked-hint', 'device-narrow-window'):
    assert 'aria-label="Orientation"' not in b[i] and 'Portrait' not in re.sub(r'<p>.*?</p>', '', b[i], flags=re.S), i
assert 'panel ov' in b['device-narrow-window'] and 'width:380px' in b['device-narrow-window']

open(arg('--out-eng') or P_ENG, 'w', encoding='utf-8').write(out_e)
print('changed (%d): %s' % (len(CHANGED), ', '.join(CHANGED)))
