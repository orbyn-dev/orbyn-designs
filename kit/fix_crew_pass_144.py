"""Crew pass 144: a small pass over KC4 (low disk), KC5 (lessons delete), KC2 (settle or archive a lead) and KC8 (resume once), plus one slip in crew-budget-exhausted.
Rulings: harness-crew/parked-designer.md ("KC4 rulings", "KC5 Eng 1 ruling: Lessons delete", "KC2 Eng 1 answers", "KC2 lead rulings") and the lead's KC8 rulings (message, 2026-11-23).
App read only through `git show origin/main:<path>` on repo/orbyn-engineering (flow/board.rs column_of, ThreadHeaderMenu.tsx, threadActions.ts); HEAD never moved.

Executed by crew.py in its namespace, after fix_crew_kc8_resumed.py. It CHANGES existing sections, REMOVES two and ADDS three:
  removed: lessons-delete-confirm, kc2-close-lead-confirm-handed-elsewhere
  added:   kc4-low-disk-task-row-mb, kc4-low-disk-floor-error-large, kc2-close-lead-could-not-stop
Every replacement asserts the text it replaces and how often it occurs; the ids, apart from those removed and added, are asserted equal and in the same order;
every section not named here is asserted equal before and after. Idempotent: a second exec in the same namespace finds its marker and does nothing.
Alone: python3 kit/fix_crew_pass_144.py
"""
import os as _os

if 'SECTIONS' not in globals():
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

if any(_s[1] == 'kc4-low-disk-task-row-mb' for _s in SECTIONS):
    print('crew pass 144: already applied, nothing to do')
