# RETIRED (2026-11-15): do not run or import this file to rebuild artifacts/crew-motion.html.
# What happened: PR #270 fixed 22 Crew Motion demos directly in the published HTML with kit/fix_crew_motion_pass.py, and
# the Engineer head that kit/crew_motion.py reads has moved on, so a rebuild from these sources would lose those fixes.
# artifacts/crew-motion.html is now the source of truth. Edit the HTML, using an idempotent fix script in kit/ that
# replaces exact strings in the published file (see kit/fix_crew_motion_pass.py and kit/fix_crew_motion_cleanup.py).
# The helper files (crew_motion_lib.py, crew_motion_d1..d4.py, crew_motion_demos.py, crew_motion*.css and *.js) are kept
# only as history of how the first version was written; crew_motion.py is the only one that writes the page.
"""Crew Motion demos, set 3: merge queue, Main watched, the Review queue, the digest."""
from crew_motion_lib import *


# ------------------------------------------------------------------ 11. A merge entering the queue, then Main, then the Review queue
def d_queue():
    def qrow(cls, i, title, state, extra=""):
        return '<div class="cmqr %s" style="--i:%d"><span class="tt">%s</span>%s%s</div>' % (cls, i, title, state, extra)
    q = ('<div class="cmcolh">Merge queue</div><div class="cmqs">' +
         qrow("q0", 0, "Dependency bump", pill("info", "Re-checking", True)) +
         qrow("qa", 1, "Fix login redirect", xf("qs", pill("neutral", "Queued"), pill("info", "Re-checking combined", True), pill("ok", "Combined checks passed"))) +
         qrow("q2", 2, "Docs: crew rules", pill("neutral", "Queued")) + '</div>')
    dots = "".join('<i class="cmcd" style="--i:%d"></i>' % i for i in range(5)) + '<i class="cmcd cmin newc" style="--i:5;--oy:0px"></i>'
    mainz = ('<div class="cmcolh">Main %s</div><div class="cmrail2"><div class="cmrl"></div>%s</div>' % (pill("neutral", "Watched", icon="eye"), dots) +
             '<div class="cmmut cmw2">%s</div>' % xf("wm", "Checks on main: passing", "Merged · watching…"))
    def rrow(cls, i, title, risk, rcls=""):
        return '<div class="cmqr %s" style="--i:%d"><span class="tt">%s</span><span class="cmrisk %s">%s</span></div>' % (cls, i, title, rcls, risk)
    rv = ('<div class="cmcolh">Review queue</div><div class="cmqs rq">' +
          rrow("v0", 0, "Rotate signing key", "High", "hi") + rrow("v1", 1, "Schema migration", "Medium") +
          '<div class="cmqr cmin vnew" style="--i:1;--oy:-6px"><span class="tt">Fix login redirect</span><span class="cmrisk hi">High</span></div>' + '</div>')
    body = '<div class="cm3"><div class="z z1">' + q + '</div><div class="z z2">' + mainz + '</div><div class="z z3">' + rv + '</div></div>'
    seq = flat(
        sw(300, "qs", 1),
        sw(1000, "qs", 2),
        A(1300, ".qa", "mv"), V(1300, ".qa", "--i", "0"), V(1300, ".q0", "--i", "1"),
        A(1700, ".qa", "gone"), V(1700, ".q0", "--i", "0"), V(1700, ".q2", "--i", "1"),
        A(1800, ".newc", "in"), sw(1800, "wm", 1),
        V(2300, ".v0", "--i", "1"), V(2300, ".v1", "--i", "2"), A(2300, ".vnew", "in"), V(2300, ".vnew", "--i", "0"),
    )
    sp = spec("A candidate passes its combined checks, merges, and shows up for review.",
              "The row moves to the head of the queue and leaves; a commit dot lands on Main; a new row arrives at the top of the Review queue and the rows below step down.",
              "base+slow", "out",
              "rows and the dot appear in place with a short fade; no sliding",
              "With Full Autopilot (the default) a high-risk change also merges by itself and goes to the top of the Review queue. With Autopilot On it waits for you before it merges.")
    return pair("merge-queue", win(body, 310, 700), sp, seq)


# ------------------------------------------------------------------ 12. Main broke, bisecting, reverted (and the version that asks you)
def _rail(n=8):
    labels = ["a41", "b72", "c03", "d58", "e19", "f60", "a97", "b05"]
    return "".join('<div class="cmcm" data-i="%d" style="--i:%d"><i></i><span>%s</span></div>' % (i, i, labels[i]) for i in range(n))


