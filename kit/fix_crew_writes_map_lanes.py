"""Crew write wiring and the Map / Lanes read routes (2026-11-15): accepted Engineering 1 and 2 rulings.

Executed by crew.py (exec in its namespace, right after fix_flow_all_align.py, before build()), so it reuses the helpers of fix_crew_taskboard.py (_tb_get, _tb_put,
_tb_div_end, _tb_cards) and fix_flow_live_gaps.py (_fl_sub, _fl_desc, _fl_ic, _fl_sec). Idempotent: crew.py rebuilds the page from its sources and every edit asserts that the
text it replaces is there, with its expected count. No CSS is added: the page head stays the one pinned by fix_crew_final_pass.py (kit/crew_head_pinned.html); every new piece
uses existing classes (cwcard, cwcol, cwdlg, cwmenu, cwpv, ghost, btn, fbadge, fld2, fsm) and tokens. Wording comes from web/src/features/crew/writes/ of app PR
orbyn-dev/orbyn-engineering#565 (TaskWrite.tsx, store.ts, CardMenu.tsx, FlowZoom.tsx).

A. Cancel / Re-run wiring (app PR #565)
 A1 crew-card-cancel: the confirm dialog (Cancel this task?, optional reason of 200 characters, Cancel task / Not now). The inert label is gone from the dialog.
 A2 crew-rerun-confirm (new): Re-run this task's checks?, Re-run checks / Not now.
 A3 crew-cancel-busy, crew-rerun-busy (new): Cancelling... / Re-running the checks. This can take up to 30 minutes., on the card and in the Flow zoom.
 A4 crew-cancel-done, crew-rerun-result (new): Cancelled. / Already cancelled.; the counts line, the refused check ids only.
 A5 crew-write-refused (new): the service's own message with Dismiss; the 502 case says whether the task is cancelled.
 A6 crew-write-remote (new): Not available from another computer.
The new frames draw the wired state (no "Available when the write route ships" label); the existing preview frames keep that label.

B. Map and Lanes read routes (Engineering 1, data wins)
 B1 Map nodes: the brief outcome instead of the step text; per-worker tokens are Planned; subagent tree depth 1, Claude only; "Subagents not reported" for the others;
    no Blocked node state; join-revoked and the level chips on nodes are Planned.
 B2 crew-map-offline, crew-map-signedout stay.
 B3 Lanes: a message line is time, from, to, kind, delivery; a fixed label by kind; never raw text (Planned where the text is the point).
 B4 Reviewer lanes keep tier, commit read, same-engine flag; lane-rules and lane-locked are Planned.
 B5 Finding words: Not checked yet, Unconfirmed; "Dropped" is removed.
 B6 "confirmed by exit 1, 0.8 s" becomes the check's name and result.
 B7 "Open thread" on a node is After the beta.
"""
import json as _json

_CWM = {}      # ledger: item -> ids changed (printed at the end of the exec)
_CWM_NEW = []  # ids of the new frames


def _cwl(item, *ids):
    lst = _CWM.setdefault(item, [])
    for i in ids:
        if i not in lst:
            lst.append(i)


_CW_TXT = lambda s: re.sub(r"<[^>]+>", "", s)


def _cw_sub(id_, old, new, count=1, where="s"):
    """replace exactly `count` copies of old (an assert, not a hope)"""
    txt = _tb_get(id_, where)
    assert txt.count(old) == count, ("fix_crew_writes_map_lanes", id_, where, old[:110], txt.count(old))
    _tb_put(id_, where, txt.replace(old, new))


def _cw_desc_sub(id_, old, new):
    _cw_sub(id_, old, new, 1, "d")


def _cw_add_after(after_id, id_, title, desc, body, group=None):
    """insert a new section right after `after_id` (same group unless one is given)"""
    assert id_ not in [r[1] for r in SECTIONS], ("already there", id_)
    i = _tb_idx(after_id)
    SECTIONS.insert(i + 1, (group or SECTIONS[i][0], id_, title, desc, body))
    _CWM_NEW.append(id_)


# ============================================================ A. the confirm dialogs and the write states
_CW_CARD_RUN = "Use next in the auth redirect when it points inside the app"        # the Running card of the board frames
_CW_CARD_PASS = "Run the redirect tests on main"                                       # a Passed card with 4 of 4 checks
_CW_CARD_VER = "Add tests for the redirect, including //evil.com"                      # the Verifying card


def _cw_reason():
    # the reason field of the app's dialog: a sunken box, no counter (the field stops at 200 characters)
    return ('<div class="fld2"><span style="color:var(--t3)">Reason (optional)</span>'
            '<span class="inp" style="font-family:var(--sans);height:40px;white-space:normal;color:var(--t3)"></span></div>')


def _cw_dialog(title, name, body, confirm, red, left, top, width=372):
    return ('<div style="position:absolute;left:%dpx;top:%dpx;z-index:40;width:%dpx"><div class="cwdlg"><h4>%s</h4>'
            '<p style="color:var(--t1);font-weight:500;overflow-wrap:anywhere">%s</p><p>%s</p>%s'
            '<div class="ra"><span class="ghost">Not now</span><span class="btn%s">%s</span></div></div></div>'
            % (left, top, width, title, name, body, _cw_reason(), " cwbtnred" if red else "", confirm))


_CW_CANCEL_DLG = _cw_dialog("Cancel this task?", _CW_CARD_RUN, "Its worker is stopped and the task ends as cancelled.", "Cancel task", True, 501, 150)
_CW_RERUN_DLG = _cw_dialog("Re-run this task’s checks?", _CW_CARD_PASS, "This runs the checks again on this computer and can take up to 30 minutes.", "Re-run checks", False, 190, 395)

# A1: crew-card-cancel
_CCC_OLD = re.search(r'<div style="position:absolute;left:501px;top:150px;z-index:40;width:340px"><div class="cwdlg">.*?</div></div></div>', _tb_get("crew-card-cancel", "s"), re.S).group(0)
_cw_sub("crew-card-cancel", _CCC_OLD, _CW_CANCEL_DLG)
_tb_put("crew-card-cancel", "d", "Cancel asks for a confirm. The dialog says what happens in the service’s own words: the worker is stopped and the task ends as cancelled. A reason is optional, up to 200 characters, and no request is sent before "
        "“Cancel task”; “Not now” closes it. The confirming button is red, the shared destructive pattern; no other element is. The old confirm text about the branch and the waiting task is gone: the app does not say it.")
_CW_RUN_CARD_OPEN = '<div class="cwcard "><div class="k" style="flex-wrap:wrap"><b>implement</b><span>updated now</span></div><div class="t">' + _CW_CARD_RUN + '</div>'
_cw_sub("crew-card-cancel", _CW_RUN_CARD_OPEN, _CW_RUN_CARD_OPEN.replace('class="cwcard "', 'class="cwcard csel"'))
_cwl("A1", "crew-card-cancel")


