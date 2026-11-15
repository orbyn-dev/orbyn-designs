"""Crew v47: Engineering 1's answers on the built Map, Board and tabs (2026-11-15), app PRs orbyn-dev/orbyn-engineering#568 and #571.

Executed by crew.py (exec in its namespace, after fix_crew_map_lanes_list.py, before build()), so it reuses the helpers of fix_crew_taskboard.py (_tb_get, _tb_put, _tb_idx,
_tb_div_end), fix_crew_strings_resync.py (_cs_edit, _EDITS) and fix_crew_map_lanes_list.py (_ml_*, _ML_TREE_NOTE, _ML_TREE_DESC). Idempotent: crew.py rebuilds the page from its
sources and every edit asserts what it replaces. No CSS is added: only the existing classes and tokens. Wording is the code's (web/src/features/crew/map/MapView.tsx,
board/BoardView.tsx, map/model.ts, flow/live/CrewTabs.tsx, product/state/route.ts at app main a69873b5).

1. Open on Board is built (#571): a button in the selected node's details (after the member menu, before Close) that switches to the Board tab and focuses that task's card;
   NEW crew-map-open-board-missing draws the line the Board shows when the card is not on the current page of its column. Cancel and Re-run checks on a node stay inert with the
   code's words: "Use the Board card".
2. Engine names: the service serves engine ids (claude, codex, opencode), the code shows them in Map, Board and Flow; every Crew frame says the id.
3. The 27 other frames that embed the drawn tree carry the Planned pill and the sentence of #271.
4. crew-decisions: the grouped list past 8 workers with a Map/List toggle is Planned (the beta Map is one nested list at every size).
5. lane-finding-states: the statuses Open, Fixed, Regressed, Superseded, Not reported since and the check words Confirmed, Unconfirmed, Not checked yet, with their wire values.
6. The Crew page tabs are the app's: Approvals, Trust, Background, Inbox, Flow, Board, Map, Lanes, with the code's ⋯ rule (CrewTabs.tsx) at 320 px.
"""

_V_SNAP = {r[1]: r for r in SECTIONS}    # the sections as they are before this file: the byte-identity check at the end undoes this file's edits against it
_V_E0 = len(_EDITS)
_V = {}          # ledger: item -> ids changed
_V_NEW = []      # new ids


def _vl(item, *ids):
    lst = _V.setdefault(item, [])
    for i in ids:
        if i not in lst:
            lst.append(i)


def _v_rx(id_, where, pattern, fn, item=None):
    """every match of pattern in one field of one section is one recorded edit (applied from the last to the first, so the offsets stay valid)"""
    txt = _tb_get(id_, where)
    ms = list(re.finditer(pattern, txt))
    n = 0
    for m in reversed(ms):
        new = fn(m)
        if new != m.group(0):
            _ml_rep(id_, where, m.start(), m.end(), new)
            n += 1
    if n and item:
        _vl(item, id_)
    return n


def _v_add_after(after_id, id_, title, desc, body):
    assert id_ not in [r[1] for r in SECTIONS], ("already there", id_)
    i = _tb_idx(after_id)
    SECTIONS.insert(i + 1, (SECTIONS[i][0], id_, title, desc, body))
    _V_NEW.append(id_)


def _v_all(old, new, expect_ids, item):
    """old -> new in every field of every section that has it; the sections are asserted"""
    hit = []
    for _g, _i, _t, _d, _s in list(SECTIONS):
        for w, txt in (("t", _t), ("d", _d), ("s", _s)):
            if old in txt:
                for _ in range(txt.count(old)):
                    _cs_edit(_i, w, old, new)
                if _i not in hit:
                    hit.append(_i)
    assert sorted(hit) == sorted(expect_ids), (old, hit)
    _vl(item, *hit)


