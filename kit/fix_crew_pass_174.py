"""Crew pass 174: the state before notifications are asked for, and a background run’s own page.
One frame is added, in group "34. Device notifications":
  - kc10-notify-settings-not-asked, right after kc10-notify-settings-denied-narrow: the Settings › Crew page with
    the switch on and one muted line for a computer whose notification permission reads “default”. It is Planned,
    like its siblings.
One existing frame changes: kc4-low-disk-background-run. Its caption now points to background-run-detail (Planned)
instead of saying there is no run detail view to draw; its picture, group and title stay byte-identical.

Executed by crew.py (exec in its namespace, LAST, after pass 173).
Idempotent: if the new frame is already in SECTIONS with the mark “Pass 174 update” in its caption and the kc4
sentence is present, a second exec prints that it is already applied and changes nothing. Every replacement asserts
its occurrence count first, and the end asserts that ids are stable (only one id is added, none removed or
reordered) and that no other section’s text changed.
Alone: python3 kit/fix_crew_pass_174.py
"""
import os as _os

if 'SECTIONS' not in globals():
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_MARK174 = 'Pass 174 update'
_ID_A174 = 'kc10-notify-settings-not-asked'
_ID_B174 = 'kc4-low-disk-background-run'
_ID_SRC174 = 'kc10-notify-settings'
_ID_NARROW174 = 'kc10-notify-settings-denied-narrow'
_TITLE174 = 'Settings › Crew: the computer has not been asked for notifications yet (Planned)'
_OLD_TEXT174 = 'Allowed by your computer. Thread notifications in Settings › General is on.'
_NEW_TEXT174 = 'Not asked yet. Choose Notifications or Both in Settings › General to allow it.'
_OLD_STATUS174 = ('<div role="status" style="display:flex;align-items:flex-start;gap:8px;font-size:12px;line-height:1.45;color:var(--t2)">'
                  '<svg class="ic sm" style="flex:none;margin-top:1px;color:var(--t3)" aria-hidden="true"><use href="#i-check"/></svg>'
                  '<span style="min-width:0;overflow-wrap:anywhere">' + _OLD_TEXT174 + '</span></div>')
_TAIL_OLD174 = 'The status line under the switch says it works: the permission is granted and General is on.'
_TAIL_NEW174 = ('The status line under the switch says the person has not been asked yet: the web Notification permission reads “default”, '
                'so Crew has not asked and will not. It is one muted line with no button and no prompt: Crew asks for no permission, and '
                'Settings › General is the one place that does (it requests the permission when the person chooses Notifications or Both). '
                'The switch stays on, so the person’s choice is kept; until General allows it no card is raised and nothing is lost, because '
                'items still appear in Needs you. This is the state before the denied one (kc10-notify-settings-denied) and the same line '
                'style as the off one (kc10-notify-settings-off).')
_OPEN174 = ('Planned, not built: the Settings › Crew row and this status line. Pass 174 update at origin/main cfc2f442b: the web now calls '
            'POST /api/crew/needs-you/notify (merged web PR 20b775547, named tests in notify.test.tsx), so the cards themselves are built '
            '(the card frames are not re-judged in this pass); this caption supersedes the older “nothing under web/ calls it” sentence of the sibling '
            'kc10-notify-settings-* frames, which pass 174 does not change. What is still not built: no screen draws the “Device notifications” '
            'row, because crewNotifications is a saved preference that no Settings screen sets, and nothing draws a status line about the '
            'permission; so this frame stays Planned and nothing in it is Beta. The frame is the not-asked-yet state: the same page as '
            'kc10-notify-settings with the switch on, for a computer whose notification permission is “default”.')
_READ174 = (' Pass 174 re-read at origin/main cfc2f442b (App read): web/src/features/crew/notify/useCrewNotifications.ts (mounted once in '
            'web/src/app/shell/Shell.tsx; it returns before raising a card unless Thread notifications is on, the window is in the background '
            'and Notification.permission is “granted”, and never asks for the permission), web/src/features/crew/notify/notify.test.tsx '
            '(named tests cover one card per wait, the grouped card, only the claimed items, no card and still told when the permission is '
            '“denied”, when Thread notifications is off and when the window is focused; no test sets the permission to “default”) and '
            'web/src/product/state/ui/defaults.ts (crewNotifications, on by default).')
_B_OLD174 = ' The page has no run detail view to draw; the row carries the whole reason.'
_B_NEW174 = ' A run’s own page is drawn in background-run-detail (Planned: the page and its read are not built yet); this row carries the whole reason.'


def _idx174(i):
    hits = [k for k, s in enumerate(SECTIONS) if s[1] == i]
    assert len(hits) == 1, ('pass174: frame not found once', i, len(hits))
    return hits[0]


def _sub174(s, old, new, count=1):
    n = s.count(old)
    assert n == count, ('pass174: replace count', n, count, old[:120])
    return s.replace(old, new)


# ---------------------------------------------------------------- the new frame: not asked yet
_NEW_STATUS174 = _sub174(_OLD_STATUS174, '#i-check', '#i-info')
_NEW_STATUS174 = _sub174(_NEW_STATUS174, _OLD_TEXT174, _NEW_TEXT174)
assert _NEW_STATUS174 != _OLD_STATUS174
assert _sub174(_sub174(_NEW_STATUS174, '#i-info', '#i-check'), _NEW_TEXT174, _OLD_TEXT174) == _OLD_STATUS174, \
    'pass174: the status line differs by more than the icon and the words'
_kSrc174 = _idx174(_ID_SRC174)
_kNarrow174 = _idx174(_ID_NARROW174)
_GROUP174 = SECTIONS[_kNarrow174][0]
assert _GROUP174 == SECTIONS[_kSrc174][0], 'pass174: the two settings frames are not in the same group'

