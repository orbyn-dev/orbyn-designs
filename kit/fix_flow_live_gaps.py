"""Crew Flow live gaps (2026-11-15): accepted rulings for the live Flow view built from Crew v41 (app PR orbyn-dev/orbyn-engineering#558).

Executed by crew.py (exec in its namespace, after fix_crew_leftovers.py, before build()), so it reuses the helpers of fix_crew_taskboard.py (_tb_get, _tb_put,
_TB_PLN). Idempotent: crew.py rebuilds the page from its sources and every edit asserts that the text it replaces is there, with its expected count. No CSS is
added: the page head stays the one pinned by fix_crew_final_pass.py (kit/crew_head_pinned.html); the new frames and labels use the existing classes and tokens.
Wording and layout of the live view are taken from web/src/features/crew/flow/live/ (FlowView.tsx, FlowZoom.tsx, model.ts) and web/src/product/ui/states.tsx
of that PR; the sample values come from its mock (web/mock/flow.ts).

RULINGS
1. Six new frames: flow-empty-crews, flow-empty-tasks, flow-empty-filter, flow-truncated, flow-task-404, flow-source-error (placed after flow-artifact-pruned).
2. The engine filter of the Flow list is a native select listing the engines on the current crew, not a menu: redrawn in flow-all (the only Flow frame that draws it).
3. The wide graph carries a small Planned label on the graph itself (32 frames); the zoom at every width is the stage list of flow-narrow-window, followed by
   Brief, Route, Findings, Gates, Rounds, Merge and main, You. flow-narrow-window and flow-narrow-panel are checked against the code.
4. A task with no route says "Not routed yet." (the board cards in Queued).
5. A review_waiting cell says "Waiting"; its tooltip and legend text is "Waiting for your review after the merge".
6. The inert Review button: "The Review queue is not in this app yet" in the flow-you-* frames and risk-high-on (the drawn Review buttons are disabled).
7. The Crew row of the left bar (after Pull requests, Preview chip) stays as drawn; the crews list under it is Planned and is not drawn.
"""
import re

_FL_PLN = _TB_PLN                                  # <span class="cwpv">Planned</span>
_FL_WAIT = "Waiting for your review after the merge"
_FL_NOQ = "The Review queue is not in this app yet"
_FL_LATER = "Available when the write route ships"


def _fl_sec(id_):
    for r in SECTIONS:
        if r[1] == id_:
            return r
    raise SystemExit("fix_flow_live_gaps: no section " + id_)


def _fl_sub(id_, old, new, count=1, where="s"):
    txt = _tb_get(id_, where)
    assert txt.count(old) == count, ("fix_flow_live_gaps", id_, where, old[:100], txt.count(old))
    _tb_put(id_, where, txt.replace(old, new))


def _fl_desc(id_, sentence):
    d = _tb_get(id_, "d")
    assert sentence not in d, (id_, sentence)
    _tb_put(id_, "d", d + " " + sentence)


def _fl_ic(n, st=""):
    return '<svg class="ic sm" aria-hidden="true"%s><use href="#i-%s"/></svg>' % ((' style="%s"' % st) if st else "", n)


# ============================================================ pieces of the live view, from flow-all
_FA = _fl_sec("flow-all")[4]
_FA_SIDE = _FA[:_FA.index('<main class="emain"')]
_FA_TABS = re.search(r'<div class="cwtabs">.*?</span></div>', _FA, re.S).group(0)
_FA_TABS = re.sub(r'<span class="end">.*?</span></div>$', "</div>", _FA_TABS)
_FA_TABS_BARE = _FA_TABS.replace("Review · 7", "Review").replace("Inbox · 4", "Inbox")
_FA_TABLE = re.search(r'<div class="fta">.*?</div></div>(?=<div class="cwcap")', _FA, re.S).group(0)
_FA_CUTS = [m.start() for m in re.finditer(r'<div class="r[ "]', _FA_TABLE)]
_FA_PARTS = [_FA_TABLE[x:y] for x, y in zip(_FA_CUTS, _FA_CUTS[1:] + [len(_FA_TABLE) - len("</div>")])]   # the header row, then one part per task row
assert len(_FA_PARTS) == 9 and _FA_PARTS[0].startswith('<div class="r h"'), len(_FA_PARTS)

_FL_SELECT_ST = "height:26px;padding:0 10px;border-radius:8px;background:var(--raise);color:var(--t1);font-size:12px;display:inline-flex;align-items:center;gap:6px;box-sizing:border-box"


