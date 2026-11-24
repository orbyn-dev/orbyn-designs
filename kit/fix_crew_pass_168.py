"""Crew pass 168: the All repositories sentence redrawn to the app's, and the four lesson-card "not in the next brief" frames judged against the built web.
Executed by crew.py (exec in its namespace, LAST, after pass 167). Ids, order, groups and count are stable (no frame is removed).

App read only through `git show origin/main:<path>` on repo/orbyn-engineering (origin/main 5a36021f5; HEAD never moved).

1. LessonsList.tsx (line 297) says under the second group heading: "Go into briefs for work in every repository on this device. A lesson here names path classes, never a path."
   Eleven pictures drew "Go into briefs in every repository on this device. They name path classes, never a path." (lessons-list, lessons-use-off, lessons-deleted-undo, lessons-deleted and
   the seven kc9-skill-proposal-* frames that embed the list). Each is redrawn to the app's sentence, once per picture. The first group's sentence already matched the app. The eight kc9 captions
   already quote the app's sentence; no caption quoted the old one.
2. lessons-card-hidden-by-cap, -not-in-brief-cap, -not-in-brief-skill and -not-in-brief-switch-off said "Planned, not built". LessonCard.tsx stateWords() returns each State sentence and card.test.tsx
   asserts each ("does not claim a hidden lesson goes into briefs, and says it is over the cap", "says a lesson that became a skill is not in the next brief", "says a lesson over the five-lesson limit
   is not in the next brief", "says the repository's lessons are switched off when its list answers use_lessons:false"). All four go Beta: chip (caption head), TOC title without the suffix, caption with file and
   test names, and the page-title Planned pill (it said no code stores, reads or serves a lesson) is dropped because the page, its read and the service routes (crates/orbynd/src/routes/crew_lessons.rs) exist.
   The Given to row's not-in-the-next-brief wording and the Learned row are built and asserted by no test; the caption says so (no pill: the app draws them).
   The other 29 lessons-* frames keep their Planned label and their title pill: not in this pass's brief, named in the audit note.

Idempotent: a second exec finds the Beta caption and does nothing. Alone: python3 kit/fix_crew_pass_168.py
"""
import os as _os
import re as _re
from html.parser import HTMLParser as _HP168

if 'SECTIONS' not in globals():
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_SHA168 = '5a36021f5'
_L168 = 'web/src/features/crew/lessons/'
_MARK168 = 'Beta: built in the web and tested (read at origin/main ' + _SHA168 + ').'

_OLD_SENT168 = 'Go into briefs in every repository on this device. They name path classes, never a path.'
_NEW_SENT168 = 'Go into briefs for work in every repository on this device. A lesson here names path classes, never a path.'
_SENT_FRAMES168 = ['lessons-list', 'lessons-use-off', 'lessons-deleted-undo', 'lessons-deleted',
                   'kc9-skill-proposal-card', 'kc9-skill-proposal-confirm', 'kc9-skill-proposal-approved',
                   'kc9-skill-proposal-dismiss-confirm', 'kc9-skill-proposal-dismissed', 'kc9-skill-proposal-stale',
                   'kc9-skill-proposal-none']
_CARD168 = ['lessons-card-hidden-by-cap', 'lessons-card-not-in-brief-cap', 'lessons-card-not-in-brief-skill', 'lessons-card-not-in-brief-switch-off']

_TITLE_PILL168 = _re.compile(r'<span class="cwpv" style="height:16px;margin-left:6px;vertical-align:middle;white-space:nowrap" title="Planned: no code stores, reads or serves a lesson[^"]*">Planned</span>')

_T168 = {
    'hidden': '“does not claim a hidden lesson goes into briefs, and says it is over the cap”',
    'skill': '“says a lesson that became a skill is not in the next brief” and “says a lesson is now a skill even while the lessons list has not answered”',
    'cap': '“says a lesson over the five-lesson limit is not in the next brief”, “says only that the lesson is not in the next brief while the lessons list is still loading” and “says only that the lesson is not in the next brief when the lessons list read fails”',
    'switch': '“says the repository\'s lessons are switched off when its list answers use_lessons:false”',
}
_ROUTES168 = ('The service serves the lesson routes (crates/orbynd/src/routes/crew_lessons.rs, tested in crew_lessons_tests.rs), so the page is not behind a missing service. ')
_COMMON168 = (
    ' The card is built: LessonCard.tsx (Loaded, WhereItCameFrom, HowItIsUsed) opened by LessonCardPage.tsx. card.test.tsx “draws the lesson, its evidence ids, how it is used and the person’s actions” asserts the Where it came from rows, '
    'the Updated row, Used, Checked, Never read by, Did it help, Kept and the four buttons, and “links a task to its thread and an escape to the Escapes page, and leaves a revert as plain text” asserts the Source ids as links. '
    'The page’s own Planned pill (it said no code stores, reads or serves a lesson) is gone because the page is built. ' + _ROUTES168 +
    'Built and asserted by no test: the Given to row’s not-in-the-next-brief wording (the tests assert only the in-brief variant, “among at most 5 lessons”) and the Learned row; the picture follows LessonCard.tsx for both. '
    'The sidebar and title bar around the page are the shared shell and are not part of this claim. The picture was compared with the code and the tests (tests read, not run), not with the running app.'
)
_NIB168 = ('a lesson that is on but will not reach the next brief: its card says why in the State row, in one sentence, and the Given to row says no worker gets it yet. The lesson stays on and stays readable; '
           'nothing is deleted or turned off, and it is not the left-out case (lessons-left-out), which is about one task’s checks. The card is lessons-card with two changes only: the State and Given to rows; '
           'the Fingerprint and Seen rows are left out here, because the read carries neither. The wording is the Designer’s ruling of 2026-11-24 (KC5 item 8), and the app now draws the same sentence (LessonCard.tsx stateWords()).')
