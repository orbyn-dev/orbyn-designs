"""Crew Map and Lanes follow the built routes (2026-11-15): Engineering 1's rulings on app PR orbyn-dev/orbyn-engineering#568.

Executed by crew.py (exec in its namespace, after fix_crew_strings_resync.py, before build()), so it reuses the helpers of fix_crew_taskboard.py (_tb_get, _tb_put, _tb_idx,
_tb_div_end) and fix_crew_strings_resync.py (_cs_sub, _cs_edit, _EDITS). Idempotent: crew.py rebuilds the page from its sources and every edit asserts the text it
replaces and its count. No CSS is added: every piece uses the existing classes (cwpg, cwtabs, cwmenu, cwpv, cwlegend, st, fbadge, ghost, btn) and the tokens.
Wording is the code's (web/src/features/crew/map/model.ts, MapView.tsx, LanesView.tsx and flow/live/FlowZoom.tsx of #568), nothing else.

1. The Map is a nested list at every width (MapView.tsx): the lead, then each worker under it, one level.
   1a NEW crew-map-list: the wide window, the code's rows, the engines line, a selected worker's details and its member menu.
   1b The drawn tree is Planned: a small Planned pill with a one-sentence note on the tree of crew-map, crew-map-one, crew-map-many, crew-map-deep, crew-map-problems,
      crew-map-offline, crew-map-signedout, crew-map-acp, crew-map-selected and crew-node-states. The Map/List toggle, grouping, search and filters of crew-map-many and
      crew-map-narrow-window carry Planned pills.
   1c crew-panel-map, crew-panel-narrow, crew-map-narrow-panel, crew-map-narrow-window: the rows are the code's rows (engine id, model and effort, state, quiet, engine status,
      the brief's outcome, unread, "Subagents not reported", updated).
2. Lanes (LanesView.tsx): NEW lanes-messages and lanes-board-facts. The swim lanes (lanes-main, lanes-message, lanes-acp, lanes-many), the reviewer lane page (lane-anatomy,
   lane-security, lane-finding) and "Re-run this lane" are Planned. lanes-narrow-panel draws the code's message line. The Flow zoom lane rows say tier, read {commit} and the
   engine flag as laneFacts() does.
3. Subagents: Claude and Codex report them (no row on the list; the details say "Reported by the engine"); the others say "Subagents not reported".
4. Branch, Why this engine, the checks count and tokens in crew-map-selected and crew-map-problems: kept, each with a small Planned pill.
5. A node's task id links to its Board card (Open on Board, Planned: the code has no link); Cancel and Re-run on a node are inert, "Use the card on the Board".
6. NEW crew-map-engine-states: the registry's five engine states in the code's words.
7. The open items of #268: engines drawn as offline (flow-offline, fork-offline, route-change, tag-failed-offline, tag-failed-reasons, tag-route) use the engine status words
   (Broken, Signed out, Not installed); Revoked (join-revoked, join-tokens) is Planned; lanes-acp and lanes-many lose their step-like bars.
"""

_ML_SNAP = {r[1]: r for r in SECTIONS}   # the sections as they are before this file (the build of main): the byte-identity check at the end undoes this file's edits against it
_ML_E0 = len(_EDITS)
_ML = {}        # ledger: item -> ids changed
_ML_NEW = []    # new ids


def _mll(item, *ids):
    lst = _ML.setdefault(item, [])
    for i in ids:
        if i not in lst:
            lst.append(i)


def _ml_sub(id_, old, new, count=1, where="s", item=None):
    _cs_sub(id_, old, new, count=count, where=where, item=None)
    if item:
        _mll(item, id_)


def _ml_pl(why, style="height:16px;margin-left:6px;vertical-align:middle"):
    return '<span class="cwpv" style="%s" title="%s">Planned</span>' % (style, why)


def _ml_add_after(after_id, id_, title, desc, body):
    assert id_ not in [r[1] for r in SECTIONS], ("already there", id_)
    i = _tb_idx(after_id)
    SECTIONS.insert(i + 1, (SECTIONS[i][0], id_, title, desc, body))
    _ML_NEW.append(id_)


def _ml_replace_block(id_, start_marker, new_html, item=None):
    """replace the whole <div ...> block that begins with start_marker (the first copy) by new_html, as one recorded edit"""
    s = _tb_get(id_, "s")
    a = s.find(start_marker)
    assert a >= 0 and s.count(start_marker) == 1, ("fix_crew_map_lanes_list", id_, start_marker[:80], s.count(start_marker))
    b = _tb_div_end(s, a)
    _cs_edit(id_, "s", s[a:b], new_html)
    if item:
        _mll(item, id_)


# ================================================================== the code's pieces (MapView.tsx, LanesView.tsx, model.ts)
_MLT = {"neutral": "", "info": " info", "ok": " ok", "warn": " warn", "err": " err"}


def _ml_st(tone, text):
    """.mp-st: a text pill, no dot and no spinner (the code draws none)"""
    return '<span class="st%s">%s</span>' % (_MLT[tone], text)


def _ml_row(engine, model, state, outcome=None, unread=0, subs=False, updated="2m ago", worker=True, quiet=None, status=None, sel=False):
    """one row of the map's nested list (Row in MapView.tsx): engine id and model, the state, quiet, the engine status when it is not Ready, the outcome, then unread,
    'Subagents not reported' (only an engine that does not report them) and 'updated'; a worker sits 18 px under the lead"""
    pills = _ml_st(*state)
    if quiet:
        pills += _ml_st(*quiet)
    if status:
        pills += _ml_st("neutral", status)
    meta = "".join("<span>%s</span>" % m for m in ([("%d unread" % unread)] if unread else []) + (["Subagents not reported"] if subs else []) + (["updated " + updated] if updated else []))
    ring = "0 0 0 2px var(--t1)" if sel else "0 0 0 1px var(--line2)"
    return ('<div style="margin-left:%dpx"><div role="button" aria-pressed="%s" style="display:flex;flex-wrap:wrap;align-items:center;gap:4px 8px;box-sizing:border-box;width:100%%;padding:9px 10px;'
            'border-radius:11px;background:var(--main);box-shadow:%s;color:var(--t2);font-size:12.5px;text-align:left">'
            '<span style="display:flex;flex-direction:column;min-width:0;flex:1 1 140px"><b style="font-weight:500;color:var(--t1)">%s</b>%s</span>%s%s%s</div></div>'
            % (18 if worker else 0, "true" if sel else "false", ring, engine,
               ('<span style="color:var(--t3);font-size:12px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">%s</span>' % model) if model else "",
               pills,
               ('<span style="flex-basis:100%%;color:var(--t1);font-size:12.5px;line-height:1.35;overflow-wrap:anywhere">%s</span>' % outcome) if outcome else "",
               ('<span style="flex-basis:100%%;display:flex;flex-wrap:wrap;gap:2px 12px;color:var(--t3);font-size:11.5px">%s</span>' % meta) if meta else ""))


