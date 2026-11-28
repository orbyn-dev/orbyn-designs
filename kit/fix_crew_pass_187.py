"""Crew pass 187: the escape detail page in a 640 px window (app issue orbyn-dev/orbyn-engineering#1667; app origin/main e64426a59, git show only, HEAD of repo/orbyn-engineering never moved).

(The number 185 in the request was already taken by the KC3/KC6 pass, and 186 by the Engineer pass, so this is 187.)

App read:
  web/src/features/crew/escape/live/LiveEscapeDetail.tsx   the page: .cx-t14pg > .cx-t10hd (title, chips, Set the gap...) > .cx-t14two > [Timeline .cx-t14tl, .cx-t14col (The check or Why a test can't help, Counted against, Where the count is used)]
  web/src/features/crew/shared/design.css                  .cx-t14pg (container, overflow hidden), .cx-t14two (two columns 1.25fr 1fr, no stacking rule), .cx-t14tl>div (104px 16px 1fr rows)
  web/src/features/crew/backtest/live/backtest-live.css    the existing precedent: a container query that makes .cx-bt-report .cx-t14two one column
  web/mock/escapes.ts                                      esc-cookie is a POSSIBLE escape of the mock, not a separate design frame; the designs have no wide detail frame for a possible escape.

Two frames are added, each right after its wide frame, in the same group:
  escape-detail-narrow          after escape-detail          (confirmed, test gap, check merged)
  escape-detail-tooling-narrow  after escape-detail-tooling  (marked by you, tooling gap, no check)
Words are the wide frames' words, copied from them; the page chrome is the one escape-narrow-window draws. Nothing else changes: every other section is byte-identical (asserted).

Executed by crew.py (exec in its namespace, LAST, after pass 185). Idempotent: a second exec finds the mark "Pass 187 note." and changes nothing.
Alone: python3 kit/fix_crew_pass_187.py
"""
import os as _os
import re as _re
from html.parser import HTMLParser as _HP187

if 'SECTIONS' not in globals():
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_MARK187 = 'Pass 187 note.'
_SHA187 = 'e64426a59'
_PRE187 = list(SECTIONS)
_IDS187 = [s[1] for s in _PRE187]
_NEW187 = [  # (new id, wide id, height)
    ('escape-detail-narrow', 'escape-detail', 1380),
    ('escape-detail-tooling-narrow', 'escape-detail-tooling', 1150),
]


class _Bal187(_HP187):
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


def _sub187(s, old, new, count=1):
    n = s.count(old)
    assert n == count, ('pass187: replace count', n, count, old[:110])
    return s.replace(old, new)


def _idx187(i):
    hits = [k for k, s in enumerate(SECTIONS) if s[1] == i]
    assert len(hits) == 1, ('pass187: frame not found once', i, len(hits))
    return hits[0]


def _balance187(html):
    p = _Bal187()
    p.feed(html)
    return p.bad, len(p.stack)


def _cut187(s, start, end):
    """The text from start (included) up to end (excluded); both must occur once."""
    assert s.count(start) == 1, ('pass187: start', start[:60], s.count(start))
    a = s.index(start)
    assert s.count(end, a + len(start)) >= 1, ('pass187: end', end[:60])
    return s[a:s.index(end, a + len(start))]


# ------------------------------------------------------------------ the picture
_CHROME_END187 = '<div style="padding:10px 14px;display:flex;flex-direction:column;gap:10px;overflow:hidden;min-height:0">'


