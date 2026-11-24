"""Crew pass 176: the Default-profile sentence of the KC9 skill-proposal frames.

The approve confirm, the proposal card on the Skills page, the added banner, the Skills-page note and the added-from-lessons group said
"Available to engines through Orbyn's skills tools. Applies to all your projects. Added to the Default selection."
Agreed with Eng 1, and what the code enforces (read with git show at app origin/main 4d092f94f, HEAD of repo/orbyn-engineering never moved):
  crates/orbyn-core/src/tools/skills.rs  tool_selection (MCP skill_search and skill_load; a local skill only while the route is not limited, i.e. the Default profile),
       tests a_local_skill_reaches_the_mcp_reads_and_never_the_library and a_limited_profile_does_not_get_a_local_skill
  crates/orbyn-core/src/tools/local_skills.rs  module comment: personal to this device, applies to every project; native discovery not built
The picture sentence is now exactly:
  "Available to threads on the Default profile through Orbyn's skills tools. Applies to all your projects on this device."
The group note keeps its own tail ("Saved in skills-local on this device, not in your repository.").
At 4d092f94f the app's own words (web/src/features/crew/lessons/proposals/model.ts, ProposalsSection.tsx, web/src/features/skills/SkillsPage.crew.test.tsx) still read the older
sentence (#1459 is merged and did not change them): the picture is ahead of the app and the captions say so.
The Applies-to and "joins the Default selection" rows of the review and confirm pictures are not the sentence and are unchanged.

Executed by crew.py (exec in its namespace, LAST, after pass 175). Idempotent: a second exec finds the mark "Pass 176 note." and changes nothing.
Alone: python3 kit/fix_crew_pass_176.py
"""
import os as _os
from html.parser import HTMLParser as _HP176

if 'SECTIONS' not in globals():
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_SHA176 = '4d092f94f'
_MARK176 = 'Pass 176 note.'
_S1176 = "Available to threads on the Default profile through Orbyn's skills tools."
_S2176 = "Applies to all your projects on this device."
_NEW176 = _S1176 + ' ' + _S2176
_OLDFULL176 = "Available to engines through Orbyn's skills tools. Applies to all your projects. Added to the Default selection."
_OLDPAIR176 = "Available to engines through Orbyn's skills tools. Applies to all your projects."

_PRE176 = list(SECTIONS)
_IDS176 = [s[1] for s in _PRE176]
_OLD176 = {s[1]: s for s in _PRE176}


class _Bal176(_HP176):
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


def _sub176(s, old, new, count=1):
    n = s.count(old)
    assert n == count, ('pass176: replace count', n, count, old[:90])
    return s.replace(old, new)


_CODE176 = (
    'So the sentence in the picture, “Available to threads on the Default profile through Orbyn’s skills tools. Applies to all your projects on this device.”, matches the code. '
    '“Available to threads on the Default profile through Orbyn’s skills tools” is tool_selection in crates/orbyn-core/src/tools/skills.rs: it serves a chosen profile’s own selection and adds the '
    'device-local skills only while the route is not limited, to the MCP skill_search and skill_load tools (“a_local_skill_reaches_the_mcp_reads_and_never_the_library”, '
    '“a_limited_profile_does_not_get_a_local_skill”); native discovery of a local skill is not built, so no other path is claimed. “Applies to all your projects on this device” is the module comment of '
    'crates/orbyn-core/src/tools/local_skills.rs (a local skill is personal to this device and applies to every project) and tool_selection taking a route and no project; no test found uses two projects. '
    'The older sentence’s last clause, about the Default selection, is dropped because the Default-profile wording says the same thing. '
    'Read with git show at app origin/main ' + _SHA176 + ' (after #1459): web/src/features/crew/lessons/proposals/model.ts, ProposalsSection.tsx and web/src/features/skills/SkillsPage.crew.test.tsx still carry the older sentence, '
    'so the picture is ahead of the app until its words change.')
_START176 = 'So “Available to engines through Orbyn’s skills tools” is enforced'
_END176 = 'The pictures keep the app’s words for all three.'

_FRAMES176 = ['kc9-skill-proposal-card', 'kc9-skill-proposal-card-narrow', 'kc9-skill-proposal-review', 'kc9-skill-proposal-review-narrow',
              'kc9-skill-proposal-review-refused', 'kc9-skill-proposal-confirm', 'kc9-skill-proposal-confirm-refused', 'kc9-skill-proposal-approving',
              'kc9-skill-proposal-approved', 'kc9-skill-proposal-approve-failed', 'kc9-skill-proposal-approve-moved-on', 'kc9-skill-proposal-dismiss-confirm',
              'kc9-skill-proposal-dismissed', 'kc9-skill-proposal-stale', 'kc9-skill-proposal-review-stale', 'kc9-skill-proposal-none',
              'kc9-skill-proposal-skills-item', 'kc9-skill-proposal-skill-added', 'kc9-skills-added-group', 'kc9-skills-added-group-narrow',
              'kc9-skills-added-group-empty']