_MLS_LEAD = ("neutral", "Lead")
_MLS_RUN = ("info", "Running")
_MLS_VER = ("info", "Verifying")
_MLS_PASS = ("ok", "Passed")
_MLS_FAIL = ("err", "Failed")
_MLS_NEEDS = ("warn", "Needs you")
_MLS_QUIET = ("neutral", "Quiet · 5 min")
_MLS_STUCK = ("warn", "May be stuck")

_ML_O_LEAD = "Fix login redirect"
_ML_O_IMPL = "Use next in the auth redirect when it points inside the app"
_ML_O_TESTS = "Add tests for the redirect, including //evil.com"
_ML_O_REVIEW = "Which target wins when both next and returnTo are set?"


def _ml_list(sel=None, rows=None):
    """the crew of the standard scenario (the code's mock `crew`): the lead, then claude, codex and opencode workers"""
    rows = rows or (_ml_row("claude", "Opus 5.5 · Medium", _MLS_LEAD, _ML_O_LEAD, updated="1m ago", worker=False)
                    + _ml_row("claude", "Sonnet 5.5 · Medium", _MLS_RUN, _ML_O_IMPL, unread=1, sel=sel == "implement")
                    + _ml_row("codex", "GPT-5.5 · Medium", _MLS_VER, _ML_O_TESTS, sel=sel == "tests")
                    + _ml_row("opencode", "DeepSeek V4 · Medium", _MLS_RUN, _ML_O_REVIEW, subs=True, sel=sel == "review"))
    return '<div role="list" aria-label="Crew" style="display:flex;flex-direction:column;gap:8px;min-width:0;flex:1 1 0">%s</div>' % rows


def _ml_engines(rows):
    """the Engines line of the map: '{engine} · {status}'"""
    return '<div style="display:flex;flex-wrap:wrap;gap:6px 14px;color:var(--t3);font-size:12px">%s</div>' % "".join("<span>%s · %s</span>" % r for r in rows)


def _ml_banner(text):
    return ('<div role="status" style="padding:8px 12px;border-radius:10px;background:var(--raise);box-shadow:inset 0 0 0 1px var(--line2);color:var(--t1);font-size:12.5px">%s</div>' % text)


def _ml_crew_pick(tasks="3 tasks, 0 finished"):
    """the crew select above the Map and the Lanes (CrewPick.tsx): the label, then one select of the crews that have work"""
    return ('<div style="display:flex;align-items:center;gap:8px;color:var(--t3);font-size:12px"><span>Crew</span><span style="display:inline-flex;align-items:center;height:26px;padding:0 10px;'
            'min-width:0;border-radius:8px;background:var(--raise);color:var(--t1);font-size:12px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">Login redirect crew · %s</span></div>' % tasks)


def _ml_lines(rows):
    """MessageLines: '{time} · {from} → {to} · {kind label} · {delivery}', one line a message, never its text; no delivery word when there is none"""
    return ('<div role="list" aria-label="Messages" style="display:flex;flex-direction:column;gap:6px;font-size:12px;color:var(--t2)">%s</div>'
            % "".join("<div>%s</div>" % " · ".join(p for p in (t, "%s → %s" % (a, b), kind, dl) if p) for t, a, b, kind, dl in rows))


_ML_MSGS_TESTS = [("14:04", "implement", "tests", "a fact", "live"), ("14:18", "tests", "implement", "a blocker", "live"), ("14:26", "lead", "all", "an answer", ""),
                  ("14:36", "tests", "lead", "a handoff", "tool result"), ("14:38", "lead", "tests", "a fact", "failed")]
_ML_MORE = '<span class="ghost" role="button" style="height:26px;font-size:12px;width:max-content;padding:0 10px">+%s more</span>'

_ML_AFTER = "After the beta"
_ML_BOARD = "Use the card on the Board"


def _ml_menu(items):
    """the member menu (Menu in MapView.tsx): every item is inert; a note follows the label. Drawn open, under the details it belongs to"""
    rows = "".join('<div class="it off"><div style="min-width:0">%s <span style="margin-left:6px;color:var(--t3);font-size:11px">%s</span></div></div>' % (l, n) for l, n in items)
    return '<div class="cwmenu" role="menu" aria-label="Member actions" style="align-self:flex-end;width:312px;max-width:100%%">%s</div>' % rows


_ML_ITEMS_ALL = [("Open thread", _ML_AFTER), ("Cancel", _ML_BOARD), ("Re-run checks", _ML_BOARD), ("Reassign engine", _ML_AFTER), ("Message into a lane", _ML_AFTER),
                 ("Add reviewer lane", _ML_AFTER), ("Propose a check", _ML_AFTER)]


def _ml_detail(engine, state, facts, msgs, more=None, menu=False):
    """the details of a selected row (Detail in MapView.tsx): the engine and the state, the member menu and Close, the facts, the messages"""
    dl = "".join('<span style="color:var(--t3)">%s</span><span style="color:var(--t1);overflow-wrap:anywhere">%s</span>' % (k, v) for k, v in facts)
    mn = _ml_menu(_ML_ITEMS_ALL) if menu else ""
    return ('<div style="flex:1 1 0;min-width:0;display:flex;flex-direction:column;gap:8px"><aside aria-label="%s, details" style="display:flex;flex-direction:column;gap:8px;padding:12px 14px;border-radius:12px;background:var(--raise);'
            'font-size:12px;color:var(--t2)"><div style="display:flex;align-items:center;flex-wrap:wrap;gap:8px"><b style="flex:1;min-width:0;font-weight:500;font-size:13px;color:var(--t1)">%s</b>%s'
            '<span class="icb" role="button" aria-label="Actions for this member" aria-haspopup="menu" aria-expanded="%s">%s</span>'
            '<span class="ghost" role="button" style="height:26px;font-size:12px;padding:0 10px">Close</span></div>'
            '<div style="display:grid;grid-template-columns:96px minmax(0,1fr);gap:4px 10px">%s</div>'
            '<b style="font-weight:500;font-size:13px;color:var(--t1)">Messages</b>%s%s</aside>%s</div>'
            % (engine, engine, state, "true" if menu else "false", ic("more"), dl, msgs, ("<div>%s</div>" % more) if more else "", mn))


_ML_FACTS_TESTS = [("Outcome", _ML_O_TESTS), ("Model", "GPT-5.5 · Medium"), ("Lease", "auth/*.test.ts"), ("Started by", "lead"), ("Unread", "0"),
                   ("Subagents", "Reported by the engine"),
                   ("Task", "task-tests · <u>Open on Board</u>" + _ml_pl("Planned: the Map has no link to the Board card yet"))]


def _ml_page(body, tab="Map", n_workers="3 workers"):
    return '<div class="cwpg">%s%s<div style="padding:12px 20px 20px;display:flex;flex-direction:column;gap:12px;min-width:0;overflow:hidden">%s</div></div>' % (
        page_head(n_workers=n_workers), tabs(tab, usage=""), body)


