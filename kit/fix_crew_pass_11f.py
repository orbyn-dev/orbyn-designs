"""Crew pass 11f (2026-11-17): frames follow the app. Executed by crew.py (exec in its namespace, after fix_crew_pass_10c.py, before build()); reuses _cs_sub, _cs_get
(fix_crew_strings_resync.py, fix_crew_taskboard.py). Idempotent: crew.py rebuilds the page from its sources and every edit asserts the text it replaces and its count.

The app is read only, `git show origin/main:<path>` of orbyn-dev/orbyn-engineering:
  web/src/features/crew/needsyou/assemble.ts (+ frames.test.ts): a background run that spent its budget is "Paused: budget reached", its line is "The run stopped at its budget.
    Raise the budget, or leave it paused." and its one action is Open; the item has no Raise button. StoppedItem.tsx draws "It reached its budget. What it finished is merged or ready;
    the rest is listed." and its Raise button is wired nowhere.
  web/src/features/crew/map/MapView.tsx + model.ts: the Map is a nested list; a worker row draws no subagent row and no collapse ("Reported by the engine").
  web/src/features/crew/autopilot/approvals/CrewSurface.tsx: the Crew views are Approvals, Trust, Background, Inbox, Flow, Board, Map and Lanes; no Review, Merge queue or Digest
    screen (crates/orbyn-core/src/crew/autopilot/README.md: "Backend only: no screen is built from it").
  web/src/features/crew/board/model.ts + BoardView.tsx: the seven columns in the order Queued, Routed, Running, Verifying, Needs you, Passed, Stopped · Cancelled; narrow, the same
    list in the same order with Needs you and Running open and the rest collapsed with their counts.

1  needsyou-background: "Paused: budget reached" and "The run stopped at its budget. Raise the budget, or leave it paused." (Open stays the one action); the description says it.
   background-budget-stopped: the sentence the card ends with ("merged or ready"). No Raise button is drawn anywhere: the code has none on a surface.
6  crew-map-deep: the description said a collapse past about eight rows; the frame collapses after four of seven ("+3 more subagents · Show all 7"). It says that, and that the
   collapse is Planned with the tree (the beta Map draws no subagent row).
7  crew-decisions: the Review queue, "Crew opens on Review" and the daily digest carry a small Planned pill; the sentence after the Autopilot paragraph says the service has them and no screen does.
8  the narrow Board groups follow the app's column order in crew-panel-board, crew-board-narrow-panel, crew-board-narrow-window and crew-tabs-overflow-menu; the window frame opens
   Running as the app does; the descriptions say it.
"""
_P11F = {}


def _p11f(item, *ids):
    lst = _P11F.setdefault(item, [])
    for i in ids:
        if i not in lst:
            lst.append(i)


# ---- 1. needsyou-background
_cs_sub("needsyou-background", "<b>Stopped · Budget</b>", "<b>Paused: budget reached</b>")
_cs_sub("needsyou-background", '<div class="cost">The run stopped at its budget.</div>', '<div class="cost">The run stopped at its budget. Raise the budget, or leave it paused.</div>')
_cs_sub("needsyou-background", "is a row in the inbox: “Stopped · Budget” or “Needs approval”, with its source",
        "is a row in the inbox: “Paused: budget reached” or “Needs approval”, with its source", where="d")
_cs_sub("needsyou-background", "and one action, Open, which opens the run.",
        "and one action, Open, which opens the run. A paused run says what to do in its line, “Raise the budget, or leave it paused”: the row has no Raise button.", where="d")
_cs_sub("background-budget-stopped", "What it finished is ready to review; the rest is listed.", "What it finished is merged or ready; the rest is listed.")
_p11f("1", "needsyou-background", "background-budget-stopped")

# ---- 6. crew-map-deep
_cs_sub("crew-map-deep", "Past about eight rows the rest collapse into “+N more subagents · Show all”.",
        "Seven subagents are drawn as four rows, and the other three collapse into “+3 more subagents · Show all 7”; the collapse is Planned with the tree.", where="d")
_p11f("6", "crew-map-deep")

# ---- 7. crew-decisions: what is not built is Planned
_PILL = ('<span class="cwpv" style="height:16px;margin-left:%s;margin-right:%s;vertical-align:middle" title="Planned: the app has no screen for it; the Crew views are Approvals, Trust, Background, Inbox, Flow, Board, Map and Lanes">Planned</span>')
_cs_sub("crew-decisions", "goes to the top of the Review queue under Full", "goes to the top of the Review queue" + _PILL % ("6px", "0") + " under Full")
_cs_sub("crew-decisions", "Crew opens on Review when items are waiting, otherwise on Flow.", _PILL % ("0", "6px") + "Crew opens on Review when items are waiting, otherwise on Flow.")
_cs_sub("crew-decisions", "The daily digest goes out at 17:00 local time,", _PILL % ("0", "6px") + "The daily digest goes out at 17:00 local time,")
_cs_sub("crew-decisions", "Trust scores always show their sample, and a rate from 10 merges up.</li>",
        "Trust scores always show their sample, and a rate from 10 merges up. The service keeps the merge queue, the watch on main and the Review queue’s records, and no screen reads them yet: "
        "the Review queue, the Merge queue page and the Digest are Planned, and the app’s Crew has the views Approvals, Trust, Background, Inbox, Flow, Board, Map and Lanes.</li>")
