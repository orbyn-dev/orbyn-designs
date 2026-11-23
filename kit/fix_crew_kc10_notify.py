"""Crew, KC10 "Device notifications" (docs/crew.md "Kiro Crew features" row KC10, docs/parity.md row M30; plan: harness-crew/crew-kiro-gaps.md).
Ideas only from Kiro Crew's docs (Apache-2.0); nothing copied. All frames are Planned: no Crew item raises a toast or a system notification today.
App read only through `git show origin/main:<path>` on repo/orbyn-engineering; every file named in a caption is a path in that tree.

Executed by crew.py (exec in its namespace, after the other Crew scripts), so it APPENDS 18 sections to SECTIONS in the new group below. Idempotent: crew.py rebuilds the page from its sources on every run;
frames already in SECTIONS are not added twice; every replacement asserts the text it replaces and how often it occurs; no existing section is changed (asserted). Alone: python3 kit/fix_crew_kc10_notify.py
The system card reuses the classes of the existing attention-notification frame (.pe-os, .pe-oh, .pe-appic, .pe-ot), made static and drawn on a neutral desktop; the settings frames are cut from settings-crew
(rows, switch and nav are its own) and settings-crew-worker-provider-error-narrow (the 640 px shell), so classes and words are theirs.
"""
import os as _os
import re as _re

if 'SECTIONS' not in globals():
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_K_GROUP = '34. Device notifications'
_K_BEFORE = list(SECTIONS)
_K_N = 18


def _k_html(i):
    for _s in SECTIONS:
        if _s[1] == i:
            return _s[4]
    raise AssertionError(('kc10: no section', i))


def _k_sub(s, old, new, count=1):
    assert s.count(old) == count, ('kc10 replace', s.count(old), count, old[:100])
    return s.replace(old, new)


_SRC = ('Source: Kiro Crew docs, reviewed for ideas, nothing copied; plan row KC10 (docs/crew.md “Kiro Crew features”) and parity row M30 (docs/parity.md). '
        'App read: web/src/features/panels/terminal/attention/useAttention.ts (the pattern this reuses: a system notification is raised only when Thread notifications is on, the app is in the background and the permission is already granted, it asks for no permission, '
        'it is made with new Notification(title, { body }) and its click does window.focus and opens the place; a toast goes only when the thread is not the open one; a value read from the open-items route is not news), '
        'web/src/features/panels/terminal/attention/text.ts and text.test.ts (a secret prompt’s notification carries the engine and nothing else, and a test proves it), web/src/features/panels/terminal/attention/useAttention.test.tsx (one notification for a new waiting item, none for an update), '
        'web/src/app/shell/notifications.tsx and web/src/app/taskNotifications.ts (the thread and task-run notices, same gates), web/src/features/settings/sections/GeneralSection.tsx (Thread notifications: Off, Notifications, Sound, Both, and In-app notifications; the permission is requested when the person picks Notifications or Both; nothing draws a blocked state), '
        'web/src/features/crew/settings/crew.tsx (the Daily digest and Digest notification rows, both static) and crates/orbyn-core/src/crew/autopilot/merge/digest.rs (the digest schedule). The desktop shell (desktop/) has no notification code: the card comes from the web Notification API in the window.')
_PLANNED = ('Planned, not built: Crew device notifications. Today no Crew item raises a toast or a system notification; the app raises them for a thread that finishes, fails or needs you, for a finished task run, and for a terminal agent that waits. '
            'The feature is meant to raise one system notification the first time an item needs the person, read from the one needs-you field (KC3, needs-one-source-board), and to reuse those gates and that click. ')
_SAFE = ('The text is meant to be built from the item’s title and reason only, each line cut at 120 characters, secret-scanned on the way out, and never the answer key, a check’s output or a command’s output; no test exists yet, so this is design intent. ')
_NOTE = ' Sample data: tasks, engines, times and counts are examples. The card is drawn here in our neutral style to show the words; macOS and Windows draw their own, with the app’s name and icon, and the click is all the card offers (no buttons of its own).'
_PL = '<span class="cwpv" title="Planned: not built in the beta" style="margin-left:0;flex:none;white-space:nowrap">Planned</span>'
_TOAST_ICON = '<svg class="ic xs" aria-hidden="true"><use href="#i-term"/></svg>'