# ================================================================== 1a. crew-map-list
_ML_LIST_BODY = (_ml_crew_pick() + _ml_engines([("claude", "Ready"), ("codex", "Ready"), ("opencode", "Ready")])
                 + '<div style="display:flex;gap:16px;align-items:flex-start;min-width:0">'
                 + _ml_list(sel="tests")
                 + _ml_detail("codex", _ml_st(*_MLS_VER), _ML_FACTS_TESTS, _ml_lines(_ML_MSGS_TESTS), more=_ML_MORE % "3", menu=True)
                 + "</div>")
_ml_add_after("crew-map", "crew-map-list", "Crew map, the nested list",
              "The Map of the beta is a nested list, at every width: the lead, then each worker under it, one level. A row is the engine, its model and effort, the task’s state (the lead says Lead), "
              "Quiet or May be stuck for a running task, the engine’s status when it is not Ready, the brief’s outcome, then the unread count, “Subagents not reported” for an engine that does not "
              "report them (Claude and Codex show nothing: the details say “Reported by the engine”) and when it was updated. Engines are drawn as the service names them (claude, codex, "
              "opencode). Above the list: the crew, then each engine with its registry status, and a line when an engine cannot take work. Selecting a row opens its details beside it (under it "
              "below 640 px): outcome, model, lease, who started it, unread, subagents, and its messages, one line each (the time, who sent it, who it went to, its kind and how it was delivered; "
              "never the text); +N more reads the next page. The ⋯ menu is inert: Cancel and Re-run checks say “Use the card on the Board”, the rest say “After the beta”. The task id links to its "
              "Board card; that link is Planned. The drawn tree (crew-map) is Planned.",
              stage(window(_ml_page(_ML_LIST_BODY), crew_n="4", style="height:830px")))


# ================================================================== position helpers (every edit is recorded in _EDITS like the ones of fix_crew_strings_resync.py)
def _ml_rep(id_, where, a, b, new):
    txt = _tb_get(id_, where)
    old = txt[a:b]
    _tb_put(id_, where, txt[:a] + new + txt[b:])
    _EDITS.append((id_, where, old, new, a))


def _ml_ins(id_, where, pos, text):
    _ml_rep(id_, where, pos, pos, text)


def _ml_after(id_, where, marker, text, item=None):
    """insert text right after the one copy of marker"""
    txt = _tb_get(id_, where)
    assert txt.count(marker) == 1, ("fix_crew_map_lanes_list", id_, where, marker[:90], txt.count(marker))
    _ml_ins(id_, where, txt.index(marker) + len(marker), text)
    if item:
        _mll(item, id_)


def _ml_before(id_, where, marker, text, item=None):
    txt = _tb_get(id_, where)
    assert txt.count(marker) == 1, ("fix_crew_map_lanes_list", id_, where, marker[:90], txt.count(marker))
    _ml_ins(id_, where, txt.index(marker), text)
    if item:
        _mll(item, id_)


def _ml_swap(id_, old, new, where="s", item=None):
    """replace the one copy of old"""
    txt = _tb_get(id_, where)
    assert txt.count(old) == 1, ("fix_crew_map_lanes_list", id_, where, old[:90], txt.count(old))
    a = txt.index(old)
    _ml_rep(id_, where, a, a + len(old), new)
    if item:
        _mll(item, id_)


def _ml_desc(id_, sentence, item=None):
    """one sentence added at the end of the description"""
    d = _tb_get(id_, "d")
    assert sentence not in d, (id_, sentence)
    _ml_ins(id_, "d", len(d), " " + sentence)
    if item:
        _mll(item, id_)


def _ml_block(id_, marker, new_html, item=None):
    """replace the whole <div> that starts at the one copy of marker"""
    s = _tb_get(id_, "s")
    assert s.count(marker) == 1, ("fix_crew_map_lanes_list", id_, marker[:90], s.count(marker))
    a = s.index(marker)
    _ml_rep(id_, "s", a, _tb_div_end(s, a), new_html)
    if item:
        _mll(item, id_)


# ================================================================== 1b. the drawn tree is Planned
_ML_TREE_NOTE = ('<div style="position:absolute;right:16px;bottom:10px;z-index:5;display:flex;align-items:center;gap:6px;max-width:320px;font-size:11.5px;line-height:1.35;color:var(--t2)">'
                 '<span class="cwpv" style="height:16px;margin-left:0;flex:none" title="Planned: the drawn tree is not built; the beta Map is the nested list">Planned</span>'
                 '<span>The beta Map is the nested list, at every width.</span></div>')
_ML_TREE_DESC = ("The drawn tree is Planned: the beta Map is the nested list of crew-map-list, at every width, so the tree carries a Planned pill.")
_ML_TREE_IDS = ["crew-map", "crew-map-one", "crew-map-deep", "crew-map-problems", "crew-map-offline", "crew-map-signedout", "crew-map-acp", "crew-map-selected"]
for _id in _ML_TREE_IDS:
    _s = _tb_get(_id, "s")
    assert _s.count('<div class="cwmap"') == 1, _id
    _a = _s.index('<div class="cwmap"')
    _ml_ins(_id, "s", _tb_div_end(_s, _a) - len("</div>"), _ML_TREE_NOTE)
    _ml_desc(_id, _ML_TREE_DESC, "1b")

# crew-node-states: the grid of nodes is the drawn tree's node
_ml_after("crew-node-states", "s", '<div class="cwns" style="padding:22px 26px">',
          '<div style="grid-column:1/-1;display:flex;align-items:center;gap:6px;font-size:11.5px;color:var(--t2)"><span class="cwpv" style="height:16px;margin-left:0;flex:none" '
          'title="Planned: the drawn tree is not built; the beta Map is the nested list">Planned</span><span>These are the nodes of the drawn tree. The beta Map draws the same states as the rows of the nested list.</span></div>', "1b")
_ml_desc("crew-node-states", "The nodes are those of the drawn tree, which is Planned: the beta Map is the nested list of crew-map-list, and its rows say the same states in the same words (a failed row says Failed; the reason is Planned).", "1b")

# crew-map-many: grouping, search, filters, the toggle and the subagent rows are Planned; the beta list holds every worker under the lead at any count
_ml_after("crew-map-many", "s", '<span class="end" style="margin-left:auto">12 workers · 7 subagents</span></div>',
          '<div style="padding:6px 20px 0;display:flex;align-items:center;gap:6px;font-size:11.5px;color:var(--t2)"><span class="cwpv" style="height:16px;margin-left:0;flex:none" '
          'title="Planned: no grouping, search, filters, Map/List toggle or subagent rows in the beta Map">Planned</span><span>Search, filters, grouping, the Map/List toggle and the subagent rows. The beta Map is one nested list of every worker under the lead, at any count.</span></div>', "1b")
_ml_desc("crew-map-many", "Planned: this grouped, searchable list with its Map/List toggle, filters and subagent rows. The beta Map is one nested list of every worker under the lead at any count (crew-map-list); "
         "it has no grouping, search, filters, toggle or subagent rows.", "1b")

