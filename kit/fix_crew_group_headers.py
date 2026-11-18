"""Crew group headers never overlap a section title (pass 25).

Cause: 17 escape frames (escape-log, escape-possible, escape-confirmed, escape-dismissed, escape-gap, escape-detail,
escape-detail-tooling, the eight escape-check-* frames, escape-low-sample and escape-limit) each carry one more `</div>` than they
open. The HTML parser lets the first of them close `<div class="wrap">` (the flex column that gives every block a
52 px gap and the 1200 px column). From `escape-possible` on, the rest of the page (95 sections, 3 group headers, the
note) is a plain child of <body>: no gap, no column. A group header has `margin-bottom:-30px` (it is meant to sit
22 px above its first title, 52 - 30), so with no gap it ends 30 px inside the title: the last three headers
(27, 28 and 29) overlap their first title by 12 px.

Fix, in the page chrome only (no frame section is touched): the layout no longer depends on one `div` staying open.
<body> carries the column and the gap; `.wrap` becomes `display:contents`, so its children and any child that fell out
of it are laid out by the same rules, whether or not a stray `</div>` closed it. Appended to `CSS`, idempotent.
The stray `</div>` in the 17 frames is left alone on purpose (frames are byte-identical in this pass) and is listed
in audit/pass-25-headers-notes.md.
"""
import re

_MARK = "/* pass 25: group headers */"
_RULES = (
    _MARK + "\n"
    "body{display:flex;flex-direction:column;gap:52px}\n"
    ".wrap{display:contents}\n"
    "body>section,body>p.group-h,.wrap>header,.wrap>section,.wrap>p.group-h{width:100%;max-width:1200px;margin-inline:auto}\n"
)

_groups = []
for _g, _i, _t, _d, _s in SECTIONS:
    if not _groups or _groups[-1] != _g:
        _groups.append(_g)
assert len(_groups) == 32, ("group headers", len(_groups))

if _MARK not in CSS:
    CSS += _RULES
assert CSS.count(_MARK) == 1

# the cause, counted: sections whose markup closes more divs than it opens
def _net_close(_html):
    _o = len(re.findall(r"<div[\s>]", _html))
    _c = len(re.findall(r"</div>", _html))
    return _c - _o

_stray = [_i for _g, _i, _t, _d, _s in SECTIONS if _net_close(_s) > 0]
assert not _stray, ("frames with an extra </div> (removed at the source in fix_crew_escapes_20._page)", _stray)
print("crew group headers 25: groups", len(_groups), "; frames with an extra </div>:", len(_stray))
