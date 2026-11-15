"""Crew corrections 6 (2026-11-15): Engineering 1 and 2 corrections, each checked against the code first.

Executed by crew.py (exec in its namespace, after fix_crew_guard_classes_c.py, before build()), so it reuses _tb_get/_tb_put (fix_crew_taskboard.py) and _cs_edit/_cs_sub/_cs_all/_EDITS
(fix_crew_strings_resync.py). Idempotent: crew.py rebuilds the page from its sources and every edit asserts the text it replaces and its count. No CSS is added: only classes that exist.

1. Person-approval frames (an approval by you in the Guard): the line of the Approvals bar names the mode the hold belongs to. The code holds a guarded command for you under On
   (guard.test.tsx draws the approval by you under "on"; ApprovalsTab shows MODE_LINE/GUARD_LINE[mode]), so `guard-approved-person` and `guard-approved-person-unknown` say "Autopilot On".
   Not confirmed in code, left as drawn: `approval-person-only` (a person-only request is denied in any mode: ledger.ts), `guard-approve-myself` (Full: no second vendor, chain.ts).
2. System dialog (desktop/src-tauri/src/presence.rs, crates/orbyn-core/src/crew/autopilot/presence.rs): "Worker: <member>\\nTask: <brief outcome>", no model name.
3. working_copy_note: crates/orbyn-core/src/crew/classes/api.rs says "This checkout's copy of the file differs from the committed one. An edit is not in force until it is committed."
   `classes-list` already draws exactly that string; nothing to change.
4. cursor / kimi: both are KnownEngine ids (crates/orbyn-core/src/agents/engines/known.rs). The page holds no "assumed" note on either: nothing to remove (the one "assumed" is contract-consumers' own text).
5. Finding chips: the live chip (web/src/features/crew/flow/live/FlowZoom.tsx, .fv-badge) is neutral for severity and check; the drawn flow screens colour only Fixed (green), Still open
   and Regressed (red) (flow.css .cx-ffs .cx-f/.cx-o/.cx-rg) and keep Unconfirmed and Not checked yet neutral. The page's `fsev hi` (red "high") and `ffs c` (red "Confirmed") have no
   counterpart in the code: they become the neutral chip.
6. The Approvals bar: ApprovalsTab.tsx draws an amber "Needs you · N" chip (only when something waits) and the mode line as a plain chip, and no switch. The page drew a "Needs you | Approvals"
   switch under the tab strip, which already holds Approvals and Inbox: removed, the code's two chips drawn.
"""
import re

_C6_SNAP = {r[1]: r for r in SECTIONS}
_C6_E0 = len(_EDITS)
_C6 = {}


def _c6l(item, *ids):
    lst = _C6.setdefault(item, [])
    for i in ids:
        if i not in lst:
            lst.append(i)


# ---- 1. the mode word of the two "approved by you" frames
for _id in ("guard-approved-person", "guard-approved-person-unknown"):
    _cs_sub(_id, "Autopilot Full · the guard holds guarded commands for you", "Autopilot On · the guard holds guarded commands for you")
    _c6l("1", _id)

# ---- 2. the system dialog: worker name and task title, no model
_C6_WORKER = re.compile(r"Worker: ([a-z]+) · [^<]+<br>Task: ")
for _g, _i, _t, _d, _s in list(SECTIONS):
    _hits = _C6_WORKER.findall(_s)
    if _hits:
        assert len(_hits) == 1, (_i, _hits)
        _m = _C6_WORKER.search(_s)
        _cs_edit(_i, "s", _m.group(0), "Worker: %s<br>Task: " % _m.group(1))
        _c6l("2", _i)
assert _C6["2"] == ["approval-confirm", "guard-approve-myself"], _C6["2"]

# ---- 5. finding chips: the neutral chip where the code has no colour
_cs_all('<span class="fsev hi">', '<span class="fsev">', 3)
_cs_all('<span class="ffs c">', '<span class="ffs">', 3)
# the finding card that holds the chip: the code's card (.fv-find, .cx-ffd) has one neutral border, no red border or tint for a blocking finding (found by eye: a neutral chip inside a red card)
_cs_all('<div class="ffd blk">', '<div class="ffd ">', 2)
_cs_sub("lane-finding", '<div class="fbx red"><div style="display:flex;gap:8px;align-items:center"><span class="fsev">', '<div class="fbx"><div style="display:flex;gap:8px;align-items:center"><span class="fsev">')
_cs_sub("lane-finding", '<span class="st err"><i class="sd"></i>Confirmed · blocks</span>', '<span class="ffs">Confirmed · blocks</span>')
_c6l("5", "lane-anatomy", "lane-security", "lane-finding", "lane-finding-states")

# ---- 6. the Approvals bar as the code draws it
_C6_BAR = re.compile(r'<div class="cwtool"><span class="cwseg"><span class="">Needs you(?: · (\d+))?</span><span class="on">Approvals[^<]*</span></span>(?:<span style="margin-left:auto">([^<]*)</span>)?</div>')
for _g, _i, _t, _d, _s in list(SECTIONS):
    _ms = list(_C6_BAR.finditer(_s))
    if _ms:
        assert len(_ms) == 1, (_i, len(_ms))
        _m = _ms[0]
        _n, _line = _m.group(1), _m.group(2)
        _new = '<div class="cwtool">' + ('<span class="apchip am">Needs you · %s</span>' % _n if _n else "") + ('<span class="apchip">%s</span>' % _line if _line else "") + "</div>"
        _cs_edit(_i, "s", _m.group(0), _new)
        _c6l("6", _i)
assert len(_C6["6"]) == 24, len(_C6["6"])

# ================================================================== proof inside the build: undoing this file's recorded edits, in reverse, gives every earlier section byte for byte
_C6_TOUCHED = sorted({e[0] for e in _EDITS[_C6_E0:]})
for _id in _C6_TOUCHED:
    assert _id in _C6_SNAP, ("an edit of a section that was not there", _id)
    _cur = {w: _tb_get(_id, w) for w in "tds"}
    for _e in reversed([e for e in _EDITS[_C6_E0:] if e[0] == _id]):
        _, _w, _old, _new, _at = _e
        assert _cur[_w][_at:_at + len(_new)] == _new, ("undo", _id, _w, _at)
        _cur[_w] = _cur[_w][:_at] + _old + _cur[_w][_at + len(_new):]
    _g, _i, _t, _d, _s = _C6_SNAP[_id]
    assert (_cur["t"], _cur["d"], _cur["s"]) == (_t, _d, _s), ("not byte-identical after undo", _id)
assert [r[1] for r in SECTIONS] == [r[1] for r in _C6_SNAP.values()], "order or number of the sections changed"
for _id, _r in _C6_SNAP.items():
    if _id not in _C6_TOUCHED:
        assert _tb_get(_id, "s") == _r[4] and _tb_get(_id, "d") == _r[3] and _tb_get(_id, "t") == _r[2], ("untouched section changed", _id)
print("crew corrections 6:", len(_C6_TOUCHED), "changed:", ", ".join(_C6_TOUCHED), "; edits:", len(_EDITS) - _C6_E0, "; ledger:", {k: len(v) for k, v in sorted(_C6.items())})
