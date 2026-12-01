#!/usr/bin/env python3
"""Engineer, pass 255: the H26 device-tools service routes merged; the frames show
what the service really does. Every h2 label stays Planned because the web client
has not been swapped.

App origin/main is 07c6d89c6. The pin "Pass 255 (app origin/main 07c6d89c6)" is
appended once to each changed or new caption.

Page 1 (artifacts/engineer-designs.html), five sections:

  device-tools-permissions
                      the three rows (Camera, Notifications, Location) read
                      "Acme · Unknown". The task named two selected spans
                      (Camera Ask, Notifications Allow); the source actually has
                      three: Location Deny carries the same selected style and is
                      selected too. All three become aria-pressed="false" with
                      the unselected style, and 0 selected spans remain. Directly
                      after the Not verified header div comes the line "Orbyn
                      can’t read these back from the device." The caption sentence
                      "“asked once” says it already has." is replaced with "Every
                      row reads Unknown: simctl and adb cannot read a permission
                      back, so the three buttons stay enabled and none is marked."

  device-tools-text
                      the caption gains, before the pass-255 pin, the sentence
                      that names the 12 steps, the one scale on both platforms,
                      iOS step 12 repeating step 11, and Unknown for a device that
                      cannot say its size.

  device-tools-location
                      the caption gains, before the pass-255 pin, the sentence
                      that the service remembers only the last place and
                      coordinates this service set, forgets them on restart, and
                      reads Unknown for coordinates the device cannot report.

  device-tools-push
                      directly under the payload editor comes the counter
                      "78 / 4,000" (N is the exact character count of the payload
                      text in the editor, formatted with a comma when needed).
                      The caption's production sentence is replaced with the
                      merged route (POST /api/devices/{id}/push), the 4,000
                      character JSON-object rule, the installed-user-app rule, the
                      red counter and disabled Send past the limit, the disabled
                      App list reading "No apps installed", and the answer shown
                      under the editor.

  device-tools-unavailable
                      the caption opens "Planned (H26): what a service without the
                      tools routes gets." and names the merged GET/PUT
                      /api/devices/{id}/tools and POST /api/devices/{id}/push
                      routes, the 404 from an older service, and the Planned
                      client until the web swap.

Page 2 (artifacts/engineer-designs-2.html), two new Planned sections in the
existing group "Devices (continued)", inserted after device-tools-appearance-android,
in this order, with one new TOC link each:

  device-tools-errors
                      the page-1 device-tools-appearance stage (iPhone drawer,
                      Appearance pane) with one red alert line at the end of the
                      .pb-dc container: "Another action is running on this
                      device."

  device-tools-push-result
                      the edited page-1 device-tools-push stage (with the counter)
                      with one red alert line at the end of the .pb-dc container:
                      "The simulator did not accept the notification."

The two copied stages are serialized compactly to keep page 2 under its 31,000
byte growth cap: a title attribute that only repeats the same aria-label is
dropped, and simple role/aria-hidden values are written unquoted (both are valid
HTML5; every element, class, style, value and rendered pixel is unchanged). The
inserted counter and alert keep their exact markup. Page 2 goes from 27 sections
to 29; its 10 groups are unchanged.

The page-1 TOC links are unchanged. All five page-1 h2 labels stay Planned, and
both new page-2 sections are Planned too. Page 1 grows 1,413 bytes net (89, 456,
296, 326 and 246 in the five sections), inside its 4,000-byte cap. Page 2 grows
30,130 bytes (15,170 and 14,831 for the two sections and 129 for the two TOC
links), inside 31,000.
Every change is an exact replacement inside a target section or a whole new
section/link: all bytes outside them, every newline included, are unchanged.
Both pages stay balanced HTML; no id is duplicated; every icon symbol id used by
the two new stages exists exactly once on page 2.

--out-page1 PATH / --out-page2 PATH read and write those copies instead of the
artifacts. --dry-run exercises every assertion and writes nothing at all. A
second run prints "already applied" and writes nothing. If an exact string is
missing, the caption is printed and the script exits 1 without writing.
"""
import hashlib
import os
import re
import sys
from html.parser import HTMLParser

import page2

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PAGE1 = os.path.join(ROOT, 'artifacts', 'engineer-designs.html')
PAGE2 = os.path.join(ROOT, 'artifacts', 'engineer-designs-2.html')

PIN = 'Pass 255 (app origin/main 07c6d89c6)'
PIN_SENTENCE = ' ' + PIN + '.'
APP_MAIN = '07c6d89c6'
PIN_247 = 'Pass 247 (app origin/main 597a47bc)'
PIN_247_SENTENCE = ' ' + PIN_247 + '.'

# Page 1.
PERMISSIONS = 'device-tools-permissions'
TEXT = 'device-tools-text'
LOCATION = 'device-tools-location'
PUSH = 'device-tools-push'
UNAVAILABLE = 'device-tools-unavailable'
APPEARANCE = 'device-tools-appearance'
P1_TARGETS = (PERMISSIONS, TEXT, LOCATION, PUSH, UNAVAILABLE)

MID = '\u00b7'
CAMERA_ROW_OLD = (
    '<div class="pb-rl"><b>Camera</b><small>Acme ' + MID + ' asked once'
    '</small></div>'
)
CAMERA_ROW_NEW = (
    '<div class="pb-rl"><b>Camera</b><small>Acme ' + MID + ' Unknown'
    '</small></div>'
)
NOTIFICATIONS_ROW_OLD = (
    '<div class="pb-rl"><b>Notifications</b><small>Acme</small></div>'
)
NOTIFICATIONS_ROW_NEW = (
    '<div class="pb-rl"><b>Notifications</b><small>Acme ' + MID + ' Unknown'
    '</small></div>'
)
LOCATION_ROW_OLD = '<div class="pb-rl"><b>Location</b><small>Acme</small></div>'
LOCATION_ROW_NEW = (
    '<div class="pb-rl"><b>Location</b><small>Acme ' + MID + ' Unknown'
    '</small></div>'
)

PERM_HEADER = (
    '<div style="display:flex;align-items:center;gap:8px;margin-bottom:2px">'
    '<span class="st "><i class="sd"></i>Not verified</span>'
    '<span class="t3" style="font-size:11.5px">Not seen on a real device yet'
    '</span></div>'
)
PERM_NOTE = (
    '<div class="t3" style="font-size:11.5px;margin:2px 0 4px">Orbyn '
    'can\u2019t read these back from the device.</div>'
)

PERM_SELECTED_STYLE = (
    'display:inline-flex;align-items:center;height:22px;padding:0 8px;'
    'border-radius:6px;font-size:11.5px;background:var(--main);'
    'color:var(--t1);box-shadow:0 0 0 1px var(--line)'
)
PERM_UNSELECTED_STYLE = (
    'display:inline-flex;align-items:center;height:22px;padding:0 8px;'
    'border-radius:6px;font-size:11.5px;color:var(--t3)'
)
CAMERA_ASK_OLD = (
    '<span role="button" aria-pressed="true" style="' + PERM_SELECTED_STYLE +
    '">Ask</span>'
)
CAMERA_ASK_NEW = (
    '<span role="button" aria-pressed="false" style="' + PERM_UNSELECTED_STYLE +
    '">Ask</span>'
)
NOTIFICATIONS_ALLOW_OLD = (
    '<span role="button" aria-pressed="true" style="' + PERM_SELECTED_STYLE +
    '">Allow</span>'
)
NOTIFICATIONS_ALLOW_NEW = (
    '<span role="button" aria-pressed="false" style="' + PERM_UNSELECTED_STYLE +
    '">Allow</span>'
)
LOCATION_DENY_OLD = (
    '<span role="button" aria-pressed="true" style="' + PERM_SELECTED_STYLE +
    '">Deny</span>'
)
LOCATION_DENY_NEW = (
    '<span role="button" aria-pressed="false" style="' + PERM_UNSELECTED_STYLE +
    '">Deny</span>'
)
SELECTED_NAMED = (CAMERA_ASK_OLD, NOTIFICATIONS_ALLOW_OLD)
SELECTED_ALL = (CAMERA_ASK_OLD, NOTIFICATIONS_ALLOW_OLD, LOCATION_DENY_OLD)
SELECTED_NEW = (CAMERA_ASK_NEW, NOTIFICATIONS_ALLOW_NEW, LOCATION_DENY_NEW)

PERM_CAP_OLD_SENT = '\u201casked once\u201d says it already has.'
PERM_CAP_NEW_SENT = (
    'Every row reads Unknown: simctl and adb cannot read a permission back, so '
    'the three buttons stay enabled and none is marked.'
)

TEXT_EXTRA = (
    ' The row names the step: 1 Extra small, 2 Small, 3 Default, 4 Large, 5 '
    'Larger, 6 Extra large, 7 2X large, then 8 to 12 Accessibility 1 to 5. The '
    'service has one scale on both platforms; on iOS step 12 repeats step 11, so '
    'Accessibility 5 shows the same size as Accessibility 4, and the row adds a '
    'muted line \u201cSame size as step 11 on iOS.\u201d there. A device that '
    'cannot say its size reads Unknown in place of the step.'
)
LOCATION_EXTRA = (
    ' The service remembers only the last place and coordinates this service set, '
    'and forgets them when it restarts: with nothing remembered Place reads None, '
    'both coordinate fields are empty and Set is disabled. Coordinates the device '
    'cannot report read Unknown.'
)

PUSH_OLD_SENT = (
    'In production a send answers \u201cSending a test notification is Planned. '
    'The service has no such route yet.\u201d in red under the editor; the '
    'platform\u2019s own error line shows there too.'
)
PUSH_NEW_SENT = (
    'The service now has the route (POST /api/devices/{id}/push). The payload is '
    'a JSON object with an aps object, up to 4,000 characters, and the app is an '
    'installed user app; the counter turns red and Send is disabled past the '
    'limit, and with no installed app the App list is disabled and reads '
    '\u201cNo apps installed\u201d. The answer shows under the editor (see '
    'device-tools-push-result).'
)
PAYLOAD_OPEN = (
    '<div role="textbox" aria-multiline="true" aria-label="Notification payload"'
)
PAYLOAD_RE = re.compile(re.escape(PAYLOAD_OPEN) + r'[^>]*>(.*?)</div>', re.S)
PAYLOAD_TEXT = (
    '{ "aps": { "alert": { "title": "Order shipped", "body": "Arrives Friday" } '
    '} }'
)
COUNTER_FMT = (
    '<div class="t3" style="font-size:11.5px;text-align:right;margin-top:2px">'
    '%s / 4,000</div>'
)

