"""Crew pass 164: kc2 captions brought to the built app, and one wrong claim removed.
Executed by crew.py (exec in its namespace, LAST, after pass 163). Changes only text in kc2 frames; ids, order and count are stable (no frame is removed).

1. kc2-close-lead-could-not-stop-board said the stuck task is "a cancelled, final card". Not backed: crates/orbyn-core/src/crew/tests/close_lead.rs
   a_task_that_cannot_be_stopped_is_named_and_the_others_and_the_thread_still_close asserts a failed stop keeps the state (running). Caption now says it keeps
   the task's state (pass 163's wording on kc2-close-lead-could-not-stop). Its sentence about how it differs from kc2-close-lead-could-not-stop was stale since
   pass 163 (the two pictures are byte-equal); both frames now say they show the same card, the second keyed to the Board view. Pictures unchanged.
2. Seven kc2 settle/archive frames (confirm, confirm-many, progress, result, result-failed, confirm-narrow, archive-lead-confirm) still said "Planned, not built:
   settling or archiving a lead thread cancels its tasks" and drew a Planned pill (the dialog's title row, the toast). It is built (closeLead.ts, CloseLeadDialog.tsx,
   threadActions.ts, crates/orbyn-core/src/crew/close_lead.rs, tests closeLead.test.tsx and tests/close_lead.rs, app origin/main 47c99b19e). kc2-close-lead-confirm-none
   said the same in its caption (it draws no pill). All eight captions are rewritten as built with tests named; the seven pills are removed (the only picture change,
   asserted below). Dropped as absolutes no named test backs: "never restarts" (kept only as the quoted dialog line, with a note that no test asserts it),
   "no task transfer today", "Today Settle and Archive only change the thread", "a task that is cancelled but whose worker could not be stopped counts as failed"
   (the service test says a failed stop keeps the state), "shows even with Archive confirmation off" (not asserted for Archive), "(off by default)".
   result-failed also says the app draws its toast as one run of text; the picture's two lines and underlined name are a layout choice.
3. watch-passing and watch-failing: neither draws "Open the run". The only watch frame that does is watch-failing-template; its caption already says the button is
   Planned (run route #1354) and that the app returns to the list. At origin/main WatchPanel.tsx labels that button "Open the run" and Background.tsx onOpenRun
   only closes the page (setOpenWatch(null)); no "Back to the list" string exists in web/src/features/crew. No change made (see audit note).

App read only through `git show origin/main:<path>` on repo/orbyn-engineering (origin/main 47c99b19e; HEAD never moved).
Asserts: every section is found once; every replacement matches once; the seven pictures differ from before only by the removed pill; the other sections are
equal before and after; ids, order and count are stable; no picture keeps a Planned pill that is not drawn by another frame's rule; pictures are tag-balanced.
Idempotent: a second exec finds the new caption and does nothing. Alone: python3 kit/fix_crew_pass_164.py
"""
import os as _os
from html.parser import HTMLParser as _HP164

if 'SECTIONS' not in globals():
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_C164 = 'closeLead.test.tsx'
_R164 = 'crates/orbyn-core/src/crew/tests/close_lead.rs'
_STUCK164 = 'a_task_that_cannot_be_stopped_is_named_and_the_others_and_the_thread_still_close'
_MARK164 = 'Built and merged (read at origin/main 47c99b19e). Settling or archiving a lead thread'

_PREFIX164 = (
    _MARK164 + ' that started live Crew work asks first, then cancels each of those tasks one by one through the person’s existing cancel and answers once with '
    '{closed: [ids], failed: [ids]}, ids only (web/src/features/crew/lead/closeLead.ts and CloseLeadDialog.tsx, web/src/features/workspace/sidebar/threadActions.ts, '
    'crates/orbyn-core/src/crew/close_lead.rs; tests ' + _C164 + ' and ' + _R164 + '). Only the non-final tasks whose lead is this thread are tried: another thread’s task and an ended one are left alone '
    '(closing_a_lead_cancels_the_live_tasks_it_leads_and_leaves_the_rest). A task that could not be stopped is named in failed and keeps its state, and the thread still closes (' + _STUCK164 + '). '
)
_TAIL164 = (
    'App read at origin/main 47c99b19e: web/src/features/crew/lead/closeLead.ts, CloseLeadDialog.tsx and ' + _C164 + ', web/src/features/workspace/sidebar/threadActions.ts '
    '(settleThreads, archiveThreads, toastClosed), web/src/features/thread/ThreadHeaderMenu.tsx (Settle, Archive, Delete thread; the Archive item is disabled while the thread has an active run), '
    'crates/orbyn-core/src/crew/close_lead.rs with its tests, and, as read in pass 144 and not read again, web/src/ui/Dialog.tsx (ConfirmDialog: Cancel first, busy blocks Escape), '
    'web/src/product/ui/Toasts.tsx and crates/orbyn-core/src/crew/cancel.rs (a person’s cancel: “The task was not cancelled. Try again.” and “The task is cancelled, but its worker could not be stopped. Try again.” are its two failures, an ended task answers TaskEnded). '
    'Rulings applied in pass 144; caption brought to the built app in pass 164.'
)

