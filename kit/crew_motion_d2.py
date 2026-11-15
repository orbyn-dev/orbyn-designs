# RETIRED (2026-11-15): do not run or import this file to rebuild artifacts/crew-motion.html.
# What happened: PR #270 fixed 22 Crew Motion demos directly in the published HTML with kit/fix_crew_motion_pass.py, and
# the Engineer head that kit/crew_motion.py reads has moved on, so a rebuild from these sources would lose those fixes.
# artifacts/crew-motion.html is now the source of truth. Edit the HTML, using an idempotent fix script in kit/ that
# replaces exact strings in the published file (see kit/fix_crew_motion_pass.py and kit/fix_crew_motion_cleanup.py).
# The helper files (crew_motion_lib.py, crew_motion_d1..d4.py, crew_motion_demos.py, crew_motion*.css and *.js) are kept
# only as history of how the first version was written; crew_motion.py is the only one that writes the page.
"""Crew Motion demos, set 2: Flow stages, the loop back to Build, loop stacking, replay, leases, joining."""
from crew_motion_lib import *

STAGES = [("Brief", "Brief"), ("Route", "Route"), ("Build", "Build"), ("Checks", "Checks"), ("Code", "Code review"), ("Security", "Security review"),
          ("Findings", "Finding check"), ("Queue", "Merge queue"), ("Main", "Main (watched)"), ("You", "You · review after merge")]
CAPS = ["Brief written by the lead.", "Routed to Claude Code (why: installed, signed in, capability).", "Build running on Claude Code.", "Checks: 12 of 12 passed. Code decides.",
        "Code review: 3 reviewers, none block.", "Security review: separate run, no confirmed findings.", "Finding check: nothing confirmed. Gate decided by code.",
        "Merge queue: re-checking combined with 2 others.", "Merged to main. Main is watched.", "Waiting for your review after the merge."]


# ------------------------------------------------------------------ 5. A task moving through the stages
def d_stages():
    nodes = ""
    for i, (s, full) in enumerate(STAGES):
        nodes += ('<div class="cmsn%s" data-i="%d" style="left:%dpx"><span class="cl">%s</span><span class="cck">%s</span><i class="spin"></i></div>' %
                  (" you" if s == "You" else "", i, i * 66, s, ico("check")))
    tok = '<div class="cmtok" style="--i:0"><i></i></div>'
    body = ('<div class="cmstg">' + nodes + '<div class="cmtrack"></div>' + tok + '</div>'
            '<div class="cmcap2"><span class="cmx blk c1"><span class="on" data-s="0">' + CAPS[0] + '</span></span></div>')
    seq = []
    for i in range(len(STAGES)):
        t = 300 + i * 360
        seq.append(R(t, ".cmsn", "cur"))
        seq.append(A(t, '.cmsn[data-i="%d"]' % i, "cur"))
        seq.append(V(t, ".cmtok", "--i", str(i)))
        if i > 0:
            seq.append(A(t, '.cmsn[data-i="%d"]' % (i - 1), "done"))
        seq.append(X(t, ".cmcap2 span span", CAPS[i]))
    sp = spec("A task runs: each stage starts, finishes and hands over to the next.",
              "One marker hops stage to stage (base). Finished stages get a tick; the current stage shows a spinner. Merge queue, Main and You come after Finding check.",
              "base", "out",
              "the marker jumps; ticks fade in",
              "With Full Autopilot (the default) You is after the merge: the last stage waits for your review of what already reached main. With Autopilot On, high-risk tasks wait for you before the merge.")
    return pair("flow-stages", win(body, 230, 700), sp, seq)


