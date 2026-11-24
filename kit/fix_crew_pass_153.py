"""Crew pass 153: watch-paused agrees with the paused frames of pass 151 (lead ruling, 2026-11-24).
Executed by crew.py (exec in its namespace, LAST, after pass 151). It CHANGES one existing section, watch-paused, and adds and removes none.

Before: the frame drew the long banner "Paused: it is off" (rules of a pause at length). After: the banner structure of watch-paused-passing / -failing /
-could-not-run: title "Paused", one line "Last check <time>: <state>. Resume to check again." read together as "Paused. Last check <time>: <state>. Resume to check again."
The frame's own sample is "Docs links", turned off while failing (last check Fri 6 Nov, 15:04, exit 1, it had raised), so the line says "failing"; the facts box
("Last checked Fri 6 Nov, 15:04 · exit 1", "Next check: None while it is off") and the change rows already agree. The rules the long banner carried
(the stored last result is the comparison; a change during the pause is acted on once after turn-on) stay in the caption.
watch-list (Docs links row: chip Paused, switch Off, "Last checked Fri 6 Nov, 15:04") and watch-history (no paused watch) have no conflicting text and are asserted unchanged.

Every replacement asserts its number of occurrences; sections not named are asserted equal before and after; ids, groups, titles and order are asserted stable.
Idempotent: a second exec finds its marker and does nothing. Alone: python3 kit/fix_crew_pass_153.py
"""
import os as _os
from html.parser import HTMLParser as _HP153

if 'SECTIONS' not in globals():
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_P3_NEWBANNER = '<div class="fbx"><h6>Paused</h6><p>Last check Fri 6 Nov, 15:04: failing. Resume to check again.</p></div>'
_P3_K = [_k for _k, _s in enumerate(SECTIONS) if _s[1] == 'watch-paused']
assert len(_P3_K) == 1, 'pass153: watch-paused not found once'
if _P3_NEWBANNER in SECTIONS[_P3_K[0]][4]:
    print('crew pass 153: already applied, nothing to do')
else:
    _P3_BEFORE = list(SECTIONS)

    def _p3_rep(s, old, new):
        assert s.count(old) == 1, ('pass153 rep', s.count(old), old[:90])
        return s.replace(old, new)

    _g, _id, _title, _cap, _pic = SECTIONS[_P3_K[0]]
    _OLDBANNER = ('<div class="fbx"><h6>Paused: it is off</h6><p>No check runs while it is off. Its last result was failing since Fri 6 Nov at 15:04 and it raised then. '
                  'When you turn it on, the next check is compared with that last result. A change during the pause is acted on once, on the first check after you turn it on.</p></div>')
    _pic = _p3_rep(_pic, _OLDBANNER, _P3_NEWBANNER)
    _pic = _p3_rep(_pic, 'height:780px', 'height:%dpx' % 740)

    _cap = _p3_rep(_cap, '“Docs links” was failing and had raised when it was turned off, so the banner keeps that.',
                   '“Docs links” was failing and had raised when it was turned off, so the banner says “Paused. Last check Fri 6 Nov, 15:04: failing. Resume to check again.” '
                   '(title “Paused”, one line; ruled in pass 151 and drawn here since pass 153). The facts keep the exit code (“Fri 6 Nov, 15:04 · exit 1”) and the change list keeps the row that raised.')
    _cap = _p3_rep(_cap, 'This frame draws the rules of a pause at length. The banner a paused watch with a last result draws, ruled in pass 151, is the short one in watch-paused-passing, watch-paused-failing and watch-paused-could-not-run.',
                   'The banner is the same short one as in watch-paused-passing, watch-paused-failing and watch-paused-could-not-run; before pass 153 this frame drew the long “Paused: it is off” banner. '
                   'The rules of a pause that the long banner carried are written in this caption, not in the banner. A watch with no last result yet reads “Paused. Not checked yet. Resume to check again.” (not drawn: this sample has a last result).')
    SECTIONS[_P3_K[0]] = (_g, _id, _title, _cap, _pic)

    # ---- checks
    assert [s[1] for s in SECTIONS] == [s[1] for s in _P3_BEFORE] and len(SECTIONS) == len(_P3_BEFORE)
    for _a, _b in zip(_P3_BEFORE, SECTIONS):
        if _a[1] == 'watch-paused':
            assert _a != _b and _a[:3] == _b[:3], 'pass153: group, id or title of watch-paused changed'
        else:
            assert _a == _b, ('pass153: an unlisted section changed', _a[1])
    assert 'Paused: it is off' not in _pic and 'Paused: it is off' in _cap

    class _Bal3(_HP153):
        VOID = {'br', 'img', 'input', 'meta', 'link', 'hr', 'use', 'path', 'circle', 'rect', 'line', 'polyline', 'polygon', 'ellipse', 'source'}

        def __init__(self):
            super().__init__(convert_charrefs=True)
            self.st = []
            self.bad = 0

        def handle_starttag(self, tag, attrs):
            if tag not in self.VOID:
                self.st.append(tag)

        def handle_startendtag(self, tag, attrs):
            pass

        def handle_endtag(self, tag):
            if tag in self.VOID:
                return
            if self.st and self.st[-1] == tag:
                self.st.pop()
            else:
                self.bad += 1

    _b1, _b0 = _Bal3(), _Bal3()
    _b1.feed(_pic)
    _b0.feed(_P3_BEFORE[_P3_K[0]][4])
    assert (len(_b1.st), _b1.bad) <= (len(_b0.st), _b0.bad), 'pass153: balance got worse'
    print('crew pass 153: changed 1 section (watch-paused: picture and caption); screens %d' % len(SECTIONS))
