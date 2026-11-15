"""Crew leftovers of the taskboard pass (2026-11-14): Engineering 1's rulings applied to the frames #241 did not label.

Executed by crew.py (exec in its namespace, after fix_crew_taskboard.py, before build()), so it reuses that pass's helpers (_tb_get, _tb_put, _TB_PLN, _TB_ABT, _TB_WR,
_TB_WRP). Idempotent: crew.py rebuilds the page from its sources and every edit asserts that the text it replaces is there, with its expected count. No CSS is added:
the page head stays the one pinned by fix_crew_final_pass.py; the labels reuse the existing `cwpv` pill.

RULINGS (Engineering 1, confirmed by Products Research)
1. Re-run a check reads "Available when the write route ships" (inert, no date) in every frame that draws it.
2. Map frames: Reassign is After the beta; Cancel reads "Available when the write route ships".
3. Needs you frames that draw Answer (a worker's question): After the beta. A task that needs you keeps its reason, read-only, with no Answer button on the board
   (done in #241), except crew-card-answer, which shows the label (done in #241).
4. Effort High is removed: effort is Low or Medium (the stored values). Every model line that read "High" now reads "Medium".
5. (coordinator) tag-board and tag-flow keep the user-tagged review and mark it Planned: no tag routing in the beta.
"""
import re

_LO_WRP = _TB_WRP                       # <span class="cwpv">Available when the write route ships</span>
_LO_ABTP = _TB_ABT                      # <span class="cwpv">After the beta</span>
_LO_PLN = _TB_PLN
_LO_ABTP_N = '<span class="cwpv" style="white-space:nowrap;flex:none">After the beta</span>'   # beside a button in a banner: never wraps
_LO_WRP_N = '<span class="cwpv" style="white-space:nowrap;flex:none">' + _TB_WR + '</span>'


def _lo_named(name, label, top=6):
    """a pill on its own line, under a row of buttons, naming the action it labels"""
    return '<div style="margin-top:%dpx"><span class="cwpv" style="margin-left:0">%s: %s</span></div>' % (top, name, label)


def _lo_after(id_, anchor, add, count=1, where="s"):
    """insert `add` right after every `anchor` (exactly `count` of them)"""
    txt = _tb_get(id_, where)
    assert txt.count(anchor) == count, ("fix_crew_leftovers", id_, anchor[:100], txt.count(anchor))
    _tb_put(id_, where, txt.replace(anchor, anchor + add))


def _lo_sub(id_, old, new, count=1, where="s"):
    txt = _tb_get(id_, where)
    assert txt.count(old) == count, ("fix_crew_leftovers", id_, where, old[:100], txt.count(old))
    _tb_put(id_, where, txt.replace(old, new))


def _lo_desc(id_, sentence):
    d = _tb_get(id_, "d")
    assert sentence not in d, (id_, sentence)
    _tb_put(id_, "d", d + " " + sentence)


# ============================================================ 1. Re-run a check: Available when the write route ships
LO_RERUN = {}
_RUNALL = '<use href="#i-refresh"/></svg>Run all again</span>'
_ADDCHK = '<use href="#i-plus"/></svg>Add a check</span></span></div>'
LO_NARROWREPORT = ("report-proof", "report-preview-evidence")     # the claims list is narrow beside the proof panel: the label sits under its header, naming the action
for _id in ("report-main", "report-proof", "report-stale", "report-failed", "report-unverified", "report-rerun", "report-after-pass", "report-manual",
            "report-preview-evidence", "report-advisory", "oracle-report"):
    if _id in LO_NARROWREPORT:
        _lo_after(_id, _ADDCHK, '<div style="padding:6px 12px 0"><span class="cwpv" style="margin-left:0">Run all again: ' + _TB_WR + '</span></div>')
    else:
        _lo_after(_id, _RUNALL, _LO_WRP_N)
    _lo_desc(_id, "Run all again (Re-run a check) reads “" + _TB_WR + "”.")
    LO_RERUN[_id] = "Run all again"
