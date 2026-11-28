"""Crew pass 191: six built-and-tested Crew states that had no frame (app origin/main ea5eee279, git show only, HEAD of repo/orbyn-engineering never moved).

New frames, each right after its sibling and in the sibling's group:
  kc9-skill-proposal-approve-unknown     after kc9-skill-proposal-approve-failed   (A1: the connection failed mid-write, outcome unknown)
  kc9-skill-proposal-review-lesson-changed after kc9-skill-proposal-review-stale   (A2: stale note while the lessons read has not answered)
  kc8-resumed-inbox-narrow               after kc8-resumed-inbox                   (A3: the stopped-twice item in a 320 px panel, Planned for the layout)
  lessons-projects-error                 after lessons-add-error                   (A4: Add a lesson, the projects could not be read)
  lessons-delete-final                   after lessons-deleted                     (A5: Undo no longer taken, the delete is final)
  settings-crew-digest-save-failed       after settings-crew                       (A6: Daily digest time, the save failed)
A7 (an unknown single-kind notification falls back) is skipped on purpose: low priority.

App read (git show only):
  web/src/features/crew/lessons/proposals/{SkillProposalPage.tsx,model.ts,review.test.tsx}
  web/src/features/crew/needsyou/{NeedsYou.tsx,NeedsYouInbox.tsx,assemble.ts,needsyou.css,workerStoppedTwice.test.tsx,panel.test.tsx}
  web/src/features/crew/lessons/{LessonAddPage.tsx,UndoToast.tsx,undo.ts,states.test.tsx,undo.test.tsx}, web/src/product/ui/states.tsx, web/src/styles/base.css
  web/src/features/crew/autopilot/approvals/{DigestTime.tsx,DigestTime.test.tsx,autopilot.css}, web/mock/crew.ts

Every frame is cut from the markup of its sibling, so classes, tokens and shell are the sibling's; only the named pieces change (asserted: the count of every replaced string).
Executed by crew.py (exec in its namespace, LAST). Idempotent: a second exec finds the mark "Pass 191 note." and changes nothing.
Alone: python3 kit/fix_crew_pass_191.py
"""
import os as _os
import re as _re
from html.parser import HTMLParser as _HP191

if 'SECTIONS' not in globals():
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_MARK191 = 'Pass 191 note.'
_SHA191 = 'ea5eee279'
_PRE191 = list(SECTIONS)
_IDS191 = [s[1] for s in _PRE191]
_NEW191 = [  # (new id, sibling id)
    ('kc9-skill-proposal-approve-unknown', 'kc9-skill-proposal-approve-failed'),
    ('kc9-skill-proposal-review-lesson-changed', 'kc9-skill-proposal-review-stale'),
    ('kc8-resumed-inbox-narrow', 'kc8-resumed-inbox'),
    ('lessons-projects-error', 'lessons-add-error'),
    ('lessons-delete-final', 'lessons-deleted'),
    ('settings-crew-digest-save-failed', 'settings-crew'),
]


class _Bal191(_HP191):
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


def _balance191(html):
    p = _Bal191()
    p.feed(html)
    return p.bad, len(p.stack)


def _sub191(s, old, new, count=1):
    n = s.count(old)
    assert n == count, ('pass191: replace count', n, count, old[:110])
    return s.replace(old, new)


def _between191(s, start, end):
    """The text from start (included) up to end (excluded); start occurs once, end at least once after it."""
    assert s.count(start) == 1, ('pass191: start', start[:70], s.count(start))
    a = s.index(start)
    assert end in s[a + len(start):], ('pass191: end', end[:70])
    return s[a:s.index(end, a + len(start))]


def _idx191(i):
    hits = [k for k, s in enumerate(SECTIONS) if s[1] == i]
    assert len(hits) == 1, ('pass191: frame not found once', i, len(hits))
    return hits[0]


_U191 = '<u style="text-underline-offset:2px;color:var(--t1)">%s</u>'
_MUTED191 = 'style="color:var(--t3);font-weight:400"'

