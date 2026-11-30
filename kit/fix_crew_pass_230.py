"""Crew pass 230: a Planned dashboard frame for the idle word on the Right now row.

What this pass does (one frame added; every existing frame keeps its bytes and order):
  dash-right-now-idle (NEW, Planned)
      Directly after dash-empty, in the same group. The picture is dash-default's (the
      orbyn-engineering dashboard with the history tiles); only the Right now block changes.
      The heading reads "Right now · Idle": " · Idle" is muted, 12 px, 400, no chip and no
      extra tile. The Needs you and Working tiles are the zero-state markup of dash-empty's
      Right now row (0, "Nothing waits for you." / "Nothing is running."); the two sub-row
      lists are gone. Everything below the Right now block is dash-default's, byte for byte.
      Caption: the idle flag, where the app draws the word, and the sample, ending with the
      mark "Pass 230 note.".

Executed by crew.py (exec in its namespace, LAST, after pass 228). Idempotent: a second exec
finds "Pass 230 note." on the new frame and changes nothing.
Alone: python3 kit/fix_crew_pass_230.py
"""
import os as _os
from html.parser import HTMLParser as _HP230

if 'SECTIONS' not in globals():
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_MARK230 = 'Pass 230 note.'
_PRE230 = list(SECTIONS)
_IDS230 = [s[1] for s in _PRE230]
_ANCHOR230 = 'dash-empty'
_NEW_ID230 = 'dash-right-now-idle'
_TITLE230 = 'Dashboard: Right now, idle (Planned)'


class _Bal230(_HP230):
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


def _balance230(html):
    p = _Bal230()
    p.feed(html)
    return p.bad, len(p.stack)


def _idx230(i):
    hits = [k for k, s in enumerate(SECTIONS) if s[1] == i]
    assert len(hits) == 1, ('pass230: frame not found once', i, len(hits))
    return hits[0]


def _between230(text, start, end, label):
    assert text.count(start) == 1, ('pass230: start not found once', label, text.count(start))
    i = text.index(start)
    assert text.count(end, i) >= 1, ('pass230: end not found after start', label)
    j = text.index(end, i)
    assert j > i, ('pass230: empty range', label)
    return i, j


# ---------------------------------------------------------------- the new frame
_DESC230 = (
    'Planned. When the service says the crew is idle (it ran work, nothing waits for the person and nothing is running) '
    'the Right now heading reads “Right now · Idle”, in the same muted ink as the “Idle” after the Map’s summary (needs-one-source-idle). '
    'No chip and no extra tile; the two zero lines stay. When idle is false, for example a repository that has never run work (dash-empty), there is no word. '
    'The service sends the idle flag on the dashboard’s live row (crates/orbyn-core/src/crew/dashboard, orbyn-engineering aa4cb13a2); '
    'the app’s Preview frame for the dashboard draws the word and this frame follows it. Lead approved on 30 Nov 2026. '
    'Sample data. ' + _MARK230
)
assert '<' not in _DESC230 and '>' not in _DESC230 and '—' not in _DESC230, 'pass230: caption text'
assert _DESC230.count(_MARK230) == 1 and _DESC230.endswith('Sample data. ' + _MARK230), 'pass230: caption mark'
assert _TITLE230.endswith(' (Planned)'), 'pass230: Planned title'

_HEAD_OLD230 = (
    '<h5 class="t10h5">Right now<span style="margin-left:8px;color:var(--t3);font-size:12px;font-weight:400">'
    'Live count. Ignores the 30, 60 and 90 day range.</span></h5>'
)
_HEAD_NEW230 = (
    '<h5 class="t10h5">Right now'
    '<span style="color:var(--t3);font-size:12px;font-weight:400"> · Idle</span>'
    '<span style="margin-left:8px;color:var(--t3);font-size:12px;font-weight:400">'
    'Live count. Ignores the 30, 60 and 90 day range.</span></h5>'
)
assert _HEAD_NEW230.count(' · Idle</span>') == 1, 'pass230: idle word'
assert _HEAD_NEW230.count('font-weight:400') == 2 and 'font-weight:500' not in _HEAD_NEW230, 'pass230: idle word not bold'
assert 'cwpv' not in _HEAD_NEW230 and 'Planned' not in _HEAD_NEW230, 'pass230: no idle chip'