# ================================================================== 1. Open on Board is built (#571)
_V_OB_BTN = '<span class="ghost" role="button" style="height:26px;font-size:12px;padding:0 10px">Open on Board</span>'
_V_OB_TITLE = "Switches to the Board tab and focuses this task’s card"
# crew-map-list: the code's details header is the engine and the state, the member menu, Open on Board (when the node has a task), Close; there is no Task row
_ml_swap("crew-map-list", '<span style="color:var(--t3)">Task</span><span style="color:var(--t1);overflow-wrap:anywhere">%s</span>' % _ML_FACTS_TESTS[-1][1], "", item=None)
_vl("1", "crew-map-list")
_ml_swap("crew-map-list", '<span class="ghost" role="button" style="height:26px;font-size:12px;padding:0 10px">Close</span>',
         _V_OB_BTN.replace('role="button"', 'role="button" title="%s"' % _V_OB_TITLE) + '<span class="ghost" role="button" style="height:26px;font-size:12px;padding:0 10px">Close</span>')
_ml_swap("crew-map-list", "The task id links to its Board card; that link is Planned. The drawn tree (crew-map) is Planned.",
         "Open on Board (beside Close, for a node that has a task) switches to the Board tab and focuses that task’s card; when the card is not on the current page of its column the Board says so "
         "(crew-map-open-board-missing). The drawn tree (crew-map) is Planned.", "d")
# crew-map-selected: the details of the drawn tree carry the same button
_ml_swap("crew-map-selected", "<span>Task</span><b>task-tests · <u>Open on Board</u>" + _ml_pl("Planned: the Map has no link to the Board card yet") + "</b>", "")
_ml_swap("crew-map-selected", '<div class="da"><span class="ghost" role="button" aria-disabled="true" style="color:var(--t3)">Cancel</span>',
         '<div class="da"><span class="ghost" role="button" title="%s">Open on Board</span><span class="ghost" role="button" aria-disabled="true" style="color:var(--t3)">Cancel</span>' % _V_OB_TITLE)
_ml_swap("crew-map-selected", "The task id links to its Board card (Open on Board, Planned). Cancel and Re-run checks",
         "Open on Board switches to the Board tab and focuses the task’s card (crew-map-open-board-missing draws what the Board says when the card is not on its page). Cancel and Re-run checks", "d")
_vl("1", "crew-map-selected")
# the code's words for an inert Cancel and Re-run checks on a node (MapView.tsx NOT_HERE): "Use the Board card"
_v_all("Use the card on the Board", "Use the Board card", ["crew-map-list", "crew-node-states", "crew-map-selected", "crew-node-stuck"], "1")

# NEW crew-map-open-board-missing: the Board tab, with the line BoardView.tsx shows when the asked-for card is not on the current page of its column
_V_MISSING = "That task’s card isn’t on the current page of its column. Use “+N more” in its column to find it."
_s = _tb_get("crew-board-many", "s")
_a = _s.index('<div class="cwtool">')
_b = _tb_div_end(_s, _a)
assert _s.count('<div class="cwtool">') == 1
_v_body = _s[:_b] + '<div style="padding:8px 20px 0;flex:none">%s</div>' % _ml_banner(_V_MISSING) + _s[_b:]
_v_add_after("crew-map-selected", "crew-map-open-board-missing", "Open on Board: the card isn’t on the page",
             "Open on Board, in a Map node’s details, switches to the Board tab and focuses that task’s card. A column of the Board reads one page of its cards and ends with “+N more”, so the "
             "card may not be on the page. Then the Board says so in a line under the filters: “That task’s card isn’t on the current page of its column. Use “+N more” in its column to find "
             "it.” Nothing is scrolled to, no card takes focus, and the Map made no write: the only reads are the Board’s own. Here the task is in Running, which lists four of its eight cards.",
             _v_body)

# ================================================================== 3. the 27 other frames that embed the drawn tree
_V_TREE27 = ["crew-sidebar-row", "crew-budget-start", "crew-budget-none", "crew-header-redaction-off", "levels-map", "levels-l0-selfreported", "join-create", "join-command", "join-waiting",
             "join-joined", "join-revoke", "join-expired", "join-revoked", "lease-granted", "lease-expired", "lease-blocked", "join-remote", "join-used", "join-command-other",
             "contract-node-alert", "crew-start-prefilled", "crew-start-profile-invalid", "crew-budget-from-settings", "crew-budget-none-dialog", "crew-start-independent",
             "crew-start-redaction-off", "crew-budget-set-table"]
