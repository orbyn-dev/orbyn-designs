"""Flow header and list aligned with the live Flow view (2026-11-15): Engineering 1's rulings on app PR orbyn-dev/orbyn-engineering#558 (Crew v41).

Executed by crew.py (exec in its namespace, right after fix_flow_live_gaps.py, before build()), so it reuses that file's helpers (_fl_sub, _fl_desc, _fl_crewrow, _FL_PLN) and
the ones of fix_crew_taskboard.py. Idempotent: crew.py rebuilds the page from its sources and every edit asserts that the text it replaces is there, with its expected count.
No CSS is added: the page head stays the one pinned by fix_crew_final_pass.py (kit/crew_head_pinned.html); the labels use the existing pill (cwpv), the existing ghost button
and the helpers of fix_flow_live_gaps.py. Wording and layout come from web/src/features/crew/flow/live/FlowView.tsx and useFlow.ts of that PR (the service gives total and next_offset).

RULINGS
1. Amber only on Needs you: the truncated note of flow-truncated (cwbn, no amber class) and the waiting-review cell (fc rev) are neutral. Verified from rendered styles, nothing to fix.
2. flow-all: the crew select above the filters (as in flow-empty-tasks); "+23 more" is a button that reads the next page (the caption "+23 more. Scroll inside the list; ..." is gone);
   Pause crew and Stop crew carry a small After the beta label; the usage line carries Planned. flow-truncated: its Show more button reads "+494 more" the same way.
3. The eye glyph in the table cell stays alone; the wide graph stays Planned (both as in fix_flow_live_gaps.py, untouched here).
4. The same labels in every Flow frame (the Flow tab active) that draws Pause crew, Stop crew or the usage line. Crew header, map, board, lanes, review and capacity frames are left alone.
"""

_FAL_BETA = ('<span class="cwpv" title="After the beta: no route yet. The beta has a Cancel on each task, when it is wired.">After the beta</span>')
_FAL_USAGE = ('<span class="cwpv" title="Planned: no Flow route reports usage yet">Planned</span>')
_FAL_USAGE_LINE = "Claude Code 412k of 1M tokens · Codex 62% of its weekly limit · 2h 14m"
_FAL_USAGE_VARIANTS = (_FAL_USAGE_LINE, "Claude Code 412k of 1M tokens · Codex not reported while offline · 2h 14m", "Claude Code 412k of 1M tokens · Codex not signed in · 2h 14m")

# the Flow frames (the Flow tab active) that draw the header buttons; crew-header-redaction-off-tabs is a Crew header frame (seven tab rows) and is left alone
_FAL_LEFT = ("flow-narrow-window", "flow-empty-crews", "flow-source-error", "crew-header-redaction-off-tabs")      # Flow tab, but no Pause crew / Stop crew to label
_FAL_FRAMES = [r[1] for r in SECTIONS if '<span class="on">Flow</span>' in r[4] and "Pause crew" in r[4] and r[1] != "crew-header-redaction-off-tabs"]
assert len(_FAL_FRAMES) == 57 and "flow-all" in _FAL_FRAMES and "flow-truncated" in _FAL_FRAMES, ("Flow frames changed", len(_FAL_FRAMES))
assert not any(i in _FAL_FRAMES for i in _FAL_LEFT[:3]), "a left frame draws Pause crew"
assert all(_FAL_BETA not in _tb_get(i, "s") for i in _FAL_FRAMES), "already labelled"

_FAL_USAGE_FRAMES = []
for _id in _FAL_FRAMES:
    _fl_sub(_id, 'Pause crew</span>', 'Pause crew' + _FAL_BETA + '</span>')
    _fl_sub(_id, 'Stop crew</span>', 'Stop crew' + _FAL_BETA + '</span>')
    _hit = [v for v in _FAL_USAGE_VARIANTS if '<span class="end">' + v + '</span>' in _tb_get(_id, "s")]
    if _hit:
        assert len(_hit) == 1, _id
        _fl_sub(_id, '<span class="end">' + _hit[0] + '</span>', '<span class="end">' + _hit[0] + _FAL_USAGE + '</span>')
        _FAL_USAGE_FRAMES.append(_id)
        _fl_desc(_id, "Pause crew and Stop crew are marked After the beta: no Flow route pauses or stops a crew, and the beta has a Cancel on each task, when it is wired. The usage line is Planned: no Flow route reports it.")
    else:
        _fl_desc(_id, "Pause crew and Stop crew are marked After the beta: no Flow route pauses or stops a crew, and the beta has a Cancel on each task, when it is wired.")
assert len(_FAL_USAGE_FRAMES) == 53, len(_FAL_USAGE_FRAMES)

# ============================================================ flow-all: the crew select, and "+23 more" as a button
_FAL_TABS_END = _FAL_USAGE_LINE + _FAL_USAGE + '</span></div><div class="cwtool">'
_fl_sub("flow-all", _FAL_TABS_END, _FAL_TABS_END[:-len('<div class="cwtool">')] + _fl_crewrow() + '<div class="cwtool">')
_FAL_CAP = '<div class="cwcap" style="padding:8px 28px">+23 more. Scroll inside the list; a row that needs you rises to the top.</div>'
_FAL_BTN = '<div style="display:flex;justify-content:center;padding:10px 20px"><span class="ghost" role="button" style="height:26px;padding:0 12px">+23 more</span></div>'
_fl_sub("flow-all", _FAL_CAP, _FAL_BTN)
_fl_desc("flow-all", "The Crew select above the filters lists the crews that have work (“{crew} · {n} tasks, {m} finished”), as in flow-empty-tasks. “+23 more” is a button, not a note: it reads the next page of tasks "
         "(the service gives the total and the next offset), then the count and the button follow. The eye glyph in the table cell stays alone; the wide graph is Planned.")

# ============================================================ flow-truncated: the same button
_fl_sub("flow-truncated", '<span class="ghost" style="height:26px;padding:0 12px">Show more</span>', '<span class="ghost" role="button" style="height:26px;padding:0 12px">+494 more</span>')
_fl_sub("flow-truncated", "The count reads “6 of 500 shown” and Show more reads the next page.", "The count reads “6 of 500 shown” and the button “+494 more” reads the next page (it replaces Show more, as in flow-all).", where="d")

# the two labels make the header buttons wider, so the sub line of flow-all (the only one that long) would be cut by an ellipsis and lose "8 of 31 tasks": it wraps instead
_fl_sub("flow-all", '<span class="sub">Login redirect crew · Lead: Fix login redirect on Claude Code · 8 of 31 tasks</span>',
        '<span class="sub" style="white-space:normal">Login redirect crew · Lead: Fix login redirect on Claude Code · 8 of 31 tasks</span>')
_fl_sub("flow-all", '<div class="app uni has-side">', '<div class="app uni has-side" style="height:740px">')      # room for the crew select and the wrapped sub line: the legend keeps both of its lines
_fl_desc("flow-all", "This frame is drawn 1160 by 740 (not 700): the crew select and the wrapped header line need the room. The header buttons and the usage line carry the labels above.")
