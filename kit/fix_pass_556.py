#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 556: reconcile 4 Crew reassign/board sections in artifacts/crew-designs.html
(crew-card-reassign, crew-board-reassign-menu, crew-board-moved, crew-board-drag)
with shipped orbyn-engineering#2995 (4d71b51b0, Pass 510 crew-card-reassign for active
non-final board cards, ReassignPicker EngineStatus pills, and 2s moved highlight).
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CD = os.path.join(ROOT, "artifacts", "crew-designs.html")
DRY = "--dry-run" in sys.argv

PIN = "4d71b51b0"
PIN_LONG = "app pull request #2995, merge 4d71b51b0"

TARGET_IDS = [
    "crew-card-reassign",
    "crew-board-reassign-menu",
    "crew-board-moved",
    "crew-board-drag",
]

EXPECTED_BAD_BAL = [
    "needsyou-could-not-start",
    "needsyou-could-not-start-narrow",
    "autonomy-override-warning",
    "autonomy-override-off-warning",
]


class Bal(HTMLParser):
    V = {
        "area",
        "base",
        "br",
        "col",
        "embed",
        "hr",
        "img",
        "input",
        "link",
        "meta",
        "param",
        "source",
        "track",
        "wbr",
    }

    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.st = []
        self.bad = 0

    def handle_starttag(self, tg, a):
        if tg not in self.V:
            self.st.append(tg)

    def handle_startendtag(self, tg, a):
        pass

    def handle_endtag(self, tg):
        if tg in self.V:
            return
        if self.st and self.st[-1] == tg:
            self.st.pop()
        else:
            self.bad += 1


def bal(x):
    b = Bal()
    b.feed(x)
    return b.bad + len(b.st)


def tag_seq(x):
    return re.findall(r"</?[a-zA-Z0-9]+\b[^>]*>", x)


def rep(s, a, b, count=1):
    assert s.count(a) == count, ("mismatch", a[:90], s.count(a), count)
    return s.replace(a, b)


def sec(t, i):
    marker = '<section id="%s">' % i
    assert t.count(marker) == 1, (i, t.count(marker))
    start = t.index(marker)
    depth = 0
    for m in re.finditer(r"<section\b[^>]*>|</section>", t[start:]):
        depth += -1 if m.group(0).startswith("</") else 1
        if depth == 0:
            return t[start : start + m.end()]
    raise AssertionError((i, "unclosed section"))


def edit_doc(t, i, fn, expected_h2_after=None, expected_tag_reps=()):
    o = sec(t, i)
    h2_before = re.search(r"<h2>.*?</h2>", o, re.S).group(0)
    expected_base = o
    for old_tag, new_tag in expected_tag_reps:
        assert expected_base.count(old_tag) == 1, (i, "missing tag_rep", old_tag[:90])
        expected_base = expected_base.replace(old_tag, new_tag, 1)
    tags_expected = tag_seq(expected_base)

    s = fn(o)

    h2_after = re.search(r"<h2>.*?</h2>", s, re.S).group(0)
    if expected_h2_after is None:
        assert h2_after == h2_before, (i, "heading changed unexpectedly", h2_after)
    else:
        assert h2_after == expected_h2_after, (i, "unexpected h2_after", h2_after)

    assert tag_seq(s) == tags_expected, (i, "HTML tags changed unexpectedly")
    assert bal(s) == 0, (i, "unbalanced HTML", bal(s))
    assert PIN in s and "#2995" in s, (i, "missing PIN")
    for p_match in re.finditer(r"<p\b[^>]*>(.*?)</p>", s, re.S):
        inner = p_match.group(1)
        text_only = re.sub(r"<[^>]+>", "", inner)
        assert "<" not in text_only and ">" not in text_only, (
            i,
            "unescaped angle bracket in prose",
            text_only,
        )
        assert "&amp;lt;" not in inner and "&amp;gt;" not in inner and "&amp;amp;" not in inner, (
            i,
            "double-escaped entity in <p>",
            inner,
        )
        assert not re.search(r"&(?!(?:lt|gt|amp|quot|apos|#\d+|#x[0-9a-fA-F]+);)", inner), (
            i,
            "bare ampersand in <p>",
            inner,
        )
    return rep(t, o, s)