# ------------------------------------------------------------------ 6. A finding travelling back to Build as a fix brief
def d_loop():
    names = ["Build", "Checks", "Code review", "Security", "Finding check"]
    nodes = ""
    for i, n in enumerate(names):
        nodes += ('<div class="cmln%s" data-i="%d" style="left:%dpx"><span class="cl">%s</span><span class="cck">%s</span></div>' %
                  (" done" if i < 4 else " cur", i, i * 130, n, ico("check")))
    rail = ('<svg class="cmrail cmin" viewBox="0 0 668 80" aria-hidden="true" style="position:absolute;left:0;top:10px;width:668px;height:80px">'
            '<path d="M540 66V24H62V62" fill="none" stroke="var(--t3)" stroke-width="1.5"/><path d="M57 56L62 64L67 56" fill="none" stroke="var(--t3)" stroke-width="1.5" stroke-linecap="round"/></svg>')
    chip = '<div class="cmfind" style="--x:0px;--y:0px"><span class="cmx blk fx"><span class="on" data-s="0">Finding · confirmed</span><span data-s="1">Fix brief</span></span></div>'
    rnd = '<div class="cmround" style="position:absolute;left:0;top:150px">%s</div>' % xf("rd", "Round 1", "Round 2")
    body = '<div class="cmstg" style="height:200px">' + rail + '<div style="position:absolute;left:0;top:90px;width:668px;height:60px">' + nodes + '</div>' + chip + rnd + '</div>'
    seq = flat(
        A(300, ".cmrail", "in"),
        V(400, ".cmfind", "--y", "-34px"),
        V(700, ".cmfind", "--x", "-520px"),
        V(1000, ".cmfind", "--y", "0px"), sw(1000, "fx", 1),
        R(1300, '.cmln[data-i="4"]', "cur"), R(1300, ".cmln", "done"), A(1300, '.cmln[data-i="0"]', "cur"), sw(1300, "rd", 1),
        R(1500, '.cmln[data-i="0"]', "cur"), A(1500, '.cmln[data-i="0"]', "done"), A(1500, '.cmln[data-i="1"]', "cur"),
        R(1700, '.cmln[data-i="1"]', "cur"), A(1700, '.cmln[data-i="1"]', "done"), A(1700, '.cmln[data-i="2"]', "cur"),
        R(1900, '.cmln[data-i="2"]', "cur"), A(1900, '.cmln[data-i="2"]', "done"), A(1900, '.cmln[data-i="3"]', "cur"),
        R(2100, '.cmln[data-i="3"]', "cur"), A(2100, '.cmln[data-i="3"]', "done"), A(2100, '.cmln[data-i="4"]', "cur"),
        R(2300, ".cmrail", "in"), [2300, "s", ".cmfind", "opacity", "0"],
    )
    sp = spec("A reviewer’s finding is confirmed: it goes back to Build as a fix brief, and the same reviewers run again.",
              "The finding lifts, crosses to Build (slow) and lands as a fix brief; every stage after Build resets and re-runs in order.",
              "base+slow", "out",
              "the chip fades out at Finding check and in at Build; no travel",
              "Confirmed findings go back; unconfirmed ones stay advisory. The same reviewers run again: no new reviewer is picked by a model.")
    return pair("flow-loop", win(body, 300, 700), sp, seq)


# ------------------------------------------------------------------ 7. Loop iterations stacking
def d_stack():
    def row(i, label, sub, state, cls=""):
        return '<div class="cmsr %s" style="--i:%d">%s<span class="t">%s</span><span class="m">%s</span></div>' % (cls, i, state, label, sub)
    rows = (row(0, "Round 4", "Fix brief · re-running checks", pill("info", "Running", True), "r4") +
            row(1, "Round 3", "Finding fixed · security passed", pill("ok", "Passed"), "r3 dim") +
            row(2, "Round 2", "Checks failed · fix brief sent", pill("err", "Failed"), "r2 dim") +
            row(3, "Round 1", "Confirmed finding · fix brief sent", pill("neutral", "Sent"), "r1 dim") +
            '<div class="cmsr cmin earlier" style="--i:3;--oy:0px">%s<span class="t cmmut">2 earlier rounds</span><span class="m">Open the history</span></div>' % pill("neutral", "Collapsed") +
            '<div class="cmsr cmsr5 pre" style="--i:0">%s<span class="t">Round 5</span><span class="m">Fix brief · building</span></div>' % pill("info", "Running", True))
    head = '<div class="cmstackh"><b>Loop history</b>' + xf("cnt", "4 rounds", "5 rounds", cls="cmmut") + '</div>'
    body = head + '<div class="cmsl">' + rows + '</div>'
    seq = flat(
        A(500, ".r4", "mv"), V(500, ".r4", "--i", "1"), V(500, ".r3", "--i", "2"), V(500, ".r2", "--i", "3"), V(500, ".r1", "--i", "4"),
        R(500, ".cmsr5", "pre"), sw(500, "cnt", 1),
        R(1000, ".r4", "dim"), A(1000, ".r4", "dim"),
        A(1500, ".r1", "gone"), A(1500, ".r2", "gone"), V(1500, ".r4", "--i", "1"), V(1500, ".r3", "--i", "2"),
        A(1600, ".earlier", "in"), V(1600, ".earlier", "--i", "3"),
    )
    sp = spec("A new round starts: the newest round arrives on top and older rounds step down and dim.",
              "Rows move one slot (base). Rounds older than the last three collapse into one summary row that opens the full history.",
              "base", "out",
              "rows fade into their new slots; no sliding",
              "Replay never truncates: the history is the ledger, so Open the history always shows every round, even after a long fix loop.")
    return pair("loop-stack", win(body, 300, 700), sp, seq)