UNAVAILABLE_OLD_OPEN = 'Planned (H26): what production draws today.'
UNAVAILABLE_NEW_OPEN = (
    'Planned (H26): what a service without the tools routes gets. The routes are '
    'merged (GET/PUT /api/devices/{id}/tools, POST /api/devices/{id}/push); an '
    'older service answers 404 and the drawer, still on the Planned client until '
    'the web swap, draws this.'
)

# Page 2.
ERRORS_SID = 'device-tools-errors'
ERRORS_TITLE = 'Device tools: an action fails'
RESULT_SID = 'device-tools-push-result'
RESULT_TITLE = 'Device tools: push result'
GROUP = 'Devices (continued)'
NEXT_GROUP = 'New thread (continued)'
ANCHOR = 'device-tools-appearance-android'
LABEL_PLANNED = '<span class="sbb-label">Planned</span>'
LABEL_BETA = '<span class="sbb-label">Beta</span>'
PANE_TAIL = '</div></div></div></aside>'

ERRORS_CAPTION = (
    'Planned (H26). When the service refuses or fails an action, one red line '
    'under the controls shows its sentence, verbatim, and the controls work '
    'again. Fixed sentences: \u201cAnother action is running on this device.\u201d '
    '(device_busy: one action at a time per device), \u201cStart the device '
    'first.\u201d (device_not_booted), \u201cThis device cannot do that.\u201d '
    '(action_unsupported, for example clearing a location on Android). The '
    'others read the same way: \u201cThat action is not valid.\u201d '
    '(invalid_action), \u201cThe device tool could not do that. Try again.\u201d '
    '(tool_failed), \u201cThe device did not answer in time.\u201d (tool_timeout, '
    'also a push that times out), \u201cThat device is no longer there.\u201d '
    '(device_not_found) and \u201cThe device sent more than Orbyn can read.\u201d '
    '(tool_output_too_large). The text is always the service\u2019s own fixed '
    'sentence. ' + PIN + '.'
)
RESULT_CAPTION = (
    'Planned (H26). Send answers under the editor: ok shows a green '
    '\u201cSent.\u201d, a refusal shows in red \u201cThe simulator did not accept '
    'the notification.\u201d and the payload stays as typed. A payload that is '
    'not a JSON object with an aps object is refused before anything is sent: '
    '\u201cThe payload must be a JSON object with an aps object.\u201d Over 4,000 '
    'characters Send is disabled and the counter is red. ' + PIN + '.'
)
ERRORS_ALERT = (
    '<div role="alert" style="color:var(--red);font-size:12px;margin-top:6px">'
    'Another action is running on this device.</div>'
)
RESULT_ALERT = (
    '<div role="alert" style="color:var(--red);font-size:12px;margin-top:6px">'
    'The simulator did not accept the notification.</div>'
)
ERRORS_LINK = '<a href="#%s">%s</a>' % (ERRORS_SID, ERRORS_TITLE)
RESULT_LINK = '<a href="#%s">%s</a>' % (RESULT_SID, RESULT_TITLE)
GROUP_H = '<p class="group-h">%s</p>' % GROUP
NEXT_GROUP_H = '<p class="group-h">%s</p>' % NEXT_GROUP

# Counts and sizes in the current artifacts.
EXPECTED_P1_SECTIONS = 1733
EXPECTED_P2_SECTIONS_BEFORE = 27
EXPECTED_P2_SECTIONS_AFTER = 29
EXPECTED_P2_GROUPS = 10
P1_SECTION_DELTAS = {
    PERMISSIONS: 89,
    TEXT: 456,
    LOCATION: 296,
    PUSH: 326,
    UNAVAILABLE: 246,
}
P1_NET = 1413
P2_SECTION_DELTAS = {
    ERRORS_SID: 15_170,
    RESULT_SID: 14_831,
}
P2_LINK_NET = 129
P2_NET = 30_130
GROWTH_LIMIT = 4_000
P2_GROWTH_LIMIT = 31_000
PAGE1_LIMIT = 16_777_216
PAGE2_LIMIT = 1_000_000

# Sanity checks on the strings and counts built above.
assert PIN == 'Pass 255 (app origin/main 07c6d89c6)'
assert PIN.count(APP_MAIN) == 1 and PIN.endswith(')')
assert not PIN.endswith('.') and PIN.count('Pass') == 1
assert PIN_SENTENCE == ' ' + PIN + '.'
assert PIN_SENTENCE.startswith(' ') and PIN_SENTENCE.endswith(PIN + '.')
assert PIN_SENTENCE.count(PIN) == 1
assert len(PIN.encode('utf-8')) == 36, len(PIN.encode('utf-8'))
assert len(PIN_SENTENCE.encode('utf-8')) == 38
assert PIN_247 == 'Pass 247 (app origin/main 597a47bc)'
assert PIN_247_SENTENCE == ' ' + PIN_247 + '.'

assert P1_TARGETS == (PERMISSIONS, TEXT, LOCATION, PUSH, UNAVAILABLE)
assert len(P1_TARGETS) == 5 and len(set(P1_TARGETS)) == 5
assert APPEARANCE not in P1_TARGETS
assert ERRORS_SID == 'device-tools-errors'
assert RESULT_SID == 'device-tools-push-result'
assert len({ERRORS_SID, RESULT_SID, ANCHOR}) == 3
assert ERRORS_TITLE == 'Device tools: an action fails'
assert RESULT_TITLE == 'Device tools: push result'
assert '<' not in ERRORS_TITLE and '>' not in ERRORS_TITLE
assert '<' not in RESULT_TITLE and '>' not in RESULT_TITLE
assert GROUP == 'Devices (continued)' and NEXT_GROUP == 'New thread (continued)'
assert GROUP_H == '<p class="group-h">Devices (continued)</p>'
assert NEXT_GROUP_H == '<p class="group-h">New thread (continued)</p>'

assert CAMERA_ROW_OLD == (
    '<div class="pb-rl"><b>Camera</b><small>Acme ' + MID + ' asked once'
    '</small></div>')
assert CAMERA_ROW_NEW.endswith('Acme ' + MID + ' Unknown</small></div>')
assert CAMERA_ROW_OLD.count('asked once') == 1
assert CAMERA_ROW_NEW.count('Unknown') == 1
assert NOTIFICATIONS_ROW_OLD.endswith('<small>Acme</small></div>')
assert NOTIFICATIONS_ROW_NEW.endswith('Acme ' + MID + ' Unknown</small></div>')
assert LOCATION_ROW_OLD.endswith('<small>Acme</small></div>')
assert LOCATION_ROW_NEW.endswith('Acme ' + MID + ' Unknown</small></div>')
assert NOTIFICATIONS_ROW_OLD != LOCATION_ROW_OLD
assert len({CAMERA_ROW_OLD, NOTIFICATIONS_ROW_OLD, LOCATION_ROW_OLD}) == 3

assert PERM_HEADER.startswith('<div style="display:flex;align-items:center;gap:8px;')
assert PERM_HEADER.count('Not verified') == 1
assert PERM_HEADER.count('Not seen on a real device yet') == 1
assert PERM_HEADER.endswith('</span></div>')
assert PERM_NOTE.startswith('<div class="t3" style="font-size:11.5px;margin:2px 0 4px">')
assert PERM_NOTE.endswith('</div>')
assert 'Orbyn can\u2019t read these back from the device.' in PERM_NOTE
assert PERM_NOTE.count('\u2019') == 1 and PERM_NOTE.count("'") == 0
assert '<' not in PERM_NOTE[len('<div class="t3" style="font-size:11.5px;margin:2px 0 4px">'):-len('</div>')]

assert PERM_SELECTED_STYLE.startswith('display:inline-flex;')
assert 'background:var(--main);color:var(--t1);box-shadow:0 0 0 1px var(--line)' in PERM_SELECTED_STYLE
assert PERM_UNSELECTED_STYLE.endswith('font-size:11.5px;color:var(--t3)')
assert PERM_UNSELECTED_STYLE.count('background:') == 0
assert PERM_UNSELECTED_STYLE.count('box-shadow:') == 0
assert CAMERA_ASK_OLD.count('aria-pressed="true"') == 1
assert CAMERA_ASK_NEW.count('aria-pressed="false"') == 1
assert NOTIFICATIONS_ALLOW_OLD.count('>Allow</span>') == 1
assert LOCATION_DENY_OLD.count('>Deny</span>') == 1
assert len(SELECTED_NAMED) == 2 and len(set(SELECTED_NAMED)) == 2
assert len(SELECTED_ALL) == 3 and len(set(SELECTED_ALL)) == 3
assert len(SELECTED_NEW) == 3
# The task named Camera Ask and Notifications Allow as the two selected spans.
# The source also selects Location Deny with the same style; it is cleared too.
assert len(SELECTED_NAMED) == 2
assert LOCATION_DENY_OLD not in SELECTED_NAMED
assert len(SELECTED_NAMED) + 1 == len(SELECTED_ALL)

assert PERM_CAP_OLD_SENT == '\u201casked once\u201d says it already has.'
assert PERM_CAP_OLD_SENT.count('\u201c') == 1 and PERM_CAP_OLD_SENT.count('\u201d') == 1
assert PERM_CAP_NEW_SENT.startswith('Every row reads Unknown: ')
assert PERM_CAP_NEW_SENT.endswith('none is marked.')
assert PERM_CAP_NEW_SENT.count('simctl and adb') == 1
assert 'Planned' not in PERM_CAP_NEW_SENT

assert TEXT_EXTRA.startswith(' The row names the step: 1 Extra small, ')
assert TEXT_EXTRA.endswith('Unknown in place of the step.')
assert TEXT_EXTRA.count('Accessibility 1 to 5') == 1
assert TEXT_EXTRA.count('\u201cSame size as step 11 on iOS.\u201d') == 1
assert TEXT_EXTRA.count('\u201c') == 1 and TEXT_EXTRA.count('\u201d') == 1
assert TEXT_EXTRA.count("'") == 0
assert '<' not in TEXT_EXTRA and '>' not in TEXT_EXTRA
assert len(TEXT_EXTRA.encode('utf-8')) == 418, len(TEXT_EXTRA.encode('utf-8'))

assert LOCATION_EXTRA.startswith(' The service remembers only the last place ')
assert LOCATION_EXTRA.endswith('Coordinates the device cannot report read Unknown.')
assert LOCATION_EXTRA.count('Place reads None') == 1
assert LOCATION_EXTRA.count('Set is disabled') == 1
assert '<' not in LOCATION_EXTRA and '>' not in LOCATION_EXTRA
assert len(LOCATION_EXTRA.encode('utf-8')) == 258, len(LOCATION_EXTRA.encode('utf-8'))