assert len(_V_TREE27) == 27 and len(set(_V_TREE27)) == 27
_V_EMBED = [r[1] for r in SECTIONS if 'class="cwmap"' in r[4] and r[1] not in _ML_TREE_IDS and r[1] not in ("crew-map-many", "crew-map-narrow-window", "crew-node-states")]
assert sorted(_V_EMBED) == sorted(_V_TREE27), sorted(set(_V_EMBED) ^ set(_V_TREE27))
_V_NOTE_LEFT = _ML_TREE_NOTE.replace("right:16px;bottom:10px", "left:16px;bottom:10px").replace("max-width:320px", "max-width:260px")   # where a node or a card sits at the right
_V_NOTE_STACK = _ML_TREE_NOTE.replace("right:16px;bottom:10px;z-index:5;display:flex;align-items:center;gap:6px;max-width:320px",
                                      "left:16px;bottom:10px;z-index:5;display:flex;flex-direction:column;align-items:flex-start;gap:4px;max-width:150px")   # left of a dialog
assert _V_NOTE_LEFT != _ML_TREE_NOTE and _V_NOTE_STACK != _ML_TREE_NOTE
for _id in _V_TREE27:
    _s = _tb_get(_id, "s")
    assert _s.count('<div class="cwmap"') == 1, _id
    _a = _s.index('<div class="cwmap"')
    _ml_ins(_id, "s", _tb_div_end(_s, _a) - len("</div>"), (_V_NOTE_LEFT if _id == "join-joined" else _V_NOTE_STACK if _id == "join-remote" else _ML_TREE_NOTE))
    _ml_desc(_id, _ML_TREE_DESC, "3")
    _vl("3", _id)

# ================================================================== 4. crew-decisions: the grouped list past 8 workers and the Map/List toggle
_V_MAPLIST = ("the map switches to the grouped list by itself past 8 workers. Each crew has a Map/List toggle that is remembered; below 8 the person can still choose List.")
_ml_swap("crew-decisions", "<li><b>Map or list:</b> " + _V_MAPLIST + "</li>",
         "<li><b>Map or list:</b> " + _ml_pl("Planned: the beta Map is one nested list at every size, with no toggle and no grouping", "height:16px;margin-left:0;margin-right:6px;vertical-align:middle")
         + _V_MAPLIST + " The beta Map is one nested list at every size, with no grouping and no Map/List toggle (crew-map-list).</li>")
_vl("4", "crew-decisions")
_ml_desc("crew-decisions", "The decision of record “Map or list” is Planned: the beta Map is one nested list at every size, with no grouping and no Map/List toggle.", "4")

# ================================================================== 5. lane-finding-states: the statuses and the check words of the code (model.ts findingStatusWord, checkWord)
_V_FS = "lane-finding-states"
_V_GRID = "170px minmax(0,1fr) 110px 84px 230px"


def _v_frow(cls, word, meaning, wire, blocks, how, head=False):
    if head:
        return ('<div class="r h" style="grid-template-columns:%s;min-height:24px"><span>%s</span><span>Meaning</span><span>Wire value</span><span>Blocks</span><span>How it gets there</span></div>'
                % (_V_GRID, word))
    return ('<div class="r" style="grid-template-columns:%s;min-height:40px"><span class="ffs %s">%s</span><span>%s</span><span class="num" style="color:var(--t3);font-size:11.5px">%s</span>'
            '<b>%s</b><span style="color:var(--t3)">%s</span></div>' % (_V_GRID, cls, word, meaning, wire, blocks, how))


_V_FTA = ('<div class="fta" style="padding:0 20px">'
          + _v_frow("", "The check", "", "", "", "", head=True)
          + _v_frow("u", "Not checked yet", "Reported by a lane; the Finding check has not run on it yet, or is still running. Shown, not counted.", "unchecked, pending", "No", "A reviewer reports it")
          + _v_frow("u", "Unconfirmed", "The Finding check ran and did not confirm it. Shown, not counted.", "unconfirmed", "No", "No repro and no independent second run")
          + _v_frow("c", "Confirmed", "A separate check reproduced it (a code repro, or an independent second run by another vendor).", "confirmed", "Yes", "The Finding check confirms it")
          + _v_frow("", "The status", "", "", "", "", head=True).replace("<span>Meaning</span><span>Wire value</span><span>Blocks</span><span>How it gets there</span>",
                                                                       "<span>Against the lane’s later rounds</span><span>Wire value</span><span>Blocks</span><span>How it gets there</span>")
          + _v_frow("o", "Open", "In the lane’s latest finished round, or filed in a round that has not finished.", "open", "If confirmed", "The lane still reports it")
          + _v_frow("f", "Fixed", "A fix that names it passed and a repro proved it.", "fixed", "No", "The fix and its proof")
          + _v_frow("rg", "Regressed", "In the latest finished round after an earlier round had shown it fixed.", "regressed", "If confirmed", "A later change broke the fix")
          + _v_frow("u", "Superseded", "Reported again in a later round; that later finding stands for it.", "superseded", "The later one", "The lane reports it again")
          + _v_frow("u", "Not reported since", "Absent from a later round with no fix that proves it. A lane that goes quiet or rewords its claim clears nothing.", "unreported", "As before", "The lane stops reporting it")
          + "</div>")