def _fl_select(label, width=""):
    """a native select as the app draws it: a sunken field with the value and the arrow at its end"""
    w = (";width:" + width) if width else ""
    return '<span class="fsel" style="%s%s">%s%s</span>' % (_FL_SELECT_ST, w, label, _fl_ic("down", "margin-left:auto;color:var(--t3)"))


_FL_CREWROW = 'Crew<span class="cwpv">Preview</span><span class="n">4</span></div>'
assert _FA_SIDE.count(_FL_CREWROW) == 1
_FA_SIDE_NOCOUNT = _FA_SIDE.replace(_FL_CREWROW, 'Crew<span class="cwpv">Preview</span></div>')    # no crew is running: the row carries no count


def _fl_frame(ph_sub, tabs, body, acts=True, side=None):
    ph = ('<div class="ph"><h3>Crew<span class="cwpv">Preview</span></h3>' + ('<span class="sub">%s</span>' % ph_sub if ph_sub else "") +
          ('<div class="acts"><span class="ghost">' + _fl_ic("pause") + 'Pause crew</span><span class="ghost">' + _fl_ic("stop") + 'Stop crew</span></div>' if acts else "") + '</div>')
    return ((side or _FA_SIDE) + '<main class="emain" style="grid-template-columns:minmax(0,1fr)"><div class="cwpg">' + ph + tabs + body + '</div></main></div></div></div>')


def _fl_crewrow(label="Login redirect crew · 31 tasks, 7 finished"):
    return ('<div style="display:flex;align-items:center;gap:8px;padding:12px 20px 0;color:var(--t3);font-size:12px"><span>Crew</span>' +
            _fl_select(label, "360px") + '</div>')


def _fl_tool(chips, shown, on="All", search="", engine="Engine: any"):
    out = '<div class="cwtool"><span class="srch">' + _fl_ic("search") + (('<span style="color:var(--t1)">%s</span>' % search) if search else "Find a task") + '</span>'
    for name, n in chips:
        ico = _fl_ic("alert") if name == "Needs you" else ""
        out += '<span class="fil%s">%s%s %s</span>' % (" on" if name == on else "", ico, name, n)
    out += _fl_select(engine) + '<span class="end" style="margin-left:auto">%s</span></div>' % shown
    return out


_FL_CHIPS = [("All", 31), ("Needs you", 2), ("Reviewing", 5), ("Failed", 2), ("Passed", 5)]
_FL_CHIPS0 = [(n, 0) for n, _ in _FL_CHIPS]


def _fl_empty(title):
    """the app's Empty: its title alone, left aligned"""
    return '<div style="padding:16px 20px;color:var(--t3)"><p style="margin:0;color:var(--t1);font-size:14px;font-weight:500">%s</p></div>' % title


def _fl_error(title, msg="Check that the Orbyn service is running.", compact=False):
    """the app's ErrorState for a network failure: alert icon, bold title, the line, Retry at the end (red is only for the failure)"""
    return ('<div class="cwbn red" style="margin:%s"><span style="color:var(--red);flex:none;display:inline-flex">%s</span><span style="display:flex;flex-direction:column;min-width:0;flex:1"><b style="font-weight:600">%s</b>'
            '<span style="color:var(--t2)">%s</span></span><span class="acts"><span class="btn" style="height:26px">Retry</span></span></div>') % ("0" if not compact else "0", _fl_ic("alert"), title, msg)


_FL_NEW = []

# 1a. No crews running
_FL_NEW.append(("flow-empty-crews", "Flow: no crews running",
                "When the Flow read finds no crew with work, the Flow tab shows the line “No crews running”, with no crew picker and no filters. It is a state, not an error, so it is neutral and has no button. "
                "While Crew Preview is off the Flow tab is not drawn at all. Sample: the page header carries no crew name because there is no crew.",
                _fl_frame("", _FA_TABS_BARE, _fl_empty("No crews running"), acts=False, side=_FA_SIDE_NOCOUNT)))

# 1b. A crew with no tasks yet
_FL_NEW.append(("flow-empty-tasks", "Flow: a crew with no tasks yet",
                "A crew that exists but has no task shows the filters as they are, every count at 0 and “0 of 0 shown”, then the line “No tasks yet”. The crew picker above the filters is a select of the crews that have work "
                "(“{crew} · {n} tasks, {m} finished”). Sample: names and counts are examples.",
                _fl_frame("Login redirect crew · 0 tasks", _FA_TABS_BARE, _fl_crewrow("Login redirect crew · 0 tasks, 0 finished") + _fl_tool(_FL_CHIPS0, "0 of 0 shown") + _fl_empty("No tasks yet"))))