assert PUSH_OLD_SENT.startswith('In production a send answers ')
assert PUSH_OLD_SENT.endswith('the platform\u2019s own error line shows there too.')
assert PUSH_OLD_SENT.count('\u201c') == 1 and PUSH_OLD_SENT.count('\u201d') == 1
assert PUSH_OLD_SENT.count('\u2019') == 1
assert PUSH_NEW_SENT.startswith('The service now has the route (POST /api/devices/{id}/push).')
assert PUSH_NEW_SENT.endswith('(see device-tools-push-result).')
assert PUSH_NEW_SENT.count('4,000') == 1
assert PUSH_NEW_SENT.count('\u201cNo apps installed\u201d') == 1
assert PUSH_NEW_SENT.count('\u201c') == 1 and PUSH_NEW_SENT.count('\u201d') == 1
assert PUSH_NEW_SENT.count('Planned') == 0
assert PUSH_OLD_SENT in (
    'In production a send answers \u201cSending a test notification is Planned. '
    'The service has no such route yet.\u201d in red under the editor; the '
    'platform\u2019s own error line shows there too.')
assert PAYLOAD_RE.search('<div role="textbox" aria-multiline="true" '
                         'aria-label="Notification payload" style="x">' +
                         PAYLOAD_TEXT + '</div>')
assert len(PAYLOAD_TEXT) == 78, len(PAYLOAD_TEXT)
assert COUNTER_FMT % format(len(PAYLOAD_TEXT), ',') == (
    '<div class="t3" style="font-size:11.5px;text-align:right;margin-top:2px">'
    '78 / 4,000</div>')

assert UNAVAILABLE_OLD_OPEN == 'Planned (H26): what production draws today.'
assert UNAVAILABLE_NEW_OPEN.startswith(
    'Planned (H26): what a service without the tools routes gets.')
assert UNAVAILABLE_NEW_OPEN.endswith('until the web swap, draws this.')
assert UNAVAILABLE_NEW_OPEN.count('GET/PUT /api/devices/{id}/tools') == 1
assert UNAVAILABLE_NEW_OPEN.count('POST /api/devices/{id}/push') == 1
assert UNAVAILABLE_NEW_OPEN.count('404') == 1
assert 'Planned' in UNAVAILABLE_NEW_OPEN

assert ERRORS_CAPTION.startswith('Planned (H26). When the service refuses or fails an action, ')
assert ERRORS_CAPTION.endswith(' ' + PIN + '.')
assert ERRORS_CAPTION.count(PIN) == 1
assert ERRORS_CAPTION.count('Another action is running on this device.') == 1
assert ERRORS_CAPTION.count('Start the device first.') == 1
assert ERRORS_CAPTION.count('This device cannot do that.') == 1
assert ERRORS_CAPTION.count('device_busy') == 1
assert ERRORS_CAPTION.count('device_not_booted') == 1
assert ERRORS_CAPTION.count('action_unsupported') == 1
assert ERRORS_CAPTION.count('\u201c') == 8 and ERRORS_CAPTION.count('\u201d') == 8
assert ERRORS_CAPTION.count('\u2019') == 1 and ERRORS_CAPTION.count("'") == 0
assert '<' not in ERRORS_CAPTION and '>' not in ERRORS_CAPTION
assert len(ERRORS_CAPTION.encode('utf-8')) == 873, len(ERRORS_CAPTION.encode('utf-8'))

assert RESULT_CAPTION.startswith('Planned (H26). Send answers under the editor: ')
assert RESULT_CAPTION.endswith(' ' + PIN + '.')
assert RESULT_CAPTION.count(PIN) == 1
assert RESULT_CAPTION.count('The simulator did not accept the notification.') == 1
assert RESULT_CAPTION.count('The payload must be a JSON object with an aps object.') == 1
assert RESULT_CAPTION.count('\u201c') == 3 and RESULT_CAPTION.count('\u201d') == 3
assert RESULT_CAPTION.count('\u2019') == 0 and RESULT_CAPTION.count("'") == 0
assert '<' not in RESULT_CAPTION and '>' not in RESULT_CAPTION
assert len(RESULT_CAPTION.encode('utf-8')) == 435, len(RESULT_CAPTION.encode('utf-8'))

assert ERRORS_ALERT == (
    '<div role="alert" style="color:var(--red);font-size:12px;margin-top:6px">'
    'Another action is running on this device.</div>')
assert RESULT_ALERT == (
    '<div role="alert" style="color:var(--red);font-size:12px;margin-top:6px">'
    'The simulator did not accept the notification.</div>')
assert ERRORS_ALERT.count('role="alert"') == 1
assert RESULT_ALERT.count('role="alert"') == 1
assert ERRORS_LINK == (
    '<a href="#device-tools-errors">Device tools: an action fails</a>')
assert RESULT_LINK == (
    '<a href="#device-tools-push-result">Device tools: push result</a>')
assert 'Planned' not in ERRORS_LINK and 'Planned' not in RESULT_LINK
assert ERRORS_LINK.count('<a href="#') == 1 and ERRORS_LINK.count('</a>') == 1
assert RESULT_LINK.count('<a href="#') == 1 and RESULT_LINK.count('</a>') == 1

assert EXPECTED_P1_SECTIONS == 1733
assert EXPECTED_P2_SECTIONS_BEFORE == 27
assert EXPECTED_P2_SECTIONS_AFTER == EXPECTED_P2_SECTIONS_BEFORE + 2 == 29
assert EXPECTED_P2_GROUPS == 10
assert len(P1_SECTION_DELTAS) == 5
assert sum(P1_SECTION_DELTAS.values()) == P1_NET == 1413
assert P1_SECTION_DELTAS[PERMISSIONS] == 89
assert P1_SECTION_DELTAS[TEXT] == 456
assert P1_SECTION_DELTAS[LOCATION] == 296
assert P1_SECTION_DELTAS[PUSH] == 326
assert P1_SECTION_DELTAS[UNAVAILABLE] == 246
assert len(P2_SECTION_DELTAS) == 2
assert sum(P2_SECTION_DELTAS.values()) + P2_LINK_NET == P2_NET == 30_130
assert P2_SECTION_DELTAS[ERRORS_SID] == 15_170
assert P2_SECTION_DELTAS[RESULT_SID] == 14_831
assert 0 < P1_NET < GROWTH_LIMIT
assert 0 < P2_NET < P2_GROWTH_LIMIT
assert P2_LINK_NET == len((ERRORS_LINK + RESULT_LINK).encode('utf-8'))

# ------------------------------------------------------------------------------------------------ arguments
def arg(name):
    if name not in sys.argv:
        return None
    at = sys.argv.index(name)
    assert at + 1 < len(sys.argv), name
    return sys.argv[at + 1]


OUT1 = arg('--out-page1')
OUT2 = arg('--out-page2')
DRY = '--dry-run' in sys.argv
READ1 = os.path.abspath(OUT1) if OUT1 else PAGE1
READ2 = os.path.abspath(OUT2) if OUT2 else PAGE2
assert os.path.realpath(READ1) != os.path.realpath(READ2), (
    'page 1 and page 2 are the same path')
assert os.path.exists(READ1), READ1
assert os.path.exists(READ2), READ2
if DRY:
    WRITE1 = None
    WRITE2 = None
else:
    WRITE1 = os.path.abspath(OUT1) if OUT1 else PAGE1
    WRITE2 = os.path.abspath(OUT2) if OUT2 else PAGE2
assert WRITE1 is None or os.path.realpath(WRITE1) == os.path.realpath(READ1)
assert WRITE2 is None or os.path.realpath(WRITE2) == os.path.realpath(READ2)


# ------------------------------------------------------------------------------------------------ helpers
def read_text(path):
    with open(path, encoding='utf-8', newline='') as f:
        return f.read()


def write_text(path, text):
    data = text.encode('utf-8')
    with open(path, 'w', encoding='utf-8', newline='') as f:
        f.write(text)
    with open(path, 'rb') as f:
        assert f.read() == data, ('write did not round-trip', path)
    assert os.path.getsize(path) == len(data), (path, os.path.getsize(path), len(data))


def sha256(data):
    if isinstance(data, str):
        data = data.encode('utf-8')
    return hashlib.sha256(data).hexdigest()


def blen(text):
    return len(text.encode('utf-8'))


def sub1(s, old, new, what=''):
    assert old, what
    n = s.count(old)
    assert n == 1, '%s: expected exactly 1 occurrence, found %d' % (
        what or old[:120], n)
    return s.replace(old, new, 1)


class Balance(HTMLParser):
    VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link',
            'meta', 'param', 'source', 'track', 'wbr'}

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


class DomTokens(HTMLParser):
    """Tag/attribute tokens, enough to prove a compact serialization is the same DOM."""
    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.tokens = []

    def handle_starttag(self, tag, attrs):
        self.tokens.append(('start', tag, tuple(sorted(attrs))))

    def handle_startendtag(self, tag, attrs):
        self.tokens.append(('startend', tag, tuple(sorted(attrs))))

    def handle_endtag(self, tag):
        self.tokens.append(('end', tag, ()))

    def handle_data(self, data):
        if data:
            self.tokens.append(('data', data))


def dom_tokens(html, drop_titles=False):
    p = DomTokens()
    p.feed(html)
    if not drop_titles:
        return p.tokens
    out = []
    for token in p.tokens:
        if token[0] in ('start', 'startend'):
            out.append((token[0], token[1],
                        tuple(pair for pair in token[2] if pair[0] != 'title')))
        else:
            out.append(token)
    return out


def section_ids(text):
    return re.findall(r'<section id="([^"]+)">', text)


def read_section(text, sid):
    marker = '<section id="%s">' % sid
    n = text.count(marker)
    assert n == 1, (sid, 'section marker count', n)
    start = text.index(marker)
    end = text.index('</section>', start) + len('</section>')
    sec = text[start:end]
    assert sec.startswith(marker), sid
    assert sec.endswith('</section>'), sid
    assert sec.count('<section') == 1, (sid, 'nested section')
    assert sec.count('</section>') == 1, (sid, 'nested section close')
    return sec


