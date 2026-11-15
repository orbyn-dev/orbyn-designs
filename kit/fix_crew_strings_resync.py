"""Crew service strings and shell resync (2026-11-15): accepted Engineering 1 answers, and the Crew frames follow PR #263.

Executed by crew.py (exec in its namespace, after fix_crew_shell_sync.py, before build()), so it reuses the helpers of fix_crew_taskboard.py (_tb_get, _tb_put) and
fix_crew_writes_map_lanes.py (_cw_status). Idempotent: crew.py rebuilds the page from its sources and every edit asserts that the text it replaces is there, with its expected
count. No CSS is added: every piece uses the existing classes (cwn, cwpv, cwlegend, cwrow) and tokens. The sources of the words are the files of the service (Engineering 1):
the message kind labels and the Map words (orbyn-core/src/crew/flow/map.rs, orbyn-contracts/src/crew/flow_map.rs), the finding words (crew/review/status.rs) and the cancel and
re-run errors (error.rs, crew/cancel.rs, crew/rerun.rs, store/crew_rerun.rs).

A. The service's own strings
 A1 message kind labels: a fact, a question, a handoff, a blocker, an answer, a message (the map edge labels said "board fact" and "question").
 A2 delivery: live (handed to a turn in progress), next turn (queued, or sent with the next prompt), tool result (a held message returned in the recipient's next bus tool
    result), held (no running turn took it; it waits for the next prompt or tool call), failed, and nothing when there is no delivery row or the recipients disagree. An engine
    that cannot be steered mid-turn is never "live". The legend of the Map and of the Lanes, and the sentences about it.
 A3 node words: the lead has no task state (no pill); Codex reports its subagents (depth 1, like Claude Code); ACP, AG-UI, terminal and every other engine say "Subagents not
    reported"; the engine status words are Ready, Not installed, Signed out, Sign-in unconfirmed and Broken (no wire value for offline, blocked or revoked): the two frames
    that drew offline and not signed in now show them; Quiet and May be stuck are for running tasks only.
 A4 refusals: crew-write-refused draws the server sentences as plain text (cancel and re-run, every status), crew-write-remote says what the service answers.
B. Later answers
 B1 lanes-main and lanes-message: the lane bars show the brief's outcome, not a step ("Running · editing auth/redirect.ts").
 B2 a failure's reason (check names, attempt counts: "Typecheck failed twice") is Planned; the node says Failed.
 B3 a check's name and result ("Tests (auth) · failed") is a preview target (the artifacts route is not built): a small Planned pill on that element.
 B4 "lint-web" in crew-rerun-result is drawn as an example id.
C. Resync with the Engineer shell of PR #263 (kit/crew_shell_pinned.html, kit/crew_shell_snapshot.py, taken before this script runs): the Pull requests count is gone, the thread
   column draws a pending approval, so the composer says "Type a reply to decline with feedback", and the controls of a Working composer are disabled (60%). The tag frames keep
   their idle placeholder (nothing is pending there) with the disabled controls of a Working thread, as the Engineer frames do (180 of them). Nothing is edited here for C.
D. Tag frames keep the tagging placeholder with a small Planned pill; the narrow panel rows truncate the model name with an ellipsis (as the card's does in the app).
"""
import json as _json

_CS = {}   # ledger: item -> ids changed (printed at the end of the exec)


def _csl(item, *ids):
    lst = _CS.setdefault(item, [])
    for i in ids:
        if i not in lst:
            lst.append(i)


_EDITS = []   # every replacement made by this file: (id, where, old, new, offset in that field); undoing them in reverse order must give the old section (the PR's byte-identity proof)


def _cs_edit(id_, where, old, new):
    """the only mutation: replace the first copy of old (a string that is there) by new, and record it"""
    txt = _tb_get(id_, where)
    at = txt.find(old)
    assert at >= 0, ("fix_crew_strings_resync", id_, where, old[:110])
    _tb_put(id_, where, txt[:at] + new + txt[at + len(old):])
    _EDITS.append((id_, where, old, new, at))