# 1c. Nothing matches the filter, the search or the engine
_FL_NEW.append(("flow-empty-filter", "Flow: no task matches the filter",
                "When a filter, the search or the engine matches no task, the list reads “No tasks match” and the count reads “0 of 0 shown”. The chips keep the counts of the whole crew, so a person sees what the filter hid. "
                "With every filter clear and no task at all, the line is “No tasks yet” (flow-empty-tasks). Sample: names and counts are examples.",
                _fl_frame("Login redirect crew · 31 tasks", _FA_TABS_BARE,
                          _fl_crewrow() + _fl_tool(_FL_CHIPS, "0 of 0 shown", on="Passed", search="rate limit") + _fl_empty("No tasks match"))))

# 1d. A crew with more tasks than one read covers
_FL_TR_TABLE = '<div class="fta">' + "".join(_FA_PARTS[:7]) + '</div>'
_FL_TR_NOTE = '<div class="cwbn" style="margin:12px 20px 0"><span role="note">This crew has more tasks than one read covers; the newest are shown.</span></div>'
_FL_TR_MORE = '<div style="display:flex;justify-content:center;padding:14px 20px"><span class="ghost" style="height:26px;padding:0 12px">Show more</span></div>'
_FL_NEW.append(("flow-truncated", "Flow: a crew with more tasks than one read covers",
                "When the crew has more tasks than one read covers, a note above the list says so: “This crew has more tasks than one read covers; the newest are shown.” The note is neutral, not amber: it asks the person for no decision. "
                "The count reads “6 of 500 shown” and Show more reads the next page. Sample: names and counts are examples.",
                _fl_frame("Login redirect crew · 500 tasks", _FA_TABS_BARE,
                          _fl_crewrow("Login redirect crew · 500 tasks, 481 finished") +
                          _fl_tool([("All", 500), ("Needs you", 2), ("Reviewing", 5), ("Failed", 12), ("Passed", 481)], "6 of 500 shown") +
                          _FL_TR_NOTE + '<div style="padding:8px 0 0">' + _FL_TR_TABLE + '</div>' + _FL_TR_MORE)))

# 1e. A task that is not in Flow
_FL_NEW.append(("flow-task-404", "Flow: a task that isn’t in Flow",
                "When the task read answers that the task is not there (it was removed, or the link is old), the zoom keeps the All tasks button and says “This task isn’t in Flow”. Any other failure is the error state “Can’t read this task” with Retry. "
                "The crew picker stays above, so another crew is one choice away.",
                _fl_frame("Login redirect crew · 31 tasks", _FA_TABS_BARE,
                          _fl_crewrow() + '<div style="padding:12px 20px 0"><span class="ghost" style="height:26px;padding:0 10px">All tasks</span></div>' + _fl_empty("This task isn’t in Flow"))))

# 1f. The crews can't be read
_FL_NEW.append(("flow-source-error", "Flow: can’t read Flow",
                "When the list of crews can’t be read, the Flow tab says “Can’t read Flow”, with one line for the cause and Retry. With the service stopped the line is “Check that the Orbyn service is running.”; any other failure shows the service’s own message and a Details disclosure with its code. "
                "Red marks the failure. A refresh that fails after a list was shown keeps the list. Sample: the page header carries no crew name because no crew was read.",
                _fl_frame("", _FA_TABS_BARE, '<div style="padding:16px 20px">' + _fl_error("Can’t read Flow") + '</div>', acts=False, side=_FA_SIDE_NOCOUNT)))

_FL_NEW_IDS = [x[0] for x in _FL_NEW]

_fl_after = [i for i, r in enumerate(SECTIONS) if r[1] == "flow-artifact-pruned"][0] + 1
_fl_group = _fl_sec("flow-all")[0]
assert not any(r[1] in _FL_NEW_IDS for r in SECTIONS), "already added"
for _n, (_id, _t, _d, _s) in enumerate(_FL_NEW):
    SECTIONS.insert(_fl_after + _n, (_fl_group, _id, _t, _d, _s))


