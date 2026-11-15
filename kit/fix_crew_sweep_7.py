#!/usr/bin/env python3
"""Crew sweep 7 (2026-11-15): the defect classes #282 found by eye in a seeded sample and listed as still open page-wide, fixed on the rest of the Crew page with the same decisions.
Executed by crew.py (exec in its namespace, after fix_seeded_40_2.py, before build()), so it reuses _cs_sub/_cs_edit/_tb_get (fix_crew_strings_resync.py, fix_crew_taskboard.py) and SECTIONS.
Idempotent: crew.py rebuilds the page from its sources, and every edit asserts the text it replaces and its count. No CSS is added: only classes that exist. Crew artifact only.

Compared with the real app (orbyn-dev/orbyn-engineering origin/main fbf19fee, read only): web/src/product/runs/stateLabels.ts (awaiting_approval = "Waiting for you"); web/src/features/crew
(no "Add member" anywhere in the repo, no Leases view, no tagging in the composer; the crew header holds Pause crew and Stop crew only, CrewFrame.tsx).

A. Header contradicting an open approval (the #282 recipe of backtest-narrow-panel and oracle-narrow-panel): a thread whose own approval card (Needs you, Deny, Allow) is open said
   "Working · 42s" with a spinner. It reads "Waiting for you" with the amber dot, the project count includes the thread (1 to 2), the thread row has the amber dot and the composer shows Stop.
   26 frames: every Crew frame with a Working header and an open ask card in the thread (nothing else has both).
B. "Add member" in the Crew header: no code. Small Planned pill on the button, in the page's own wording (.cwpv "Planned"). 13 frames.
C. The same class, decision-free, Crew only:
   C1 leases: lease-list, lease-request, lease-conflict. The Leases table (and the lease dialogs) have no counterpart: Planned on the table, as lease-transfer.
   C2 tagging in the composer: tag-suggest, tag-suggest-model, tag-suggest-role, tag-suggest-empty, tag-suggest-unmapped, tag-chip-model, tag-narrow: the composer pill of tag-chip.
   C3 tagging on cards: tag-narrow-panel: Planned beside "Assigned by you" on the two tagged cards, as tag-board.
   C4 join-joined: the fourth Map node (Aider in my terminal) was cut at the bottom of the canvas under the joined banner, as join-revoked in #282 (found by eye): canvas and frame 60 px taller.
Left as drawn: tag-route (the core does produce "Assigned by you (@codex)", crates/orbyn-core/src/crew/tests/overrides.rs; whether the Route card is drawn is a design call).
"""
import re

_S7 = {}


def _s7(item, *ids):
    lst = _S7.setdefault(item, [])
    for i in ids:
        if i not in lst:
            lst.append(i)


# ---- A. Waiting for you
_S7_WORK = '<span class="status"><i class="spin" aria-label="Working"></i>Working · 42s</span>'
_S7_A = []
for _g, _i, _t, _d, _s in list(SECTIONS):
    if _S7_WORK in _s and '<div class="ask">' in _s:
        _S7_A.append(_i)
assert len(_S7_A) == 26, (len(_S7_A), _S7_A)
for _id in _S7_A:
    _s = _tb_get(_id, "s")
    assert '<span class="lab"><span class="dot amber"></span>Needs you</span>' in _s and '<span class="ghost">Deny</span><span class="btn">Allow</span>' in _s, ("no open approval", _id)
    _cs_sub(_id, _S7_WORK, '<span class="status"><span class="dot amber"></span>Waiting for you</span>')
    _cs_sub(_id, '<span class="n amber">1</span>', '<span class="n amber">2</span>')
    _cs_sub(_id, '<i class="spin" aria-label="Working"></i></span></div><div class="nav sub"><span class="nm">Project icon picker</span>',
            '<span class="dot amber"></span></span></div><div class="nav sub"><span class="nm">Project icon picker</span>')
    _cs_sub(_id, '<span class="send"><svg class="ic"><use href="#i-up"/></svg></span>', STOP)
    _s7("A", _id)

# ---- B. Add member (no code): Planned on the button
_AM = '<span class="ghost"><svg class="ic sm" aria-hidden="true"><use href="#i-plus"/></svg>Add member</span>'
_AM_PL = ('<span class="ghost"><svg class="ic sm" aria-hidden="true"><use href="#i-plus"/></svg>Add member'
          '<span class="cwpv" style="height:16px" title="Planned: the app has no Add member button yet">Planned</span></span>')
_AM_NOTE = " Add member is Planned: the app’s Crew header has no such button yet."
for _g, _i, _t, _d, _s in list(SECTIONS):
    if "Add member" in _s:
        _cs_sub(_i, _AM, _AM_PL)
        _cs_edit(_i, "d", _tb_get(_i, "d"), _tb_get(_i, "d") + _AM_NOTE)
        _s7("B", _i)
assert len(_S7["B"]) == 13, _S7["B"]

# ---- C1. Leases
_S7_LS = ('<span class="cwpv" style="height:16px;margin-left:6px;vertical-align:middle" '
          'title="Planned: the app has no Leases view and no transfer; the Map draws a node\'s lease as one line">Planned</span>')
_LS_NOTE = " The Leases table is Planned: the app draws a node’s lease as one line on the Map."
for _id in ("lease-list", "lease-request", "lease-conflict"):
    _cs_sub(_id, '<div class="h">Paths</div>', '<div class="h">Paths' + _S7_LS + '</div>')
    if _id != "lease-list":
        _cs_sub(_id, '<span class="cwpv">Preview</span></h4>', '<span class="cwpv">Preview</span>' + _S7_LS + '</h4>')
    _cs_edit(_id, "d", _tb_get(_id, "d"), _tb_get(_id, "d") + _LS_NOTE)
    _s7("C1", _id)

# ---- C2. Tagging in the composer
_TAG_PL = ('<span class="cwpv" style="height:16px;margin-left:6px;vertical-align:middle" '
           'title="Planned: no tag routing in the beta, so the composer has no tagging placeholder yet">Planned</span>')
for _id in ("tag-suggest", "tag-suggest-model", "tag-suggest-role", "tag-suggest-empty", "tag-suggest-unmapped", "tag-chip-model", "tag-narrow"):
    _cs_sub(_id, '<span class="t7cur"></span></span>', '<span class="t7cur"></span>' + _TAG_PL + '</span>')
    _cs_edit(_id, "d", _tb_get(_id, "d"), _tb_get(_id, "d") + " Tagging is Planned: the beta routes no tags, so the composer has no tagging.")
    _s7("C2", _id)

# ---- C3. Tagging on cards
_cs_sub("tag-narrow-panel", '<span style="flex-basis:100%">Assigned by you</span></div>',
        '<span style="flex-basis:100%">Assigned by you</span><span class="cwpv">Planned</span></div>', count=2)
_cs_edit("tag-narrow-panel", "d", _tb_get("tag-narrow-panel", "d"), _tb_get("tag-narrow-panel", "d") + " The tag on a card is Planned: the beta has no tag routing.")
_s7("C3", "tag-narrow-panel")

# ---- C4. clipped Map node
_cs_sub("join-joined", '<div class="app uni has-side" style="height:860px">', '<div class="app uni has-side" style="height:920px">')
_cs_sub("join-joined", '<div class="cwmap" style="height:640px">', '<div class="cwmap" style="height:700px">')
_s7("C4", "join-joined")

print("crew sweep 7:", {k: len(v) for k, v in sorted(_S7.items())}, "; frames:", len(set().union(*map(set, _S7.values()))))
