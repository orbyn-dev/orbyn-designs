# RETIRED (2026-11-15): do not run or import this file to rebuild artifacts/crew-motion.html.
# What happened: PR #270 fixed 22 Crew Motion demos directly in the published HTML with kit/fix_crew_motion_pass.py, and
# the Engineer head that kit/crew_motion.py reads has moved on, so a rebuild from these sources would lose those fixes.
# artifacts/crew-motion.html is now the source of truth. Edit the HTML, using an idempotent fix script in kit/ that
# replaces exact strings in the published file (see kit/fix_crew_motion_pass.py and kit/fix_crew_motion_cleanup.py).
# The helper files (crew_motion_lib.py, crew_motion_d1..d4.py, crew_motion_demos.py, crew_motion*.css and *.js) are kept
# only as history of how the first version was written; crew_motion.py is the only one that writes the page.
"""Crew Motion demos, set 1: live updates, lanes, board, Flow fan-out."""
from crew_motion_lib import *

# ------------------------------------------------------------------ 1. Crew map: live updates
def d_map_live():
    edges = ('<svg class="cmedges" viewBox="0 0 668 276" aria-hidden="true">'
             '<path d="M176 138H194V44H212"/><path d="M176 138H212"/><path d="M176 138H194V232H212"/>'
             '<path class="dash" d="M424 44H438V26H452"/><path class="dash" d="M424 44H438V62H452"/>'
             '<path class="dash" d="M424 232H452"/></svg>')
    lead = ('<div class="cmn" style="left:0;top:94px"><div class="e"><b>Lead</b> Claude Code</div>'
            '<div class="r2">' + pill("info", "Running", True) + '<span class="u">120k</span></div><div class="stp">Opus 5.5 · Waiting on 3 workers</div></div>')
    w1 = ('<div class="cmn w1" style="left:212px;top:0;width:212px"><div class="e"><b>Worker 1</b> Claude Code · Sonnet 5.5</div>'
          '<div class="r2">' + xf("s1", pill("info", "Running", True), pill("info", "Verifying", True), pill("ok", "Passed")) +
          '<span class="u u1">38k tokens</span></div><div class="stp stp1">Editing auth/redirect.ts</div></div>')
    w2 = ('<div class="cmn w2" style="left:212px;top:94px;width:212px"><div class="e"><b>Worker 2</b> Codex · GPT-5.5 · Medium</div>'
          '<div class="r2">' + pill("info", "Running", True) + '<span class="u u2">52k tokens</span></div><div class="stp">Writing redirect tests</div></div>')
    w3 = ('<div class="cmn w3" style="left:212px;top:188px;width:212px"><div class="e"><b>Worker 3</b> OpenCode · ACP</div>'
          '<div class="r2">' + xf("s3", pill("info", "Running", True), pill("neutral", "Quiet for 5 min", icon="clock"), pill("warn", "May be stuck", icon="clock")) +
          '<span class="u">21k tokens</span></div><div class="stp stp3">Reading callers of after()</div></div>')
    s1 = '<div class="cmsub cmin sa1" style="left:452px;top:13px;--ox:-8px">%s Task agent · read tests</div>' % ico("check")
    s2 = '<div class="cmsub cmin sa2" style="left:452px;top:49px;--ox:-8px;--n:1">%s Task agent · scan callers</div>' % ico("check")
    s3 = '<div class="cmnone" style="left:452px;top:219px">Subagents not reported</div>'
    nudge = ('<span class="cmin nudge" style="position:absolute;left:452px;top:248px;--oy:4px;display:flex;gap:6px"><span class="cmbtn">Nudge</span><span class="cmbtn">Cancel</span><span class="cmbtn">Reassign</span></span>')
    body = '<div class="cmmap">' + edges + lead + w1 + w2 + w3 + s1 + s2 + s3 + nudge + '</div>'
    seq = flat(
        A(300, ".sa1", "in"), A(300, ".sa2", "in"),
        X(500, ".u1", "41k tokens"), X(600, ".u2", "54k tokens"),
        sw(900, "s1", 1), X(900, ".stp1", "Running core tests"),
        X(1100, ".u1", "44k tokens"), X(1200, ".u2", "57k tokens"),
        sw(1300, "s3", 1),
        sw(1800, "s1", 2), X(1800, ".stp1", "Passed · 12 of 12 checks"), A(1800, ".sa1", "done"), A(1800, ".sa2", "done"),
        sw(2400, "s3", 2), A(2400, ".w3", "warn"), A(2500, ".nudge", "in"),
    )
    sp = spec("Engine events arrive: a worker changes state, a counter ticks, a subagent is reported, a quiet period passes.",
              "State pills cross-fade in place; Task agent chips fade in from the left with a 60ms stagger; the amber ring and Nudge appear when, and just when, the task needs you. Nothing else moves, so the map stays readable while it updates.",
              "fast+base+stag", "out",
              "pills still cross-fade at the fast token; chips appear without sliding",
              "“Quiet for 5 min” is neutral, never amber. At 15 minutes the task becomes Needs you (“May be stuck”): the sole amber on this map. ACP workers show “Subagents not reported”, and nothing here says live for them.")
    return pair("map-live", win(body, 348, 700), sp, seq)