# Run it again (one check): the stale banner (a row), and the proof panel footers (a row of two buttons, so the label sits above it, naming the action)
_lo_after("report-stale", '<span class="acts"><span class="btn">Run it again</span>', _LO_WRP_N)
_lo_sub("report-stale", "Run all again (Re-run a check) reads", "Run all again and Run it again (Re-run a check) read", where="d")
LO_RERUN["report-stale"] = "Run all again, Run it again"
for _id in LO_NARROWREPORT:
    _lo_sub(_id, '<div class="da"><span class="btn"><svg class="ic sm" aria-hidden="true"><use href="#i-refresh"/></svg>Run it again</span>',
            '<div style="padding:0 16px;margin-top:-4px;flex:none"><span class="cwpv" style="margin-left:0">Run it again: ' + _TB_WR + '</span></div><div class="da"><span class="btn"><svg class="ic sm" aria-hidden="true"><use href="#i-refresh"/></svg>Run it again</span>')
    _lo_sub(_id, "Run all again (Re-run a check) reads", "Run all again and Run it again (Re-run a check) read", where="d")
    LO_RERUN[_id] = "Run all again, Run it again"
_RECHK = '<span class="ghost">Re-run the check</span>'
for _id in ("needsyou-inbox", "needsyou-batch", "needsyou-conflict", "guard-needsyou", "watch-asks"):
    _lo_after(_id, _RECHK, _LO_WRP_N)
    _lo_desc(_id, "Re-run the check reads “" + _TB_WR + "”.")
    LO_RERUN[_id] = "Re-run the check"
_lo_after("watch-flaky", '<span class="btn">Re-run the check</span>', _LO_WRP_N)
_lo_desc("watch-flaky", "Re-run the check reads “" + _TB_WR + "”.")
LO_RERUN["watch-flaky"] = "Re-run the check"
_lo_after("lane-anatomy", '<span class="ghost" style="height:26px">Re-run this lane</span>', _LO_WRP_N)
_lo_desc("lane-anatomy", "Re-run this lane (Re-run a check) reads “" + _TB_WR + "”.")
LO_RERUN["lane-anatomy"] = "Re-run this lane"
# flow-artifacts: the popover row is narrow, so the label sits under the buttons, naming the action
_lo_after("flow-artifacts", '<span class="ghost">Re-run all</span></div>', _lo_named("Re-run all", _TB_WR))
_lo_desc("flow-artifacts", "Re-run all (Re-run a check) reads “" + _TB_WR + "”.")
LO_RERUN["flow-artifacts"] = "Re-run all"


# ============================================================ 2. Map frames: Reassign After the beta, Cancel Available when the write route ships
LO_MAP = {}
# the worker cards (acts2): the label is a pill under the buttons, naming the action
_lo_after("crew-node-states", '<span class="btn">Open log</span><span class="ghost">Reassign engine</span></div>', _lo_named("Reassign engine", "After the beta"))
_lo_after("crew-node-states", '<span class="btn">Reassign engine</span><span class="ghost">Retry</span></div>', _lo_named("Reassign engine", "After the beta"))
_lo_after("crew-node-states", '<span class="btn">Sign in to Codex</span><span class="ghost">Reassign engine</span></div>', _lo_named("Reassign engine", "After the beta"))
_lo_desc("crew-node-states", "Reassign engine is After the beta, and Cancel reads “" + _TB_WR + "”.")
LO_MAP["crew-node-states"] = "Reassign engine x3 (cards), Cancel (description)"
# the banners (acts): the label sits beside the button
_lo_after("crew-map-problems", '<span class="ghost">Reassign engine</span>', _LO_ABTP_N)
_lo_desc("crew-map-problems", "Reassign engine is After the beta.")
LO_MAP["crew-map-problems"] = "Reassign engine"
_lo_after("crew-map-offline", '<span class="acts"><span class="btn">Reassign engine</span>', _LO_ABTP_N)
# the card's own button has no room for a label (the nodes are placed on a fixed grid): the banner's label, the same action, and the description carry it
_lo_desc("crew-map-offline", "Reassign engine, in the banner and on the card, is After the beta.")
LO_MAP["crew-map-offline"] = "Reassign engine x2"
_lo_after("crew-map-signedout", '<span class="acts"><span class="btn">Sign in to Codex</span><span class="ghost">Reassign engine</span>', _LO_ABTP_N)
_lo_desc("crew-map-signedout", "Reassign engine, in the banner and on the card, is After the beta.")
LO_MAP["crew-map-signedout"] = "Reassign engine x2"
# the selected node's ⋯ menu is closed: its entries are in its title and label, and the description says it
_lo_sub("crew-map-selected", 'aria-label="More actions: Reassign engine, Cancel" title="Reassign engine · Cancel"',
        'aria-label="More actions: Reassign engine (After the beta), Cancel (' + _TB_WR + ')" title="Reassign engine (After the beta) · Cancel (' + _TB_WR + ')"')
