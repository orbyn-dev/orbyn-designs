"""Crew pass 150: the Designer's KC5 rulings of 2026-11-24 (parked-designer.md, items 1 to 10), drawn on the Lessons frames.
App read only through `git show origin/main:<path>` on repo/orbyn-engineering (web/src/features/crew/lessons, docs/crew-lessons.md); HEAD never moved.

Executed by crew.py (exec in its namespace, LAST). Alone: python3 kit/fix_crew_pass_150.py

What changes (ids listed in the audit note, audit/pass-150-crew-kc5-rulings-2.md):
  1 fingerprint and Seen rows stay as design intent, captioned "not in the read yet" (lessons-card, lessons-left-out; the new frames omit them)
  2 a correction reads "Your correction" with the task id as the link; no "Your answer / Your override / Finding edited"
  3 lessons-add-saved: "Added by you · no task, escape or revert behind it"
  4 lessons-promote-refused: the banner names no path
  5 lessons-left-out: "Left out of 1 brief: it matched that task’s checks." count only (task and time dropped)
  6 the "Edited" row is now "Updated" (updated_at; it also moves on turn off, turn on and promote)
  7 lessons-deleted-undo caption: the list draws its own toast from undo_until, with the countdown bar and role=status
  8 three new frames cut from lessons-card: lessons-card-not-in-brief-cap, -skill, -switch-off
  9 lessons-from-escape / -from-revert: Source reads "Escape <id>" / "Revert <id>" as the link, no display name
 10 "What happened" rows use the shorter sentences the build has
  Also: the six list frames get a caption sentence that their source lines (task titles, the kind of correction) are not in the read yet (pictures unchanged);
  no "@ v1xx" stamp exists in any lessons-* or kc9-skill-proposal-* frame (asserted).

Every replacement asserts its number of occurrences; sections not named are asserted equal before and after; ids and order of existing sections are asserted stable.
Idempotent: a second exec finds its marker and does nothing.
"""
import os as _os
import re as _re150
from html.parser import HTMLParser as _HP150

if 'SECTIONS' not in globals():
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

if any(_s[1] == 'lessons-card-not-in-brief-cap' for _s in SECTIONS):
    print('crew pass 150: already applied, nothing to do')
