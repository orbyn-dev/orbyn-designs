"""Crew, KC2 "Closing the lead closes its workers" (docs/crew.md "Kiro Crew features" row KC2, docs/parity.md row M22; plan: harness-crew/crew-kiro-gaps.md).
Ideas only from Kiro Crew's docs (Apache-2.0); nothing copied. All frames are Planned: closing or archiving a thread changes only the thread today and never touches a Crew task.
App read only through `git show origin/main:<path>` on repo/orbyn-engineering; every file named in a caption is a path in that tree.

Executed by crew.py (exec in its namespace, after the other Crew scripts), so it APPENDS nine sections to SECTIONS in the new group below. Idempotent: crew.py rebuilds the page from its sources on every run;
frames already in SECTIONS are not added twice; every replacement asserts the text it replaces and how often it occurs; no existing section is changed (asserted). Alone: python3 kit/fix_crew_kc2_close_lead.py
Every frame is cut from the markup of frames that already exist (kc4-low-disk-lead-thread for the shell and the thread, the thread-delete dialog's .scrim/.dlg, the app's .toast), so classes and words are theirs.
"""
import os as _os
import re as _re

if 'SECTIONS' not in globals():
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_K_GROUP = '33. Closing a lead thread'
_K_BEFORE = list(SECTIONS)


def _k_html(i):
    for _s in SECTIONS:
        if _s[1] == i:
            return _s[4]
    raise AssertionError(('kc2: no section', i))


def _k_sub(s, old, new, count=1):
    assert s.count(old) == count, ('kc2 replace', s.count(old), count, old[:100])
    return s.replace(old, new)


_APP = 'web/src/features/workspace/sidebar/'
_SRC = ('Source: Kiro Crew docs, reviewed for ideas, nothing copied; plan row KC2 (docs/crew.md “Kiro Crew features”) and parity row M22 (docs/parity.md). '
        'App read: ' + _APP + 'threadActions.ts (settleThreads and archiveThreads only patch the thread and push an Undo toast; Archive asks only when Settings › General “Archive confirmation” is on, with a browser prompt “Archive this thread?”), '
        'web/src/features/thread/ThreadHeaderMenu.tsx (Settle, Archive, Delete thread; Archive is off while the thread has an active run; the delete confirm is the shared ConfirmDialog with a danger button), web/src/ui/Dialog.tsx (ConfirmDialog: Cancel first, busy blocks Escape), '
        'web/src/product/ui/Toasts.tsx (the toast: an icon, one line of text, an optional action), and crates/orbyn-core/src/crew/cancel.rs (a person’s cancel: one task at a time, “The task was not cancelled. Try again.” and “The task is cancelled, but its worker could not be stopped. Try again.” are its two failures, an ended task answers TaskEnded).')
_PLANNED = ('Planned, not built: closing a lead thread cancels its tasks. Today Settle and Archive only change the thread and no code reads the Crew tasks the lead started. '
            'The feature is meant to run the person’s existing cancel for each live task the thread started, one by one, and to answer with what closed and what failed; a worker handed to another lead or thread is meant to stay open. ')
_NOTE = ' Sample data: thread, task and engine names and counts are examples.'
_PL = '<span class="cwpv" title="Planned: not built in the beta" style="margin-left:0;flex:none;white-space:nowrap">Planned</span>'

_T1 = 'Rename returnTo to next in the session code'
_T2 = 'Use next in the auth redirect when it points inside the app'
_T3 = 'Add tests for the redirect, including //evil.com'
_T4 = 'Update the login docs for the new redirect rule'
_T5 = 'Which target wins when both next and returnTo are set?'
_P_ROUTED = '<span class="st neutral"><i class="sd"></i>Routed</span>'
_P_QUEUED = '<span class="st neutral"><i class="sd"></i>Queued</span>'
_P_RUN = '<span class="st info"><i class="spin" aria-label="Working"></i>Running</span>'
_P_VER = '<span class="st info"><i class="spin" aria-label="Working"></i>Verifying</span>'
_P_NEED = '<span class="st warn"><i class="sd"></i>Needs you</span>'
_P_PASS = '<span class="st ok"><i class="sd"></i>Passed</span>'
_LIVE = [(_T1, _P_ROUTED), (_T2, _P_RUN), (_T3, _P_VER)]
_MANY = [(_T1, _P_ROUTED), (_T2, _P_RUN), (_T3, _P_VER), (_T4, _P_QUEUED), (_T5, _P_NEED)]
_LEAD = 'Fix login redirect'