def _cs_sub(id_, old, new, count=1, where="s", item=None):
    """replace exactly `count` copies of old (an assert, not a hope)"""
    txt = _tb_get(id_, where)
    assert txt.count(old) == count, ("fix_crew_strings_resync", id_, where, old[:110], txt.count(old))
    assert count == 1 or old not in new   # each copy is replaced in turn: the new text must not hold another copy
    for _ in range(count):
        _cs_edit(id_, where, old, new)
    if item:
        _csl(item, id_)


def _cs_all(old, new, expect, where="s", item=None):
    """replace old in every section that has it (once per section unless it is there more often: each copy); the number of sections is asserted"""
    hit = []
    for _g, _i, _t, _d, _s in list(SECTIONS):
        txt = {"s": _s, "d": _d, "t": _t}[where]
        if old in txt:
            assert txt.count(old) == 1 or old not in new
            for _ in range(txt.count(old)):
                _cs_edit(_i, where, old, new)
            hit.append(_i)
    assert len(hit) == expect, ("fix_crew_strings_resync", old[:90], len(hit), expect)
    if item:
        _csl(item, *hit)
    return hit


def _cs_rx(id_, pattern, repl, expect, flags=0):
    """a regex edit in the body of one section: every match is one recorded (old, new) pair; the number of matches is asserted"""
    pairs = [(m.group(0), m.expand(repl) if isinstance(repl, str) else repl(m)) for m in re.finditer(pattern, _tb_get(id_, "s"), flags)]
    assert len(pairs) == expect, ("fix_crew_strings_resync", id_, pattern[:90], len(pairs), expect)
    for old, new in pairs:
        _cs_edit(id_, "s", old, new)
    return len(pairs)


_PLANNED = '<span class="cwpv" style="height:16px;margin-left:6px;vertical-align:middle" title="%s">Planned</span>'

# ================================================================== A1 + A2: message kinds and delivery
_cs_sub("crew-map", "<b>Claude Code → Codex </b>board fact · live", "<b>Claude Code → Codex </b>a fact · live", item="A1")
_cs_all("<b>Codex → OpenCode </b>question · next turn", "<b>Codex → OpenCode </b>a question · next turn", 3, item="A1")
_cs_sub("crew-map-acp", "<b>Claude Code → OpenCode </b>question · next turn", "<b>Claude Code → OpenCode </b>a question · next turn", item="A1")
_cs_all("<b>Claude Code → Codex </b>board fact · live", "<b>Claude Code → Codex </b>a fact · live", 2, item="A1")

_LEG_SHORT_OLD = "“live” means the message steered a turn in progress; “next turn” means it waits for the next turn"
_LEG_SHORT_NEW = "“live” means handed to a turn in progress (never for an engine that can’t be steered mid-turn); “next turn” means queued, or sent with the next prompt"
_LEG_LONG_OLD = _LEG_SHORT_OLD + "; “held” means it is kept until the receiver can take it; “failed” means it was not delivered"
_LEG_LONG_NEW = ("“live” means handed to a turn in progress (never for an engine that can’t be steered mid-turn); “next turn” means queued, or sent with the next prompt; "
                 "“tool result” means a held message returned in the receiver’s next Crew tool result; “held” means no running turn took it, so it waits for the next prompt or tool call; "
                 "“failed” means delivery failed; no delivery is shown when there is no delivery row or the receivers disagree")
_leg_long = _cs_all(_LEG_LONG_OLD, _LEG_LONG_NEW, 3, item="A2")
assert sorted(_leg_long) == ["lanes-acp", "lanes-main", "lanes-message"], _leg_long
_cs_all(_LEG_SHORT_OLD, _LEG_SHORT_NEW, 32, item="A2")
assert _LEG_SHORT_OLD not in "".join(r[4] for r in SECTIONS)

_KIND_OLD = "(live, next turn, held or failed), with a fixed label by kind (a fact, a question, an answer, a handoff, a blocker)"
_KIND_NEW = ("(live, next turn, tool result, held or failed; nothing is shown when there is no delivery row or the receivers disagree), with a fixed label by kind "
             "(a fact, a question, a handoff, a blocker, an answer, or a message for any other kind)")
for _id in ("lanes-main", "lanes-message", "lanes-acp", "lanes-many"):
    _cs_sub(_id, _KIND_OLD, _KIND_NEW, where="d", item="A1")
    _csl("A2", _id)