# ================================================================== 3, 4, 5: the details of crew-map-selected
_ML_TOK_OLD = 'title="Planned: no Map route reports per-worker tokens yet">Planned</span></div>'
_ML_TOKBR_NEW = 'title="Planned: no Map route reports a worker’s tokens or its branch yet">Planned</span></div>'
_ML_TILE = re.compile(r'(<div class="mdl2">)(\d+k tokens)(<span class="cwpv" style="height:16px" )title="Planned: no Map route reports per-worker tokens yet">(Planned</span></div>)(.*?)'
                      r'(<div class="mt">)(<span><svg class="ic sm" aria-hidden="true"><use href="#i-branch"/></svg>)([^<]*)(</span>)', re.S)


def _ml_tile_branch(id_, expect):
    """the branch of a node moves to the tokens line, which carries the Planned pill: '104k tokens · crew/redirect-impl  Planned'. The lease stays on its own line."""
    s = _tb_get(id_, "s")
    found = [m for m in _ML_TILE.finditer(s)]
    assert len(found) == expect, (id_, len(found), expect)
    for m in reversed(found):   # from the end, so the offsets stay valid
        new = (m.group(1) + m.group(2) + " · " + m.group(8) + m.group(3) + 'title="Planned: no Map route reports a worker’s tokens or its branch yet">' + m.group(4)
               + m.group(5) + m.group(6))
        _ml_rep(id_, "s", m.start(), m.end(), new)
    _mll("4", id_)


_ml_tile_branch("crew-map-problems", 3)    # the lead and two workers (the subagent nodes have tokens and no branch)
_ml_tile_branch("crew-map-selected", 4)

# the panel: why this engine, branch and checks keep their words and gain a Planned pill; the task id links to its Board card; subagents say who reports them; messages are the lines of the code
_ML_P4 = _ml_pl("Planned: no route serves it")
_ml_swap("crew-map-selected", "<b>Best pass rate for tests (example data) · <u>Route card</u></b>", "<b>Best pass rate for tests (example data) · <u>Route card</u>" + _ML_P4 + "</b>", item="4")
_ml_swap("crew-map-selected", "<span>Branch</span><b>crew/redirect-tests</b>", "<span>Branch</span><b>crew/redirect-tests" + _ML_P4 + "</b>", item="4")
_ml_swap("crew-map-selected", "<span>Checks</span><b>2 of 3 passed</b></div>", "<span>Checks</span><b>2 of 3 passed" + _ML_P4 + "</b><span>Subagents</span><b>Reported by the engine</b></div>", item="3")
_ml_swap("crew-map-selected", "<span>Started by</span><b>Lead (Claude Code)</b>", "<span>Started by</span><b>lead</b><span>Task</span><b>task-tests · <u>Open on Board</u>"
         + _ml_pl("Planned: the Map has no link to the Board card yet") + "</b>", item="5")
_ml_swap("crew-map-selected", '<div class="dh2">Unread (1)</div><div class="msg"><small>14:09 · Claude Code → Codex · a fact · live</small></div>'
         '<div class="dh2">Subagents</div><div class="msg"><small>Subagents reported</small>Codex reports its subagents: none are running, so none are drawn.</div>',
         '<div class="dh2">Messages</div><div class="msg" style="display:flex;flex-direction:column;gap:5px">'
         + "".join("<span>%s</span>" % " · ".join(p for p in (t, "%s → %s" % (a, b), kind, dl) if p) for t, a, b, kind, dl in (_ML_MSGS_TESTS[:2] + _ML_MSGS_TESTS[3:]))
         + '</div>', item="3")
_ml_swap("crew-map-selected", '<div class="da"><span class="ghost" role="button" aria-disabled="true" style="color:var(--t3)">Open thread<span class="cwpv">After the beta</span></span><span class="ghost">Add check</span>',
         '<div class="da"><span class="ghost" role="button" aria-disabled="true" style="color:var(--t3)">Cancel</span><span class="ghost" role="button" aria-disabled="true" style="color:var(--t3)">Re-run checks</span>'
         '<span style="flex-basis:100%;order:9;color:var(--t3);font-size:11.5px;line-height:1.4">Use the card on the Board</span>',
         item="5")
_ml_swap("crew-map-selected", 'aria-label="More actions: Reassign engine (After the beta), Cancel (Available when the write route ships)" title="Reassign engine (After the beta) · Cancel (Available when the write route ships)"',
         'aria-label="More actions: Open thread, Reassign engine, Message into a lane, Add reviewer lane, Propose a check (After the beta)" title="Open thread · Reassign engine · Message into a lane · Add reviewer lane · Propose a check (After the beta)"', item="5")
_ml_swap("crew-map-selected", '<div class="kv2">', '<div class="kv2" style="grid-template-columns:80px minmax(0,1fr)">', item="4")
_ML_SEL_DESC_OLD = _tb_get("crew-map-selected", "d")
_ml_rep("crew-map-selected", "d", 0, len(_ML_SEL_DESC_OLD),
        "Selecting a node opens its details beside the map. They hold what the code’s details hold: the outcome (the brief’s), lease, who started it, unread, the subagents word and its messages (crew-map-list). "
        "A message is one line: the time, who sent it, who it went to, its kind (here a fact) and how it was delivered; its text is not shown. Claude and Codex report their subagents, so the details say "
        "“Reported by the engine” and no row is drawn. Why this engine, the branch, the checks count and a worker’s tokens are kept and Planned: no route serves them. The task id links to its Board "
        "card (Open on Board, Planned). Cancel and Re-run checks are inert here: “Use the card on the Board”; Open thread, Reassign engine, Message into a lane, Add reviewer lane and Propose a check are "
        "After the beta, in the ⋯ menu (crew-map-list). " + _ML_TREE_DESC)
# the description above replaced the one that crew-map-selected had after the tree sentence was appended: the tree sentence is in it once
assert _tb_get("crew-map-selected", "d").count(_ML_TREE_DESC) == 1

# 5: Cancel on a node is inert (the map carries no flags)
_ml_swap("crew-node-states", "Reassign engine is After the beta, and Cancel reads “Available when the write route ships”.",
         "Reassign engine is After the beta; Cancel and Re-run checks on a node say “Use the card on the Board”.", "d", "5")
_ml_swap("crew-node-stuck", "Cancel reads “Available when the write route ships” and Reassign is After the beta.",
         "Cancel says “Use the card on the Board” (a node has no cancel of its own) and Reassign is After the beta.", "d", "5")
_ml_swap("crew-node-stuck", "Cancel: Available when the write route ships", "Cancel: Use the card on the Board", item="5")

# crew-map-problems: branch, tokens and the reason are Planned (no route serves them)
_ml_desc("crew-map-problems", "Each node’s branch and tokens are Planned: no route serves them.", "4")

# crew-map-deep (3): an engine that reports its subagents shows no row
_ml_desc("crew-map-deep", "The beta draws no subagent row: Claude and Codex report their subagents, so a worker row shows nothing and the details say “Reported by the engine”; the other engines say "
         "“Subagents not reported”. That is why this tree is Planned.", "3")