# What the review page draws now for these two rows (SkillProposalPage.tsx BasedOn, ALL_PROJECTS and DEFAULT_SELECTION_NOTE in model.ts;
# review.test.tsx "draws the whole text to edit, the proposal's facts and the two acts" asserts the Based on text, the three links and "3 lessons").
_FACTS191 = (
    '<span>Based on</span><b><span ' + _MUTED191 + '>' + _U191 % 'Task 5b2d8a3' + ' and 1 more · ' + _U191 % 'Task 8c1d4f6' + ' · '
    + _U191 % 'Task 3e6a9b0' + ' and 1 more</span> · <span>3 lessons</span></b>'
    '<span>Applies to</span><b>All your projects <span ' + _MUTED191 + '>· Default profile</span></b>')


def _facts191(stage):
    old = _between191(stage, '<span>Based on</span>', '<span>Will be saved in</span>')
    return _sub191(stage, old, _FACTS191)


# ------------------------------------------------------------------ A1
_A1_OLD = 'skills-local refused the write: redirect-checks could not be created (permission denied). Nothing was added. Your text is still here and the proposal is still open.'
_A1_NEW = 'Check that the Orbyn service is running. Whether the skill was added is not known: the proposal is read again, and if it is still open your text is still here.'
_A1_FOOT_OLD = 'Nothing was written. Approve or Try again sends the same text once more.'
_A1_FOOT_NEW = 'It is not known whether the skill was written. Try again sends the same text once more if the proposal is still open.'


def _draw_a1(stage):
    s = _sub191(stage, _A1_OLD, _A1_NEW)
    s = _sub191(s, _A1_FOOT_OLD, _A1_FOOT_NEW)
    return _facts191(s)


# ------------------------------------------------------------------ A2
_A2_OLD = '<b style="font-weight:500">This proposal is stale:</b> it now rests on 2 lessons and needs 3. Go back to dismiss it.'
_A2_NEW = '<b style="font-weight:500">This proposal is stale:</b> a lesson it was based on was deleted or turned off. Go back to dismiss it.'


def _draw_a2(stage):
    s = _sub191(stage, _A2_OLD, _A2_NEW)
    return _facts191(s)


# ------------------------------------------------------------------ A3
_PANEL_OPEN191 = '<div style="padding:6px 10px;display:flex;flex-direction:column;gap:8px;overflow:hidden;min-height:0;flex:1">'
_A3_BAR = ('<div class="cwtool" style="flex-wrap:wrap;padding:8px 20px"><span class="fil on">Needs you 1</span><span class="fil">Stops 1</span>'
           '<span style="margin-left:auto">Risk and reversibility only where the item’s data has them</span></div>')
_A3_BODY = ('<div style="display:flex;flex-direction:column;min-height:0;flex:1;overflow:hidden">'
            '<div style="padding:8px 10px;display:flex;flex-direction:column;gap:8px"><div class="cwcard csm">'
            '<div class="k"><b>Stopped</b></div>'
            '<div class="t">Stopped: its worker stopped twice</div>'
            '<div class="e">Task 7a3e91c</div>'
            '<div class="ln">The worker’s engine stopped with an error. It had already resumed once, so it did not resume again.</div>'
            '<div class="k">Dismiss hides this stop on this device.</div>'
            '<div class="ca"><span class="ghost">Dismiss</span></div></div></div>'
            '<div style="padding:6px 20px 0;color:var(--t3);font-size:12px">A task that resumed after a restart is not listed: it is running again. Its card on the Board says so.</div></div>')