_cs_sub("lanes-narrow-panel", "how it arrived (live, next turn, held or failed) and its kind, as a fixed label (a fact, a question, an answer, a handoff, a blocker)",
        "how it arrived (live, next turn, tool result, held or failed; nothing when there is no delivery row or the receivers disagree) and its kind, as a fixed label "
        "(a fact, a question, a handoff, a blocker, an answer, or a message for any other kind)", where="d", item="A1")
_csl("A2", "lanes-narrow-panel")
_cs_sub("lanes-main", "marked “live” (it steered a turn in progress, only for engines that take input mid-turn) or “next turn” (it waits for the receiver’s next turn, as for every ACP engine)",
        "marked “live” (handed to a turn in progress, only for an engine that can be steered mid-turn) or “next turn” (queued, or sent with the next prompt, as for every ACP engine)", where="d", item="A2")
_cs_sub("lanes-acp", "so every message to it says “next turn” and waits for the end of its current turn, drawn here as the gap between turn 1 and turn 2.",
        "so every message to it says “next turn”: it is queued, or sent with the next prompt, drawn here as the gap between turn 1 and turn 2.", where="d", item="A2")
_cs_sub("crew-map", "each message says whether it was delivered “live” (steered into a turn in progress) or “next turn”.",
        "each message has a fixed label by kind (“a fact”, “a question”, “a handoff”, “a blocker”, “an answer”) and says whether it was delivered “live” (handed to a turn in progress) or “next turn” (queued, or sent with the next prompt).",
        where="d", item="A2")
_csl("A1", "crew-map")
_cs_sub("lanes-message", "Live: it reached Codex’s turn in progress, because Codex takes input mid-turn", "Live: handed to Codex’s turn in progress, because Codex can be steered mid-turn", item="A2")
_cs_sub("crew-map-narrow-panel", "A row is engine, model, state and one line of the current step;", "A worker’s row is engine, model, the task’s state and one line of the brief’s outcome (the lead’s row has no state);", where="d", item="A3-text")
# the L0 rows of the levels table: a joined member reads its messages in a Crew tool result
_cs_all("Next turn: a message waits for its next call to Crew", "Tool result: a held message comes back in its next Crew tool result", 1, item="A2")
_cs_all("Next turn: a message waits for its next call</div>", "Tool result: a held message comes back in its next Crew tool result</div>", 1, item="A2")

# ================================================================== A3: node words
# the lead has no task state: its node and its row carry no state pill
_LEAD_PILL = '<span class="st info"><i class="spin" aria-label="Working"></i>Running</span>'
_lead = 0
for _g, _i, _t, _d, _s in list(SECTIONS):
    _lead += _cs_rx(_i, r'(<div class="cwn klead[^"]*"[^>]*><div class="h">(?:(?!</div>).)*?)' + re.escape(_LEAD_PILL) + r'(</div>)', r'\1\2', _s.count('<div class="cwn klead'), re.S) if '<div class="cwn klead' in _s else 0
    _row = '<span style="color:var(--t3)">Opus 5.5 · lead</span></div></div>' + _LEAD_PILL + '</div>'
    if _row in _s:
        _cs_edit(_i, "s", _row, '<span style="color:var(--t3)">Opus 5.5 · lead</span></div></div></div>')
        _lead += 1
    if '<div class="cwn klead' in _s or _row in _s:
        _csl("A3-lead", _i)
assert _lead == 39, _lead  # 35 frames with a lead node and 4 with the lead's row in the side panel
assert not re.search(r'<div class="cwn klead[^"]*"[^>]*><div class="h">(?:(?!</div>).)*?Running', "".join(r[4] for r in SECTIONS))

# Codex reports its subagents (native driver, depth 1)
_GHOST_OLD = '<div class="cwn ksub cnr" style="%s"><div class="h"><b>Codex subagents</b></div><div class="stp" style="color:var(--t2)">Subagents not reported</div><div class="why">Not an empty tree: not reported.</div></div>'
_GHOST_NEW = '<div class="cwn ksub" style="%s"><div class="h"><b>Codex subagents</b></div><div class="stp" style="color:var(--t2)">Subagents reported</div><div class="why">None running now.</div></div>'
_cx = 0
for _g, _i, _t, _d, _s in list(SECTIONS):
    _k = _cs_rx(_i, re.escape(_GHOST_OLD % "@@").replace("@@", r'(left:\d+px;top:\d+px;width:236px)'), lambda m: _GHOST_NEW % m.group(1), _s.count("<b>Codex subagents</b></div><div class=\"stp\" style=\"color:var(--t2)\">Subagents not reported")) if "<b>Codex subagents</b></div><div class=\"stp\" style=\"color:var(--t2)\">Subagents not reported" in _s else 0
    if _k:
        _csl("A3-codex", _i)
        _cx += 1