_SRC_STAGE174 = SECTIONS[_kSrc174][4]
_STAGE174 = _sub174(_SRC_STAGE174, _OLD_STATUS174, _NEW_STATUS174)
assert _STAGE174.count(_OLD_STATUS174) == 0 and _STAGE174.count(_NEW_STATUS174) == 1
assert _sub174(_STAGE174, _NEW_STATUS174, _OLD_STATUS174) == _SRC_STAGE174, 'pass174: the stage differs by more than the status line'
assert _STAGE174 != _SRC_STAGE174
assert _STAGE174.count('<div') == _STAGE174.count('</div>'), 'pass174: the new stage has unbalanced divs'
assert _STAGE174.count('<span') == _STAGE174.count('</span>'), 'pass174: the new stage has unbalanced spans'
assert 'class="ghost"' not in _STAGE174 and 'class="btn' not in _STAGE174, 'pass174: the new stage grew a button'

_BASE174 = SECTIONS[_kSrc174][3]
assert _BASE174.count(' The feature is meant to raise one system notification') == 1, 'pass174: the base caption tail'
_TAIL174 = _BASE174[_BASE174.index(' The feature is meant to raise one system notification'):]
_TAIL174 = _sub174(_TAIL174, _TAIL_OLD174, _TAIL_NEW174)
_CAP174 = _OPEN174 + _TAIL174 + _READ174
assert _CAP174.count(_MARK174) == 1, 'pass174: the mark'
assert 'nothing in it is Beta' in _OPEN174 and _OPEN174.replace('nothing in it is Beta', '').count('Beta') == 0, \
    'pass174: Beta outside the one clause of OPEN'
assert _CAP174.count('nothing in it is Beta') == 1 and _CAP174.replace('nothing in it is Beta', '').count('Beta') == 0, \
    'pass174: Beta outside the one clause'
assert _CAP174.count('Beta') <= _BASE174.count('Beta') + 1, 'pass174: too many Beta words'
assert '<' not in _CAP174 and '>' not in _CAP174, 'pass174: raw angle brackets in the caption'
assert '\u2014' not in _CAP174, 'pass174: an em dash in the caption'

# ---------------------------------------------------------------- apply
_PRE174 = list(SECTIONS)
_IDS174 = [s[1] for s in SECTIONS]
_kB174 = _idx174(_ID_B174)
_gB174, _iB174, _tB174, _dB174, _sB174 = SECTIONS[_kB174]
_A_HITS174 = [s for s in SECTIONS if s[1] == _ID_A174]

if _A_HITS174:
    # the mark plus the kc4 sentence is the idempotence test
    assert len(_A_HITS174) == 1, 'pass174: duplicate new id'
    assert _MARK174 in _A_HITS174[0][3], 'pass174: the new frame is present without its mark'
    assert _B_NEW174 in _dB174, 'pass174: the new frame is present but the kc4 sentence is old'
    print('crew pass 174: already applied, nothing to do')
else:
    assert _ID_A174 not in _IDS174, 'pass174: the new id was found before it was added'

    # ---- B: the caption points at the run detail page
    _dB2_174 = _sub174(_dB174, _B_OLD174, _B_NEW174)
    assert _dB2_174.count(_B_NEW174) == 1 and _dB2_174.count(_B_OLD174) == 0
    assert _sub174(_dB2_174, _B_NEW174, _B_OLD174) == _dB174, 'pass174: the kc4 caption differs by more than the sentence'
    SECTIONS[_kB174] = (_gB174, _iB174, _tB174, _dB2_174, _sB174)
    assert SECTIONS[_kB174][0] == _gB174 and SECTIONS[_kB174][1] == _iB174
    assert SECTIONS[_kB174][2] == _tB174 and SECTIONS[_kB174][4] == _sB174, 'pass174: the kc4 group, title or stage changed'

    # ---- A: insert right after the denied-narrow frame
    SECTIONS.insert(_kNarrow174 + 1, (_GROUP174, _ID_A174, _TITLE174, _CAP174, _STAGE174))

    # ---- ids stable: no existing id removed or reordered, only the one id added
    assert len(SECTIONS) == len(_PRE174) + 1, ('pass174: count', len(SECTIONS), len(_PRE174))
    _ids174 = [s[1] for s in SECTIONS]
    assert len(_ids174) == len(set(_ids174)), 'pass174: duplicate id'
    assert [i for i in _ids174 if i != _ID_A174] == _IDS174, 'pass174: an existing id moved or went missing'
    assert set(_ids174) - set(_IDS174) == {_ID_A174}, 'pass174: ids other than the one new one'
    assert _ids174.index(_ID_A174) == _ids174.index(_ID_NARROW174) + 1, 'pass174: the new frame is not after denied-narrow'

    # ---- no other section’s text changed
    _by174 = {s[1]: s for s in SECTIONS}
    for _old in _PRE174:
        _new = _by174[_old[1]]
        if _old[1] == _ID_B174:
            assert _new[0] == _old[0] and _new[2] == _old[2], 'pass174: kc4 group or title changed'
            assert _new[4] == _old[4], 'pass174: kc4 stage changed'
            assert _new[3] == _dB2_174, 'pass174: kc4 caption not as written'
        else:
            assert _new == _old, ('pass174: another section changed', _old[1])

    _A174 = [s for s in SECTIONS if s[1] == _ID_A174][0]
    assert _A174[0] == _GROUP174 and _A174[2] == _TITLE174
    assert _A174[3] == _CAP174 and _A174[4] == _STAGE174
    assert len(SECTIONS) == len(_PRE174) + 1
    print('crew pass 174: kc10-notify-settings-not-asked added; kc4-low-disk-background-run caption points to background-run-detail; %d screens, ids stable, nothing removed' % len(SECTIONS))