def _row(title, pill, sub=None, first=False):
    bt = '' if first else 'border-top:1px solid var(--line2);'
    s = '<span style="display:block;color:var(--t3);font-size:12px;margin-top:2px">' + sub + '</span>' if sub else ''
    return ('<div role="listitem" style="display:flex;align-items:center;flex-wrap:wrap;gap:4px 10px;padding:7px 10px;' + bt + '">'
            '<span style="flex:1 1 220px;min-width:0;color:var(--t1);font-size:13px;line-height:1.4;overflow-wrap:anywhere">' + title + s + '</span>' + pill + '</div>')


def _list(label, rows, more=None):
    inner = ''.join(_row(t, p, sub, i == 0) for i, (t, p, sub) in enumerate(rows))
    if more:
        inner += '<div role="listitem" style="padding:7px 10px;border-top:1px solid var(--line2);color:var(--t3);font-size:12.5px">' + more + '</div>'
    return ('<div style="display:flex;flex-direction:column;gap:5px"><span style="color:var(--t2);font-size:12px;font-weight:500">' + label + '</span>'
            '<div role="list" aria-label="' + label + '" style="border:1px solid var(--line2);border-radius:10px">' + inner + '</div></div>')


def _dialog(verb, n, cancel_rows, *, more=None, stay=None, more_stay=None, busy=False, width='min(480px,calc(100% - 32px))'):
    """The confirm for a lead thread with live tasks. verb: Close or Archive. n: live tasks that will be cancelled (all of them, also the ones not listed)."""
    tasks = '%d task%s' % (n, '' if n == 1 else 's')
    verbing = 'Closing' if verb == 'Close' else 'Archiving'
    if stay:
        total = n + len(stay) + (more_stay or 0)
        intro = ('It started %d tasks that are still live: %d are its own and %d were handed to another thread. %s the thread cancels its own %d: each worker is stopped and the task ends as cancelled. Work already merged stays.'
                 % (total, n, total - n, verbing, n))
    else:
        intro = ('It started %s that %s still live. %s the thread cancels each one: its worker is stopped and the task ends as cancelled. Work already merged stays.'
                 % (('%d tasks' % n) if n != 1 else '1 task', 'are' if n != 1 else 'is', verbing))
    body = ('<p>' + intro + '</p>'
            + _list('Will be cancelled (%d)' % n, [(t, p, None) for t, p in cancel_rows], more)
            + ('<p style="font-size:12px">Not cancelled here: handed to another lead or thread, which now owns them.</p>'
               + _list('Will stay open (%d)' % (len(stay) + (more_stay or 0)), [(t, p, 'With “' + w + '”') for t, p, w in stay],
                       ('and %d more' % more_stay) if more_stay else None) if stay else '')
            + '<p style="font-size:12px">A cancelled task is not restarted if the thread is reopened.</p>')
    label = '%s and cancel %s' % (verb, tasks)
    if busy:
        keep = '<span class="ghost" aria-disabled="true" style="opacity:.5">Keep open</span>'
        act = '<span class="danger" role="button" aria-busy="true"><i class="spin" aria-label="Working" style="border-color:rgba(255,255,255,.45);border-top-color:#fff"></i>' + label + '</span>'
    else:
        keep = '<span class="ghost" style="outline:2px solid var(--t1);outline-offset:2px">Keep open</span>'
        act = '<span class="danger" role="button">' + label + '</span>'
    title = '%s “%s”?' % (verb, _LEAD)
    return ('<div class="scrim"><div class="dlg" role="dialog" aria-modal="true" aria-label="' + title + '" style="width:' + width + ';gap:10px">'
            '<div class="dhdx"><h4>' + title + '</h4>' + _PL + '</div>' + body
            + ('<p role="status" style="font-size:12px;color:var(--t2)">Cancelling ' + tasks + '. The answer comes when every task has been tried.</p>' if busy else '')
            + '<div class="acts">' + keep + act + '</div></div></div>')


def _step(t):
    return '<div class="step"><svg class="ic sm" style="color:var(--green)" aria-hidden="true"><use href="#i-check"/></svg><span class="t2">Start task: ' + t + '</span></div>'