# ================================================================== 1c. the list of the panels and the narrow window is the code's list
def _ml_narrow_body(pad="6px 12px 12px"):
    return ('<div style="padding:%s;display:flex;flex-direction:column;gap:10px;min-width:0;overflow:hidden">%s%s%s</div>'
            % (pad, _ml_crew_pick(), _ml_engines([("claude", "Ready"), ("codex", "Ready"), ("opencode", "Ready")]), _ml_list()))


for _id in ("crew-panel-map", "crew-panel-narrow", "crew-map-narrow-panel"):
    _ml_block(_id, '<div class="cwtree">', _ml_narrow_body(), "1c")
_ml_block("crew-map-narrow-window", '<div class="cwtree" style="padding:8px 10px">', _ml_narrow_body("8px 14px 14px"), "1c")
_ml_after("crew-map-narrow-window", "s", '<span class="fil">Needs you 1</span></div>',
          '<div style="padding:6px 14px 0;display:flex;align-items:center;gap:6px;font-size:11.5px;color:var(--t2)"><span class="cwpv" style="height:16px;margin-left:0;flex:none" '
          'title="Planned: no search or filters in the beta Map">Planned</span><span>Search and filters</span></div>', "1b")
_ml_swap("crew-panel-map", "The row for each worker nests its engine’s own subagents.",
         "The Map tab here is the nested list of crew-map-list: the lead, then one row for each worker, with the engine’s own subagents not drawn as rows.", "d", "1c")
_ml_desc("crew-panel-narrow", "The Map tab here is the nested list of crew-map-list; a row is the engine, its model, the state, the brief’s outcome and a meta line, and the lead’s says Lead.", "1c")
_ml_swap("crew-map-narrow-panel", "A worker’s row is engine, model, the task’s state and one line of the brief’s outcome (the lead’s row has no state); talking arrows become an “n unread” count; Open in Crew shows the drawn map.",
         "A row is the code’s row (crew-map-list): the engine and its model, the task’s state (the lead says Lead), Quiet or May be stuck, the engine’s status when it is not Ready, the brief’s outcome, "
         "then “n unread”, “Subagents not reported” for an engine that does not report them (Claude and Codex show nothing) and when it was updated. Open in Crew shows the same list on the Crew page; "
         "the drawn tree is Planned.", "d", "1c")
_ml_swap("crew-map-narrow-window", "Filters scroll sideways; the details open as a sheet over the list.",
         "The details open under the list. Search and the filters are Planned: the beta Map has none.", "d", "1c")

# ================================================================== 6. crew-map-engine-states
_ML_ENGINES = [
    ("ready", "Ready", "", _MLS_VER, None, "The engine can take work."),
    ("not_installed", "Not installed", "codex isn’t running.", _MLS_NEEDS, "Not installed", ""),
    ("signed_out", "Signed out", "codex isn’t signed in.", _MLS_NEEDS, "Signed out", ""),
    ("sign_in_unconfirmed", "Sign-in unconfirmed", "Sign-in to codex isn’t confirmed.", _MLS_NEEDS, "Sign-in unconfirmed", ""),
    ("broken", "Broken", "codex can’t start.", _MLS_NEEDS, "Broken", ""),
]


def _ml_state_card(wire, word, banner, state, status, note):
    return ('<div style="min-width:0;display:flex;flex-direction:column;gap:8px;padding:14px;border-radius:12px;background:var(--raise)">'
            '<div style="display:flex;align-items:baseline;gap:8px"><b style="font-weight:500;color:var(--t1);font-size:13px">%s</b><span class="num" style="color:var(--t3);font-size:11.5px">engine_status: %s</span></div>'
            '%s%s%s</div>'
            % (word, wire, _ml_engines([("codex", word)]),
               _ml_banner(banner) if banner else '<div style="color:var(--t3);font-size:12px">No line above the list.</div>',
               _ml_row("codex", "GPT-5.5 · Medium", state, _ML_O_TESTS, status=status, worker=False, updated="2m ago")))


_ML_STATES_BODY = ('<div style="display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px;padding:22px 26px">%s</div>' % "".join(_ml_state_card(*r) for r in _ML_ENGINES))
_ml_add_after("crew-map-signedout", "crew-map-engine-states", "Crew map, every engine status",
              "The registry reports one of five states for each engine, and the Map says it in the registry’s own words: Ready, Not installed, Signed out, Sign-in unconfirmed or Broken. The engine "
              "line reads “{engine} · {status}”. When an engine cannot take work, a line above the list says so (“codex isn’t running.”, “codex isn’t signed in.”, “Sign-in to codex isn’t confirmed.”, "
              "“codex can’t start.”) and each worker on that engine shows the status as a neutral pill beside its state. There is no offline, blocked or revoked state: the service has no such value. "
              "The wire value is in mono beside each card.",
              stage('<div class="app uni has-side collapsed cwbare" style="width:1160px;height:auto">%s<div class="ebody" style="grid-template-columns:minmax(0,1fr);height:auto">'
                    '<main class="emain" style="grid-template-columns:minmax(0,1fr);height:auto">%s</main></div></div>' % (TBC, _ML_STATES_BODY)))


# ================================================================== 2. Lanes (LanesView.tsx)
_ML_LANES = [("Lead", "claude · Opus 5.5 · Medium"), ("implement", "claude · Sonnet 5.5 · Medium"), ("tests", "codex · GPT-5.5 · Medium"), ("review", "opencode · DeepSeek V4 · Medium")]
_ML_MSGS_ALL = [("14:04", "implement", "tests", "a fact", "live"), ("14:10", "lead", "review", "a handoff", "next turn"), ("14:18", "tests", "implement", "a blocker", "live"),
                ("14:26", "review", "lead", "a question", "next turn"), ("14:31", "lead", "all", "an answer", ""), ("14:36", "implement", "lead", "a message", "held"),
                ("14:37", "tests", "lead", "a handoff", "tool result"), ("14:38", "lead", "tests", "a fact", "failed")]
_ML_MSGS_TESTS5 = [r for r in _ML_MSGS_ALL if r[1] == "tests" or r[2] in ("tests", "all")]
assert len(_ML_MSGS_TESTS5) == 5

_ML_FACTS = [("contract", "contract", "implement", 2, "14:09", True), ("decision", "decision", "lead", 1, "14:18", False), ("note", "note", "review", 1, "14:29", False)]
_ML_FACTS5 = _ML_FACTS + [("redirect-cases", "contract", "tests", 3, "14:33", True), ("docs-todo", "note", "review", 1, "14:37", False)]


def _ml_lane_list(rows=_ML_LANES):
    """ul.mp-lanes: the lead, then each member and its engine and model"""
    return ('<div role="list" aria-label="Lanes" style="display:flex;flex-wrap:wrap;gap:6px 14px;color:var(--t3);font-size:12px">%s</div>'
            % "".join('<span><b style="font-weight:500;color:var(--t1)">%s</b> %s</span>' % r for r in rows))