def _cw_status(html, bad=False, dismiss=True, pad="0"):
    color = "var(--red)" if bad else "var(--t2)"
    link = '<span style="text-decoration:underline;text-underline-offset:2px;color:var(--t2)">Dismiss</span>' if dismiss else ""
    return ('<div role="%s" style="display:flex;flex-wrap:wrap;align-items:center;gap:4px 10px;font-size:12px;line-height:1.4;color:%s;overflow-wrap:anywhere;padding:%s">%s%s</div>'
            % ("alert" if bad else "status", color, pad, html, link))


_CW_EXPANDED = _tb_get("crew-board-expanded", "s")


def _cw_card_span(s, title):
    """(start, end) of the card whose title is `title`"""
    for a, b in _tb_cards(s):
        if '<div class="t">' + title + '</div>' in s[a:b]:
            return a, b
    raise AssertionError("no card " + title)


def _cw_card_add(s, title, extra):
    a, b = _cw_card_span(s, title)
    return s[:b - len("</div>")] + extra + s[b - len("</div>"):]


def _cw_zoom(name, state, status_html, cancel_on, rerun_on, why_off=None):
    """the Flow zoom header of FlowZoom.tsx: All tasks, the name, Round 1, the state, Cancel and Re-run checks (off with the reason as a tooltip), the status line under it"""
    def btn(label, on):
        if on:
            return '<span class="ghost" role="button" style="height:26px;padding:0 10px;color:var(--t1)">%s</span>' % label
        t = (' title="%s"' % why_off) if why_off else ""
        return '<span class="ghost" role="button" aria-disabled="true"%s style="height:26px;padding:0 10px;color:var(--t3)">%s</span>' % (t, label)
    return ('<div style="margin:0 16px 16px;border-radius:12px;box-shadow:0 0 0 1px var(--line2);background:var(--main);flex:none">'
            '<div style="padding:10px 14px 0;font-size:11.5px;color:var(--t3)">Flow zoom of the same task</div>'
            '<div style="padding:8px 14px 0;display:flex;flex-wrap:wrap;gap:8px;align-items:center"><span class="ghost" style="height:26px;padding:0 10px">All tasks</span>'
            '<b style="font-weight:500;color:var(--t1);font-size:15px">%s</b><span class="fbadge">Round 1</span><span class="fbadge">%s</span>'
            '<span class="end" style="margin-left:auto;display:flex;gap:8px">%s%s</span></div>'
            '<div style="padding:8px 14px 12px">%s</div></div>' % (name, state, btn("Cancel", cancel_on), btn("Re-run checks", rerun_on), status_html))


def _cw_state_frame(card_title, card_status, zoom, move_to_stopped=False, height=960):
    s = _CW_EXPANDED
    if move_to_stopped:
        # the cancelled card leaves Running and joins Stopped · Cancelled (the screens read again after the answer); the status stays on it
        a, b = _cw_card_span(s, card_title)
        card = s[a:b]
        s = s[:a] + s[b:]
        run_n = '<span class="st info"><i class="spin" aria-label="Working"></i>Running</span><span class="n">1</span>'
        assert s.count(run_n) == 1
        s = s.replace(run_n, run_n.replace('>1<', '>0<'))
        assert s.count('Stopped · Cancelled</span><span class="n">2</span>') == 1
        s = s.replace('Stopped · Cancelled</span><span class="n">2</span>', 'Stopped · Cancelled</span><span class="n">3</span>')
        m = s.rfind("</main>")
        assert s[m - 24:m] == "</div>" * 4, s[m - 60:m]          # cwcards, cwcol, cwboard, cwpg
        s = s[:m - 24] + card + s[m - 24:]
        card_title = card_title                                      # the status goes on the moved card
    s = _cw_card_add(s, card_title, card_status)
    s = s.replace('<div class="app uni has-side collapsed">', '<div class="app uni has-side collapsed" style="height:%dpx">' % height, 1)
    m = s.rfind("</main>")
    assert s[m - 6:m] == "</div>"
    return s[:m - 6] + zoom + s[m - 6:]



_CW_RUNNING_COPY = "Cancelling…"
_CW_RERUN_COPY = "Re-running the checks. This can take up to 30 minutes."
_CW_ZOOM_RUN = _CW_CARD_RUN
_CW_WAIT = "Waiting for the answer"

# the frames go after crew-card-cancel (cancel) and report-rerun's neighbour in the same group: Crew writes sit together after crew-card-cancel
_CW_AFTER = "crew-card-cancel"

# A2: crew-rerun-confirm: the board with the Passed column open, the dialog over the card it belongs to
_s = _CW_EXPANDED
_s = _s.replace('<div class="app uni has-side collapsed">', '<div class="app uni has-side collapsed" style="height:760px">', 1)
_m = _s.rfind("</main>")
_s = _s[:_m - 6] + _CW_RERUN_DLG + _s[_m - 6:]
_s = _s.replace('<div class="cwcard "><div class="k" style="flex-wrap:wrap"><b>test</b><span>updated 31m ago</span></div>', '<div class="cwcard csel"><div class="k" style="flex-wrap:wrap"><b>test</b><span>updated 31m ago</span></div>', 1)
assert 'cwcard csel' in _s
_cw_add_after(_CW_AFTER, "crew-rerun-confirm", "Re-run a task’s checks",
              "Re-run checks asks for a confirm, on this computer, because the checks can take up to 30 minutes. The dialog names the task, says what happens in the service’s own words and takes an optional reason of up to 200 characters; "
              "no request is sent before “Re-run checks”, and “Not now” closes it. The button is the primary one, not red: no worker is stopped and no data is deleted. The task is selected on the board.", _s)

# A3: the busy states, on the card and in the Flow zoom
_BUSY_CANCEL = _cw_status(_CW_RUNNING_COPY, dismiss=False, pad="2px 0 0")
_cw_add_after("crew-rerun-confirm", "crew-cancel-busy", "Cancelling a task",
              "While the cancel is on its way the card and the Flow zoom both say “Cancelling…”. Cancel and Re-run checks are off on that task, so a second press sends no request; the zoom gives “Waiting for the answer” as the reason. "
              "There is no progress bar: the service answers once.",
              _cw_state_frame(_CW_CARD_RUN, _BUSY_CANCEL, _cw_zoom(_CW_CARD_RUN, "running", _cw_status(_CW_RUNNING_COPY, dismiss=False), False, False, _CW_WAIT), height=830))
_BUSY_RERUN = _cw_status(_CW_RERUN_COPY, dismiss=False, pad="2px 0 0")
_cw_add_after("crew-cancel-busy", "crew-rerun-busy", "Re-running a task’s checks",
              "A re-run can take up to 30 minutes, so the card and the Flow zoom say so for as long as it runs: “Re-running the checks. This can take up to 30 minutes.” No timeout, retry or polling is added. "
              "While it runs, no other task can start a re-run on this computer (the service allows one at a time), and the task’s own Cancel and Re-run checks are off.",
              _cw_state_frame(_CW_CARD_PASS, _BUSY_RERUN, _cw_zoom(_CW_CARD_PASS, "passed", _cw_status(_CW_RERUN_COPY, dismiss=False), False, False, _CW_WAIT), height=830))

