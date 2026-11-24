"""Crew pass 177: the KC10 Settings frames judged against the built Device notifications row, and the empty Skill proposals box taken out.

App read at origin/main c9e630aa3 (git show only; HEAD of repo/orbyn-engineering never moved; tests read, not run):
  web/src/features/crew/notify/DeviceNotifications.tsx and DeviceNotifications.test.tsx (merged web PR 1456), mounted in
  web/src/features/crew/autopilot/approvals/CrewSettings.tsx between AutopilotSettings and DigestTime; CSS .dn-* and .ap-switch in autopilot.css.
  web/src/features/crew/lessons/proposals/ProposalsSection.tsx and section.test.tsx (web PR 1459, commit dffd228ee: no Skill proposals box when none are open).
  web/src/features/crew/lessons/proposals/model.ts (web PR 1460, commit 0c3e5603b: the Default-profile sentence).

Judgement (Beta only where the web draws it and a named test covers it; the rest Planned with a pill):
  Beta (5, TOC " (Planned)" dropped, Planned pill dropped from the Device notifications row): kc10-notify-settings, -settings-off, -settings-denied,
       -settings-system-off, -settings-not-asked.
  Planned (1): kc10-notify-settings-denied-narrow (640 px layout is CSS only, no test names a width).
  Planned element inside every one of the six: the Digest notification row (the app draws no such row; only the mock screen settings-crew does).
  kc10-notify-what-notifies: re-judged, stays Planned in part, caption only.
  KC9: kc9-skill-proposal-none, -approved and -dismissed drawn without the empty Skill proposals section (pictures changed); lessons-list caption corrected;
  the 21 pass-176 captions updated for web PR 1460 (caption only).
Executed by crew.py (exec in its namespace, LAST, after pass 176). Idempotent: a second exec finds the mark "Pass 177 note." and changes nothing.
Alone: python3 kit/fix_crew_pass_177.py
"""
import os as _os
import re as _re
from html.parser import HTMLParser as _HP177

if 'SECTIONS' not in globals():
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_SHA177 = 'c9e630aa3'
_MARK177 = 'Pass 177 note.'
_SET177 = ['kc10-notify-settings', 'kc10-notify-settings-off', 'kc10-notify-settings-denied', 'kc10-notify-settings-system-off',
           'kc10-notify-settings-denied-narrow', 'kc10-notify-settings-not-asked']
_BETA177 = [i for i in _SET177 if i != 'kc10-notify-settings-denied-narrow']
_WHAT177 = 'kc10-notify-what-notifies'
_EMPTYBOX177 = ['kc9-skill-proposal-none', 'kc9-skill-proposal-approved', 'kc9-skill-proposal-dismissed']
_LL177 = 'lessons-list'
_KC9_176 = ['kc9-skill-proposal-card', 'kc9-skill-proposal-card-narrow', 'kc9-skill-proposal-review', 'kc9-skill-proposal-review-narrow',
            'kc9-skill-proposal-review-refused', 'kc9-skill-proposal-confirm', 'kc9-skill-proposal-confirm-refused', 'kc9-skill-proposal-approving',
            'kc9-skill-proposal-approved', 'kc9-skill-proposal-approve-failed', 'kc9-skill-proposal-approve-moved-on', 'kc9-skill-proposal-dismiss-confirm',
            'kc9-skill-proposal-dismissed', 'kc9-skill-proposal-stale', 'kc9-skill-proposal-review-stale', 'kc9-skill-proposal-none',
            'kc9-skill-proposal-skills-item', 'kc9-skill-proposal-skill-added', 'kc9-skills-added-group', 'kc9-skills-added-group-narrow',
            'kc9-skills-added-group-empty']
_GROUP177 = ['kc9-skills-added-group', 'kc9-skills-added-group-narrow']
_ALL177 = sorted(set(_SET177 + [_WHAT177, _LL177] + _KC9_176))

_PRE177 = list(SECTIONS)
_IDS177 = [s[1] for s in _PRE177]
_OLD177 = {s[1]: s for s in _PRE177}