def _cut(s, n=120):
    if len(s) <= n:
        return s
    t = s[:n - 1]
    return (t.rsplit(' ', 1)[0] if ' ' in t else t).rstrip(' ,.;:') + '…'


def _toast(title, body1, body2=None, when='now'):
    assert len(body1) <= 120 and (body2 is None or len(body2) <= 120), 'kc10: a notification line over 120 characters'
    b2 = '<div style="color:var(--t3);overflow-wrap:anywhere">' + body2 + '</div>' if body2 else ''
    return ('<div class="pe-os" role="alert" style="position:relative;top:auto;right:auto;margin:12px 14px 0 auto;width:340px;max-width:calc(100% - 28px);box-shadow:0 12px 32px rgba(0,0,0,.2),0 0 0 1px var(--line2)">'
            '<div class="pe-oh"><span class="pe-appic">' + _TOAST_ICON + '</span><b>Orbyn Engineering</b><span style="margin-left:auto">' + when + '</span></div>'
            '<div class="pe-ot" style="overflow-wrap:anywhere">' + title + '</div><div style="overflow-wrap:anywhere">' + body1 + '</div>' + b2 + '</div>')


def _desk(toast, clock, opens, extra='', h=205):
    """A neutral desktop: a thin bar with the clock, the card at the top right, and under it, outside the desktop, the one line that says what a click opens."""
    desk = ('<div style="position:relative;height:' + str(h) + 'px;border-radius:12px;background:var(--raise);box-shadow:inset 0 0 0 1px var(--line);display:flex;flex-direction:column;overflow:hidden">'
            '<div style="height:22px;flex:none;border-bottom:1px solid var(--line);display:flex;align-items:center;justify-content:flex-end;padding:0 12px;font-size:11px;color:var(--t3)">' + clock + '</div>'
            + toast + '</div>')
    line = ('<div style="display:flex;align-items:flex-start;gap:8px;padding:10px 2px 0;font-size:12.5px;line-height:1.45;color:var(--t2)">'
            '<svg class="ic sm" style="flex:none;margin-top:1px;color:var(--t3)" aria-hidden="true"><use href="#i-right"/></svg>'
            '<span style="min-width:0;flex:1 1 auto;overflow-wrap:anywhere"><b style="font-weight:500;color:var(--t1)">A click opens</b> ' + opens + '</span>' + _PL + '</div>')
    return '<div class="stage"><div class="app" style="display:block;height:auto;padding:12px;width:720px;max-width:100%;box-sizing:border-box">' + desk + line + extra + '</div></div>'


_FRAMES = []


def _fr(id_, title, desc, html):
    assert html.count('<div') == html.count('</div>'), ('kc10 div balance', id_)
    assert html.count('<span') == html.count('</span>'), ('kc10 span balance', id_)
    assert id_.startswith('kc10-notify-'), id_
    _FRAMES.append((_K_GROUP, id_, title, _PLANNED + desc + _NOTE + ' ' + _SRC, html))


# the frames' stage is built by _desk and the others; the saved sections carry the stage only (as the other Crew sections do)
_SIGN = {}


def _wrap(h):
    return h


_THREAD = 'Fix login redirect'
_ENG = 'opencode'

# 1. a task asks a question
_fr('kc10-notify-question', 'Device notification: a task asks a question',
    'The first time a task’s question reaches the person (the Needs you field says it waits), one card: the title is the same sentence every Crew surface uses for it, “Asked you a question” (needs-one-source-board, needs-one-source-inbox); '
    'the first line is the question itself, as the worker wrote it, the second is who asked and in which thread. The click opens the lead thread where the worker asked, the place that already answers it (the inbox’s Open thread to answer goes there); no Answer screen is added and the card has no buttons. '
    + _SAFE + 'A question that is long is cut (kc10-notify-question-long) and one that holds a secret is not shown (kc10-notify-question-hidden).',
    _desk(_toast('Asked you a question', 'Which target wins when both next and returnTo are set?', _ENG + ' · ' + _THREAD), 'Sat 7 Nov, 14:02',
          'the lead thread “' + _THREAD + '”, where the worker asked, so you can answer there.'))