def _base(*, ended=False, narrow=False, next_thread=False, many=False):
    h = _k_html('kc4-low-disk-lead-thread')
    a = h.index('<div class="tl">')
    b = h.index('<div class="ecomp">')
    if next_thread:
        tl = ('<div class="tl"><div class="col"><div class="you">Make the project icon picker work with the keyboard.</div>'
              '<div class="say">The arrow keys now move through the grid and Enter picks the icon. I added a test for both.</div></div></div>')
        h = h[:a] + tl + h[b:]
        h = _k_sub(h, '<h3>Fix login redirect</h3>', '<h3>Project icon picker</h3>')
        h = _k_sub(h, 'fix/login</span>', 'feat/icon-picker</span>')
    else:
        if ended:
            say2 = 'All three tasks passed. The branch is ready for you to look at.'
        elif many:
            say2 = 'Twelve tasks are running. I will tell you when they pass.'
        else:
            say2 = 'Three tasks are running. I will tell you when they pass.'
        tl = ('<div class="tl"><div class="col"><div class="you">Rename returnTo to next in the session code, use next in the auth redirect, and add tests for it.</div>'
              '<div class="say">I will hand the rename and the tests to workers and keep the redirect for myself.</div>'
              '<div class="steps">' + _step(_T1) + _step(_T2) + _step(_T3) + '</div><div class="say">' + say2 + '</div></div></div>')
        h = h[:a] + tl + h[b:]
        h = _k_sub(h, '<span class="status"><span class="dot amber"></span>Waiting for you</span>', '')
    if next_thread:
        # the lead thread has gone to the settled shelf: the next row opens
        h = _k_sub(h, '<div class="nav sub on"><span class="nm">Fix login redirect</span><span class="n"><svg class="ic sm" aria-hidden="true"><use href="#i-flow"/></svg> <span class="dot amber"></span></span></div>', '')
        h = _k_sub(h, '<div class="nav sub"><span class="nm">Project icon picker</span>', '<div class="nav sub on"><span class="nm">Project icon picker</span>')
        h = _k_sub(h, '<span class="n amber">2</span><span class="pa" role="button" aria-label="New thread in orbyn-engineering"', '<span class="n amber">1</span><span class="pa" role="button" aria-label="New thread in orbyn-engineering"')
    if narrow:
        s0 = h.index('<aside class="side">')
        s1 = h.index('</aside>', s0) + len('</aside>')
        h = h[:s0] + h[s1:]
        h = _k_sub(h, '<div class="ebody" style="grid-template-columns:224px minmax(0,1fr)">', '<div class="ebody" style="grid-template-columns:minmax(0,1fr)">')
        h = _k_sub(h, 'aria-label="Hide sidebar"', 'aria-label="Show sidebar"')
        h = _k_sub(h, '<div class="app uni has-side" style="">', '<div class="app uni has-side collapsed" style="width:640px;height:700px">')
    return h


def _with(h, tail):
    """Adds `tail` as the last child of the .app (a scrim or a toast)."""
    i = h.rindex('</main></div>')
    j = h.index('</div>', i + len('</main></div>'))
    return h[:j] + tail + h[j:]


def _toast(inner, action=None, kind='done', width='min(440px,calc(100% - 36px))'):
    icon = ('<svg class="ic sm" style="color:var(--green)" aria-hidden="true"><use href="#i-check"/></svg>' if kind == 'done'
            else '<svg class="ic sm" style="color:var(--red)" aria-hidden="true"><use href="#i-x"/></svg>')
    act = '<span class="ta"><span class="ghost sm" role="button">' + action + '</span></span>' if action else ''
    return ('<div class="toast" role="status" style="right:18px;bottom:116px;max-width:' + width + ';align-items:flex-start">' + _PL + icon
            + '<span style="min-width:0;line-height:1.45;overflow-wrap:anywhere">' + inner + '</span>' + act + '</div>')


_FRAMES = []


def _fr(id_, title, desc, html):
    assert html.count('<div') == html.count('</div>'), ('kc2 div balance', id_)
    assert html.count('<span') == html.count('</span>'), ('kc2 span balance', id_)
    assert id_.startswith('kc2-close-lead-') or id_ == 'kc2-archive-lead-confirm', id_
    _FRAMES.append((_K_GROUP, id_, title, _PLANNED + desc + _NOTE + ' ' + _SRC, html))


_REACH = ('It opens from Settle or Archive, in the thread header’s menu and in a sidebar row’s menu alike, and only when the thread has at least one live task it started; ')