_PRE_PLAN164 = 'Planned, not built: settling or archiving a lead thread cancels its tasks.'
_MID_FROM164 = 'written once. '

# per frame: list of (old, new) replacements on the middle part
_EDITS164 = {
    'kc2-close-lead-confirm': [
        ('and only when the thread has at least one live task it started, even with Settings › General “Archive confirmation” off: cancelling work is the reason. ',
         'and only when the thread has at least one live task it started (' + _C164 + ' “keeps the old path when the live route answers 404”). Settle’s dialog shows with Archive confirmation off (that test file sets it off); '
         'with it on, Archive’s dialog replaces the old prompt (“uses the archive words and skips the old confirm when live tasks exist”); Archive with it off is not asserted by a test. '
         'Asserted words: the title, the paragraph, “Will be cancelled (3)”, one task name and the state “needs person”, the button and Cancel having focus (“asks with the exact words, focuses Cancel, and sends nothing when Cancel is pressed”). '),
        ('No Undo is drawn: a cancelled task cannot be un-cancelled, so Undo would bring back the thread and not the work. A cancel is final: the task is never restarted. ',
         'No Undo is left (“cancels on confirm, patches the thread, says how many, and leaves no Undo”): an Undo would bring back the thread and not the cancelled work. '
         'The last muted line, “A cancelled task is final. It is never restarted; new work needs a new brief.”, is the dialog’s own copy (CloseLeadDialog.tsx); no test asserts it. '),
    ],
    'kc2-close-lead-confirm-many': [
        ('so the person sees the real number before pressing. ',
         'so the person sees the real number before pressing (' + _C164 + ' “shows five task rows and counts the rest in one line”). '),
        ('Only tasks whose lead is this thread are counted; ',
         'Only the live tasks whose lead is this thread are counted (the_live_read_is_exactly_what_the_close_tries); '),
    ],
    'kc2-close-lead-confirm-none': [
        ('Settle has no prompt today (threadActions.ts settleThreads patches the thread and shows its Undo toast), so it settles at once; Archive asks only when Settings › General “Archive confirmation” is on (off by default), with the browser’s own prompt “Archive this thread?”, drawn here as the system draws it (the app calls window.confirm). '
         'The rule is the live-task count alone: a lead with live tasks always gets the new dialog, also when Archive confirmation is off, because cancelling work is the reason. A passed, failed or cancelled task is not cancelled again. ',
         'With no live task the thread settles at once and the usual “Settled” Undo toast follows (' + _C164 + ' “keeps the old path when the live route answers 404”; the test uses a 404 read, and an empty list takes the same branch in closeLead.ts, which no test asserts). '
         'Archive asks only when Settings › General “Archive confirmation” is on, with the browser’s own prompt “Archive this thread?”, drawn here as the system draws it (the app calls window.confirm; “still asks the old archive confirm when there are no live tasks”). '
         'A task that has ended is skipped, not cancelled again (closing_a_lead_cancels_the_live_tasks_it_leads_and_leaves_the_rest, “a final task is skipped”). '),
    ],
    'kc2-close-lead-progress': [
        ('There is no per-task progress and no bar: the cancels run one after another, each its own audited cancel, and the service answers once with the lists. ',
         'The line is the dialog’s own copy (“Cancelling 3 tasks, one by one. The answer comes when every task has been tried.”, CloseLeadDialog.tsx); no test asserts this busy state. '
         'There is no per-task progress and no bar: the cancels run one after another, each its own audited cancel (' + _R164 + ' asserts one audit row per task, with the reason “The lead thread was closed.”), and the service answers once with the lists. '),
    ],
    'kc2-close-lead-result': [
        ('(each worker confirmed stopped)', '(every cancel went through)'),
        ('(as Settle does today)', '(as a plain Settle does, threadActions.ts)'),
        ('No Undo is drawn: a cancelled task cannot be un-cancelled, so Undo would bring back the thread and not the work. The toast is the app’s toast (check icon, one line of text, no action). ',
         'No Undo is left: an Undo would bring back the thread and not the cancelled work. ' + _C164 + ' “cancels on confirm, patches the thread, says how many, and leaves no Undo” asserts the toast text, its done kind, the one POST to the lead’s close route and that no Undo notice waits; '
         'the check icon and the missing action are drawn, not asserted. '),
    ],
    'kc2-close-lead-result-failed': [
        ('The answer lists `closed` and `failed`: “Thread settled. 2 tasks cancelled. 1 could not be stopped: &lt;task title&gt;” with the plain reason under it. The thread still settles when a task fails to cancel, as ruled. '
         'The failed task is not hidden: it stays on the Crew board as “Could not stop” with a “Stop again” action and has a Needs you row (kc2-close-lead-could-not-stop); the toast’s “Open task” goes to it. '
         '“Cancelled but its worker could not be stopped” counts as failed, as does a cancel that did not go through. Failure is red only on the icon. The toast goes away on its own; the board and Needs you keep the task. ',
         'The answer lists `closed` and `failed`. The app’s toast reads “Thread settled. 2 tasks cancelled. 1 could not be stopped: &lt;task name&gt;. Its worker may still be running. Stop it again from the Crew board.” with the action Open task and the failed kind '
         '(' + _C164 + ' “says a failed task could not be stopped, with a way to open it”, which also asserts that Open task goes to #/crew/flow/task/&lt;id&gt;). The app draws that as one run of text; this picture breaks it over two lines and underlines the task name, a layout choice the app does not make. '
         'The toast stays 12 seconds (threadActions.ts; no test asserts it). The thread still settles when a task could not be stopped, as ruled (' + _STUCK164 + ': “the thread closed whatever the close said”). '
         'The failed task is not hidden and is not marked cancelled: it keeps the state it had (that test asserts running), stays on the Crew board as “Could not stop” with a “Stop again” action and has a Needs you row (kc2-close-lead-could-not-stop and kc2-close-lead-could-not-stop-board); '
         'a stop that goes through later ends it, as “Stop again” does in the same test. Any refusal other than the task having already ended is listed in failed (close_lead.rs). Failure is red only on the icon. The toast goes away on its own; the board and Needs you keep the task. '),
    ],
    'kc2-close-lead-confirm-narrow': [
        ('the list, the muted line about files, the final-cancel line and both actions stay inside the dialog.',
         'the list, the muted line about files, the muted line “A cancelled task is final…” (the dialog’s own copy, not asserted by a test) and both actions stay inside the dialog.'),
    ],
    'kc2-archive-lead-confirm': [
        ('It shows even with Archive confirmation off, because cancelling work is the reason. Archive is off today while the thread has an active run, so the dialog is reached when the lead is idle and its workers are not. ',
         'With Archive confirmation on it replaces the browser prompt (' + _C164 + ' “uses the archive words and skips the old confirm when live tasks exist”, which asserts the title, the paragraph, the button and the toast “Thread archived. 3 tasks cancelled.”); with it off the dialog is not asserted by a test. '
         'The Archive item is disabled while the thread has an active run (ThreadHeaderMenu.tsx), so the dialog is reached when the lead is idle and its workers are not. '),
    ],
}
_PILL164 = '<span class="cwpv" title="Planned: not built in the beta" style="margin-left:0;flex:none;white-space:nowrap">Planned</span>'
_PILLED164 = ['kc2-close-lead-confirm', 'kc2-close-lead-confirm-many', 'kc2-close-lead-progress', 'kc2-close-lead-result', 'kc2-close-lead-result-failed',
              'kc2-close-lead-confirm-narrow', 'kc2-archive-lead-confirm']