REASSIGN_H2_OLD = "<h2>Reassign engine (Planned)</h2>"
REASSIGN_H2_NEW = "<h2>Reassign engine</h2>"


def edit_crew_card_reassign(s):
    s = rep(s, REASSIGN_H2_OLD, REASSIGN_H2_NEW)
    old_p = (
        "<p>The menu lists every engine with why it can or can’t take the task, so nothing is "
        "hidden. An engine that can’t is greyed with the reason and the fix. “Why these?” opens "
        "the Route card. Quota is shown only where the engine reports a window. codex reports its "
        "subscription windows and plan through its own app-server, so codex shows a window. "
        "claude’s windows are partly built (Not verified until a live window is observed), and "
        "opencode and other ACP engines report none yet. For those the row says “Quota not "
        "reported” and Crew counts no headroom for it, instead of showing a percentage. "
        "Engineering confirms per engine when building. Planned: this menu (every engine with its "
        "reason) is target design. What is built: the card menu on a task that could not start "
        "lists “Start on &lt;engine&gt;” (built; app pull requests #2174 and #2176; frame "
        "crew-board-reassign-menu) while the pointer drag stays Planned (frame crew-board-drag). "
        "Pass 217 note. The Crew tab strip draws Review between Inbox and Flow, as the app does "
        "since #1930 (web/src/product/state/route.ts CREW_TABS; the tab order is asserted by "
        "web/src/features/crew/autopilot/approvals/pages.test.tsx “Crew Preview off” and "
        "web/src/features/crew/needsyou/inbox.test.tsx “the Inbox tab of the Crew page”). "
        "Re-read at origin/main c19f895d9 (git show only, the app checkout never moved; tests "
        "read, not run). Pass 270 (app origin/main 41f0a5b5f). Designer spec: Board card menu "
        "\"Reassign\" opens an engine/worker picker without losing task history, confirming once "
        "if a run is active; sibling board-card actions (crew-card-addcheck, crew-card-answer, "
        "crew-board-drag, crew-board-moved) follow the same single-confirmation and "
        "optimistic-row rules. Pass 510.</p>"
    )
    new_p = (
        f"<p>Beta (jsdom-tested + Rust core/route tests; {PIN_LONG}): "
        "FlowCard.can_reassign (crates/orbyn-contracts/src/crew/flow_board.rs, "
        "crates/orbyn-core/src/crew/flow/board.rs) enables Reassign engine for active non-final "
        "tasks with a non-background run (non-needs_you active columns as well as non-final "
        "needs_person tasks) and could_not_start cards, while staying false on finished/final "
        "tasks (passed, stopped, cancelled, including could_not_stop), background leads, or "
        "tasks missing facts.run. On the service side, crew_reassign "
        "(crates/orbyn-core/src/crew/retry_start.rs) cancels the active or refused task via "
        "crew_cancel_task without losing task, run, brief, result, or worker-thread history, "
        "enqueues a lead follow-up to start it again with crew_start on the chosen engine, and "
        "returns 409 CrewTaskBusy (task_busy) when facts.run is missing on a running task, on "
        "final or background tasks, on the current engine, or on an engine that cannot run crew "
        "workers. In the web app (web/src/features/crew/board/CardMenu.tsx, ReassignPicker.tsx, "
        "BoardView.tsx, board.css, and writes/TaskWrite.tsx), Reassign engine opens "
        "ReassignPicker, grouping engines from EngineStatus into Can take this brief (Ready) and "
        "Not offered (Needs sign-in, Start failed, Can’t start, Reviewer only, Not found) with "
        "service reasons; picking an engine opens the single “Stop and reassign this task?” "
        "confirm on active runs (“Start this task on another engine?” on could_not_start), shows "
        "an optimistic busy row (“Reassigning to &lt;engine&gt;…”, data-optimistic) that reverts "
        "via WriteStatus role=\"alert\" on refusal, and applies a 2 s .bd-card-moved / "
        "data-moved highlight cleaned up on unmount. Verified in "
        "web/src/features/crew/board/reassign.test.tsx, "
        "web/src/features/crew/board/ReassignPicker.test.tsx, "
        "web/src/features/crew/a11yReassign.test.tsx, "
        "crates/orbyn-core/src/crew/tests/reassign.rs, and "
        "crates/orbynd/src/routes/crew_retry_tests.rs. Still Planned: per-engine subscription "
        "quota windows, pass-rate lines, and the “Why these?” Route card link drawn inside the "
        "picker mockup (marked by the Planned pill on the menu header), plus pointer drag "
        "(crew-board-drag). Pass 217 note: the Crew tab strip draws Review between Inbox and "
        "Flow (web/src/product/state/route.ts CREW_TABS).</p>"
    )
    return rep(s, old_p, new_p)