_p11f("7", "crew-decisions")

# ---- 8. the Board groups, in the app's column order
_ORDER = ["Queued", "Routed", "Running", "Verifying", "Needs you", "Passed", "Stopped · Cancelled"]


def _blocks(html, start):
    """the run of sibling <div> blocks that begins at `start`: (list of block strings, end index); stops at the first non-div"""
    out, pos = [], start
    while html.startswith("<div", pos):
        depth, i = 0, pos
        for m in re.finditer(r"<div\b|</div>", html[pos:]):
            depth += 1 if m.group(0) != "</div>" else -1
            if depth == 0:
                i = pos + m.end()
                break
        out.append(html[pos:i])
        pos = i
    return out, pos


def _group_name(header):
    text = re.sub(r"<[^>]+>", "", header)
    for name in sorted(_ORDER, key=len, reverse=True):
        if text.startswith(name):
            return name
    raise AssertionError(("board group", text))


def _reorder_board(id_):
    body = _tb_get(id_, "s")
    first = re.search(r'<div class="(?:cwgrp|cwacc)\b', body)
    assert first, id_
    blocks, end = _blocks(body, first.start())
    groups, current = [], None
    for blk in blocks:
        if re.match(r'<div class="(?:cwgrp|cwacc)\b', blk):
            current = [_group_name(blk), [blk]]
            groups.append(current)
        else:
            current[1].append(blk)
    names = [g[0] for g in groups]
    assert sorted(names) == sorted(_ORDER), (id_, names)
    new = "".join("".join(g[1]) for g in sorted(groups, key=lambda g: _ORDER.index(g[0])))
    old = body[first.start():end]
    assert new != old or names == _ORDER
    if new != old:
        _cs_sub(id_, old, new)
    return new != old


for _i in ("crew-panel-board", "crew-board-narrow-panel", "crew-board-narrow-window", "crew-tabs-overflow-menu"):
    _reorder_board(_i)
    _p11f("8", _i)

# the window frame opens Running, as the app does for a narrow board (Needs you and Running)
_RUNNING_HDR = re.search(r'<div class="cwacc">(?:(?!</div>).)*?Running</span><span class="n">1</span></div>', _tb_get("crew-board-narrow-panel", "s"))
assert _RUNNING_HDR
_RUNNING_LIST = _blocks(_tb_get("crew-board-narrow-panel", "s"), _RUNNING_HDR.end())[0][0]
assert _RUNNING_LIST.startswith('<div style="display:flex;flex-direction:column;gap:6px;padding:0 0 6px 8px">') and "Use next in the auth redirect" in _RUNNING_LIST
_WIN_RUNNING = re.search(r'<div class="cwacc">(?:(?!</div>).)*?Running</span><span class="n">1</span></div>', _tb_get("crew-board-narrow-window", "s"))
assert _WIN_RUNNING
_cs_sub("crew-board-narrow-window", _WIN_RUNNING.group(0), _RUNNING_HDR.group(0) + _RUNNING_LIST)   # the panel frame's open header (chevron down), as Needs you has

_cs_sub("crew-panel-board", "Needs you first, then Running, Verifying, Routed and Queued. Passed and Stopped groups are collapsed at the end. The full seven columns are on the Crew page.",
        "the groups follow the board’s column order, Queued, Routed, Running, Verifying, Needs you, Passed and Stopped · Cancelled. Needs you and Running are open; the rest are collapsed with their counts. The full seven columns are on the Crew page.", where="d")
_cs_sub("crew-board-narrow-panel", "the board is a list of state groups: Needs you opens first, then Running; the rest are collapsed with their counts.",
        "the board is a list of the seven state groups in the board’s column order (Queued, Routed, Running, Verifying, Needs you, Passed, Stopped · Cancelled): Needs you and Running are open; the rest are collapsed with their counts.", where="d")
_cs_sub("crew-board-narrow-window", "Below 640 px the Crew page shows the same state-group list, full width,",
        "Below 640 px the Crew page shows the same state-group list, in the same column order with Needs you and Running open, full width,", where="d")
_cs_sub("crew-tabs-overflow-menu", "The ⋯ menu belongs to the Crew view tabs;", "The board list below keeps the app’s column order. The ⋯ menu belongs to the Crew view tabs;", where="d")

print("crew pass 11f:", {k: v for k, v in _P11F.items()})