class _Bal177(_HP177):
    VOID = {'br', 'hr', 'img', 'input', 'meta', 'link', 'path', 'circle', 'rect', 'line', 'use', 'polyline', 'polygon', 'ellipse'}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.bad = 0

    def handle_starttag(self, tag, attrs):
        if tag not in self.VOID:
            self.stack.append(tag)

    def handle_startendtag(self, tag, attrs):
        pass

    def handle_endtag(self, tag):
        if tag in self.VOID:
            return
        if self.stack and self.stack[-1] == tag:
            self.stack.pop()
        else:
            self.bad += 1


def _sub177(s, old, new, count=1):
    n = s.count(old)
    assert n == count, ('pass177: replace count', n, count, old[:100])
    return s.replace(old, new)


def _check_caption177(i, c):
    assert '<' not in c and '>' not in c, ('pass177: raw angle bracket in the caption', i)
    assert '—' not in c, ('pass177: em dash in the caption', i)
    assert c.count(_MARK177) == 1, ('pass177: the mark', i)


# ------------------------------------------------------------------ the app's words, copied from DeviceNotifications.tsx at c9e630aa3 (asserted against the pictures)
_SENTENCE177 = ('A notification on this computer the first time something needs you: a question, a command to approve, a merge or a review that waits, '
                'a watch that turned failing, a start that was refused, a task that stopped. One per item, never repeated; items that arrive together are one. '
                'Items still appear in Needs you whatever this says. It uses Thread notifications in Settings › General.')
_ST177 = {
    'on': 'Allowed by your computer. Thread notifications in Settings › General is on.',
    'off': 'Off. Nothing is raised on this computer. Items still show in Needs you, on the board and as toasts in the app. The digest notification has its own switch below.',
    'denied': 'Your computer is blocking notifications from Orbyn. Allow them in System Settings › Notifications (on Windows: Settings › System › Notifications), then come back. Until then Crew items show in Needs you and as toasts in the app.',
    'threads': 'Thread notifications in Settings › General is Off, so no system notification is raised. Choose Notifications or Both there.',
    'asked': 'Not asked yet. Choose Notifications or Both in Settings › General to allow it.',
}
_FRAME177 = {  # id: (switch on?, status key)
    'kc10-notify-settings': (True, 'on'),
    'kc10-notify-settings-off': (False, 'off'),
    'kc10-notify-settings-denied': (True, 'denied'),
    'kc10-notify-settings-system-off': (True, 'threads'),
    'kc10-notify-settings-denied-narrow': (True, 'denied'),
    'kc10-notify-settings-not-asked': (True, 'asked'),
}

_CSS177 = """
/* Pass 177: the Device notifications row as DeviceNotifications.tsx draws it (autopilot.css .dn-*, .ap-switch): a pill switch with a dot and the word On or Off, no icon in the status line */
.dnsw{display:inline-flex;align-items:center;gap:6px;height:22px;padding:0 9px;border-radius:999px;background:var(--raise);color:var(--t2);font-size:11.5px;font-weight:500;white-space:nowrap}
.dnsw::before{content:"";width:6px;height:6px;border-radius:50%;background:currentColor}
.dnsw.on{background:var(--green-bg);color:var(--green)}
.dnst,.dnnote{grid-column:1/-1;margin:0;font-size:12px;min-width:0}
.dnst{display:flex;align-items:center;gap:8px;flex-wrap:wrap;padding:8px 10px;border:1px solid var(--line2);border-radius:10px;background:var(--raise);color:var(--t2);line-height:1.45}
.dnst>span{min-width:0;flex:1 1 auto;overflow-wrap:anywhere}
.dnst .ghost{margin-left:auto;flex:none;white-space:nowrap;height:26px;font-size:12px;padding:0 10px;background:var(--main);box-shadow:inset 0 0 0 1px var(--line2)}
.dnnote{color:var(--t3);line-height:1.4}
"""

_PILL177 = '<span class="cwpv" title="%s" style="margin-left:8px;flex:none;white-space:nowrap">Planned</span>'
_DIGEST_TITLE177 = 'Planned: Settings › Crew draws no Digest notification row'
_NARROW_TITLE177 = 'Planned: the 640 px layout comes from the app’s CSS and no test names a width'

_ROW177 = _re.compile(r'<div class="setrow" style="grid-template-columns:minmax\(0,1fr\)"><div><b>Device notifications.*?</div></div>(?=<div class="setrow"[^>]*><div><b>Daily digest)', _re.S)