def edit_crew_board_reassign_menu(s):
    old_p = (
        "<p>Beta (jsdom-tested; app pull requests #2174, #2176 and #2223, "
        "web/src/features/crew/board/reassign.test.tsx ‘offers the other engines on a task that "
        "could not start, and sends nothing before the confirm’, ‘offers every installed engine "
        "the service lists, routed or not, and none that is not installed’ and ‘stays "
        "unreachable only when the service lists no other installed engine’, ‘sends one POST "
        "naming the engine, by keyboard, and says its lead is asked’, ‘shows the service’s "
        "refusal and keeps the task’ and ‘is off, with its reason, on a task that did start’, "
        "and model.test.ts ‘draws Cancel and Re-run checks only for a task they could apply to, "
        "enabled by the write state, and the rest inert’; the service is "
        "crates/orbyn-core/src/crew/retry_start.rs crew_reassign, tested by "
        "crates/orbyn-core/src/crew/tests/reassign.rs "
        "an_engine_that_cannot_take_the_task_changes_nothing and "
        "a_card_dropped_on_another_engine_is_cancelled_and_the_lead_names_that_engine, and "
        "crates/orbynd/src/routes/crew_retry_tests.rs "
        "a_reassign_needs_the_engine_in_its_body_and_refuses_an_unknown_task_and_a_task_that_did_start). "
        "This draws the Taskboard with the menu of one card open, a task that could not start "
        "(CardMenu.tsx cardItems and reassignItems). The menu lists Cancel (from the card’s own "
        "can_cancel flag; “Re-run checks” appears only when can_rerun is set), then one “Start "
        "on &lt;engine&gt;” for each installed engine the service reports (the composer picker’s "
        "list, routed or not) other than the card’s own (the card is on codex, so “Start on "
        "claude” and “Start on opencode”; the tests assert no “Start on codex” and none for an "
        "engine that is not installed, here gemini), then the items that are still Planned, "
        "drawn off with the word Planned: Message into a lane, Add reviewer lane, Answer a "
        "worker’s question (a needs_person card only) and Propose a check. On a task that did "
        "start the menu says “Reassign engine” off, with “Only a task that could not start” "
        "(asserted); with no other installed engine it says “No other engine is listed” "
        "(asserted). Choosing an item opens a confirm, “Start this task on another engine?”, "
        "“This task is cancelled and its lead is asked to start it again on the engine you "
        "chose.”, button Reassign, and nothing is sent before it (asserted: no POST). Confirming "
        "sends POST /api/crew/tasks/{id}/reassign with {\"engine\":\"opencode\"} and the card "
        "says “Cancelled. Its lead is asked to start it again.” (asserted); when the lead’s "
        "queue refused the message it says “Cancelled. Its lead could not be asked: start it "
        "again yourself.” (TaskWrite.tsx, not asserted). The confirm, the result line and the "
        "refusal are not drawn here. What the service does: it does not start the task on that "
        "engine. It is the person’s write (local only, Crew Preview on, else 404; no agent tool "
        "reaches it) and it is allowed only for a task whose worker never ran (derived as "
        "could-not-start). The named engine must be installed, on, signed in and allowed to run "
        "crew workers, and not the one that refused. Then it makes the person’s cancel (audit "
        "rows first, leases released) and tells the lead, through its queue, to start the task "
        "again with crew_start on that engine. It refuses with 409 task_busy: a task that did "
        "start (“This task did start, so it cannot be retried on another engine.”), a background "
        "run (“A background run is not retried here. Start a new run with Run now.”), an engine "
        "that cannot take it or is the one that refused (“That engine is not set up to run crew "
        "workers, or it is the one that refused. Pick another, or dismiss this task.”), and a "
        "task another window already cancelled (“This task was already cancelled, so nothing was "
        "started again.”); 404 for an unknown task; 400 for a body with no engine or with any "
        "other field. A refusal changes nothing "
        "(an_engine_that_cannot_take_the_task_changes_nothing). The refusal text in the web "
        "test, “That engine is not allowed to run crew workers.”, is the mock’s, not the "
        "service’s. Limits: nothing ran against a real engine or a real run. The web tests use "
        "the mock API (web/mock/board.ts); the service tests use scripted engines and make the "
        "refused start by moving a routed task to needs_person in the store "
        "(refused_after_routing), and no test pairs the web with the service. Not settled from "
        "the source: the web gates Cancel and Re-run checks in a window open from another "
        "computer, but cardItems does not gate the Start on items, and what the local-only "
        "service answers a remote caller of this route was not read. The pointer drag onto an "
        "engine chip is not built: crew-board-drag stays Planned. Sample data: tasks, engines, "
        "counts and times are examples (the cards are the mock’s crew-could-not-start). Pass 268 "
        "(app origin/main 41f0a5b5f). Pass 278 (app origin/main 1fecc76e6).</p>"
    )
    new_p = (
        f"<p>Beta (jsdom-tested + Rust core/route tests; app pull requests #2174, #2176, #2223, "
        f"and Pass 556 reconciliation {PIN_LONG}). Originally drawn for a card that could not "
        "start (with the earlier “Start on &lt;engine&gt;” items shown in this mockup), "
        "CardMenu.tsx now renders a single “Reassign engine” item that opens ReassignPicker "
        "(frame crew-card-reassign) on both could_not_start cards and active non-final tasks "
        "(FlowCard.can_reassign). On an active started task, picking an engine opens the single "
        "“Stop and reassign this task?” confirm (kept as “Start this task on another engine?” "
        "for could_not_start), shows an optimistic busy row (“Reassigning to &lt;engine&gt;…”) "
        "that reverts via WriteStatus alert on refusal, and highlights the card for 2 s with "
        "data-moved / .bd-card-moved (cleaned up on unmount). Reassign engine is disabled with "
        "its reason only on finished tasks (“Task has already finished”), remote computers (“Not "
        "available from another computer”), busy writes (“Waiting for the answer”), or when no "
        "other engine is listed (“No other engine is listed”). Verified in "
        "web/src/features/crew/board/reassign.test.tsx (‘is one menu item that opens the writer "
        "picker, and sends nothing before the confirm (frame acp-status-crew-writer-picker)’, "
        "‘shows an optimistic busy row while reassigning and reverts via WriteStatus alert on "
        "refusal’, ‘is enabled on an active started task with stop-and-reassign confirm copy, "
        "and highlights moved for 2s’, ‘clears the 2s moved timer cleanly on unmount’, and ‘is "
        "off with its reason on a finished task and on a remote computer’), model.test.ts (‘draws "
        "Cancel and Re-run checks only for a task they could apply to, enabled by the write "
        "state, and the rest inert’), ReassignPicker.test.tsx, and a11yReassign.test.tsx. In "
        "crates/orbyn-core/src/crew/retry_start.rs, crew_reassign accepts either could_not_start "
        "or non-final non-background tasks (preserving task, run, brief, result, and worker "
        "thread rows on cancel and asking the lead to run crew_start on the chosen engine) while "
        "refusing finished tasks, background runs, the current engine, or missing facts.run with "
        "409 task_busy; tested in crates/orbyn-core/src/crew/tests/reassign.rs "
        "(a_running_task_is_reassigned_preserving_history_and_telling_the_lead, "
        "a_passed_task_cannot_be_reassigned_and_has_can_reassign_false) and "
        "crates/orbynd/src/routes/crew_retry_tests.rs "
        "(a_reassign_needs_the_engine_in_its_body_and_refuses_an_unknown_task_and_a_task_that_did_start, "
        "updated in #2995 to cover running without usable engines plus cancelled, stopped, and "
        "passed 409 refusals). The pointer drag onto an engine chip stays Planned "
        "(crew-board-drag). Sample data: tasks, engines, counts, and times are examples.</p>"
    )
    return rep(s, old_p, new_p)