def _draw_a3(wide):
    # the shell, the thread and the 320 px panel are needsyou-could-not-start-narrow's; the wide kc8 frame only supplies the item's words (asserted below)
    for _w in ('Stopped: its worker stopped twice', 'Task 7a3e91c', 'The worker’s engine stopped with an error. It had already resumed once, so it did not resume again.',
               'Dismiss hides this stop on this device.', 'A task that resumed after a restart is not listed: it is running again. Its card on the Board says so.'):
        assert wide.count(_w) == 1, ('pass191: a3 word not in the wide frame', _w)
    stage = SECTIONS[_idx191('needsyou-could-not-start-narrow')][4]
    s = _sub191(stage, 'Crew<span class="cwpv">Preview</span><span class="n">2</span>', 'Crew<span class="cwpv">Preview</span><span class="n">1</span>')
    s = _sub191(s, 'orbyn-engineering<span class="n amber">2</span>', 'orbyn-engineering<span class="n amber">1</span>')
    s = _sub191(s, '<span class="nm">Project icon picker</span><span class="n"><span class="dot amber"></span></span>', '<span class="nm">Project icon picker</span><span class="n">1h</span>')
    a = s.index(_PANEL_OPEN191)
    assert s.count(_PANEL_OPEN191) == 1
    tail = '</aside></main></div></div></div>'
    assert s.endswith(tail), 'pass191: a3 tail'
    return s[:a] + _A3_BAR + _A3_BODY + tail


# ------------------------------------------------------------------ A4
_SHEET191 = '<div class="cwsheet" style="max-width:760px;margin-top:44px">'
_SHEET_TAIL191 = '</div></div></main></div></div></div>'
_A4_BLOCK = ('<div role="alert" style="display:flex;align-items:flex-start;gap:10px;padding:12px 14px;border-radius:12px;background:var(--red-bg);color:var(--t1);font-size:12.5px;line-height:1.45">'
             '<span style="flex:none;margin-top:1px;color:var(--red)"><svg class="ic sm" aria-hidden="true"><use href="#i-alert"/></svg></span>'
             '<span style="display:flex;flex-direction:column;flex:1;min-width:0"><b style="font-weight:500">Can’t read the projects</b>'
             '<span style="color:var(--t2)">The service is unavailable.</span><span style="color:var(--t3)">Details</span></span>'
             '<span class="ghost" style="height:26px;font-size:12px;padding:0 10px;flex:none">Retry</span></div>')


def _draw_a4(stage):
    a = stage.index(_SHEET191) + len(_SHEET191)
    assert stage.count(_SHEET191) == 1 and stage.endswith(_SHEET_TAIL191), 'pass191: a4 shape'
    s = stage[:a] + _A4_BLOCK + _SHEET_TAIL191
    return _sub191(s, 'style="height:820px"', 'style="height:820px"')


# ------------------------------------------------------------------ A5
_A5_TOAST = ('<div class="toast" role="status" aria-label="lesson not found" style="overflow:hidden"><span>lesson not found</span></div>')


def _draw_a5(stage):
    tail = '</main></div></div></div>'
    assert stage.endswith(tail) and '<div class="toast"' not in stage, 'pass191: a5 shape'
    s = stage[:-len(tail)] + _A5_TOAST + tail
    return _sub191(s, 'style="height:1160px"', 'style="height:1200px"')


# ------------------------------------------------------------------ A6
_DIGEST_OLD = ('<div class="setrow"><div><b>Daily digest</b><small>What merged, what is waiting for your review and what was reverted, sent once a day in your local time.</small></div>'
               '<span class="sv">17:00</span></div>')
_DIGEST_NEW = (_DIGEST_OLD[:-len('</div>')]
               + '<p role="alert" style="grid-column:1/-1;margin:0;color:var(--red);font-size:12px;line-height:1.4">Could not save the daily digest time.</p></div>')


def _draw_a6(stage):
    s = _sub191(stage, _DIGEST_OLD, _DIGEST_NEW)
    return _sub191(s, 'style="height:1510px"', 'style="height:1540px"')


_DRAW191 = {
    'kc9-skill-proposal-approve-unknown': _draw_a1,
    'kc9-skill-proposal-review-lesson-changed': _draw_a2,
    'kc8-resumed-inbox-narrow': _draw_a3,
    'lessons-projects-error': _draw_a4,
    'lessons-delete-final': _draw_a5,
    'settings-crew-digest-save-failed': _draw_a6,
}