# The zero row is dash-empty's, copied exactly (the two tiles, the 0 and the two lines).
_ZERO_ROW230 = (
    '<div class="t10g" style="grid-template-columns:repeat(2,minmax(0,1fr))">'
    '<div class="t10c"><span class="t10l">Needs you</span><span class="t10b">0</span>'
    '<span class="t10s">waiting for you now</span><span class="t10f">Nothing waits for you.</span></div>'
    '<div class="t10c"><span class="t10l">Working</span><span class="t10b">0</span>'
    '<span class="t10s">no worker owns live work</span><span class="t10f">Nothing is running.</span></div></div>'
)
assert _ZERO_ROW230.count('<div class="t10c">') == 2 and _ZERO_ROW230.count('class="t10b">0</span>') == 2, 'pass230: two zero tiles'
assert '<div class="t10e">' not in _ZERO_ROW230, 'pass230: zero row has no sub-rows'
assert 'Nothing waits for you.' in _ZERO_ROW230 and 'Nothing is running.' in _ZERO_ROW230, 'pass230: zero lines'

_AUTONOMY_ROW_OPEN230 = '<div class="t10g"><div class="t10c"><span class="t10l">Autonomy</span>'


def _new_pic230(base):
    # The exact dash-empty zero row, to prove the markup is copied rather than retyped.
    empty_pic = {s[1]: s for s in _PRE230}[_ANCHOR230][4]
    i0, j0 = _between230(empty_pic, _HEAD_OLD230, '<div class="cwstate"', 'dash-empty right now')
    empty_row = empty_pic[i0 + len(_HEAD_OLD230):j0]
    assert empty_row == _ZERO_ROW230, 'pass230: dash-empty zero row changed'

    i, j = _between230(base, _HEAD_OLD230, _AUTONOMY_ROW_OPEN230, 'dash-default right now')
    old_block = base[i:j]
    assert old_block.startswith(_HEAD_OLD230), 'pass230: dash-default heading changed'
    row_full = old_block[len(_HEAD_OLD230):]
    assert row_full.startswith('<div class="t10g"') and row_full.endswith('</div>'), 'pass230: dash-default row shape'
    assert row_full.count('<div class="t10e">') == 2 and row_full.count('<span class="t10f">') == 2, 'pass230: two sub-rows and two lines before'
    assert 'Asked a question' in row_full and 'A merge that waits' in row_full, 'pass230: needs-you sub-rows before'
    assert 'Checks running' in row_full and 'Retrying after a failed check' in row_full, 'pass230: working sub-rows before'
    assert row_full.count('<span class="t10b">2</span>') == 2, 'pass230: two counts before'

    new_block = _HEAD_NEW230 + _ZERO_ROW230
    new_pic = base[:i] + new_block + base[j:]
    assert new_pic[:i] == base[:i] and new_pic[i + len(new_block):] == base[j:], 'pass230: bytes around the block changed'
    assert new_pic != base and new_pic.count(_HEAD_NEW230) == 1 and new_pic.count(_ZERO_ROW230) == 1, 'pass230: new block'
    assert new_pic.count('<h5 class="t10h5">Right now') == 1 and new_pic.count(' · Idle</span>') == 1, 'pass230: one heading and one idle word'
    assert 'Asked a question' not in new_pic and 'A merge that waits' not in new_pic, 'pass230: needs-you sub-rows removed'
    assert 'Checks running' not in new_pic and 'Retrying after a failed check' not in new_pic, 'pass230: working sub-rows removed'
    assert new_pic.count('<div class="t10e">') == base.count('<div class="t10e">') - 2, 'pass230: only the two sub-rows removed'
    assert new_pic.count('<span class="t10f">') == base.count('<span class="t10f">'), 'pass230: zero-row footers kept'
    assert new_pic.count('<span class="t10b">2</span>') == base.count('<span class="t10b">2</span>') - 2, 'pass230: two old counts removed'
    assert new_pic.count('<span class="t10b">0</span>') == base.count('<span class="t10b">0</span>') + 2, 'pass230: two zero counts added'
    assert 'Nothing waits for you.' in new_pic and 'Nothing is running.' in new_pic, 'pass230: zero lines after'
    assert '>Live count. Ignores the 30, 60 and 90 day range.<' in new_pic, 'pass230: explanatory line kept'
    assert 'style="height:1033px"' in new_pic and 'style="height:1033px"' in base, 'pass230: stage height kept'
    # The inverse is the old picture, byte for byte: only the Right now block changed.
    assert (new_pic[:i] + old_block + new_pic[i + len(new_block):]) == base, 'pass230: another part of the picture changed'
    assert _balance230(new_pic) == (0, 0), ('pass230: html.parser balance', _NEW_ID230, _balance230(new_pic))
    return new_pic