# 2. a long question
_LONGQ = ('Which target should win when both next and returnTo are set, and what should happen when the session already holds '
          'a different return address from an earlier sign-in attempt?')
_fr('kc10-notify-question-long', 'Device notification: a long question is cut',
    'Each line is cut at 120 characters and ends with “…”; the full question is in the thread. The card never grows with the text, and the system may cut a line again where its own card is narrower. The title and the second line are short by construction (a fixed sentence; an engine and a thread title, the title cut at 80 characters as the terminal notice cuts it). '
    + _SAFE + 'The cut is meant to land on a word, not inside a surrogate pair or an escape; the terminal notice already strips terminal escapes (oneLine in text.ts), and the same helper is meant to be used here.',
    _desk(_toast('Asked you a question', _cut(_LONGQ), _ENG + ' · ' + _THREAD), 'Sat 7 Nov, 14:02',
          'the lead thread “' + _THREAD + '”, at the question, which is shown whole there.'))

# 3. a question that holds a secret
_fr('kc10-notify-question-hidden', 'Device notification: a question that may hold a secret is not shown',
    'When the secret scan finds a secret, or something that reads like one (a key, a token, a password), in the question’s text, the card says only that a question waits: “The question is not shown here. Open the thread to read it.” and the engine. It carries no part of the text, no thread title and no task title. '
    'This is the same rule as the terminal notice for a password prompt (a secret’s notification carries the engine and nothing else, proven there by a test in text.test.ts); for Crew the same test is meant to be written, with a question that holds a token, before this is built. '
    + _SAFE + 'The Crew rule is the same as for a brief: the secret scan runs on the way out as it runs on the way in.',
    _desk(_toast('Asked you a question', 'The question is not shown here. Open the thread to read it.', _ENG), 'Sat 7 Nov, 14:02',
          'the lead thread “' + _THREAD + '”, where the question is shown to you, with its secret hidden as elsewhere in Crew.'))

# 4. a run needs approval
_fr('kc10-notify-approval', 'Device notification: a command needs your approval',
    'A held command is the first wait that reaches Needs you for a run: the title is “A command needs your approval”, the first line is the command as the approval shows it (cut at 120 characters; values the secret scan hides are replaced as the approval log replaces them), the second is the engine and the task. '
    'The card has no Approve or Deny: an approval is never answered from a notification, because the card cannot show the command in full and a click is not a decision. The click opens the task’s thread, where the held command is shown with Approve and Deny (needs-one-source-inbox: the same buttons the inbox already has). '
    + _SAFE,
    _desk(_toast('A command needs your approval', 'git push origin fix/login', 'claude · Rename returnTo to next in the session code'), 'Sat 7 Nov, 14:02',
          'the task’s thread, where the held command waits with Approve and Deny. The card itself cannot approve.'))

# 5. a merge waits
_fr('kc10-notify-merge', 'Device notification: a merge waits for you',
    'A merge that waits for the person (a change Autopilot did not merge by itself): the title is “The merge waits for you”, the first line is the task’s title, the second says the risk and the path the way the merge row does. '
    'The risk and path appear only where the item’s data has them, as in the inbox. The click opens that merge in the Merge queue (needs-one-source-inbox: Open the merge); the card has no merge button. ' + _SAFE,
    _desk(_toast('The merge waits for you', 'Rename the legacy returnTo helper', 'Medium risk · web/nav/redirect.ts'), 'Sat 7 Nov, 14:02',
          'that merge in the Merge queue.'))

# 6. a review waits
_fr('kc10-notify-review', 'Device notification: a review waits for you',
    'A merged change whose review waits (needs-one-source-review-queue): the title is “The review waits for you”, the first line the task’s title, the second the risk, the path and how long the review window is. '
    'The window is the one set in Settings › Crew (Medium 24 hours here). The click opens the Review queue at that change. A review that passes its window (overdue) is the same wait and raises no second card (kc10-notify-what-notifies). ' + _SAFE,
    _desk(_toast('The review waits for you', 'Use next in the auth redirect', 'Merged · Medium risk · web/nav/redirect.ts · 24 h to review'), 'Sat 7 Nov, 14:02',
          'that change in the Review queue.'))

