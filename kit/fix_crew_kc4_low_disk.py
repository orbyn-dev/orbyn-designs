"""Crew, KC4 "Disk guard" (docs/crew.md "Kiro Crew features" row KC4, docs/parity.md row M24; plan: harness-crew/crew-kiro-gaps.md).
Ideas only from Kiro Crew's docs (Apache-2.0); nothing copied. All frames are Planned: nothing checks free disk space before a worker start today.
Re-scoped by the lead to a REFUSAL ONLY: no prune, no cleanup, nothing is deleted to make room.
App read only through `git show origin/main:<path>` on repo/orbyn-engineering; every file named in a caption is a path in that tree.

Executed by crew.py (exec in its namespace, after the other Crew scripts), so it edits SECTIONS. Idempotent: crew.py rebuilds the page from its sources on every run; frames already in SECTIONS
are not added twice; every replacement asserts the text it replaces and how often it occurs; no existing section is changed (asserted). Alone: python3 kit/fix_crew_kc4_low_disk.py

Adds 11 frames: 2 after needsyou-could-not-start-narrow (group 9), 1 after crew-start-profile-invalid (group 23), 1 after background-runs (group 22), 7 after
settings-crew-worker-provider-error-narrow (group 10).
"""
import os as _os
import re

if 'SECTIONS' not in globals():
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_K_BEFORE = list(SECTIONS)


def _k_idx(i):
    for _k, _s in enumerate(SECTIONS):
        if _s[1] == i:
            return _k
    raise AssertionError(('kc4: no section', i))


def _k_sub(s, old, new, count=1):
    assert s.count(old) == count, ('kc4 replace', s.count(old), count, old[:100])
    return s.replace(old, new)


_CORE = 'crates/orbyn-core/src/crew/'
_SRC = ('Source: Kiro Crew docs, reviewed for ideas, nothing copied; plan row KC4 (docs/crew.md “Kiro Crew features”) and parity row M24 (docs/parity.md). '
        'App read: ' + _CORE + 'start.rs (crew_start refuses before anything is stored; the turn-budget refusal is the model: code-owned plain text, no frame drew a start refusal before), '
        + _CORE + 'retry_start.rs and web/src/features/crew/needsyou/ (the could-not-start item: the service’s refusal text as the reason, “The worker never ran.” when it gives none, Retry on another engine and Dismiss), '
        + _CORE + 'background_listeners.rs (a refused background firing writes an audit row with a fixed word and no run row today), and web/src/features/crew/autopilot/approvals/CrewSettings.tsx (the Settings › Crew page).')
_PLANNED = ('Planned, not built: the disk guard. Today nothing reads the free space of the volume that holds the lead’s folder before a worker starts, there is no floor setting and no refusal text for it. '
            'The guard is meant to refuse a new worker start on every start path when the free space is under the floor (5 GB by default, person-settable) and to say how much is free and what the floor is. '
            'It is a refusal only: it deletes, prunes and moves nothing. ')
_NOTE = ' Sample data: names, times and sizes are examples.'

_REASON = 'Not started: 3.1 GB free, Crew needs 5 GB. Free space and try again.'
_NOWORKER = 'No worker ran. Nothing was removed to make room.'
_PL = '<span class="cwpv" title="Planned: not built in the beta">Planned</span>'

_FRAMES = []


def _fr(id_, title, desc, html, group):
    assert html.count('<div') == html.count('</div>'), ('kc4 div balance', id_)
    assert html.count('<span') == html.count('</span>'), ('kc4 span balance', id_)
    assert _REASON in html or 'floor' in id_, ('kc4 refusal text', id_)
    _FRAMES.append((group, id_, title, _PLANNED + desc + _NOTE + ' ' + _SRC, html, _ANCHOR[id_]))


_ANCHOR = {}


def _anchor(ids, anchor):
    for i in ids:
        _ANCHOR[i] = anchor


_anchor(['kc4-low-disk-task-row', 'kc4-low-disk-task-row-narrow'], 'needsyou-could-not-start-narrow')
_anchor(['kc4-low-disk-lead-thread'], 'crew-start-profile-invalid')
_anchor(['kc4-low-disk-background-run'], 'background-runs')
_anchor(['kc4-low-disk-floor-setting', 'kc4-low-disk-floor-error-empty', 'kc4-low-disk-floor-error-text', 'kc4-low-disk-floor-error-zero',
         'kc4-low-disk-floor-saved', 'kc4-low-disk-floor-save-failed', 'kc4-low-disk-floor-narrow'], 'settings-crew-worker-provider-error-narrow')


