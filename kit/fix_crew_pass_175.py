"""Crew pass 175: the 18 older kc10-notify-* frames (and kc10-notify-settings-not-asked) re-judged against the merged web notifications.

App read at origin/main 844c6c079 (git show only; HEAD of repo/orbyn-engineering never moved; tests read, not run):
  web  web/src/features/crew/notify/useCrewNotifications.ts (mounted once in web/src/app/shell/Shell.tsx; POST /api/crew/needs-you/notify; the card only while
       Thread notifications is on, the window is in the background and Notification.permission is "granted"; never asks for the permission),
       text.ts (the words: one title per kind, one line from the item's reason or question, cut at 120, a click target), text.test.ts, notify.test.tsx.
  service  crates/orbyn-core/src/crew/needs_you.rs (the ten kinds, their fixed reasons, the told claim), crew_notify_tests.rs, tests/needs_you.rs.

Judgement (Beta only where the web draws it and a named test covers it; the rest Planned with a pill or a sentence on the unbuilt part):
  Beta (8, TOC " (Planned)" dropped, Planned pill dropped): question, question-long, question-hidden, merge, review, watch-failing, start-refused, grouped.
  Planned (11): approval (no such kind), task-stopped (the service never says budget), task-lost (nothing writes the stop reason), digest (no code), what-notifies
       (part built, part not), the 6 settings frames (no screen draws the row or a status line).
Pictures: only words and the removal of lines the web does not carry change (second card line, "scrolls to", counts); no frame is added or removed; ids, order and groups are stable.
Planned settings, approval and digest frames: caption only, stage bytes identical (asserted).

Executed by crew.py (exec in its namespace, LAST, after pass 174). Idempotent: a second exec finds the mark "Pass 175 note." and changes nothing.
Alone: python3 kit/fix_crew_pass_175.py
"""
import os as _os
import re as _re

if 'SECTIONS' not in globals():
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_SHA175 = '844c6c079'
_MARK175 = 'Pass 175 note.'
_BETA175 = ['kc10-notify-question', 'kc10-notify-question-long', 'kc10-notify-question-hidden', 'kc10-notify-merge', 'kc10-notify-review',
            'kc10-notify-watch-failing', 'kc10-notify-start-refused', 'kc10-notify-grouped']
_PLANNED_CARD175 = ['kc10-notify-approval', 'kc10-notify-task-stopped', 'kc10-notify-task-lost', 'kc10-notify-digest']
_SETTINGS175 = ['kc10-notify-settings', 'kc10-notify-settings-off', 'kc10-notify-settings-denied', 'kc10-notify-settings-system-off',
                'kc10-notify-settings-denied-narrow', 'kc10-notify-settings-not-asked']
_ALL175 = _BETA175 + _PLANNED_CARD175 + ['kc10-notify-what-notifies'] + _SETTINGS175

_PRE175 = list(SECTIONS)
_IDS175 = [s[1] for s in _PRE175]
_OLD175 = {s[1]: s for s in _PRE175}


def _find175(i):
    hits = [k for k, s in enumerate(SECTIONS) if s[1] == i]
    assert len(hits) == 1, ('pass175: frame not found once', i, len(hits))
    return hits[0]


def _sub175(s, old, new, count=1):
    n = s.count(old)
    assert n == count, ('pass175: replace count', n, count, old[:100])
    return s.replace(old, new)


def _check_text175(i, c):
    assert '<' not in c and '>' not in c, ('pass175: raw angle bracket in the caption', i)
    assert '—' not in c, ('pass175: em dash in the caption', i)
    assert 'nothing under web/ or desktop/ calls POST' not in c, ('pass175: the stale sentence is still there', i)
    assert 'no test exists yet' not in c, ('pass175: a stale test sentence', i)
    assert c.count(_MARK175) == 1, ('pass175: the mark', i)


_APPLIED175 = _MARK175 in _OLD175['kc10-notify-question'][3]
if _APPLIED175:
    for _i in _ALL175:
        assert _MARK175 in _OLD175[_i][3], ('pass175: partly applied', _i)
    print('crew pass 175: already applied, nothing to do')