# 1. the confirm, three live tasks
_fr('kc2-close-lead-confirm', 'Closing a lead thread: the confirm, three live tasks',
    'The confirm that comes before the thread is closed, drawn in the dialog the app uses for a thread (the delete confirm): the question, one paragraph of what happens, and the tasks it will cancel, each with its state, '
    'then Keep open (it has focus, so one keystroke does not cancel work) and the red “Close and cancel 3 tasks”. The paragraph says what the service’s cancel does in its own words (the worker is stopped, the task ends as cancelled) and that work already merged stays; '
    'it does not claim the files a worker already changed are undone, because the cancel does not undo them (open question for Engineering 2). The count in the button is every task that will be cancelled. '
    + _REACH + 'the word “Close” is the owner’s; today’s menus say Settle (open question for Engineering 1). The last line says a cancelled task is not restarted when the thread is reopened: a cancel is final.',
    _with(_base(), _dialog('Close', 3, _LIVE)))

# 2. many tasks
_MANYROWS = _MANY
_fr('kc2-close-lead-confirm-many', 'Closing a lead thread: the confirm, twelve live tasks',
    'With many tasks the list shows the first five by name and state and ends with “and 7 more”; the button counts all twelve (“Close and cancel 12 tasks”), so the person sees the real number before pressing. '
    'The list does not scroll and the “more” line does not expand: the dialog keeps one height however many tasks there are. Whether to list all of them (a scrolling list) is an open question for Engineering 1; five is a proposal.',
    _with(_base(many=True), _dialog('Close', 12, _MANYROWS, more='and 7 more')))

# 3. handed elsewhere
_STAY = [(_T4, _P_QUEUED, 'Docs refresh'), ('Compare the old and new redirect rules', _P_RUN, 'Docs refresh')]
_fr('kc2-close-lead-confirm-handed-elsewhere', 'Closing a lead thread: two tasks handed elsewhere stay open',
    'Two of the live tasks were handed to another thread (“Docs refresh”). They are listed apart under “Will stay open”, with the thread that has them, and are not counted in the button: “Close and cancel 2 tasks”. '
    'The paragraph says how many are its own and how many were handed away, so a person does not read the two lists as one. Closing never touches them. How the service knows who now owns a task, and whether it can give the other thread’s name, are open questions for Engineering 3 (and for Engineering 2, who owns the hand-over); '
    'if every live task was handed elsewhere there is nothing to cancel and the dialog is not drawn (the plain path applies).',
    _with(_base(), _dialog('Close', 2, _LIVE[:2], stay=_STAY)))

# 4. none: the existing path, unchanged
_prompt = ('<div class="scrim"><div class="dlg" role="alertdialog" aria-modal="true" aria-label="Archive this thread?" style="width:340px;gap:10px">'
           '<h4>Archive this thread?</h4><div class="acts"><span class="ghost" style="outline:2px solid var(--t1);outline-offset:2px">Cancel</span><span class="btn">OK</span></div></div></div>')
_fr('kc2-close-lead-confirm-none', 'Closing a lead thread with no live tasks: the existing path, unchanged',
    'This frame draws what does not change. All three of the lead’s tasks have passed, so there is nothing to cancel and the feature adds nothing: no dialog, no list, no extra words. Settle closes the thread at once and shows its Undo toast, as today; '
    'Archive asks only when Settings › General “Archive confirmation” is on (it is off by default), with the browser’s own prompt “Archive this thread?” drawn here as the system draws it, not in the app’s dialog (the app calls window.confirm, so its look is the system’s). '
    'The rule is the live-task count alone: a lead with live tasks always gets the new dialog, also when Archive confirmation is off, because a cancel cannot be undone (a choice to confirm with Engineering 1). The lead’s own state does not matter; a passed, failed or cancelled task is not cancelled again.',
    _with(_base(ended=True), _prompt))

# 5. in progress
_fr('kc2-close-lead-progress', 'Closing a lead thread: cancelling the tasks',
    'After the person presses the red button the dialog stays open while the service works: Keep open is off, the red button shows the spinner and keeps its words, and a line says “Cancelling 3 tasks.” Escape and a click outside do nothing while it works, as in every confirm that has a write in flight (the dialog’s busy state). '
    'There is no per-task progress and no bar: the service cancels one task after another and answers once with the lists, as the single cancel does (“the service answers once”, crew-cancel-busy). The thread is not closed yet; it closes with the answer.',
    _with(_base(), _dialog('Close', 3, _LIVE, busy=True)))