# ---------------------------------------------------------------- 1. the task row (Needs you, could not start)
_T = SECTIONS[_k_idx('needsyou-could-not-start')][4]
_T = _k_sub(_T, 'Crew workers on Codex are not available yet.', _REASON, 2)
_T = _k_sub(_T, '<div class="cost">' + _REASON + '</div>', '<div class="cost">' + _REASON + '</div><div class="cost" style="color:var(--t3)">' + _NOWORKER + '</div>', 2)
_T = _k_sub(_T, '<span class="btn">Retry on another engine</span><span class="ghost">Dismiss</span>', '<span class="ghost">Dismiss</span>', 2)
_T = _k_sub(_T, '<h3>Crew<span class="cwpv">Preview</span></h3>', '<h3>Crew<span class="cwpv">Preview</span>' + _PL + '</h3>')
_fr('kc4-low-disk-task-row', 'Needs you: a task that could not start, low disk',
    'A start refused for low disk is a “Could not start” item like any other: the bold kind, “Task &lt;name&gt; · &lt;engine&gt;”, then the service’s refusal text as the reason, here “' + _REASON + '” '
    '(the two numbers are what the service measured when it refused), and a second muted line saying what did not happen: no worker ran and nothing was removed. The words come from one place, the service’s refusal text; '
    'the lead thread (kc4-low-disk-lead-thread) and the background run (kc4-low-disk-background-run) show the same sentence. '
    'Only Dismiss is drawn: Retry on another engine does not help a full disk (another engine writes to the same disk), so it is left off this refusal; after the person frees space the lead is asked in its thread to start the task again. '
    'This item exists only if the refusal happens once a task is stored (the existing could-not-start path, where the card holds the refusal in the core’s words); a refusal before anything is stored leaves no task and is drawn in the lead thread only. Open question for the service (see the audit note).',
    _T, '9. Needs you')

_TN = SECTIONS[_k_idx('needsyou-could-not-start-narrow')][4]
_TN = _k_sub(_TN, 'Crew workers on Codex are not available yet.', _REASON, 2)
_TN = _k_sub(_TN, '<div class="ln">' + _REASON + '</div>', '<div class="ln">' + _REASON + '</div><div class="ln" style="color:var(--t3)">' + _NOWORKER + '</div>', 2)
_TN = _k_sub(_TN, '<span class="btn">Retry on another engine</span><span class="ghost">Dismiss</span>', '<span class="ghost">Dismiss</span>', 2)
_TN = _k_sub(_TN, '<div class="k"><b>Could not start</b></div>', '<div class="k"><b>Could not start</b>' + _PL + '</div>', 2)
_fr('kc4-low-disk-task-row-narrow', 'Needs you in a 320 px panel: a task that could not start, low disk',
    'The same refusal as a card in the 320 px panel: the kind line (“Could not start”, with the Planned mark), the task’s name, the service’s refusal text and the muted line that no worker ran and nothing was removed. '
    'One action, Dismiss, as in kc4-low-disk-task-row. The text wraps; nothing is cut and the card has no engine line.', _TN, '9. Needs you')

# ---------------------------------------------------------------- 2. the lead thread
_L = SECTIONS[_k_idx('needsyou-could-not-start-narrow')][4]
_a = _L.index('<div class="tl">')
_b = _L.index('<div class="ecomp">')
_THREAD = ('<div class="tl"><div class="col"><div class="you">Rename returnTo to next in the session code, and use next in the auth redirect.</div>'
           '<div class="say">I will hand the rename to a worker and keep the redirect for myself.</div>'
           '<div class="steps"><div class="step"><svg class="ic sm" style="color:var(--red)"><use href="#i-x"/></svg><span class="t2">Start task: Rename returnTo to next in the session code</span><span class="fail" style="font-weight:400">Not started</span>' + _PL + '</div>'
           '<div role="alert" style="margin:2px 0 6px 25px;color:var(--t2);font-size:12.5px;line-height:1.5;max-width:560px">' + _REASON + '</div></div>'
           '<div class="say">The worker did not start: the disk is low. No worker ran and nothing was removed. Free some space and tell me, and I will start it again.</div></div></div>')