def caption_of(sec, sid=None):
    h2_end = sec.index('</h2>') + len('</h2>')
    assert sec.count('<h2>', 0, h2_end) == 1, (sid, 'h2 count')
    assert sec[h2_end:h2_end + 3] == '<p>', (sid, 'caption is not the first paragraph')
    p_end = sec.index('</p>', h2_end)
    cap = sec[h2_end + len('<p>'):p_end]
    assert cap, (sid, 'empty caption')
    assert '<' not in cap and '>' not in cap, (sid, 'caption has markup')
    return h2_end, p_end, cap


def set_caption(sec, sid, old_cap, new_cap):
    old = '<p>%s</p>' % old_cap
    assert sec.count(old) == 1, (sid, 'old caption count', sec.count(old))
    out = sec.replace(old, '<p>%s</p>' % new_cap, 1)
    assert out.count('<p>%s</p>' % new_cap) == 1, (sid, 'new caption count')
    assert out.count(old) == 0, (sid, 'old caption remains')
    return out


def h2_label(sec, sid=None):
    m = re.search(r'<span class="sbb-label">([^<]*)</span>', sec)
    assert m and m.group(1) in ('Planned', 'Beta'), (sid, 'h2 label')
    return m.group(1)


def outside_chunks(text, pieces):
    spans = []
    for label, piece in pieces:
        assert piece, label
        assert text.count(piece) == 1, (label, 'piece count', text.count(piece))
        start = text.index(piece)
        spans.append((start, start + len(piece), label))
    spans.sort()
    out, previous = [], 0
    for start, end, label in spans:
        assert start >= previous, (label, 'overlapping allowed spans')
        out.append(text[previous:start])
        previous = end
    out.append(text[previous:])
    return out


def missing(page, sid, cap, what, wanted, found):
    print('%s: missing exact string in section %s: %s' % (page, sid, what))
    print('wanted: %s' % wanted)
    print('found: %s' % found)
    print('caption: %s' % cap)
    sys.exit(1)


def source_stage(sec, sid):
    assert sec.startswith('<section id="%s">' % sid), sid
    assert sec.endswith('</section>'), sid
    assert sec.count('<div class="stage">') == 1, (sid, 'stage count')
    at = sec.index('<div class="stage">')
    stage = sec[at:sec.rindex('</section>')]
    assert stage.startswith('<div class="stage">') and stage.endswith('</div>'), sid
    assert stage.count('<div class="stage">') == 1, sid
    assert stage.count(' id="') == 0, (sid, 'stage has an id')
    assert '<section' not in stage, (sid, 'stage has a section')
    assert imbalance(stage) == (0, 0), (sid, 'stage is unbalanced', imbalance(stage))
    return stage


def add_alert_to_stage(stage, alert, sid):
    """Put the alert at the end of the .pb-dc pane, inside the drawer."""
    assert stage.count('<div class="pb-drawer"') == 1, (sid, 'drawer')
    assert stage.count('<div class="pb-dc">') == 1, (sid, 'pane')
    assert stage.count(PANE_TAIL) == 1, (sid, 'pane tail', stage.count(PANE_TAIL))
    dc = stage.index('<div class="pb-dc">')
    tail = stage.index(PANE_TAIL, dc)
    pane = stage[dc:tail + len('</div>')]
    assert pane.startswith('<div class="pb-dc">') and pane.endswith('</div>'), sid
    assert pane.count('<div class="pb-dc">') == 1, sid
    assert alert not in pane, (sid, 'alert already in pane')
    new_pane = pane[:-len('</div>')] + alert + '</div>'
    out = stage[:dc] + new_pane + stage[tail + len('</div>'):]
    assert out.startswith('<div class="stage">') and out.endswith('</div>'), sid
    assert out.count(alert) == 1, (sid, 'alert count')
    assert out.count('<div class="pb-dc">') == 1, (sid, 'pane count')
    assert new_pane.endswith(alert + '</div>'), sid
    assert imbalance(out) == (0, 0), (sid, 'stage with alert is unbalanced',
                                    imbalance(out))
    return out


TAG_RE = re.compile(r'<[^>]+>')
ARIA_LABEL_RE = re.compile(r' aria-label="([^"]*)"')
TITLE_RE = re.compile(r' title="([^"]*)"')
UNQUOTE_RE = re.compile(r'\s(role|aria-hidden)="([^" ]*)"')


def _compact_tag(m):
    tag = m.group(0)
    # A slash directly after an unquoted value would join it; leave self-closing
    # tags exactly as they are.
    if tag.rstrip().endswith('/>'):
        return tag
    am = ARIA_LABEL_RE.search(tag)
    tm = TITLE_RE.search(tag)
    if am and tm and am.group(1) == tm.group(1):
        tag = tag[:tm.start()] + tag[tm.end():]
    tag = UNQUOTE_RE.sub(lambda x: ' %s=%s' % (x.group(1), x.group(2)), tag)
    return tag


def compact_stage(stage):
    """Serialize the copied stage compactly, keeping every element and value.

    The only attribute dropped is a title that repeats the same aria-label; all
    other attributes and all text stay. role and aria-hidden values are unquoted
    (HTML5 allows this). This keeps the two exact stage copies under the page-2
    growth cap without a visible change.
    """
    assert stage.startswith('<div class="stage">') and stage.endswith('</div>'), stage[:40]
    inner = stage[len('<div class="stage">'):-len('</div>')]
    out = '<div class="stage">' + TAG_RE.sub(_compact_tag, inner) + '</div>'
    assert out.startswith('<div class="stage">') and out.endswith('</div>')
    assert out.count('<div class="stage">') == 1
    assert out.count(' id="') == 0
    assert imbalance(out) == (0, 0), ('compacted stage is unbalanced', imbalance(out))
    # Same tags, text and attribute values, apart from the redundant titles.
    assert dom_tokens(out, drop_titles=True) == dom_tokens(stage, drop_titles=True), (
        'the compact stage is not the same DOM')
    assert len(out) < len(stage), (len(out), len(stage))
    return out


# ------------------------------------------------------------------------------------------------ read both pages
page1_before = read_text(READ1)
page1_bytes = page1_before.encode('utf-8')
with open(READ1, 'rb') as f:
    assert f.read() == page1_bytes, 'page 1 did not read back byte for byte'
page1_sha = sha256(page1_bytes)
page1_len = len(page1_bytes)

page2_before = read_text(READ2)
page2_bytes = page2_before.encode('utf-8')
with open(READ2, 'rb') as f:
    assert f.read() == page2_bytes, 'page 2 did not read back byte for byte'
page2_sha = sha256(page2_bytes)
page2_len = len(page2_bytes)

assert page1_before.startswith('<title>Orbyn Engineer Designs</title>'), 'not page 1'
assert not page1_before.startswith('<!doctype html>'), 'page 1 must not carry a skeleton'
assert page2_before.startswith(page2.SKELETON_HEAD), 'not page 2'
assert page2_before.endswith(page2.SKELETON_TAIL), 'page 2 skeleton tail'
assert not page2_before.endswith('\n'), 'page 2 has a trailing newline'

ids1_before = section_ids(page1_before)
ids2_before = section_ids(page2_before)
assert len(ids1_before) == EXPECTED_P1_SECTIONS, len(ids1_before)
assert len(set(ids1_before)) == EXPECTED_P1_SECTIONS, 'page 1 section ids are not unique'
assert len(ids2_before) in (EXPECTED_P2_SECTIONS_BEFORE, EXPECTED_P2_SECTIONS_AFTER), (
    len(ids2_before))
assert len(set(ids2_before)) == len(ids2_before), 'page 2 section ids are not unique'
assert page1_before.count('<section id=') == EXPECTED_P1_SECTIONS
assert page1_before.count('</section>') == EXPECTED_P1_SECTIONS
assert page2_before.count('<section id=') == len(ids2_before)
assert page2_before.count('</section>') == len(ids2_before)
assert page1_len < PAGE1_LIMIT, (page1_len, PAGE1_LIMIT)
assert page2_len < PAGE2_LIMIT, (page2_len, PAGE2_LIMIT)
assert imbalance(page1_before) == (0, 0), ('page 1 is unbalanced', imbalance(page1_before))
assert imbalance(page2_before) == (0, 0), ('page 2 is unbalanced', imbalance(page2_before))

for _sid in P1_TARGETS:
    assert ids1_before.count(_sid) == 1, _sid
    assert ids2_before.count(_sid) == 0, (_sid, 'on page 2')
assert ids1_before.count(APPEARANCE) == 1
assert ids2_before.count(ANCHOR) == 1, ANCHOR
assert page2_before.count(GROUP_H) == 1, page2_before.count(GROUP_H)
groups_before = re.findall(r'<p class="group-h">(.*?)</p>', page2_before)
assert len(groups_before) == EXPECTED_P2_GROUPS, groups_before
assert groups_before[-1] == 'Explorer', groups_before[-1]
assert page2_before.index(GROUP_H) < page2_before.index(
    '<section id="%s">' % ANCHOR) < page2_before.index(NEXT_GROUP_H)
assert page2_before.count(NEXT_GROUP_H) == 1
assert page2_before.count('<a href="#') == len(ids2_before)
assert page2_before.count('<p class="note">') == 1

old = {sid: read_section(page1_before, sid) for sid in P1_TARGETS}
appearance_sec = read_section(page1_before, APPEARANCE)

# ------------------------------------------------------------------------------------------------ page-1 section builds
def counter_for(stage, sid):
    matches = list(PAYLOAD_RE.finditer(stage))
    assert len(matches) == 1, (sid, 'payload editor count', len(matches))
    payload = matches[0].group(1)
    assert payload == PAYLOAD_TEXT, (sid, 'payload text', payload)
    n = len(payload)
    assert n == 78, (sid, 'payload length', n)
    return COUNTER_FMT % format(n, ',')


def replace_in_permission_row(sec, label, old, new):
    """Replace one span inside the Camera, Notifications or Location row."""
    at = sec.index('<div class="pb-rl"><b>%s</b>' % label)
    row_start = sec.rindex('<div class="pb-row">', 0, at)
    row_end = sec.index('</div></div>', at) + len('</div></div>')
    row = sec[row_start:row_end]
    assert row.count(old) == 1, (label, 'row span count', row.count(old))
    return sec[:row_start] + row.replace(old, new, 1) + sec[row_end:]