# A4: the answers
_cw_add_after("crew-rerun-busy", "crew-cancel-done", "A task cancelled",
              "The answer is one plain line. “Cancelled.” says the service stopped the worker and ended the task; “Already cancelled.” says it had ended as cancelled before this press. The card moves to Stopped · Cancelled and "
              "the line stays until Dismiss. The two lines are shown on the two screens to draw both: either screen can show either. Red is not used: no write failed.",
              _cw_state_frame(_CW_CARD_RUN, _cw_status("Cancelled.", pad="2px 0 0"), _cw_zoom(_CW_CARD_RUN, "cancelled", _cw_status("Already cancelled."), False, False, "This task has ended"), move_to_stopped=True, height=830))
_RERUN_LINE = "Checks: 3 of 4 ran · 2 passed · 1 refused · 1 skipped · verdict fail"
_RERUN_REFUSED = "Refused: lint-web"
_CW_RESULT_FIX = lambda f: f.replace("2 of 3 checks", "3 of 4 checks", 1).replace('<i style="width:66%"></i>', '<i style="width:75%"></i>', 1)
_cw_add_after("crew-cancel-done", "crew-rerun-result", "A re-run’s result",
              "After a re-run the line gives counts and the verdict, and no other text: how many checks ran, passed, were refused and were skipped, and the verdict (pass, fail, or no verdict). A refused check is named by its id; no "
              "check text, command or output is in the answer. The count of refused and skipped checks is left out when it is zero. The line stays until Dismiss.",
              _CW_RESULT_FIX(_cw_state_frame(_CW_CARD_VER, _cw_status('<span>' + _RERUN_LINE + '</span><span>' + _RERUN_REFUSED + '</span>', pad="2px 0 0"),
                              _cw_zoom(_CW_CARD_VER, "verifying", _cw_status('<span>' + _RERUN_LINE + '</span><span>' + _RERUN_REFUSED + '</span>'), True, False, "Re-run checks is for a task that passed"), height=830)))

# A5: refusals
_cw_add_after("crew-rerun-result", "crew-write-refused", "A write the service refused",
              "A refused write shows the service’s own plain message in red, with Dismiss, and no retry is made. Four cases: the task has ended; the engine is unavailable; another re-run is running on this computer; and a cancel "
              "that reached the service but could not stop the worker (a 502), where the service’s message says whether the task is cancelled (“The task is cancelled, but its worker could not be stopped.”) or not (“The task was not cancelled.”). "
              "The app does not add a word about the task’s state of its own.",
              _cw_state_frame(_CW_CARD_RUN,
                              _cw_status("This task has already ended.", bad=True, pad="2px 0 0"),
                              _cw_zoom(_CW_CARD_RUN, "running",
                                       '<div style="font-size:11.5px;color:var(--t3);padding-bottom:6px">The service’s own message, one case per line</div>' +
                                       _cw_status("Another re-run is running on this computer.", bad=True) +
                                       '<div style="height:6px"></div>' + _cw_status("The engine for this task is not available.", bad=True) +
                                       '<div style="height:6px"></div>' + _cw_status("The task was not cancelled. Its worker could not be stopped.", bad=True) +
                                       '<div style="height:6px"></div>' + _cw_status("The task is cancelled, but its worker could not be stopped.", bad=True),
                                       True, False, "Re-run checks is for a task that passed"), height=900))

# A6: another computer
_REMOTE = "Not available from another computer"


def _cw_remote_card_menu():
    it = ('<div class="it off"><div><b>%s</b> <small>%s</small></div></div>')
    return ('<div style="position:absolute;left:343px;top:312px;z-index:40;width:290px"><div class="cwmenu" role="menu" aria-label="Task actions">'
            + it % ("Cancel", _REMOTE) + it % ("Re-run checks", _REMOTE)
            + '<div class="it off"><div><b>Reassign engine</b> <span class="cwpv">After the beta</span></div></div>'
            + '<div class="it off"><div><b>Message into a lane</b> <span class="cwpv">After the beta</span></div></div>'
            + '<div class="it off"><div><b>Add reviewer lane</b> <span class="cwpv">After the beta</span></div></div>'
            + '<div class="it off"><div><b>Propose a check</b> <span class="cwpv">After the beta</span></div></div></div></div>')


_rm = _cw_state_frame(_CW_CARD_RUN, "", _cw_zoom(_CW_CARD_RUN, "running", _cw_status(_REMOTE, dismiss=False), False, False, _REMOTE), height=830)
_rm = _rm.replace(_CW_RUN_CARD_OPEN, _CW_RUN_CARD_OPEN.replace('class="cwcard "', 'class="cwcard csel"'), 1)
assert "cwcard csel" in _rm
_m = _rm.rfind("</main>")
_rm = _rm[:_m - 6] + _cw_remote_card_menu() + _rm[_m - 6:]
_cw_add_after("crew-write-refused", "crew-write-remote", "Cancel and Re-run from another computer",
              "When the window is open from another computer (a remote window), Cancel and Re-run checks are off: in the card menu they read “Not available from another computer” and in the Flow zoom the two buttons are disabled with the same "
              "words as the tooltip and as a line under them. No request is sent and none is retried. The other menu items are After the beta, as everywhere.", _rm)
_cwl("A2", "crew-rerun-confirm")
_cwl("A3", "crew-cancel-busy", "crew-rerun-busy")
_cwl("A4", "crew-cancel-done", "crew-rerun-result")
_cwl("A5", "crew-write-refused")
_cwl("A6", "crew-write-remote")


# ============================================================ B1. Map nodes: the brief outcome instead of the step text
_CW_OUT_IMPL = "Use next in the auth redirect when it points inside the app"
_CW_OUT_TEST = "Add tests for the redirect, including //evil.com"
_CW_OUT_RES = "Which target wins when both next and returnTo are set?"
_CW_OUT_SESS = "Rename returnTo to next in the session code"
_CW_PLN = '<span class="cwpv">Planned</span>'
_CW_PLN_TIP = '<span class="cwpv" style="height:16px" title="Planned: no Map route reports per-worker tokens yet">Planned</span>'

# step text that becomes the node's brief outcome (workers)
_CW_STEP_OUTCOME = {
    "Editing auth/redirect.ts": _CW_OUT_IMPL,
    "Running check 3 of 3: npm test auth": _CW_OUT_TEST,
    "Running check 3 of 3": _CW_OUT_TEST,
    "Reading auth/redirect.ts and callers": _CW_OUT_RES,
    "Editing auth/session.ts": _CW_OUT_SESS,
}
# step text with no brief behind it (the lead, subagents, wait states): the line is removed
_CW_STEP_DROP = {
    "Waiting on 2 workers; reading the redirect tests report", "Waiting on 2 workers", "Waiting on 1 worker", "Waiting on 4 workers", "Waiting on its subagents",
    "Reading 12 files in auth/", "npm test auth: 48 passed", "Writing tests for next=//evil.com", "Splitting the work in 3", "Reading auth/ (12 files)",
    "grep next= : 9 hits", "Reading routes/login.ts",
}
_CW_NODE_RE = re.compile(r'<div class="cwn ')