assert _L.count('<div class="tl">') == 1
_L = _L[:_a] + _THREAD + _L[_b:]
_c = _L.index('<aside class="panel"')
_d = _L.index('</aside>', _c) + len('</aside>')
_L = _L[:_c] + _L[_d:]
_L = _k_sub(_L, '<main class="emain" style="grid-template-columns:minmax(0,1fr) auto">', '<main class="emain" style="grid-template-columns:minmax(0,1fr)">')
_L = _k_sub(_L, '<span class="send" role="button" aria-label="Stop"><svg class="ic" aria-hidden="true"><use href="#i-stop"/></svg></span>', '<span class="send" role="button" aria-label="Send"><svg class="ic" aria-hidden="true"><use href="#i-up"/></svg></span>')
_L = _k_sub(_L, '<span class="pick" style="opacity:.6">', '<span class="pick">', 3)
_fr('kc4-low-disk-lead-thread', 'Lead thread: a start refused for low disk',
    'Where a start refusal appears today: the lead calls crew_start, the service refuses, and the refusal comes back to the lead as the tool’s answer, so the thread shows that step as failed (red mark, “Not started”) with the service’s sentence under it, '
    'word for word: “' + _REASON + '”. No frame drew a start refusal before; the step’s label and the placing of the sentence under it are drawn here, the sentence is the service’s. The lead’s own reply below it is an example of what a lead may say, not code-owned text. '
    'The refusal is meant to come before anything is stored, so there is no task, no lease and no worker, and no row in Needs you: that is why this is the only place the person sees it. '
    'The composer is the ordinary one (the lead’s turn has ended); the person frees space and writes to the lead.', _L, '23. Ledger and starting a crew')

# ---------------------------------------------------------------- 3. the background run
_B = SECTIONS[_k_idx('background-runs')][4]
_ROWC = 'minmax(0,1.3fr) minmax(0,1.2fr) minmax(0,1fr) 190px'
_NEW = ('<div class="apmq" style="grid-template-columns:' + _ROWC + '"><div style="min-width:0"><b>Fix failing CI</b><small>Template: fix failing CI</small></div><span>CI failed on main · 16:20</span>'
        '<span>' + _REASON + '<small style="display:block;color:var(--t3);margin-top:2px;white-space:normal;overflow:visible;text-overflow:clip">' + _NOWORKER + '</small></span><span><span class="st warn">Not started · Disk</span></span></div>')
_FIRST = '<div class="apmq" style="grid-template-columns:' + _ROWC + '"><div style="min-width:0"><b>Fix failing CI</b><small>Template: fix failing CI</small></div><span>CI failed on main · 15:11</span>'
_B = _k_sub(_B, _FIRST, _NEW + _FIRST)
_B = _k_sub(_B, '<div class="frh"><b>Recent runs</b><span class="cwpv">Preview</span></div>', '<div class="frh"><b>Recent runs</b><span class="cwpv">Preview</span>' + _PL + '</div>')
_fr('kc4-low-disk-background-run', 'Background runs: a start refused for low disk',
    'A background crew’s trigger fired (CI failed on main, 16:20) and the start was refused for low disk. The history gets a row, newest first, in the same columns as any run: the crew, what started it, the result and the state. '
    'The result is the service’s refusal text, word for word, with the muted line that no worker ran and nothing was removed; the state is the amber chip “Not started · Disk”, built like “Stopped · Budget” (a state, then one reason word), and it is not Failed. '
    'The row has no spend (no turns, no minutes) because nothing ran. Today a refused background firing writes only an audit row with a fixed word and no text, and no run row exists; this row, and keeping the refusal’s text, is Planned. '
    'The listener never retries: the next firing is a new event, which the guard checks again. The page has no run detail view to draw; the row carries the whole reason. Open question for the service (see the audit note).',
    _B, '22. Digest, trust and background crews')