def build_permissions(sec):
    sid = PERMISSIONS
    cap = caption_of(sec, sid)[2]
    out = sub1(sec, CAMERA_ROW_OLD, CAMERA_ROW_NEW, 'page 1 Camera row')
    out = sub1(out, NOTIFICATIONS_ROW_OLD, NOTIFICATIONS_ROW_NEW,
               'page 1 Notifications row')
    out = sub1(out, LOCATION_ROW_OLD, LOCATION_ROW_NEW, 'page 1 Location row')
    assert out.count(CAMERA_ROW_OLD) == 0
    assert out.count(NOTIFICATIONS_ROW_OLD) == 0
    assert out.count(LOCATION_ROW_OLD) == 0
    assert out.count(CAMERA_ROW_NEW) == 1
    assert out.count(NOTIFICATIONS_ROW_NEW) == 1
    assert out.count(LOCATION_ROW_NEW) == 1

    assert out.count(PERM_SELECTED_STYLE) == 3, out.count(PERM_SELECTED_STYLE)
    assert out.count('aria-pressed="true"') == 3, out.count('aria-pressed="true"')
    for _name, _old, _new in zip(('Camera Ask', 'Notifications Allow', 'Location Deny'),
                                 SELECTED_ALL, SELECTED_NEW):
        out = sub1(out, _old, _new, 'page 1 selected span ' + _name)
    assert out.count(PERM_SELECTED_STYLE) == 0
    assert out.count('aria-pressed="true"') == 0
    assert out.count('aria-pressed="false"') >= 9

    out = sub1(out, PERM_HEADER, PERM_HEADER + PERM_NOTE, 'page 1 permission note')
    assert out.count(PERM_NOTE) == 1
    assert out.index(PERM_NOTE) > out.index(PERM_HEADER)
    assert out.index(PERM_NOTE) < out.index(CAMERA_ROW_NEW)

    new_cap = sub1(cap, PERM_CAP_OLD_SENT, PERM_CAP_NEW_SENT,
                   'page 1 permissions caption sentence')
    new_cap = new_cap + PIN_SENTENCE
    out = set_caption(out, sid, cap, new_cap)
    verify_new_section(out, sid)
    return out


def build_text(sec):
    sid = TEXT
    cap = caption_of(sec, sid)[2]
    assert cap.endswith(PIN_247_SENTENCE), (sid, 'pass-247 pin is not the caption ending')
    assert cap.count(PIN_247) == 1
    new_cap = cap + TEXT_EXTRA + PIN_SENTENCE
    out = set_caption(sec, sid, cap, new_cap)
    verify_new_section(out, sid)
    return out


def build_location(sec):
    sid = LOCATION
    cap = caption_of(sec, sid)[2]
    assert cap.endswith(PIN_247_SENTENCE), (sid, 'pass-247 pin is not the caption ending')
    assert cap.count(PIN_247) == 1
    new_cap = cap + LOCATION_EXTRA + PIN_SENTENCE
    out = set_caption(sec, sid, cap, new_cap)
    verify_new_section(out, sid)
    return out


def build_push(sec):
    sid = PUSH
    cap = caption_of(sec, sid)[2]
    counter = counter_for(sec, sid)
    stage_at = sec.index('<div class="stage">')
    stage = sec[stage_at:sec.rindex('</section>')]
    m = PAYLOAD_RE.search(stage)
    assert m, (sid, 'payload editor')
    new_stage = stage[:m.end()] + counter + stage[m.end():]
    assert new_stage.count(counter) == 1
    assert new_stage.count('role="textbox" aria-multiline="true" aria-label="Notification payload"') == 1
    assert new_stage.index(counter) > new_stage.index(PAYLOAD_OPEN)
    assert new_stage.index(counter) < new_stage.index('aria-label="App"')
    assert imbalance(new_stage) == (0, 0), (sid, 'stage is unbalanced', imbalance(new_stage))
    out = sec[:stage_at] + new_stage + sec[sec.rindex('</section>'):]

    new_cap = sub1(cap, PUSH_OLD_SENT, PUSH_NEW_SENT,
                   'page 1 push caption sentence')
    assert new_cap.count(PUSH_NEW_SENT) == 1
    new_cap = new_cap + PIN_SENTENCE
    out = set_caption(out, sid, cap, new_cap)
    verify_new_section(out, sid)
    return out


def build_unavailable(sec):
    sid = UNAVAILABLE
    cap = caption_of(sec, sid)[2]
    assert cap.startswith(UNAVAILABLE_OLD_OPEN), (sid, 'old caption opening')
    assert cap.count(PIN_247) == 0
    new_cap = sub1(cap, UNAVAILABLE_OLD_OPEN, UNAVAILABLE_NEW_OPEN,
                   'page 1 unavailable caption opening')
    new_cap = new_cap + PIN_SENTENCE
    out = set_caption(sec, sid, cap, new_cap)
    verify_new_section(out, sid)
    return out


BUILDERS = {
    PERMISSIONS: build_permissions,
    TEXT: build_text,
    LOCATION: build_location,
    PUSH: build_push,
    UNAVAILABLE: build_unavailable,
}


def build_new_section(sec, sid):
    return BUILDERS[sid](sec)


def reverse_section(sec, sid):
    assert sec.startswith('<section id="%s">' % sid), sid
    assert sec.endswith('</section>'), sid
    new_cap = caption_of(sec, sid)[2]
    assert new_cap.endswith(PIN_SENTENCE), (sid, 'caption pin')
    if sid == PERMISSIONS:
        old_cap = new_cap[:-len(PIN_SENTENCE)]
        old_cap = sub1(old_cap, PERM_CAP_NEW_SENT, PERM_CAP_OLD_SENT,
                       'reverse permissions sentence')
        out = set_caption(sec, sid, new_cap, old_cap)
        out = sub1(out, PERM_HEADER + PERM_NOTE, PERM_HEADER,
                   'reverse permission note')
        out = replace_in_permission_row(out, 'Location', LOCATION_DENY_NEW,
                                        LOCATION_DENY_OLD)
        out = replace_in_permission_row(out, 'Notifications', NOTIFICATIONS_ALLOW_NEW,
                                        NOTIFICATIONS_ALLOW_OLD)
        out = replace_in_permission_row(out, 'Camera', CAMERA_ASK_NEW,
                                        CAMERA_ASK_OLD)
        out = sub1(out, LOCATION_ROW_NEW, LOCATION_ROW_OLD, 'reverse Location row')
        out = sub1(out, NOTIFICATIONS_ROW_NEW, NOTIFICATIONS_ROW_OLD,
                   'reverse Notifications row')
        out = sub1(out, CAMERA_ROW_NEW, CAMERA_ROW_OLD, 'reverse Camera row')
    elif sid == TEXT:
        assert new_cap.endswith(TEXT_EXTRA + PIN_SENTENCE), sid
        old_cap = new_cap[:-len(TEXT_EXTRA + PIN_SENTENCE)]
        out = set_caption(sec, sid, new_cap, old_cap)
    elif sid == LOCATION:
        assert new_cap.endswith(LOCATION_EXTRA + PIN_SENTENCE), sid
        old_cap = new_cap[:-len(LOCATION_EXTRA + PIN_SENTENCE)]
        out = set_caption(sec, sid, new_cap, old_cap)
    elif sid == PUSH:
        old_cap = new_cap[:-len(PIN_SENTENCE)]
        old_cap = sub1(old_cap, PUSH_NEW_SENT, PUSH_OLD_SENT,
                       'reverse push sentence')
        out = set_caption(sec, sid, new_cap, old_cap)
        counter = counter_for(sec, sid)
        out = sub1(out, counter, '', 'reverse push counter')
    elif sid == UNAVAILABLE:
        old_cap = new_cap[:-len(PIN_SENTENCE)]
        old_cap = sub1(old_cap, UNAVAILABLE_NEW_OPEN, UNAVAILABLE_OLD_OPEN,
                       'reverse unavailable opening')
        out = set_caption(sec, sid, new_cap, old_cap)
    else:
        raise AssertionError(sid)
    assert out.startswith('<section id="%s">' % sid), sid
    assert out.endswith('</section>'), sid
    assert out.count(PIN) == 0, (sid, 'pin remains after reverse')
    return out


def verify_new_section(sec, sid):
    assert sec.startswith('<section id="%s">' % sid), sid
    assert sec.endswith('</section>'), sid
    assert h2_label(sec, sid) == 'Planned', (sid, 'h2 label')
    assert sec.count(LABEL_PLANNED) == 1, (sid, 'Planned label count')
    assert sec.count(LABEL_BETA) == 0, (sid, 'Beta label remains')
    _, _, cap = caption_of(sec, sid)
    assert cap.count(PIN) == 1, (sid, 'pin', cap.count(PIN))
    assert cap.endswith(PIN_SENTENCE), (sid, 'pin is not the caption ending')
    assert sec.count(PIN) == 1, (sid, 'section pin count', sec.count(PIN))
    assert imbalance(sec) == (0, 0), (sid, 'section is unbalanced', imbalance(sec))
    if sid == PERMISSIONS:
        assert cap.count(PERM_CAP_NEW_SENT) == 1, sid
        assert cap.count(PERM_CAP_OLD_SENT) == 0, sid
        assert cap.count(PIN_247) == 1, sid
        assert sec.count(CAMERA_ROW_NEW) == 1, sid
        assert sec.count(NOTIFICATIONS_ROW_NEW) == 1, sid
        assert sec.count(LOCATION_ROW_NEW) == 1, sid
        assert sec.count(CAMERA_ROW_OLD) == 0, sid
        assert sec.count(NOTIFICATIONS_ROW_OLD) == 0, sid
        assert sec.count(LOCATION_ROW_OLD) == 0, sid
        assert sec.count(PERM_NOTE) == 1, sid
        assert sec.count(PERM_SELECTED_STYLE) == 0, sid
        assert sec.count('aria-pressed="true"') == 0, sid
        for _new in SELECTED_NEW:
            assert sec.count(_new) == 3, (sid, 'cleared span', _new, sec.count(_new))
        for _old in SELECTED_ALL:
            assert sec.count(_old) == 0, (sid, 'old selected span')
        assert sec.count(PERM_UNSELECTED_STYLE) == 9, sec.count(PERM_UNSELECTED_STYLE)
    elif sid in (TEXT, LOCATION):
        _extra = TEXT_EXTRA if sid == TEXT else LOCATION_EXTRA
        assert cap.count(_extra) == 1, sid
        assert cap.endswith(_extra + PIN_SENTENCE), sid
        assert cap.count(PIN_247) == 1, sid
        assert sec.count(_extra) == 1, sid
    elif sid == PUSH:
        assert cap.count(PUSH_NEW_SENT) == 1, sid
        assert cap.count(PUSH_OLD_SENT) == 0, sid
        assert cap.count(PIN_247) == 0, sid
        _counter = counter_for(sec, sid)
        assert sec.count(_counter) == 1, sid
        assert sec.count('aria-label="Notification payload"') == 1, sid
        assert sec.count(PAYLOAD_TEXT) == 1, sid
        assert sec.index(PAYLOAD_OPEN) < sec.index(_counter) < sec.index(
            'aria-label="App"'), sid
    elif sid == UNAVAILABLE:
        assert cap.startswith(UNAVAILABLE_NEW_OPEN), sid
        assert cap.count(UNAVAILABLE_OLD_OPEN) == 0, sid
        assert cap.count(PIN_247) == 0, sid
        assert sec.count(UNAVAILABLE_NEW_OPEN) == 1, sid
        assert sec.count(UNAVAILABLE_OLD_OPEN) == 0, sid
    else:
        raise AssertionError(sid)