# ============================================================ 2. the engine filter is a native select (flow-all)
_fl_sub("flow-all", '<span class="fil">' + _fl_ic("down") + 'Engine: any</span>', _fl_select("Engine: any"))
_fl_desc("flow-all", "Engine is a native select, not a menu: “Engine: any”, then the engines on this crew’s tasks (Claude Code, Codex, OpenCode), so choosing one keeps the others on offer.")
_fl_desc("flow-all", "The Crew row of the left bar sits after Pull requests with its Preview label and is hidden while Preview is off; a list of crews under it is Planned and is not drawn.")

# ============================================================ 5. a review_waiting cell says Waiting; its tooltip and legend text is "Waiting for your review after the merge"
_fl_sub("flow-all", '<span class="fc rev"', '<span class="fc rev" title="' + _FL_WAIT + '"', count=3)
_fl_sub("flow-all", "skipped · waiting for your review after the merge</span>", "skipped · " + _FL_WAIT + "</span>")
_fl_desc("flow-all", "A cell for a change that merged and waits for your review is an eye; its tooltip is “" + _FL_WAIT + "”, and so is its legend.")
_FL_YOU = '<span class="st neutral"><i class="sd"></i>Your queue</span>'
_FL_YOU_NEW = '<span class="st neutral" title="' + _FL_WAIT + '"><i class="sd"></i>Waiting</span>'
for _id in ("flow-you-ready", "flow-you-rule", "risk-popover", "watch-flow"):
    _fl_sub(_id, _FL_YOU, _FL_YOU_NEW)
for _id in ("flow-you-ready", "flow-you-rule"):
    _fl_desc(_id, "The You node reads Waiting, and its tooltip reads “" + _FL_WAIT + "”.")
_fl_sub("flow-you-ready", "Nothing waits on you before the merge, so the You node is neutral, not amber, and says “In your queue”.", "No decision waits on you before the merge, so the You node is neutral, not amber, and says “Waiting”.", where="d")
# a High change that merged under Full waits for the same review: its You node reads Waiting too (the banner says it is at the top of the queue)
_fl_sub("risk-high-full", '<span class="st neutral"><i class="sd"></i>At the top</span>', _FL_YOU_NEW)
_fl_desc("risk-high-full", "The You node reads Waiting, and its tooltip reads “" + _FL_WAIT + "”; the banner above says where the change sits in the Review queue.")

# ============================================================ 6. the Review button is inert: "The Review queue is not in this app yet"
_FL_REVBTN = '<span class="btn dis" aria-disabled="true" title="' + _FL_NOQ + '">Review</span>'
for _id in ("flow-you-waiting-on", "flow-you-off"):
    _fl_sub(_id, '<span class="btn">Review</span>', _FL_REVBTN)
    _fl_desc(_id, "The Review button is drawn disabled: in the app it is inert, and its reason is “" + _FL_NOQ + "”.")
for _id in ("flow-you-ready", "flow-you-rule", "flow-you-blocked"):
    _fl_desc(_id, "The Review button, where the app draws it, is inert, and its reason is “" + _FL_NOQ + "”.")
_fl_sub("risk-high-on", '<span class="btn dis" aria-disabled="true">Review</span>', _FL_REVBTN)
_fl_sub("risk-high-on", "Review is drawn disabled because it does nothing in this preview; in the app it opens the item in the Review queue, and merging stays a person’s action there.",
        "Review is drawn disabled: in the app it is inert, and its reason is “" + _FL_NOQ + "”. Merging stays a person’s action.", where="d")

# ============================================================ 4. a task with no route says "Not routed yet."
for _id, _n in (("crew-board", 1), ("crew-board-expanded", 1), ("crew-card-reassign", 1), ("crew-card-cancel", 1), ("crew-card-addcheck", 1), ("crew-card-answer", 1), ("crew-board-many", 3),
                ("crew-board-drag", 1), ("crew-header-redaction-off-board", 1), ("capacity-paused-board", 3), ("capacity-paused-card", 3)):
    _fl_sub(_id, ">Not routed yet</b>", ">Not routed yet.</b>", count=_n)
_fl_sub("crew-card", "“Not routed yet” in Queued", "“Not routed yet.” in Queued")