def _draw187(wide_stage, narrow_stage, height):
    """The wide frame's page, stacked: header and chips, the right column's boxes in their order, then the Timeline.
    Chrome (window, title bar, Crew header, tab strip) is the narrow log frame's own, so the two narrow escape frames agree."""
    # chrome: from the narrow log frame, up to the start of its body
    chrome = narrow_stage[:narrow_stage.index(_CHROME_END187)]
    assert chrome.count('<div class="cwpg">') == 1 and chrome.endswith('</div>'), 'pass187: chrome'
    chrome = _sub187(chrome, 'style="width:640px;height:1030px"', 'style="width:640px;height:%dpx"' % height)
    # the wide frame's pieces
    crumb = _cut187(wide_stage, '<div class="flcr">', '<div class="t14pg">')
    head = _cut187(wide_stage, '<div class="t10hd">', '<div class="t14two">')
    tl = _cut187(wide_stage, '<div class="t14tl ">', '<div class="t14col">')
    col = _cut187(wide_stage, '<div class="t14col">', '</div></div></div></main>')  # the whole column, its closing div included
    # the breadcrumb: the page's own, with the narrow gutter
    crumb = _sub187(crumb, '<div class="flcr">', '<div class="flcr" style="padding:8px 14px;margin-top:0">')
    # the timeline: rows are an icon and its text, the time on its own line above them
    n_rows = tl.count('<span class="t">')
    assert n_rows >= 3, ('pass187: timeline rows', n_rows)
    tl = _sub187(tl, '<div class="t14tl ">', '<div class="t14tl">')
    rows = tl.split('<div class=""><span class="t">')
    assert len(rows) == n_rows + 1
    tl = rows[0] + ''.join('<div class="" style="grid-template-columns:16px minmax(0,1fr);gap:2px 8px"><span class="t" style="grid-column:1/-1">' + r for r in rows[1:])
    tl = _sub187(tl, '<div class="h">', '<div class="h" style="flex-wrap:wrap;gap:2px 8px">')
    body = ('<div class="t14pg" style="padding:12px 14px 16px">' + head
            + '<div class="t14two" style="grid-template-columns:minmax(0,1fr)">' + col + tl + '</div></div>')
    # the wide stage's tail after the page: close cwpg, emain, ebody, app, stage
    tail = '</div></main></div></div></div>'
    return chrome + crumb + body + tail


# ------------------------------------------------------------------ the captions
_OPEN187 = ('Planned for the layout. Layout design for #1667 (the app clips at 640 px today); nothing else changes. ')
_RULE187 = (
    'The stacking rule for Engineering, in the app’s own idiom (a container query on .cx-t14pg, which is already a container, as backtest-live.css does for .cx-bt-report in the report page): '
    'below 640 px of the page’s own width, .cx-t14two is one column (grid-template-columns: minmax(0, 1fr)); .cx-t14col comes first (order: -1), so the boxes read in their source order and the Timeline follows them; '
    'each .cx-t14tl row is two columns, a 16 px icon and the text, with the time on its own line above (the time cell spans both columns, grid-column: 1 / -1), so no row wraps one character per line; '
    'the header’s title, chips and the action wrap on their own lines. Keying the query on the page’s width and not the window’s also covers the 322 px column the settings window gives the page today at 640 px. '
    'Nothing is wider than the column, so there is no horizontal scroll and nothing is clipped. ')
_ORDER187 = (
    'Order down the page: the header and state chips with “Set the gap…” (it stays in the header; the page has no separate actions group), %s, then the Timeline. '
    'The page has no box called “What happened”: the Timeline is the page’s account of what happened, and no words are added. ')
_LIMITS187 = (
    'App read at origin/main ' + _SHA187 + ' (git show only, the app checkout never moved; tests read, not run). No web test measures this layout, so it stays Planned until #1667 lands with a width test. '
    'The mock escape esc-cookie is a possible escape (Confirm, Dismiss, Set the gap…); the designs have no wide detail frame for a possible escape, so there is no cookie frame here, and the same rule stacks it. '
    'The other detail frames (escape-confirmed, escape-dismissed, escape-gap and the escape-check-* states) share the two-column body and stack by the same rule; they are not redrawn. '
    'Sample data: engines, areas, merges, dates and counts are examples.')

