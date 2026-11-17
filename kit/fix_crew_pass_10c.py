"""Crew by-eye pass 10d (2026-11-17): Crew batch 2, ranks 41-80 of audit/rank-crew-10.json (40 frames), opened in Light, Dark and Dim.
Executed by crew.py (exec in its namespace, after fix_crew_pass_10a.py, before build()); reuses _cs_sub and _cs_all (fix_crew_strings_resync.py). Idempotent: crew.py rebuilds the
page from its sources and every edit asserts the text it replaces and how many copies of it there are, so a second run writes the same bytes.

The app is read only, `git show origin/main:<path>` of orbyn-dev/orbyn-engineering:
  web/src/features/crew/board/BoardView.tsx and board/model.ts (narrow board: all seven columns, in order, Needs you and Running open, the rest collapsed with their counts; a
    card is kind, updated, name, engine and model, owner, "3 of 4 checks passed" as one line, the reason; no bar);
  web/src/features/crew/board/CardMenu.tsx (Cancel and Re-run checks live; Reassign engine, Add reviewer lane and Answer a worker's question are After the beta);
  web/src/features/crew/map/model.ts and crates/orbyn-core/src/crew/flow/map.rs (quiet_of: a running node is "Quiet · 5 min" after 5 minutes and "May be stuck" after 15; nothing
    moves the task to Needs you and there is no Nudge).

A  crew-board-many: the description said "12 tasks here: 8 running"; the frame draws All 31 (columns 7+4+8+3+2+5+2) and "12 workers". It says what is drawn.
B  crew-panel-board: the panel list had six groups and no Routed; the code lists all seven columns, the wide board draws Routed 1 and crew-tabs-overflow-menu draws it in the
   panel. A collapsed Routed 1 group goes before Queued, as in crew-tabs-overflow-menu, and the description names it.
C  crew-decisions: three claims the app does not make. "Quiet for 5 min" is the node word "Quiet · 5 min"; "moves to Needs you as May be stuck, with Nudge, Cancel and
   Reassign" says what the app does (the word on the node) and marks the rest Planned or After the beta; "Checks passed of total, with a bar" is the one line the card draws.
   (crew-node-states has the same Nudge sentence: 1 extra frame.)
D  lanes: the Planned note at the bottom right of the swim lanes (max-width 340) broke "(lanes-messages)" after "lanes-" in 5 frames (lanes-main, lanes-message, lanes-acp,
   lanes-many, lanes-empty: 3 by eye, 2 by script); it gets 460 px, one line.
E  lanes-empty: the 120 px lane area put that note on the Implement lane's track line; the area is 28 px taller so the note has its own row.
F  tag-failed-offline: the description said two choices, the strip draws three (Wait until it's back, Pick another engine, Drop the tag).
"""
_P10C = {}


def _p10c(item, *ids):
    lst = _P10C.setdefault(item, [])
    for i in ids:
        if i not in lst:
            lst.append(i)


# ---- A. crew-board-many
_cs_sub("crew-board-many", "12 tasks here: 8 running.", "31 tasks here and 12 workers: 8 are running.", where="d")
_p10c("A", "crew-board-many")

# ---- B. crew-panel-board: the Routed group
_ROW_Q = ('<div class="cwacc" style="margin:0 10px"><svg class="ic sm" aria-hidden="true"><use href="#i-right"/></svg><span class="st neutral"><i class="sd"></i>Queued</span><span class="n">1</span></div>')
_ROW_R = _ROW_Q.replace("Queued", "Routed")
_cs_sub("crew-panel-board", _ROW_Q, _ROW_R + _ROW_Q)
_cs_sub("crew-panel-board", "Needs you first, then Running, Verifying and Queued.", "Needs you first, then Running, Verifying, Routed and Queued.", where="d")
_p10c("B", "crew-panel-board")

# ---- C. crew-decisions: Quiet word, Nudge, the checks line
_cs_sub("crew-decisions", "shows a neutral “Quiet for 5 min”, not amber;", "shows a neutral “Quiet · 5 min”, not amber;")
_NUDGE_OLD = "At 15 minutes the task moves to Needs you as “May be stuck”, with Nudge, Cancel and Reassign."
_NUDGE_NEW = (_NUDGE_OLD + " In the app today a node only shows the words “Quiet · 5 min” and “May be stuck”: moving the task to Needs you and Nudge are Planned, and Reassign is After the beta.")
_cs_sub("crew-decisions", _NUDGE_OLD, _NUDGE_NEW)
_cs_sub("crew-decisions", "<li>Checks passed of total, with a bar</li>", "<li>Checks passed of total, as one line (“3 of 3 checks passed”, on a passed task only)</li>")
_cs_sub("crew-node-states", "at 15 minutes a quiet task moves to Needs you as “May be stuck”, with Nudge, Cancel and Reassign.",
        "at 15 minutes a quiet task moves to Needs you as “May be stuck”, with Nudge, Cancel and Reassign (in the app today a node only shows the words Quiet and May be stuck: "
        "moving the task to Needs you and Nudge are Planned, and Reassign is After the beta).", where="d")
_p10c("C", "crew-decisions", "crew-node-states")

# ---- D. the Planned note under the swim lanes: one line
_NOTE_OLD = "position:absolute;right:14px;bottom:8px;z-index:5;display:flex;align-items:center;gap:6px;max-width:340px"
_NOTE_NEW = _NOTE_OLD.replace("max-width:340px", "max-width:460px")
for _i in ("lanes-main", "lanes-message", "lanes-acp", "lanes-many", "lanes-empty"):
    _cs_sub(_i, _NOTE_OLD, _NOTE_NEW)
    _p10c("D", _i)

# ---- E. lanes-empty: the note gets its own row
_cs_sub("lanes-empty", '<div class="ltl" style="flex:none;height:120px"><svg width="760" height="120"', '<div class="ltl" style="flex:none;height:148px"><svg width="760" height="120"')
_p10c("E", "lanes-empty")

# ---- F. tag-failed-offline: three choices
_cs_sub("tag-failed-offline", "with two choices: Wait until it’s back, or Pick another engine.", "with three choices: Wait until it’s back, Pick another engine or Drop the tag.", where="d")
_p10c("F", "tag-failed-offline")

print("crew pass 10d:", {k: v for k, v in _P10C.items()})