_HEAD168 = {
    'lessons-card-hidden-by-cap': (
        _MARK168 + ' A lesson that is on but hidden because its repository holds more than the 50 lessons the store keeps visible: its card says why in the State row, and the Given to row says no worker gets it yet. '
        'The lesson stays on and stays readable; nothing is deleted or turned off, and it is not the left-out case (lessons-left-out), which is about one task’s checks. '
        'The card is lessons-card with two changes only: the State and Given to rows; the Fingerprint and Seen rows are left out here, because the read carries neither. '
        'The sentence in the State row is the build’s own, not a ruling of the Designer’s. The lesson is never deleted for the cap: the oldest least-used lesson is hidden, readable under the list’s Hidden (over 50) filter (lessons-hidden), and it is never in a brief. '
        'This is not the per-brief limit of 5 (lessons-card-not-in-brief-cap), which is a different state: a lesson inside the store cap that the newest five push out of one brief. '
        'The State row reads “On, but over the cap: readable under Hidden, never in a brief.” (the app draws it without the final full stop). '
        'Code read at origin/main ' + _SHA168 + ': LessonCard.tsx stateWords() returns this sentence when hidden_by_cap is set and in_next_brief is not, before the skill and per-brief branches; card.test.tsx ' + _T168['hidden'] + ' asserts it and asserts “On: goes into briefs” is absent. '
        'The Hidden (over 50) filter is not drawn in this frame; it is the list’s button (LessonsList.tsx), asserted by live.test.tsx “reads under the Hidden filter and says why a lesson is hidden” (the button “Hidden (over 50) · 1”), and the service’s hidden filter and its count are tested in crew_lessons_tests.rs “the_hidden_filter_lists_over_cap_lessons_and_the_counts_keep_them_apart”. '
        'The store cap is 50 per repository and 20 for this device’s global lessons (crates/orbyn-core/src/store/crew_lessons.rs REPO_CAP and GLOBAL_CAP; docs/crew-lessons.md hidden_by_cap; crew/README.md: at the cap the oldest least-used lesson is hidden, never deleted).'
        + _COMMON168),
    'lessons-card-not-in-brief-cap': (
        _MARK168 + ' ' + _NIB168[0].upper() + _NIB168[1:] + ' A brief carries at most 5 lessons, the newest first, so an older lesson waits outside it while others fill the five places. '
        'The State row reads “On, not in the next brief: this repository is over the 5-lesson limit for a brief.” and nothing more. '
        'The store-cap sentence (“On, but over the cap: readable under Hidden, never in a brief”) is a different state, the hidden_by_cap branch, drawn in its own frame, lessons-card-hidden-by-cap; this frame is only the per-brief limit of 5. '
        'Code read at origin/main ' + _SHA168 + ': stateWords() returns this sentence only when the repository’s switch is known to be on (the list read answered use_lessons:true) and the lesson is neither hidden nor a skill; card.test.tsx ' + _T168['cap'] + '; while the list has not answered, the card says only “On, not in the next brief.”.'
        + _COMMON168),
    'lessons-card-not-in-brief-skill': (
        _MARK168 + ' ' + _NIB168[0].upper() + _NIB168[1:] + ' A lesson that became a skill (approved from a skill proposal) leaves briefs while that skill exists; the list says “Now a skill” on its row. '
        'The State row reads “On, not in the next brief: it is now a skill.” '
        'Code read at origin/main ' + _SHA168 + ': stateWords() returns this sentence when the lesson carries a skill, after the hidden and switched-off branches and before the 5-lesson branch, so it needs no list read; card.test.tsx ' + _T168['skill'] + '. '
        'The list’s “Now a skill” chip is drawn by LessonsList.tsx and no test asserts it.'
        + _COMMON168),
    'lessons-card-not-in-brief-switch-off': (
        _MARK168 + ' ' + _NIB168[0].upper() + _NIB168[1:] + ' The repository’s switch stops delivery only; learning continues and the lesson stays on (lessons-use-off). '
        'The State row reads “On, not in the next brief: lessons are switched off for this repository.” '
        'Code read at origin/main ' + _SHA168 + ': stateWords() returns this sentence when the switch is known to be off, before the skill and 5-lesson branches; the switch is not read again for this card: use_lessons comes from the lessons list read the page already made (LessonCard.tsx useLessons); card.test.tsx ' + _T168['switch'] + ' and asserts the 5-lesson sentence is absent.'
        + _COMMON168),
}