def _redraw177(i, st):
    on, key = _FRAME177[i]
    narrow = i.endswith('narrow')
    m = _ROW177.findall(st)
    assert len(m) == 1, ('pass177: device row not found once', i, len(m))
    old = m[0]
    assert _SENTENCE177 in old and _ST177[key] in old, ('pass177: the picture words differ from the app', i)
    assert old.count('<small>') == 1
    pill = (_PILL177 % _NARROW_TITLE177) if narrow else ''
    sw = ('<span class="dnsw%s" role="switch" aria-checked="%s" aria-label="Device notifications"%s>%s</span>'
          % (' on' if on else '', 'true' if on else 'false', ' style="justify-self:start"' if narrow else '', 'On' if on else 'Off'))
    if key == 'asked':
        status = '<p class="dnnote" role="status"><span>%s</span></p>' % _ST177[key]
    elif key == 'threads':
        status = '<p class="dnst" role="status"><span>%s</span><span class="ghost">Open General</span></p>' % _ST177[key]
    else:
        status = '<p class="dnst" role="status"><span>%s</span></p>' % _ST177[key]
    new = ('<div class="setrow"%s><div><b>Device notifications%s</b><small>%s</small></div>%s%s</div>'
           % (' style="grid-template-columns:minmax(0,1fr)"' if narrow else '', pill, _SENTENCE177, sw, status))
    st2 = st.replace(old, new)
    assert st2.count(new) == 1
    # the Digest notification row is not in the app's Settings > Crew
    st2 = _sub177(st2, '<div><b>Digest notification</b>', '<div><b>Digest notification' + (_PILL177 % _DIGEST_TITLE177) + '</b>')
    assert ('class="cwpv" title="Planned' in st2) == True
    if not narrow:
        assert st2.count('>Planned</span>') == 1, ('pass177: one Planned pill (the digest row)', i)
    else:
        assert st2.count('>Planned</span>') == 2
    bal = _Bal177()
    bal.feed(st2)
    assert bal.bad == 0 and not bal.stack, ('pass177: unbalanced stage', i)
    return st2


# ------------------------------------------------------------------ captions of the six Settings frames
_LEAD_A = ('Planned, not built: this Settings › Crew row and its status line. No screen draws the “Device notifications” row: crewNotifications is a saved preference '
           '(on by default, web/src/product/state/ui/defaults.ts) that no Settings screen sets, and nothing draws a status line about the permission or Thread notifications; '
           'GeneralSection.tsx only asks for the permission. Nothing in it is Beta. ')
_B_OLD = ('Pass 175: the row’s sentence lists “a command to approve”, which no needs-you kind produces (kc10-notify-approval), and where it says Crew items show '
          '“as toasts in the app” the web raises no Crew toast; the words in the picture are kept as designed, for the owner of the row to settle.')
_B_NEW = ('Pass 177: the app draws the row’s sentence word for word, so the picture keeps it, though it lists “a command to approve”, which no needs-you kind produces '
          '(kc10-notify-approval), and where the off and blocked lines say Crew items show “as toasts in the app” the web raises no Crew toast; both are for the owner of the row to settle, and the app’s words win here.')
_C_OLD = ('(Thread notifications: Off, Notifications, Sound, Both, and In-app notifications; the permission is requested when the person picks Notifications or Both; nothing draws a blocked state), '
          'and web/src/features/crew/settings/crew.tsx (the Daily digest and Digest notification rows, both static).')
_C_NEW = ('(Thread notifications: Off, Notifications, Sound, Both, and In-app notifications; the permission is requested when the person picks Notifications or Both; General itself draws no blocked state, the Crew row below it does), '
          'and web/src/features/crew/settings/crew.tsx (the Daily digest and Digest notification rows of the design’s mock screen settings-crew, both static; the app’s Settings › Crew page draws the Daily digest as a time field, DigestTime.tsx, and no Digest notification row).')
