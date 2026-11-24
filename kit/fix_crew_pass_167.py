"""Crew pass 167: the KC9 Beta caveat in plain words, five watch TOC suffixes, one re-pin. Caption and TOC only.
Executed by crew.py (exec in its namespace, LAST, after pass 166). Ids, order, groups and count are stable (no frame is removed); every stage is byte-identical.

1. The 17 KC9 frames pass 166 flipped to Beta (kc9-skill-proposal-* and kc9-skills-added-group, -empty) gain, right after the Beta line, the lead's sentence:
   "Web-built and web-tested; the proposal routes are not built yet, so it draws nothing on a real service."
   Why a grep found no "web-built": pass 166 put the caveat only in its long "Limits of the evidence" paragraph (routes "are not in crates at origin/main, so a real service answers 404
   and the web draws nothing"), near the end of a caption of 1,500 to 4,000 characters, and the Beta line reads "built in the web and tested". The caveat was there, in other words and
   not up front. It is now both. The two Planned frames (skill-added, added-group-narrow) are not changed.
2. watch-broke, watch-bisecting, watch-reverted, watch-flow, watch-flaky carry Planned pills and no " (Planned)" in the TOC title; the suffix is added, the pills stay.
3. lessons-card-hidden-by-cap cited origin/main a74e23b7e; re-read at a305629bf (LessonCard.tsx stateWords() order, card.test.tsx test name and assertions, REPO_CAP 50 and
   GLOBAL_CAP 20 in store/crew_lessons.rs, docs/crew-lessons.md hidden_by_cap, core crew/README.md "at the cap (50 per repository, 20 global)"): every claim still holds, so the pin moves.

Idempotent: a second exec finds the suffix on watch-broke and does nothing. Alone: python3 kit/fix_crew_pass_167.py
"""
import os as _os

if 'SECTIONS' not in globals():
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_CAV167 = 'Web-built and web-tested; the proposal routes are not built yet, so it draws nothing on a real service.'
_WATCH167 = ['watch-broke', 'watch-bisecting', 'watch-reverted', 'watch-flow', 'watch-flaky']
_HID167 = 'lessons-card-hidden-by-cap'
_OLD167 = 'a74e23b7e'
_NEW167 = 'a305629bf'

_PRE167 = list(SECTIONS)
_ids167 = [s[1] for s in SECTIONS]


def _find167(i):
    hits = [k for k, s in enumerate(SECTIONS) if s[1] == i]
    assert len(hits) == 1, ('pass167: frame not found once', i, len(hits))
    return hits[0]


if SECTIONS[_find167('watch-broke')][2].endswith(' (Planned)'):
    print('crew pass 167: already applied, nothing to do')
else:
    assert len(_BETA166) == 17 and len(_WATCH167) == 5
    for _i in _BETA166:
        k = _find167(_i)
        g, i, t, c, p = SECTIONS[k]
        assert c.startswith(_MARK166 + ' ') and _CAV167 not in c, ('pass167: Beta caption shape', _i)
        c2 = c.replace(_MARK166, _MARK166 + ' ' + _CAV167, 1)
        assert '<' not in c2 and '>' not in c2.replace('&gt;', ''), ('pass167: raw angle bracket', _i)
        SECTIONS[k] = (g, i, t, c2, p)
    for _i in _WATCH167:
        k = _find167(_i)
        g, i, t, c, p = SECTIONS[k]
        assert not t.endswith('(Planned)') and 'title="Planned' in p, ('pass167: watch frame shape', _i)
        SECTIONS[k] = (g, i, t + ' (Planned)', c, p)
    k = _find167(_HID167)
    g, i, t, c, p = SECTIONS[k]
    assert c.count(_OLD167) == 1 and t.endswith('(Planned)'), 'pass167: hidden-by-cap pin'
    SECTIONS[k] = (g, i, t, c.replace(_OLD167, _NEW167), p)

    _touched167 = set(_BETA166) | set(_WATCH167) | {_HID167}
    assert len(SECTIONS) == len(_PRE167) and [s[1] for s in SECTIONS] == _ids167, 'pass167: count, ids or order changed'
    for new, old in zip(SECTIONS, _PRE167):
        assert new[4] == old[4] and new[0] == old[0], ('pass167: stage or group changed', new[1])
        if new[1] not in _touched167:
            assert new == old, ('pass167: another section changed', new[1])
        elif new[1] in _BETA166:
            assert new[2] == old[2] and new[3].count(_CAV167) == 1 and new[3].replace(' ' + _CAV167, '', 1) == old[3], ('pass167: Beta caption', new[1])
        elif new[1] in _WATCH167:
            assert new[2] == old[2] + ' (Planned)' and new[3] == old[3], ('pass167: watch', new[1])
        else:
            assert new[2] == old[2] and new[3] == old[3].replace(_OLD167, _NEW167), ('pass167: hidden', new[1])
    assert not any(_OLD167 in s[3] for s in SECTIONS if s[1] == _HID167)
    print('crew pass 167: caveat on 17 Beta KC9 frames, (Planned) on 5 watch titles, re-pinned %s to %s; screens %d, every stage identical' % (_HID167, _NEW167, len(SECTIONS)))