_PRE168 = list(SECTIONS)
_ids168 = [s[1] for s in SECTIONS]


def _find168(i):
    hits = [k for k, s in enumerate(SECTIONS) if s[1] == i]
    assert len(hits) == 1, ('pass168: frame not found once', i, len(hits))
    return hits[0]


class _Bal168(_HP168):
    VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'source', 'track', 'wbr', 'path', 'circle', 'rect', 'line', 'use', 'stop', 'polyline', 'polygon', 'ellipse'}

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


if SECTIONS[_find168('lessons-card-hidden-by-cap')][3].startswith(_MARK168):
    print('crew pass 168: already applied, nothing to do')
else:
    assert len(_SENT_FRAMES168) == 11 and len(set(_SENT_FRAMES168)) == 11 and len(_CARD168) == 4
    for _i in _SENT_FRAMES168:
        k = _find168(_i)
        g, i, t, c, p = SECTIONS[k]
        assert p.count(_OLD_SENT168) == 1 and _NEW_SENT168 not in p, ('pass168: sentence not found once', _i)
        SECTIONS[k] = (g, i, t, c, p.replace(_OLD_SENT168, _NEW_SENT168))
    for _i in _CARD168:
        k = _find168(_i)
        g, i, t, c, p = SECTIONS[k]
        assert c.startswith('Planned, not built:') and t.endswith(' (Planned)'), ('pass168: card frame shape', _i)
        assert len(_TITLE_PILL168.findall(p)) == 1, ('pass168: title pill not found once', _i)
        n = c.count(' Pass 156: the Source task id links')
        assert n == 1, ('pass168: Pass 156 marker', _i, n)
        tail = c[c.index(' Pass 156: the Source task id links'):]
        c2 = _HEAD168[_i] + tail + ' Pass 168: the State sentence and the card are built and tested at origin/main ' + _SHA168 + '; the frame is Beta.'
        assert '<' not in c2 and '>' not in c2.replace('&gt;', ''), ('pass168: raw angle bracket', _i)
        assert c2.count('&') == c2.count('&amp;') + c2.count('&gt;') + c2.count('&lt;'), ('pass168: bare ampersand', _i)
        for w in ['Planned, not built', 'a305629bf', 'the build’s own sentences for these states differ', 'build follows this ruling']:
            assert w not in c2, ('pass168: stale phrase', _i, w)
        p2 = _TITLE_PILL168.sub('', p)
        bal = _Bal168()
        bal.feed(p2)
        assert bal.bad == 0 and not bal.stack, ('pass168: unbalanced', _i)
        SECTIONS[k] = (g, i, t[:-len(' (Planned)')], c2, p2)

    assert len(SECTIONS) == len(_PRE168) and [s[1] for s in SECTIONS] == _ids168, 'pass168: count, ids or order changed'
    _touched168 = set(_SENT_FRAMES168) | set(_CARD168)
    for new, old in zip(SECTIONS, _PRE168):
        assert new[0] == old[0], ('pass168: group changed', new[1])
        if new[1] not in _touched168:
            assert new == old, ('pass168: another section changed', new[1])
        elif new[1] in _SENT_FRAMES168:
            assert new[2] == old[2] and new[3] == old[3], ('pass168: sentence frame title or caption changed', new[1])
            assert new[4] == old[4].replace(_OLD_SENT168, _NEW_SENT168) and new[4] != old[4], ('pass168: sentence frame stage', new[1])
        else:
            assert new[2] == old[2][:-len(' (Planned)')] and new[4] == _TITLE_PILL168.sub('', old[4]) and new[4] != old[4], ('pass168: card frame', new[1])
    assert not any('They name path classes' in s[4] for s in SECTIONS), 'pass168: the old sentence is still drawn'
    assert sum(s[4].count(_NEW_SENT168) for s in SECTIONS) == 11, 'pass168: new sentence count'
    print('crew pass 168: sentence redrawn in %d pictures; %d lesson-card frames Beta (%s); screens %d, ids stable, nothing removed'
          % (len(_SENT_FRAMES168), len(_CARD168), ', '.join(_CARD168), len(SECTIONS)))