def _ml_member_pick(member, count):
    return ('<div style="display:flex;align-items:center;gap:10px"><span style="display:inline-flex;align-items:center;gap:6px;height:26px;padding:0 10px;border-radius:8px;background:var(--raise);'
            'color:var(--t1);font-size:12px" aria-label="Member">%s%s</span><span style="margin-left:auto;color:var(--t3);font-size:12px">%s</span></div>' % (member, ic("down"), count))


def _ml_facts(rows):
    """ul.mp-facts-list: the key, then class, author, revision and the time; Verified when the fact names evidence. Never a value."""
    out = ""
    for key, cls, author, rev, at, ver in rows:
        v = '<span class="st ok" title="The fact names evidence">Verified</span>' if ver else ""
        out += ('<div style="display:flex;flex-wrap:wrap;align-items:center;gap:2px 8px;padding:6px 0;border-top:1px solid var(--line)"><b style="font-weight:500;color:var(--t1)">%s</b>'
                '<span style="color:var(--t3);font-size:12px">%s · %s · rev %d · %s</span>%s</div>' % (key, cls, author, rev, at, v))
    return '<div role="list" aria-label="Facts" style="display:flex;flex-direction:column;font-size:12px;color:var(--t2)">%s</div>' % out


def _ml_board(rows, cut=False, narrow=False):
    return ('<section aria-label="Shared board" style="%smin-width:0;display:flex;flex-direction:column;gap:8px"><b style="font-weight:500;font-size:13px;color:var(--t1)">Shared board</b>%s%s</section>'
            % ("flex:none;" if narrow else "flex:1 1 0;", ('<div role="note" style="padding:8px 12px;border-radius:10px;background:var(--raise);color:var(--t1);font-size:12px">A list was cut at its cap; the newest are shown.</div>' if cut else ""),
               _ml_facts(rows)))


def _ml_msg_col(member, count, rows, more=None):
    return ('<div style="flex:1 1 0;min-width:0;display:flex;flex-direction:column;gap:8px">%s%s%s</div>'
            % (_ml_member_pick(member, count), _ml_lines(rows), ('<div>%s</div>' % (_ML_MORE % more)) if more else ""))


_ML_LANES_MESSAGES = _ml_page(_ml_crew_pick() + _ml_lane_list()
                              + '<div style="display:flex;gap:16px;align-items:flex-start;min-width:0">'
                              + _ml_msg_col("Everyone", "50 of 61 shown", _ML_MSGS_ALL, "11") + _ml_board(_ML_FACTS) + '</div>', tab="Lanes")
_ML_LANES_BOARD = _ml_page(_ml_crew_pick("3 tasks, 2 finished") + _ml_lane_list()
                           + '<div style="display:flex;gap:16px;align-items:flex-start;min-width:0">'
                           + _ml_msg_col("tests", "5 of 5 shown", _ML_MSGS_TESTS5) + _ml_board(_ML_FACTS5, cut=True) + '</div>', tab="Lanes")
_ml_add_after("lanes-main", "lanes-messages", "Lanes, the message list",
              "The Lanes tab of the beta is the lanes listed (the lead, then each member with its engine and model) beside a list of messages in time order, at every width. A message is one line: the time, "
              "who sent it, who it went to, its kind as a fixed label (a fact, a question, a handoff, a blocker, an answer, or a message for any other kind) and how it was delivered (live, next turn, "
              "tool result, held or failed; nothing when there is no delivery row or the receivers disagree). The text of a message is never shown. A member filter narrows the list to one member (a "
              "name the service scrubbed can’t be filtered and is not offered), the count says how many of the total are shown, and “+N more” is a button that reads the next page of 50. "
              "The swim lanes with arrows (lanes-main) are Planned.",
              stage(window(_ML_LANES_MESSAGES, crew_n="4"), "Sample data. The list is cut after eight lines to fit the frame; the service reads 50 lines a page, and “+11 more” reads the rest."))
_ml_add_after("lanes-messages", "lanes-board-facts", "Lanes, the shared board’s facts",
              "Beside the messages, the shared board lists each fact by its key, its class, who wrote it, its revision and the time, and says Verified when the fact names evidence. The value of a fact and "
              "its evidence are never shown (they are Planned: lanes-main draws them). When the service cut a list at its cap, a note says the newest are shown. Here the messages are narrowed to one member "
              "(tests). With no fact the board says “No facts yet”.",
              stage(window(_ML_LANES_BOARD, crew_n="4")))

# ---- the swim lanes are Planned
_ML_LANES_NOTE = ('<div style="position:absolute;right:14px;bottom:8px;z-index:5;display:flex;align-items:center;gap:6px;max-width:340px;font-size:11.5px;line-height:1.35;color:var(--t2)">'
                  '<span class="cwpv" style="height:16px;margin-left:0;flex:none" title="Planned: the swim lanes with arrows are not built; the beta Lanes tab is a message list">Planned</span>'
                  '<span>The beta Lanes tab is a list of messages (lanes-messages).</span></div>')
_ML_LANES_DESC = ("The swim lanes with arrows between them are Planned: the beta Lanes tab is the lanes listed beside a list of messages and the shared board’s facts, at every width "
                  "(lanes-messages, lanes-board-facts).")
for _id in ("lanes-main", "lanes-message", "lanes-acp", "lanes-many", "lanes-empty"):
    _s = _tb_get(_id, "s")
    assert _s.count('<div class="ltl"') == 1, _id
    _a = _s.index('<div class="ltl"')
    _ml_ins(_id, "s", _tb_div_end(_s, _a) - len("</div>"), _ML_LANES_NOTE)
    _ml_desc(_id, _ML_LANES_DESC, "2-swim")

# ---- lane bars show the brief's outcome (never a step), the lead's is "Fix login redirect"
_ml_swap("lanes-main", ">Lead · waiting on workers</div>", ">Fix login redirect</div>", item="2-bars")
_ml_swap("lanes-message", ">Lead · waiting on workers</div>", ">Fix login redirect</div>", item="2-bars")
_ml_swap("lanes-acp", ">Lead · waiting</div>", ">Fix login redirect</div>", item="2-bars")
_ml_swap("lanes-acp", ">Turn 1 · reading</div>", ">Turn 1</div>", item="2-bars")
_ml_swap("lanes-acp", ">Turn 2 · writing the answer</div>", ">Turn 2</div>", item="2-bars")
_ml_swap("lanes-empty", ">Lead · starting</div>", ">Fix login redirect</div>", item="2-bars")
_ml_swap("lanes-empty", '"left:225px;width:98px;top:82px">Running</div>', '"left:225px;width:98px;top:82px">Use next in the auth redirect when it points inside the app</div>', item="2-bars")
_ml_swap("lanes-many", '"left:170px;width:549px;top:42px">Lead</div>', '"left:170px;width:549px;top:42px">Fix login redirect</div>', item="2-bars")
_ml_swap("lanes-many", '"left:225px;width:342px;top:82px">Running</div>', '"left:225px;width:342px;top:82px">Rename returnTo to next in the session code</div>', item="2-bars")
_ml_swap("lanes-many", '"left:237px;width:281px;top:162px">Running</div>', '"left:237px;width:281px;top:162px">List every caller of redirect()</div>', item="2-bars")
_ml_swap("lanes-many", '"left:323px;width:305px;top:242px">Running</div>', '"left:323px;width:305px;top:242px">Update the snapshots for the new name</div>', item="2-bars")
_ml_swap("lanes-many", '"left:249px;width:427px;top:282px">Running</div>', '"left:249px;width:427px;top:282px">Check the docs for returnTo</div>', item="2-bars")
for _id in ("lanes-acp", "lanes-many", "lanes-empty"):
    _ml_desc(_id, "A lane bar shows the brief’s outcome, not a step.", "2-bars")