def _cw_nodes(s):
    out, pos = [], 0
    while True:
        m = _CW_NODE_RE.search(s, pos)
        if not m:
            return out
        e = _tb_div_end(s, m.start())
        out.append((m.start(), e))
        pos = e


def _cw_tokens_line(node):
    """the model line "Sonnet 5.5 · Medium · 4m 12s · 38k tokens" keeps everything but the tokens; the tokens move to their own line with a Planned pill"""
    pat = re.compile(r'(<div class="mdl2"[^>]*>)(.*?)</div>', re.S)
    m = pat.search(node)
    if not m:
        return node, False
    inner = m.group(2)
    t = re.search(r' · ((?:\d+(?:\.\d+)?k?|0) tokens)(?=</span>|$)', inner)
    if not t:
        return node, False
    inner2 = inner[:t.start()] + inner[t.end(1):]
    new = m.group(1) + inner2 + '</div><div class="mdl2">' + t.group(1) + _CW_PLN_TIP + '</div>'
    return node[:m.start()] + new + node[m.end():], True


def _cw_node_fix(node):
    """one node: step text to outcome (workers) or removed; tokens Planned"""
    changed = False
    stp = re.search(r'<div class="stp"(?P<a>[^>]*)>(?P<t>.*?)</div>', node, re.S)
    if stp:
        text = _CW_TXT(stp.group("t"))
        if text in _CW_STEP_OUTCOME:
            node = node[:stp.start()] + '<div class="stp" title="' + _CW_STEP_OUTCOME[text] + '">' + _CW_STEP_OUTCOME[text] + '</div>' + node[stp.end():]
            node = re.sub(r'<div class="why">Brief:[^<]*</div>', '', node)
            changed = True
        elif text in _CW_STEP_DROP:
            node = node[:stp.start()] + node[stp.end():]
            changed = True
    node, tk = _cw_tokens_line(node)
    if tk:
        # the tokens line is one row more in a node whose height is fixed at 130 px: tighter rows, and room for a node that also has a reason and a consequence line
        m = re.match(r'<div class="cwn (klead|kworker)[^"]*" style="([^"]*)"', node)
        if m:
            extra = ";gap:4px;padding-top:8px;padding-bottom:8px"
            if len(re.findall(r'<div class="(?:stp|why)"', node)) >= 2:
                extra = ";gap:3px;padding-top:6px;padding-bottom:6px"      # six rows still fit the 130 px
            node = node[:m.start(2)] + m.group(2) + extra + node[m.end(2):]
    return node, changed or tk


def _cw_map_frames():
    return [r[1] for r in SECTIONS if 'class="cwn ' in r[4]]


_CW_MAP_IDS = _cw_map_frames()
assert len(_CW_MAP_IDS) == 37, len(_CW_MAP_IDS)
for _id in _CW_MAP_IDS:
    _s = _tb_get(_id, "s")
    _out, _pos, _ch = "", 0, False
    for _a, _b in _cw_nodes(_s):
        _n, _c = _cw_node_fix(_s[_a:_b])
        _out += _s[_pos:_a] + _n
        _pos = _b
        _ch = _ch or _c
    _out += _s[_pos:]
    if _ch:
        _tb_put(_id, "s", _out)
        _cwl("B1", _id)


# ---- Claude only: a Codex collab agent is not drawn; Codex says "Subagents not reported" like the other engines that do not report
_CW_COLLAB_NODE = ('<div class="cwn ksub" style="left:596px;top:178px"><div class="h"><b>Collab agent · writer</b><span class="st info"><i class="spin" aria-label="Working"></i>Running</span></div>'
                   '<div class="mdl2">GPT-5.5 · 1m 05s</div><div class="mdl2">11k tokens' + _CW_PLN_TIP + '</div></div>')
_CW_CODEX_NR = ('<div class="cwn ksub cnr" style="left:596px;top:178px;width:236px"><div class="h"><b>Codex subagents</b></div><div class="stp" style="color:var(--t2)">Subagents not reported</div>'
                '<div class="why">Not an empty tree: not reported.</div></div>')
_CW_COLLAB_ROW = re.compile(re.escape('<div class="ind"><div class="cwrow"><div class="cwl"><span style="width:16px"></span><div><b>writer</b> <span style="color:var(--t3)">Collab agent</span><small>')
                            + r'[^<]*' + re.escape('</small></div></div><span class="st info"><i class="spin" aria-label="Working"></i>Running</span></div></div>'))
_CW_NR_ROW = '<div class="ind"><div class="cwrow" style="color:var(--t3);padding-left:30px">Subagents not reported</div></div>'

for _id in _CW_MAP_IDS:
    _s = _tb_get(_id, "s")
    if _CW_COLLAB_NODE in _s:
        _tb_put(_id, "s", _s.replace(_CW_COLLAB_NODE, _CW_CODEX_NR))
        _cwl("B1-claude-only", _id)
for _id in ("crew-panel-map", "crew-panel-narrow", "crew-map-narrow-panel"):
    _s = _tb_get(_id, "s")
    assert len(_CW_COLLAB_ROW.findall(_s)) == 1, _id
    _tb_put(_id, "s", _CW_COLLAB_ROW.sub(_CW_NR_ROW, _s))
    _cwl("B1-claude-only", _id)

# crew-map-selected: the Codex node and its details
_cw_sub("crew-map-selected", '<div class="why">1 subagent: writer</div>', '<div class="why">Subagents not reported</div>')
_cw_sub("crew-map-selected", '<div class="dh2">Subagents (1)</div><div class="msg"><small>Collab agent · writer · running</small>Writing tests for next=//evil.com</div>',
        '<div class="dh2">Subagents</div><div class="msg"><small>Subagents not reported</small>Codex does not report its subagents, so none are drawn.</div>')
_cwl("B1-claude-only", "crew-map-selected")

# ---- the rows of the list forms of the map (panel, narrow panel, narrow window, many)
_CW_LIST_OUT = {
    "Editing auth/redirect.ts": _CW_OUT_IMPL, "Running check 3 of 3": _CW_OUT_TEST, "Reading auth/redirect.ts and callers": _CW_OUT_RES,
    "Editing auth/session.ts": _CW_OUT_SESS, "Writing tests for the redirect": "Add tests for the redirect", "Reading callers": "List every caller of redirect()",
    "Renamed 14 test files": "Rename the test files to the new name", "Updated 3 snapshots": "Update the snapshots for the new name",
}
_CW_LIST_DROP = {"Waiting on 2 workers", "Reading 12 files in auth/", "npm test auth: 48 passed", "Writing tests for next=//evil.com", "Reading 12 files", "npm test auth", "Waiting for a free engine"}