_V_FHIST = ('<div class="fhist" style="padding:6px 0 12px"><span class="ffs u">Not checked yet</span><span>→</span><span class="ffs u">Unconfirmed</span><span>or</span><span class="ffs c">Confirmed</span>'
            '<span>→ round by round →</span><span class="ffs o">Open</span><span>then</span><span class="ffs f">Fixed</span><span>or</span><span class="ffs rg">Regressed</span>'
            '<span>or</span><span class="ffs u">Superseded</span><span>or</span><span class="ffs u">Not reported since</span></div>')
_ml_block(_V_FS, '<div class="fhist" style="padding:6px 0 12px">', _V_FHIST, "5")
_ml_block(_V_FS, '<div class="fta" style="padding:0 20px">', _V_FTA, "5")
_vl("5", _V_FS)
_ml_swap(_V_FS, "A finding has one of six states. Only confirmed findings block, and so do the still-open and regressed ones, which were confirmed earlier. Findings that are not checked yet "
         "or unconfirmed are visible but do not count, so what a reviewer said stays in the list.",
         "A finding has a check and a status, each in the words of the app. The check is Not checked yet, Unconfirmed or Confirmed. The status, against the lane’s later rounds, is Open, Fixed, "
         "Regressed, Superseded or Not reported since (wire values open, fixed, regressed, superseded and unreported; the unchecked and pending checks both read Not checked yet). Only a "
         "finding that is Confirmed and still stands blocks; a finding that is not checked yet or unconfirmed is visible but does not count, so what a reviewer said stays in the list.", "d", "5")

# ================================================================== 6. the Crew page tabs of the app (route.ts CREW_TABS, CrewTabs.tsx)
_V_TABS = ["Approvals", "Trust", "Background", "Inbox", "Flow", "Board", "Map", "Lanes"]
# the width of each tab in the panel's strip, measured in headless Chrome (CrewTabs.tsx measures the real ones): the code's rule is MORE 34, PAD 40, GAP 2
_V_W = {"Approvals": 62.2, "Trust": 36.5, "Background": 73.6, "Inbox": 39.3, "Flow": 35.3, "Board": 41.5, "Map": 33.1, "Lanes": 41.8}


_V_FORCE = {"crew-panel-tabs-overflow": "Lanes"}    # the frame that shows the ⋯ rule with a hidden tab chosen: it draws the Lanes view (its body is replaced below)


def _v_view(id_, old):
    """the app tab a frame belongs to, or (None, name) when the frame is a view the app has no tab for (Review, Report): it stays a design and carries Planned on the tab"""
    if id_ in _V_FORCE:
        return _V_FORCE[id_], None
    base = (old or "").split(" · ")[0].split(" ")[0]
    if base in ("Flow", "Map", "Board", "Lanes"):
        return base, None
    if base == "Inbox":
        return ("Inbox" if (id_.startswith("needsyou") or id_ == "guard-needsyou") else "Approvals"), None
    if base == "Review":
        if id_.startswith("trust-"):
            return "Trust", None
        if id_.startswith("background-"):
            return "Background", None
        return None, "Review"
    if base == "Report":
        return None, "Report"
    return None, None


def _v_shown(active, room):
    """CrewTabs.tsx: all of them when they fit, else the active tab first, then the others in order while they fit beside the ⋯"""
    if sum(_V_W[n] + 2 for n in _V_TABS) <= room - 40:
        return list(_V_TABS), []
    shown = set()
    used = 34.0
    if active:
        shown.add(active)
        used += _V_W[active] + 2
    for n in _V_TABS:
        if n in shown or used + _V_W[n] + 2 > room - 40:
            continue
        shown.add(n)
        used += _V_W[n] + 2
    return [n for n in _V_TABS if n in shown], [n for n in _V_TABS if n not in shown]