states = {}
for _sid in P1_TARGETS:
    _sec = old[_sid]
    _cap = caption_of(_sec, _sid)[2]
    if _sec.count(PIN) == 1:
        try:
            _recon = reverse_section(_sec, _sid)
            _ok = build_new_section(_recon, _sid) == _sec
        except AssertionError:
            _ok = False
        if not _ok:
            missing('page 1', _sid, _cap, 'applied section state',
                    'the exact pass-255 section', _sec.count(PIN))
        states[_sid] = 'applied'
    elif _sec.count(PIN) == 0:
        try:
            build_new_section(_sec, _sid)
        except AssertionError as exc:
            print('page 1: missing exact string in section %s: %s' % (_sid, exc))
            print('caption: %s' % _cap)
            sys.exit(1)
        states[_sid] = 'old'
    else:
        missing('page 1', _sid, _cap, 'pass-255 pin count',
                '0 before or 1 after', _sec.count(PIN))

old_count = sum(1 for _state in states.values() if _state == 'old')
applied_count = sum(1 for _state in states.values() if _state == 'applied')
assert old_count + applied_count == len(P1_TARGETS)
if old_count not in (0, len(P1_TARGETS)):
    _sid = next(sid for sid in P1_TARGETS if states[sid] == 'old')
    missing('page 1', _sid, caption_of(old[_sid], _sid)[2],
            'all five target sections old or all five applied',
            '0 old or 5 old', old_count)
P1_APPLIED = old_count == 0
assert P1_APPLIED == (applied_count == len(P1_TARGETS))

P2_PRESENT = [sid for sid in (ERRORS_SID, RESULT_SID) if sid in ids2_before]
if len(P2_PRESENT) == 2:
    P2_APPLIED = True
    assert len(ids2_before) == EXPECTED_P2_SECTIONS_AFTER, len(ids2_before)
elif not P2_PRESENT:
    P2_APPLIED = False
    assert len(ids2_before) == EXPECTED_P2_SECTIONS_BEFORE, len(ids2_before)
else:
    print('page 2: only one of the two new sections is present: %s'
          % ', '.join(P2_PRESENT))
    print('caption: %s' % (ERRORS_CAPTION if ERRORS_SID in P2_PRESENT
                           else RESULT_CAPTION))
    sys.exit(1)
if P1_APPLIED != P2_APPLIED:
    print('page 1 and page 2 disagree on whether pass 255 is applied '
          '(page 1: %s, page 2: %s)' % (P1_APPLIED, P2_APPLIED))
    print('caption: %s' % (caption_of(old[P1_TARGETS[0]], P1_TARGETS[0])[2]))
    sys.exit(1)


def measure_section(sec, sid):
    _, _, cap = caption_of(sec, sid)
    return {
        'planned': sec.count('Planned'),
        'label_planned': sec.count(LABEL_PLANNED),
        'pin': sec.count(PIN),
        'pin247': sec.count(PIN_247),
        'camera_old': sec.count(CAMERA_ROW_OLD),
        'camera_new': sec.count(CAMERA_ROW_NEW),
        'notifications_old': sec.count(NOTIFICATIONS_ROW_OLD),
        'notifications_new': sec.count(NOTIFICATIONS_ROW_NEW),
        'location_old': sec.count(LOCATION_ROW_OLD),
        'location_new': sec.count(LOCATION_ROW_NEW),
        'selected_old': sec.count(PERM_SELECTED_STYLE),
        'aria_true': sec.count('aria-pressed="true"'),
        'permission_note': sec.count(PERM_NOTE),
        'text_extra': cap.count(TEXT_EXTRA),
        'location_extra': cap.count(LOCATION_EXTRA),
        'push_old': cap.count(PUSH_OLD_SENT),
        'push_new': cap.count(PUSH_NEW_SENT),
        'counter': sec.count(COUNTER_FMT % '78'),
        'unavailable_old': cap.count(UNAVAILABLE_OLD_OPEN),
        'unavailable_new': cap.count(UNAVAILABLE_NEW_OPEN),
    }


# ------------------------------------------------------------------------------------------------ page 1 edit
new_secs = {}
if P1_APPLIED:
    old_recon = {}
    for _sid in P1_TARGETS:
        new_secs[_sid] = old[_sid]
        old_recon[_sid] = reverse_section(new_secs[_sid], _sid)
        assert build_new_section(old_recon[_sid], _sid) == new_secs[_sid], (
            _sid, 'reverse then forward does not restore the applied section')
    old = old_recon
    page1_after = page1_before
    page1_old = page1_before
    for _sid in reversed(P1_TARGETS):
        page1_old = sub1(page1_old, new_secs[_sid], old_recon[_sid],
                         'reverse page 1 ' + _sid)
    assert page1_old != page1_before
    assert section_ids(page1_old) == ids1_before
    assert page1_old.count('<section id=') == EXPECTED_P1_SECTIONS
    assert page1_old.count('</section>') == EXPECTED_P1_SECTIONS
    assert page1_old.count(PIN) == 0, page1_old.count(PIN)
    assert page1_old.count(PIN_247) == page1_before.count(PIN_247)
    assert imbalance(page1_old) == (0, 0), ('reconstructed page 1 is unbalanced',
                                           imbalance(page1_old))
    assert page1_len - blen(page1_old) == P1_NET, (
        page1_len - blen(page1_old), P1_NET)
    _old_pieces = [('page 1 ' + sid, old_recon[sid]) for sid in P1_TARGETS]
    _new_pieces = [('page 1 ' + sid, new_secs[sid]) for sid in P1_TARGETS]
    assert outside_chunks(page1_before, _new_pieces) == outside_chunks(
        page1_old, _old_pieces), 'page 1 bytes outside the target sections changed'
    page1_after_bytes = page1_bytes
    page1_after_len = page1_len
    page1_delta = 0
    page1_before_len = blen(page1_old)
    counts1_before = {sid: measure_section(old_recon[sid], sid) for sid in P1_TARGETS}
    counts1_after = {sid: measure_section(new_secs[sid], sid) for sid in P1_TARGETS}
else:
    page1_old = page1_before
    page1_before_len = page1_len
    for _sid in P1_TARGETS:
        _sec = old[_sid]
        _cap = caption_of(_sec, _sid)[2]
        try:
            new_secs[_sid] = build_new_section(_sec, _sid)
            assert reverse_section(new_secs[_sid], _sid) == _sec, (
                _sid, 'section changed beyond the exact replacements')
        except AssertionError as exc:
            print('page 1: missing exact string in section %s: %s' % (_sid, exc))
            print('caption: %s' % _cap)
            sys.exit(1)

    page1_after = page1_before
    for _sid in P1_TARGETS:
        page1_after = sub1(page1_after, old[_sid], new_secs[_sid],
                           'page 1 section ' + _sid)
    assert page1_after != page1_before
    assert section_ids(page1_after) == ids1_before, (
        'page 1 section ids or order changed')
    assert page1_after.count('<section id=') == EXPECTED_P1_SECTIONS
    assert page1_after.count('</section>') == EXPECTED_P1_SECTIONS
    assert page1_after.count(PIN) == len(P1_TARGETS), page1_after.count(PIN)
    assert page1_after.count(PIN_247) == page1_before.count(PIN_247), (
        'pass-247 pin count changed')
    assert page1_after.count(LABEL_PLANNED) == page1_before.count(LABEL_PLANNED), (
        'Planned h2 labels changed')
    assert page1_after.count(LABEL_BETA) == page1_before.count(LABEL_BETA), (
        'Beta h2 labels changed')
    for _sid in P1_TARGETS:
        assert page1_after.count(new_secs[_sid]) == 1, (_sid, 'new section count')
        assert page1_after.count(old[_sid]) == 0, (_sid, 'old section remains')
        assert page1_after.count('href="#%s"' % _sid) == 1, (_sid, 'TOC href count')
        assert page1_after.count('id="%s"' % _sid) == 1, (_sid, 'TOC id count')
        verify_new_section(new_secs[_sid], _sid)
    _old_pieces = [('page 1 ' + sid, old[sid]) for sid in P1_TARGETS]
    _new_pieces = [('page 1 ' + sid, new_secs[sid]) for sid in P1_TARGETS]
    assert outside_chunks(page1_after, _new_pieces) == outside_chunks(
        page1_before, _old_pieces), (
        'page 1 bytes outside the target sections changed')
    assert page1_before.count('\n') == page1_after.count('\n'), (
        'page 1 newline count changed')
    assert page1_before.count('\r') == page1_after.count('\r'), (
        'page 1 carriage-return count changed')
    assert page1_before.endswith('\n') == page1_after.endswith('\n'), (
        'page 1 trailing newline changed')
    page1_after_bytes = page1_after.encode('utf-8')
    page1_after_len = len(page1_after_bytes)
    page1_delta = page1_after_len - page1_len
    actual1_deltas = {sid: blen(new_secs[sid]) - blen(old[sid])
                      for sid in P1_TARGETS}
    assert actual1_deltas == P1_SECTION_DELTAS, actual1_deltas
    assert page1_delta == P1_NET, (page1_delta, P1_NET)
    assert page1_delta < GROWTH_LIMIT, (page1_delta, GROWTH_LIMIT)
    assert abs(page1_delta) < GROWTH_LIMIT, (page1_delta, GROWTH_LIMIT)
    assert page1_after_len < PAGE1_LIMIT, (page1_after_len, PAGE1_LIMIT)
    assert page1_after_len < page1_len + GROWTH_LIMIT, (
        page1_after_len, page1_len, GROWTH_LIMIT)
    assert imbalance(page1_after) == (0, 0), (
        'page 1 is unbalanced after the edit', imbalance(page1_after))
    counts1_before = {sid: measure_section(old[sid], sid) for sid in P1_TARGETS}
    counts1_after = {sid: measure_section(new_secs[sid], sid) for sid in P1_TARGETS}