_TESTS177 = 'web/src/features/crew/notify/DeviceNotifications.test.tsx'
_ROWWORDS177 = ('The picture is redrawn to what DeviceNotifications.tsx draws (autopilot.css .dn-row, .dn-status, .dn-note, .ap-switch): the label and the sentence on the left and the switch on the right of one row (one column at 640 px and below), '
                'the switch a pill with a dot and the word On (green) or Off, and the status line one boxed line with no icon (the not-asked line is the same text with no box). '
                'The row sits in Settings › Crew between Autopilot and the Daily digest row (CrewSettings.tsx; test “sits on Settings › Crew above the Daily digest row”). The sentence in the picture is the app’s, word for word. '
                'Kept with a Planned pill: the Digest notification row under it, because the app’s Settings › Crew draws no such row (the Daily digest row is there, as a time field).')


def _lead177(i, c):
    if i == 'kc10-notify-settings-not-asked':
        a = c.index('Planned, not built: the Settings › Crew row and this status line.')
        key = 'so this frame stays Planned and nothing in it is Beta. '
        b = c.index(key) + len(key)
        assert c.count(key) == 1
        old = c[a:b]
    else:
        old = _LEAD_A
        assert c.count(old) == 1, ('pass177: lead', i)
    lead = {
        'kc10-notify-settings': ('Beta: built in the web and tested (read at origin/main ' + _SHA177 + '). ' + _ROWWORDS177 + ' Tests (' + _TESTS177 + '): “starts on”, “draws the design\'s label, sentence and switch”, '
                                 '“says notifications are allowed when the computer grants them and General is on”. '),
        'kc10-notify-settings-off': ('Beta: built in the web and tested (read at origin/main ' + _SHA177 + '). ' + _ROWWORDS177 + ' Tests (' + _TESTS177 + '): “says nothing is raised and what still shows when the switch is off”, '
                                     '“turns the preference off with the switch, and back on”. '),
        'kc10-notify-settings-denied': ('Beta: built in the web and tested (read at origin/main ' + _SHA177 + '). ' + _ROWWORDS177 + ' Tests (' + _TESTS177 + '): “says how to allow notifications when the computer blocks them, and keeps the switch on” '
                                        '(the switch stays on, no Open General button), “reads the permission again when the window gains focus” (the line changes when the person comes back from System Settings). '),
        'kc10-notify-settings-system-off': ('Beta: built in the web and tested (read at origin/main ' + _SHA177 + '). ' + _ROWWORDS177 + ' Tests (' + _TESTS177 + '): “points at General when Thread notifications is off, and leaves its own switch on”, '
                                            '“opens General from that status line” (Open General goes to Settings › General). The line comes before the permission: while Thread notifications is Off the permission is not looked at. '),
        'kc10-notify-settings-denied-narrow': ('Planned: the 640 px layout. The same blocked state is Beta in kc10-notify-settings-denied (' + _TESTS177 + ' “says how to allow notifications when the computer blocks them, and keeps the switch on”), '
                                               'but the single column at 640 px and below comes from the app’s CSS (autopilot.css, @media (max-width: 640px): .dn-row one column, the switch left and on one line, the status line’s button not pushed right) and no test names a width, '
                                               'so the Planned pill stays on the row. ' + _ROWWORDS177 + ' '),
        'kc10-notify-settings-not-asked': ('Beta: built in the web and tested (read at origin/main ' + _SHA177 + '). ' + _ROWWORDS177 + ' Test (' + _TESTS177 + '): “says where to allow notifications while the permission is not asked yet, with no button and no prompt” '
                                           '(the muted line, no Open General button, and Notification.requestPermission is never called), the one test that sets the permission to “default”. '),
    }[i]
    return c.replace(old, lead)