_V_PILL = '<span class="cwpv" style="height:16px;margin-left:6px;vertical-align:middle" title="Planned: the beta has no %s tab; this view is drawn here and is reached another way">Planned</span>'
_V_STRIP = re.compile(r'<div class="cwtabs"((?: style="[^"]*")?)><span class="segx">((?:<span(?: class="[^"]*")?>[^<]*</span>)+)</span>')
_V_SPAN = re.compile(r'<span(?: class="([^"]*)")?>([^<]*)</span>')
_V_LEFT = {"wide": [], "panel": []}


def _v_wide(id_):
    def fn(m):
        spans = _V_SPAN.findall(m.group(2))
        on = [t for c, t in spans if "on" in c.split()]
        active, extra = _v_view(id_, on[0] if on else None)
        assert on or True
        inner = "".join('<span class="%s">%s</span>' % ("on" if n == active else "", n) for n in _V_TABS)
        if extra:
            inner += '<span class="on">%s%s</span>' % (extra, _V_PILL % extra)
        _V_LEFT["wide"].append((id_, on[0] if on else None, active or extra))
        return '<div class="cwtabs"%s><span class="segx">%s</span>' % (m.group(1), inner)
    return _v_rx(id_, "s", _V_STRIP.pattern, fn, "6")


_V_PANEL = re.compile(r'<div class="cwpseg"([^>]*)><span class="segx" role="tablist" aria-label="Crew views">(.*?)</span></div>', re.S)
_V_OVF = ('<span class="ovf" role="button" aria-haspopup="menu" aria-label="More Crew views" title="More Crew views"><svg class="ic sm" aria-hidden="true"><use href="#i-more"/></svg></span>')


def _v_panel(id_):
    s = _tb_get(id_, "s")
    ws = re.findall(r'<aside class="panel" style="width:(\d+)px', s)
    assert len(ws) == 1, (id_, ws)
    room = int(ws[0]) - 1

    def fn(m):
        inner = m.group(2)
        on = re.findall(r'<span role="tab" aria-selected="true" class="on">([^<]*)</span>', inner)
        old = on[0].split(" ")[0] if on else None
        active, extra = _v_view(id_, old)
        shown, hidden = _v_shown(active, room)
        tabs = "".join('<span role="tab" aria-selected="%s" class="%s">%s</span>' % ("true" if n == active else "false", "on" if n == active else "", n) for n in shown)
        _V_LEFT["panel"].append((id_, old, active or extra, tuple(hidden)))
        note = ""
        if extra:
            note = ('<div style="padding:0 10px 6px;display:flex;align-items:center;gap:6px;flex:none;font-size:11.5px;line-height:1.35;color:var(--t2)"><span class="cwpv" '
                    'style="height:16px;margin-left:0;flex:none" title="Planned: the beta has no %s tab; this view is drawn here and is reached another way">Planned</span>'
                    '<span>%s is not a tab in the beta.</span></div>' % (extra, extra))
        return '<div class="cwpseg"%s><span class="segx" role="tablist" aria-label="Crew views">%s%s</span></div>%s' % (m.group(1), tabs, _V_OVF if hidden else "", note)
    return _v_rx(id_, "s", _V_PANEL.pattern, fn, "6")


for _g, _id, _t, _d, _s in list(SECTIONS):
    if _id in _V_NEW:
        continue
    if '<div class="cwtabs"' in _s:
        assert len(_V_STRIP.findall(_s)) == _s.count('<div class="cwtabs"'), ("a tab strip this file does not read", _id)
        _v_wide(_id)
    if 'class="cwpseg"' in _s:
        assert len(_V_PANEL.findall(_s)) == _s.count('class="cwpseg"'), ("a panel strip this file does not read", _id)
        _v_panel(_id)