def _cw_list_fix(s):
    def one(m):
        body = m.group(1)
        text = _CW_TXT(body)
        tail = ""
        if " · " in text and text.endswith("unread"):
            text, tail = text.rsplit(" · ", 1)
            tail = ' · <span class="ur">' + tail + '</span>'
        if text in _CW_LIST_OUT:
            return "<small>" + _CW_LIST_OUT[text] + tail + "</small>"
        if text in _CW_LIST_DROP:
            return ""
        return m.group(0)
    return re.sub(r"<small>(.*?)</small>", one, s, flags=re.S)


for _id in ("crew-panel-map", "crew-panel-narrow", "crew-map-narrow-panel", "crew-map-narrow-window", "crew-map-many"):
    _s = _tb_get(_id, "s")
    _n = _cw_list_fix(_s)
    assert _n != _s, _id
    _tb_put(_id, "s", _n)
    _cwl("B1", _id)

# ---- the rest of the step texts on nodes: wait states and activity that have no source
_cw_sub("crew-node-stuck", "No engine event for 15 minutes since: running npm test", "No engine event for 15 minutes")
_cwl("B1", "crew-node-stuck")
for _id in ("join-joined", "join-revoke"):
    _cw_sub(_id, "Just joined: reading its brief", "Just joined")
    _cwl("B1", _id)
for _id in ("levels-map", "levels-l0-selfreported"):
    _s = _tb_get(_id, "s")
    if '<div class="stp">Waiting for its next call to Crew</div>' in _s:
        _tb_put(_id, "s", _s.replace('<div class="stp">Waiting for its next call to Crew</div>', ""))
        _cwl("B1", _id)


# ---- crew-map-selected: the details panel
_cw_sub("crew-map-selected", '<span style="color:var(--t3);font-size:12px">GPT-5.5 · Medium · 6m 40s · 52k tokens</span>',
        '<span style="color:var(--t3);font-size:12px">GPT-5.5 · Medium · 6m 40s · 52k tokens' + _CW_PLN_TIP + '</span>')
_cw_sub("crew-map-selected", '<span>Doing now</span><b>Running check 3 of 3: npm test auth</b><span>Why</span><b>Brief: add tests for the redirect, then prove them</b>',
        '<span>Outcome</span><b>' + _CW_OUT_TEST + '</b>')
_cw_sub("crew-map-selected", '<small>Claude Code → Codex · board fact · live</small>The redirect rule is “inside the app”: use it for the cases.',
        '<small>14:09 · Claude Code → Codex · a fact · live</small>')
_cw_sub("crew-map-selected", '<span class="btn">Open thread</span>',
        '<span class="ghost" role="button" aria-disabled="true" style="color:var(--t3)">Open thread<span class="cwpv">After the beta</span></span>')
_cw_desc_sub("crew-map-selected", "what it is doing and why, why this engine, branch, worktree, lease, who started it, checks, unread messages and its subagents.",
             "its outcome (the brief’s), why this engine, branch, worktree, lease, who started it, checks, unread messages and its subagents. A message is one line: the time, who sent it, who it went to, its kind (here a fact) and how it was delivered; its text is not shown. Codex does not report its subagents, so none are drawn. Per-worker tokens are Planned.")
_cw_desc_sub("crew-map-selected", "Reassign engine is After the beta, and Cancel reads “Available when the write route ships”; both are in the ⋯ menu.",
             "Open thread is After the beta. Reassign engine is After the beta, and Cancel reads “Available when the write route ships”; both are in the ⋯ menu.")
_cwl("B1", "crew-map-selected")
_cwl("B3", "crew-map-selected")
_cwl("B7", "crew-map-selected")

# ---- crew-map-deep: depth 1
_s = _tb_get("crew-map-deep", "s")
_a = _s.index('<svg class="cwed"')
_b = _s.index('<div class="cwn ksub" style="left:560px;top:70px;width:230px">')
_c = _s.index('<div class="cwn ksub cghost"')
_svg_end = _s.index("</svg>", _a) + len("</svg>")
_lead_worker = _s[_svg_end:_b]
_subs = re.findall(r'<div class="cwn ksub" style="left:\d+px;top:\d+px;width:230px">.*?</div></div>', _s[_b:_c], re.S)
assert len(_subs) == 4, len(_subs)
_new_subs, _edges = "", ""
for _i, _sn in enumerate(_subs):
    _top = 12 + _i * 82
    _new_subs += re.sub(r'left:\d+px;top:\d+px', 'left:560px;top:%dpx' % _top, _sn, count=1)
    _edges += '<path d="M554,186 H557 V%d H560" class=""/>' % (_top + 37)
_ghost = re.sub(r'left:560px;top:398px', 'left:560px;top:%dpx' % (12 + 4 * 82), _s[_c:_s.index("</div></div>", _c) + len("</div></div>")], count=1)
_tail = _s[_s.index("</div></div>", _c) + len("</div></div>"):]
_edges = '<path d="M232,186 H261 V186 H290" class=""/>' + _edges
_s = _s[:_a] + '<svg class="cwed" width="900" height="540" aria-hidden="true">' + _edges + "</svg>" + _lead_worker + _new_subs + _ghost + _tail
_tb_put("crew-map-deep", "s", _s)
_tb_put("crew-map-deep", "t", "Crew map, many subagents")
_tb_put("crew-map-deep", "d", "A worker lists the subagents it started itself, one level and no deeper: the map draws Claude’s own subagents (Task agents), and not a subagent’s own subagents. Past about eight rows the rest collapse into "
        "“+N more subagents · Show all”. A collapsed list keeps its worst state: a failed subagent is visible at the top of a collapsed list. Subagents show their engine’s own name, model, state and elapsed time; per-worker tokens are Planned.")
_cwl("B1", "crew-map-deep")


# ---- no Blocked node state (no wait state exists; a lease conflict is a refused start)
# crew-node-states: the Blocked cell goes
_s = _tb_get("crew-node-states", "s")
_cell = '<div><div class="cwcap" style="padding:0 0 6px;color:var(--t2)">Blocked</div>'
assert _s.count(_cell) == 1
_a = _s.index(_cell)
_b = _tb_div_end(_s, _a)
_tb_put("crew-node-states", "s", _s[:_a] + _s[_b:])
_cw_desc_sub("crew-node-states", "Quiet (no engine event for 5 minutes) and Blocked are quiet ink, not amber, because nothing is asked of the person yet", "Quiet (no engine event for 5 minutes) is quiet ink, not amber, because no action is asked of the person yet")
_cwl("B1-blocked", "crew-node-states")

# crew-map-problems: the blocked worker (and the edge and the label that went with it) is not drawn; a lease conflict is a refused start
_s = _tb_get("crew-map-problems", "s")
_nodes = _cw_nodes(_s)
_drop = [(a, b) for a, b in _nodes if ('left:290px;top:320px' in _s[a:a + 120]) or ('left:596px;top:320px' in _s[a:a + 120])]
assert len(_drop) == 2, len(_drop)
for _a, _b in sorted(_drop, reverse=True):
    _s = _s[:_a] + _s[_b:]
for _old in ('<path d="M232,250 H261 V385 H290" class=""/>', '<span class="cwlab " style="left:322px;top:136px"><b>OpenCode → Claude Code </b>waiting on its lease</span>'):
    assert _s.count(_old) == 1, _old
    _s = _s.replace(_old, "")