else:
    _B = list(SECTIONS)
    _T = set()

    def _k(i):
        for _n, _s in enumerate(SECTIONS):
            if _s[1] == i:
                return _n
        raise AssertionError(('pass150: no section', i))

    def _sub(i, field, old, new, count=1):
        n = _k(i)
        s = list(SECTIONS[n])
        assert s[field].count(old) == count, ('pass150', i, field, s[field].count(old), count, old[:120])
        s[field] = s[field].replace(old, new)
        SECTIONS[n] = tuple(s)
        _T.add(i)

    def _rx(i, field, pat, new, count=1):
        n = _k(i)
        s = list(SECTIONS[n])
        found = len(_re150.findall(pat, s[field]))
        assert found == count, ('pass150 rx', i, field, found, count, pat[:100])
        s[field] = _re150.sub(pat, new, s[field])
        SECTIONS[n] = tuple(s)
        _T.add(i)

    # ---- no stale version stamp anywhere in the two groups (asserted, nothing to remove in the designs)
    for _s in SECTIONS:
        if _s[1].startswith(('lessons-', 'kc9-skill-proposal-')):
            assert not _re150.search(r'@ ?v1\d\d', ' '.join(_s)), ('pass150: stale stamp', _s[1])

    _U = '<u style="text-underline-offset:2px;color:var(--t1)">%s</u>'
    _WH = 'The lesson is the words you typed, capped, and it is marked as yours.'

    # ================================================================ 2, 10: correction frames
    _CORR = ['lessons-edit', 'lessons-edit-saving', 'lessons-edit-error', 'lessons-edit-refused', 'lessons-edit-saved', 'lessons-edit-narrow',
             'lessons-promote-confirm', 'lessons-promote-refused', 'lessons-disabled', 'lessons-from-correction', 'lessons-move-back-confirm']
    for _i in _CORR:
        _rx(_i, 4, r'(<u style="text-underline-offset:2px;color:var\(--t1\)">Task [0-9a-f]+</u>) · (?:Your answer|Your override|Finding edited) · [^<]*</b>', r'\1</b>')
        _rx(_i, 4, r'(<span>What happened</span><b>)[^<]*(</b>)',
            lambda m, _p=(_i in ('lessons-from-correction', 'lessons-move-back-confirm')): m.group(1) + _WH + (' Crew never promotes one by itself.' if _p else '') + m.group(2))
    for _i in ('lessons-promote-confirm', 'lessons-move-back-confirm'):
        _rx(_i, 4, r'Your correction · (?:Your answer|Your override) · [^<]*<', 'Your correction<')

    # ================================================================ 6: Edited -> Updated (updated_at)
    _UPD = {   # frame: what updated_at shows (the frame's own Learned moment unless the lesson was changed later)
        'lessons-add-saved': 'Sun 8 Nov, 09:20', 'lessons-card': 'Sat 7 Nov, 14:20', 'lessons-left-out': 'Sat 7 Nov, 14:20',
        'lessons-disabled': 'Thu 5 Nov, 08:15',   # turned off after the last brief that carried it (Wed 4 Nov, 10:12)
        'lessons-edit': 'Sat 7 Nov, 16:12', 'lessons-edit-saving': 'Sat 7 Nov, 16:12', 'lessons-edit-error': 'Sat 7 Nov, 16:12',
        'lessons-edit-refused': 'Sat 7 Nov, 16:12', 'lessons-edit-narrow': 'Sat 7 Nov, 16:12', 'lessons-promote-confirm': 'Sat 7 Nov, 16:12',
        'lessons-promote-refused': 'Sat 7 Nov, 16:30',
        'lessons-from-correction': 'Thu 5 Nov, 10:51', 'lessons-move-back-confirm': 'Thu 5 Nov, 10:51',   # the moment it was promoted
        'lessons-from-escape': 'Sat 7 Nov, 15:40', 'lessons-from-revert': 'Fri 30 Oct, 11:05',
    }
    for _i, _m in _UPD.items():
        _sub(_i, 4, '<span>Edited</span><b>Not edited</b>', '<span>Updated</span><b>%s</b>' % _m)
    _sub('lessons-edit-saved', 4, '<span>Edited</span><b>You, Sun 8 Nov, 09:12</b>', '<span>Updated</span><b>Sun 8 Nov, 09:12</b>')

    # ================================================================ 1, 5, 10: fingerprint frames
    for _i in ('lessons-card', 'lessons-left-out'):
        _sub(_i, 4, (_U % 'Task 5b2d8a3, Task 91c4e07') + ' · Use next in the auth redirect</b>', (_U % 'Task 5b2d8a3') + ', ' + (_U % 'Task 91c4e07') + '</b>')
        _sub(_i, 4, 'on 2 tasks of this repository within 60 days. The text is built', 'on 2 or more tasks of this repository within 60 days. The text is built')
    _sub('lessons-left-out', 4, '1 brief: ' + (_U % 'Task 4d2a9f6') + ', Sun 8 Nov, 09:02. That task started without it', '1 brief. That task started without it')

    # ================================================================ 3: added by hand
    _sub('lessons-add-saved', 4, 'Added on the Lessons page · no task, escape or revert behind it', 'Added by you · no task, escape or revert behind it')
    _sub('lessons-add-saved', 4, 'You typed this lesson on the Lessons page on Sun 8 Nov, 09:20. Nothing was learned from a task.', _WH)

    # ================================================================ 4: promotion refused, no path named
    _sub('lessons-promote-refused', 4, 'It names the path web/nav/redirect.ts, and a lesson for all repositories may name a path class, never a path. Edit the text, then promote it.',
         'It names a path, so it can’t apply to all repositories. Edit the text first.')

    # ================================================================ 9, 10: escape and revert source rows
    _sub('lessons-from-escape', 4, (_U % 'Rename the legacy returnTo helper') + ' · Escape 9be4410 · confirmed by you</b>', (_U % 'Escape 9be4410') + '</b>')
    _sub('lessons-from-escape', 4, 'You confirmed this escape on Sat 7 Nov, 15:40. The merge removed the old helper and old returnTo links stopped redirecting; Crew reverted it. The text is the escape’s own recorded reason.',
         'You confirmed this escape on Sat 7 Nov, 15:40. The text is the escape’s own recorded reason.')
    _sub('lessons-from-revert', 4, (_U % 'Revert 3b9f2c1') + ' · Switch the date helper to Intl.DateTimeFormat</b>', (_U % 'Revert 3b9f2c1') + '</b>')

    # ================================================================ 8: three new frames, cut from the card
    _card = SECTIONS[_k('lessons-card')][4]
    for _row in ('<span>Fingerprint</span><b>1 failing check · ended: failed · what failed: web/nav/redirect.test.ts › keeps next inside the app</b>',
                 '<span>Seen</span><b>On 2 tasks of orbyn-engineering within 60 days</b>'):
        assert _card.count(_row) == 1
        _card = _card.replace(_row, '')
    _ST = '<span>State</span><b>On: goes into briefs</b>'
    _GIVEN = '<span>Given to</span><b>A worker, as text added to its brief after the route is chosen, among at most 5 lessons. The text is marked as data and grants no permission</b>'
    _GIVEN_NEW = '<span>Given to</span><b>Not in the next brief, so no worker gets it yet. When one does, it is text added after the route is chosen, among at most 5 lessons, marked as data and granting no permission</b>'
    assert _card.count(_ST) == 1 and _card.count(_GIVEN) == 1
    _P150 = 'Planned, not built: '
    _COMMON = ('a lesson that is on but will not reach the next brief: its card says why in the State row, in one sentence, and the Given to row says no worker gets it yet. The lesson stays on and stays readable; '
               'nothing is deleted or turned off, and it is not the left-out case (lessons-left-out), which is about one task’s checks. The card is lessons-card with two changes only: the State and Given to rows; '
               'the Fingerprint and Seen rows are left out here, because the read carries neither. The wording is the Designer’s ruling of 2026-11-24 (KC5 item 8); the build’s own sentences for these states differ, and the build follows this ruling. ')
    _TAIL = (' Sample data: the repository, tasks, escapes, reverts, lessons, counts and dates are examples. Source: Crew gap KC5 (docs/crew.md, Kiro Crew features; parity row M25) and Engineering 2’s KC5 design note, ruled 2026-11-23. '
             'Sources: Kiro Crew docs, reviewed for ideas, nothing copied. Pass 150: KC5 rulings of 2026-11-24.')
    _NEW = []
    for _id, _title, _why, _extra in (
        ('lessons-card-not-in-brief-cap', 'A lesson: on, not in the next brief, over the limit (Planned)', 'this repository is over the 5-lesson limit for a brief.',
         'A brief carries at most 5 lessons, the newest first, so an older lesson waits outside it while others fill the five places. '),
        ('lessons-card-not-in-brief-skill', 'A lesson: on, not in the next brief, now a skill (Planned)', 'it is now a skill.',
         'A lesson that became a skill (approved from a skill proposal) leaves briefs while that skill exists; the list says “Now a skill” on its row. '),
        ('lessons-card-not-in-brief-switch-off', 'A lesson: on, not in the next brief, lessons switched off here (Planned)', 'lessons are switched off for this repository.',
         'The repository’s switch stops delivery only; learning continues and the lesson stays on (lessons-use-off). '),
    ):
        _st = '<span>State</span><b>On, not in the next brief: %s</b>' % _why
        _stage = _card.replace(_ST, _st).replace(_GIVEN, _GIVEN_NEW)
        _NEW.append(('32. Lessons', _id, _title, _P150 + _COMMON + _extra + 'The State row reads “On, not in the next brief: ' + _why + '”' + _TAIL, _stage))
    for _g, _i, _t, _d, _s in _NEW:
        assert 'Fingerprint' not in _s and 'Seen</span>' not in _s and _t.endswith('(Planned)') and '—' not in _d + _s

    # ================================================================ captions
    def _cap(i, old, new, count=1):
        _sub(i, 3, old, new, count)

    _END = ' Sample data:'
    _cap('lessons-card', 'A repeated-failure lesson also shows the fingerprint', 'A repeated-failure lesson also shows, as design intent that is not in the read yet, the fingerprint')
    _cap('lessons-card', _END, ' Pass 150: the Fingerprint row and the Seen row (“on 2 tasks within 60 days”) are not in the read yet: Lesson has no fingerprint or seen count and evidence is ids only, so the build omits them and they stay here as design intent. '
         'The Source row is the evidence ids as links, with no display name. “What happened” has the build’s sentence (“2 or more tasks”). The label is Updated, the lesson’s updated_at, which a turn off, a turn on or a promotion moves too; there is no separate edit moment. '
         'The three States for a lesson that is on but not in the next brief are drawn in lessons-card-not-in-brief-cap, -skill and -switch-off.' + _END)
    _cap('lessons-left-out', '” and names the task.', '” and counts the briefs only: the read carries left_out_of as a count, so the task and time of the brief are not drawn.')
    _cap('lessons-left-out', _END, ' Pass 150: the Left out row reads “1 brief. That task started without it”; the Fingerprint and Seen rows are not in the read yet (see lessons-card); Source shows ids only; the label is Updated.' + _END)
    _cap('lessons-from-correction', '(an answer, an override, or an edited or dismissed finding)', '(the card does not say which kind of correction it was)')
    _cap('lessons-from-correction', _END, ' Pass 150: the source reads “Your correction” with the task id as the link; the read has no subtype and no task title. “What happened” is the build’s sentence; the moment of the promotion is the Updated row (updated_at).' + _END)
    _cap('lessons-from-escape', 'The source link names the escape as the escape log does and opens it.', 'The source link reads “Escape <id>” and opens it; the read carries ids only, so there is no display name.')
    _cap('lessons-from-escape', 'Pass 146: the source line also names the escape by its merge (9be4410), as the escape log does;', 'Pass 146: the escape is named by its merge (9be4410), as the escape log does;')
    _cap('lessons-from-escape', _END, ' Pass 150: “What happened” is the shorter sentence the build has (the merge story is not drawn); the label is Updated.' + _END)
    _cap('lessons-from-revert', _END, ' Pass 150: the Source row reads “Revert <id>” as the link, with no display name (the read carries ids only); the label is Updated.' + _END)
    _cap('lessons-add-saved', _END, ' Pass 150: a lesson with source person and no evidence ids reads “Added by you · no task, escape or revert behind it”; one with a task id reads “Your correction”. This is derived in the client from the evidence ids; no new field. “What happened” is the build’s sentence; the label is Updated.' + _END)
    _cap('lessons-promote-refused', 'so a lesson that names one (here web/nav/redirect.ts) is refused until you edit the text. The banner says so and offers Edit. The wording is a proposal; the rule is the lead’s ruling for KC5.',
         'so a lesson that names one is refused until you edit the text. The banner says so and offers Edit. It does not name the path: the read carries names_path as a yes or no only. The wording is the Designer’s ruling of 2026-11-24: “It names a path, so it can’t apply to all repositories. Edit the text first.”')
    _cap('lessons-deleted-undo', 'It is the app’s toast (components.html, Toasts and banners), at the bottom right of the window;',
         'The list draws its own toast, from the service’s undo_until, with the countdown bar and role=status (ruled 2026-11-24); the app’s shared toast has no countdown. It sits at the bottom right of the window;')
    _cap('lessons-edit-saved', 'Edited names you with the time.', 'Updated shows the time of the save (updated_at; a later turn off or promotion moves it too, there is no separate edit moment).')
    _CORR_CAP = (' Pass 150: Source reads the task id as a link and nothing else, and the Learned from chip says “Your correction”; the read has no subtype (answer, override, finding) and no task title, so none is drawn. '
                 '“What happened” is the build’s sentence. The label is Updated (updated_at), not Edited.')
    for _i in ('lessons-edit', 'lessons-edit-saving', 'lessons-edit-error', 'lessons-edit-refused', 'lessons-edit-narrow', 'lessons-edit-saved', 'lessons-promote-confirm', 'lessons-promote-refused', 'lessons-disabled', 'lessons-move-back-confirm'):
        _cap(_i, _END, _CORR_CAP + _END)
    _LIST = ['lessons-list', 'lessons-use-off', 'lessons-hidden', 'lessons-list-narrow', 'lessons-deleted-undo', 'lessons-deleted']
    for _i in _LIST:
        _cap(_i, _END, ' Pass 150: the source lines in the rows (a task’s title, the kind of correction such as answer, override or finding, “promoted by you”, an escape’s path class) are design intent and not in the read yet; the built list shows the source word, the date learned and the use only. The card says “Your correction” with the task id and nothing more.' + _END)

    # ================================================================ place the new frames after lessons-left-out
    _at = _k('lessons-left-out')
    SECTIONS[_at + 1:_at + 1] = _NEW

    # ================================================================ checks
    class _Bal(_HP150):
        def __init__(self):
            super().__init__(convert_charrefs=True)
            self.st, self.bad = [], 0

        def handle_starttag(self, t, a):
            if t in ('div', 'span'):
                self.st.append(t)

        def handle_endtag(self, t):
            if t in ('div', 'span'):
                if self.st and self.st[-1] == t:
                    self.st.pop()
                else:
                    self.bad += 1

    _newids = {f[1] for f in _NEW}
    _byid = {s[1]: s for s in _B}
    for _s in SECTIONS:
        if _s[1] in _newids or _s[1] in _T:
            _b = _Bal()
            _b.feed(_s[4])
            assert not _b.st and not _b.bad, ('pass150: unbalanced', _s[1])
    assert [s[1] for s in _B] == [s[1] for s in SECTIONS if s[1] not in _newids], 'pass150: ids or order changed'
    assert len(SECTIONS) == len(_B) + 3 and len({s[1] for s in SECTIONS}) == len(SECTIONS)
    for _s in SECTIONS:
        if _s[1] in _newids:
            continue
        if _s[1] in _T:
            assert _s != _byid[_s[1]], ('pass150: listed but unchanged', _s[1])
        else:
            assert _s == _byid[_s[1]], ('pass150: an unlisted section changed', _s[1])
    for _i in _LIST:   # captions only: the picture is the same
        assert SECTIONS[_k(_i)][4] == _byid[_i][4], ('pass150: list picture must not change', _i)
    _bad = ('Your answer', 'Your override', 'Finding edited', 'Not edited', '<span>Edited</span>', 'Use next in the auth', 'Task 4d2a9f6', 'Rename the legacy returnTo helper', 'Switch the date helper to Intl')
    for _i in _CORR + ['lessons-card', 'lessons-left-out', 'lessons-from-escape', 'lessons-from-revert', 'lessons-add-saved'] + sorted(_newids):
        for _w in _bad:
            assert _w not in SECTIONS[_k(_i)][4], ('pass150: left over', _i, _w)
    assert 'web/nav/redirect.ts, and a lesson' not in SECTIONS[_k('lessons-promote-refused')][4]
    assert SECTIONS[_k('lessons-promote-refused')][4].count('It names a path, so it can’t apply to all repositories. Edit the text first.') == 1
    assert SECTIONS[_k('lessons-left-out')][4].count('Left out of 1 brief: it matched that task’s checks.') == 1
    print('crew pass 150: changed %d sections, added %d (%s); screens %d' % (len(_T), len(_NEW), ', '.join(sorted(_newids)), len(SECTIONS)))