# ------------------------------------------------------------------ 8. Replay scrubber
EVENTS = [("Brief", .02), ("Route", .12), ("Build", .24), ("Checks failed", .38), ("Fix brief", .48), ("Build again", .58), ("Checks passed", .68), ("Reviews", .78), ("Merge queue", .88), ("Main", .98)]


def d_scrub():
    ticks = "".join('<i class="cmtick" style="left:calc(%.3f*600px)" data-f="%.3f" data-n="%s"><span>%s</span></i>' % (f, f, n, n) for n, f in EVENTS)
    body = ('<div class="cmscr" style="--f:0"><div class="cmrd"><b>Replay</b><span class="cmmut">Task: Fix login redirect</span><span class="cmmono rt">00:00 · Brief</span></div>'
            '<div class="cmtrk2"><i class="fillbar"></i>' + ticks + '<div class="cmph" role="slider" aria-label="Replay position" tabindex="0"><i></i></div></div>'
            '<div class="cmstate"><span class="cmx blk ss"><span class="on" data-s="0">%s</span></span></div></div>'
            '<div class="cmcap">Drag the playhead to scrub; every stage before it is shown as it was.</div>' % pill("neutral", "Briefing"))
    seq = flat(CM(300, ".cmscr", "scrub", .13), CM(800, ".cmscr", "scrub", .40), CM(1300, ".cmscr", "scrub", .66), CM(1800, ".cmscr", "scrub", .99))
    sp = spec("Scrub the replay: drag the playhead, or press an arrow key on it.",
              "The playhead follows the pointer exactly (no easing while you drag); ticks before it fill and the readout names the event. Scripted jumps ease at the fast token.",
              "fast", "out",
              "the playhead jumps; ticks switch with a fade",
              "Replay shows the hash-chained ledger: every event is there, and large artifacts older than 30 days show “Artifact pruned · hash kept”.")
    return pair("replay-scrub", win(body, 250, 700), sp, seq)


