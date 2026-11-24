"""Crew pass 156: the Designer's rulings on the Lessons list rows and two card captions, drawn on the Lessons frames.
App read only through `git show origin/main:<path>` on repo/orbyn-engineering (web/src/features/crew/lessons: LessonsList.tsx, LessonCard.tsx, LessonParts.tsx, model.ts); HEAD never moved.

Executed by crew.py (exec in its namespace, LAST). Alone: python3 kit/fix_crew_pass_156.py

What changes (ids listed in the audit note, audit/pass-156-crew-lessons-rows.md):
  1 every Lessons list row (lessons-list, -use-off, -hidden, -list-narrow, -deleted-undo, -deleted, and the lists embedded in the eight kc9-skill-proposal-* frames
    that draw one) shows the source line the card uses: the evidence ids only. A correction reads its task id; a repeated failure its task ids; an escape "Escape <id>".
    No task title, no kind of correction (answer, override, finding), no fingerprint line, no path class, no "promoted by you".
  2 a revert's Source is plain text ("Revert 3b9f2c1"), not underlined: no revert page exists. Task ids link to the task's thread, Escape ids to the Escapes page (captions say so).
  3 lessons-card-not-in-brief-cap: the State row gets the build's second sentence.
  4 lessons-card-not-in-brief-switch-off caption: use_lessons is read from the lessons list read already on the page.

Every replacement asserts its number of occurrences; sections not named are asserted equal before and after; ids and order are asserted stable; no section is added.
Idempotent: a second exec finds its marker and does nothing.
"""
import os as _os
import re as _re156
from html.parser import HTMLParser as _HP156

if 'SECTIONS' not in globals():
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_MARK156 = 'On, but over the cap: readable under Hidden, never in a brief.'
if any(_MARK156 in _s[4] for _s in SECTIONS if _s[1] == 'lessons-card-not-in-brief-cap'):
    print('crew pass 156: already applied, nothing to do')
