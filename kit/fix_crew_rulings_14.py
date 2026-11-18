"""Crew rulings 14 (2026-11-18): Products Research rulings 2 and 4. Executed by crew.py (exec in its namespace, after fix_crew_rulings_13.py, before build()); reuses _cs_sub / _cs_edit
(fix_crew_strings_resync.py). Idempotent: crew.py rebuilds the page from its sources and every edit asserts the text it replaces and how many copies of it there are.

The app is read only, `git show origin/main:<path>` of orbyn-dev/orbyn-engineering (634a9a80):
  web/src/features/crew/settings/crew.tsx: "Exchanges ... A repo rule can lower it." / "Posts ... A repo rule can lower it, never raise it." / Repo rules "Rules live in .orbyn/crew.json in each repo and can add stages or tighten these limits."
  crates/orbyn-core/src/crew/classes/ (slice 4i, #572, #580): .orbyn/crew.json is read for class rules; crates/orbyn-core/src/crew/review/rules.rs: a rule only adds a lane or tightens
  web/src/features/crew/autopilot/approvals/CrewSurface.tsx: the Crew views are Approvals, Trust, Background, Inbox, Flow, Board, Map and Lanes (no Report tab)
  web/src/features/crew/map/MapView.tsx: a member's detail has Open on Board, Close and a menu (Open thread, Cancel, Re-run checks, Reassign engine ... are inert); no Open log, Retry or Sign in button

2  settings-crew, crew-decisions: the sentence "aren't read from the repo" is replaced: a repo rule in .orbyn/crew.json is read (for class rules) and may only lower the exchange and
   post limits, never raise them. settings-crew's rows follow crew.tsx.
4d flow-task, flow-task-loop, flow-artifact-diff, flow-lanes-many, flow-pr-review, guard-in-flow: the Replay timeline under the graph gets the Planned pill and a description line
   (as flow-check-failed in #318).
4e crew-decisions: the Report tab of the crew page is Planned (the app has no Report tab; Review is already marked Planned there).
4f crew-node-states: the card buttons the Map lacks (Open, Open log, Retry, Sign in to codex) get a pill like Answer and Reassign engine already have.
"""
import json as _json14
import os as _os14

_R14 = {}


def _r14(item, *ids):
    lst = _R14.setdefault(item, [])
    for i in ids:
        if i not in lst:
            lst.append(i)


# ---- 2. repo rules are read, and only lower
_cs_sub("settings-crew",
        "are read-only defaults and aren’t read from the repo. The repo’s .orbyn/crew.json holds",
        "are read-only defaults here; a repo rule in .orbyn/crew.json can lower them, never raise them (Orbyn reads the file for class rules). The repo’s .orbyn/crew.json holds", where="d")
_cs_sub("settings-crew", "How many messages two members may trade before the lead steps in.</small>",
        "How many messages two members may trade before the lead steps in. A repo rule can lower it.</small>")
_cs_sub("settings-crew", "A limit that stops a runaway conversation.</small>",
        "A limit that stops a runaway conversation. A repo rule can lower it, never raise it.</small>")
_cs_sub("settings-crew",
        "<small>Each repo’s .orbyn/crew.json holds review lanes (add or tighten, never remove), allowed hosts, the repository’s own checks and path classes. Orbyn only reads it. Personal defaults are on this page.</small>",
        "<small>Rules live in .orbyn/crew.json in each repo and can add stages or tighten these limits, never raise them. Orbyn reads the file for class rules and never writes it. "
        "Personal defaults are on this page.</small>")
_r14("2", "settings-crew")
_cs_sub("crew-decisions", "are read-only defaults in Settings › Crew; they aren’t read from the repo.",
        "are defaults in Settings › Crew; a repo rule in .orbyn/crew.json can lower them, never raise them (Orbyn reads the file for class rules).")
_r14("2", "crew-decisions")

# ---- 4d. Replay timeline is Planned in the six sibling Flow frames
_P_PILL14 = ('<span class="cwpv" style="height:16px;margin-left:6px;white-space:nowrap" '
             'title="Planned: Replay is not built; the zoom of a task in the app is the stage list, with no timeline">Planned</span>')
