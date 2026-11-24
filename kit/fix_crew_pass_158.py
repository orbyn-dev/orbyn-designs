"""Crew pass 158: lessons-card-not-in-brief-cap mixed two caps; it keeps the per-brief one, and a new frame draws the store cap.
Executed by crew.py (exec in its namespace, LAST, after pass 157). Alone: python3 kit/fix_crew_pass_158.py

App read only through `git show origin/main:<path>` on repo/orbyn-engineering (origin/main a74e23b7e; HEAD never moved):
- web/src/features/crew/lessons/LessonCard.tsx stateWords(): in_next_brief -> "On: goes into briefs"; else hidden_by_cap -> "On, but over the cap: readable under Hidden, never in a brief";
  else skill -> "On, but it became a skill: ..."; else the switch / newest five / 1500 characters sentence. The two caps are two different branches.
- web/src/features/crew/lessons/card.test.tsx ("does not claim a hidden lesson goes into briefs, and says it is over the cap") asserts that sentence and no "On: goes into briefs".
- crates/orbyn-core/src/store/crew_lessons.rs: REPO_CAP 50, GLOBAL_CAP 20; crew/README.md: at the cap the oldest least-used lesson is hidden, never deleted.
- docs/crew-lessons.md: hidden_by_cap = over the cap (50 per repo, 20 global), readable under the Hidden filter.

What changes: lessons-card-not-in-brief-cap loses the store-cap sentence from its State row (picture) and its caption (the per-brief 5-lesson sentence stays);
lessons-card caption names the new frame; one section is ADDED after the cap frame: lessons-card-hidden-by-cap (same picture as the cap frame except the State row).
Every replacement asserts its count; sections not named are asserted equal; ids, titles, groups and order of the others are stable; the added section's neighbours are asserted. Idempotent.
"""
import os as _os
from html.parser import HTMLParser as _HP158

if 'SECTIONS' not in globals():
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_ID158 = 'lessons-card-hidden-by-cap'
_CAP158 = 'lessons-card-not-in-brief-cap'
_STORE158 = 'On, but over the cap: readable under Hidden, never in a brief.'
_BRIEF158 = 'On, not in the next brief: this repository is over the 5-lesson limit for a brief.'
_APP158 = 'origin/main a74e23b7e'

if any(_s[1] == _ID158 for _s in SECTIONS):
    print('crew pass 158: already applied, nothing to do')