assert _cx == 28, _cx
_cs_sub("crew-map-signedout", '<div class="cwn ksub cnr" style="left:596px;top:178px;width:236px"><div class="h"><b>Codex subagents</b></div><div class="stp" style="color:var(--t2)">Unknown until Codex is signed in</div></div>',
        '<div class="cwn ksub" style="left:596px;top:178px;width:236px"><div class="h"><b>Codex subagents</b></div><div class="stp" style="color:var(--t2)">Subagents reported</div><div class="why">None running now.</div></div>', item="A3-codex")
_cs_sub("crew-map-offline", '<div class="cwn ksub cnr" style="left:596px;top:178px;width:236px"><div class="h"><b>Codex subagents</b></div><div class="stp" style="color:var(--t2)">Unknown while Codex is offline</div></div>',
        '<div class="cwn ksub" style="left:596px;top:178px;width:236px"><div class="h"><b>Codex subagents</b></div><div class="stp" style="color:var(--t2)">Subagents reported</div><div class="why">None running now.</div></div>', item="A3-codex")
assert "Codex subagents</b></div><div class=\"stp\" style=\"color:var(--t2)\">Subagents not reported" not in "".join(r[4] for r in SECTIONS)

_cs_sub("crew-map", "The map draws Claude’s own subagents, one level deep; Codex and OpenCode don’t report theirs, so they say “Subagents not reported”.",
        "The map draws the subagents that Claude Code and Codex report, one level deep; ACP, AG-UI, terminal and every other engine say “Subagents not reported”. The lead has no task state, so its node has no state pill.",
        where="d", item="A3-text")
_cs_sub("crew-map", "Each node shows engine, model and effort, state, the brief’s outcome", "Each node shows engine, model and effort, the task’s state, the brief’s outcome", where="d")
_cs_sub("crew-map-one", "The worker is Codex, which does not report its subagents, so the map says so instead of drawing one.",
        "The worker is Codex, which reports its subagents: none are running, so the map says “Subagents reported” instead of drawing one.", where="d", item="A3-text")
_cs_sub("crew-map-selected", "Codex does not report its subagents, so none are drawn.", "Codex reports its subagents: none are running, so none are drawn.", where="d", item="A3-text")
_cs_sub("crew-map-acp", "ACP engines such as OpenCode don’t report subagents (nor does Codex) and can’t be steered mid-turn.",
        "ACP engines such as OpenCode don’t report subagents (AG-UI, terminal and every other engine don’t either; Claude Code and Codex do) and can’t be steered mid-turn.", where="d", item="A3-text")
_cs_sub("crew-map-deep", "the map draws Claude’s own subagents (Task agents), and not a subagent’s own subagents.",
        "the map draws the subagents an engine reports (Claude’s Task agents here; Codex reports its own the same way), and not a subagent’s own subagents.", where="d", item="A3-text")
# crew-map-selected: the Codex worker line and the detail panel
_o = '<div class="stp" title="Add tests for the redirect, including //evil.com">Add tests for the redirect, including //evil.com</div><div class="why">Subagents not reported</div>'
assert _tb_get("crew-map-selected", "s").count(_o) == 1
_cs_edit("crew-map-selected", "s", _o, _o.replace("Subagents not reported", "Subagents reported"))
_cs_edit("crew-map-selected", "s", '<div class="msg"><small>Subagents not reported</small>Codex does not report its subagents, so none are drawn.</div>', '<div class="msg"><small>Subagents reported</small>Codex reports its subagents: none are running, so none are drawn.</div>')
_csl("A3-codex", "crew-map-selected")