# 6. result, all closed
_NEXT = _base(next_thread=True)
_fr('kc2-close-lead-result', 'Closing a lead thread: the result, all tasks cancelled',
    'The answer comes back with every task in `closed`: the dialog goes, the thread is gone from the list and the app opens the next thread (as Settle does today), and the usual Undo toast is replaced by one line, “Closed 3 tasks.” '
    'No Undo is drawn: Undo would bring the thread back but cannot bring cancelled tasks back, so offering it beside “Closed 3 tasks” would say more than it does (open question for Engineering 1: keep a thread-only Undo, labelled so, or none). The toast is the app’s toast (check icon, one line of text, no action).',
    _with(_NEXT, _toast('Closed 3 tasks.')))

# 7. result with a failure
_FAIL_TITLE = _T3
_fr('kc2-close-lead-result-failed', 'Closing a lead thread: the result, one task could not be cancelled',
    'The answer lists `closed` and `failed`: “Closed 3 tasks. 1 could not be cancelled: &lt;task title&gt;” and the plain reason under it, here the cancel’s own words, “The task was not cancelled. Try again.” '
    'The failed task is not closed and not hidden: its title is a link and the toast has “Open task”, which opens the task in the Flow view where the person’s own Cancel is. The rest of the work was done: the other tasks are cancelled and the thread is closed (drawn as the safer reading of the plan, which says only that the answer lists both; if the thread should stay open when any task fails, that is the first open question for Engineering 3). '
    'Cancel has a second failure, “The task is cancelled, but its worker could not be stopped. Try again.”: whether that task counts as `failed` and shows that sentence is a question for Engineering 2. Failure is red only on the icon; the text is not red. '
    'A toast goes away on its own: where a failed task stays visible afterwards (the board and Needs you read the task, not the toast) is not drawn here and is not changed.',
    _with(_NEXT, _toast('Closed 3 tasks. 1 could not be cancelled: <u style="text-underline-offset:2px;text-decoration-color:var(--line2)">' + _FAIL_TITLE + '</u>'
                        '<span style="display:block;color:var(--t2);font-size:12px;margin-top:2px">The task was not cancelled. Try again.</span>', 'Open task', kind='failed')))

# 8. narrow
_fr('kc2-close-lead-confirm-narrow', 'Closing a lead thread: the confirm in a narrow window (640 px)',
    'The longest confirm, two lists, at a 640 px window with the sidebar hidden: the dialog keeps its 440 px and the thread behind it is the narrow column. Task titles wrap and the state moves under a long title instead of being cut; '
    'both lists, the sentence between them and both actions stay inside the dialog. The same dialog at any width, including a window narrower than 480 px, shrinks to the window less 32 px.',
    _with(_base(narrow=True), _dialog('Close', 2, _LIVE[:2], stay=_STAY, width='min(440px,calc(100% - 32px))')))

# 9. archive
_fr('kc2-archive-lead-confirm', 'Archiving a lead thread: the confirm, three live tasks',
    'The same confirm for Archive: the question names Archive, the paragraph says Archiving the thread cancels each one, and the red button reads “Archive and cancel 3 tasks”. Everything else is the same words and the same lists as the close confirm, '
    'so there is one rule to learn. Archive is off today while the thread has an active run, so the dialog is reached when the lead is idle and its workers are not (the lead’s own turn ended, its tasks go on).',
    _with(_base(), _dialog('Archive', 3, _LIVE)))

# ---------------------------------------------------------------- insert
_have = {s[1] for s in SECTIONS}
_added = []
for _g, _i, _t, _d, _h in _FRAMES:
    if _i in _have:
        continue
    SECTIONS.append((_g, _i, _t, _d, _h))
    _added.append(_i)
_new_ids = [f[1] for f in _FRAMES]
assert len(_new_ids) == len(set(_new_ids)) == 9
assert [s for s in SECTIONS if s[1] not in set(_new_ids)] == [s for s in _K_BEFORE if s[1] not in set(_new_ids)], 'kc2: an existing section changed'
assert all(any(s[1] == i for s in SECTIONS) for i in _new_ids)
print('crew KC2 close lead: new %d: %s' % (len(_added), ', '.join(_added)))