def edit_crew_board_moved(s):
    old_p = (
        "<p>When Crew moves a card, the card is outlined for two seconds in the new column and "
        "the old column’s count changes. Here the tests task has just moved from Running to "
        "Verifying. With reduced motion the outline appears without the move. The motion is on "
        "the Motion page. Planned: the live move and the outline are target design, like dragging "
        "a card. Pass 217 note. The Crew tab strip draws Review between Inbox and Flow, as the "
        "app does since #1930 (web/src/product/state/route.ts CREW_TABS; the tab order is "
        "asserted by web/src/features/crew/autopilot/approvals/pages.test.tsx “Crew Preview off” "
        "and web/src/features/crew/needsyou/inbox.test.tsx “the Inbox tab of the Crew page”). "
        "Re-read at origin/main c19f895d9 (git show only, the app checkout never moved; tests "
        "read, not run).</p>"
    )
    new_p = (
        "<p>When Crew moves a card, the card is outlined for two seconds in the new column and "
        "the old column’s count changes. Here the tests task has just moved from Running to "
        "Verifying. With reduced motion the outline appears without the move. The motion is on "
        "the Motion page. Pass 556 (orbyn-engineering#2995, merge 4d71b51b0): the 2-second "
        ".bd-card-moved / data-moved=\"true\" highlight is now shipped on reassigned cards "
        "(web/src/features/crew/board/BoardView.tsx and board.css, respecting "
        "prefers-reduced-motion: reduce; tested in reassign.test.tsx ‘is enabled on an active "
        "started task with stop-and-reassign confirm copy, and highlights moved for 2s’ and "
        "‘clears the 2s moved timer cleanly on unmount’), while general column-to-column live "
        "move animations across board state changes remain Planned, like dragging a card "
        "(crew-board-drag). Pass 217 note: the Crew tab strip draws Review between Inbox and "
        "Flow (web/src/product/state/route.ts CREW_TABS).</p>"
    )
    return rep(s, old_p, new_p)