def page1_source():
    return page1_after if not P1_APPLIED else page1_before


# ------------------------------------------------------------------------------------------------ page 2 sections
def make_page2_sections(page1_text):
    app_stage = source_stage(read_section(page1_text, APPEARANCE), APPEARANCE)
    push_stage = source_stage(read_section(page1_text, PUSH), PUSH)
    errors_stage = add_alert_to_stage(compact_stage(app_stage), ERRORS_ALERT,
                                      ERRORS_SID)
    result_stage = add_alert_to_stage(compact_stage(push_stage), RESULT_ALERT,
                                      RESULT_SID)
    assert result_stage.count(counter_for(push_stage, PUSH)) == 1, RESULT_SID
    assert result_stage.count(ERRORS_ALERT) == 0, RESULT_SID
    assert errors_stage.count(RESULT_ALERT) == 0, ERRORS_SID
    assert errors_stage.count('role="alert"') == 1, ERRORS_SID
    assert result_stage.count('role="alert"') == 1, RESULT_SID
    assert errors_stage.count(COUNTER_FMT % '78') == 0, ERRORS_SID
    assert result_stage.index(counter_for(push_stage, PUSH)) < result_stage.index(
        RESULT_ALERT), RESULT_SID
    errors_section = (
        '<section id="%s"><h2>%s%s</h2><p>%s</p>%s</section>'
        % (ERRORS_SID, ERRORS_TITLE, LABEL_PLANNED, ERRORS_CAPTION, errors_stage)
    )
    result_section = (
        '<section id="%s"><h2>%s%s</h2><p>%s</p>%s</section>'
        % (RESULT_SID, RESULT_TITLE, LABEL_PLANNED, RESULT_CAPTION, result_stage)
    )
    for _sid, _title, _cap, _sec in (
            (ERRORS_SID, ERRORS_TITLE, ERRORS_CAPTION, errors_section),
            (RESULT_SID, RESULT_TITLE, RESULT_CAPTION, result_section)):
        assert _sec.startswith('<section id="%s"><h2>%s%s</h2><p>'
                               % (_sid, _title, LABEL_PLANNED))
        assert _sec.endswith('</section>')
        assert _sec.count('<section') == 1
        assert _sec.count('</section>') == 1
        assert _sec.count(' id="') == 1, (_sid, 'new section ids', _sec.count(' id="'))
        assert _sec.count(PIN) == 1
        assert _sec.count(LABEL_PLANNED) == 1
        assert _sec.count(LABEL_BETA) == 0
        assert h2_label(_sec, _sid) == 'Planned'
        _, _, _cap_now = caption_of(_sec, _sid)
        assert _cap_now == _cap, _sid
        assert imbalance(_sec) == (0, 0), (_sid, 'new section is unbalanced',
                                          imbalance(_sec))
    assert stage_alert_at_pane_end(errors_stage, ERRORS_ALERT)
    assert stage_alert_at_pane_end(result_stage, RESULT_ALERT)
    return errors_section, result_section, errors_stage, result_stage


def stage_alert_at_pane_end(stage, alert):
    return (stage.startswith('<div class="stage">') and stage.endswith('</div>')
            and stage.count(alert) == 1
            and stage[stage.index(alert) + len(alert):].startswith('</div>'))




# ------------------------------------------------------------------------------------------------ page 2 edit
errors_section, result_section, errors_stage, result_stage = make_page2_sections(
    page1_source())
assert len(errors_section) and len(result_section)
assert blen(errors_section) == P2_SECTION_DELTAS[ERRORS_SID], (
    blen(errors_section), P2_SECTION_DELTAS[ERRORS_SID])
assert blen(result_section) == P2_SECTION_DELTAS[RESULT_SID], (
    blen(result_section), P2_SECTION_DELTAS[RESULT_SID])
assert blen(ERRORS_LINK + RESULT_LINK) == P2_LINK_NET
assert errors_section.count(ERRORS_LINK) == 0
assert result_section.count(RESULT_LINK) == 0

anchors = re.findall(r'<a href="#%s">[^<]*</a>' % re.escape(ANCHOR), page2_before)
assert len(anchors) == 1, len(anchors)
ANCHOR_LINK = anchors[0]
if not P2_APPLIED:
    assert '<a href="#%s">' % ERRORS_SID not in page2_before
    assert '<a href="#%s">' % RESULT_SID not in page2_before

if P2_APPLIED:
    page2_old = page2_before
    for _piece, _label in ((errors_section, 'errors section'),
                           (result_section, 'push-result section'),
                           (ERRORS_LINK, 'errors TOC link'),
                           (RESULT_LINK, 'push-result TOC link')):
        page2_old = sub1(page2_old, _piece, '', 'reverse page 2 ' + _label)
    assert page2_old != page2_before
    assert len(section_ids(page2_old)) == EXPECTED_P2_SECTIONS_BEFORE, (
        len(section_ids(page2_old)))
    assert page2_old.count('<section id=') == EXPECTED_P2_SECTIONS_BEFORE
    assert page2_old.count('</section>') == EXPECTED_P2_SECTIONS_BEFORE
    assert len(re.findall(r'<p class="group-h">(.*?)</p>', page2_old)) == EXPECTED_P2_GROUPS
    assert page2_old.count(PIN) == 0, page2_old.count(PIN)
    assert page2_old.startswith(page2.SKELETON_HEAD)
    assert page2_old.endswith(page2.SKELETON_TAIL)
    assert not page2_old.endswith('\n')
    assert imbalance(page2_old) == (0, 0), ('reconstructed page 2 is unbalanced',
                                           imbalance(page2_old))
    assert page2_len - blen(page2_old) == P2_NET, (page2_len - blen(page2_old), P2_NET)
    _rebuilt = page2.insert_section(page2_old, errors_section, ANCHOR, ERRORS_TITLE)
    _rebuilt = page2.insert_section(_rebuilt, result_section, ERRORS_SID, RESULT_TITLE)
    assert _rebuilt == page2_before, (
        'page 2 changed beyond the two new sections and their TOC links')
    page2_after = page2_before
    page2_after_bytes = page2_bytes
    page2_after_len = page2_len
    page2_delta = 0
    page2_before_len = blen(page2_old)
    page2_before_sha = sha256(page2_old)
    page2_toc_before = page2_old.count('<a href="#')
    counts2_before = {sid: measure_section(read_section(page2_old, sid), sid)
                      for sid in section_ids(page2_old)}
    counts2_after = dict(counts2_before)
else:
    page2_after = page2.insert_section(
        page2_before, errors_section, ANCHOR, ERRORS_TITLE)
    page2_after = page2.insert_section(
        page2_after, result_section, ERRORS_SID, RESULT_TITLE)
    assert page2_after != page2_before
    assert page2_after.startswith(page2.SKELETON_HEAD)
    assert page2_after.endswith(page2.SKELETON_TAIL)
    assert not page2_after.endswith('\n')
    assert page2_after.count('<!doctype html>') == 1
    assert page2_after.count('</body></html>') == 1
    assert imbalance(page2_after) == (0, 0), (
        'page 2 is unbalanced after the edit', imbalance(page2_after))
    assert page2_after.count(PIN) == 2, page2_after.count(PIN)
    assert page2_after.count(ERRORS_LINK) == 1, page2_after.count(ERRORS_LINK)
    assert page2_after.count(RESULT_LINK) == 1, page2_after.count(RESULT_LINK)
    assert page2_after.count('<a href="#') == page2_before.count('<a href="#') + 2
    assert page2_after.count('<section id=') == EXPECTED_P2_SECTIONS_AFTER
    assert page2_after.count('</section>') == EXPECTED_P2_SECTIONS_AFTER
    assert len(section_ids(page2_after)) == EXPECTED_P2_SECTIONS_AFTER
    assert len(set(section_ids(page2_after))) == EXPECTED_P2_SECTIONS_AFTER
    after_groups = re.findall(r'<p class="group-h">(.*?)</p>', page2_after)
    assert len(after_groups) == EXPECTED_P2_GROUPS, after_groups
    assert after_groups == groups_before, after_groups
    assert page2_after.count(GROUP_H) == 1, page2_after.count(GROUP_H)
    assert page2_after.count(NEXT_GROUP_H) == 1

    after_sections = page2.read_sections(page2_after)
    expected_order = (ids2_before[:ids2_before.index(ANCHOR) + 1]
                      + [ERRORS_SID, RESULT_SID]
                      + ids2_before[ids2_before.index(ANCHOR) + 1:])
    assert list(after_sections) == expected_order, list(after_sections)
    assert set(after_sections) - set(ids2_before) == {ERRORS_SID, RESULT_SID}
    assert after_sections[ERRORS_SID] == errors_section
    assert after_sections[RESULT_SID] == result_section
    for _sid in ids2_before:
        assert after_sections[_sid].count(PIN) == 0, _sid

    assert page2_after.index(GROUP_H) < page2_after.index(errors_section)
    assert page2_after.index(errors_section) < page2_after.index(result_section)
    assert page2_after.index(result_section) < page2_after.index(NEXT_GROUP_H)
    assert page2_after.index(errors_section) + len(errors_section) == page2_after.index(
        result_section), 'the two new sections are not adjacent'
    assert page2_after.index(result_section) + len(result_section) == page2_after.index(
        NEXT_GROUP_H), 'the new sections do not end before the next group'

    nav_before = re.search(r'<nav class="toc".*?</nav>', page2_before, re.S).group(0)
    nav_after = re.search(r'<nav class="toc".*?</nav>', page2_after, re.S).group(0)
    anchor_link_at = nav_before.index(ANCHOR_LINK)
    assert anchor_link_at >= 0
    expected_nav = (nav_before[:anchor_link_at + len(ANCHOR_LINK)]
                    + ERRORS_LINK + RESULT_LINK
                    + nav_before[anchor_link_at + len(ANCHOR_LINK):])
    assert nav_after == expected_nav, 'the TOC changed beyond the two new links'
    assert nav_after.count('<a href="#') == page2_before.count('<a href="#') + 2
    assert page2_after.count('<a href="#%s">' % ERRORS_SID) == 1
    assert page2_after.count('<a href="#%s">' % RESULT_SID) == 1

    # Every icon symbol the two new stages use must exist on page 2, exactly once.
    USED_ICONS = sorted(set(re.findall(r'href="#(i-[^"]+)"',
                                       errors_stage + result_stage)))
    assert USED_ICONS, 'the new stages use no icons'
    DEFINED_ICONS = set(re.findall(r'id="(i-[^"]+)"', page2_before))
    MISSING_ICONS = [ref for ref in USED_ICONS if ref not in DEFINED_ICONS]
    if MISSING_ICONS:
        for ref in MISSING_ICONS:
            print('page 2 is missing icon symbol #%s' % ref)
        print('caption: %s' % ERRORS_CAPTION)
        sys.exit(1)
    for ref in USED_ICONS:
        if page2_before.count('id="%s"' % ref) != 1:
            print('page 2 does not define icon symbol #%s exactly once (found %d)'
                  % (ref, page2_before.count('id="%s"' % ref)))
            print('caption: %s' % ERRORS_CAPTION)
            sys.exit(1)
    print('page 2 icons used by the new stages: %d, all present' % len(USED_ICONS))
    print('page 2 icons used by the new stages: %s'
          % ', '.join('#' + ref for ref in USED_ICONS))

    # No duplicate ids: each id the new sections introduce occurs once on page 2.
    NEW_IDS = re.findall(r'\bid="([^"]+)"', errors_section + result_section)
    assert NEW_IDS == [ERRORS_SID, RESULT_SID], NEW_IDS
    for ident in NEW_IDS:
        if page2_after.count('id="%s"' % ident) != 1:
            print('page 2 duplicate id from the new sections: %s (found %d)'
                  % (ident, page2_after.count('id="%s"' % ident)))
            print('caption: %s' % (ERRORS_CAPTION if ident == ERRORS_SID
                                   else RESULT_CAPTION))
            sys.exit(1)
    assert page2_after.count('id="%s"' % ERRORS_SID) == 1
    assert page2_after.count('id="%s"' % RESULT_SID) == 1

    stripped = page2_after
    for _piece, _label in ((errors_section, 'errors section'),
                           (result_section, 'push-result section'),
                           (ERRORS_LINK, 'errors TOC link'),
                           (RESULT_LINK, 'push-result TOC link')):
        stripped = sub1(stripped, _piece, '', 'strip page 2 ' + _label)
    assert stripped == page2_before, (
        'page 2 changed beyond the two new sections and their TOC links')

    page2_after_bytes = page2_after.encode('utf-8')
    page2_after_len = len(page2_after_bytes)
    page2_delta = page2_after_len - page2_len
    expected_p2_delta = (blen(errors_section) + blen(result_section)
                         + blen(ERRORS_LINK) + blen(RESULT_LINK))
    assert page2_delta == expected_p2_delta, (page2_delta, expected_p2_delta)
    assert page2_delta == P2_NET, (page2_delta, P2_NET)
    assert 0 < page2_delta < P2_GROWTH_LIMIT, (page2_delta, P2_GROWTH_LIMIT)
    assert page2_after_len < PAGE2_LIMIT, page2_after_len
    page2_before_len = page2_len
    page2_before_sha = page2_sha
    page2_toc_before = page2_before.count('<a href="#')
    counts2_before = {sid: measure_section(read_section(page2_before, sid), sid)
                      for sid in ids2_before}
    counts2_after = dict(counts2_before)