def _apply230():
    assert len(_IDS230) == len(set(_IDS230)), 'pass230: duplicate ids before'
    assert _NEW_ID230 not in _IDS230, 'pass230: new id exists'
    assert _IDS230.count(_ANCHOR230) == 1, 'pass230: anchor not found once'
    by = {s[1]: s for s in _PRE230}
    ag, aid, at, ad, apic = by[_ANCHOR230]
    assert ag == '23. Dashboard' and aid == _ANCHOR230, 'pass230: anchor group'
    assert _balance230(apic) == (0, 0), ('pass230: anchor html.parser balance', _balance230(apic))
    new_pic = _new_pic230(by['dash-default'][4])
    new_sec = (ag, _NEW_ID230, _TITLE230, _DESC230, new_pic)

    at_i = _idx230(_ANCHOR230)
    SECTIONS.insert(at_i + 1, new_sec)

    ids = [s[1] for s in SECTIONS]
    assert ids == _IDS230[:at_i + 1] + [_NEW_ID230] + _IDS230[at_i + 1:], 'pass230: ids or order'
    assert len(SECTIONS) == len(_PRE230) + 1, 'pass230: section count'
    for old in _PRE230:
        if old[1] == _ANCHOR230:
            assert SECTIONS[_idx230(old[1])] == old, ('pass230: anchor changed', old[1])
        else:
            assert SECTIONS[_idx230(old[1])] == old, ('pass230: another section changed', old[1])
    assert SECTIONS[_idx230(_NEW_ID230)] == new_sec, 'pass230: new frame'
    assert SECTIONS[_idx230(_NEW_ID230)][0] == by['dash-empty'][0], 'pass230: new frame group'
    assert [s[1] for s in SECTIONS].count(_NEW_ID230) == 1, 'pass230: new id once'
    assert sum(s[0] == '23. Dashboard' for s in SECTIONS) == sum(s[0] == '23. Dashboard' for s in _PRE230) + 1, 'pass230: dashboard count'
    assert sum(_MARK230 in s[3] for s in SECTIONS) == 1, 'pass230: mark count'
    print('crew pass 230: 1 frame added (dash-right-now-idle, Planned, dash-default picture with the idle Right now row and dash-empty zero tiles); %d screens, existing ids and bytes stable' % len(SECTIONS))


if any(_MARK230 in _s_[3] for _s_ in SECTIONS):
    assert sum(_MARK230 in _s_[3] for _s_ in SECTIONS) == 1, 'pass230: mark on some frames only'
    assert _IDS230.count(_NEW_ID230) == 1, 'pass230: new frame missing'
    assert SECTIONS[_idx230(_NEW_ID230)][2] == _TITLE230, 'pass230: new title changed'
    assert SECTIONS[_idx230(_NEW_ID230)][3].endswith('Sample data. ' + _MARK230), 'pass230: caption mark'
    assert _balance230(SECTIONS[_idx230(_NEW_ID230)][4]) == (0, 0), ('pass230: html.parser balance', _NEW_ID230)
    print('crew pass 230: already applied, nothing to do')
else:
    _apply230()