assert _s.count('<path d="M300,294 V320" class="m"/>') == 2
_s = _s.replace('<path d="M300,294 V320" class="m"/>', "", 2)
_tb_put("crew-map-problems", "s", _s)
_tb_put("crew-map-problems", "t", "Crew map, failed and quiet")
_tb_put("crew-map-problems", "d", "A failed worker and a quiet one (no engine event for 5 minutes). The banner says what to do about the failure. Quiet is quiet ink, not amber: no action is asked of the person yet. No node here is amber because no action is asked of "
        "the person except for the failure, which is red. A worker that cannot start because another holds the lease on its paths is not drawn as a waiting node: Crew refuses the start and says why (the lease frames). Reassign engine is After the beta.")
_cwl("B1-blocked", "crew-map-problems")

# lease-blocked: the node keeps its real state; the refusal is an event in the details, and the message is one line
_s = _tb_get("lease-blocked", "s")
assert _s.count('<span class="st neutral"><svg class="ic sm" aria-hidden="true"><use href="#i-lock"/></svg>Blocked</span>') == 1
_s = _s.replace('<span class="st neutral"><svg class="ic sm" aria-hidden="true"><use href="#i-lock"/></svg>Blocked</span>',
                '<span class="st info"><i class="spin" aria-label="Working"></i>Verifying</span>', 1)
_s = _s.replace('<span class="st neutral"><svg class="ic sm" aria-hidden="true"><use href="#i-lock"/></svg>Blocked by a lease</span>',
                '<span class="st neutral"><svg class="ic sm" aria-hidden="true"><use href="#i-lock"/></svg>Commit refused by a lease</span>', 1)
_s = _s.replace('<div class="dh2">Blocked on</div>', '<div class="dh2">Blocked on</div>')
_tb_put("lease-blocked", "s", _s)
_cw_sub("lease-blocked", "<span>Blocked on</span>", "<span>Refused on</span>")
_cw_sub("lease-blocked", '<small>Message · live</small>The commit was refused because of a lease. Ask for the lease, then commit again.',
        '<small>14:41 · Lead → Codex · a blocker · live</small>')
_tb_put("lease-blocked", "d", "Leases are enforced, not advisory. When a worker tries to commit a path leased to someone else, the pre-commit guard refuses and says why, in the terminal output the worker sees. The worker’s node keeps its state "
        "(Verifying here): a refused commit is an event, not a wait state, and no action is asked of the person. The lead’s message to the worker is one line (time, from, to, kind, how it was delivered); its text is not shown. "
        "A lease conflict at the start of a worker is a refused start, not a node state (lease-conflict).")
_cwl("B1-blocked", "lease-blocked")
_cwl("B3", "lease-blocked")
_s = _tb_get("crew-decisions", "s")
assert _s.count("May be stuck, Blocked, Stopped") == 1
_tb_put("crew-decisions", "s", _s.replace("May be stuck, Blocked, Stopped", "May be stuck, Stopped"))
_cwl("B1-blocked", "crew-decisions")

# ---- words around the map
_cw_desc_sub("crew-map", "state, the step in plain words, elapsed time, usage, branch, lease and unread messages. Claude and Codex report their subagents; OpenCode doesn’t, so it says so.",
             "state, the brief’s outcome (not a step), elapsed time, branch, lease and unread messages; per-worker tokens are Planned. The map draws Claude’s own subagents, one level deep; Codex and OpenCode don’t report theirs, so they say “Subagents not reported”.")
_cw_sub("crew-decisions", "<li>What it is doing now, in plain words, and why (its brief)</li>", "<li>The outcome of its brief</li>")
_cw_sub("crew-decisions", "<li>Elapsed time and usage</li>", "<li>Elapsed time; per-worker tokens are Planned</li>")
_cw_desc_sub("crew-map-acp", "ACP engines such as OpenCode don’t report subagents", "ACP engines such as OpenCode don’t report subagents (nor does Codex)")
_cwl("B1", "crew-map", "crew-decisions")

# ---- level chips on nodes: Planned (no source reports a level); join-revoked: the revoke is Planned (no route revokes a member)
_CW_LVL_PLN = '<span>Level chips (L0, L1, L2)<span class="cwpv" title="Planned: no source reports a member’s level yet">Planned</span></span>'
for _id in ("levels-map", "join-joined", "join-revoke", "join-revoked"):
    _s = _tb_get(_id, "s")
    assert _s.count('<div class="cwlegend">') == 1
    _a = _s.index('<div class="cwlegend">')
    _e = _tb_div_end(_s, _a)
    _s = _s[:_e - len("</div>")] + _CW_LVL_PLN + _s[_e - len("</div>"):]
    _tb_put(_id, "s", _s)
    _tb_put(_id, "d", _tb_get(_id, "d") + " The level chips (L0, L1, L2) on the nodes are Planned: no source reports a member’s level yet.")
    _cwl("B1-levels", _id)
_s = _tb_get("levels-l0-selfreported", "s")
_m = re.search(r'<span class="lvb l0"[^>]*>[^<]*</span>', _s[_s.index('class="cwdet'):] if 'class="cwdet' in _s else "")
assert _m, "levels-l0-selfreported details chip"
_off = _s.index('class="cwdet')
_s = _s[:_off + _m.end()] + '<span class="cwpv" title="Planned: no source reports a member’s level yet">Planned</span>' + _s[_off + _m.end():]
_tb_put("levels-l0-selfreported", "s", _s)
_tb_put("levels-l0-selfreported", "d", _tb_get("levels-l0-selfreported", "d") + " The level chips (L0, L1, L2) are Planned: no source reports a member’s level yet.")
_cwl("B1-levels", "levels-l0-selfreported")
_cw_sub("join-revoked", '<div class="stp">Revoked: no longer in the crew</div>', '<div class="stp">Revoked: no longer in the crew<span class="cwpv" title="Planned: no route revokes a member yet">Planned</span></div>')
_cw_desc_sub("join-revoked", "Reassign its task is After the beta.", "Reassign its task is After the beta. Revoking a member is Planned: no route revokes one yet.")
_cwl("B1-revoked", "join-revoked")


# ============================================================ B3. Lanes: a message is one line (time, from, to, kind, delivery) with a fixed label by kind; the text is not shown
_CW_KIND_OF = {"the brief": "a handoff", "add tests": "a handoff", "re-read a41c9e2": "a fact", "2 tests fail": "a blocker", "review the diff": "a handoff",
               "a question": "a question", "the answer": "an answer"}
_CW_KIND_NARROW = {"I changed auth/redirect.ts: re-read a41c9e2": "a fact", "Review the diff (read only)": "a handoff", "2 tests fail on //evil.com": "a blocker", "Question: next or returnTo?": "a question"}
_CW_LEGEND_NEW = "; “held” means it is kept until the receiver can take it; “failed” means it was not delivered"
_CW_LANES_LINE = (" Each message is one line: the time, who sent it, who it went to, its kind and how it was delivered (live, next turn, held or failed), with a fixed label by kind (a fact, a question, an answer, a handoff, a blocker). "
                  "The text of a message is not shown.")