# ------------------------------------------------------------------------------------------------ write
if P1_APPLIED:
    print('page 1 already applied: nothing written')
    print('page 2 already applied: nothing written')
elif DRY:
    print('dry run: nothing written')
else:
    write_text(WRITE1, page1_after)
    write_text(WRITE2, page2_after)
    print('page 1 updated: %s' % WRITE1)
    print('page 2 updated: %s' % WRITE2)

# The bytes on disk are the ones just computed, and nothing else moved.
if P1_APPLIED:
    with open(READ1, 'rb') as f:
        assert f.read() == page1_after_bytes, 'page 1 changed on a re-run'
    with open(READ2, 'rb') as f:
        assert f.read() == page2_after_bytes, 'page 2 changed on a re-run'
elif DRY:
    with open(READ1, 'rb') as f:
        assert f.read() == page1_bytes, 'page 1 changed on a dry run'
    with open(READ2, 'rb') as f:
        assert f.read() == page2_bytes, 'page 2 changed on a dry run'
else:
    with open(WRITE1, 'rb') as f:
        assert f.read() == page1_after_bytes, 'page 1 did not write back byte for byte'
    with open(WRITE2, 'rb') as f:
        assert f.read() == page2_after_bytes, 'page 2 did not write back byte for byte'
    assert sha256(open(WRITE1, 'rb').read()) == sha256(page1_after_bytes)
    assert sha256(open(WRITE2, 'rb').read()) == sha256(page2_after_bytes)
    assert os.path.getsize(WRITE1) == page1_after_len
    assert os.path.getsize(WRITE2) == page2_after_len


# ------------------------------------------------------------------------------------------------ reports
def report_p1(before, after, already, before_len, after_len, before_sha, after_sha):
    print('page 1 sections: %d%s'
          % (len(section_ids(page1_after)), ' (unchanged)' if already else ''))
    for sid in P1_TARGETS:
        b, a = before[sid], after[sid]
        print('page 1 %s label: Planned (unchanged); Planned words %d -> %d; '
              'pin %d -> %d; pass-247 pin %d -> %d'
              % (sid, b['planned'], a['planned'], b['pin'], a['pin'],
                 b['pin247'], a['pin247']))
        if sid == PERMISSIONS:
            print('page 1 %s rows: Camera old %d -> %d, new %d -> %d; '
                  'Notifications old %d -> %d, new %d -> %d; Location old %d -> '
                  '%d, new %d -> %d'
                  % (sid, b['camera_old'], a['camera_old'],
                     b['camera_new'], a['camera_new'],
                     b['notifications_old'], a['notifications_old'],
                     b['notifications_new'], a['notifications_new'],
                     b['location_old'], a['location_old'],
                     b['location_new'], a['location_new']))
            print('page 1 %s selected spans %d -> %d; aria-pressed true %d -> %d; '
                  'read-back note %d -> %d'
                  % (sid, b['selected_old'], a['selected_old'],
                     b['aria_true'], a['aria_true'],
                     b['permission_note'], a['permission_note']))
        elif sid == TEXT:
            print('page 1 %s caption append: %d -> %d' % (sid, b['text_extra'],
                                                          a['text_extra']))
        elif sid == LOCATION:
            print('page 1 %s caption append: %d -> %d' % (sid, b['location_extra'],
                                                          a['location_extra']))
        elif sid == PUSH:
            print('page 1 %s counter: %d -> %d; old answer sentence %d -> %d; '
                  'new route sentence %d -> %d'
                  % (sid, b['counter'], a['counter'], b['push_old'],
                     a['push_old'], b['push_new'], a['push_new']))
        else:
            print('page 1 %s caption opening: old %d -> %d; new %d -> %d'
                  % (sid, b['unavailable_old'], a['unavailable_old'],
                     b['unavailable_new'], a['unavailable_new']))
        print('page 1 %s section bytes: %d -> %d (%+d)'
              % (sid, blen(old[sid]), blen(new_secs[sid]),
                 blen(new_secs[sid]) - blen(old[sid])))
    print('page 1 target sections bytes delta: %+d' % P1_NET)
    print('page 1 TOC link bytes delta: +0')
    print('page 1 bytes before: %d' % before_len)
    print('page 1 bytes after: %d%s'
          % (after_len, ' (unchanged)' if already else ''))
    print('page 1 bytes delta: %+d' % (after_len - before_len))
    print('page 1 growth cap: abs(delta) < %d: %s (headroom %+d)'
          % (GROWTH_LIMIT, abs(after_len - before_len) < GROWTH_LIMIT,
             GROWTH_LIMIT - abs(after_len - before_len)))
    print('page 1 bytes outside the five target sections: byte-identical%s'
          % (' (unchanged)' if already else ''))
    print('page 1 sha256 before: %s' % before_sha)
    print('page 1 sha256 after: %s%s'
          % (after_sha, ' (unchanged)' if already else ''))


def report_p2(before, after, already, before_len, after_len, before_sha, after_sha):
    print('page 2 sections: %d%s'
          % (len(section_ids(page2_after)), ' (unchanged)' if already else ''))
    for sid in before:
        b, a = before[sid], after[sid]
        print('page 2 %s Planned words: %d -> %d (untouched)'
              % (sid, b['planned'], a['planned']))
    print('page 2 group %s: %d (unchanged)'
          % (GROUP, page2_after.count(GROUP_H)))
    print('page 2 new section: %s (%s, Planned)' % (ERRORS_SID, ERRORS_TITLE))
    print('page 2 new section: %s (%s, Planned)' % (RESULT_SID, RESULT_TITLE))
    print('page 2 new section bytes: %s %d, %s %d'
          % (ERRORS_SID, blen(errors_section), RESULT_SID, blen(result_section)))
    print('page 2 TOC links: %d -> %d'
          % (page2_toc_before, page2_after.count('<a href="#')))
    print('page 2 bytes before: %d' % before_len)
    print('page 2 bytes after: %d%s'
          % (after_len, ' (unchanged)' if already else ''))
    print('page 2 bytes delta: %+d' % (after_len - before_len))
    print('page 2 growth cap: abs(delta) < %d: %s (headroom %+d)'
          % (P2_GROWTH_LIMIT, abs(after_len - before_len) < P2_GROWTH_LIMIT,
             P2_GROWTH_LIMIT - abs(after_len - before_len)))
    print('page 2 duplicate ids from the new sections: 0 (%s, %s)'
          % (ERRORS_SID, RESULT_SID))
    print('page 2 sha256 before: %s' % before_sha)
    print('page 2 sha256 after: %s%s'
          % (after_sha, ' (unchanged)' if already else ''))


report_p1(counts1_before, counts1_after, P1_APPLIED,
          page1_before_len, page1_after_len,
          page1_sha if not P1_APPLIED else sha256(page1_old),
          sha256(page1_after_bytes))
report_p2(counts2_before, counts2_after, P2_APPLIED,
          page2_before_len, page2_after_len,
          page2_before_sha,
          sha256(page2_after_bytes))
print('page 1 bytes: %d -> %d (%+d)'
      % (page1_before_len, page1_after_len,
         page1_after_len - page1_before_len))
print('page 2 bytes: %d -> %d (%+d)'
      % (page2_before_len, page2_after_len,
         page2_after_len - page2_before_len))
print('page 1 sha256: %s' % sha256(page1_after_bytes))
print('page 2 sha256: %s' % sha256(page2_after_bytes))
if P1_APPLIED:
    print('second run: page 1 and page 2 byte-identical (nothing written)')