# 7. a watch turned failing
_fr('kc10-notify-watch-failing', 'Device notification: a watch turned failing',
    'A watch (KC6, watch-failing) that turned from passing to failing raises one row in Needs you, “Watch failing: Redirect tests”, and this is its card: the same title, the one change in one sentence, and the watch’s name with the time. '
    'The card shows no output: a check’s output can hold a secret and the page already keeps a redacted tail for the person to read; the notification carries the exit code and nothing from the log. '
    'It is the watch’s own rule, once per change, that makes it one card: while the check keeps failing nothing is raised again (watch-still-failing), and when it passes the row clears (watch-recovered) with no card. ' + _SAFE,
    _desk(_toast('Watch failing: Redirect tests', 'The check exited 1; the one before it exited 0.', 'Watch · Redirect tests · turned failing at 14:02'), 'Sat 7 Nov, 14:02',
          'the watch Redirect tests (watch-failing), with its change list and the redacted tail of the last output.'))

# 8. a start was refused
_fr('kc10-notify-start-refused', 'Device notification: a start was refused',
    'A task whose start was refused (KC4, low disk, kc4-low-disk-task-row) is a “Could not start” item: the title is “Could not start”, the first line is the service’s refusal text word for word, here the disk-floor sentence with the two numbers the service measured, '
    'the second the task and the engine. The words come from one place, the service’s refusal text, so the card, the Needs you row, the lead thread and the background run say the same. '
    'The click opens Needs you at that row, whose action is Dismiss (Retry on another engine does not help a full disk). Only a refusal that leaves an item raises a card: a refusal before any task is stored is shown in the lead’s thread only (open question for Engineering 3). ' + _SAFE,
    _desk(_toast('Could not start', 'Not started: 3.1 GB free, Crew needs 5 GB. Free space and try again.', 'Task Rename returnTo to next in the session code · codex'), 'Sat 7 Nov, 14:02',
          'the Needs you inbox at that “Could not start” row, which has Dismiss.'))

# 9. a task stopped for budget
_fr('kc10-notify-task-stopped', 'Device notification: a task stopped for its budget',
    'A task that hit its budget stops (not failed) and waits for the person: the title is the stop’s own words from the board and the inbox, “Stopped · budget”, the first line says which engine reached what (each engine in its own unit) and that nothing failed and the work so far is kept (the existing stop text), '
    'the second the task. The click opens the task, where the existing Open and Dismiss are. A stop that the person dismisses clears the wait. ' + _SAFE,
    _desk(_toast('Stopped · budget', 'opencode reached 500k tokens. Nothing failed; the work so far is kept.', 'Task Add tests for the redirect, including //evil.com'), 'Sat 7 Nov, 14:02',
          'the task, with its report and what was kept.'))

# 10. a task lost
_fr('kc10-notify-task-lost', 'Device notification: a task stopped, its worker stopped twice',
    'A task whose worker died twice (the first loss after a restart resumes it once and raises nothing, KC8: kc8-resumed-card; a resumed task does not notify) stops, and that stop is a Needs you row, “Stopped: its worker stopped twice” (kc8-resumed-inbox). '
    'This card is sent only for that stop after the one resume, once per task: the title is the row’s own words, the first line says what happened without a guess about the cause, the second the task and the engine. '
    'Today a worker that dies in a restart stops the task at once with engine_error (recover.rs) and no row exists; the card follows the KC8 ruling. The click opens the task, with its Dismiss. ' + _SAFE,
    _desk(_toast('Stopped: its worker stopped twice', 'Its worker stopped again after Orbyn resumed the task once. Open the task to decide what to do.', 'Task Update the login docs for the new redirect rule · codex'), 'Sat 7 Nov, 14:02',
          'the task, with the stop reason and its Dismiss.'))