def _caption177(i, c):
    c2 = _lead177(i, c)
    c2 = _sub177(c2, _B_OLD, _B_NEW)
    if i != 'kc10-notify-settings-not-asked':
        c2 = _sub177(c2, _C_OLD, _C_NEW)
    if i == 'kc10-notify-settings':
        c2 = _sub177(c2, 'Below it the existing Daily digest row (the time, 17:00, in the person’s local time) and the Digest notification row, unchanged and in the app today as static rows; ',
                     'Below it the Daily digest row (the time, 17:00, in the person’s local time; a time field in the app) and the Digest notification row (Planned: not in the app); ')
    if i == 'kc10-notify-settings-not-asked':
        c2 = _sub177(c2, 'Below it the existing Daily digest row (the time, 17:00, in the person’s local time) and the Digest notification row, unchanged and in the app today as static rows; ',
                     'Below it the Daily digest row (the time, 17:00, in the person’s local time; a time field in the app) and the Digest notification row (Planned: not in the app); ')
        c2 = _sub177(c2, 'no test sets the permission to “default”)', 'no test of the hook sets the permission to “default”; ' + _TESTS177 + ' does, for the row)')
    if i == 'kc10-notify-settings-off':
        c2 = _sub177(c2, 'the items show in Needs you, on the board, in the sidebar number and as in-app toasts.',
                     'the app says “' + _ST177['off'] + '” (no sidebar number; “as toasts in the app” is a promise the web does not keep for Crew, and “has its own switch below” points at a Digest notification row the app does not draw).')
    note = (' ' + _MARK177 + ' App read at origin/main ' + _SHA177 + ' (git show only): ' + _TESTS177 + ', web/src/features/crew/notify/DeviceNotifications.tsx, '
            'web/src/features/crew/autopilot/approvals/CrewSettings.tsx and autopilot.css. ')
    if i == 'kc10-notify-settings-denied-narrow':
        note += 'Title keeps (Planned); nothing else in the app is missing for the narrow frame beyond the Digest notification row.'
    else:
        note += 'Title no longer says (Planned); the Planned pill on the label is gone, the pill on the Digest notification row stays.'
    c2 += note
    for stale in ('No screen draws the “Device notifications” row', 'Nothing in it is Beta', 'kept as designed, for the owner of the row to settle', 'unchanged and in the app today as static rows'):
        assert stale not in c2, ('pass177: stale words left', i, stale)
    _check_caption177(i, c2)
    return c2


# ------------------------------------------------------------------ the rule frame
_WHAT_NOTE = (' ' + _MARK177 + ' Re-judged at origin/main ' + _SHA177 + ': still Planned in part, caption only, the picture is unchanged. The hook (useCrewNotifications.ts, text.ts, notify.test.tsx) has not changed since pass 175; '
              'what is new is the Settings › Crew row (DeviceNotifications.tsx, merged web PR 1456) that says, line by line, the gates the rule lines name: switch Off, Thread notifications Off in General, permission blocked, permission not asked yet, allowed '
              '(web/src/features/crew/notify/DeviceNotifications.test.tsx; Beta in kc10-notify-settings and its siblings). Still not built, so the Planned pill stays on those lines: the check for which thread is open (the web looks at the window’s focus only), '
              'an in-app toast (the row’s off and blocked lines say Crew items show “as toasts in the app”; the web raises none for Crew), and “already waiting is not news” (an item that waited before Orbyn started and was never told is told on the first read). '
              'No test follows the watch and review timelines. The rule line “The system card only goes when Orbyn is in the background, Thread notifications is on and the permission is granted” is what the hook’s gate tests assert and what the row’s lines say.')

# ------------------------------------------------------------------ KC9: the empty Skill proposals box
_BOX177 = _re.compile(r'<h5 class="t10h5">Skill proposals<span class="t10r" style="text-decoration:none">0</span></h5><div class="fbx" role="status"><h6>No proposals</h6><p style="[^"]*">Crew proposes a skill when 3 or more active lessons of one repository share a source, a check kind and a path class\. You read it and approve it; nothing is added to skills-local on its own\.</p></div>')
_SP = 'web/src/features/crew/lessons/proposals/section.test.tsx'
_NOBOX_TEST = '“draws no proposals box and no heading when there are none”'
_NOBOX_NOTE = (' ' + _MARK177 + ' Redrawn to the app after web PR 1459 (commit dffd228ee, read at origin/main ' + _SHA177 + '): ProposalsSection.tsx draws the Skill proposals heading and its count only while a proposal is open, '
               'so the empty section (the heading with 0, the “No proposals” box and its sentence) is out of the picture; nothing else changes. Test: ' + _SP + ' ' + _NOBOX_TEST + '.')