# crew-header-redaction-off-tabs draws one header for each Crew view: the eight views of the app, one row each (the Review and Report rows of the old set are gone)
_V_RH = "crew-header-redaction-off-tabs"
_s = _tb_get(_V_RH, "s")
_a = _s.index('<div><div class="t9cl">Flow</div>')
_flow = _s[_a:_tb_div_end(_s, _a)]
_b = _tb_div_end(_s, _s.index('<div><div class="t9cl">Report</div>'))
assert _flow.count('<span class="on">Flow</span>') == 1 and _flow.count('>Flow</div>') == 1
_rows = ""
for _n in _V_TABS:
    _r = _flow.replace('>Flow</div>', '>%s</div>' % _n, 1).replace('<span class="on">Flow</span>', '<span class="">Flow</span>', 1).replace('<span class="">%s</span>' % _n, '<span class="on">%s</span>' % _n, 1)
    assert _r.count('<span class="on">') == 1, _n
    _rows += _r
_ml_rep(_V_RH, "s", _a, _b, _rows)
# two frames have a usage line that the eighth tab leaves no room for: it goes on its own row under the tabs, so its text and its Planned pill are whole
for _id, _end in (("flow-all", '<span class="end">Claude Code 412k of 1M tokens'), ("crew-budget-none", '<span class="end">No budget set')):
    _ml_swap(_id, '<div class="cwtabs">', '<div class="cwtabs" style="flex-wrap:wrap;row-gap:4px">', item="6")
    _ml_swap(_id, _end, _end.replace('<span class="end">', '<span class="end" style="flex-basis:100%;text-align:left">'), item="6")
# the new frame is a Board frame like the one it was drawn from
for _id in _V_NEW:
    _v_wide(_id)
_vl("6", *_V_NEW)
_V_TABS_ONLY = {k: len(v) for k, v in _V_LEFT.items()}

# the two overflow frames explain the rule with the app's tabs
_V_OVF_DESC1 = ("At the panel’s minimum width of 320 px the eight Crew views (Approvals, Trust, Background, Inbox, Flow, Board, Map and Lanes) don’t all fit. The app measures each tab: when they "
                "don’t all fit, the active tab is shown first, then the others in their order while they fit beside the ⋯, and the rest go into a ⋯ menu at the end. Here Lanes is active, so "
                "Approvals, Trust, Background and Lanes show, and Inbox, Flow, Board and Map are in the menu. The ⋯ has no count: a tab has none. The app measures real widths and does not "
                "hard-code which tabs show; the eight need about 420 px, so at 380 px two are still in the menu.")
_V_OVF_DESC2 = ("The Board is the active tab and stays visible, so Approvals, Trust, Background and Board show. The ⋯ at the end holds the views that don’t fit: Inbox, Flow, Map and Lanes, in the order of "
                "the strip. Choosing Inbox from the menu selects it and it takes a visible slot (here it replaces Board in the strip), and the menu closes; focus goes to the tab that was chosen. "
                "The ⋯ menu belongs to the Crew view tabs; the ⋯ on the title line belongs to the panel tab. The app measures real widths: the tabs that show depend on the font and the width, "
                "and the active tab is always one of them.")
_ml_rep("crew-panel-tabs-overflow", "d", 0, len(_tb_get("crew-panel-tabs-overflow", "d")), _V_OVF_DESC1)
_ml_rep("crew-tabs-overflow-menu", "d", 0, len(_tb_get("crew-tabs-overflow-menu", "d")), _V_OVF_DESC2)
_V_MENU_NEW = {
    "crew-panel-tabs-overflow": ["Inbox", "Flow", "Board", "Map"],
    "crew-tabs-overflow-menu": ["Inbox", "Flow", "Map", "Lanes"],
}
for _id, _items in _V_MENU_NEW.items():
    _s = _tb_get(_id, "s")
    _a = _s.index('<div class="menu cwpmenu" role="menu">')
    _b = _tb_div_end(_s, _a)
    _ml_rep(_id, "s", _a, _b, '<div class="menu cwpmenu" role="menu"><div class="mh2">More Crew views</div>' + "".join('<div class="mi" role="menuitem">%s</div>' % n for n in _items) + "</div>")
