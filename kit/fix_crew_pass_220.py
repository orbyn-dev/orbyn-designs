"""Crew pass 220: the page header of report-proof and report-preview-evidence is not cut.

Cause: both frames draw a side panel (380 and 420 px) beside the page, so the page header has 372 and 332 px for its sub line. The kit's `.ph .sub`
is the app's rule (ellipsis, `.crew-sub` in review.css) and stays; the sample text "Login redirect crew · Lead: Fix login redirect on claude · 3 workers"
(387 px) was cut to "... 3 wor..." and "... on claude ...". Fix at the root: the sample text drops " on claude", which every other frame can show but these two
cannot at their width. Nothing else changes: titles, captions, ids and the picture outside that one text stay.
A scan of all frames at 1400 and 3400 px found these two are the only page headers (`.ph .sub`) cut by the kit (see audit/pass-220-undo-header.md).
Executed by crew.py (exec in its namespace, LAST). Idempotent: a second exec finds no old text and changes nothing.
Alone: python3 kit/fix_crew_pass_220.py
"""
import os as _os
from html.parser import HTMLParser as _HP220

if 'SECTIONS' not in globals():
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)


class _Bal220(_HP220):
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


def _balance220(html):
    p = _Bal220()
    p.feed(html)
    return p.bad, len(p.stack)


_OLD220 = '<span class="sub">Login redirect crew · Lead: Fix login redirect on claude · 3 workers</span>'
_NEW220 = '<span class="sub">Login redirect crew · Lead: Fix login redirect · 3 workers</span>'
_IDS220 = ('report-proof', 'report-preview-evidence')


def _apply220():
    pre = list(SECTIONS)
    ids = [s[1] for s in pre]
    changed = 0
    for k, (g, kid, t, d, s) in enumerate(pre):
        if kid not in _IDS220:
            continue
        assert s.count(_OLD220) == 1, ('pass220: header text not found exactly once', kid, s.count(_OLD220))
        s2 = s.replace(_OLD220, _NEW220)
        assert _balance220(s2) == _balance220(s), ('pass220: html.parser balance', kid)
        assert s2.replace(_NEW220, _OLD220) == s, ('pass220: bytes outside the header text changed', kid)
        SECTIONS[k] = (g, kid, t, d, s2)
        changed += 1
    assert changed == len(_IDS220) == 2, ('pass220: frames changed', changed)
    assert [s[1] for s in SECTIONS] == ids and len(SECTIONS) == len(pre), 'pass220: ids or order'
    by = {s[1]: s for s in pre}
    for sec in SECTIONS:
        if sec[1] not in _IDS220:
            assert sec == by[sec[1]], ('pass220: untouched frame changed', sec[1])
        else:
            assert sec[2] == by[sec[1]][2] and sec[3] == by[sec[1]][3], ('pass220: title or caption changed', sec[1])
    print('crew pass 220: %d frames edited (page header sample text shortened so the header is whole), %d screens, existing ids stable' % (changed, len(SECTIONS)))


if any(_OLD220 in _s_[4] and _s_[1] in _IDS220 for _s_ in SECTIONS):
    _apply220()
else:
    print('crew pass 220: already applied, nothing to do')