else:
    _B = list(SECTIONS)
    _T = set()
    _PIC = set()   # sections whose picture changes

    def _k(i):
        for _n, _s in enumerate(SECTIONS):
            if _s[1] == i:
                return _n
        raise AssertionError(('pass156: no section', i))

    def _sub(i, field, old, new, count=1):
        n = _k(i)
        s = list(SECTIONS[n])
        assert s[field].count(old) == count, ('pass156', i, field, s[field].count(old), count, old[:120])
        s[field] = s[field].replace(old, new)
        SECTIONS[n] = tuple(s)
        _T.add(i)
        if field == 4:
            _PIC.add(i)

    _LINK = '<u style="text-underline-offset:2px;color:var(--t1)">%s</u>'
    # The one extra task id of a "Task X and 1 more" row. 91c4e07 is the card's own (lessons-card); the other two are new samples.
    _LINKN = '<u style="text-underline-offset:2px;color:var(--t1);white-space:nowrap">%s</u>'   # a task id never breaks between "Task" and its number
    _SECOND = {'5b2d8a3': '91c4e07', '3a7e1b9': '0b5d7c3', '3e6a9b0': '6d2f8a1'}
    _SRC = _re156.compile(r'<small><u style="text-underline-offset:2px;color:var\(--t1\)">([^<]*)</u>(?:<br>| · )([^<]*)</small>')

    def _source(m):
        link, rest = m.group(1), m.group(2)
        mm = _re156.fullmatch(r'Task ([0-9a-f]{7}) and 1 more', link)
        if mm:
            a = mm.group(1)
            return '<small>' + _LINKN % ('Task ' + a) + ', ' + _LINKN % ('Task ' + _SECOND[a]) + '</small>'
        if _re156.fullmatch(r'Task [0-9a-f]{7}', link):
            return '<small>' + _LINKN % link + '</small>'
        me = _re156.match(r'Escape ([0-9a-f]{7}) · ', rest)
        if me:
            return '<small>' + _LINKN % ('Escape ' + me.group(1)) + '</small>'
        if link == 'Revert 3b9f2c1':
            return '<small>Revert 3b9f2c1</small>'   # plain text: no revert page exists
        raise AssertionError(('pass156: unexpected source cell', link, rest))

    _ROWS = {'lessons-list': 8, 'lessons-use-off': 8, 'lessons-hidden': 4, 'lessons-deleted-undo': 7, 'lessons-deleted': 7, 'lessons-list-narrow': 8}
    for _i in ('kc9-skill-proposal-card', 'kc9-skill-proposal-card-narrow', 'kc9-skill-proposal-confirm', 'kc9-skill-proposal-approved',
               'kc9-skill-proposal-dismiss-confirm', 'kc9-skill-proposal-dismissed', 'kc9-skill-proposal-stale', 'kc9-skill-proposal-none'):
        _ROWS[_i] = 8
    for _i, _n in _ROWS.items():
        _x = _k(_i)
        _s = list(SECTIONS[_x])
        assert len(_SRC.findall(_s[4])) == _n, ('pass156 rows', _i, len(_SRC.findall(_s[4])), _n)
        _s[4] = _SRC.sub(_source, _s[4])
        SECTIONS[_x] = tuple(_s)
        _T.add(_i)
        _PIC.add(_i)

    # the proposal's own lesson list (its "Show the 3 lessons" rows) gives the same two ids as the list under it
    _INNER = _re156.compile(r'(<small style="color:var\(--t3\);font-size:11\.5px"><u style="text-underline-offset:2px;color:var\(--t1\)">)Task ([0-9a-f]{7}) and 1 more(</u> · )')
    for _i, _n in (('kc9-skill-proposal-card', 2), ('kc9-skill-proposal-confirm', 2), ('kc9-skill-proposal-dismiss-confirm', 2), ('kc9-skill-proposal-stale', 1)):
        _x = _k(_i)
        _s = list(SECTIONS[_x])
        assert len(_INNER.findall(_s[4])) == _n, ('pass156 inner', _i)
        _s[4] = _INNER.sub(lambda m: m.group(1) + 'Task ' + m.group(2) + '</u>, <u style="text-underline-offset:2px;color:var(--t1)">Task ' + _SECOND[m.group(2)] + m.group(3), _s[4])
        SECTIONS[_x] = tuple(_s)

    # ---- 2: a revert's Source is plain text on the card too
    _sub('lessons-from-revert', 4, '<span>Source</span><b>' + _LINK % 'Revert 3b9f2c1' + '</b>', '<span>Source</span><b>Revert 3b9f2c1</b>')

    # ---- 3: the build's second sentence in the State row of the cap frame
    _sub('lessons-card-not-in-brief-cap', 4, '<b>On, not in the next brief: this repository is over the 5-lesson limit for a brief.</b>',
         '<b>On, not in the next brief: this repository is over the 5-lesson limit for a brief. ' + _MARK156 + '</b>')

    # ================================================================ captions
    def _cap(i, old, new, count=1):
        _sub(i, 3, old, new, count)

    _END = ' Sample data:'
    _OLD146 = ('A repeated failure shows its fingerprint (the failing check and what failed) and how many tasks it failed on; a confirmed escape shows the escape and its path class; '
               'a revert or a correction shows who did it and on which task; a lesson in All repositories says you promoted it. Sample paths are non-sensitive (web/nav/redirect.ts style).')
    _OLD150 = ('Pass 150: the source lines in the rows (a task’s title, the kind of correction such as answer, override or finding, “promoted by you”, an escape’s path class) are design intent and not in the read yet; '
               'the built list shows the source word, the date learned and the use only. The card says “Your correction” with the task id and nothing more.')
    _NEW156 = ('Pass 156: a row’s source line is the one the card’s Source row uses, the evidence ids and nothing else: a correction shows its task id, a repeated failure its task ids, a confirmed escape “Escape <id>”, a revert “Revert <id>”. '
               'A task id links to the task’s thread and an escape id to the Escapes page; a revert id is plain text, because no revert page exists. '
               'No task title, no kind of correction (answer, override or finding), no fingerprint line, no path class and no “promoted by you” is drawn: the read carries none of them. '
               'This replaces the source descriptions of passes 146 and 150. The built list does not draw the ids line yet (it shows the source word, the date learned and the use); the line is design intent.')
    for _i in _ROWS:
        if not _i.startswith('lessons-'):
            continue
        if _i == 'lessons-hidden':
            _cap(_i, 'the three hidden rows follow the same rule (fingerprint, escape and path class, your correction), with sample paths',
                 'the three hidden rows follow the same rule (repeated failure, escape, your correction), with sample paths')
        else:
            _cap(_i, _OLD146, 'Sample paths are non-sensitive (web/nav/redirect.ts style).')
        _cap(_i, _OLD150, _NEW156)
    _cap('lessons-list', 'linking to the task, escape or revert)', 'with the task, escape or revert id as the source line: task and escape ids link, a revert id is plain text)')

    # the kc9 frames: the embedded lessons list (and the proposal's own lesson list) use the same source line
    _KC9 = ' Pass 156: the lessons listed in this frame show the card’s source line only: the task id (or ids) as a link to the task’s thread, “Revert <id>” as plain text (no revert page exists); no task title and no kind of correction (the read carries neither).'
    for _i in _ROWS:
        if _i.startswith('kc9-'):
            _cap(_i, _END, _KC9 + _END)

    # the card frames: what the Source link opens (stages unchanged except lessons-from-revert)
    _TASK = ' Pass 156: the Source task id links to the task’s thread.'
    for _i in ('lessons-card', 'lessons-left-out', 'lessons-card-not-in-brief-cap', 'lessons-card-not-in-brief-skill', 'lessons-edit', 'lessons-edit-saving', 'lessons-edit-error',
               'lessons-edit-refused', 'lessons-edit-saved', 'lessons-edit-narrow', 'lessons-promote-confirm', 'lessons-promote-refused', 'lessons-disabled',
               'lessons-from-correction', 'lessons-move-back-confirm'):
        _cap(_i, _END, _TASK + _END)
    _cap('lessons-card-not-in-brief-switch-off', _END,
         _TASK + ' The switch is not read again for this card: use_lessons comes from the lessons list read the page already made.' + _END)
    _cap('lessons-from-escape', _END, ' Pass 156: the Source escape id links to the Escapes page.' + _END)
    _cap('lessons-from-revert', 'the Source row reads “Revert <id>” as the link, with no display name', 'the Source row reads “Revert <id>” with no display name')
    _cap('lessons-from-revert', _END, ' Pass 156: the Source is plain text, not a link and not underlined, because no revert page exists to open.' + _END)
    _cap('lessons-card-not-in-brief-cap', 'its card says why in the State row, in one sentence, and', 'its card says why in the State row, and')
    _cap('lessons-card-not-in-brief-cap', 'The State row reads “On, not in the next brief: this repository is over the 5-lesson limit for a brief.”',
         'The State row reads “On, not in the next brief: this repository is over the 5-lesson limit for a brief. ' + _MARK156 + '” (pass 156: the second sentence is the build’s own state, so the card and the Hidden filter, where such a lesson is read, agree)')

    # ================================================================ checks
    class _Bal(_HP156):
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

    _byid = {s[1]: s for s in _B}
    assert [s[1] for s in _B] == [s[1] for s in SECTIONS] and len(SECTIONS) == len(_B), 'pass156: ids or order changed'
    for _s in SECTIONS:
        if _s[1] in _T:
            assert _s != _byid[_s[1]], ('pass156: listed but unchanged', _s[1])
            _b, _o = _Bal(), _Bal()
            _b.feed(_s[4])
            _o.feed(_byid[_s[1]][4])
            assert (_b.st, _b.bad) == (_o.st, _o.bad), ('pass156: balance changed', _s[1])
            if _s[1] not in _PIC:
                assert _s[4] == _byid[_s[1]][4]
        else:
            assert _s == _byid[_s[1]], ('pass156: an unlisted section changed', _s[1])
    for _s in SECTIONS:   # the picture of a caption-only frame is identical
        if _s[1] in _T and _s[1] not in _PIC:
            assert _s[4] == _byid[_s[1]][4]
    _bad = ('Your answer', 'Your override', 'Finding edited', 'Use next in the auth', 'Use next in the nav', 'Use next in Fix login', 'Rename the legacy returnTo helper',
            'Rename the saved-values key', 'Switch the date helper', 'Fix login redirect', 'Update the login docs', 'Clean up build output', 'Move the settings store',
            'Add a keyboard shortcut', 'promoted by you', 'confirmed by you', 'your revert', 'failed on 2 tasks', 'redirect.test.ts › ', 'cache.test.ts › ')
    for _i in _ROWS:
        for _w in _bad:
            assert _w not in SECTIONS[_k(_i)][4], ('pass156: left over', _i, _w)
        assert '<u style="text-underline-offset:2px;color:var(--t1)">Revert' not in SECTIONS[_k(_i)][4], ('pass156: a revert is linked', _i)
    assert '<u style="text-underline-offset:2px;color:var(--t1)">Revert' not in SECTIONS[_k('lessons-from-revert')][4]
    assert SECTIONS[_k('lessons-card-not-in-brief-cap')][4].count(_MARK156) == 1
    print('crew pass 156: changed %d sections (%d pictures); screens %d' % (len(_T), len(_PIC), len(SECTIONS)))
