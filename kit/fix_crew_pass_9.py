#!/usr/bin/env python3
"""Crew by-eye pass 9 (seed 20261117): defects found by eye in the sample, fixed from the code (read only, orbyn-engineering origin/main):
crates/orbyn-core/src/crew/background.rs, web/src/generated/Background*.ts, docs/crew.md "As built (slice 4h, state)", web/src/features/crew/autopilot/approvals/Background.tsx.
Executed by crew.py (exec in its namespace, after fix_crew_join_tag_route.py, before build()); reuses _cs_sub/_cs_edit/_tb_get. Idempotent: crew.py rebuilds the page from its sources and every edit asserts the text it replaces.

A. Schedule trigger: the service takes `every_hours` (1 to 720), nothing else ("Every weekday at 07:00" has no field). Reads "Every 24 hours" in background-list, -new, -narrow-panel, -triggers.
B. Dependency-update trigger: the only setting is `ecosystem` (optional). "Dependabot or Renovate PRs" (a source the code does not name) reads "Ecosystem: npm".
C. background-new: the form lacked the crew's name (1 to 80 characters, required) and drew a token budget; the budget is `turns` (1 to 1000) and `minutes` (1 to 1440) per run, set at creation and never changed. A new crew starts switched off.
D. background-runs: row 2 said "Waiting for review" beside a Merged chip: under Autopilot On a Low change merges and the person reviews after the merge (the page's own sentence): "Merged · waiting for your review · Low".
E. flow-empty-tasks: the sidebar Crew count read 4 beside "Needs you 0" and "0 tasks"; the count is the Needs you count (no item here), so it is not drawn.
Not changed (listed in the PR as questions): Review-tab frames (background-budget-stopped), the Autopilot column and Merged state (not in the service's wire shape), Raise the budget (the service never changes a budget), empty page header.
"""
_P9 = {}


def _p9(item, *ids):
    lst = _P9.setdefault(item, [])
    for i in ids:
        if i not in lst:
            lst.append(i)


# ---- A. schedule
_WK = "Every weekday at 07:00"
_A = [i for _g, i, _t, _d, _s in list(SECTIONS) if _WK in _s]
assert sorted(_A) == ["background-list", "background-narrow-panel", "background-new", "background-triggers"], _A
for _id in _A:
    _cs_sub(_id, _WK, "Every 24 hours", count=_tb_get(_id, "s").count(_WK))
    _p9("A", _id)

# ---- B. dependency update trigger
_cs_sub("background-triggers", "Dependabot or Renovate PRs", "Ecosystem: npm")
_p9("B", "background-triggers")

# ---- C. background-new
_cs_sub("background-new", '<div class="fld2"><span style="color:var(--t3)">Template</span>',
        '<div class="fld2"><span style="color:var(--t3)">Name</span><span class="inp" style="font-family:var(--sans)">Fix failing CI</span></div>'
        '<div class="fld2"><span style="color:var(--t3)">Template</span>')
_cs_sub("background-new", '<span style="color:var(--t3)">Budget for each run</span><span class="inp" style="font-family:var(--sans)">claude 300k tokens · codex 250k tokens</span></div>',
        '<span style="color:var(--t3)">Budget for each run · set now, not changed later</span><span class="inp" style="font-family:var(--sans)">40 turns · 30 minutes</span></div>')
_cs_sub("background-new", "It is kept on this device.</p>", "It is kept on this device and starts switched off: turning it on is its own step.</p>")
_d = _tb_get("background-new", "d")
_cs_edit("background-new", "d", _d, _d.replace("and a budget for each run.", "a name, and a budget for each run (turns and minutes, set now and not changed later).") if "and a budget for each run." in _d else _d)
_p9("C", "background-new")

# ---- D. background-runs
_cs_sub("background-runs", "<span>Waiting for review · Low</span>", "<span>Merged · waiting for your review · Low</span>")
_p9("D", "background-runs")

# ---- E. flow-empty-tasks: no Needs you item, so no count
_cs_sub("flow-empty-tasks", '<span class="cwpv">Preview</span><span class="n">4</span></div>', '<span class="cwpv">Preview</span></div>')
_p9("E", "flow-empty-tasks")