# ---------------------------------------------------------------- 4. the floor setting
_W = SECTIONS[_k_idx('settings-crew-worker-provider')][4]
_WN = SECTIONS[_k_idx('settings-crew-worker-provider-error-narrow')][4]
_HELP = ('Crew refuses to start a worker when the disk that holds the lead’s folder has less than this free. It only refuses: it deletes nothing to make room. Default 5 GB.')
_INP = 'display:inline-flex;align-items:center;height:30px;box-sizing:border-box;width:84px;padding:0 10px;border:1px solid var(--line2);border-radius:9px;background:var(--main);color:var(--t1);font-family:var(--mono);font-size:12.5px;white-space:nowrap'


def _row(value, state='', err=None, narrow=False, placeholder=False):
    """The floor row. state: '' (value saved), 'dirty' (edited, Save on), 'invalid' (Save off), 'saved'."""
    shell = ' style="grid-template-columns:minmax(0,1fr)"' if narrow else ''
    bad = bool(err) and state == 'invalid'   # a refused value outlines the box; a failed save does not (the value is fine)
    box = _INP + (';border-color:var(--red);box-shadow:inset 0 0 0 1px var(--red)' if bad else '')
    val = '<span style="color:var(--t3)">%s</span>' % value if placeholder else value
    save_on = state in ('dirty',)
    btn = ('<span class="btn" style="height:26px;font-size:12px;padding:0 10px">Save</span>' if save_on else
           '<span class="ghost" style="height:26px;font-size:12px;padding:0 10px;opacity:.5" aria-disabled="true">Save</span>')
    tail = ''
    if state == 'saved':
        tail = '<span role="status" style="display:inline-flex;align-items:center;gap:5px;color:var(--green);font-size:12px"><svg class="ic sm" aria-hidden="true"><use href="#i-check"/></svg>Saved</span>'
    ctl = ('<span style="display:inline-flex;gap:8px;align-items:center;flex-wrap:wrap%s"><span class="inp" role="textbox" aria-label="Free disk space Crew needs, in GB"%s style="%s">%s</span>'
           '<span style="color:var(--t2);font-size:12px">GB</span>%s%s</span>') % (
        ';justify-self:start' if narrow else '', ' aria-invalid="true"' if bad else '', box, val, btn, tail)
    e = ('<p role="alert" style="grid-column:1/-1;margin:0;color:var(--red);font-size:12px;line-height:1.4">%s</p>' % err) if err else ''
    return ('<div class="setrow"%s><div><b>Free disk space Crew needs</b>%s<small>%s</small></div>%s%s</div>' % (shell, _PL.replace('class="cwpv"', 'class="cwpv" style="margin-left:8px"'), _HELP, ctl, e))


_POSTS = '<div class="setrow"><div><b>Posts per member in one run</b>'
_POSTS_N = '<div class="setrow" style="grid-template-columns:minmax(0,1fr)"><div><b>Posts per member in one run</b>'


def _page(base, anchor, row, extra_h, narrow=False):
    h = base
    a = h.index(anchor)
    n = h.index('<div class="setrow"', a + 10)
    h = h[:n] + row + h[n:]
    m = re.search(r'(<div class="app uni has-side collapsed" style="(?:width:640px;)?height:)(\d+)(px">)', h)
    assert m, 'kc4: app height'
    return h[:m.start(2)] + str(int(m.group(2)) + extra_h) + h[m.end(2):]


def _wide(row, extra=80):
    return _page(_W, _POSTS, row, extra)


def _nar(row, extra=170):
    return _page(_WN, _POSTS_N, row, extra, narrow=True)


# the base narrow page carries the worker provider's save error; this frame is about the floor, so it is removed
_a = _WN.index('<p class="wp-error"')
_z = _WN.index('</p>', _a) + 4
_WN = _WN[:_a] + _WN[_z:]
_h0 = int(re.search(r'width:640px;height:(\d+)px', _WN).group(1))
_WN = _WN.replace('width:640px;height:%dpx' % _h0, 'width:640px;height:%dpx' % (_h0 - 24), 1)