for _id in ("lanes-main", "lanes-message", "lanes-acp"):
    _s = _tb_get(_id, "s")
    def _lmk(m):
        t = m.group(3)
        assert t in _CW_KIND_OF, (_id, t)
        return '%s%s · %s</span>' % (m.group(1), m.group(2), _CW_KIND_OF[t])
    _n = re.sub(r'(<span class="lmk[^"]*"[^>]*>)(<b>[^<]*</b>) · ([^<]*)</span>', _lmk, _s)
    assert _n != _s
    _tb_put(_id, "s", _n)
for _id in ("lanes-main", "lanes-message", "lanes-acp"):
    _cw_sub(_id, "“next turn” means it waits for the next turn</span>", "“next turn” means it waits for the next turn" + _CW_LEGEND_NEW + "</span>")
    _tb_put(_id, "d", _tb_get(_id, "d") + _CW_LANES_LINE)
    _cwl("B3", _id)

_s = _tb_get("lanes-narrow-panel", "s")
def _nar(m):
    t = m.group(2)
    assert t in _CW_KIND_NARROW, t
    return '%s%s</small>' % (m.group(1), _CW_KIND_NARROW[t])
_n = re.sub(r'(<small style="white-space:normal">)([^<]*)</small>', _nar, _s)
assert _n != _s
_tb_put("lanes-narrow-panel", "s", _n)
_cw_desc_sub("lanes-narrow-panel", "who to whom, how it arrived (live or next turn) and the text.", "who to whom, how it arrived (live, next turn, held or failed) and its kind, as a fixed label (a fact, a question, an answer, a handoff, a blocker). The text of a message is not shown.")
_cwl("B3", "lanes-narrow-panel")
_tb_put("lanes-many", "d", _tb_get("lanes-many", "d") + _CW_LANES_LINE)
_cwl("B3", "lanes-many")

# lanes-message: the message line, and the text marked Planned (the text itself is the point of this frame)
_PL = '<span class="cwpv" title="Planned: the beta shows no message text" style="margin-left:6px">Planned</span>'
_cw_sub("lanes-message", '<span class="rtag">Claude Code → Codex</span><span class="rtag">14:12</span>', '<span class="rtag">14:12</span><span class="rtag">Claude Code → Codex</span><span class="rtag">a fact</span>')
_cw_sub("lanes-message", '<div class="dh2">Text</div>', '<div class="dh2">Text' + _PL + '</div>')
_cw_sub("lanes-message", '<div class="dh2">What the receiver was told</div>', '<div class="dh2">What the receiver was told' + _PL + '</div>')
_tb_put("lanes-message", "d", _tb_get("lanes-message", "d").replace("and the exact text. The receiver is told", "and the exact text. The text itself is Planned: the beta shows a message as one line and no text. The receiver is told"))
assert "The text itself is Planned" in _tb_get("lanes-message", "d")
_cwl("B3", "lanes-message")


# ============================================================ B4. lane-rules and lane-locked: "added by a repository rule" and "locked" are Planned (no source)
_CW_RULE_PLN = '<span class="cwpv" title="Planned: no source reports a lane added by a repository rule, or locked, yet">Planned</span>'
_s = _tb_get("lane-rules", "s")
for _old, _new in (
        ('<span class="fbadge sep"><svg class="ic sm" aria-hidden="true"><use href="#i-lock"/></svg>Locked by a rule</span>',
         '<span class="fbadge sep"><svg class="ic sm" aria-hidden="true"><use href="#i-lock"/></svg>Locked by a rule</span>' + _CW_RULE_PLN),
        (' because this task changed auth/redirect.ts.</p>', ' because this task changed auth/redirect.ts.' + _CW_RULE_PLN + '</p>'),
        ('lane <span class="fbadge sep" style="height:18px"><svg class="ic sm" aria-hidden="true"><use href="#i-lock"/></svg>Locked</span>',
         'lane <span class="fbadge sep" style="height:18px"><svg class="ic sm" aria-hidden="true"><use href="#i-lock"/></svg>Locked</span>' + _CW_RULE_PLN)):
    assert _s.count(_old) == 1, _old[:80]
    _s = _s.replace(_old, _new)
_tb_put("lane-rules", "s", _s)
_tb_put("lane-rules", "d", _tb_get("lane-rules", "d") + " “Added by a repository rule” and “Locked” are Planned: no source reports which rule added a lane, or that it is locked, yet. The reviewer lanes keep their tier, the commit they read and the same-engine flag.")
_cw_sub("lane-locked", '<h6><svg class="ic sm" aria-hidden="true"><use href="#i-lock"/></svg>Security · locked by a rule</h6>',
        '<h6><svg class="ic sm" aria-hidden="true"><use href="#i-lock"/></svg>Security · locked by a rule' + _CW_RULE_PLN + '</h6>')
_tb_put("lane-locked", "d", _tb_get("lane-locked", "d") + " The rule behind a lane, and “locked”, are Planned: no source reports them yet. The reviewer lanes keep their tier, the commit they read and the same-engine flag.")
_cwl("B4", "lane-rules", "lane-locked")

# ============================================================ B5. finding words: Not checked yet, Unconfirmed; "Dropped" is gone
_NCY = '<span class="ffs u">Not checked yet</span>'
# lane-finding-states
_cw_sub("lane-finding-states", '<span class="ffs u">Unconfirmed</span><span>→</span><span class="ffs c">Confirmed · blocks</span><span>→ fix brief → next round →</span>',
        _NCY + '<span>→</span><span class="ffs u">Unconfirmed</span><span>or</span><span class="ffs c">Confirmed · blocks</span><span>→ fix brief → next round →</span>')
_cw_sub("lane-finding-states", '<span style="margin-left:16px">Unconfirmed → </span><span class="ffs d">Dropped</span>', "")
_RW = 'grid-template-columns:170px minmax(0,1fr) 70px 250px;min-height:40px'
_row = lambda chip, mean, blocks, how: '<div class="r" style="%s">%s<span>%s</span><b>%s</b><span style="color:var(--t3)">%s</span></div>' % (_RW, chip, mean, blocks, how)
_OLD1 = _row('<span class="ffs u">Unconfirmed</span>', "Reported by a lane. Shown, not counted.", "No", "A reviewer reports it")
_OLD3 = _row('<span class="ffs d">Dropped</span>', "The check ruled it out. Kept in the list, struck through.", "No", "The Finding check cannot reproduce it")
_OLD2 = _row('<span class="ffs c">Confirmed · blocks</span>', "A separate check reproduced it (code repro or an independent second run).", "Yes", "The Finding check confirms it")
_cw_sub("lane-finding-states", _OLD1 + _OLD2 + _OLD3,
        _row(_NCY, "Reported by a lane; the Finding check has not run on it yet. Shown, not counted.", "No", "A reviewer reports it")
        + _row('<span class="ffs u">Unconfirmed</span>', "The Finding check ran and could not confirm it. Shown, not counted.", "No", "No repro and no independent second run")
        + _OLD2)
