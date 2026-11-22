"""Crew page: ONE vocabulary, Beta / Planned (lead ruling, 2026-11-22). Executed by crew.py (exec in its namespace, after fix_crew_cursor_reviewer_tooltip.py, before build()).

"After the beta" becomes "Planned" in every section's title (so the TOC and the headings), description and body: status pills and labels, "(After the beta)" in headings and TOC links, tooltips,
and prose that uses the phrase as a status label. The rules and the classes (a pill, a title, b prose) are in kit/after_beta_vocab_lib.py: "come(s) after the beta" reads "is/are Planned",
"Planned, after the beta" reads "Planned". Where the change leaves two identical Planned marks side by side they are merged to one. Nothing else changes: no section is added or removed
and their order stays (asserted). crew.py rebuilds the page from its sources, so this is idempotent by construction; every count is asserted on each build.
`ABV_LOG=PATH` writes the change log (json)."""
import json as _abv_json
import os as _abv_os
import re as _abv_re
import sys as _abv_sys

_ABV_HERE = _abv_os.path.dirname(_abv_os.path.abspath(__file__))
if _ABV_HERE not in _abv_sys.path:
    _abv_sys.path.insert(0, _ABV_HERE)
import after_beta_vocab_lib as _abv_lib  # noqa: E402

_abv_lib.LOG.clear()
_abv_ids = [r[1] for r in SECTIONS]
_abv_hits_before = sum(len(_abv_re.findall(r'[Aa]fter the beta', t + d + s)) for g, i, t, d, s in SECTIONS)
assert _abv_hits_before == 483, _abv_hits_before   # in the fields of the sections: 483 (in the built page 491, the 8 more are the TOC links that crew.py builds from the titles)
_abv_new = []
_abv_changed = []
for _g, _i, _t, _d, _s in SECTIONS:
    _t2 = _abv_lib.convert(_t, _i, 'title')
    _d2 = _abv_lib.convert(_d, _i, 'description')
    _s2 = _abv_lib.convert(_s, _i, 'body')
    if (_t2, _d2, _s2) != (_t, _d, _s):
        _abv_changed.append(_i)
    _abv_new.append((_g, _i, _t2, _d2, _s2))
assert len(_abv_lib.LOG) == 483, len(_abv_lib.LOG)
SECTIONS[:] = _abv_new
assert [r[1] for r in SECTIONS] == _abv_ids          # no frame added, removed or moved
assert not any(_abv_re.search(r'[Aa]fter the beta', t + d + s) for g, i, t, d, s in SECTIONS)
print("crew after-beta vocab: changed %d sections, %d phrase changes (%s)" % (len(_abv_changed), len(_abv_lib.LOG), ", ".join("%s %d" % (k, sum(1 for r in _abv_lib.LOG if r[2] == k)) for k in ("a-pill", "a-title", "b"))))
if _abv_os.environ.get("ABV_LOG"):
    _abv_json.dump({"phrase": _abv_lib.LOG, "changed": _abv_changed}, open(_abv_os.environ["ABV_LOG"], "w"), ensure_ascii=False)
