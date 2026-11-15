# RETIRED (2026-11-15): do not run or import this file to rebuild artifacts/crew-motion.html.
# What happened: PR #270 fixed 22 Crew Motion demos directly in the published HTML with kit/fix_crew_motion_pass.py, and
# the Engineer head that kit/crew_motion.py reads has moved on, so a rebuild from these sources would lose those fixes.
# artifacts/crew-motion.html is now the source of truth. Edit the HTML, using an idempotent fix script in kit/ that
# replaces exact strings in the published file (see kit/fix_crew_motion_pass.py and kit/fix_crew_motion_cleanup.py).
# The helper files (crew_motion_lib.py, crew_motion_d1..d4.py, crew_motion_demos.py, crew_motion*.css and *.js) are kept
# only as history of how the first version was written; crew_motion.py is the only one that writes the page.
"""Crew Motion page content: groups of demos, lede and note."""
from crew_motion_lib import *
from crew_motion_d1 import *
from crew_motion_d2 import *
from crew_motion_d3 import *
from crew_motion_d4 import *


def d_tokens():
    rows = ""
    for n, en, ex, use in [("fast", 150, 105, "colour, hover, press, state pills"), ("base", 200, 140, "menus, chips, cards arriving, list moves"),
                           ("page", 240, 170, "panes and screen changes"), ("slow", 300, 210, "a card crossing columns, a message crossing lanes, side panels")]:
        rows += ('<div class="cmtk" style="--en:var(--m-%s);--ex:var(--m-%s-out)"><span class="mono">%s</span><span class="tkt"><i></i></span>'
                 '<span class="mono">%d in, %d out</span><span class="cmmut">%s</span></div>' % (n, n, n, en, ex, use))
    body = '<div class="cmtks">' + rows + '</div><div class="cmcap">Each bar fills at its enter token, then empties at its exit token.</div>'
    sp = spec("Replay.", "Bars fill and empty at the four durations; every demo on this page uses these and no others.", "fast+base+page+slow", "out", "bars fade instead of scaling")
    return pair("tokens", win(body, 300, 700), sp, flat(A(300, ".cmtk", "go"), R(1900, ".cmtk", "go")))


def d_rules():
    def tbl(head, rows):
        return ('<div class="mtok"><table><tr>' + "".join("<th>%s</th>" % h for h in head) + "</tr>" +
                "".join("<tr>" + "".join("<td>%s</td>" % c for c in r) + "</tr>" for r in rows) + "</table></div>")
    a = tbl(["Rule", "What it means in motion"], [
        ["Amber", "Needs you, and nothing else. A task that needs you arrives with one soft ring, once; it never loops. “Quiet for 5 min” is neutral. “May be stuck” (15 minutes) is Needs you."],
        ["Red", "Failed, and nothing else: a failed check, Main broke, a failed commit. Nothing red pulses or travels."],
        ["Green, blue", "Colour changes in place at the fast token. They never pulse."],
        ["ACP engines", "Messages to an ACP engine always show next turn. No demo shows live for an ACP member, and ACP workers show “Subagents not reported”, never an empty tree."],
        ["Waiting", "A spinner appears if the wait passes 400ms, and not before. The Crew demos show a spinner for work that is running, never for a wait under 400ms."],
        ["Who moves a card", "The work, never the person. People cancel or reassign; they do not drag a card between states."],
        ["Words", "Crew is a Preview, and example data is labelled as such. Product copy makes no ranking or exclusivity claim."],
    ])
    b = tbl(["In full motion", "With reduced motion"], [
        ["A chip, card or marker travels between places", "It appears at the end place with a short fade at the fast token"],
        ["Rows and tabs step to a new slot", "They are in the new slot at once; opacity fades"],
        ["A popover, menu or panel grows or slides in", "It fades in, with no scale and no slide"],
        ["The Needs you ring pulses once", "No ring. The amber stays"],
        ["Counters tick up in steps", "They show the final value after a fade"],
        ["A command is typed in", "The whole command appears at once"],
        ["The replay playhead eases to a position", "It jumps. Dragging it is always exact"],
    ])
    return a + '<div style="height:22px"></div>' + b