_cw_desc_sub("lane-finding-states", "Unconfirmed findings are visible but never count; dropped ones stay in the list, struck through, so nothing a reviewer said disappears.",
             "Findings that are not checked yet or unconfirmed are visible but do not count, so what a reviewer said stays in the list.")
_cwl("B5", "lane-finding-states")

# lane-anatomy
_cw_sub("lane-anatomy", '<div class="ffd dim"><div class="t"><span class="fsev">info</span><b>Mentions returnTo, which was removed</b><span class="ffs d">Dropped</span></div>',
        '<div class="ffd "><div class="t"><span class="fsev">info</span><b>Mentions returnTo, which was removed</b>' + _NCY + '</div>')
_cw_sub("lane-anatomy", "The confirmed finding blocks the gate. The unconfirmed one is shown, not counted. The dropped one was ruled out by the Finding check.",
        "The confirmed finding blocks the gate. The unconfirmed one and the one not checked yet are shown, not counted.")
_cw_sub("lane-anatomy", "Confirmed by a code repro: exit 1 on a41c9e2", "Confirmed by Tests (auth) · failed, on a41c9e2")
_cwl("B5", "lane-anatomy")
_cwl("B6", "lane-anatomy")

# flow-artifacts: the findings popover
_cw_sub("flow-artifacts", '<span>Confirmed</span><b>0 (these block)</b><span>Unconfirmed</span><b>1 · Docs · low</b><span>Dropped</span><b>0</b>',
        '<span>Confirmed</span><b>0 (these block)</b><span>Unconfirmed</span><b>0</b><span>Not checked yet</span><b>1 · Docs · low</b>')
_cwl("B5", "flow-artifacts")

# report-advisory
_cw_sub("report-advisory", '<span class="ffs d">Dropped</span>', _NCY)
_cw_sub("report-advisory", '<div class="ffd "><div class="t"><span class="fsev">low</span><b>The example still shows returnTo</b>', '<div class="ffd "><div class="t"><span class="fsev">low</span><b>The example still shows returnTo</b>')
_cwl("B5", "report-advisory")

# trust-reviewers: the Finding check leaves a finding unconfirmed, it does not drop it
_cw_sub("trust-reviewers", '<div class="h">Dropped</div>', '<div class="h">Unconfirmed</div>')
_cw_sub("trust-reviewers", "<small>dropped by the Finding check</small>", "<small>left unconfirmed by the Finding check</small>")
_cw_sub("trust-reviewers", "<small>dropped</small>", "<small>unconfirmed</small>")
_cw_sub("trust-reviewers", "A reviewer whose findings are often dropped is asked", "A reviewer whose findings are often unconfirmed is asked")
_cw_desc_sub("trust-reviewers", "how many the Finding check dropped, with the sample", "how many the Finding check left unconfirmed, with the sample")
_cwl("B5", "trust-reviewers")

# the lane tiles and chips of a finding that no Finding check has run on yet (the Finding check stage is Waiting)
_CW_NCY_FRAMES = ("flow-task", "flow-artifact-diff", "flow-running", "flow-narrow-panel", "flow-narrow-window", "flow-artifact-pruned", "lane-add", "lane-locked", "fork-menu", "fork-offline")
for _id in _CW_NCY_FRAMES:
    _s = _tb_get(_id, "s")
    _n = _s.replace(">1 unconfirmed<", ">1 not checked yet<")
    assert _n != _s, _id
    # a lane tile is 93 px wide: the chip wraps to two lines (neutral, not the green ok of a finished lane) and the tile is 16 px taller
    _chip = '<span class="st ok"><i class="sd"></i>1 not checked yet</span>'
    if _chip in _n:
        _n = _n.replace(_chip, '<span class="st neutral" style="white-space:normal;height:auto;line-height:1.15;padding:2px 6px;font-size:10px;max-width:82px;box-sizing:border-box">1 not checked yet</span>')
        _n = re.sub(r'(<div class="fln " style="left:\d+px;top:\d+px;)height:80px("><b>Docs</b>(?:(?!</div>).)*?not checked yet)', r'\1height:84px\2', _n)
    _tb_put(_id, "s", _n)
    _cwl("B5", _id)
_cw_sub("flow-narrow-window", '<span class="fbadge">unconfirmed</span>', '<span class="fbadge">Not checked yet</span>')
_cw_sub("flow-running", '<span class="ffs u">Unconfirmed</span></div><span class="pa">auth/redirect.ts:42</span>', _NCY + '</div><span class="pa">auth/redirect.ts:42</span>')
_cw_desc_sub("flow-running", "Findings found while it runs are shown as unconfirmed and do not move the gate.", "Findings found while it runs are shown as not checked yet and do not move the gate.")
_cwl("B5", "flow-narrow-window", "flow-running")

# B6: the repro behind a confirmed finding is the check's name and result
_cw_sub("lane-finding", "<b>A code repro (Finding check), exit 1, 0.8 s</b>", "<b>Tests (auth) · failed, run by the Finding check</b>")
_cw_sub("lane-finding", "“Mark as not a problem” is yours to use; it drops the finding and records that you did.", "“Mark as not a problem” is yours to use; it takes the finding off the gate and records that you did.")
_cw_sub("lane-security", "Run by the Finding check on a41c9e2 · exit 1 · 0.8 s", "Run by the Finding check on a41c9e2 · Repro (login) · failed")
_cw_sub("flow-gates", "A finding was reproduced with a test that fails (exit 1) on a41c9e2.", "A finding was reproduced by a check on a41c9e2: Tests (auth) · failed.")
_cwl("B6", "lane-finding", "lane-security", "flow-gates")
_cwl("B5", "lane-finding")

# crew-map-one: its worker is Codex, so the collab agent under it is not drawn either (Claude only)
_s = _tb_get("crew-map-one", "s")
_m = re.search(r'<div class="cwn ksub" style="(left:\d+px;top:\d+px)"><div class="h"><b>Collab agent · explorer</b>.*?</div></div>', _s, re.S)
assert _m, "crew-map-one collab node"
_s = _s[:_m.start()] + '<div class="cwn ksub cnr" style="%s;width:236px"><div class="h"><b>Codex subagents</b></div><div class="stp" style="color:var(--t2)">Subagents not reported</div><div class="why">Not an empty tree: not reported.</div></div>' % _m.group(1) + _s[_m.end():]
_tb_put("crew-map-one", "s", _s)
_cw_desc_sub("crew-map-one", "The smallest crew: the lead, one worker and the worker’s own subagent.", "The smallest crew: the lead and one worker. The worker is Codex, which does not report its subagents, so the map says so instead of drawing one.")
_cwl("B1-claude-only", "crew-map-one")

print("crew writes, map and lanes:", _json.dumps({"new": _CWM_NEW, **{k: _CWM[k] for k in sorted(_CWM)}}, ensure_ascii=False))