_D_START = 'Read with git show at app origin/main 4d092f94f (after #1459): '
_D_END = 'until its words change.'
_D_NEW = ('Pass 177 re-read at app origin/main ' + _SHA177 + ': web PR 1460 (commit 0c3e5603b) changed web/src/features/crew/lessons/proposals/model.ts (AVAILABLE, PROPOSED_GROUP_NOTE, REVIEW_FOOT) and ProposalsSection.tsx (the approve confirm) to this sentence, '
          'asserted in ' + _SP + ' (a regular expression over the confirm and the added line), so the picture and the app now say the same there. ')
_D_NEW_GROUP = ('Only the Skills-page group note is still older in the app: ADDED_GROUP_NOTE in model.ts, and SkillsPage.crew.test.tsx, read “Available to engines through Orbyn\'s skills tools. Applies to all your projects. Saved in skills-local on this device, not in your repository.”, so this picture is ahead of the app until that note changes.')
_D_NEW_REST = 'The group note on the Skills page (kc9-skills-added-group) is the one place the app still reads the older sentence.'
_TAIL_OLD = 'the app’s own words still read the older sentence there.'


def _kc9caption177(i, c):
    c2 = c
    a = c2.index(_D_START) if _D_START in c2 else -1
    if a >= 0:
        b = c2.index(_D_END, a) + len(_D_END)
        assert c2.count(_D_START) == 1 and c2.count(_D_END) == 1, ('pass177: pass-176 span', i)
        c2 = c2[:a] + _D_NEW + (_D_NEW_GROUP if i in _GROUP177 else _D_NEW_REST) + c2[b:]
    if i == 'kc9-skill-proposal-confirm':
        c2 = _sub177(c2, '(the agreed words; the app still has the older sentence, see below)', '(the agreed words; the app says the same since web PR 1460, see below)')
    if i == 'kc9-skill-proposal-skills-item':
        c2 = _sub177(c2, '(the picture is ahead of the app here; see below)', '(the app says the same since web PR 1460; see below)')
    if i in _GROUP177:
        c2 = _sub177(c2, _TAIL_OLD, 'the app’s own words still read the older sentence in the group note (Pass 177).')
    else:
        c2 = _sub177(c2, _TAIL_OLD, 'the app’s own words now read the same sentence where it is drawn (Pass 177).')
    return c2


def _emptybox177(i, c):
    c2 = c
    if i == 'kc9-skill-proposal-none':
        c2 = _sub177(c2, 'the Skill proposals section stays, with a “No proposals” box and one line saying when Crew proposes (3 or more active lessons of one repository that share a source, a check kind and a path class), that you read and approve it, and that nothing is added to skills-local on its own. The section is always there once the service answers, so a person can learn that proposals exist before the first one; it carries no button. ',
                     'the page draws no Skill proposals section at all: no heading, no count, no “No proposals” box and no sentence about when Crew proposes. ')
        c2 = _sub177(c2, 'Test (web/src/features/crew/lessons/proposals/section.test.tsx “says there are no proposals yet, in the design\'s words”) asserts the box, the sentence and that no card and no write exists.',
                     'Test (' + _SP + ' ' + _NOBOX_TEST + ') asserts that “No proposals”, “Skill proposals” and the sentence about when Crew proposes are not on the page, that no card is drawn and that no write is sent.')
        c2 = _sub177(c2, 'The sentence about the rule is the app’s copy; the service applies it (', 'The rule (3 or more active lessons of one repository that share a source, a check kind and a path class) is applied by the service and is not written on the page any more (')
    elif i == 'kc9-skill-proposal-approved':
        c2 = _sub177(c2, 'the Skill proposals section is empty again (“No proposals”).', 'the Skill proposals section is gone again (nothing is drawn while no proposal is open).')
        c2 = _sub177(c2, 'the section reading “No proposals” after the read is made again', 'the “Skill proposals” heading gone after the read is made again')
    elif i == 'kc9-skill-proposal-dismissed':
        c2 = _sub177(c2, 'the card is gone, the section reads “No proposals”, and', 'the card is gone and so is the section (no heading, no box), and')
        c2 = _sub177(c2, 'the section reading “No proposals” after the read is made again', 'the “Skill proposals” heading gone after the read is made again')
    assert 'No proposals' not in c2.replace('no “No proposals” box', '').replace('“No proposals”, “Skill proposals”', '').replace('the “No proposals” box and its sentence', ''), ('pass177: No proposals left in the caption', i)
    return c2