else:
    _B158 = list(SECTIONS)
    _n = [i for i, s in enumerate(SECTIONS) if s[1] == _CAP158]
    assert len(_n) == 1
    _n = _n[0]
    _g, _i, _t, _cap, _pic = SECTIONS[_n]

    def _rep158(s, old, new, n=1):
        assert s.count(old) == n, ('pass158 rep', s.count(old), n, old[:100])
        return s.replace(old, new)

    # ---- the cap frame keeps only the per-brief sentence
    _pic_cap = _rep158(_pic, '<b>' + _BRIEF158 + ' ' + _STORE158 + '</b>', '<b>' + _BRIEF158 + '</b>')
    _cap_cap = _rep158(_cap, 'its card says why in the State row, and', 'its card says why in the State row, in one sentence, and')
    _cap_cap = _rep158(_cap_cap, 'The State row reads “' + _BRIEF158 + ' ' + _STORE158 + '” (pass 156: the second sentence is the build’s own state, so the card and the Hidden filter, where such a lesson is read, agree)',
                       'The State row reads “' + _BRIEF158 + '” and nothing more. Pass 158: the store-cap sentence (“' + _STORE158.rstrip('.') + '”) that pass 156 appended here is a different state, '
                       'the build’s hidden_by_cap branch, and is drawn in its own frame, lessons-card-hidden-by-cap; this frame is only the per-brief limit of 5')
    assert _STORE158 not in _pic_cap and _STORE158.rstrip('.') + '”' not in _cap_cap.split('Pass 158')[0]

    # ---- the new frame: same picture, the State row is the store-cap sentence
    _pic_new = _rep158(_pic_cap, '<b>' + _BRIEF158 + '</b>', '<b>' + _STORE158 + '</b>')
    _title_new = 'A lesson: on, but over the cap, hidden from briefs (Planned)'
    _head = _cap.split('A brief carries at most 5 lessons')[0]
    _head = _rep158(_head, 'a lesson that is on but will not reach the next brief: its card says why in the State row, and the Given to row says no worker gets it yet.',
                    'a lesson that is on but hidden because its repository holds more than the 50 lessons the store keeps visible: its card says why in the State row, and the Given to row says no worker gets it yet.')
    _TASK158 = ' Pass 156: the Source task id links to the task’s thread.'
    assert _cap.count(_TASK158 + ' Sample data:') == 1
    _tail = _TASK158 + _cap[_cap.index(' Sample data:'):]
    _head = _rep158(_head, ' The wording is the Designer’s ruling of 2026-11-24 (KC5 item 8); the build’s own sentences for these states differ, and the build follows this ruling.',
                    ' The sentence in the State row is the build’s own, not a ruling of the Designer’s.')
    _cap_new = (_head +
                'The lesson stays on and is never deleted for the cap: the oldest least-used lesson is hidden, readable under the Hidden filter of the list (lessons-hidden), and it is never in a brief. '
                'This is not the per-brief limit of 5 (lessons-card-not-in-brief-cap), which is a different state: a lesson inside the store cap that the newest five push out of one brief. '
                'The card is the same as that frame; only the State row differs. The State row reads “' + _STORE158 + '” '
                '(the app draws it without the final full stop). Code read at ' + _APP158 + ': LessonCard.tsx stateWords() returns this sentence when hidden_by_cap is set and in_next_brief is not, '
                'before the skill and per-brief branches, and card.test.tsx (“does not claim a hidden lesson goes into briefs, and says it is over the cap”) asserts it and asserts “On: goes into briefs” is absent; '
                'the Given to row is the same as in the cap frame because it follows in_next_brief (LessonCard.tsx, HowItIsUsed). The store cap is 50 per repository and 20 for this device’s global lessons '
                '(crates/orbyn-core/src/store/crew_lessons.rs REPO_CAP and GLOBAL_CAP; docs/crew-lessons.md hidden_by_cap; crew/README.md: at the cap the oldest least-used lesson is hidden, never deleted).' + _tail)
    assert _cap_new.count('Sample data:') == 1 and _STORE158 in _cap_new and '5-lesson limit for a brief' not in _cap_new.split('Code read at')[0].split('The State row reads')[1]

    SECTIONS[_n] = (_g, _i, _t, _cap_cap, _pic_cap)
    SECTIONS.insert(_n + 1, (_g, _ID158, _title_new, _cap_new, _pic_new))

    # ---- lessons-card names the new frame
    _m = [k for k, s in enumerate(SECTIONS) if s[1] == 'lessons-card']
    assert len(_m) == 1
    _s = list(SECTIONS[_m[0]])
    _s[3] = _rep158(_s[3], 'are drawn in lessons-card-not-in-brief-cap, -skill and -switch-off.',
                    'are drawn in lessons-card-not-in-brief-cap, -skill and -switch-off; the lesson hidden by the store cap of 50 is lessons-card-hidden-by-cap.')
    SECTIONS[_m[0]] = tuple(_s)

    # ---- checks
    _changed = {'lessons-card', _CAP158}
    assert len(SECTIONS) == len(_B158) + 1
    assert [s[1] for s in SECTIONS if s[1] != _ID158] == [s[1] for s in _B158]
    _ix = [s[1] for s in SECTIONS].index(_ID158)
    assert SECTIONS[_ix - 1][1] == _CAP158 and SECTIONS[_ix + 1][1] == 'lessons-card-not-in-brief-skill'
    for _a, _b in zip(_B158, [s for s in SECTIONS if s[1] != _ID158]):
        assert _a[:3] == _b[:3], ('pass158: group, id or title changed', _a[1])
        if _a[1] not in _changed:
            assert _a == _b, ('pass158: an unlisted section changed', _a[1])
    assert len({s[1] for s in SECTIONS}) == len(SECTIONS)
    for _x in (SECTIONS[_ix - 1], SECTIONS[_ix]):
        assert 'Fingerprint' not in _x[4] and '—' not in _x[3] + _x[4]
    assert SECTIONS[_ix - 1][4].count('<b>' + _BRIEF158 + '</b>') == 1 and _STORE158 not in SECTIONS[_ix - 1][4]
    assert SECTIONS[_ix][4].count('<b>' + _STORE158 + '</b>') == 1 and _BRIEF158 not in SECTIONS[_ix][4]
    assert SECTIONS[_ix][4].replace(_STORE158, _BRIEF158) == _pic_cap

    class _Bal158(_HP158):
        VOID = {'br', 'img', 'input', 'meta', 'link', 'hr', 'use', 'path', 'circle', 'rect', 'line', 'polyline', 'polygon', 'ellipse', 'source'}

        def __init__(self):
            super().__init__(convert_charrefs=True)
            self.stack, self.bad = [], 0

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

    for _x in (SECTIONS[_ix - 1], SECTIONS[_ix]):
        _bb = _Bal158()
        _bb.feed(_x[4])
        assert _bb.bad == 0 and not _bb.stack, ('pass158 unbalanced', _x[1])
    print('crew pass 158: changed 2 sections (%s picture and caption, lessons-card caption), added 1 (%s); screens %d' % (_CAP158, _ID158, len(SECTIONS)))