# the Codex rows of the side panel list
_PANEL_NR = '<div class="ind"><div class="cwrow" style="color:var(--t3);padding-left:30px">Subagents not reported</div></div>'
for _id in ("crew-panel-map", "crew-panel-narrow", "crew-map-narrow-panel"):   # the narrow window draws no row under Codex
    _cs_rx(_id, r'(<b>Codex</b> <span style="color:var\(--t3\)">GPT-5\.5 · Medium</span><small>[^<]*</small></div></div><span class="st info">(?:(?!</span>).)*?</span></div>)' + re.escape(_PANEL_NR),
           lambda m: m.group(1) + _PANEL_NR.replace("Subagents not reported", "Subagents reported"), 1)
    _csl("A3-codex", _id)
# the lead's row has no state pill
for _id in ("crew-panel-map", "crew-panel-narrow", "crew-map-narrow-panel", "crew-map-narrow-window"):
    _csl("A3-lead", _id)

# engine status: ready, not installed, signed out, sign-in unconfirmed, broken (no offline)
_cs_sub("crew-map-offline", "Crew map, an engine is offline", "Crew map, an engine that is broken", where="t", item="A3-engine")
_cs_sub("crew-map-offline", "The engine process isn’t running. Its worker is paused and says so; its subagents show as unknown, not gone. Reassign engine opens",
        "The engine’s status is Broken: it can’t start. The node says so in the status’s own word (the others are Ready, Not installed, Signed out and Sign-in unconfirmed), and the task waits for you. Reassign engine opens", where="d")
_cs_sub("crew-map-offline", "Codex not reported while offline", "Codex not reported")
_cs_sub("crew-map-offline", "<b>Codex isn’t running.</b> Its task is paused, not failed. The other two workers carry on.", "<b>Codex is broken: it can’t start.</b> Its task waits for you, it did not fail. The other two workers carry on.")
_cs_sub("crew-map-offline", '<span class="st warn"><i class="sd"></i>Needs you · Offline</span>', '<span class="st warn"><i class="sd"></i>Needs you</span>')
_cs_sub("crew-map-offline", '<div class="stp">Codex isn’t running</div>', '<div class="stp">Engine status: Broken</div>')
_cs_sub("crew-map-signedout", "Crew map, an engine isn’t signed in", "Crew map, an engine that is signed out", where="t", item="A3-engine")
_cs_sub("crew-map-signedout", "The task stays with the engine the route picked", "The engine’s status is Signed out (it reads Sign-in unconfirmed when Orbyn can’t tell). The task stays with the engine the route picked", where="d")
_cs_sub("crew-map-signedout", "Codex not signed in · 2h 14m", "Codex signed out · 2h 14m")
_cs_sub("crew-map-signedout", "<b>Codex isn’t signed in.</b> The router chose it", "<b>Codex is signed out.</b> The router chose it")
_cs_sub("crew-map-signedout", '<span class="st warn"><i class="sd"></i>Needs you · Sign-in</span>', '<span class="st warn"><i class="sd"></i>Needs you</span>')
_cs_sub("crew-map-signedout", '<div class="stp">Codex isn’t signed in</div>', '<div class="stp">Engine status: Signed out</div>')
_cs_sub("crew-node-states", '>Engine offline</div>', '>Engine status: Broken</div>', item="A3-engine")
_cs_sub("crew-node-states", '>Not signed in</div>', '>Engine status: Signed out</div>')
_cs_sub("crew-node-states", '<span class="st warn"><i class="sd"></i>Needs you · Offline</span>', '<span class="st warn"><i class="sd"></i>Needs you</span>')
_cs_sub("crew-node-states", '<span class="st warn"><i class="sd"></i>Needs you · Sign-in</span>', '<span class="st warn"><i class="sd"></i>Needs you</span>')
_cs_sub("crew-node-states", '<div class="stp">Codex isn’t running</div><div class="why">Start it or choose another engine for this task</div>',
        '<div class="stp">Engine status: Broken</div><div class="why">Choose another engine for this task</div>')
_cs_sub("crew-node-states", '<div class="stp">Codex isn’t signed in</div>', '<div class="stp">Engine status: Signed out</div>')
_cs_sub("crew-node-states", "An engine that is offline or not signed in becomes Needs you on its tasks, with Reassign engine;",
        "An engine whose status is Broken, Not installed, Signed out or Sign-in unconfirmed becomes Needs you on its tasks, with Reassign engine;", where="d")