GROUPS = [
    ("Foundations", [
        ("tokens", "Motion tokens", "Four durations, two easings and an exit rule. Every demo below uses these and nothing else, and each one has a reduced-motion variant beside it.", d_tokens()),
    ]),
    ("Crew: live work", [
        ("map-live", "Crew map: live updates", "State changes, counters and subagents arrive in place. Quiet is neutral; amber means Needs you, and nothing else.", d_map_live()),
        ("lanes-messages", "Messages between lanes", "A live message lands inside a running turn. A next-turn message waits, dashed, until the turn ends.", d_lanes()),
        ("board-move", "Taskboard: a card moving columns", "The work moves the card, never the person. Needs you arrives with a single ring.", d_board()),
        ("flow-fanout", "Flow: lanes fan out", "A stage splits into as many reviewer lanes as the rules ask for.", d_fanout()),
        ("flow-stages", "Flow: a task through the stages", "From Brief to You, one stage at a time. You come after the merge.", d_stages()),
        ("flow-loop", "A finding back to Build", "A confirmed finding returns to Build as a fix brief; the same reviewers run again.", d_loop()),
        ("loop-stack", "Loop iterations stacking", "The newest round arrives on top; older rounds step down and dim, then collapse.", d_stack()),
        ("replay-scrub", "Replay scrubber", "Drag the playhead to see how the task got to where it is.", d_scrub()),
        ("lease-transfer", "A lease transfer", "One worker releases a file lease; the other takes it.", d_lease()),
        ("join-member", "Joining a crew", "A token, a command, and a new member appearing on the map.", d_join()),
    ]),
    ("Shell", [
        ("tab-open-close", "Side panel tabs: open and close", "Open a tab from + and close one with its ×.", d_tabs()),
        ("tab-reorder", "Side panel tabs: reorder", "Drag a tab; the others step aside.", d_reorder()),
        ("details-popover", "Details popover", "Details opens from the thread header, and nowhere else.", d_details()),
        ("explorer-expand", "Explorer: expand and collapse", "Project, worktrees and files open in place; opening a file adds a tab.", d_explorer()),
        ("changes-scope", "Changes: scope switch", "One menu switches Working tree, Turn, Thread, Branch and Commit.", d_scope()),
        ("comment-plus", "Line comment from the gutter", "A + on hover, a comment box, and in a crew a brief or a finding.", d_comment()),
        ("panel-from-empty", "Side panel from empty", "The panel opens with no tabs; the launcher opens what you pick.", d_panel()),
    ]),
    ("Crew: merging and review", [
        ("merge-queue", "Merge queue to Main to Review", "A candidate passes combined checks, merges, and lands at the top of your Review queue.", d_queue()),
        ("main-broke", "Main broke: bisect and revert", "When the cause is certain, Crew reverts by itself.", d_main_broke()),
        ("main-asks", "Main broke: the cause is not certain", "Crew asks instead of guessing.", d_main_asks()),
        ("review-actions", "Review queue actions", "Looks good, Comment and Revert, and the queue reordering.", d_review()),
        ("digest-arrives", "Daily digest", "A summary arrives at the digest time.", d_digest()),
    ]),
    ("Rules", [
        ("rules", "Rules these demos follow", "The colour, honesty and reduced-motion rules every Crew and shell animation obeys.", d_rules()),
    ]),
]
LEDE = ("Live, replayable motion for Orbyn Crew and the Engineering workspace shell. Everything uses the four Orbyn motion tokens, animates transform, opacity and colour alone, and has a reduced-motion variant shown beside it. "
        "Crew is a Preview, so every demo labels what is example data.")
NOTE = ("{n} demos. Everything here is sample content: engine and model names, times, token counts and commit ids are examples, not measurements. Scripted demos are shortened to play in a few seconds; "
        "Slow ×4 stretches every duration, Reduced motion forces the fallback on every demo, and Replay plays one again. Nothing here says live for an ACP engine: ACP members always receive messages on their next turn.")