def d_main_broke():
    head = '<div class="cmmb"><div class="cmmbh">%s</div>' % xf("bn", pill("ok", "Main is passing", icon="check"), pill("err", "Main broke", icon="alert"), pill("info", "Bisecting", True), pill("ok", "Reverted automatically", icon="check"))
    rail = '<div class="cmcmrail">' + _rail() + '<div class="cmcm rev" style="--i:8"><i></i><span>revert d58</span></div><div class="cmbis" style="--a:0;--n:1"></div></div>'
    note = '<div class="cmcap2"><span class="cmx blk bt"><span class="on" data-s="0">Every commit on main passes its checks.</span></span></div></div>'
    body = head + rail + note
    def tx(t, s): return X(t, ".bt>span", s)
    seq = flat(
        A(300, '.cmcm[data-i="7"]', "bad"), sw(300, "bn", 1), tx(300, "Checks on b05 fail. Crew starts looking for the commit that broke main."),
        sw(900, "bn", 2), A(900, ".cmbis", "in"), V(900, ".cmbis", "--a", "0"), V(900, ".cmbis", "--n", "7"),
        A(1300, '.cmcm[data-i="3"]', "test"), tx(1300, "Testing d58: the middle of the range."),
        A(1700, '.cmcm[data-i="3"]', "bad"), R(1700, '.cmcm[data-i="3"]', "test"), V(1700, ".cmbis", "--a", "0"), V(1700, ".cmbis", "--n", "4"),
        A(2100, '.cmcm[data-i="1"]', "test"), tx(2100, "Testing b72."),
        A(2500, '.cmcm[data-i="1"]', "good"), R(2500, '.cmcm[data-i="1"]', "test"), V(2500, ".cmbis", "--a", "2"), V(2500, ".cmbis", "--n", "2"),
        A(2900, '.cmcm[data-i="2"]', "good"), tx(2900, "c03 passes, d58 fails with it: d58 is the cause, with certainty."),
        V(3300, ".cmbis", "--n", "1"), V(3300, ".cmbis", "--a", "3"),
        A(3700, ".rev", "in"), sw(3700, "bn", 3), tx(3700, "Reverted d58 on its own. Main is passing again; the revert is in your Review queue."),
        R(3700, ".cmbis", "in"), R(3700, '.cmcm[data-i="7"]', "bad"),
    )
    sp = spec("Checks on main fail: Crew finds the commit and, when it is certain, reverts it.",
              "The status label cross-fades; a bracket narrows over the commits (a transform, in steps); the culprit is marked and a revert commit lands at the end of the rail.",
              "fast+base", "out",
              "the bracket jumps between ranges; labels cross-fade",
              "“Certain” means the check fails with the commit and passes without it, on the queue’s state. Red means failed, and nothing else.")
    return pair("main-broke", win(body, 280, 700), sp, seq)


def d_main_asks():
    head = '<div class="cmmb"><div class="cmmbh">%s</div>' % xf("bn", pill("ok", "Main is passing", icon="check"), pill("err", "Main broke", icon="alert"), pill("info", "Bisecting", True), pill("warn", "Asks you", icon="alert"))
    rail = '<div class="cmcmrail">' + _rail() + '<div class="cmbis" style="--a:0;--n:1"></div></div>'
    card = ('<div class="cmask cmin" style="--oy:8px"><div class="a"><b>Two commits could be the cause</b><span class="cmmut">d58 and e19 break main together, not alone. Crew will not guess.</span></div>'
            '<div class="b"><span class="cmbtn pri">Revert both</span><span class="cmbtn">Revert d58</span><span class="cmbtn">Keep both</span></div></div>')
    note = '<div class="cmcap2"><span class="cmx blk bt"><span class="on" data-s="0">Every commit on main passes its checks.</span></span></div></div>'
    body = head + rail + note + card
    def tx(t, s): return X(t, ".bt>span", s)
    seq = flat(
        A(300, '.cmcm[data-i="7"]', "bad"), sw(300, "bn", 1), tx(300, "Checks on b05 fail. Crew starts looking for the commit that broke main."),
        sw(900, "bn", 2), A(900, ".cmbis", "in"), V(900, ".cmbis", "--n", "7"),
        A(1500, '.cmcm[data-i="3"]', "bad"), V(1500, ".cmbis", "--n", "4"),
        A(2100, '.cmcm[data-i="4"]', "bad"), A(2100, '.cmcm[data-i="3"]', "bad"), V(2100, ".cmbis", "--a", "3"), V(2100, ".cmbis", "--n", "2"),
        sw(2700, "bn", 3), tx(2700, "The cause is not certain."), A(2700, ".cmask", "in"),
    )
    sp = spec("Checks on main fail and the cause is not certain: Crew asks instead of reverting.",
              "The bracket narrows to two commits; the status becomes Asks you (amber) and a card rises into place with one action per choice.",
              "fast+base", "out", "the card fades in; nothing slides",
              "Asks you is a Needs you item, so it is the sole amber on this screen. Nothing is reverted until you choose.")
    return pair("main-asks", win(body, 360, 700), sp, seq)