# ------------------------------------------------------------------ 2. Conversation lanes: live and next turn
def d_lanes():
    def lane(i, name, sub, trk):
        return ('<div class="cmlane" style="top:%dpx"><div class="lb"><b>%s</b>%s</div><div class="trk">%s</div></div>' % (8 + i * 66, name, sub, trk))
    l1 = lane(0, "Lead", "Claude Code · L2", '<div class="cmturn" style="left:0;width:380px;--p:.35"><i class="b1"></i><span>Turn 4 · routing</span></div>')
    l2 = lane(1, "Worker 1", "Codex · L2 steerable", '<div class="cmturn t2" style="left:0;width:380px"><i class="b2"></i><span>Turn 2 · writing tests</span></div>'
              '<div class="cmnotch cmin nl" style="left:150px;--oy:-4px"></div>'
              '<span class="cmmut cmin nlt" style="position:absolute;left:156px;top:-22px;font-size:10.5px">steered mid-turn</span>')
    l3 = lane(2, "Worker 2", "OpenCode · ACP", '<div class="cmturn t3" style="left:0;width:230px"><i class="b3"></i><span>Turn 1</span></div>'
              '<div class="cmturn t3b cmin" style="left:244px;width:136px"><i class="b3b"></i><span>Turn 2</span></div>')
    body = '<div class="cmlanes">' + l1 + l2 + l3 + '<div class="cmmsgs" style="position:absolute;left:140px;top:0;right:16px;bottom:0">' + \
        '<div class="cmmsg live" style="left:142px;top:44px;opacity:0;--y:0px">%s live</div>' % ico("right") + \
        '<div class="cmmsg next q" style="left:226px;top:44px;opacity:0;--y:0px">%s next turn</div>' % ico("clock") + '</div>' + \
        '<div class="cmcap">Solid blue: steered mid-turn (Codex and Claude Code). Dashed: waits for the next turn (every ACP engine).</div></div>'
    seq = flat(
        V(200, ".b1", "--p", ".55"), V(200, ".b2", "--p", ".4"), V(200, ".b3", "--p", ".6"),
        [500, "s", ".cmmsg.live", "opacity", "1"], V(560, ".cmmsg.live", "--y", "66px"),
        A(900, ".nl", "in"), A(900, ".nlt", "in"), [900, "s", ".cmmsg.live", "opacity", "0"], V(900, ".b2", "--p", ".62"),
        [1300, "s", ".cmmsg.next", "opacity", "1"], V(1360, ".cmmsg.next", "--y", "132px"),
        V(1700, ".b3", "--p", "1"), A(2000, ".t3b", "in"),
        [2300, "s", ".cmmsg.next", "opacity", "0"], V(2300, ".b3b", "--p", ".25"),
    )
    sp = spec("A member posts to another: the message leaves its lane and arrives at the target lane.",
              "A message chip travels across lanes. A live message lands inside the running turn as a notch; a next-turn message waits, dashed, at the end of the turn and then the next turn starts.",
              "slow+base", "out",
              "chips fade at the target lane; no travel",
              "Every ACP engine always shows next turn. The word live appears just for engines that accept steering.")
    return pair("lanes-messages", win(body, 320, 700), sp, seq)