_vl("6", "crew-panel-tabs-overflow", "crew-tabs-overflow-menu")
_ml_block("crew-panel-tabs-overflow", '<div style="padding:6px 10px;display:flex;flex-direction:column;gap:8px;overflow:hidden;min-height:0;flex:1">', _ML_NP_BODY)
_ml_swap("crew-header-redaction-off-tabs", "Flow, Review, Map, Board, Lanes, Inbox and Report, with no per-view variants", "Approvals, Trust, Background, Inbox, Flow, Board, Map and Lanes, with no per-view variants", "d", "6")
_ml_swap("flow-narrow-panel", "The panel keeps the Flow tab beside Map, Board, Lanes, Inbox and Report.", "The panel keeps the Flow tab beside the other Crew views (Approvals, Trust, Background, Inbox, Board, Map and Lanes), with the rest behind the ⋯ at 320 px.", "d", "6")
_ml_swap("crew-panel-map", "with Map, Board, Lanes, Inbox and Report as a segmented control.", "with the eight Crew views (Approvals, Trust, Background, Inbox, Flow, Board, Map and Lanes) as a segmented control; at 380 px the ones that don’t fit are behind a ⋯ (here Board and Lanes).", "d", "6")
_ml_swap("crew-panel-narrow", "and the segmented control scrolls sideways.", "and the views that don’t fit go behind the ⋯ (here Inbox, Flow, Board and Lanes).", "d", "6")
_ml_swap("needsyou-inbox", "Reviews of what merged are in the Review tab, not here.", "Reviews of what merged are in the Review view, not here (the beta has no Review tab: that view is Planned).", "d", "6")

# ================================================================== 2. engine names: the service gives ids (claude, codex, opencode); the code shows them in Map, Board and Flow
_V_ENGINE = {"Claude Code": "claude", "Codex": "codex", "OpenCode": "opencode", "Cursor": "cursor", "Kimi CLI": "kimi", "Claude": "claude"}
_V_ENGINE_RX = r"Claude Code|Codex|OpenCode|Cursor|Kimi CLI|Claude(?![A-Za-z])"
for _g, _id, _t, _d, _s in list(SECTIONS):
    _n = 0
    for _w in "tds":
        _n += _v_rx(_id, _w, _V_ENGINE_RX, lambda m: _V_ENGINE[m.group(0)])
    if _n:
        _vl("2", _id)
for _id in ("crew-board", "flow-task", "lanes-messages", "needsyou-inbox", "approval-log"):
    _ml_desc(_id, "Engines are named by their id (claude, codex, opencode), as the service gives them: it serves no display name.", "2")


# ================================================================== proof inside the build: undoing this file's recorded edits, in reverse, gives every earlier section byte for byte
_V_TOUCHED = sorted({e[0] for e in _EDITS[_V_E0:] if e[0] in _V_SNAP})
for _id in _V_TOUCHED:
    _cur = {w: _tb_get(_id, w) for w in "tds"}
    for _e in reversed([e for e in _EDITS[_V_E0:] if e[0] == _id]):
        _, _w, _old, _new, _at = _e
        assert _cur[_w][_at:_at + len(_new)] == _new, ("undo", _id, _w, _at)
        _cur[_w] = _cur[_w][:_at] + _old + _cur[_w][_at + len(_new):]
    _g, _i, _t, _d, _s = _V_SNAP[_id]
    assert (_cur["t"], _cur["d"], _cur["s"]) == (_t, _d, _s), ("not byte-identical after undo", _id)
assert [r[1] for r in SECTIONS if r[1] not in _V_NEW] == [r[1] for r in _V_SNAP.values()], "order of the earlier sections changed"
for _id, _r in _V_SNAP.items():
    if _id not in _V_TOUCHED:
        assert _tb_get(_id, "s") == _r[4] and _tb_get(_id, "d") == _r[3] and _tb_get(_id, "t") == _r[2], ("untouched section changed", _id)
for _r in SECTIONS:    # no display name of an engine is left in a Crew frame
    for _x in (_r[2], _r[3], _r[4]):
        assert not re.search(_V_ENGINE_RX, _x), (_r[1], re.search(r".{30}(?:%s).{30}" % _V_ENGINE_RX, _x))
print("crew v47 answers:", len(_V_TOUCHED), "changed,", len(_V_NEW), "new:", ", ".join(_V_NEW), "; edits:", len(_EDITS) - _V_E0, "; ledger:", {k: len(v) for k, v in sorted(_V.items())},
      "; strips:", _V_TABS_ONLY)