# ------------------------------------------------------------------ 13. Review queue actions
def d_review():
    def row(cls, i, title, risk, pillh, meta, rcls=""):
        return ('<div class="cmvr %s" style="--i:%d"><span class="tt">%s</span><span class="cmrisk %s">%s</span><span class="cpl">%s</span><span class="mm cmmut">%s</span></div>' %
                (cls, i, title, rcls, risk, pillh, meta))
    rows = (row("v1", 0, "Rotate signing key", "High", xf("p1", pill("neutral", "To review"), pill("info", "Reverting", True), pill("neutral", "Reverted", icon="restore")), "12 of 12 checks · Not verified 2 · $0.42", "hi") +
            row("v2", 1, "Schema migration", "Medium", pill("neutral", "To review"), "9 of 9 checks · Not verified 1 · review by Tue 17:00") +
            row("v3", 2, "Fix login redirect", "Low", pill("neutral", "To review"), "12 of 12 checks · Not verified 0 · $0.18") +
            row("v4", 3, "Docs: crew rules", "Low", pill("neutral", "To review"), "No code checks · Not verified 0 · $0.04"))
    acts = '<div class="cmacts cmin acts2" style="--oy:4px"><span class="cmbtn cgd">Looks good</span><span class="cmbtn">Comment</span><span class="cmbtn rv">Revert</span></div>'
    head = '<div class="cmstackh"><b>Review queue</b>' + xf("rc", "4 to review", "3 to review", "2 to review", cls="cmmut") + '</div>'
    body = head + '<div class="cmvl">' + rows + acts + '</div>'
    seq = flat(
        A(300, ".v2", "sel"), A(300, ".acts2", "in"), V(300, ".acts2", "--i", "1"),
        A(900, ".cgd", "act"), R(1050, ".cgd", "act"),
        A(1100, ".v2", "gone"), R(1100, ".acts2", "in"), sw(1100, "rc", 1),
        V(1100, ".v3", "--i", "1"), V(1100, ".v4", "--i", "2"),
        R(1600, ".v2", "sel"), A(1600, ".v1", "sel"), A(1600, ".acts2", "in"), V(1600, ".acts2", "--i", "0"),
        A(2200, ".rv", "act"), R(2350, ".rv", "act"), sw(2350, "p1", 1), R(2350, ".acts2", "in"),
        sw(3000, "p1", 2), A(3000, ".v1", "mv dim"), V(3000, ".v1", "--i", "2"), V(3000, ".v3", "--i", "0"), V(3000, ".v4", "--i", "1"), sw(3000, "rc", 2), R(3000, ".v1", "sel"),
    )
    sp = spec("You review what already reached main: Looks good, Comment or Revert.",
              "Looks good closes the row and the queue closes up (base). Revert changes the row’s pill to Reverting, then Reverted, and the row steps to the bottom, dimmed; the crew opens and verifies the revert.",
              "fast+base", "out",
              "rows fade out and the pill switches; no sliding",
              "High risk stays at the top with no deadline; Medium has a review-by time (24 hours by default); Low can be reviewed as a batch. Comment turns into a fix brief for a worker.")
    return pair("review-actions", win(body, 330, 700), sp, seq)


# ------------------------------------------------------------------ 14. The daily digest arriving
def d_digest():
    digest = ('<div class="cmdig cmin" style="--oy:-10px"><div class="h"><b>Daily digest</b><span class="cmmut">Today · 17:00</span></div>'
              '<div class="cdg"><div><span class="n dm">0</span><span class="cmmut">merged</span></div><div><span class="n dw">0</span><span class="cmmut">waiting for review</span></div><div><span class="n dr">0</span><span class="cmmut">reverted</span></div></div>'
              '<span class="cmbtn">Open the Review queue</span></div>')
    r1 = '<div class="cmvr cmdr" style="--i:0"><span class="tt">Rotate signing key</span><span class="cmrisk hi">High</span><span class="cpl">%s</span></div>' % pill("neutral", "Reverted", icon="restore")
    r2 = '<div class="cmvr cmdr" style="--i:1"><span class="tt">Fix login redirect</span><span class="cmrisk">Low</span><span class="cpl">%s</span></div>' % pill("ok", "Merged")
    body = '<div class="cmstackh"><b>Crew</b><span class="cmmut">Inbox</span></div><div class="cmvl" style="height:240px">' + digest + '<div class="cmdrs">' + r1 + r2 + '</div></div>'
    seq = flat(
        A(300, ".cmdig", "in"), A(300, ".cmdrs", "cdn"),
        X(700, ".dm", "2"), X(850, ".dm", "4"), X(1000, ".dm", "6"),
        X(1200, ".dw", "1"), X(1350, ".dw", "2"), X(1550, ".dr", "1"),
    )
    sp = spec("At the digest time a summary arrives at the top of the inbox: merged, waiting for review, reverted.",
              "The card fades in from above and the rows below move down one slot (base); the three counts tick up in steps.",
              "base+fast", "out",
              "the card fades in; counts show their final value after a short fade",
              "The digest time lives in Settings › Crew and comes with a notification. Counts are what happened, never a rate or a score.")
    return pair("digest-arrives", win(body, 330, 700), sp, seq)