def edit_crew_board_drag(s):
    old_p = (
        "<p>Planned: a pointer drag is not built and is not for the beta. What is built is the "
        "keyboard and menu way to the second of the two drops below: the card’s menu, on a task "
        "that could not start, lists “Start on &lt;engine&gt;” for each other engine the board "
        "names and asks first (frame crew-board-reassign-menu; app pull requests #2174 and "
        "#2176; reassign.test.tsx ‘offers the other engines on a task that could not start, and "
        "sends nothing before the confirm’ and ‘sends one POST naming the engine, by keyboard, "
        "and says its lead is asked’). Nothing in web/src/features/crew/board/ handles a drag or "
        "a drop, the engine chips are filters, and cancelling stays a menu item (“Cancel”, with "
        "its confirm), so neither drop is built. The design drawn here: a person will be able to "
        "drag a card in two ways: onto Stopped · Cancelled to cancel it (a confirmation follows), "
        "or onto an engine chip to reassign. Every other column dims: nothing can be dropped "
        "there, because Crew moves cards by what the work does, never by hand. The card follows "
        "the pointer with a shadow, and Escape drops it back. Pass 217 note. The Crew tab strip "
        "draws Review between Inbox and Flow, as the app does since #1930 "
        "(web/src/product/state/route.ts CREW_TABS; the tab order is asserted by "
        "web/src/features/crew/autopilot/approvals/pages.test.tsx “Crew Preview off” and "
        "web/src/features/crew/needsyou/inbox.test.tsx “the Inbox tab of the Crew page”). "
        "Re-read at origin/main c19f895d9 (git show only, the app checkout never moved; tests "
        "read, not run). Pass 268 (app origin/main 41f0a5b5f).</p>"
    )
    new_p = (
        "<p>Planned: a pointer drag is not built and is not for the beta. Pass 556 "
        "(orbyn-engineering#2995, merge 4d71b51b0): menu-based reassignment now supports active "
        "non-final tasks (FlowCard.can_reassign) as well as could_not_start tasks via “Reassign "
        "engine” and ReassignPicker (frames crew-card-reassign and crew-board-reassign-menu), "
        "with “Stop and reassign this task?” confirmation, an optimistic “Reassigning to "
        "&lt;engine&gt;…” row, and a 2 s data-moved highlight. Nothing in "
        "web/src/features/crew/board/ handles a pointer drag or a drop, the engine chips stay "
        "filters, and cancelling stays a menu item (“Cancel”, with its confirm), so neither drop "
        "is built. The design drawn here: a person will be able to drag a card in two ways: onto "
        "Stopped · Cancelled to cancel it (a confirmation follows), or onto an engine chip to "
        "reassign. Every other column dims: nothing can be dropped there, because Crew moves "
        "cards by what the work does, never by hand. The card follows the pointer with a shadow, "
        "and Escape drops it back. Pass 217 note: the Crew tab strip draws Review between Inbox "
        "and Flow (web/src/product/state/route.ts CREW_TABS).</p>"
    )
    return rep(s, old_p, new_p)


