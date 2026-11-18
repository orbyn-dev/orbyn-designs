"""Crew rulings 12 (2026-11-18): the queued Products Research rulings. Executed by crew.py (exec in its namespace, after fix_crew_pass_11f.py, before build()); reuses _cs_sub
(fix_crew_strings_resync.py). Idempotent: crew.py rebuilds the page from its sources and every edit asserts the text it replaces and how many copies of it there are.

The app is read only, `git show origin/main:<path>` of orbyn-dev/orbyn-engineering (5d52eb55):
  web/src/features/crew/board/BoardView.tsx, model.ts (a board card draws no button), needsyou/assemble.ts (+ frames.test.ts): no Needs you item has a Raise the budget button;
    "Raise the budget, or leave it paused." is a sentence in the line of a paused background run, its one action is Open
  crates/orbyn-core/src/crew/autopilot/merge/queue.rs: each candidate is merged (--no-ff) onto the branch tip in a scratch checkout and its checks run again on that combined state;
    nothing is rebased
  crates/orbyn-contracts/src/autopilot.rs + merge/api.rs: "Conflicts are found when a merge is tried, not forecast"; AutopilotForecast.conflict_forecast is false
  web/src/features/crew/autopilot/approvals/AutopilotSettings.tsx (#618): the Autopilot by area row with an Open button; AutonomyThresholds.tsx: the back button "Autopilot by area"
    with a left chevron

R1 mergequeue-forecast: the conflict forecast is not built; a Planned pill and a sentence. mergequeue-main: "rebased" becomes "merged onto the branch tip" (3 places in the frame, 1 in
   the description). crew-decisions already says the merge queue, watch on main and Review queue are in the service and have no screen: unchanged.
R2 crew-budget-exhausted: no Raise budget (and no Leave stopped beside it) button on the Needs you card; the description says so.
R4 autonomy-entry: the Planned chip is gone (the row is built, #618) and the sentence under the row is the app's. autonomy-thresholds: the back link is built (#618): no Planned chip, the
   app's chevron-left icon.
"""
_R12 = {}


def _r12(item, *ids):
    lst = _R12.setdefault(item, [])
    for i in ids:
        if i not in lst:
            lst.append(i)


# ---- R1. merge queue
_FC_PILL = ('<span class="cwpv" style="height:16px;margin-left:6px;vertical-align:middle" '
            'title="Planned: the service finds a conflict when a merge is tried; it has no forecast from the dependency graph yet">Planned</span>')
_cs_sub("mergequeue-forecast", '<b>Conflict forecast</b><span class="rtag">Before work starts</span></div>',
        '<b>Conflict forecast</b><span class="rtag">Before work starts</span>' + _FC_PILL + '</div>')
_cs_sub("mergequeue-forecast", "so the person isn’t surprised later. It can be overridden on the Route card.",
        "so the person isn’t surprised later. It can be overridden on the Route card. The forecast is Planned: the service finds a conflict when a merge is tried "
        "and has no forecast from the dependency graph yet, so this page and the router’s ordering by it are a target, not built.", where="d")
_p = _r12("R1", "mergequeue-forecast")

_cs_sub("mergequeue-main", "each candidate is rebased on the ones ahead of it and its required checks run again on the combined state before main moves.",
        "each candidate is merged onto the branch tip in a scratch checkout, one at a time, and its required checks run again on that combined state before main moves.", where="d")
_cs_sub("mergequeue-main", "Rebased on 1 · re-running 2 of 3 checks on the combined state", "Merged onto 1 · re-running 2 of 3 checks on the combined state")
_cs_sub("mergequeue-main", "Waiting for 2 · will be rebased on the result", "Waiting for 2 · will be merged onto the result")
_cs_sub("mergequeue-main", "Each candidate is rebased on the queue ahead of it, and its required checks run again on the combined state before main moves.",
        "Each candidate is merged onto the branch tip in a scratch checkout, one at a time, and its required checks run again on that combined state before main moves.")
_r12("R1", "mergequeue-main")

# ---- R2. no Raise budget button
_cs_sub("crew-budget-exhausted", '<span class="btn">Raise budget</span><span class="ghost">Leave stopped</span>', "")
_cs_sub("crew-budget-exhausted", "If the person is needed to raise the budget, the card shows in Needs you with one action.",
        "The task card shows in the Needs you column with no button: the app’s board cards carry none, and no Needs you item has a Raise the budget button.", where="d")
_r12("R2", "crew-budget-exhausted")

# ---- R4. Autopilot by area entry and the Thresholds back link are built (#618)
_cs_sub("autonomy-entry", '<span style="display:inline-flex;align-items:center;gap:8px"><span class="ghost">Open</span>'
        '<span class="cwpv" style="margin-left:0" title="Planned: Settings › Crew has no link to Autopilot by area yet">Planned</span></span>',
        '<span class="ghost">Open</span>')
_cs_sub("autonomy-entry", "The repo ceiling above applies to every area.", "The Autopilot mode above is the ceiling for every area.")
_cs_sub("autonomy-entry", "The row is Planned: Settings › Crew has no link to the page yet, so the page is reached by its address today. The repo ceiling the page shows is the Autopilot mode chosen here.",
        "The row is built (app pull request #618): its Open button goes to the page. The Autopilot mode chosen here is the ceiling for every area.", where="d")
_r12("R4", "autonomy-entry")

_cs_sub("autonomy-thresholds", '<div style="display:flex;align-items:center;gap:6px"><span class="ghost">‹ Autopilot by area</span>'
        '<span class="cwpv" style="margin-left:0" title="Planned: the app has no link back to Autopilot by area yet">Planned</span></div>',
        '<div style="display:flex;align-items:center;gap:6px"><span class="ghost"><svg class="ic sm" aria-hidden="true"><use href="#i-left"/></svg>Autopilot by area</span></div>')
_cs_sub("autonomy-thresholds", "The back link to Autopilot by area is Planned: the app has no link back yet.",
        "The back link to Autopilot by area is built (app pull request #618).", where="d")
_r12("R4", "autonomy-thresholds")

print("crew rulings 12:", {k: v for k, v in _R12.items()})