# ------------------------------------------------------------------ 9. A lease transfer
def d_lease():
    def card(cls, left, name, eng, st):
        return ('<div class="cmn %s" style="left:%dpx;top:10px;width:230px"><div class="e"><b>%s</b> %s</div><div class="r2">%s</div><div class="stp"><span class="cmx lz">%s</span></div></div>' %
                (cls, left, name, eng, st, ""))
    a = ('<div class="cmn wa" style="left:0;top:8px;width:268px"><div class="e"><b>Worker 1</b> Claude Code</div><div class="r2">' + xf("sa", pill("info", "Running", True), pill("neutral", "Releasing…"), pill("ok", "Released")) +
         '</div><div class="stp">Lease slot</div><div class="cmslot"></div></div>')
    b = ('<div class="cmn wb" style="left:360px;top:8px;width:268px"><div class="e"><b>Worker 2</b> Codex</div><div class="r2">' + xf("sb", pill("info", "Running", True), pill("warn", "Lease requested", icon="lock"), pill("ok", "Holds the lease")) +
         '</div><div class="stp">Lease slot</div><div class="cmslot"></div></div>')
    lease = '<div class="cmlease" style="--x:0px;--y:0px">%s auth/*.test.ts</div>' % ico("lock")
    ledger = '<div class="cmled cmin" style="--oy:6px">%s<span>Lease on <span class="cmmono">auth/*.test.ts</span> moved to Worker 2 · approved by the lead</span></div>' % ico("check")
    body = '<div class="cmleases">' + a + b + lease + '<div style="position:absolute;left:290px;top:50px;font-size:11.5px" class="cmmut cmin req">request</div>' + ledger + '</div>'
    seq = flat(
        sw(300, "sb", 1), A(300, ".req", "in"),
        sw(800, "sa", 1),
        V(1100, ".cmlease", "--y", "-8px"), A(1100, ".cmlease", "lift"),
        V(1250, ".cmlease", "--x", "360px"),
        R(1650, ".cmlease", "lift"), V(1650, ".cmlease", "--y", "0px"),
        sw(1700, "sa", 2), sw(1700, "sb", 2), R(1700, ".req", "in"),
        A(2000, ".cmled", "in"),
    )
    sp = spec("A worker asks for a file lease another worker holds: request, release, transfer.",
              "The lease chip lifts, crosses to the other worker (slow) and settles; both workers’ pills cross-fade. A ledger line arrives last.",
              "fast+base+slow", "out",
              "the chip appears on the new worker; pills and the ledger line fade",
              "If the two cannot agree, the conflict goes to the lead; after 2 minutes it becomes Needs you. A write blocked by the pre-commit guard is a separate state, not this demo.")
    return pair("lease-transfer", win(body, 230, 700), sp, seq)


# ------------------------------------------------------------------ 10. A member joining a crew
def d_join():
    tok = xf("tk", '<span class="cmmono">orb_join_7Qk2m4…</span> <span class="cmmut">shown once</span>', '<span class="cmmono">…a91f</span> <span class="cmmut">last 4 characters shown now</span>')
    cmd = ('<div class="cmcmdblk"><span class="cmmut">Example</span><div class="cmmono cm1">&nbsp;</div></div>')
    sheet = ('<div class="cmjoin"><div class="h"><b>Join a crew</b><span class="cmmut">Claude Code · Codex · OpenCode · Other</span></div>'
             '<div class="r">' + tok + '<span class="cmbtn cp">Copy</span></div>' + cmd +
             '<div class="r"><span class="cmx blk jst"><span class="on" data-s="0">Waiting for a member…</span><span data-s="1">Member joined</span></span></div></div>')
    node = ('<div class="cmn cmin newn" style="left:372px;top:22px;width:230px;--ox:8px"><div class="e"><b>Harness in a terminal</b></div><div class="r2">' + pill("neutral", "Joined") +
            '<span class="cmbadge">L0 · MCP</span></div><div class="stp">Self-reported · Subagents not reported</div></div>')
    edge = '<svg class="cmedges cmin newe" viewBox="0 0 668 140" aria-hidden="true" style="width:668px;height:140px;position:absolute;left:0;top:0"><path class="dash" d="M340 70H372"/></svg>'
    body = '<div class="cmmap" style="height:170px">' + sheet + edge + node + '</div>'
    text = "claude mcp add crew http://127.0.0.1:7421/crew/c1/mcp --header \"Authorization: Bearer orb_join_…\""
    seq = flat(
        [300, "k", ".cm1", text, 20],
        A(2300, ".cp", "act"), R(2450, ".cp", "act"), H(2450, ".cp", "Copied"), sw(2450, "tk", 1),
        A(2900, ".newe", "in"), A(2900, ".newn", "in"), sw(2900, "jst", 1),
    )
    sp = spec("A token is created, its command is copied into a harness, and the member appears on the map.",
              "The command types in; Copy confirms in place; the token collapses to its last 4 characters; the new member fades in with its dashed edge.",
              "fast+base", "out",
              "the command appears whole; the member fades in",
              "The command is an example: the exact syntax is checked against each tool when it is built. The token is shown once and is single-use. L0 members are always “Self-reported” until verified.")
    return pair("join-member", win(body, 290, 700), sp, seq)