_LL_OLD = ('so on a real service the page draws the section, as “No proposals” while none is open (kc9-skill-proposal-none) and as cards when one is (kc9-skill-proposal-card); '
           'this picture does not draw it and is not changed in this pass.')
_LL_NEW = ('so on a real service the page draws the section as cards while a proposal is open (kc9-skill-proposal-card) and draws nothing while none is open (kc9-skill-proposal-none); '
           'this picture draws no box and matches the app.')
_LL_NOTE = (' ' + _MARK177 + ' Caption only; the picture is unchanged. Re-read at origin/main ' + _SHA177 + ': web PR 1459 (commit dffd228ee) removed the “Skill proposals 0 / No proposals” box the page drew when none was open, '
            'so the lessons list with no heading and no box above its groups is what the app draws (' + _SP + ' ' + _NOBOX_TEST + ').')

# ------------------------------------------------------------------ run
if '.dnsw{' not in CSS:
    CSS += _CSS177
if _MARK177 in _OLD177['kc10-notify-settings'][3]:
    for _i in _ALL177:
        assert _MARK177 in _OLD177[_i][3], ('pass177: partly applied', _i)
    print('crew pass 177: already applied, nothing to do')
else:
    _changed177 = []
    for _k, (_g, _id, _t, _c, _st) in enumerate(list(SECTIONS)):
        _t2, _c2, _st2 = _t, _c, _st
        if _id in _SET177:
            _st2 = _redraw177(_id, _st)
            _c2 = _caption177(_id, _c)
            if _id in _BETA177:
                _t2 = _sub177(_t, ' (Planned)', '')
            else:
                assert _t.endswith('(Planned)')
        elif _id == _WHAT177:
            _c2 = _c + _WHAT_NOTE
            _check_caption177(_id, _c2)
        elif _id == _LL177:
            _c2 = _sub177(_c, _LL_OLD, _LL_NEW) + _LL_NOTE
            _check_caption177(_id, _c2)
        elif _id in _KC9_176:
            _c2 = _kc9caption177(_id, _c)
            if _id in _EMPTYBOX177:
                assert len(_BOX177.findall(_st)) == 1, ('pass177: empty box not found once', _id)
                _st2 = _BOX177.sub('', _st)
                assert 'No proposals' not in _st2 and _st2 != _st
                bal = _Bal177()
                bal.feed(_st2)
                assert bal.bad == 0 and not bal.stack, ('pass177: unbalanced stage', _id)
                _c2 = _emptybox177(_id, _c2) + _NOBOX_NOTE
            else:
                _c2 += ' ' + _MARK177 + ' Caption only; the picture is unchanged.'
            _check_caption177(_id, _c2)
        else:
            continue
        if _st2 != _st:
            _changed177.append(_id)
        SECTIONS[_k] = (_g, _id, _t2, _c2, _st2)

    # ---------------------------------------------------------------- invariants
    assert len(SECTIONS) == len(_PRE177) and [s[1] for s in SECTIONS] == _IDS177, 'pass177: ids or order changed'
    for _new in SECTIONS:
        _old = _OLD177[_new[1]]
        assert _new[0] == _old[0], ('pass177: group changed', _new[1])
        if _new[1] not in _ALL177:
            assert _new == _old, ('pass177: another section changed', _new[1])
        else:
            if _new[1] not in _SET177 and _new[1] not in _EMPTYBOX177:
                assert _new[4] == _old[4], ('pass177: a caption-only stage changed', _new[1])
            if _new[1] not in _BETA177:
                assert _new[2] == _old[2], ('pass177: title changed', _new[1])
    assert sorted(_changed177) == sorted(_SET177 + _EMPTYBOX177), ('pass177: changed pictures', sorted(_changed177))
    for _i in _BETA177:
        _n = [s for s in SECTIONS if s[1] == _i][0]
        assert '(Planned)' not in _n[2], ('pass177: title still Planned', _i)
    print('crew pass 177: %d Settings frames redrawn to the app (%d Beta, 1 Planned), %d empty-box frames redrawn, %d captions touched; %d screens, ids stable, nothing removed'
          % (len(_SET177), len(_BETA177), len(_EMPTYBOX177), len(_ALL177), len(SECTIONS)))