_fr('kc4-low-disk-floor-setting', 'Settings › Crew: the free-space floor',
    'A row in Settings › Crew beside the other limits (after “Posts per member in one run”, before Worker provider): “Free disk space Crew needs”, a number in GB (5, the default) and a Save button that is off until the value changes. '
    'The help line says what it does: Crew refuses to start a worker when the disk that holds the lead’s folder has less than this free, and it deletes nothing to make room. The row is Planned: the Settings › Crew page, its other rows and their look are the app’s. '
    'The floor is a personal default, kept on this device, like the other rows on the page; whether a repo rule in .orbyn/crew.json may raise it is not decided.',
    _wide(_row('5')), '10. Settings and joining')
_fr('kc4-low-disk-floor-error-empty', 'Settings › Crew: the floor, nothing entered',
    'The field is empty: the box is outlined in red, “Enter a number of GB.” sits under the row and Save is off. Nothing is sent. The saved floor does not change.',
    _wide(_row('Enter GB', state='invalid', err='Enter a number of GB.', placeholder=True), 110), '10. Settings and joining')
_fr('kc4-low-disk-floor-error-text', 'Settings › Crew: the floor, not a number',
    'The field holds text that is not a number (“five”): “Use a number, like 5.” under the row, Save off, nothing sent. A comma or a unit typed into the box counts as text.',
    _wide(_row('five', state='invalid', err='Use a number, like 5.'), 110), '10. Settings and joining')
_fr('kc4-low-disk-floor-error-zero', 'Settings › Crew: the floor, zero or negative',
    'The field holds 0 (or a negative number such as −2): “Use a number above 0.” under the row, Save off, nothing sent. Zero does not turn the guard off here; whether a person may switch it off is a question for the service (see the audit note). '
    'No upper limit is drawn: the range of a floor is not decided (a volume’s size, or a cap such as 1000 GB), so no “too large” state exists in these frames.',
    _wide(_row('0', state='invalid', err='Use a number above 0.'), 110), '10. Settings and joining')
_fr('kc4-low-disk-floor-saved', 'Settings › Crew: the floor saved',
    'After Save the floor is 8 GB and the row says “Saved” beside it, with Save off again. The service’s answer is what the row shows: the value on screen is the one it stored. The saved floor applies to the next start; a worker already running is never stopped by it.',
    _wide(_row('8', state='saved')), '10. Settings and joining')
_fr('kc4-low-disk-floor-save-failed', 'Settings › Crew: the floor could not be saved',
    'When Save fails, the service’s own message is shown verbatim as plain text under the row (an alert, in the error colour), as for the Worker provider row; here the example is “Couldn’t reach the Orbyn service. The floor was not changed.”. '
    'The typed value (8) stays in the box with Save on, so a second try needs no retyping, and the saved floor is unchanged.',
    _wide(_row('8', state='dirty', err='Couldn’t reach the Orbyn service. The floor was not changed.'), 110), '10. Settings and joining')

_nr = _page(_WN, _POSTS_N, _row('0', state='invalid', err='Use a number above 0.', narrow=True), 110, narrow=True)
_fr('kc4-low-disk-floor-narrow', 'Settings › Crew: the floor in a narrow window (640 px)',
    'At 640 px and below the control sits under the row’s text at its own width, the help line wraps, and the error runs the full width of the row under the control. Drawn with the zero error, the longest state: field, GB, Save and the sentence stay inside the row. '
    'The Worker provider row’s own save error is not part of this frame.', _nr, '10. Settings and joining')

# ---------------------------------------------------------------- insert
_have = {s[1] for s in SECTIONS}
_added = []
for _g, _i, _t, _d, _h, _an in _FRAMES:
    if _i in _have:
        continue
    _pos = _k_idx(_an) + 1
    while _pos < len(SECTIONS) and SECTIONS[_pos][1].startswith('kc4-low-disk-'):
        _pos += 1
    SECTIONS.insert(_pos, (_g, _i, _t, _d, _h))
    _added.append(_i)
_new_ids = [f[1] for f in _FRAMES]
assert len(_new_ids) == len(set(_new_ids)) == 11
_old = [s for s in SECTIONS if s[1] not in set(_new_ids)]
assert _old == [s for s in _K_BEFORE if s[1] not in set(_new_ids)], 'kc4: an existing section changed'
assert all(any(s[1] == i for s in SECTIONS) for i in _new_ids)
print('crew KC4 low disk: new %d: %s' % (len(_added), ', '.join(_added)))