# ------------------------------------------------------------------ the captions
_P191 = 'web/src/features/crew/lessons/proposals/'
_SAMPLE191 = ' Sample data: the repository, tasks, lessons, counts and dates are examples.'
_READ191 = ' App read at origin/main ' + _SHA191 + ' (git show only, the app checkout never moved; tests read, not run). The picture was compared with the code and the tests, not with the running app.'

_META191 = {
    'kc9-skill-proposal-approve-unknown': (
        'Settings › Crew › Proposed skill: could not add it, outcome not known',
        'Beta: built in the web and tested (read at origin/main ' + _SHA191 + '). Approve was pressed and the connection failed before an answer came, so the write may or may not have reached the service, and the page does not say that nothing was added. '
        'The red banner is titled “Can’t add the skill” and reads “Check that the Orbyn service is running. Whether the skill was added is not known: the proposal is read again, and if it is still open your text is still here.” '
        'Try again sends the same text once more; the box keeps what you edited; the footer reads “It is not known whether the skill was written. Try again sends the same text once more if the proposal is still open.” '
        'A refusal from the service reads “Nothing was added…” and “Nothing was written…” instead (kc9-skill-proposal-approve-failed). '
        'Test (' + _P191 + 'review.test.tsx “says the outcome is unknown, not that nothing was added, when the connection failed mid-write”): the title, “Whether the skill was added is not known”, that neither “Nothing was added.” nor “Nothing was written.” is drawn, and a second read of the proposals. '
        'Not asserted by any test, read from the code only: the opening sentence, and the footer sentence (SkillProposalPage.tsx refusal(), model.ts UNKNOWN_FOOT). '
        'After the second read, a proposal that is no longer open makes the page draw nothing (code, not asserted). '
        'The facts rows are the review page as the app draws it now: each task id links to its thread, then “3 lessons”; Applies to reads “All your projects · Default profile” (SkillProposalPage.tsx BasedOn, model.ts; review.test.tsx “draws the whole text to edit, the proposal’s facts and the two acts”). '
        'The older kc9 frames still draw the count first, a Planned pill on the task ids and “joins the Default selection”; they are not changed here (see the pass 191 audit note).'
        + _SAMPLE191 + _READ191 + ' ' + _MARK191),
    'kc9-skill-proposal-review-lesson-changed': (
        'Settings › Crew › Proposed skill: stale, the lessons not read yet',
        'Beta: built in the web and tested (read at origin/main ' + _SHA191 + '). The stale review while the repository’s lessons read has not answered, so the page cannot count the lessons the proposal still rests on. '
        'The amber note’s bold first sentence is “This proposal is stale:” and the rest reads “a lesson it was based on was deleted or turned off. Go back to dismiss it.” (the counted sentence, “it now rests on 2 lessons and needs 3”, is kc9-skill-proposal-review-stale). '
        'Based on reads “3 lessons” with no “now” and no “when it was proposed”, because no active count is known. Approve is off and there is no sentence beside it, as in the counted frame; Cancel stays on; the text can still be read and edited. '
        'Test (' + _P191 + 'review.test.tsx “says a lesson was deleted or turned off while the lessons read has not answered”): the whole note, that “now rests on” is not drawn, and “3 lessons”; the sibling test asserts Approve disabled for the counted case, and the same disabled rule (SkillProposalPage.tsx, can_approve) applies here (not asserted for this state). '
        'The facts rows are the review page as the app draws it now (Based on, then “3 lessons”; Applies to “All your projects · Default profile”), as in kc9-skill-proposal-approve-unknown.'
        + _SAMPLE191 + _READ191 + ' ' + _MARK191),
    'kc8-resumed-inbox-narrow': (
        'Needs you in a 320 px panel: a task whose worker stopped twice (Planned)',
        'Planned for the layout. The same stopped-twice item as kc8-resumed-inbox, as a card in the 320 px Crew panel; the words are the app’s (assemble.ts workerStoppedTwiceItems, STOP_HINT; NeedsYou.tsx NeedsCard). '
        'Top to bottom: the filter chips “Needs you 1” and “Stops 1” with the rule sentence, then one card: the kind “Stopped”, the title “Stopped: its worker stopped twice”, “Task 7a3e91c”, the service’s sentence (or the design’s “The worker’s engine stopped with an error. It had already resumed once, so it did not resume again.” when the service sends none), “Dismiss hides this stop on this device.” and Dismiss alone; under the list, “A task that resumed after a restart is not listed: it is running again. Its card on the Board says so.” '
        'The inbox draws cards below 480 px of its own width (NeedsYou.tsx NARROW, useNarrow). '
        'Why Planned for the layout and not Beta: the wide row’s tests are web/src/features/crew/needsyou/workerStoppedTwice.test.tsx (“is a Stops row with its task, the service’s sentence, the hint and Dismiss alone”, “counts in the Stops chip and the inbox total”, “says under the list that a task that resumed again is not listed”) and they render the wide row; panel.test.tsx “draws one card per item in a narrow panel, with the kind first and no rank” sets a 320 px width but for other kinds (the crew-held-account scenario). No test renders this item at a narrow width, so what the card shows for it is read from the code, not asserted. '
        'The shell around the panel (sidebar, thread, panel tabs) is the one needsyou-could-not-start-narrow draws; the thread behind it is that frame’s, not part of this claim. The kc8 wide frame’s own “Planned, not built” caption is older than the app and is not changed here (see the pass 191 audit note).'
        + _SAMPLE191 + _READ191 + ' ' + _MARK191),
    'lessons-projects-error': (
        'Add a lesson: can’t read the projects',
        'Beta: built in the web and tested (read at origin/main ' + _SHA191 + '). The Add a lesson page when the project list cannot be read: the page card holds one red block, “Can’t read the projects”, the reason in words (here “The service is unavailable.”; when the service cannot be reached it reads “Check that the Orbyn service is running.”), a Details line that opens the error code, and Retry. '
        'The form is not drawn, because no project is known yet; no lessons route is read until the projects are. Retry reads the projects again and, once they answer, the page draws the form. '
        'Test (web/src/features/crew/lessons/states.test.tsx “says Can’t read the projects, and its Retry reads the projects again”): the title, the service’s sentence, no “Lesson text” box, Retry, and a second read of the projects. The Details line and its code are the shared ErrorState’s (web/src/product/ui/states.tsx), not asserted here. '
        'The lesson’s own page (LessonCardPage.tsx) draws the same block by the same code in the same state; no test names it, so no frame is drawn for it. The block is the one capacity-projects-error draws. '
        'The sentence is the test’s own sample of a service message; the app shows whatever the service says.'
        + _SAMPLE191 + _READ191 + ' ' + _MARK191),
    'lessons-delete-final': (
        'Settings › Crew › Lessons: delete, Undo no longer taken',
        'Beta: built in the web and tested (read at origin/main ' + _SHA191 + '). Undo was pressed after the service had closed its window, so the service answered 404: the Undo toast closes and a plain toast shows the service’s own message. '
        'The list is as lessons-deleted draws it (the lesson is gone, 5 of 50); nothing on the page changes except the toast. Code: UndoToast.tsx closes the Undo on a 404 and pushes the message through the shared toast; a lost connection or a 5xx leaves Undo open instead. '
        'Test (web/src/features/crew/lessons/undo.test.tsx “says the delete is final when the service no longer takes it back”): the service’s message is the one toast pushed and the Undo is closed. The test stubs the service with its own sentence, “That delete is final now.”; the real service answers 404 not_found for an Undo it no longer takes, and its message is the error type’s own, “lesson not found” (crates/orbyn-core/src/error.rs, NotFound, and public_message; crates/orbyn-core/src/crew/tests/lessons_person.rs asserts the 404 and the code, not the message). The picture draws that message, because it is what the app would show; the app has no sentence of its own for this case (see the pass 191 audit note). '
        'Not asserted: the toast’s look and the list under it (the test reads the toast store, not the page).'
        + _SAMPLE191 + _READ191 + ' ' + _MARK191),
    'settings-crew-digest-save-failed': (
        'Settings › Crew: Daily digest, the save failed',
        'Beta for the Daily digest row; every other row is settings-crew, unchanged. Read at origin/main ' + _SHA191 + '. The row after a save of the digest time failed: a red line under the row says that the save failed, and the stored time stays shown (17:00 here), not the one that was typed. '
        'The line reads “Could not save the daily digest time.”, which is the dev mock’s message for a failed write (web/mock/crew.ts, crew-digest-save-fail); the row prints whatever message the service sends, and the service’s message for a store failure is “Orbyn hit an internal error. Check the service log.” (crates/orbyn-core/src/error.rs public_message). '
        'Test (web/src/features/crew/autopilot/approvals/DigestTime.test.tsx “says plainly that a save failed and leaves the stored time shown”): an alert with that sentence, and the field still reading 17:00. '
        'In the app the value is a native time field (DigestTime.tsx; its own comment says the design draws no time control) with a border only on hover or focus; this frame keeps settings-crew’s value box. The line is the full width of the row (autopilot.css .dg-error, danger colour, 12 px). '
        'A read that fails with no stored time draws the same kind of line (the read’s message), and the first-time line “Nothing is sent until you save a time…” is a different state; neither is drawn here.'
        + _SAMPLE191 + _READ191 + ' ' + _MARK191),
}