# ============================================================ 3. the wide graph is Planned; the zoom at every width is the stage list
_FL_WIDE = ["flow-task", "flow-task-loop", "flow-check-failed", "flow-artifact-diff", "flow-replay", "flow-running", "flow-lanes-many", "flow-long-loop", "flow-skipped", "flow-offline",
            "flow-pr-review", "flow-you-ready", "flow-you-rule", "flow-you-blocked", "flow-you-waiting-on", "flow-you-off", "flow-artifact-pruned", "lane-add", "lane-after-pass",
            "lane-locked", "lane-same-engine", "lane-same-engine-full", "fork-menu", "fork-running", "fork-offline", "risk-popover", "risk-high-full", "watch-flow", "tag-flow",
            "tag-same-engine", "tag-same-engine-security", "guard-in-flow"]
assert len(_FL_WIDE) == 32 and set(_FL_WIDE) == {r[1] for r in SECTIONS if '<div class="fl" style=' in r[4] and r[1] not in _FL_NEW_IDS}, "the wide graph frames changed"
_FL_WIDE_PILL = '<span class="cwpv" style="position:absolute;left:0;top:0;margin:0;z-index:1" title="The wide graph is Planned; the app’s zoom is the stage list">Planned</span>'
for _id in _FL_WIDE:
    _s = _tb_get(_id, "s")
    _m = re.findall(r'<div class="fl" style="[^"]*">', _s)
    assert len(_m) == 1, (_id, len(_m))
    _tb_put(_id, "s", _s.replace(_m[0], _m[0] + _FL_WIDE_PILL, 1))
    _fl_desc(_id, "The wide graph is Planned: in the app the zoom of a task is the stage list at every width (flow-narrow-window).")

# the stage list, as the app draws it: a stage not reached says Waiting, a stage that is running says Reviewing (checks say N of M), the lanes of a stage open under it
_FL_ZOOM_LATER = "Cancel and Re-run checks: " + _FL_LATER


def _fl_crumb(pad):
    off = '<span class="ghost" aria-disabled="true" title="' + _FL_LATER + '" style="height:26px;padding:0 10px;color:var(--t3)">%s</span>'
    return ('<div style="padding:%s;display:flex;flex-wrap:wrap;gap:8px;align-items:center;flex:none"><span class="ghost" style="height:26px;padding:0 10px">All tasks</span>'
            '<b style="font-weight:500;color:var(--t1);font-size:15px">Use next in the auth redirect</b><span class="fbadge">Round 1</span><span class="fbadge">verifying</span>'
            '<span class="end" style="margin-left:auto;display:flex;gap:8px">%s%s</span></div>'
            '<div style="padding:6px 14px 0;color:var(--t3);font-size:11.5px;flex:none">%s</div>') % (pad, off % "Cancel", off % "Re-run checks", _FL_ZOOM_LATER)


def _fl_box(title, rows):
    dl = "".join('<span>%s</span><span style="color:var(--t1);overflow-wrap:anywhere">%s</span>' % (k, v) for k, v in rows)
    return ('<section style="border-radius:10px;background:var(--raise);padding:10px 12px;display:flex;flex-direction:column;gap:6px;min-width:0"><b style="font-weight:500;color:var(--t1);font-size:12px">%s</b>'
            '<div style="display:grid;grid-template-columns:96px minmax(0,1fr);gap:4px 10px;font-size:12px;color:var(--t3)">%s</div></section>') % (title, dl)


def _fl_note(title, text):
    return ('<section style="border-radius:10px;background:var(--raise);padding:10px 12px;display:flex;flex-direction:column;gap:6px;min-width:0"><b style="font-weight:500;color:var(--t1);font-size:12px">%s</b>'
            '<span style="color:var(--t3);font-size:12px">%s</span></section>') % (title, text)