# 11. the daily digest
_fr('kc10-notify-digest', 'Device notification: the daily digest',
    'The existing daily digest (digest-daily; Settings › Crew › Daily digest, 17:00 by default) gets its notification: the title is “Crew digest”, the line says what the day held in the person’s words, “3 things waited, 2 are still open”. '
    '“Waited” is meant to count the items that needed the person during the day (one each, however often they changed) and “still open” the ones still waiting when the digest is made; the digest page itself lists merged, waiting for review and reverted (digest-daily), so what the service counts for this line is an open question for Engineering 3. '
    'One digest notification a day, at the digest time, and none on a day when nothing happened (the Settings row says so today); it is a day’s summary, not an item, so the one-per-item rule does not apply to it, and it does not list or re-raise the items’ own cards. '
    'Its click opens the digest page. The row “Digest notification” exists in Settings › Crew today (static, On); I found no code that raises the notification. ' + _SAFE,
    _desk(_toast('Crew digest', '3 things waited, 2 are still open', 'Sat 7 Nov'), 'Sat 7 Nov, 17:00',
          'the digest page for Sat 7 Nov (Crew › Autopilot › Digest), with what merged, what waits for review and what was reverted.'))

# 12. grouped
_ITEMS = [('Question', 'Which target wins when both next and returnTo are set?'), ('Question', 'Should the redirect keep the query string?'),
          ('Approval', 'git push origin fix/login'), ('Merge', 'Rename the legacy returnTo helper'), ('Watch failing', 'Redirect tests')]
_rows = ''.join('<div style="display:flex;gap:10px;padding:6px 10px;' + ('border-top:1px solid var(--line2);' if k else '') + 'font-size:12.5px;line-height:1.4">'
                '<span style="flex:none;width:92px;color:var(--t2)">' + a + '</span><span style="min-width:0;flex:1 1 auto;overflow-wrap:anywhere;color:var(--t1)">' + b + '</span>'
                '<span style="flex:none;color:var(--t3)">told here</span></div>' for k, (a, b) in enumerate(_ITEMS))
_GROUP_EXTRA = ('<div style="margin-top:12px"><div style="font-size:12px;font-weight:500;color:var(--t2);padding-bottom:5px">The 5 items this one card stands for</div>'
                '<div style="border:1px solid var(--line2);border-radius:10px">' + _rows + '</div>'
                '<div class="cwcap">They are marked told. None of them raises its own card later, and a sixth that first needs you after the wait window raises its own.</div></div>')
_fr('kc10-notify-grouped', 'Device notification: five items at once are one card',
    'When several items first need the person within one short wait window, they are one card, not several: “Crew: 5 things need you”, with the kinds counted in the line under it. The first item does not go out at once: it waits for the window (10 seconds is the proposal), so a burst is counted whole and a single item is delayed by at most that long. '
    'A window with one item sends that item’s own card as drawn in the other frames; two or more become one grouped card (the number at which to group is an open question for Engineering 3; two is drawn). Every item in the group is marked told, so none raises its own card later. '
    'The card carries counts and kinds only, never a title, a command or a question, so a long burst cannot leak text; a second burst replaces the first card in the system’s list (one card for Crew, not a stack), if the platform lets the app name a card. The click opens the Needs you inbox, which lists them with their own actions; the sidebar number is the same 5 (needs-one-source-inbox). '
    + _SAFE,
    _desk(_toast('Crew: 5 things need you', '2 questions · 1 approval · 1 merge · 1 watch failing', None), 'Sat 7 Nov, 14:02',
          'the Needs you inbox, where the 5 items are listed with their own actions.', _GROUP_EXTRA, h=190))


# 13. what notifies: a timeline
def _chip(head, sub, kind):
    st = {'tell': 'border:1px solid var(--t1);background:var(--main)',
          'quiet': 'border:1px dashed var(--line2)',
          'clear': 'border:1px solid var(--line2)', 'base': 'border:1px solid var(--line2)'}[kind]
    word = {'tell': '<svg class="ic xs" style="vertical-align:-2px;margin-right:4px" aria-hidden="true"><use href="#i-bell"/></svg>Notifies',
            'quiet': 'No notification', 'clear': 'Clears: no notification', 'base': 'Nothing waits'}[kind]
    return ('<div role="listitem" style="flex:1 1 128px;min-width:0;border-radius:10px;padding:7px 9px;' + st + '">'
            '<div style="font-size:12.5px;font-weight:500;color:var(--t1);overflow-wrap:anywhere">' + head + '</div>'
            '<div style="font-size:11.5px;color:var(--t2);margin-top:1px">' + sub + '</div>'
            '<div style="font-size:11.5px;margin-top:3px;color:' + ('var(--t1)' if kind == 'tell' else 'var(--t3)') + ';font-weight:' + ('500' if kind == 'tell' else '400') + '">' + word + '</div></div>')