_cs_sub("crew-node-states", "Quiet (no engine event for 5 minutes) is quiet ink, not amber, because no action is asked of the person yet;",
        "Quiet (no engine event for 5 minutes, for a running task only) is quiet ink, not amber, because no action is asked of the person yet;", where="d", item="A3-text")
_cs_sub("crew-decisions", "cancelled, offline engine, engine not signed in, a worker that reports no subagents,", "cancelled, an engine that is broken, an engine that is signed out, a worker that reports no subagents,", item="A3-engine")
_cs_sub("crew-decisions", "An engine that is offline or not signed in turns its tasks to Needs you,", "An engine whose status is Broken, Not installed, Signed out or Sign-in unconfirmed turns its tasks to Needs you,")
_cs_sub("crew-node-stuck", "A running task with no engine event for 5 minutes shows", "A running task (running or changed approach only) with no engine event for 5 minutes shows", where="d", item="A3-text")

# ================================================================== B2: a failure's reason is Planned
_REASON_PILL = _PLANNED % "Planned: the Map reports the task’s state, not why it failed"
_cs_sub("crew-node-states", '<div class="stp">Typecheck failed twice, same error</div><div class="why">Stopped after one change of approach</div>',
        '<div class="stp">Add tests for the redirect, including //evil.com</div><div class="why">Why it failed' + _REASON_PILL + '</div>', item="B2")
_cs_sub("crew-map-problems", '<div class="stp">Typecheck failed twice, same error</div><div class="why">Stopped after one change of approach</div>',
        '<div class="stp">Use next in the auth redirect when it points inside the app</div><div class="why">Why it failed' + _REASON_PILL + '</div>', item="B2")
_cs_sub("crew-map-problems", "<b>One worker failed.</b> Typecheck failed twice with the same error, so Crew stopped it after one change of approach.",
        "<b>One worker failed.</b> Its task state is Failed. Why it failed is Planned.", item="B2")
_cs_sub("crew-map-many", "<small>Typecheck failed twice</small>", "<small>Why it failed" + _REASON_PILL + "</small>", item="B2")
_cs_sub("crew-node-states", "Failed is red and says what happened.", "Failed is red; why it failed is Planned.", where="d")

# ================================================================== B1: the lane bars show the brief's outcome
_BARS = [('class="lbar b" style="left:215px;width:303px;top:115px">Running · editing auth/redirect.ts</div>', 'class="lbar b" style="left:215px;width:303px;top:115px">Use next in the auth redirect when it points inside the app</div>'),
         ('class="lbar b" style="left:226px;width:248px;top:177px">Running · tests 3 of 3</div>', 'class="lbar b" style="left:226px;width:248px;top:177px">Add tests for the redirect, including //evil.com</div>'),
         ('class="lbar b" style="left:442px;width:184px;top:239px">Running · reading the diff, one turn at a time</div>', 'class="lbar b" style="left:442px;width:184px;top:239px">Which target wins when both next and returnTo are set?</div>')]
for _id in ("lanes-main", "lanes-message"):
    for _o, _n in _BARS:
        _cs_sub(_id, _o, _n, item="B1")

# ================================================================== B3: a check's name and result is a preview target
_CHK_PILL = _PLANNED % "Planned: the artifacts route is not built, so a check’s name and result are a preview"
_cs_sub("lane-anatomy", "Confirmed by Tests (auth) · failed, on a41c9e2</span>", "Confirmed by Tests (auth) · failed, on a41c9e2" + _CHK_PILL + "</span>", item="B3")
_cs_sub("lane-finding", "<b>Tests (auth) · failed, run by the Finding check</b>", "<b>Tests (auth) · failed, run by the Finding check" + _CHK_PILL + "</b>", item="B3")
_cs_sub("lane-security", "Run by the Finding check on a41c9e2 · Repro (login) · failed</span>", "Run by the Finding check on a41c9e2 · Repro (login) · failed" + _CHK_PILL + "</span>", item="B3")
_cs_sub("flow-gates", "A finding was reproduced by a check on a41c9e2: Tests (auth) · failed.</p>", "A finding was reproduced by a check on a41c9e2: Tests (auth) · failed." + _CHK_PILL + "</p>", item="B3")
_cs_sub("flow-artifacts", "<span>Check 1 of 3</span><b>Tests (auth) · passed</b><span>Check 2 of 3</span><b>Typecheck · passed</b><span>Check 3 of 3</span><b>File scope · passed</b>",
        "<span>Check 1 of 3</span><b>Tests (auth) · passed" + _CHK_PILL + "</b><span>Check 2 of 3</span><b>Typecheck · passed</b><span>Check 3 of 3</span><b>File scope · passed</b>", item="B3")