def main():
    t = open(CD, encoding="utf-8", newline="").read()

    if t.count(PIN) == len(TARGET_IDS):
        print("Pass 556: already applied (0 changes)")
        sys.exit(0)

    t = edit_doc(
        t,
        "crew-card-reassign",
        edit_crew_card_reassign,
        expected_h2_after=REASSIGN_H2_NEW,
        expected_tag_reps=[(REASSIGN_H2_OLD, REASSIGN_H2_NEW)],
    )
    t = edit_doc(t, "crew-board-reassign-menu", edit_crew_board_reassign_menu)
    t = edit_doc(t, "crew-board-moved", edit_crew_board_moved)
    t = edit_doc(t, "crew-board-drag", edit_crew_board_drag)

    assert t.count(PIN) == len(TARGET_IDS), (PIN, t.count(PIN))
    reassign_menu_sec = sec(t, "crew-board-reassign-menu")
    assert "Only a task that could not start" not in reassign_menu_sec
    assert "is off, with its reason, on a task that did start" not in reassign_menu_sec
    assert "This task did start, so it cannot be retried on another engine." not in reassign_menu_sec
    assert "cardItems does not gate the Start on items" not in reassign_menu_sec
    assert "<h2>Reassign engine (Planned)</h2>" not in sec(t, "crew-card-reassign")
    assert "&amp;lt;" not in t and "&amp;gt;" not in t and "&amp;amp;" not in t, "double-escaped entity"

    ids = re.findall(r'<section id="([^"]+)"', t)
    assert len(ids) == len(set(ids)) == 677, (len(ids), len(set(ids)))
    all_ids = re.findall(r'<section\b[^>]*\bid="([^"]+)"', t)
    assert len(all_ids) == len(set(all_ids)) == 677, "duplicate section ids"

    bad_bal = [i for i in ids if bal(sec(t, i)) != 0]
    assert bad_bal == EXPECTED_BAD_BAL, ("unexpected bad_bal", bad_bal)
    for tid in TARGET_IDS:
        assert bal(sec(t, tid)) == 0, ("target bad_bal", tid)
    doc_bal = bal(t)
    assert doc_bal == 34, ("unexpected doc_bal", doc_bal)

    size_bytes = len(t.encode("utf-8"))
    assert size_bytes < 16_600_000, ("size guard", size_bytes)

    if DRY:
        print(
            f"dry run ok: {size_bytes} bytes, {len(ids)} sections, doc_bal={doc_bal}, bad_bal={bad_bal}"
        )
        sys.exit(0)

    open(CD, "w", encoding="utf-8", newline="").write(t)
    print(
        f"Pass 556 applied: {size_bytes} bytes, {len(ids)} sections, doc_bal={doc_bal}, bad_bal={bad_bal}"
    )


if __name__ == "__main__":
    main()