def _lane(label, chips):
    return ('<div style="margin-top:12px"><div style="font-size:12px;font-weight:500;color:var(--t2);padding-bottom:5px">' + label + '</div>'
            '<div role="list" aria-label="' + _re.sub('<[^>]+>', '', label) + '" style="display:flex;flex-wrap:wrap;gap:6px">' + ''.join(chips) + '</div></div>')


_TL = ('<div style="font-size:12.5px;color:var(--t2);line-height:1.45">One card each time the needs-you field turns on for an item. A card is never raised for what changes inside a wait.</div>'
       + _lane('A question: asked, answered, asked again',
               [_chip('Running', '14:00', 'base'), _chip('Needs you', '14:02 · asked', 'tell'), _chip('Still waiting', '14:30 · still in Needs you', 'quiet'),
                _chip('Answered', '14:41 · back to Running', 'clear'), _chip('Needs you again', '15:05 · a new question', 'tell')])
       + _lane('A watch: failing, still failing, passing, failing',
               [_chip('Passing', '13:32', 'base'), _chip('Failing', '14:02 · exit 1', 'tell'), _chip('Still failing', '14:32 · exit 1', 'quiet'),
                _chip('Passing', '15:02 · the row clears', 'clear'), _chip('Failing', '16:02 · exit 2', 'tell')])
       + _lane('A review: waits, goes overdue, done',
               [_chip('Review waits', '14:12 · High, 4 h window', 'tell'), _chip('Overdue', '18:12 · same wait, raised in Review queue', 'quiet'), _chip('Reviewed', '18:40 · the row clears', 'clear')])
       + _lane('A question while you are looking at its thread',
               [_chip('Needs you', '14:50 · Orbyn in front, thread open', 'quiet'), _chip('You answer', '14:52', 'clear')])
       + '<div style="margin-top:14px;font-size:12px;font-weight:500;color:var(--t2)">The rule</div>'
         '<ul style="margin:5px 0 0;padding-left:18px;font-size:12.5px;line-height:1.5;color:var(--t2)">'
         '<li>A wait starts when the one needs-you field first says the item waits, and ends when it says it does not. One card per wait.</li>'
         '<li>Anything that changes inside a wait (still waiting, overdue, the risk or the question’s wording changing) raises no second card.</li>'
         '<li>When a wait has ended and the item needs you again, that is a new wait and one new card.</li>'
         '<li>When Orbyn is in front and the item’s thread is open, no card and no toast: you are looking at it, and it counts as told.</li>'
         '<li>An item already waiting when Orbyn starts is not news. The told items are kept on this device, so a restart does not tell them again (open question for Engineering 3: where).</li>'
         '<li>With Orbyn in front the person gets the in-app toast (In-app notifications); the system card only goes when it is in the background, Thread notifications is on and the permission is granted.</li></ul>')
_fr('kc10-notify-what-notifies', 'What notifies: one card per wait, never repeated',
    'The rule for when a card is raised, drawn as four timelines (not a screen): a bell and a solid outline mark a moment that raises one card, a dashed outline an update inside the same wait that raises none, a plain outline a state that ends a wait. '
    'The question is told once when it first needs you, not again at 14:30, and told again at 15:05 because it was answered and a new question came; the watch repeats that, the review that goes overdue is the same wait and raises nothing, and a question that arrives while you look at its thread raises nothing and counts as told. '
    'The sample hours are examples. The rule is meant to be proven by tests on the service’s field before it is built (a wait that changes does not notify; a cleared item that needs you again does).',
    '<div class="stage"><div class="app" style="display:block;height:auto;width:900px;max-width:100%;box-sizing:border-box;padding:16px">' + _TL + '</div></div>')