_BOARD164 = 'kc2-close-lead-could-not-stop-board'
_STOP164 = 'kc2-close-lead-could-not-stop'
_SAME164 = 'This frame and ' + _BOARD164 + ' show the same card and the same row, byte for byte; the second is keyed to the Board view and this one adds the settle that leads to it.'

_PRE164 = list(SECTIONS)
_ids164 = [s[1] for s in SECTIONS]
_first164 = SECTIONS[_ids164.index('kc2-close-lead-confirm')][3]
if _first164.startswith(_MARK164):
    print('crew pass 164: already applied, nothing to do')
else:
    class _Bal164(_HP164):
        VOID = {'br', 'img', 'input', 'meta', 'link', 'hr', 'use', 'path', 'circle', 'rect', 'line', 'polyline', 'polygon', 'ellipse', 'source'}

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

    def _once164(s, old, new):
        assert s.count(old) == 1, ('pass164: replacement matched', s.count(old), old[:70])
        return s.replace(old, new)

    def _find164(i):
        hits = [k for k, s in enumerate(SECTIONS) if s[1] == i]
        assert len(hits) == 1, ('pass164: frame not found once', i, len(hits))
        return hits[0]

    changed164 = []
    for _id, _edits in _EDITS164.items():
        k = _find164(_id)
        g, i, t, c, p = SECTIONS[k]
        assert c.startswith(_PRE_PLAN164), ('pass164: caption not the planned one', _id)
        a = c.index(_MID_FROM164) + len(_MID_FROM164)
        b = c.index('Sample data:')
        mid = c[a:b]
        for old, new in _edits:
            mid = _once164(mid, old, new)
        mid = mid.replace('A cancel is final: the task is never restarted. ', '')
        tail = c[b:]
        j = tail.index('App read:')
        tail = tail[:j] + _TAIL164
        c2 = _PREFIX164 + mid + tail
        p2 = p
        if _id in _PILLED164:
            p2 = _once164(p, _PILL164, '')
        assert 'Planned' not in p2, ('pass164: Planned left in picture', _id)
        for w in ['Planned, not built', 'no task transfer', 'Today Settle', 'only change the thread', 'counts as failed', 'settles at once; Archive asks only', 'off by default', 'never restarts']:
            assert w not in c2, ('pass164: stale phrase', _id, w)
        assert '<' not in c2 and '>' not in c2.replace('&gt;', ''), ('pass164: raw angle bracket in caption', _id)
        bal = _Bal164()
        bal.feed(p2)
        assert bal.bad == 0 and not bal.stack, ('pass164: unbalanced', _id)
        SECTIONS[k] = (g, i, t, c2, p2)
        changed164.append(_id)

    # kc2-close-lead-confirm-none draws no pill: its picture stays equal (asserted below with the rest).
    kb = _find164(_BOARD164)
    g, i, t, c, p = SECTIONS[kb]
    c = _once164(c, 'is a cancelled, final card in the Board’s Needs you column, on the Needs you amber ground.',
                 'is a card in the Board’s Needs you column that keeps the state it had, on the Needs you amber ground (a failed stop keeps the task’s state: ' + _R164 + ' ' + _STUCK164 + ' asserts running).')
    c = _once164(c, 'Where this frame and kc2-close-lead-could-not-stop differ (that frame draws the earlier design words, “Its worker may still be running.”, a locked-files line and a “cancelled when the lead was settled” note), this frame is the app’s. ',
                 'This frame and ' + _STOP164 + ' show the same card and the same row, byte for byte; this one is keyed to the Board view and the other adds the settle that leads to it. ')
    for w in ['cancelled, final', 'differ (that frame']:
        assert w not in c, ('pass164: board stale', w)
    SECTIONS[kb] = (g, i, t, c, p)
    changed164.append(_BOARD164)

    ks = _find164(_STOP164)
    g, i, t, c, p = SECTIONS[ks]
    c = _once164(c, 'The picture is the one in kc2-close-lead-could-not-stop-board; this frame adds the settle that leads to it. ',
                 'This frame and ' + _BOARD164 + ' show the same card and the same row, byte for byte; the second is keyed to the Board view and this one adds the settle that leads to it. ')
    SECTIONS[ks] = (g, i, t, c, p)
    changed164.append(_STOP164)

    _bs164 = SECTIONS[kb][4]
    assert SECTIONS[ks][4] == _bs164, 'pass164: the two could-not-stop pictures differ'

    # whole-page checks
    assert len(SECTIONS) == len(_PRE164), 'pass164: count changed'
    assert [s[1] for s in SECTIONS] == [s[1] for s in _PRE164], 'pass164: ids or order changed'
    assert len(changed164) == 10 and len(set(changed164)) == 10
    for k, (new, old) in enumerate(zip(SECTIONS, _PRE164)):
        if new[1] in changed164:
            assert new[0] == old[0] and new[2] == old[2], ('pass164: group or title changed', new[1])
            if new[1] in _PILLED164:
                assert new[4] == old[4].replace(_PILL164, ''), ('pass164: picture differs by more than the pill', new[1])
            else:
                assert new[4] == old[4], ('pass164: picture changed', new[1])
        else:
            assert new == old, ('pass164: another section changed', new[1])
    print('crew pass 164: changed %d sections (%s; captions on all, pills removed in %d pictures), added 0; screens %d' % (len(changed164), ', '.join(changed164), len(_PILLED164), len(SECTIONS)))
