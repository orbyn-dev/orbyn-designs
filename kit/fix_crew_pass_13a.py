"""Crew by-eye pass 13a (2026-11-18): Crew batch 5, the next 40 unseen frames of audit/rank-crew-10.json (re-touched or never passed, not in batches 1-4),
opened in Light, Dark and Dim. Executed by crew.py (exec in its namespace, after fix_crew_background_12.py, before build()); reuses _cs_sub (fix_crew_strings_resync.py).
Idempotent: crew.py rebuilds the page from its sources and every edit asserts the text it replaces and how many copies of it there are, so a second run writes the same bytes.

The app is read only, `git show origin/main:<path>` of orbyn-dev/orbyn-engineering (6c419fc3):
  web/src/features/crew/map/MapView.tsx, model.ts (the engine problem is one sentence in a status line, `engineProblem`; no button in it; the empty Map has no buttons)
  web/src/features/crew/autopilot/approvals/CrewSurface.tsx (the page tabs: Approvals, Trust, Background, Inbox, Flow, Board, Map, Lanes)
  web/src/features/crew/flow/live (the zoom of a task is the stage list; no timeline, no Now · following)

D  dash-metric: the two reverts were dated 3 Nov and 6 Nov but sat in week 3 and week 7 of the eight weekly bars (weeks counted back from Sat 7 Nov: week 8 = 1 to 7 Nov);
   dated 30 Sep (week 3) and 28 Oct (week 7).
F  dash-filters: the description said the menu lists the repos that have merges, and the menu lists orbyn-engine with 0 merges (the empty-state frame opens it).
P  flow-check-failed: the Replay timeline under the graph (play, track, Now · following) had no mark; Replay is Planned, the app's zoom of a task has no timeline. A Planned pill.
B  backtest-over-budget: the over-budget dialog (the page behind it, with its Planned and Sample data pills, is covered by the dialog) had no mark; the backtest is not built in v1. A Planned pill after the title.
M  crew-map-offline, crew-map-signedout, crew-map-problems: the banner above the tree draws buttons (Open codex settings, Sign in to codex, Open log) that the app does not have: its engine
   problem is a sentence in a status line, and a failed worker is the word Failed on its row. A "Buttons: Planned" / "Banner: Planned" pill after the sentence and a line in the description.
"""
_P13A = {}


def _p13a(item, *ids):
    lst = _P13A.setdefault(item, [])
    for i in ids:
        if i not in lst:
            lst.append(i)


# ---- D. dash-metric: dates that match the weeks
_cs_sub("dash-metric", '<span class="t10t">3 Nov</span>', '<span class="t10t">30 Sep</span>')
_cs_sub("dash-metric", '<span class="t10t">6 Nov</span>', '<span class="t10t">28 Oct</span>')
_p13a("D", "dash-metric")

# ---- F. dash-filters: the menu lists a repo with no merges
_cs_sub("dash-filters", "The project menu lists the repos that have merges, each with its count, and All projects.",
        "The project menu lists the repos Crew has been used in, each with its merge count (a repo with none says 0 merges and opens the empty page), and All projects.", where="d")
_p13a("F", "dash-filters")

# ---- P. flow-check-failed: Replay is Planned
_P_PILL = ('<span class="cwpv" style="height:16px;margin-left:6px;white-space:nowrap" '
           'title="Planned: Replay is not built; the zoom of a task in the app is the stage list, with no timeline">Planned</span>')
_cs_sub("flow-check-failed", '<i class="spin" aria-label="Live"></i>Now · following</span></div>',
        '<i class="spin" aria-label="Live"></i>Now · following</span>' + _P_PILL + '</div>')
_cs_sub("flow-check-failed", "The usage line is Planned: no Flow route reports it. A check’s name and result",
        "The usage line is Planned: no Flow route reports it. The timeline under the graph (Replay) is Planned: the app’s zoom of a task has no timeline. A check’s name and result", where="d")
_p13a("P", "flow-check-failed")

# ---- B. backtest-over-budget: the dialog is Planned
_cs_sub("backtest-over-budget", '<h4>This backtest is over your budget <span class="st warn"><i class="sd"></i>Needs you</span></h4>',
        '<h4>This backtest is over your budget <span class="st warn"><i class="sd"></i>Needs you</span>'
        '<span class="cwpv" style="height:16px;margin-left:6px;vertical-align:middle" title="Planned: the reviewer backtest is not built in v1">Planned</span></h4>')
_p13a("B", "backtest-over-budget")

# ---- M. the Map banner's buttons are not in the app
_M_TITLE = "Planned: in the app an engine problem is one sentence in a status line above the list, with no buttons"
_M_PILL = ('<span class="cwpv" style="height:16px;margin-left:6px;vertical-align:middle;white-space:nowrap" title="%s">%s</span>')
_cs_sub("crew-map-offline", "Its task waits for you, it did not fail. The other two workers carry on.</span>",
        "Its task waits for you, it did not fail. The other two workers carry on. " + _M_PILL % (_M_TITLE, "Buttons: Planned") + "</span>")
_cs_sub("crew-map-signedout", "it won’t switch engines without you.</span>",
        "it won’t switch engines without you. " + _M_PILL % (_M_TITLE, "Buttons: Planned") + "</span>")
_cs_sub("crew-map-problems", "Why it failed is Planned.</span>",
        "Why it failed is Planned. " + _M_PILL % ("Planned: in the app a failed worker is the word Failed on its row; the banner and Open log are not built", "Banner: Planned") + "</span>")
_cs_sub("crew-map-offline", "so the tree carries a Planned pill.",
        "so the tree carries a Planned pill. In the app the engine problem is one sentence in a status line; the banner’s buttons (Open codex settings) are Planned.", where="d")
_cs_sub("crew-map-signedout", "so the tree carries a Planned pill.",
        "so the tree carries a Planned pill. In the app the engine problem is one sentence in a status line; the banner’s buttons (Sign in to codex) are Planned.", where="d")
_cs_sub("crew-map-problems", "Each node’s branch and tokens are Planned: no route serves them.",
        "Each node’s branch and tokens are Planned: no route serves them. The banner and Open log are Planned: in the app a failed worker is the word Failed on its row.", where="d")
_p13a("M", "crew-map-offline", "crew-map-signedout", "crew-map-problems")

print("pass 13a:", {k: len(v) for k, v in _P13A.items()}, "frames:", sum(len(v) for v in _P13A.values()))