# 14-18. settings
def _settings_rows(*, switch_on, status, extra=''):
    sw = ('<span style="display:flex;align-items:center;gap:8px;white-space:nowrap"><span class="tgl' + (' on' if switch_on else '') + '" role="switch" aria-checked="' + ('true' if switch_on else 'false')
          + '" aria-label="Device notifications"></span><span style="font-size:12px;color:var(--t2)">' + ('On' if switch_on else 'Off') + '</span></span>')
    return ('<div class="setrow" style="grid-template-columns:minmax(0,1fr)"><div><b>Device notifications' + _PL.replace('margin-left:0;', 'margin-left:8px;') + '</b>'
            '<small>A notification on this computer the first time something needs you: a question, a command to approve, a merge or a review that waits, a watch that turned failing, a start that was refused, a task that stopped. '
            'One per item, never repeated; items that arrive together are one. Items still appear in Needs you whatever this says. It uses Thread notifications in Settings › General.</small></div>'
            '<span style="justify-self:start">' + sw + '</span>' + status + extra + '</div>')


def _status(text, icon='i-check'):
    return ('<div role="status" style="display:flex;align-items:flex-start;gap:8px;font-size:12px;line-height:1.45;color:var(--t2)">'
            '<svg class="ic sm" style="flex:none;margin-top:1px;color:var(--t3)" aria-hidden="true"><use href="#' + icon + '"/></svg><span style="min-width:0;overflow-wrap:anywhere">' + text + '</span></div>')


def _box(text, icon='i-alert', action=None):
    act = '<span class="ghost" style="height:26px;font-size:12px;padding:0 10px;flex:none;white-space:nowrap">' + action + '</span>' if action else ''
    return ('<div role="status" style="display:flex;align-items:flex-start;gap:8px;border:1px solid var(--line2);border-radius:10px;padding:8px 10px;font-size:12px;line-height:1.45;color:var(--t2)">'
            '<svg class="ic sm" style="flex:none;margin-top:1px;color:var(--t1)" aria-hidden="true"><use href="#' + icon + '"/></svg><span style="min-width:0;flex:1 1 auto;overflow-wrap:anywhere">' + text + '</span>' + act + '</div>')


def _digest_rows(narrow=False):
    h = _k_html('settings-crew-worker-provider-error-narrow' if narrow else 'settings-crew')
    a = h.rfind('<div class="setrow"', 0, h.index('<b>Daily digest</b>'))
    b = h.rfind('<div class="setrow"', 0, h.index('<b>Exchanges before the lead is told</b>'))
    rows = h[a:b]
    assert rows.count('<div class="setrow"') == 2, 'kc10: the two digest rows'
    return rows


def _settings_page(rows, *, narrow=False):
    base = _k_html('settings-crew-worker-provider-error-narrow') if narrow else _k_html('settings-crew')
    a = base.index('<div class="cwdlgx">') + len('<div class="cwdlgx">')
    z = base.rfind('<div class="setrow"', 0, base.index('<b>Repo rules</b>'))
    tail_end = base.index('</div></div></div></main>', z)
    # the sheet keeps its own head, drops every other row, and shows the notification rows then a plain note
    note = '<div class="cwcap" style="padding:12px 0 0">The other Crew settings are unchanged.</div>'
    h = base[:a] + rows + note + base[tail_end:]
    return _k_sub(h, _re.search(r'<div class="app uni has-side collapsed" style="[^"]*">', h).group(0),
                  '<div class="app uni has-side collapsed" style="' + ('width:640px;' if narrow else '') + 'height:' + ('620px' if narrow else '800px') + '">')


_DROWS = _digest_rows()
_DROWS_N = _digest_rows(True)
_ST_OK = _status('Allowed by your computer. Thread notifications in Settings › General is on.')
_ST_OFF = _status('Off. Nothing is raised on this computer. Items still show in Needs you, on the board and as toasts in the app. The digest notification has its own switch below.', 'i-info')
_ST_DENIED = _box('Your computer is blocking notifications from Orbyn. Allow them in System Settings › Notifications (on Windows: Settings › System › Notifications), then come back. Until then Crew items show in Needs you and as toasts in the app.')
_ST_SYS = _box('Thread notifications in Settings › General is Off, so no system notification is raised. Choose Notifications or Both there.', 'i-info', 'Open General')