_META187 = {
    'escape-detail-narrow': (
        'An escape in detail in a narrow window (640 px): confirmed, a test gap, its check merged (Planned)',
        _OPEN187 + 'The words are those of escape-detail, unchanged, including its two Planned pills (the model and the per-area count). '
        + _ORDER187 % 'The check (merged, with the proof), Counted against, Where the count is used (with Open Autopilot by area)'
        + _RULE187 + _LIMITS187 + ' ' + _MARK187),
    'escape-detail-tooling-narrow': (
        'An escape in detail in a narrow window (640 px): marked by you, a tooling gap, no check (Planned)',
        _OPEN187 + 'The words are those of escape-detail-tooling, unchanged, including its Planned pills (the check for a tooling gap, the model and the per-area count). '
        + _ORDER187 % 'Why a test can’t help, The check (Planned), Counted against, Where the count is used (with Open Autopilot by area)'
        + _RULE187 + _LIMITS187 + ' ' + _MARK187),
}


def _check_caption187(i, c):
    assert '<' not in c and '>' not in c, ('pass187: raw angle bracket in the caption', i)
    assert '—' not in c, ('pass187: em dash in the caption', i)
    assert c.count(_MARK187) == 1, ('pass187: the mark', i)
    assert 'Layout design for #1667 (the app clips at 640 px today); nothing else changes.' in c, ('pass187: the planned sentence', i)


# ------------------------------------------------------------------ apply
_HITS187 = [s for s in SECTIONS if s[1] in {n[0] for n in _NEW187}]
if _HITS187:
    assert len(_HITS187) == len(_NEW187), 'pass187: only some new frames present'
    assert all(_MARK187 in s[3] for s in _HITS187), 'pass187: a new frame is present without its mark'
    print('crew pass 187: already applied, nothing to do')
else:
    _narrow187 = SECTIONS[_idx187('escape-narrow-window')][4]
    for _new, _wide, _h in _NEW187:
        assert _new not in _IDS187, 'pass187: the new id was found before it was added'
        _k = _idx187(_wide)
        _g, _i, _t, _d, _s = SECTIONS[_k]
        _pic = _draw187(_s, _narrow187, _h)
        _title, _cap = _META187[_new]
        _check_caption187(_new, _cap)
        # the picture says what the wide frame says: every visible word of the wide page body is in the narrow one
        _txt = lambda x: _re.findall(r'>([^<>]+)<', x)
        _wide_words = [w for w in _txt(_s[_s.index('<div class="t14pg">'):]) if w.strip()]
        _narrow_words = [w for w in _txt(_pic[_pic.index('<div class="t14pg"'):]) if w.strip()]
        assert sorted(_wide_words) == sorted(_narrow_words), ('pass187: the words differ from the wide frame', _new,
                                                              set(_wide_words) ^ set(_narrow_words))
        assert _balance187(_pic) == _balance187(_s), ('pass187: html.parser balance differs from the wide frame', _new, _balance187(_pic), _balance187(_s))
        assert _pic.count('<svg') >= 1 and _pic.count('width:640px') == 1
        SECTIONS.insert(_idx187(_wide) + 1, (_g, _new, _title, _cap, _pic))

    # ids stable: no existing id removed or reordered, only the new ones added, each right after its wide frame
    _ids187 = [s[1] for s in SECTIONS]
    assert len(SECTIONS) == len(_PRE187) + len(_NEW187), ('pass187: count', len(SECTIONS), len(_PRE187))
    assert len(_ids187) == len(set(_ids187)), 'pass187: duplicate id'
    assert [i for i in _ids187 if i not in {n[0] for n in _NEW187}] == _IDS187, 'pass187: an existing id moved or went missing'
    for _new, _wide, _h in _NEW187:
        assert _ids187.index(_new) == _ids187.index(_wide) + 1, ('pass187: not right after its wide frame', _new)
    # nothing else changed
    _by187 = {s[1]: s for s in SECTIONS}
    for _old in _PRE187:
        assert _by187[_old[1]] == _old, ('pass187: another section changed', _old[1])
    print('crew pass 187: %s added; %d screens, ids stable, nothing removed' % (', '.join(n[0] for n in _NEW187), len(SECTIONS)))