if _MARK176 in _OLD176['kc9-skill-proposal-card'][3]:
    for _i in _FRAMES176:
        assert _MARK176 in _OLD176[_i][3], ('pass176: partly applied', _i)
    print('crew pass 176: already applied, nothing to do')
else:
    _changed176 = []
    for _i in _FRAMES176:
        _hits = [k for k, s in enumerate(SECTIONS) if s[1] == _i]
        assert len(_hits) == 1, ('pass176: frame not found once', _i)
        _k = _hits[0]
        _g, _id, _t, _c, _st = SECTIONS[_k]
        # picture
        _st2 = _st
        _n_full = _st2.count(_OLDFULL176)
        _st2 = _st2.replace(_OLDFULL176, _NEW176)
        _n_pair = _st2.count(_OLDPAIR176)
        _st2 = _st2.replace(_OLDPAIR176, _NEW176)
        assert 'Available to engines' not in _st2 and 'Added to the Default selection' not in _st2, ('pass176: old sentence left in the picture', _i)
        if _st2 != _st:
            _changed176.append(_i)
            assert _st2.count(_S1176) == _n_full + _n_pair, ('pass176: count', _i)
        # caption
        _c2 = _c
        if _START176 in _c2:
            _a = _c2.index(_START176)
            _b = _c2.index(_END176, _a) + len(_END176)
            assert _c2.count(_START176) == 1 and _c2.count(_END176) == 1, ('pass176: pass-172 span', _i)
            _c2 = _c2[:_a] + _CODE176 + _c2[_b:]
        if _i == 'kc9-skill-proposal-confirm':
            _c2 = _sub176(_c2, 'the paragraph says exactly: “' + _OLDFULL176 + '” then that',
                          'the paragraph says: “' + _NEW176 + '” (the agreed words; the app still has the older sentence, see below) then that')
        if _i == 'kc9-skill-proposal-skills-item':
            _c2 = _sub176(_c2, _OLDFULL176 + '”', _NEW176 + '” (the picture is ahead of the app here; see below)')
        if _i == 'kc9-skills-added-group':
            _c2 = _sub176(_c2, 'the note “' + _OLDPAIR176, 'the note “' + _NEW176)
        assert 'Available to engines' not in _c2 and 'Added to the Default selection' not in _c2, ('pass176: old sentence left in the caption', _i)
        _note = (' ' + _MARK176 + ' The picture sentence about engines is now “' + (_NEW176 if _i != 'kc9-skills-added-group' and _i != 'kc9-skills-added-group-narrow' else _NEW176 + ' Saved in skills-local on this device, not in your repository.')
                 + '” where this frame draws it' if _st2 != _st else
                 ' ' + _MARK176 + ' Caption only; the picture is unchanged.')
        _note += (' It matches the code at app origin/main ' + _SHA176 + ' (tool_selection in skills.rs and the local_skills.rs module comment); the app’s own words still read the older sentence there.')
        _c2 = _c2 + _note
        assert '<' not in _c2 and '>' not in _c2 and '—' not in _c2, ('pass176: caption characters', _i)
        assert _c2.count(_MARK176) == 1, ('pass176: mark', _i)
        bal = _Bal176()
        bal.feed(_st2)
        assert bal.bad == 0 and not bal.stack, ('pass176: unbalanced stage', _i)
        SECTIONS[_k] = (_g, _id, _t, _c2, _st2)

    assert len(SECTIONS) == len(_PRE176) and [s[1] for s in SECTIONS] == _IDS176, 'pass176: ids or order changed'
    for _new in SECTIONS:
        _old = _OLD176[_new[1]]
        assert _new[0] == _old[0] and _new[2] == _old[2], ('pass176: group or title changed', _new[1])
        if _new[1] not in _FRAMES176:
            assert _new == _old, ('pass176: another section changed', _new[1])
    assert len(_FRAMES176) == 21 and len(set(_FRAMES176)) == 21
    print('crew pass 176: Default-profile sentence in %d KC9 frames (%d pictures changed, %d caption-only); %d screens, ids stable, nothing removed'
          % (len(_FRAMES176), len(_changed176), len(_FRAMES176) - len(_changed176), len(SECTIONS)))