else:
    _Q_BEFORE = list(SECTIONS)
    _Q_TOUCHED = set()

    def _q_idx(i):
        for _k, _s in enumerate(SECTIONS):
            if _s[1] == i:
                return _k
        raise AssertionError(('pass144: no section', i))

    def _q_get(i):
        return SECTIONS[_q_idx(i)]

    def _q_sub(s, old, new, count=1):
        assert s.count(old) == count, ('pass144 replace', s.count(old), count, old[:110])
        return s.replace(old, new)

    def _q_set(i, group=None, title=None, desc=None, html=None):
        k = _q_idx(i)
        g, ii, t, d, h = SECTIONS[k]
        SECTIONS[k] = (group or g, ii, title or t, desc if desc is not None else d, html if html is not None else h)
        _Q_TOUCHED.add(i)

    def _q_mid(i, start, middle):
        """The caption with the text between the end of `start` and ' Sample data' replaced by `middle`."""
        d = _q_get(i)[3]
        a = d.index(start) + len(start)
        z = d.index(' Sample data')
        return d[:a] + middle + d[z:]

    _RUL = ' Rulings applied in pass 144.'
    _PL = '<span class="cwpv" title="Planned: not built in the beta">Planned</span>'

    # =================================================================== (A) KC4 low disk
    _GUARD = ('The guard runs on every start path (the lead’s start, a background firing, a retry) before anything is stored. ')
    _S640 = 'Not started: 640 MB free, Crew needs 5 GB. Free space and try again.'

    _g, _i, _t, _d, _h = _q_get('kc4-low-disk-task-row')
    _d0 = _d
    _d = _q_sub(_d, '(the two numbers are what the service measured when it refused)',
                '(the free space is what the service measured when it refused, rounded down to one decimal in GB; below 1 GB it is whole MB, see kc4-low-disk-task-row-mb)')
    _a = _d.index('This item exists only if')
    _z = _d.index(' Sample data')
    _d = (_d[:_a] + 'The guard runs on every start path before anything is stored, so the refusal is first the lead’s tool answer (kc4-low-disk-lead-thread); this item is the could-not-start card for the same sentence '
          '(the existing could-not-start path writes the refusal in the core’s words as the reason), Dismiss only, as ruled.' + _d[_z:])
    _q_set('kc4-low-disk-task-row', desc=_d)
    _MB_D = _d0.replace('(the two numbers are what the service measured when it refused)', '(the free space is what the service measured when it refused)')
    _MB_D = _MB_D[:_MB_D.index('A start refused for low disk')] + (
        'The same card when less than 1 GB is free: the free space is written in whole MB, rounded down (640 MB here), and the rest of the sentence does not change: “' + _S640 + '” '
        'One sentence for every surface: GB with one decimal, rounded down, from 1 GB up; whole MB below 1 GB. Everything else is as in kc4-low-disk-task-row: the muted line that no worker ran and nothing was removed, and Dismiss only. '
        + _GUARD.strip()) + _MB_D[_MB_D.index(' Sample data'):]
    _MBH = _q_sub(_h, '3.1 GB free', '640 MB free', 2)
    assert _MBH.count(_S640) == 2
    SECTIONS.insert(_q_idx('kc4-low-disk-task-row') + 1,
                    (_g, 'kc4-low-disk-task-row-mb', 'Needs you: a task that could not start, low disk, under 1 GB free', _MB_D, _MBH))

    _d = _q_get('kc4-low-disk-task-row-narrow')[3]
    _d = _q_sub(_d, 'One action, Dismiss, as in kc4-low-disk-task-row.',
                'One action, Dismiss, as in kc4-low-disk-task-row. The free space is rounded down (3.1 GB here; whole MB below 1 GB, kc4-low-disk-task-row-mb).')
    _q_set('kc4-low-disk-task-row-narrow', desc=_d)

    _d = _q_get('kc4-low-disk-lead-thread')[3]
    _d = _q_sub(_d, 'The refusal is meant to come before anything is stored,',
                'The guard runs on every start path before anything is stored, so it comes first as this tool answer (3.1 GB is rounded down to one decimal; whole MB below 1 GB);')
    _d = _q_sub(_d, 'so there is no task, no lease and no worker, and no row in Needs you: that is why this is the only place the person sees it.',
                'there is no task, no lease and no worker here.')
    _q_set('kc4-low-disk-lead-thread', desc=_d)

    _d = _q_get('kc4-low-disk-background-run')[3]
    _d = _q_sub(_d, 'The listener never retries:',
                'As ruled, a refused background run keeps both: the audit row and this history row, “Not started · Disk”; the guard ran before anything was stored. The listener never retries:')
    _q_set('kc4-low-disk-background-run', desc=_d)

    _HELP_OLD = 'It only refuses: it deletes nothing to make room. Default 5 GB.'
    _HELP_NEW = 'It only refuses: it deletes nothing to make room. A whole number of GB, from 1 to 500. Default 5 GB.'
    _ERR = 'Enter a number from 1 to 500.'
    _ERRS = {'kc4-low-disk-floor-error-empty': 'Enter a number of GB.', 'kc4-low-disk-floor-error-text': 'Use a number, like 5.',
             'kc4-low-disk-floor-error-zero': 'Use a number above 0.', 'kc4-low-disk-floor-narrow': 'Use a number above 0.'}
    for _i in ['kc4-low-disk-floor-setting', 'kc4-low-disk-floor-error-empty', 'kc4-low-disk-floor-error-text', 'kc4-low-disk-floor-error-zero',
               'kc4-low-disk-floor-saved', 'kc4-low-disk-floor-save-failed', 'kc4-low-disk-floor-narrow']:
        _g, _ii, _t, _d, _h = _q_get(_i)
        _h = _q_sub(_h, _HELP_OLD, _HELP_NEW)
        if _i in _ERRS:
            _h = _q_sub(_h, '>' + _ERRS[_i] + '</p>', '>' + _ERR + '</p>')
        _q_set(_i, desc=_d, html=_h)

    _d = _q_get('kc4-low-disk-floor-setting')[3]
    _d = _q_sub(_d, 'a Save button that is off until the value changes.',
                'a Save button that is off until the value changes. The value is a whole number of GB from 1 to 500 (the help line says so), typed in a plain text field, no stepper. The guard reads it on every start path before anything is stored.')
    _q_set('kc4-low-disk-floor-setting', desc=_d)
    _d = _q_get('kc4-low-disk-floor-error-empty')[3]
    _d = _q_sub(_d, '“Enter a number of GB.” sits under the row',
                '“' + _ERR + '” sits under the row (the one sentence for every refused value: empty, text, 0 and too large)')
    _q_set('kc4-low-disk-floor-error-empty', desc=_d)
    _d = _q_get('kc4-low-disk-floor-error-text')[3]
    _d = _q_sub(_d, '“Use a number, like 5.” under the row,', '“' + _ERR + '” under the row (the same sentence as for every refused value),')
    _q_set('kc4-low-disk-floor-error-text', desc=_d)
    _d = _q_get('kc4-low-disk-floor-error-zero')[3]
    _a = _d.index('The field holds 0')
    _z = _d.index(' Sample data')
    _d = (_d[:_a] + 'The field holds 0 (or a negative number such as −2): “' + _ERR + '” under the row, Save off, nothing sent. Zero does not turn the guard off: the range starts at 1. '
          'The too-large value is in kc4-low-disk-floor-error-large.' + _d[_z:])
    _q_set('kc4-low-disk-floor-error-zero', desc=_d)
    _d = _q_get('kc4-low-disk-floor-narrow')[3]
    _d = _q_sub(_d, 'Drawn with the zero error, the longest state:', 'Drawn with the refused-value error (“' + _ERR + '”), the longest state:')
    _q_set('kc4-low-disk-floor-narrow', desc=_d)
    for _i in ('kc4-low-disk-floor-saved', 'kc4-low-disk-floor-save-failed'):
        _d = _q_get(_i)[3]
        _q_set(_i, desc=_q_sub(_d, 'Planned, not built: the disk guard.', 'Planned, not built: the disk guard (the help line gives the range, 1 to 500 GB).'))

    _g, _i, _t, _d, _h = _q_get('kc4-low-disk-floor-error-zero')
    _LH = _q_sub(_h, '>0</span><span style="color:var(--t2);font-size:12px">GB</span>', '>600</span><span style="color:var(--t2);font-size:12px">GB</span>')
    _LD = _d[:_d.index('The field holds 0')] + (
        'The field holds 600, above the top of the range: “' + _ERR + '” under the row, Save off, nothing sent, the saved floor unchanged. '
        'The same sentence as for an empty field, text and 0, as ruled; a floor above 500 GB is refused, not clamped.') + _d[_d.index(' Sample data'):]
    SECTIONS.insert(_q_idx('kc4-low-disk-floor-error-zero') + 1, (_g, 'kc4-low-disk-floor-error-large', 'Settings › Crew: the floor, too large', _LD, _LH))

    # =================================================================== (B) KC5 lessons
    del SECTIONS[_q_idx('lessons-delete-confirm')]
    _d = _q_get('lessons-card')[3]
    _q_set('lessons-card', desc=_q_sub(_d, 'Edit, Turn off, Promote to all repositories and Delete.',
                                       'Edit, Turn off, Promote to all repositories and Delete. Delete acts at once and shows a toast with Undo alone (lessons-deleted-undo): there is no confirm dialog.'))
    _d = _q_get('lessons-list')[3]
    _q_set('lessons-list', desc=_q_sub(_d, 'Open shows the card.',
                                       'Open shows the card, where Edit, Turn off, Promote and Delete are; Delete has no confirm dialog, only a toast with Undo (lessons-deleted-undo).'))
    _d = _q_get('lessons-deleted')[3]
    _q_set('lessons-deleted', desc=_q_sub(_d, 'Planned, not built: the list after the Undo toast has closed:',
                                          'Planned, not built: the list after a delete, once the Undo toast (lessons-deleted-undo) has closed; no dialog came before it:'))
    _d = _q_get('lessons-deleted-undo')[3]
    _q_set('lessons-deleted-undo', desc=_q_sub(_d, 'the list right after Delete lesson:',
                                               'the list right after Delete is pressed on the lesson’s card, with no confirm dialog before it (the toast with Undo is the only safeguard, as ruled):'))

    # =================================================================== (D) crew-budget-exhausted
    _d = _q_get('crew-budget-exhausted')[3]
    assert 'The task card shows in the Needs you column with no button' in _d
    _q_set('crew-budget-exhausted', desc=(
        'When a budget runs out the task becomes Stopped with the reason “budget”, in quiet ink, never Failed and never red. Its branch and results stay. '
        'Its card sits in the Stopped · Cancelled column of the Board (flow/board.rs column_of: stopped and cancelled go there, only needs_person is Needs you) with the reason in words and no button, '
        'and a budget stop is not an inbox row: only a trip-wire stop (too many denials, possible injected instructions) is one. The card in the Needs you column beside it is another task that waits for an answer. '
        'The limit came from the profile, the Settings default or a change made in the Start a crew dialog (crew-budget-start).'))

    # =================================================================== (C) KC2 settle / archive a lead
    _src = open(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'fix_crew_kc2_close_lead.py'), encoding='utf-8').read()
    assert _src.count('_FRAMES = []') == 1
    _N2 = {'SECTIONS': SECTIONS, '__name__': 'p144_kc2_helpers'}
    exec(compile(_src[:_src.index('_FRAMES = []')], 'fix_crew_kc2_close_lead.py', 'exec'), _N2)
    _list, _with, _toast, _base, _APP_SRC = _N2['_list'], _N2['_with'], _N2['_toast'], _N2['_base'], _N2['_SRC']
    _LIVE, _MANY, _LEAD, _PLK, _T3 = _N2['_LIVE'], _N2['_MANY'], _N2['_LEAD'], _N2['_PL'], _N2['_T3']
    _KG = '33. Settling and archiving a lead thread'

    def _dialog(verb, n, cancel_rows, *, more=None, busy=False, width='min(480px,calc(100% - 32px))'):
        """The confirm for a lead thread with live tasks. verb: Settle or Archive. n counts every task that will be cancelled, also the ones not listed."""
        tasks = '%d task%s' % (n, '' if n == 1 else 's')
        verbing = 'Settling' if verb == 'Settle' else 'Archiving'
        intro = ('It started %s that %s still live. %s the thread cancels each one: its worker is stopped and the task ends as cancelled. Work already merged stays.'
                 % (('%d tasks' % n) if n != 1 else '1 task', 'are' if n != 1 else 'is', verbing))
        body = ('<p>' + intro + '</p>'
                + _list('Will be cancelled (%d)' % n, [(t, p, None) for t, p in cancel_rows], more)
                + '<p style="font-size:12px;color:var(--t3)">Files the workers changed stay as they are.</p>'
                + '<p style="font-size:12px">A cancelled task is final. It is never restarted; new work needs a new brief.</p>')
        label = '%s and cancel %s' % (verb, tasks)
        if busy:
            keep = '<span class="ghost" aria-disabled="true" style="opacity:.5">Cancel</span>'
            act = '<span class="danger" role="button" aria-busy="true"><i class="spin" aria-label="Working" style="border-color:rgba(255,255,255,.45);border-top-color:#fff"></i>' + label + '</span>'
        else:
            keep = '<span class="ghost" style="outline:2px solid var(--t1);outline-offset:2px">Cancel</span>'
            act = '<span class="danger" role="button">' + label + '</span>'
        title = '%s “%s”?' % (verb, _LEAD)
        return ('<div class="scrim"><div class="dlg" role="dialog" aria-modal="true" aria-label="' + title + '" style="width:' + width + ';gap:10px">'
                '<div class="dhdx"><h4>' + title + '</h4>' + _PLK + '</div>' + body
                + ('<p role="status" style="font-size:12px;color:var(--t2)">Cancelling ' + tasks + ', one by one. The answer comes when every task has been tried.</p>' if busy else '')
                + '<div class="acts">' + keep + act + '</div></div></div>')

    _K2P = ('Planned, not built: settling or archiving a lead thread cancels its tasks. Today Settle and Archive only change the thread and no code reads the Crew tasks the lead started. '
            'The feature is meant to run the person’s existing cancel for each live task whose lead is this thread, one by one and each audited, and to answer once with {closed: [ids], failed: [ids]}, ids only. '
            'Closed means the worker is confirmed stopped; a task that is cancelled but whose worker could not be stopped counts as failed. Tasks attached to another lead are not touched and not listed: Crew has no task transfer today, a task’s lead is written once. ')
    _K2N = ' Sample data: thread, task and engine names and counts are examples.'
    _K2R = ('It opens from Settle or Archive, in the thread header’s menu and in a sidebar row’s menu alike, and only when the thread has at least one live task it started, '
            'even with Settings › General “Archive confirmation” off: cancelling work is the reason. ')
    _K2S = (' ' + _APP_SRC + ' Read again at origin/main for this pass: ThreadHeaderMenu.tsx (the menu says Settle and Archive, there is no Close) and threadActions.ts (settleThreads asks nothing).' + _RUL)

    def _k2(desc):
        return _K2P + desc + _K2N + _K2S

    _NEXT = _base(next_thread=True)
    _prompt = ('<div class="scrim"><div class="dlg" role="alertdialog" aria-modal="true" aria-label="Archive this thread?" style="width:340px;gap:10px">'
               '<h4>Archive this thread?</h4><div class="acts"><span class="ghost" style="outline:2px solid var(--t1);outline-offset:2px">Cancel</span><span class="btn">OK</span></div></div></div>')
    _NO_UNDO = 'No Undo is drawn: a cancelled task cannot be un-cancelled, so Undo would bring back the thread and not the work. '

    _NEW = {}
    _NEW['kc2-close-lead-confirm'] = ('Settling a lead thread: the confirm, three live tasks', _k2(
        'The confirm that comes before the thread is settled, in the dialog the app uses for a thread (the delete confirm): the question, one paragraph of what happens, the tasks it will cancel with their states, '
        'a muted line that the files the workers changed stay as they are, then Cancel (it has focus, so one keystroke does not cancel work) and the red “Settle and cancel 3 tasks”. '
        'The words are the built menu’s: Settle and Archive, never Close. The paragraph says what the cancel does (the worker is stopped, the task ends as cancelled) and that merged work stays; it does not claim files are undone, and the muted line says so. '
        'The count in the button is every task that will be cancelled. ' + _K2R + _NO_UNDO + 'A cancel is final: the task is never restarted.'),
        _with(_base(), _dialog('Settle', 3, _LIVE)))
    _NEW['kc2-close-lead-confirm-many'] = ('Settling a lead thread: the confirm, twelve live tasks', _k2(
        'With many tasks the list shows the first five by name and state and ends with “and 7 more”; the button counts all twelve (“Settle and cancel 12 tasks”), so the person sees the real number before pressing. '
        'The list does not scroll and the “more” line does not expand: the dialog keeps one height. Only tasks whose lead is this thread are counted; the muted line about files is in every confirm.'),
        _with(_base(many=True), _dialog('Settle', 12, _MANY, more='and 7 more')))
    _NEW['kc2-close-lead-confirm-none'] = ('Settling a lead thread with no live tasks: the existing path, unchanged', _k2(
        'This frame draws what does not change. All three of the lead’s tasks have passed, so there is nothing to cancel and the feature adds nothing: no dialog, no list, no extra words. Settle has no prompt today (threadActions.ts settleThreads patches the thread and shows its Undo toast), so it settles at once; '
        'Archive asks only when Settings › General “Archive confirmation” is on (off by default), with the browser’s own prompt “Archive this thread?”, drawn here as the system draws it (the app calls window.confirm). '
        'The rule is the live-task count alone: a lead with live tasks always gets the new dialog, also when Archive confirmation is off, because cancelling work is the reason. A passed, failed or cancelled task is not cancelled again.'),
        _with(_base(ended=True), _prompt))
    _NEW['kc2-close-lead-progress'] = ('Settling a lead thread: cancelling the tasks', _k2(
        'After the person presses the red button the dialog stays open while the service works: Cancel is off, the red button shows the spinner and keeps its words, and a line says “Cancelling 3 tasks, one by one.” Escape and a click outside do nothing while it works (the dialog’s busy state). '
        'There is no per-task progress and no bar: the cancels run one after another, each its own audited cancel, and the service answers once with the lists. The thread is not settled yet; it settles with the answer.'),
        _with(_base(), _dialog('Settle', 3, _LIVE, busy=True)))
    _NEW['kc2-close-lead-result'] = ('Settling a lead thread: the result, all tasks cancelled', _k2(
        'The answer comes back with every task in `closed` (each worker confirmed stopped): the dialog goes, the thread leaves the list and the app opens the next thread (as Settle does today), and the usual “Settled” Undo toast is replaced by one line, “Thread settled. 3 tasks cancelled.” '
        + _NO_UNDO + 'The toast is the app’s toast (check icon, one line of text, no action).'),
        _with(_NEXT, _toast('Thread settled. 3 tasks cancelled.')))
    _NEW['kc2-close-lead-result-failed'] = ('Settling a lead thread: the result, one worker could not be stopped', _k2(
        'The answer lists `closed` and `failed`: “Thread settled. 2 tasks cancelled. 1 could not be stopped: &lt;task title&gt;” with the plain reason under it. The thread still settles when a task fails to cancel, as ruled. '
        'The failed task is not hidden: it stays on the Crew board as “Could not stop” with a “Stop again” action and has a Needs you row (kc2-close-lead-could-not-stop); the toast’s “Open task” goes to it. '
        '“Cancelled but its worker could not be stopped” counts as failed, as does a cancel that did not go through. Failure is red only on the icon. The toast goes away on its own; the board and Needs you keep the task.'),
        _q_sub(_with(_NEXT, _toast('Thread settled. 2 tasks cancelled. 1 could not be stopped: <u style="text-underline-offset:2px;text-decoration-color:var(--line2)">' + _T3 + '</u>'
                            '<span style="display:block;color:var(--t2);font-size:12px;margin-top:2px">Its worker may still be running. Stop it again from the Crew board.</span>', 'Open task', kind='failed')), 'Crew<span class="cwpv">Preview</span><span class="n">2</span>', 'Crew<span class="cwpv">Preview</span><span class="n">1</span>'))
    _NEW['kc2-close-lead-confirm-narrow'] = ('Settling a lead thread: the confirm in a narrow window (640 px)', _k2(
        'The longest confirm, twelve live tasks (five listed, “and 7 more”), at a 640 px window with the sidebar hidden: the dialog keeps its 440 px and the thread behind it is the narrow column. Task titles wrap and the state moves under a long title instead of being cut; '
        'the list, the muted line about files, the final-cancel line and both actions stay inside the dialog. The same dialog at any width, including a window narrower than 480 px, shrinks to the window less 32 px.'),
        _with(_base(narrow=True, many=True), _dialog('Settle', 12, _MANY, more='and 7 more', width='min(440px,calc(100% - 32px))')))
    _NEW['kc2-archive-lead-confirm'] = ('Archiving a lead thread: the confirm, three live tasks', _k2(
        'The same confirm for Archive: the question names Archive, the paragraph says Archiving the thread cancels each one, and the red button reads “Archive and cancel 3 tasks”. Everything else is the same words and lists as the Settle confirm, with the same muted line about files. '
        'It shows even with Archive confirmation off, because cancelling work is the reason. Archive is off today while the thread has an active run, so the dialog is reached when the lead is idle and its workers are not.'),
        _with(_base(), _dialog('Archive', 3, _LIVE)))

    # the new frame: could not stop (board card + Needs you row)
    _BC = _q_get('crew-budget-exhausted')[4]
    _a = _BC.index('<div class="cwboard">')
    _head = _q_sub(_BC[:_a], '<h3>Crew<span class="cwpv">Preview</span></h3>', '<h3>Crew<span class="cwpv">Preview</span>' + _PL + '</h3>')
    _head = _q_sub(_head, 'codex 800k of 800k · opencode 500k of 500k · claude 412k of 1M', 'claude 412k of 1M tokens · codex 62% of its weekly limit · 2h 14m')
    # the lead thread is settled, so it has left the sidebar list; only the one task waits for the person
    _head = _q_sub(_head, '<div class="nav sub on"><span class="nm">Fix login redirect</span><span class="n"><svg class="ic sm" aria-hidden="true"><use href="#i-flow"/></svg> <i class="spin" aria-label="Working"></i></span></div>', '')
    _head = _q_sub(_head, 'Crew<span class="cwpv">Preview</span><span class="n">4</span>', 'Crew<span class="cwpv">Preview</span><span class="n">1</span>')
    _tail = '</div></main></div></div></div>'
    assert _BC.endswith(_tail), 'pass144: board tail'
    _ARR = '<svg class="ic sm" aria-hidden="true"><use href="#i-down"/></svg>'

    def _rail(n, name):
        return '<div class="cwcol crail"><span class="num">%s</span>%s<span class="nmv">%s</span></div>' % (n, _ARR, name)

    _CARD = ('<div class="cwcard cneeds"><div class="k" style="flex-wrap:wrap"><b>test</b><span>updated now</span></div><div class="t">' + _T3 + '</div>'
             '<div class="e"><b style="font-weight:500;color:var(--t1)">codex</b><span class="mdl">GPT-5.5</span></div>'
             '<div class="ln"><svg class="ic sm" aria-hidden="true"><use href="#i-lock"/></svg>auth/*.test.ts</div>'
             '<div class="ln amb">Could not stop</div><div class="ln">Its worker may still be running.</div>'
             '<div class="ln"><span class="ghost sm" role="button">Stop again</span></div></div>')
    _BOARD = ('<div class="cwboard" style="flex:none;height:270px">' + _rail(0, 'Queued') + _rail(0, 'Routed') + _rail(0, 'Running') + _rail(0, 'Verifying')
              + '<div class="cwcol "><div class="cwch amber"><span class="st warn"><i class="sd"></i>Needs you</span><span class="n">1</span></div><div class="cwcards">' + _CARD + '</div></div>'
              + _rail(0, 'Passed') + _rail(2, 'Stopped · Cancelled') + '</div>')
    _ROWI = ('<div style="padding:10px 20px 0;display:flex;flex-direction:column;gap:8px;min-height:0"><div class="cwtool" style="padding:0"><span class="fil on">Needs you 1</span>'
             '<span style="margin-left:auto">The same task, in the inbox</span></div>'
             '<div class="nyi"><span class="rk">1</span><div class="tt"><b>Could not stop: ' + _T3 + '</b><div class="m"><span>codex · GPT-5.5 · test · cancelled when “' + _LEAD + '” was settled</span>'
             + _PL.replace('class="cwpv"', 'class="cwpv" style="margin-left:0;flex:none;white-space:nowrap"') + '</div>'
             '<div class="cost">Its worker may still be running. Stop it again.</div></div><div class="ac"><span class="btn">Stop again</span><span class="ghost">Open task</span></div></div></div>')
    _NEW['kc2-close-lead-could-not-stop'] = ('A task whose worker could not be stopped: the Board and Needs you', _k2(
        'What stays after a settle when one worker could not be stopped (kc2-close-lead-result-failed): the thread is settled, and the task stays on the Crew board in the Needs you column as “Could not stop”, with a “Stop again” action, and has a Needs you row with the same action. '
        'Both read the one needs-you field, so the card and the row carry the same sentence (the markup is that of needs-one-source-board and needs-one-source-inbox). The task is cancelled and final; “Stop again” only tries to stop the worker again, it never restarts the task. '
        'The answer to the settle listed this task under `failed`, ids only. The other two tasks are in Stopped · Cancelled.'),
        _head + _BOARD + _ROWI + _tail)

    _order = ['kc2-close-lead-confirm', 'kc2-close-lead-confirm-many', 'kc2-close-lead-confirm-none', 'kc2-close-lead-progress',
              'kc2-close-lead-result', 'kc2-close-lead-result-failed', 'kc2-close-lead-confirm-narrow', 'kc2-archive-lead-confirm']
    for _i in _order:
        _t, _d, _h = _NEW[_i]
        _q_set(_i, group=_KG, title=_t, desc=_d, html=_h)
    del SECTIONS[_q_idx('kc2-close-lead-confirm-handed-elsewhere')]
    _t, _d, _h = _NEW['kc2-close-lead-could-not-stop']
    SECTIONS.insert(_q_idx('kc2-close-lead-result-failed') + 1, (_KG, 'kc2-close-lead-could-not-stop', _t, _d, _h))

    # =================================================================== (E) KC8 resume once
    _P8 = 'the screens below draw that. '
    _RS_OLD = 'Resumed after a restart from round 3.'
    _RS_NEW = 'Resumed after a restart from its last verified round.'
    _ONCE = 'A task resumes once in its whole life: a second worker death, a second restart included, stops it as today. '
    _WHO = 'Builders and fix tasks resume; reviewer lanes do not, because the lead reruns a review. '
    _CORE_W = 'The core writes the restart_stopped and resumed audit rows in the same transaction as the state change; no one has to do anything. '

    def _kc8(i, mid, htmlsubs=()):
        g, ii, t, d, h = _q_get(i)
        for old, new, cnt in htmlsubs:
            h = _q_sub(h, old, new, cnt)
        _q_set(i, desc=_q_mid(i, _P8, mid), html=h)

    _kc8('kc8-resumed-card',
         'The task’s card stays in Running and gains one line under its files, with a refresh mark: “' + _RS_NEW + '” The card draws no round number: a round is shown only where the task read carries one, which the Flow view’s Round N badge does (kc8-resumed-detail), so here the wording is “its last verified round”. '
         + _ONCE + _WHO + 'A resumed task is working, so it raises nothing: Needs you reads 0 and the sidebar has no count. The card, its columns and the Running state are the app’s; the line is Planned. No time or turn count is drawn on the card.',
         [(_RS_OLD, _RS_NEW, 1)])
    _kc8('kc8-resumed-card-narrow',
         'The same line on the card in the panel’s list: Running is open with its one card, and the line wraps under the engine; nothing is cut. Needs you is closed and reads 0. '
         'Same rule as the wide board: a resumed task is working and raises nothing, and the wording is “its last verified round” because the card has no Round N badge. ' + _ONCE + _WHO
         + 'The thread beside the panel is the base frame’s, with its own pending command; that command is not part of this frame.',
         [(_RS_OLD, _RS_NEW, 1)])
    _kc8('kc8-resumed-detail',
         'The task’s zoom while it runs again. It draws Flow’s Round 4 badge, so the note may say the round: “Resumed after a restart from round 3. Same key and budget. Nothing new is added.” The header reads Round 4 and running; the stage list shows Build running and the rest waiting. '
         'The Brief box keeps the brief’s own budget (40 turns and 30 min) and nothing else: no turns or minutes used or left are drawn, because downtime does not count (the minutes spent are the last recorded event minus created_at) and the lost turn counts as a turn used. '
         'Rounds lists 1 to 3 as verified and round 4 as resumed after a restart; Gates keeps the last verified round’s check. ' + _ONCE + _WHO + 'The rest of the zoom (Route, Findings, Merge and main, You) is unchanged.',
         [('<b style="font-weight:500">Resumed after a restart from round 3. Same key and budget.</b>', '<b style="font-weight:500">Resumed after a restart from round 3. Same key and budget. Nothing new is added.</b>', 1),
          ('A task resumes once.', 'A task resumes once in its whole life.', 1),
          ('<span>Used</span><span style="color:var(--t1);overflow-wrap:anywhere">17 turns · 18 min</span><span>Left</span><span style="color:var(--t1);overflow-wrap:anywhere">23 turns · 12 min. Carried over; no new budget.</span>', '', 1),
          ('<span style="color:var(--t3);font-size:12px">Minutes count from when the task started, so the time Orbyn was closed is part of the 18 min.</span>', '', 1)])
    _LEDR = 'Resumed after a restart from its last verified round. Same key and budget.'
    _kc8('kc8-resumed-timeline',
         'The task’s story in the ledger, in order: the last round verified, the restart that lost the worker’s run, the resume (“' + _LEDR + '”) and the next round starting. '
         'The “Who” of the two restart entries is Crew, since no worker wrote them. ' + _CORE_W + 'These rows are drawn design intent for the Report page, which is Planned in the beta (crew-ledger-masked). '
         'No turn or minute count is drawn: downtime does not count. ' + _ONCE + _WHO + 'A person finds the same sentences on the task’s zoom (kc8-resumed-detail) and the card’s short line (kc8-resumed-card).',
         [('Round 3 verified: <span class="t8mono">3 of 3</span> checks passed', 'Last round verified: <span class="t8mono">3 of 3</span> checks passed', 1),
          ('Resumed after a restart from round 3. Same key and budget.', _LEDR, 1),
          ('Resume used · 23 turns, 12 min left · no new budget', 'Resume used · same key and budget', 1),
          ('>Round 4 started<', '>Next round started<', 1)])
    _kc8('kc8-resumed-stopped-again-timeline',
         'The same task after a second worker death (a second restart here): the resume entry, the next round starting, the second “Orbyn restarted. The worker’s run was lost.” and a Stopped entry that says why it did not resume again '
         '(“It had already resumed once, so it did not resume again.”). The first half of the stop sentence is what the app writes today (“The worker’s engine stopped with an error.”, reason engine_error); the rest is Planned. '
         + _ONCE + _CORE_W + 'No budget is added by the stop, and no count is drawn. The ledger keeps every entry, so the resume stays visible after the stop.',
         [('Resumed after a restart from round 3. Same key and budget.', _LEDR, 1),
          ('Resume used · 23 turns, 12 min left', 'Resume used · same key and budget', 1),
          ('>Round 4 started<', '>Next round started<', 1),
          ('Last verified round: 3', 'Resumed once · did not resume again', 1)])
    _kc8('kc8-resumed-stopped-again',
         'A task resumes once in its whole life. If its worker is lost a second time (any second death, a second restart included), it is stopped as today: the card sits in the Stopped · Cancelled column (flow/board.rs column_of) with the stop reason in words. '
         'The first sentence is what the app writes today for a lost worker (“The worker’s engine stopped with an error.”, reason engine_error); the second sentence is Planned. The card has no button, like the budget stop (crew-budget-exhausted). '
         'Unlike a budget stop, this stop is also a Needs you row, through KC3’s one needs-you field: the sidebar’s 1 is that row (kc8-resumed-inbox), not a board card.',
         [(' Round 3 is the last verified round.', '', 1)])
    _kc8('kc8-resumed-inbox',
         'The inbox after the second worker death: one row, “Stopped: its worker stopped twice”, in the shape of the existing stop rows (the task by its id, the reason in words) with Dismiss alone, and “Dismiss hides this stop on this device.” '
         'A task stopped by a second death is a Needs you row through KC3’s one needs-you field, as ruled. The task that resumed after the first restart raised nothing and has no row; a muted line under the list says so. Counts agree: the sidebar, the tab and the filter all read 1. '
         + _ONCE + 'Today an engine_error stop is not an inbox row; the row is Planned with the rest of resume.',
         [('<b>Stopped · engine error</b>', '<b>Stopped: its worker stopped twice</b>', 1),
          (' Round 3 is the last verified round.', '', 1),
          ('<span class="btn">Open</span><span class="ghost">Dismiss</span>', '<span class="ghost">Dismiss</span>', 1)])

    # the ruling line on every changed caption that has not got it yet
    for _i in sorted(_Q_TOUCHED) + ['kc4-low-disk-task-row-mb', 'kc4-low-disk-floor-error-large']:
        _g, _ii, _t, _d, _h = _q_get(_i)
        if not _d.endswith(_RUL):
            SECTIONS[_q_idx(_i)] = (_g, _ii, _t, _d + _RUL, _h)

    # =================================================================== guarantees
    _REM = {'lessons-delete-confirm', 'kc2-close-lead-confirm-handed-elsewhere'}
    _ADD = ['kc4-low-disk-task-row-mb', 'kc4-low-disk-floor-error-large', 'kc2-close-lead-could-not-stop']
    _b_ids = [s[1] for s in _Q_BEFORE]
    _a_ids = [s[1] for s in SECTIONS]
    assert [i for i in _a_ids if i not in _ADD] == [i for i in _b_ids if i not in _REM], 'pass144: ids or order changed'
    assert len(SECTIONS) == len(_Q_BEFORE) - 2 + 3 and len(set(_a_ids)) == len(_a_ids)
    _bm = {s[1]: s for s in _Q_BEFORE}
    _changed = [s[1] for s in SECTIONS if s[1] not in _ADD and s != _bm[s[1]]]
    assert set(_changed) == set(_Q_TOUCHED), ('pass144: unexpected change', set(_changed) ^ set(_Q_TOUCHED))
    for _s in SECTIONS:
        if _s[1] in _Q_TOUCHED or _s[1] in _ADD:
            assert _s[4].count('<div') == _s[4].count('</div>') and _s[4].count('<span') == _s[4].count('</span>'), ('pass144 balance', _s[1])
    assert not any('Close and cancel' in _s[4] or 'Will stay open' in _s[3] + _s[4] or 'handed elsewhere' in _s[3] for _s in SECTIONS if _s[1].startswith('kc2-'))
    print('crew pass 144: changed %d, removed %s, added %s' % (len(_changed), ', '.join(sorted(_REM)), ', '.join(_ADD)))