_cs_sub("flow-check-failed", "<h6>Check 3 of 3 failed: Tests (auth)</h6>", "<h6>Check 3 of 3 failed: Tests (auth)" + _CHK_PILL + "</h6>", item="B3")
_cs_sub("flow-artifact-pruned", "Check log · Tests (auth) · a41c9e2</h6>", "Check log · Tests (auth) · a41c9e2" + _CHK_PILL + "</h6>", item="B3")
_B3_DESC = " A check’s name and result are Planned (the artifacts route is not built); the finding’s fixed label, severity and status are served, and a confirmed finding means the check fails."
for _id in ("lane-anatomy", "lane-finding", "lane-security", "flow-gates", "flow-artifacts", "flow-check-failed", "flow-artifact-pruned"):
    _d0 = _tb_get(_id, "d")
    assert _d0 == _d0.rstrip() and len(_d0) > 60
    _cs_edit(_id, "d", _d0[-40:], _d0[-40:] + _B3_DESC)

# B4: lint-web is an example id
_cs_sub("crew-rerun-result", "<span>Refused: lint-web</span>", "<span>Refused: lint-web (example id)</span>", count=2, item="B4")

# ================================================================== A4: the server's sentences, as plain text
_CAP = lambda t: '<div style="font-size:11.5px;color:var(--t3);padding:2px 0 6px">%s</div>' % t
_LINE = lambda code, msg: ('<div style="display:grid;grid-template-columns:28px minmax(0,1fr);gap:0 6px;align-items:baseline;padding-bottom:6px">'
                           '<span style="font-size:11px;color:var(--t3)">%s</span>%s</div>' % (code, _cw_status(msg, bad=True, dismiss=False)))
_COL = lambda *parts: '<div style="min-width:0">' + "".join(parts) + '</div>'
_old_list = ('<div style="font-size:11.5px;color:var(--t3);padding-bottom:6px">The service’s own message, one case per line</div>' +
             _cw_status("Another re-run is running on this computer.", bad=True) + '<div style="height:6px"></div>' + _cw_status("The engine for this task is not available.", bad=True) +
             '<div style="height:6px"></div>' + _cw_status("The task was not cancelled. Its worker could not be stopped.", bad=True) +
             '<div style="height:6px"></div>' + _cw_status("The task is cancelled, but its worker could not be stopped.", bad=True))
_new_list = ('<div style="font-size:11.5px;color:var(--t3);padding-bottom:6px">The service’s own message, one case per line (the number is the HTTP status; the app shows only the sentence; ids, seconds and the reason are example values)</div>'
             '<div style="display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:0 20px">' +
             _COL(_CAP("Cancel"), _LINE("409", "This task already ended."), _LINE("502", "The task was not cancelled. Try again."),
                  _LINE("502", "The task is cancelled, but its worker could not be stopped. Try again."),
                  _CAP("Cancel or Re-run checks"), _LINE("403", "Do this from the computer the app runs on."), _LINE("404", "crew task 7c2e1 not found"),
                  _LINE("404", "No such route. (Preview is off)")) +
             _COL(_CAP("Re-run checks: the task is busy"), _LINE("409", "The task’s worker is still running."), _LINE("409", "The task’s checks are being run now."),
                  _LINE("409", "The task was cancelled; its checkout is not checked again."), _LINE("409", "The task was stopped for a safety reason. Its checks are not run again."),
                  _LINE("409", "The task was stopped before its checks ever ran. They are not run now."),
                  _LINE("409", "The task is verifying. Its checks can be run again once it has ended."),
                  _LINE("409", "Another task’s checks are being run again. Wait for it."),
                  _LINE("409", "This task’s checks were run again just now. Try again in 12 seconds.")) +
             _COL(_CAP("Re-run checks: it cannot run"), _LINE("422", "The task has no checkout."), _LINE("422", "The task has no key."),
                  _LINE("422", "The checks could not be run: the check command was not found."), ) +
             '</div>')