_P_OLD14 = '<i class="spin" aria-label="Live"></i>Now · following</span></div>'
_P_NOTE14 = " The timeline under the graph (Replay) is Planned: the app’s zoom of a task has no timeline, so the play control, the track and Now · following are a target."
for _sid in ("flow-task", "flow-task-loop", "flow-artifact-diff", "flow-lanes-many", "flow-pr-review", "guard-in-flow"):
    _cs_sub(_sid, _P_OLD14, '<i class="spin" aria-label="Live"></i>Now · following</span>' + _P_PILL14 + '</div>')
    _d = _tb_get(_sid, "d")
    assert _P_NOTE14 not in _d
    _cs_edit(_sid, "d", _d, _d + _P_NOTE14)
    _r14("4d", _sid)

# ---- 4e. crew-decisions: the Report tab
_RT = ('<span class="cwpv" style="height:16px;margin-left:6px;vertical-align:middle" '
       'title="Planned: the Crew views in the app are Approvals, Trust, Background, Inbox, Flow, Board, Map and Lanes; there is no Report tab">Planned</span>')
_cs_sub("crew-decisions", "Flow (its home), Map, Board, Lanes, Inbox and Report tabs.",
        "Flow (its home), Map, Board, Lanes and Inbox tabs, and a Report tab." + _RT)
_r14("4e", "crew-decisions")

# ---- 4f. crew-node-states: pills for the buttons the code lacks
_NS = "crew-node-states"
_BP = '<span class="cwpv" style="margin-left:%s" title="%s">%s</span>'
_TIT_OPEN = "After the beta: a member’s detail has Open on Board; Open thread is not built"
_TIT_LOG = "Planned: the Map has no Open log button; a failed worker is the word Failed on its row"
_TIT_RETRY = "Planned: the Map has no Retry button; a member’s menu has no Retry"
_TIT_SIGN = "Planned: the Map has no Sign in button; the engine problem is one sentence in a status line"
_cs_sub(_NS, '<span class="cwpv" style="margin-left:0">Answer: After the beta</span></div>',
        '<span class="cwpv" style="margin-left:0">Answer: After the beta</span>' + _BP % ("6px", _TIT_OPEN, "Open: After the beta") + '</div>')
_cs_sub(_NS, '<span class="cwpv" style="margin-left:0">Reassign engine: After the beta</span></div></div></div><div><div class="cwcap" style="padding:0 0 6px;color:var(--t2)">Quiet</div>',
        '<span class="cwpv" style="margin-left:0">Reassign engine: After the beta</span>' + _BP % ("6px", _TIT_LOG, "Open log: Planned")
        + '</div></div></div><div><div class="cwcap" style="padding:0 0 6px;color:var(--t2)">Quiet</div>')
_cs_sub(_NS, '<span class="ghost">Retry</span></div><div style="margin-top:6px"><span class="cwpv" style="margin-left:0">Reassign engine: After the beta</span></div>',
        '<span class="ghost">Retry</span></div><div style="margin-top:6px"><span class="cwpv" style="margin-left:0">Reassign engine: After the beta</span>' + _BP % ("6px", _TIT_RETRY, "Retry: Planned") + '</div>')
_cs_sub(_NS, '<span class="btn">Sign in to codex</span><span class="ghost">Reassign engine</span></div><div style="margin-top:6px"><span class="cwpv" style="margin-left:0">Reassign engine: After the beta</span></div>',
        '<span class="btn">Sign in to codex</span><span class="ghost">Reassign engine</span></div><div style="margin-top:6px"><span class="cwpv" style="margin-left:0">Reassign engine: After the beta</span>'
        + _BP % ("6px", _TIT_SIGN, "Sign in to codex: Planned") + '</div>')
_d = _tb_get(_NS, "d")
_N4F = (" The card buttons the Map lacks carry a pill like Answer and Reassign engine: Open (After the beta; a member’s detail has Open on Board), Open log, Retry and Sign in to codex (Planned). "
        "The Map in the app shows the state and its words and no buttons on a row.")
assert _N4F not in _d
_cs_edit(_NS, "d", _d, _d + _N4F)
_r14("4f", _NS)

print("crew rulings 14:", {k: v for k, v in _R14.items()})

if _os14.environ.get("RULINGS14_IDS"):
    _ids = sorted({_i for _v in _R14.values() for _i in _v})
    _f = _os14.path.join(_os14.path.dirname(HERE), "audit", "fix-pr-ids-14.json")
    _data = _json14.load(open(_f)) if _os14.path.exists(_f) else {}
    _cur = _data.get("crew-designs", [])
    for _i in _ids:
        if _i not in _cur:
            _cur.append(_i)
    _data["crew-designs"] = _cur
    _json14.dump(_data, open(_f, "w"), indent=1)