_lo_desc("crew-map-selected", "Reassign engine is After the beta, and Cancel reads “" + _TB_WR + "”; both are in the ⋯ menu.")
LO_MAP["crew-map-selected"] = "Reassign engine, Cancel (menu title and description)"
# the stuck node: Nudge, Cancel and Reassign are adjacent, so the two labels sit under the row, naming the action
_lo_after("crew-node-stuck", '<span class="btn">Nudge</span><span class="ghost">Cancel</span><span class="ghost">Reassign</span></div>',
          _lo_named("Cancel", _TB_WR) + _lo_named("Reassign", "After the beta", 4))
_lo_desc("crew-node-stuck", "Cancel reads “" + _TB_WR + "” and Reassign is After the beta.")
LO_MAP["crew-node-stuck"] = "Cancel, Reassign"
_lo_after("join-revoked", '<span class="ghost">Reassign its task</span>', _LO_ABTP_N)
_lo_desc("join-revoked", "Reassign its task is After the beta.")
LO_MAP["join-revoked"] = "Reassign its task"


# ============================================================ 3. Needs you frames that draw Answer: After the beta
LO_ANSWER = {}
for _id in ("needsyou-inbox", "needsyou-inbox-off", "needsyou-batch", "needsyou-approval", "needsyou-conflict", "needsyou-source-error", "needsyou-demoted", "guard-needsyou"):
    _lo_after(_id, '<span class="btn">Answer 3</span>', _LO_ABTP)
    LO_ANSWER[_id] = "Answer 3"
# the narrow card (a column): the label sits on its own line under the button
_lo_after("needsyou-narrow-panel", '<div class="ca"><span class="btn">Answer 3</span></div>', '<div style="margin-top:6px"><span class="cwpv" style="margin-left:0">After the beta</span></div>')
LO_ANSWER["needsyou-narrow-panel"] = "Answer 3"
# the batch dialog (Send 3 answers) carries the label at its heading, like the card dialog of crew-card-answer
_lo_after("needsyou-batch", '<h4>3 questions from OpenCode<span class="cwpv">Preview</span>', _LO_ABTP)
for _id in sorted(LO_ANSWER):
    _lo_desc(_id, "Answering a worker’s question (Answer 3) is After the beta.")
# the worker card on the map that needs you
_lo_after("crew-node-states", '<div class="acts2"><span class="btn">Answer</span><span class="ghost">Open</span></div>', _lo_named("Answer", "After the beta"))
LO_ANSWER["crew-node-states"] = "Answer"


# ============================================================ 4. Effort is Low or Medium: "High" removed from every model line
LO_EFFORT = []
for _i, (_g, _id, _t, _d, _s) in enumerate(list(SECTIONS)):
    _new = re.sub(r"(Opus 5\.5|DeepSeek V4|GPT-5\.5) · High\b", r"\1 · Medium", _s)
    if _new != _s:
        SECTIONS[_i] = (_g, _id, _t, _d, _new)
        LO_EFFORT.append(_id)
    assert not re.search(r"(?:Opus 5\.5|DeepSeek V4|GPT-5\.5|Sonnet 5\.5|Haiku 5\.5|Claude Code) · High\b", _new), _id
    assert not re.search(r"(?:Opus 5\.5|DeepSeek V4|GPT-5\.5) · High\b", _d + _t), _id


# ============================================================ 5. tag-board / tag-flow: the user-tagged review is Planned (no tag routing in the beta)
LO_TAG = {}
_lo_after("tag-board", '<span class="t7c"><b>@codex</b><em>review</em></span><span style="flex-basis:100%">Assigned by you</span>', _LO_PLN)
_lo_desc("tag-board", "The review card the person tagged (@codex review) is Planned: the beta has no tag routing.")
LO_TAG["tag-board"] = "@codex review card"
# the Flow nodes are fixed 113 x 80 boxes with no room for a pill: the label sits under the nodes, above the legend, naming the lanes
_lo_sub("tag-flow", '</div><div class="flk"><span>On the lines:</span>',
        '</div><div style="padding:8px 22px 0"><span class="cwpv" style="margin-left:0">Tagged reviewer lanes (@claude review, @claude security): Planned</span></div><div class="flk"><span>On the lines:</span>')
_lo_desc("tag-flow", "The reviewer lanes the person tagged (@claude review, @claude security) are Planned: the beta has no tag routing.")
LO_TAG["tag-flow"] = "@claude review and @claude security lanes"