else:
    # ------------------------------------------------------------------ shared sentences
    _FILES175 = 'web/src/features/crew/notify/'
    _T_ONE175 = '“offers a new question once after the window and raises one card with its text”'
    _T_FIVE175 = '“raises ONE grouped card for five items that arrive together”'
    _T_TWO175 = '“raises two single cards for two items”'
    _T_CLAIMED175 = '“raises only the claimed items when another window already has some”'
    _T_SAME175 = '“does not offer an item again on a later poll in the same wait”'
    _T_DENIED175 = '“still tells the service when the permission is denied, and raises no card”'
    _T_OFF175 = '“still tells the service when Thread notifications is off in General, and raises no card”'
    _T_FOCUS175 = '“still tells the service when the window is focused, and raises no card”'
    _T_PREF175 = '“asks nothing while the Crew notifications preference is off”'
    _T_404175 = '“does nothing, silently, when the service answers 404 for the read”'
    _TX_KINDS175 = '“says what each other kind waits on”'
    _TX_QUESTION175 = '“asks a task’s question and points at the inbox when the item names no thread”'
    _TX_HIDDEN175 = '“never shows a question that is hidden or absent”'
    _TX_CUT175 = '“cuts a line at 120 characters on a word and ends it with an ellipsis”'
    _TX_CTRL175 = '“collapses control characters and newlines into one line”'
    _TX_WATCH175 = '“names a watch only when its own fields carry the name”'
    _TX_STOP175 = '“says a stop was a budget only when its reason says budget”'
    _TX_GROUP175 = '“counts five mixed items in one fixed order and carries no text of theirs”'
    _TX_GROUP2175 = '“adds the kinds that share a noun and puts unknown kinds under items”'
    _SV_ONCE175 = '“an_item_is_announced_once_to_the_first_window_that_asks”'
    _SV_AGAIN175 = '“a_dismissed_item_is_not_given_and_a_later_wait_is_announced_again”'
    _SV_HTTP175 = '“the_first_ask_is_given_the_item_and_the_second_is_not”'
    _SV_SECRET175 = '“a_question_that_holds_a_secret_is_hidden_and_no_part_of_it_is_shown”'

    _OPEN_BETA175 = ('Beta: built in the web and tested (read at origin/main ' + _SHA175 + '). The web raises this card: ' + _FILES175 + 'useCrewNotifications.ts is mounted once by '
                     'web/src/app/shell/Shell.tsx and calls POST /api/crew/needs-you/notify (merged web PR 20b775547), which supersedes the older sentence of this frame that said nothing '
                     'in the web calls the route. ')
    _GATE175 = (' The system card is raised only while Thread notifications in Settings › General is on, the window is in the background (the document is hidden or has no focus) and the permission already '
                'reads granted; Crew never asks for the permission. The service is asked first, so another window never repeats a card: the first window to ask for an item is given it, a later one is not '
                '(crew_notify_tests.rs ' + _SV_HTTP175 + '; tests/needs_you.rs ' + _SV_ONCE175 + '). An item is told even when a gate keeps its card from being raised (notify.test.tsx ' + _T_DENIED175 + ', '
                + _T_OFF175 + ', ' + _T_FOCUS175 + '); no test sets the permission to “default”. The first read waits 5 seconds after the shell mounts, polls every 30 seconds, and a burst gathers for 10 seconds before it is asked; '
                'with the Crew notifications preference off the hook asks nothing (' + _T_PREF175 + ') and a 404 from the service stops it silently (' + _T_404175 + ').')
    _WORDS175 = (' The words come from ' + _FILES175 + 'text.ts, which reads only the item’s own fields: one fixed title per kind, one line from the item’s reason or question, each line made one line '
                 '(control characters become a space) and cut at 120 characters on a word with “…” (text.test.ts ' + _TX_CUT175 + ', ' + _TX_CTRL175 + '). The secret scan is the service’s, which has already '
                 'scrubbed the reason and the question; the web does not scan. The card never carries a check’s output or a command’s output.')
    _SAMPLE175 = (' Sample data: tasks, engines, times and counts are examples. The card is drawn here in our neutral style to show the words; macOS and Windows draw their own, with the app’s name and icon, '
                  'and the click is all the card offers (no buttons of its own).')
    _SOURCE175 = (' Source: Kiro Crew docs, reviewed for ideas, nothing copied; plan row KC10 (docs/crew.md “Kiro Crew features”) and parity row M30 (docs/parity.md).')
    _APPREAD175 = (' App read at origin/main ' + _SHA175 + ': ' + _FILES175 + 'useCrewNotifications.ts, text.ts, text.test.ts and notify.test.tsx, web/mock/needsyou.ts (the notify scenarios), web/src/app/shell/Shell.tsx, '
                   'web/src/product/state/ui/defaults.ts (crewNotifications, on by default), crates/orbyn-core/src/crew/needs_you.rs (the ten kinds, their fixed reasons and the told claim) and '
                   'crates/orbyn-core/src/store/crew_needs_you_notified.sql. The pattern it follows is web/src/features/panels/terminal/attention/useAttention.ts and web/src/app/shell/notifications.tsx. '
                   'The desktop shell (desktop/) has no notification code: the card comes from the web Notification API in the window. ' + _MARK175)

    def _beta175(specific):
        return _OPEN_BETA175 + specific + _WORDS175 + _GATE175 + _SAMPLE175 + _SOURCE175 + _APPREAD175

    # ------------------------------------------------------------------ the eight Beta captions
    _CAP175 = {}
    _CAP175['kc10-notify-question'] = _beta175(
        'The first time a task’s question reaches the person (kind task_needs_person), one card: the title is “Asked you a question” and the one line under it is the question as the service gives it. '
        'The card has no second line: the engine and the thread are not in it (the earlier drawing of them is removed). A click brings the window to the front and opens the Needs you inbox (the route #/crew/inbox), '
        'not the lead thread; the question waits there. No Answer screen is added and the card has no buttons. Tests: notify.test.tsx ' + _T_ONE175 + ' asserts the POST body, the title, the body, the tag '
        'orbyn-crew:task_needs_person:ID, and after the click window.focus, the hash #/crew/inbox and card.close(); text.test.ts ' + _TX_QUESTION175 + '. A long question is cut (kc10-notify-question-long) and one that holds a secret is not shown (kc10-notify-question-hidden).')
    _CAP175['kc10-notify-question-long'] = _beta175(
        'A question longer than a line: the line is cut at 120 characters, on the last space within its last 20 characters, and ends with “…”; a line that already fits is unchanged. '
        'The card never grows with the text, and the system may cut a line again where its own card is narrower. The card has one line only (no engine or thread title); the full question is in the Needs you inbox, which a click opens. '
        'The service already caps a question at 600 characters. No notify.test.tsx case sends a long question, so the cut is proven through the pure function in text.test.ts and not through the hook.')
    _CAP175['kc10-notify-question-hidden'] = _beta175(
        'When the service says the question is hidden (question_hidden, set when its secret scan finds a secret, a key, a token or a password; crates/orbyn-core/src/crew/tests/needs_you.rs ' + _SV_SECRET175 + '), '
        'or sends none, or an empty one, the card’s line is the fixed sentence “The question is not shown here. Open the thread to read it.” (QUESTION_HIDDEN in text.ts; text.test.ts ' + _TX_HIDDEN175 + ' covers hidden, null and blank). '
        'It carries no part of the text, no engine, no thread title and no task title. A click opens the Needs you inbox, where the question’s row is. '
        'No notify.test.tsx case sends a hidden question, so the card is proven through the pure function.')
    _CAP175['kc10-notify-merge'] = _beta175(
        'A merge that waits for the person (kind merge_waiting): the title is “The merge waits for you” and the one line is the item’s reason, which the service sets to “A merge needs your decision.” (needs_you.rs). '
        'The card has no task title, risk or path and no second line; the earlier drawing of them is removed. A click opens the Needs you inbox, not the Merge queue, and it does not scroll to the merge; the card never approves or merges. '
        'Tests: text.test.ts ' + _TX_KINDS175 + ' asserts the title, the line and the target for a merge (with the stand-in reason “The merge waits for you.”); notify.test.tsx ' + _T_FIVE175 + ' counts a merge in its group. '
        'No notify.test.tsx case raises a single merge card, and no web test asserts the service’s own sentence.')
    _CAP175['kc10-notify-review'] = _beta175(
        'A merged change whose review waits (kind background_review): the title is “The review waits for you” and the one line is the item’s reason, which the service sets to “A background run is waiting for your review.” (needs_you.rs). '
        'The card has no task title, risk, path or review window, and no second line; the earlier drawing of them is removed. A click opens the Review queue (the route #/crew/approvals), without scrolling to the change; the card never approves. '
        'Tests: text.test.ts ' + _TX_KINDS175 + ' asserts the title, the line and the Review queue target (with the stand-in reason “It used its whole turn budget.”); notify.test.tsx ' + _T_FIVE175 + ' counts a review in its group. '
        'A review that passes its window is the same wait and raises no second card (kc10-notify-what-notifies).')
    _CAP175['kc10-notify-watch-failing'] = _beta175(
        'A watch that turned failing (kind watch_failing): the title is “Watch failing” and the one line is the item’s reason, which the service sets to “The watch\'s command is failing.” (needs_you.rs). '
        'The web names the watch in the title only when the item carries its name, or its reason opens with “Watch failing: NAME” (text.test.ts ' + _TX_WATCH175 + '); the service sends no name for a watch, so a real card does not say which one, '
        'and the earlier drawing “Watch failing: Redirect tests”, the exit codes and the time are removed. The card shows no output. A click opens the Needs you inbox, where the watch’s row is, not the watch’s own page. '
        'It is the service’s rule, once per change, that makes it one card: while the check keeps failing nothing is raised again (the told claim is per kind and id until a later since, tests/needs_you.rs ' + _SV_AGAIN175 + '); '
        'notify.test.tsx ' + _T_FIVE175 + ' counts a failing watch in its group, and no test raises a single watch card.')
    _CAP175['kc10-notify-start-refused'] = _beta175(
        'A task whose start was refused (KC4, low disk, kc4-low-disk-task-row) is a “Could not start” item: the title is “Could not start” and the one line is the service’s refusal text for the task, here the disk-floor sentence with the two numbers '
        '(the item’s reason is the task’s own scrubbed refusal, or “The worker never ran.” when it has none; needs_you.rs, tests/needs_you.rs “a_task_whose_worker_never_ran_is_could_not_start_and_dismissible”). '
        'The card has no second line (the task and the engine are not in it; the earlier drawing is removed). A click opens the Needs you inbox, where its “Could not start” row has Dismiss. '
        'Tests: notify.test.tsx ' + _T_TWO175 + ' asserts the title “Could not start” and its tag orbyn-crew:could_not_start:task-refused with this very sentence as the item’s reason; text.test.ts ' + _TX_KINDS175 + ' asserts the line and the target. '
        'Only a refusal that leaves an item raises a card: a refusal before any task is stored is shown in the lead’s thread only (open question for Engineering 3).')
    _CAP175['kc10-notify-grouped'] = _beta175(
        'When 3 or more items are claimed in one burst (items first read within the 10 second window), they are one card, not several (ruled in pass 151): “Crew: 5 things need you”, with the kinds counted in the line under it in one fixed order, '
        'here “2 questions · 1 merge · 1 review · 1 watch”. The first item does not go out at once: it waits for the window, so a burst is counted whole and a single item is delayed by at most that long. '
        'The count is of the items the service claimed for this window, not of the items read: an item another window already told is not counted (notify.test.tsx ' + _T_CLAIMED175 + '). One or two claimed items each raise their own card, never a group of two (' + _T_TWO175 + '). '
        'Every item in the group is told, so none raises its own card later. The card carries counts and kinds only, never a title, a command or a question (text.test.ts ' + _TX_GROUP175 + ' asserts the line and that no question text is in it; '
        + _TX_GROUP2175 + ' asserts the shared nouns); a later burst replaces the earlier card, because every grouped card has the tag orbyn-crew. A click opens the Needs you inbox, which lists them with their own actions. '
        'Tests: notify.test.tsx ' + _T_FIVE175 + ' asserts one POST of five refs, one card, the title, the body “2 questions · 1 merge · 1 review · 1 watch” and the tag orbyn-crew. The boundary of exactly 3 claimed items is in the code (3 or more) and in no test. '
        'The earlier drawing counted an approval and a “watch failing”; no needs-you kind is an approval (kc10-notify-approval).')

    # ------------------------------------------------------------------ stage edits (Beta frames and the two Planned cards that keep a pill)
    _LINE2_RE175 = _re.compile(r'<div style="color:var\(--t3\);overflow-wrap:anywhere">[^<]*</div>(?=</div></div><div style="display:flex;align-items:flex-start;gap:8px;padding:10px 2px 0)')
    _CLICK_RE175 = _re.compile(r'(<b style="font-weight:500;color:var\(--t1\)">A click opens</b>)[^<]*(</span>)')
    _PILL175 = '<span class="cwpv" title="Planned: not built in the beta" style="margin-left:0;flex:none;white-space:nowrap">Planned</span>'

    def _drop_line2_175(stage, i):
        assert len(_LINE2_RE175.findall(stage)) == 1, ('pass175: second line', i)
        return _LINE2_RE175.sub('', stage)

    def _click175(stage, text, i):
        assert len(_CLICK_RE175.findall(stage)) == 1, ('pass175: click text', i)
        return _CLICK_RE175.sub(lambda m: m.group(1) + ' ' + text + m.group(2), stage)

    def _drop_pill175(stage, i):
        assert stage.count(_PILL175) == 1, ('pass175: pill', i)
        return stage.replace(_PILL175, '')

    _STAGE175 = {}
    # question
    _s = _OLD175['kc10-notify-question'][4]
    _s = _drop_pill175(_click175(_drop_line2_175(_s, 'q'), 'the Needs you inbox, where the question waits.', 'q'), 'q')
    _STAGE175['kc10-notify-question'] = _s
    _s = _OLD175['kc10-notify-question-long'][4]
    _s = _drop_pill175(_click175(_drop_line2_175(_s, 'ql'), 'the Needs you inbox, where the question is shown whole.', 'ql'), 'ql')
    _STAGE175['kc10-notify-question-long'] = _s
    _s = _OLD175['kc10-notify-question-hidden'][4]
    _s = _drop_pill175(_click175(_drop_line2_175(_s, 'qh'), 'the Needs you inbox. The card carries no part of the question.', 'qh'), 'qh')
    _STAGE175['kc10-notify-question-hidden'] = _s
    # merge
    _s = _OLD175['kc10-notify-merge'][4]
    _s = _sub175(_s, '<div style="overflow-wrap:anywhere">Rename the legacy returnTo helper</div>', '<div style="overflow-wrap:anywhere">A merge needs your decision.</div>')
    _s = _drop_pill175(_click175(_drop_line2_175(_s, 'm'), 'the Needs you inbox, where the merge waits for your decision. The card itself never approves or merges.', 'm'), 'm')
    _STAGE175['kc10-notify-merge'] = _s
    # review
    _s = _OLD175['kc10-notify-review'][4]
    _s = _sub175(_s, '<div style="overflow-wrap:anywhere">Use next in the auth redirect</div>', '<div style="overflow-wrap:anywhere">A background run is waiting for your review.</div>')
    _s = _drop_pill175(_click175(_drop_line2_175(_s, 'r'), 'the Review queue. The card itself never approves.', 'r'), 'r')
    _STAGE175['kc10-notify-review'] = _s
    # watch failing
    _s = _OLD175['kc10-notify-watch-failing'][4]
    _s = _sub175(_s, '>Watch failing: Redirect tests</div>', '>Watch failing</div>')
    _s = _sub175(_s, '<div style="overflow-wrap:anywhere">The check exited 1; the one before it exited 0.</div>', '<div style="overflow-wrap:anywhere">The watch\'s command is failing.</div>')
    _s = _drop_pill175(_click175(_drop_line2_175(_s, 'w'), 'the Needs you inbox, where the watch’s row waits.', 'w'), 'w')
    _STAGE175['kc10-notify-watch-failing'] = _s
    # start refused
    _s = _OLD175['kc10-notify-start-refused'][4]
    _s = _drop_pill175(_click175(_drop_line2_175(_s, 'sr'), 'the Needs you inbox, where its “Could not start” row has Dismiss.', 'sr'), 'sr')
    _STAGE175['kc10-notify-start-refused'] = _s
    # grouped
    _s = _OLD175['kc10-notify-grouped'][4]
    _s = _sub175(_s, '2 questions · 1 approval · 1 merge · 1 watch failing', '2 questions · 1 merge · 1 review · 1 watch')
    _ROW175 = ('<span style="flex:none;width:92px;color:var(--t2)">%s</span><span style="min-width:0;flex:1 1 auto;overflow-wrap:anywhere;color:var(--t1)">%s</span>')
    _s = _sub175(_s, _ROW175 % ('Approval', 'git push origin fix/login'), _ROW175 % ('Merge', 'A merge needs your decision.'))
    _s = _sub175(_s, _ROW175 % ('Merge', 'Rename the legacy returnTo helper'), _ROW175 % ('Review', 'A background run is waiting for your review.'))
    _s = _sub175(_s, _ROW175 % ('Watch failing', 'Redirect tests'), _ROW175 % ('Watch failing', 'The watch\'s command is failing.'))
    _s = _drop_pill175(_s, 'g')
    _STAGE175['kc10-notify-grouped'] = _s

    # ------------------------------------------------------------------ the Planned card frames
    _PL_INTRO175 = (' Pass 175 re-read at origin/main ' + _SHA175 + ': the web now calls POST /api/crew/needs-you/notify (' + _FILES175 + 'useCrewNotifications.ts, mounted once in web/src/app/shell/Shell.tsx; merged web PR 20b775547), '
                    'so the older sentence of this frame, that nothing under web/ or desktop/ calls the route, no longer holds. The service side is crates/orbynd/src/routes/crew.rs with crew_notify_tests.rs (KC10, migration 83). '
                    'The web raises one system card per claimed item, only while Thread notifications in Settings › General is on, the window is in the background and the permission already reads granted; it never asks for the permission and raises no in-app toast.')
    _PL_TAIL175 = _APPREAD175

    def _planned175(i, first, middle_after=None, note=''):
        """first: the opening clause; the old frame-specific sentences stay (from 'and to reuse those gates and that click.' to the old text rule)."""
        old = _OLD175[i][3]
        a = old.index('and to reuse those gates and that click. ') + len('and to reuse those gates and that click. ')
        b = old.index(' The text is meant to be built from the item’s title and reason only') if ' The text is meant to be built from the item’s title and reason only' in old else old.index(' Sample data:')
        seg = old[a:b]
        if middle_after:
            for o, n in middle_after:
                seg = _sub175(seg, o, n)
        return 'Planned, not built: ' + first + _PL_INTRO175 + ' ' + seg + note + _SAMPLE175 + _SOURCE175 + ' App read: ' + _PL_TAIL175[len(' App read at origin/main ' + _SHA175 + ': '):]

    _CAP175['kc10-notify-approval'] = _planned175(
        'kc10-notify-approval', 'this card and its kind. No needs-you kind is a held command (the service lists ten: task_needs_person, could_not_start, manual_check, merge_waiting, background_review, watch_failing, watch_could_not_run, '
        'tripwire_stop, worker_stopped_twice, could_not_stop), so nothing in the web or the service produces “A command needs your approval”, and nothing in it is Beta. A kind the web does not know is drawn as “Crew needs you” with its reason.',
        note=' Pass 175: the card has no second line in the web, so the engine and task line below the command is design only.')
    _CAP175['kc10-notify-digest'] = _planned175(
        'kc10-notify-digest', 'the digest card. The hook raises cards for needs-you items only; no web or service code raises a digest notification (git grep of web/ and desktop/ at origin/main ' + _SHA175 + ' finds the Settings › Crew “Digest notification” '
        'row, web/src/features/crew/settings/crew.tsx, which is static, and nothing else), and nothing in it is Beta.',
        middle_after=[(' The row “Digest notification” exists in Settings › Crew today (static, On); I found no code that raises the notification.', ' The row “Digest notification” exists in Settings › Crew today (static, On); no code raises the notification.')])
    _CAP175['kc10-notify-task-stopped'] = (
        'Planned, not built: the budget words of this card. The web builds the title “Stopped · budget” only when the item’s reason says budget (text.test.ts ' + _TX_STOP175 + '), but the service’s reason for a trip-wire stop is always '
        '“A trip wire stopped the task.” (needs_you.rs, kind tripwire_stop), so a real card says “Stopped” and that line, and the drawn line about 500k tokens is design only; it carries the Planned pill. The card, its gates and its click are built: '
        'notify.test.tsx ' + _T_TWO175 + ' asserts the title “Stopped” and its tag orbyn-crew:tripwire_stop:task-stopped, and text.test.ts ' + _TX_STOP175 + ' asserts the target. Nothing in it but the budget words is Planned.'
        + _PL_INTRO175 + ' A task that hit its budget stops (not failed) and waits for the person: the title is the stop’s own words from the board and the inbox, “Stopped · budget”, the one line says which engine reached what (each engine in its own unit) and that nothing failed '
        'and the work so far is kept (the existing stop text). The card has no second line (the task is not in it; the earlier drawing is removed). A click opens the Needs you inbox, where the stop’s row has Dismiss, not the task. A stop that the person dismisses clears the wait.'
        + _SAMPLE175 + _SOURCE175 + ' App read: ' + _PL_TAIL175[len(' App read at origin/main ' + _SHA175 + ': '):])
    _CAP175['kc10-notify-task-lost'] = (
        'Planned, not built: this card has no producer. The web builds the title “Stopped: its worker stopped twice” and the line from the item (text.test.ts ' + _TX_STOP175 + ' asserts the title and target for a worker that stopped twice), '
        'but nothing in the service writes the stop reason worker_stopped_twice that makes the item (needs_you.rs reads it and says another engineer writes the row; only its tests set it), so no real task raises this card today. Nothing in it is Beta.'
        + _PL_INTRO175 + ' A task whose worker died twice (the first loss after a restart resumes it once and raises nothing, KC8: kc8-resumed-card; a resumed task does not notify) stops, and that stop is a Needs you row, “Stopped: its worker stopped twice” (kc8-resumed-inbox). '
        'This card is for that stop only, once per task: the title is the row’s own words and the one line is the service’s reason, “The worker stopped twice.”. The card has no second line (the earlier drawing, which named the task and the engine and the resume, is removed). '
        'A click opens the Needs you inbox, where the stop’s row has Dismiss. Today a worker that dies in a restart stops the task at once with engine_error (recover.rs) and no row exists.'
        + _SAMPLE175 + _SOURCE175 + ' App read: ' + _PL_TAIL175[len(' App read at origin/main ' + _SHA175 + ': '):])
    for _i in ('kc10-notify-task-stopped', 'kc10-notify-task-lost'):
        _s = _drop_line2_175(_OLD175[_i][4], _i)
        _STAGE175[_i] = _s
    _s = _click175(_STAGE175['kc10-notify-task-stopped'], 'the Needs you inbox, where the stop’s row has Dismiss.', 'ts')
    _PILL_NEW_TS175 = ('<span class="cwpv" title="Planned: the service never says budget for a trip-wire stop, so a real card says Stopped and “A trip wire stopped the task.”" '
                       'style="margin-left:0;flex:none;white-space:nowrap">Planned</span>')
    _STAGE175['kc10-notify-task-stopped'] = _sub175(_s, _PILL175, _PILL_NEW_TS175)
    _s = _sub175(_STAGE175['kc10-notify-task-lost'], '<div style="overflow-wrap:anywhere">Its worker stopped again after Orbyn resumed the task once. Open the task to decide what to do.</div>',
                 '<div style="overflow-wrap:anywhere">The worker stopped twice.</div>')
    _s = _click175(_s, 'the Needs you inbox, where the stop’s row has Dismiss.', 'tl')
    _PILL_NEW_TL175 = ('<span class="cwpv" title="Planned: nothing writes the stop reason that makes this item, so no task raises this card yet" '
                       'style="margin-left:0;flex:none;white-space:nowrap">Planned</span>')
    _STAGE175['kc10-notify-task-lost'] = _sub175(_s, _PILL175, _PILL_NEW_TL175)

    # ------------------------------------------------------------------ what notifies (rule diagram): some rules built, some not
    _CAP175['kc10-notify-what-notifies'] = (
        'Planned, in part: the rule as a whole. Built and tested: one card per wait, and none for a repeat of it in the same wait (notify.test.tsx ' + _T_SAME175 + '; the service claims an item once per kind and id and again only for a later since: '
        'crew_notify_tests.rs ' + _SV_HTTP175 + ', tests/needs_you.rs ' + _SV_ONCE175 + ' and ' + _SV_AGAIN175 + '); an item told but not carded while the window is focused, the permission is denied or Thread notifications is off (notify.test.tsx ' + _T_FOCUS175 + ', '
        + _T_DENIED175 + ', ' + _T_OFF175 + '); and the service, not the window, remembering what was told, so a restart or a second window does not tell it again. Not built: no web test follows the watch and review timelines below, '
        '“thread open” is not looked at (the web looks at the window’s focus only), Crew raises no in-app toast, and an item that was already waiting when Orbyn starts and was never told is told on the first read, so it is news. Those parts carry the Planned pill, and the rule lines below say what the web does.'
        + _PL_INTRO175 + ' The rule for when a card is raised, drawn as four timelines (not a screen): a bell and a solid outline mark a moment that raises one card, a dashed outline an update inside the same wait that raises none, a plain outline a state that ends a wait. '
        'The question is told once when it first needs you, not again at 14:30, and told again at 15:05 because it was answered and a new question came; the watch repeats that, the review that goes overdue is the same wait and raises nothing, and a question that arrives while Orbyn is in front raises no card and counts as told. '
        'One more rule, ruled in pass 151, is a line under “The rule”: items claimed within 10 seconds of each other become ONE grouped card when there are 3 or more (kc10-notify-grouped), and show their own cards when there are one or two. The sample hours are examples.'
        + _SAMPLE175 + _SOURCE175 + ' App read: ' + _PL_TAIL175[len(' App read at origin/main ' + _SHA175 + ': '):])
    _s = _OLD175['kc10-notify-what-notifies'][4]
    _s = _sub175(_s, 'A question while you are looking at its thread', 'A question while Orbyn is in front', 2)
    _s = _sub175(_s, '14:50 · Orbyn in front, thread open', '14:50 · Orbyn in front')
    _s = _sub175(_s, '<li>When Orbyn is in front and the item’s thread is open, no card and no toast: you are looking at it, and it counts as told.</li>',
                 '<li>When Orbyn is in front, no card is raised, and the item still counts as told. The web looks at the window’s focus, not at which thread is open.</li>')
    _s = _sub175(_s, '<li>An item already waiting when Orbyn starts is not news. The told items are kept on this device, so a restart does not tell them again (open question for Engineering 3: where).</li>',
                 '<li>An item the service has already told is not told again, after a restart or in another window: the service keeps the told items in its own database, with the wait’s time. An item that waits and was never told is told on the first read after Orbyn starts.</li>')
    _s = _sub175(_s, '<li>With Orbyn in front the person gets the in-app toast (In-app notifications); the system card only goes when it is in the background, Thread notifications is on and the permission is granted.</li>',
                 '<li>The system card only goes when Orbyn is in the background, Thread notifications is on and the permission is granted. Crew raises no in-app toast.</li>')
    _PILL_NEW_WN175 = ('<span class="cwpv" title="Planned in part: no web test follows the watch and review timelines, thread open is not looked at, and Crew raises no in-app toast" '
                       'style="margin-left:8px;flex:none;white-space:nowrap">Planned</span>')
    _PILL_OLD_WN175 = '<span class="cwpv" title="Planned: not built in the beta" style="margin-left:8px;flex:none;white-space:nowrap">Planned</span>'
    _s = _sub175(_s, _PILL_OLD_WN175, _PILL_NEW_WN175)
    _STAGE175['kc10-notify-what-notifies'] = _s

    # ------------------------------------------------------------------ the settings frames: captions only
    _SET_FIRST175 = ('this Settings › Crew row and its status line. No screen draws the “Device notifications” row: crewNotifications is a saved preference (on by default, web/src/product/state/ui/defaults.ts) that no Settings screen sets, '
                     'and nothing draws a status line about the permission or Thread notifications; GeneralSection.tsx only asks for the permission. Nothing in it is Beta.')
    _SET_NOTE175 = (' Pass 175: the row’s sentence lists “a command to approve”, which no needs-you kind produces (kc10-notify-approval), and where it says Crew items show “as toasts in the app” the web raises no Crew toast; '
                    'the words in the picture are kept as designed, for the owner of the row to settle.')
    for _i in _SETTINGS175[:-1]:
        _old = _OLD175[_i][3]
        _head = 'Planned, not built: Crew device notifications. Planned in the web: nothing under web/ or desktop/ calls POST /api/crew/needs-you/notify'
        assert _old.startswith(_head), ('pass175: old opening', _i)
        a = _old.index('and to reuse those gates and that click. ') + len('and to reuse those gates and that click. ')
        b = _old.index(' Sample data:')
        _seg = _old[a:b]
        if _i == 'kc10-notify-settings-system-off':
            _seg = _sub175(_seg, 'This is the first state a new person sees, because Thread notifications is off by default (defaults.ts), so the row must not look as if it works when it cannot.',
                           'This is the first state a new person sees, because Thread notifications is off by default (defaults.ts), so the row must not look as if it works when it cannot (the web still raises no card in this state: notify.test.tsx ' + _T_OFF175 + ').')
        if _i == 'kc10-notify-settings-denied':
            _seg = _sub175(_seg, 'The permission was denied by the computer (the web Notification permission reads “denied”)',
                           'The permission was denied by the computer (the web Notification permission reads “denied”; the web raises no card then and still tells the service: notify.test.tsx ' + _T_DENIED175 + ')')
        _CAP175[_i] = 'Planned, not built: ' + _SET_FIRST175 + _PL_INTRO175 + ' ' + _seg + _SET_NOTE175 + _SAMPLE175 + _SOURCE175 + ' App read: ' + _PL_TAIL175[len(' App read at origin/main ' + _SHA175 + ': '):] \
            + ' The web’s settings sources: web/src/features/settings/sections/GeneralSection.tsx (Thread notifications: Off, Notifications, Sound, Both, and In-app notifications; the permission is requested when the person picks Notifications or Both; nothing draws a blocked state), and web/src/features/crew/settings/crew.tsx (the Daily digest and Digest notification rows, both static).'
    # the 174 caption: keep its own sentences, only the clause about the siblings and the mark change
    _old = _OLD175['kc10-notify-settings-not-asked'][3]
    _cl = ('this caption supersedes the older “nothing under web/ calls it” sentence of the sibling '
           'kc10-notify-settings-* frames, which pass 174 does not change.')
    _c = _sub175(_old, _cl, 'the sibling kc10-notify-settings-* frames were re-judged the same way in pass 175.')
    _CAP175['kc10-notify-settings-not-asked'] = _c + _SET_NOTE175 + ' ' + _MARK175

    # ------------------------------------------------------------------ titles
    _TITLE175 = {}
    for _i in _BETA175:
        t = _OLD175[_i][2]
        assert t.endswith(' (Planned)'), ('pass175: title suffix', _i)
        _TITLE175[_i] = t[:-len(' (Planned)')]

    # ------------------------------------------------------------------ apply
    class _Bal175(__import__('html.parser', fromlist=['HTMLParser']).HTMLParser):
        VOID = {'br', 'img', 'input', 'meta', 'link', 'hr', 'use', 'path', 'circle', 'rect', 'line', 'polyline', 'polygon', 'ellipse'}

        def __init__(self):
            super().__init__()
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

    for _i in _ALL175:
        _k = _find175(_i)
        _g, _id, _t, _c, _st = SECTIONS[_k]
        assert _id == _i
        _c2 = _CAP175[_i]
        _check_text175(_i, _c2)
        _t2 = _TITLE175.get(_i, _t)
        _st2 = _STAGE175.get(_i, _st)
        if _i not in _STAGE175:
            assert _st2 == _st, ('pass175: caption-only frame changed its stage', _i)
        else:
            assert _st2 != _st, ('pass175: a picture frame did not change', _i)
            bal = _Bal175()
            bal.feed(_st2)
            assert bal.bad == 0 and not bal.stack, ('pass175: unbalanced stage', _i)
            assert _st2.count('<div') == _st2.count('</div>') and _st2.count('<span') == _st2.count('</span>'), ('pass175: counts', _i)
        if _i in _BETA175:
            assert _c2.startswith('Beta: built in the web and tested'), ('pass175: Beta start', _i)
            assert '(Planned)' not in _t2 and 'Planned</span>' not in _st2, ('pass175: a Beta frame still says Planned', _i)
        else:
            assert _c2.startswith('Planned'), ('pass175: Planned start', _i)
            assert '(Planned)' in _t2, ('pass175: a Planned frame lost its suffix', _i)
        SECTIONS[_k] = (_g, _id, _t2, _c2, _st2)

    # ids stable, nothing added or removed, no other section changed
    assert len(SECTIONS) == len(_PRE175), ('pass175: count', len(SECTIONS), len(_PRE175))
    assert [s[1] for s in SECTIONS] == _IDS175, 'pass175: ids or order changed'
    for _new in SECTIONS:
        _old = _OLD175[_new[1]]
        assert _new[0] == _old[0], ('pass175: group changed', _new[1])
        if _new[1] not in _ALL175:
            assert _new == _old, ('pass175: another section changed', _new[1])
    assert len(_BETA175) == 8 and len(_ALL175) == 19 and len(set(_ALL175)) == 19
    print('crew pass 175: kc10-notify-* re-judged: %d Beta, %d Planned (%d pictures changed, %d caption-only); %d screens, ids stable, nothing removed'
          % (len(_BETA175), len(_ALL175) - len(_BETA175), len(_STAGE175), len(_ALL175) - len(_STAGE175), len(SECTIONS)))