def _fl_sections():
    two = 'style="display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:12px;min-width:0"'
    head = 'style="font-weight:500;color:var(--t1);font-size:12px"'
    find = ('<div style="border-radius:10px;box-shadow:inset 0 0 0 1px var(--line2);padding:9px 11px;display:flex;flex-direction:column;gap:4px;font-size:12px;color:var(--t2);min-width:0">'
            '<div style="display:flex;align-items:center;gap:7px;min-width:0"><span class="fbadge">low</span><b style="font-weight:500;color:var(--t1);flex:1;min-width:0;overflow-wrap:anywhere">The example uses //evil.com</b>'
            '<span class="fbadge">unconfirmed</span></div><code style="font-family:var(--mono);font-size:11px;color:var(--t3)">docs/login.md:12</code>'
            '<small style="color:var(--t3);font-size:11.5px">Docs · round 1 · open</small></div>')
    gate = ('<div style="display:flex;align-items:center;flex-wrap:wrap;gap:8px;font-size:12px;padding:6px 0;border-top:1px solid var(--line)"><b style="font-weight:500;color:var(--t1)">checks</b>'
            '<span class="fbadge">passed</span><span style="color:var(--t3)">Decided by Code</span><span style="color:var(--t3)">Sat 7 Nov, 14:10</span></div>')
    return ('<div style="padding:12px 14px 16px;display:flex;flex-direction:column;gap:12px;flex:none;min-width:0">'
            '<div %s>%s%s</div>' % (two, _fl_box("Brief", [("Purpose", "Use next when it points inside the app"), ("Files", "auth/redirect.ts, auth/redirect.test.ts"), ("Budget", "40 turns · 30 min")]),
                                    _fl_box("Route", [("Engine", "Claude Code"), ("Model", "Sonnet 5.5"), ("Tier", "builder")])) +
            '<section style="display:flex;flex-direction:column;gap:8px;min-width:0"><b %s>Findings</b>%s</section>' % (head, find) +
            '<section style="display:flex;flex-direction:column;gap:8px;min-width:0"><b %s>Gates</b>%s</section>' % (head, gate) +
            '<section style="display:flex;flex-direction:column;gap:8px;min-width:0"><b %s>Rounds</b><div style="display:flex;flex-wrap:wrap;gap:6px"><span class="fbadge">Round 1 · verifying</span></div></section>' % head +
            '<div %s>%s%s</div></div>' % (two, _fl_note("Merge and main", "Not merged yet."), _fl_note("You", "Nothing to review yet.")))


_FL_CODE_CHIP = '<span class="st info"><i class="spin" aria-label="Working"></i>2 of 3</span>'
_FL_HDR = ('<div style="padding:8px 14px;display:flex;gap:8px;align-items:center;flex:none"><b style="font-weight:500;color:var(--t1)">Use next in the auth redirect</b><span class="fbadge">Round 1</span>'
           '<span class="end" style="margin-left:auto"><span class="ghost" style="height:24px;padding:0 9px">Replay</span></span></div>')
for _id in ("flow-narrow-window", "flow-narrow-panel"):
    _fl_sub(_id, _FL_HDR, _fl_crumb("8px 14px 0"))
    _fl_sub(_id, _FL_CODE_CHIP, '<span class="st info"><i class="spin" aria-label="Working"></i>Reviewing</span>')
    _fl_sub(_id, '<span class="st neutral"><i class="sd"></i>Watched</span>', '<span class="st neutral"><i class="sd"></i>Waiting</span>')
    _fl_sub(_id, '<span class="st neutral"><i class="sd"></i>After the merge</span>', '<span class="st neutral"><i class="sd"></i>Waiting</span>')

# flow-narrow-window: the whole zoom, the stage list and the sections under it
_fl_sub("flow-narrow-window", '<div class="app uni has-side collapsed" style="width:640px">', '<div class="app uni has-side collapsed" style="width:640px;height:1200px">')
_fl_sub("flow-narrow-window", '<div class="fsm c">', '<div class="fsm c" style="flex:none">')
_fl_sub("flow-narrow-window", '</div></div></main></div></div></div>', '</div>' + _fl_sections() + '</div></main></div></div></div>')
_tb_put("flow-narrow-window", "d",
        "The zoom of a task is this stage list at every width; below 640 px the sidebar goes behind the toggle. The list runs Brief, Route, Build, Checks, Code review, Security review, Finding check, Merge queue, Main and You, and a stage with "
        "reviewer lanes opens to list them. A stage not reached says Waiting. Under the list come Brief, Route, Findings, Gates, Rounds, Merge and main, and You. The header has All tasks, the round and the state, and Cancel and Re-run checks, "
        "which are inert: they read “" + _FL_LATER + "”. A task with no route says “Not routed yet.” in its Route box; a task not merged says “Not merged yet.” under Merge and main. Where the store has no crew name or lead title, the crew row shows the short crew id. "
        "Replay and the wide graph are Planned. Sample: the task, its files and its findings are examples.")
_fl_desc("flow-narrow-panel", "This list is the zoom at every width: the header and the sections under it (Brief, Route, Findings, Gates, Rounds, Merge and main, You) are the ones of flow-narrow-window. "
         "A stage not reached says Waiting. Replay is Planned.")
_fl_sub("flow-narrow-panel", '<div class="app uni has-side" style="">', '<div class="app uni has-side" style="height:800px">')