_cs_sub("crew-write-refused", _old_list, _new_list, item="A4")
_cs_sub("crew-write-refused", "This task has already ended.<span", "This task already ended.<span", item="A4")
_cs_sub("crew-write-refused", "height:900px", "height:1080px")
_cs_sub("crew-write-refused", "A refused write shows the service’s own plain message in red, with Dismiss, and no retry is made. Four cases: the task has ended; the engine is unavailable; another re-run is running on this computer; and a cancel "
        "that reached the service but could not stop the worker (a 502), where the service’s message says whether the task is cancelled (“The task is cancelled, but its worker could not be stopped.”) or not (“The task was not cancelled.”). "
        "The app does not add a word about the task’s state of its own.",
        "A refused write shows the service’s own sentence in red, as plain text, with Dismiss, and no retry is made. The card shows the first case (409); the zoom lists every sentence the two routes answer: the task has ended (409), the worker could not be "
        "stopped (502, and the sentence says whether the task is cancelled), another computer (403), no such task or route (404), a task that is busy (409) and a task that cannot be checked (422). "
        "The app does not add a word about the task’s state of its own.", where="d")
_cs_sub("crew-write-remote", "No request is sent and none is retried.", "No request is sent and none is retried; a request that did reach the service from another computer is answered “Do this from the computer the app runs on.”", where="d", item="A4")

# ================================================================== C + D: the composer follows PR #263
# the composer itself comes from the snapshot: every Crew frame draws the thread of a turn in progress (Working), so its controls are disabled (60%, as in the Engineer frames),
# and under the pending approval the placeholder is "Type a reply to decline with feedback"; nothing is edited here.
for _g, _i, _t, _d, _s in SECTIONS:
    if 'class="ecomp"' not in _s:
        continue
    _seg = _s[_s.find('class="ecomp"'):]
    assert _seg.count('<span class="pick" style="opacity:.6">') >= 3, ("busy controls", _i)   # every thread column here is Working
    if 'class="ask"' in _s:   # a pending approval: the composer says what a reply does
        assert '<span class="phd">Type a reply to decline with feedback</span>' in _seg, ("pending approval placeholder", _i)
        _csl("C-decline", _i)
    _csl("C-busy", _i)

_TAGPH = '<span class="txt"><span style="color:var(--t3)">Ask anything, @ to tag an engine, / for commands</span></span>'
_TAGPH_NEW = ('<span class="txt"><span style="color:var(--t3)">Ask anything, @ to tag an engine, / for commands</span>'
              + _PLANNED % "Planned: no tag routing in the beta, so the composer has no tagging placeholder yet" + '</span>')
_tags = _cs_all(_TAGPH, _TAGPH_NEW, 6, item="D-tag")
assert sorted(_tags) == sorted(["tag-multi", "tag-multi-sequenced", "tag-failed-notinstalled", "tag-failed-signedout", "tag-failed-offline", "tag-failed-reasons"]), _tags

# crew-panel-narrow: the model name truncates with an ellipsis (.cx-cwcard .cx-mdl in the app), it does not wrap
_MODEL = re.compile(r'<div><b>([^<]*)</b> <span style="color:var\(--t3\)">([^<]+)</span>(<small>.*?</small>)?</div>')


def _trunc(m):
    return ('<div><div style="display:flex;gap:6px;min-width:0"><b style="flex:none;white-space:nowrap">%s</b><span style="color:var(--t3);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;min-width:0">%s</span></div>%s</div>'
            % (m.group(1), m.group(2), m.group(3) or ""))


for _id in ("crew-panel-narrow", "crew-map-narrow-panel"):
    _cs_rx(_id, _MODEL.pattern, _trunc, 6)
    _csl("D-narrow", _id)
_cs_sub("crew-panel-narrow", "At 320 px the nesting indent shrinks, model names truncate with an ellipsis and the segmented control scrolls sideways. Nothing wraps into a second line of status.",
        "At 320 px the nesting indent shrinks, a model name that doesn’t fit is cut with an ellipsis (as on the task card, never wrapped onto a second line) and the segmented control scrolls sideways. A row’s status stays on one line.", where="d")

print("crew strings resync:", _json.dumps({k: _CS[k] for k in sorted(_CS)}, ensure_ascii=False))