# ---- the board of lanes-main: a fact's value and evidence are Planned (the beta lists key, class, author, revision, Verified)
_ml_swap("lanes-main", '<span style="color:var(--t3);font-size:12px">Facts any worker can read. Each one names its author and its evidence.</span>',
         '<span style="color:var(--t3);font-size:12px">Facts any worker can read. Each one names its author and its evidence.</span>'
         '<span style="display:flex;align-items:center;gap:6px;font-size:11.5px;color:var(--t2)"><span class="cwpv" style="height:16px;margin-left:0;flex:none" '
         'title="Planned: the beta lists each fact by key, class, author, revision and Verified, never a value or its evidence">Planned</span><span>Values and evidence. The beta lists the key, class, author, revision and Verified.</span></span>',
         item="2-bars")
_ml_desc("lanes-main", "A fact’s value and its evidence are Planned: the beta lists each fact by its key, class, author, revision and Verified (lanes-board-facts).", "2-bars")

# ---- lanes-narrow-panel: the message line of the code, and the facts under it
_ML_NP_MSGS = [("14:24", "implement", "tests", "a fact", "live"), ("14:30", "lead", "review", "a handoff", "next turn"), ("14:38", "tests", "implement", "a blocker", "live"),
               ("14:46", "review", "lead", "a question", "next turn")]
_ML_NP_BODY = ('<div style="padding:6px 12px 12px;display:flex;flex-direction:column;gap:10px;min-width:0;overflow:hidden">%s%s%s%s%s</div>'
               % (_ml_crew_pick(), _ml_lane_list(), _ml_member_pick("Everyone", "4 of 4 shown"), _ml_lines(_ML_NP_MSGS), _ml_board(_ML_FACTS, narrow=True)))
_ml_block("lanes-narrow-panel", '<div style="padding:6px 8px;display:flex;flex-direction:column;gap:2px;overflow:hidden;min-height:0;flex:1">', _ML_NP_BODY, "2-narrow")

_ml_after("lanes-many", "s", "Engine: any</span></div>",
          '<div style="padding:6px 20px 0;display:flex;align-items:center;gap:6px;font-size:11.5px;color:var(--t2)"><span class="cwpv" style="height:16px;margin-left:0;flex:none" '
          'title="Planned: no search, filters or collapsed lanes in the beta Lanes tab">Planned</span><span>Search, filters and collapsed lanes. The beta Lanes tab lists every member.</span></div>', "2-swim")
_ml_desc("lanes-many", "Search, the filters and the collapsed lanes are Planned: the beta Lanes tab lists every member and filters the messages by one member.", "2-swim")
_ml_swap("lanes-narrow-panel", "In a narrow panel the lanes become a list of messages in time order: who to whom, how it arrived (live, next turn, tool result, held or failed; nothing when there is no delivery row or the receivers disagree) and its kind, as a fixed label (a fact, a question, a handoff, a blocker, an answer, or a message for any other kind). The text of a message is not shown. Selecting one opens the same detail as the full view. The shared board is one tap away under the segmented control.",
         "The Lanes tab is the same at every width: the lanes listed, a member filter, then the messages in time order, one line each (the time, who sent it, who it went to, its kind as a fixed label and how it arrived: "
         "live, next turn, tool result, held or failed; nothing when there is no delivery row or the receivers disagree). The text of a message is not shown, and a line has no detail of its own "
         "(the full text, lanes-message, is Planned). The shared board’s facts follow under the messages: key, class, author, revision and Verified.", "d", "2-narrow")

# ---- the reviewer lane page is Planned (the beta Flow zoom lists a lane with its tier, the commit it read and its findings); Re-run this lane has no route
_ML_PAGE_PILL = ('<span class="cwpv" style="margin-left:auto;flex:none" title="Planned: a lane has no page of its own in the beta; the Flow zoom lists it with its tier, the commit it read and its findings">Planned</span>')
_ML_PAGE_DESC = ("This page is Planned: in the beta a lane is a row of the Flow zoom with its tier, the commit it read and whether it ran on the author’s engine, and its findings are listed under it "
                 "(flow-task), so the lane has no page of its own.")
for _id in ("lane-anatomy", "lane-security", "lane-finding"):
    _s = _tb_get(_id, "s")
    assert _s.count('<div class="frh">') == 1, _id
    _ml_ins(_id, "s", _tb_div_end(_s, _s.index('<div class="frh">')) - len("</div>"), _ML_PAGE_PILL)
    _ml_desc(_id, _ML_PAGE_DESC, "2-page")
_ml_swap("lane-anatomy", '<span class="cwpv" style="white-space:nowrap;flex:none">Available when the write route ships</span>',
         '<span class="cwpv" style="white-space:nowrap;flex:none" title="Planned: Crew re-runs a task’s checks, not one lane">Planned</span>', item="2-page")
_ml_swap("lane-anatomy", "Re-run this lane (Re-run a check) reads “Available when the write route ships”.",
         "Re-run this lane is Planned: Crew re-runs a task’s checks (Re-run checks on the card), not one lane.", "d", "2-page")
_ml_swap("lane-anatomy", '<span class="fbadge">Standard tier</span>', '<span class="fbadge">standard tier</span>', item="2-words")
for _id in ("lane-anatomy", "lane-security"):
    _ml_swap(_id, "Read-only checkout a41c9e2</span>", "read a41c9e2</span>", item="2-words")

# ---- the Flow zoom's lane rows: the code writes "{tier} tier · read {commit} · Same engine as author | Different engine from the author" under the lane
_ML_LANE_ROW = '<div style="display:flex;gap:8px;align-items:center;padding:5px 0;border-top:1px solid var(--line)">'
_ML_LANE_FACTS = {"Performance": "standard tier · read a41c9e2 · Different engine from the author", "Security": "lead tier · read a41c9e2 · Different engine from the author"}
_ML_ENGINE_OLD = {"Performance": None, "Security": '<span style="color:var(--t3)">Codex · GPT-5.5 · lead tier</span>'}


_ML_ACT = re.compile(r'<span style="color:var\(--t2\);min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">[^<]*</span>')