def _check_caption191(i, c):
    assert '<' not in c and '>' not in c, ('pass191: raw angle bracket in the caption', i)
    assert '—' not in c, ('pass191: em dash in the caption', i)
    assert c.count(_MARK191) == 1, ('pass191: the mark', i)
    assert c.startswith('Beta') or c.startswith('Planned for the layout.'), ('pass191: the status opens the caption', i)


def _stage191(s):
    a = s.index('<div class="stage">') + len('<div class="stage">')
    return s[:a], s[a:]


# ------------------------------------------------------------------ apply
_HITS191 = [s for s in SECTIONS if s[1] in {n[0] for n in _NEW191}]
if _HITS191:
    assert len(_HITS191) == len(_NEW191), 'pass191: only some new frames present'
    assert all(_MARK191 in s[3] for s in _HITS191), 'pass191: a new frame is present without its mark'
    print('crew pass 191: already applied, nothing to do')
else:
    # a sibling's picture is its own text after the caption; in SECTIONS the picture is the tuple's fifth item
    for _new, _sib in _NEW191:
        assert _new not in _IDS191, 'pass191: the new id was found before it was added'
        _k = _idx191(_sib)
        _g, _i, _t, _d, _s = SECTIONS[_k]
        _pic = _DRAW191[_new](_s)
        assert _pic != _s, ('pass191: the picture did not change', _new)
        _title, _cap = _META191[_new]
        _check_caption191(_new, _cap)
        _bal = _balance191(_pic)
        _ref = SECTIONS[_idx191('needsyou-could-not-start-narrow')][4] if _new == 'kc8-resumed-inbox-narrow' else _s
        assert _bal == _balance191(_ref), ('pass191: html.parser balance differs from the frame it is cut from', _new, _bal, _balance191(_ref))
        SECTIONS.insert(_idx191(_sib) + 1, (_g, _new, _title, _cap, _pic))

    # ids stable: no existing id removed or reordered, only the new ones added, each right after its sibling
    _ids191 = [s[1] for s in SECTIONS]
    assert len(SECTIONS) == len(_PRE191) + len(_NEW191), ('pass191: count', len(SECTIONS), len(_PRE191))
    assert len(_ids191) == len(set(_ids191)), 'pass191: duplicate id'
    assert [i for i in _ids191 if i not in {n[0] for n in _NEW191}] == _IDS191, 'pass191: an existing id moved or went missing'
    for _new, _sib in _NEW191:
        assert _ids191.index(_new) == _ids191.index(_sib) + 1, ('pass191: not right after its sibling', _new)
    # nothing else changed
    _by191 = {s[1]: s for s in SECTIONS}
    for _old in _PRE191:
        assert _by191[_old[1]] == _old, ('pass191: another section changed', _old[1])
    print('crew pass 191: %s added; %d screens, ids stable, nothing removed' % (', '.join(n[0] for n in _NEW191), len(SECTIONS)))