# ------------------------------------------------------------------ 3. Taskboard: a card moving columns, Needs you rules
def d_board():
    cols = ""
    for i, (n, amb) in enumerate([("Running", 0), ("Verifying", 0), ("Needs you", 1), ("Passed", 0)]):
        cols += '<div class="cmcol%s" style="--c:%d"><h5>%s</h5></div>' % (" amb" if amb else "", i, n)
    ca = '<div class="cmcard ca" style="--c:0;--i:0"><div class="t">Redirect tests</div><div class="m">Codex %s</div></div>' % pill("info", "Running", True)
    cb = '<div class="cmcard" style="--c:0;--i:1"><div class="t">Callers audit</div><div class="m">Claude Code %s</div></div>' % pill("info", "Running", True)
    cc = ('<div class="cmcard in-n amb cn" style="--c:2;--i:0"><div class="t">Approve schema change</div><div class="m">OpenCode %s</div><i class="cmring"></i></div>' % pill("warn", "Needs you"))
    cd = '<div class="cmcard" style="--c:3;--i:0"><div class="t">Lint pass</div><div class="m">Codex %s</div></div>' % pill("ok", "Passed")
    body = '<div class="cmbd">' + cols + ca + cb + cc + cd + '</div>'
    seq = flat(
        A(300, ".ca", "lift mv"), V(300, ".ca", "--c", "1"), R(700, ".ca", "lift"),
        H(500, ".ca .m", "Codex " + pill("info", "Verifying", True)),
        V(800, ".cb", "--i", "0"),
        A(1300, ".ca", "lift mv"), V(1300, ".ca", "--c", "3"), V(1300, ".ca", "--i", "1"), R(1700, ".ca", "lift"),
        H(1500, ".ca .m", "Codex " + pill("ok", "Passed")),
        A(1900, ".cn", "in pulse"),
    )
    sp = spec("Work changes state: the card lifts, crosses to the next column and settles; neighbours close up.",
              "One card at a time travels (slow). Cards below it move up one slot (base). The Needs you card fades in with a single soft ring.",
              "base+slow", "out",
              "the card appears in its new column with a short fade; the ring is not shown",
              "A person never drags cards between states; the work alone moves them. Pulse rules: one ring, once, on arrival, amber for Needs you alone. It never loops, and green, blue and red never pulse.")
    return pair("board-move", win(body, 300, 700), sp, seq)


# ------------------------------------------------------------------ 4. Flow: lanes fan out from a stage
def d_fanout():
    names = [("Correctness", "Claude Code · Sonnet 5.5", False), ("Security", "Codex · GPT-5.5 · separate run", True), ("Performance", "Claude Code · Haiku 5.5", False), ("Accessibility", "OpenCode · ACP", False)]
    lanes = ""
    for i, (n, eng, sec) in enumerate(names):
        badge = '<span class="cmbadge">Different engine from the author</span>' if sec else ""
        lanes += ('<div class="cmfl cmin" style="top:%dpx;--ox:-60px;--n:%d"><span class="n">%s</span><span class="eng">%s</span>%s</div>' % (14 + i * 46, i, n, eng, badge))
    add = '<div class="cmfl cmin add" style="top:%dpx;--ox:-60px;--n:4"><span class="n">%s Add reviewer</span></div>' % (14 + 4 * 46, ico("plus"))
    edges = '<svg class="cmedges" viewBox="0 0 608 272" aria-hidden="true" style="left:0;top:0">' + "".join(
        '<path class="cmin fe" style="--n:%d" d="M150 128H178V%d H212"/>' % (i, 14 + i * 46 + 18) for i in range(5)) + '</svg>'
    stage = '<div class="cmstage" style="left:0;top:104px"><span class="ic1">%s</span>Code review</div>' % ico("eye")
    body = '<div class="cmmap" style="height:272px">' + edges + stage + lanes + add + '</div>'
    seq = flat(A(300, ".cmfl", "in"), A(300, ".fe", "in"))
    sp = spec("A stage needs more than one reviewer: Code review splits into as many lanes as the repo’s rules ask for.",
              "Each lane fades in and slides out from the stage with a 60ms stagger; its edge fades in with it. The Add reviewer row arrives last.",
              "base+stag", "out",
              "lanes and edges fade in together; no sliding",
              "There is no limit on lanes. The Security lane is always its own run with its own engine badge and is never drawn inside the author’s chat.")
    return pair("flow-fanout", win(body, 320, 700), sp, seq)