_fr('kc10-notify-settings', 'Settings › Crew: device notifications on',
    'One new row in Settings › Crew, above the two digest rows that exist today: “Device notifications”, a switch, on by default, with what it raises in a sentence and the line “It uses Thread notifications in Settings › General”: the system card follows that setting and the permission the computer gave, '
    'as the thread and terminal notices do, so there is one place for the permission (General asks for it when the person chooses Notifications or Both) and Crew asks for none. The status line under the switch says it works: the permission is granted and General is on. '
    'Below it the existing Daily digest row (the time, 17:00, in the person’s local time) and the Digest notification row, unchanged and in the app today as static rows; the digest time is changed where it is changed now, and the digest notification has its own switch because a person may want the day’s summary and not the live cards, or the reverse. '
    'The frame shows only these rows (the rest of the page is in settings-crew). The switch is a personal setting on this computer, not synced, as the other notification settings are.',
    _settings_page(_settings_rows(switch_on=True, status=_ST_OK) + _DROWS))
_fr('kc10-notify-settings-off', 'Settings › Crew: device notifications off',
    'The switch is off: no Crew card is raised. The status line says what is still there, because off must not read as “you will miss things”: the items show in Needs you, on the board, in the sidebar number and as in-app toasts. The two digest rows are not changed by this switch.',
    _settings_page(_settings_rows(switch_on=False, status=_ST_OFF) + _DROWS))
_fr('kc10-notify-settings-denied', 'Settings › Crew: the computer blocks notifications',
    'The permission was denied by the computer (the web Notification permission reads “denied”): the switch stays on, so the person’s choice is kept, and a boxed line says where to allow it, in the words of the system’s own settings (macOS: System Settings › Notifications; Windows: Settings › System › Notifications), '
    'and that nothing is lost meanwhile. The wording follows the Planner’s blocked row (“Notifications are blocked in your browser. Allow them in the site settings…”), the only blocked state drawn in the designs; the app itself draws no blocked state for Thread notifications today (GeneralSection.tsx only requests the permission). '
    'No button opens the system’s settings: whether the app can do that on each system is an open question for Engineering 3.',
    _settings_page(_settings_rows(switch_on=True, status=_ST_DENIED) + _DROWS))
_fr('kc10-notify-settings-system-off', 'Settings › Crew: Thread notifications is off in General',
    'Thread notifications in Settings › General is Off (its default), so no system notification of any kind is raised, and the switch here would do nothing. The box says so and offers one action, Open General, which opens that setting. '
    'The switch keeps its state; turning General on is what makes the cards arrive. This is the first state a new person sees, because Thread notifications is off by default (defaults.ts), so the row must not look as if it works when it cannot.',
    _settings_page(_settings_rows(switch_on=True, status=_ST_SYS) + _DROWS))
_fr('kc10-notify-settings-denied-narrow', 'Settings › Crew: the computer blocks notifications, in a narrow window (640 px)',
    'The same blocked state at a 640 px window with the settings list hidden: the sentence wraps inside its box, the switch and its label stay on one line and nothing is cut. The two digest rows keep their one-column layout.',
    _settings_page(_settings_rows(switch_on=True, status=_ST_DENIED) + _DROWS_N, narrow=True))

# ---------------------------------------------------------------- insert
_have = {s[1] for s in SECTIONS}
_added = []
for _g, _i, _t, _d, _h in _FRAMES:
    if _i in _have:
        continue
    SECTIONS.append((_g, _i, _t, _d, _h))
    _added.append(_i)
_new_ids = [f[1] for f in _FRAMES]
assert len(_new_ids) == len(set(_new_ids)) == _K_N, len(_new_ids)
assert [s for s in SECTIONS if s[1] not in set(_new_ids)] == [s for s in _K_BEFORE if s[1] not in set(_new_ids)], 'kc10: an existing section changed'
assert all(any(s[1] == i for s in SECTIONS) for i in _new_ids)
print('crew KC10 notify: new %d: %s' % (len(_added), ', '.join(_added)))