def _ml_lane_row(id_, lane):
    """the lane's row as the app draws it: the state, the lane, its engine and model, then its tier, the commit it read and the engine flag (the activity text it had is not served)"""
    s = _tb_get(id_, "s")
    mark = '<b style="font-weight:500;color:var(--t1)">%s</b>' % lane
    if s.count(mark) == 0:
        return False
    assert s.count(mark) == 1, (id_, lane)
    a = s.rfind(_ML_LANE_ROW, 0, s.index(mark))
    b = _tb_div_end(s, a)
    assert 0 <= a and b > a and "Running</span>" in s[a:b], (id_, lane)
    m = _ML_ACT.search(s, a, b)
    assert m, (id_, lane, "no activity span")
    _ml_rep(id_, "s", m.start(), m.end(), '<span style="color:var(--t3);min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">%s</span>' % _ML_LANE_FACTS[lane])
    if _ML_ENGINE_OLD[lane]:
        s = _tb_get(id_, "s")
        at = s.index(_ML_ENGINE_OLD[lane], a)
        assert at < b
        _ml_rep(id_, "s", at, at + len(_ML_ENGINE_OLD[lane]), '<span style="color:var(--t3)">Codex · GPT-5.5</span>')
    _mll("2-zoom", id_)
    return True


_ML_ZOOM = {"flow-task": 2, "flow-artifact-diff": 2, "flow-running": 2, "fork-menu": 2, "fork-running": 1, "fork-offline": 2}
for _id, _n in _ML_ZOOM.items():
    assert sum(_ml_lane_row(_id, _lane) for _lane in ("Performance", "Security")) == _n, _id
    _ml_desc(_id, "A reviewer lane’s row says how it ran, as the app does: its tier, the commit it read and whether it ran on the author’s engine. The activity text it had is gone: no route serves it.", "2-zoom")
_ml_swap("flow-narrow-window", "Docs · round 1 · open", "Docs · round 1 · Open", item="2-zoom")

# ================================================================== 7. engines drawn as offline, Revoked
_ML_BROKEN = "codex can’t start."
_ml_swap("flow-offline", "Flow: the reviewer’s engine is offline or not signed in", "Flow: the reviewer’s engine is signed out or broken", "t", "7")
_ml_swap("flow-offline", "Codex not reported while offline", "Codex not reported while signed out", item="7")
_ml_swap("flow-offline", "The same drawer works for an offline engine, with “Retry” beside “Sign in”.",
         "The same drawer works for a broken engine (the registry says “codex can’t start.”), with “Retry” beside “Sign in”. There is no offline state: the engine status is Ready, Not installed, Signed out, Sign-in unconfirmed or Broken.", "d", "7")
_ml_swap("fork-offline", "If the chosen engine is offline or not signed in, the fork doesn’t start", "If the chosen engine is broken, not installed or not signed in, the fork doesn’t start", "d", "7")
_ml_swap("route-change", "Preview. It picks again if this engine goes offline, and says why on this card", "Preview. It picks again if this engine can’t take work, and says why on this card", item="7")
_ml_swap("route-change", "This task keeps this engine. If it goes offline the task moves to Needs you",
         "This task keeps this engine. If it can’t take work (Not installed, Signed out, Sign-in unconfirmed or Broken) the task moves to Needs you", item="7")
_ml_swap("route-change", "it says what happens if the engine goes offline.", "it says what happens if the engine can’t take work.", "d", "7")
_ml_swap("tag-failed-offline", "A tag for an engine that is offline", "A tag for an engine that is broken", "t", "7")
_ml_swap("tag-failed-offline", "An engine that is offline gets the same refusal as one that isn’t signed in, with the reason “Cursor is offline”.",
         "An engine that is broken gets the same refusal as one that isn’t signed in, with the reason “Cursor can’t start”.", "d", "7")
_ml_swap("tag-failed-offline", "Cursor is offline, so I haven’t started this task", "Cursor can’t start, so I haven’t started this task", item="7")
_ml_swap("tag-failed-reasons", "(not installed, not signed in, limited support, offline)", "(not installed, not signed in, limited support, broken)", "d", "7")
_ml_swap("tag-failed-reasons", "<span>Offline</span>", "<span>Broken</span>", item="7")
_ml_swap("tag-failed-reasons", "Cursor is offline, so I haven’t started the task", "Cursor can’t start, so I haven’t started the task", item="7")
_ml_swap("tag-route", "What happens if Codex goes offline", "What happens if Codex can’t take work", item="7")
_ml_swap("tag-route", "It says what happens if the engine goes offline,", "It says what happens if the engine can’t take work,", "d", "7")
_ml_swap("crew-decisions", "a reviewer whose engine is offline, a review still running", "a reviewer whose engine is signed out or broken, a review still running", item="7")
_ml_swap("crew-decisions", "A tag for an offline engine is refused like one that isn’t signed in", "A tag for a broken engine is refused like one that isn’t signed in", item="7")
_ml_after("join-revoked", "s", "marked “from a revoked member”.", _ml_pl("Planned: no route revokes a member; the service has no Revoked state"), "7")
_ml_desc("join-revoked", "Revoked is Planned: the service has no such state (the engine status is Ready, Not installed, Signed out, Sign-in unconfirmed or Broken).", "7")
_ml_after("join-tokens", "s", '<span class="st neutral"><i class="sd"></i>Revoked</span>', _ml_pl("Planned: no route revokes a token; the service has no Revoked state"), "7")
_ml_desc("join-tokens", "Revoking a token and the Revoked state are Planned: no route revokes one yet.", "7")


# ================================================================== proof inside the build: undoing this file's recorded edits, in reverse, gives every earlier section byte for byte
_ML_TOUCHED = sorted({e[0] for e in _EDITS[_ML_E0:]})
for _id in _ML_TOUCHED:
    assert _id in _ML_SNAP, ("an edit of a section that was not there", _id)
    _cur = {w: _tb_get(_id, w) for w in "tds"}
    for _e in reversed([e for e in _EDITS[_ML_E0:] if e[0] == _id]):
        _, _w, _old, _new, _at = _e
        assert _cur[_w][_at:_at + len(_new)] == _new, ("undo", _id, _w, _at)
        _cur[_w] = _cur[_w][:_at] + _old + _cur[_w][_at + len(_new):]
    _g, _i, _t, _d, _s = _ML_SNAP[_id]
    assert (_cur["t"], _cur["d"], _cur["s"]) == (_t, _d, _s), ("not byte-identical after undo", _id)
assert [r[1] for r in SECTIONS if r[1] not in _ML_NEW] == [r[1] for r in _ML_SNAP.values()], "order of the earlier sections changed"
for _id, _r in _ML_SNAP.items():
    if _id not in _ML_TOUCHED:
        assert _tb_get(_id, "s") == _r[4] and _tb_get(_id, "d") == _r[3] and _tb_get(_id, "t") == _r[2], ("untouched section changed", _id)
print("crew map lanes list:", len(_ML_TOUCHED), "changed,", len(_ML_NEW), "new:", ", ".join(_ML_NEW), "; edits:", len(_EDITS) - _ML_E0,
      "; ledger:", {k: len(v) for k, v in sorted(_ML.items())})
