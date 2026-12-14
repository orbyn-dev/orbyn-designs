#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 558: reconcile 2 Crew background sections in artifacts/crew-designs.html
(background-budget-stopped, background-narrow-panel) with shipped
orbyn-engineering#2997 (41affae88, Pass 543 surfacing budget-stopped background
runs in ReviewTab + mounting CrewPanelTab Background cards in PanelHost).
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CD = os.path.join(ROOT, "artifacts", "crew-designs.html")
DRY = "--dry-run" in sys.argv

PIN = "41affae88"

TARGET_IDS = [
    "background-budget-stopped",
    "background-narrow-panel",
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
    open_re = re.compile(r'<section\b[^>]*\bid="%s"[^>]*>' % re.escape(i))
    matches = list(open_re.finditer(t))
    assert len(matches) == 1, (i, len(matches))
    start = matches[0].start()
    depth = 0
    for m in re.finditer(r"<(/?)section\b[^>]*>", t[start:], re.DOTALL):
        depth += -1 if m.group(1) else 1
        if depth == 0:
            return t[start : start + m.end()]
    raise AssertionError((i, "unclosed section"))


def edit_doc(t, i, fn, expected_h2_after, expected_tag_reps=()):
    o = sec(t, i)
    expected_base = o
    for old_tag, new_tag in expected_tag_reps:
        assert expected_base.count(old_tag) == 1, (i, "missing tag_rep", old_tag[:90])
        expected_base = expected_base.replace(old_tag, new_tag, 1)
    tags_expected = tag_seq(expected_base)

    s = fn(o)

    h2_after = re.search(r"<h2>.*?</h2>", s, re.DOTALL).group(0)
    assert h2_after == expected_h2_after, (i, "unexpected h2_after", h2_after)

    assert tag_seq(s) == tags_expected, (i, "HTML tags changed unexpectedly")
    assert bal(s) == 0, (i, "unbalanced HTML", bal(s))
    assert PIN in s and "#2997" in s, (i, "missing PIN")
    for p_match in re.finditer(r"<p\b[^>]*>(.*?)</p>", s, re.DOTALL):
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


BUDGET_H2_OLD = "<h2>A background run that reached its budget (Planned)</h2>"
BUDGET_H2_NEW = "<h2>A background run that reached its budget</h2>"
BUDGET_STAGE_REPS = [
    (
        '<h3>Crew<span class="cwpv">Preview</span><span class="cwpv" title="Planned: not built in the beta">Planned</span></h3>',
        '<h3>Crew<span class="cwpv">Preview</span></h3>',
    ),
    (
        '<span class="on">Review<span class="cwpv" style="height:16px;margin-left:6px;vertical-align:middle" title="Planned: the app’s Review tab (after Inbox, #1930) lists the Review queue only; this view is drawn here and is reached another way">Planned</span></span>',
        '<span class="on">Review</span>',
    ),
    (
        '<div class="rt"><span class="aprk rmd">Medium</span><span class="cwpv" title="Planned: not built in the beta">Planned</span></div>',
        '<div class="rt"><span class="aprk rmd">Medium</span></div>',
    ),
]


def edit_background_budget_stopped(s):
    s = rep(s, BUDGET_H2_OLD, BUDGET_H2_NEW)
    old_p = (
        "<p>A background crew’s budget is set when it is created: turns and minutes for each run. "
        "A run that reaches either one is Stopped with the reason Budget, not Failed, and the "
        "crew shows Stopped · Budget. This review row for it is Planned: the beta reports the "
        "state, not this row. StoppedBudgetItem is exported (index.ts) and unit-tested "
        "(pages.test.tsx “shows a run that reached its budget as Stopped, with what it finished "
        "and no way to raise the budget”), but no screen mounts it at origin/main 83b5c345e (git "
        "grep, pass 165). The row has one action, Open what it finished: the budget is set when "
        "the crew is created and cannot be changed, so the row offers no way to raise it. "
        "Per-crew Autopilot is Planned. Background crews are kept on this device, in the "
        "service’s data folder: not in a repo file and not shared through git. The page no longer "
        "says triggers are not built (origin/main 83b5c345e: Background.tsx and "
        "BackgroundCreate.tsx draw no “Not built yet” chip and no “Triggers not built yet” line; "
        "pages.test.tsx, background.test.tsx and watch.test.tsx assert none). The service starts "
        "runs from the schedule timer, the CI watch, the issue-label listener and the watch timer "
        "(crates/orbyn-core/src/crew/background_listeners.rs, behind Crew Preview); the "
        "dependency-update tick fires nothing yet because no reader reports one (follow-up "
        "#1360), and the app draws no label for that. Pass 217 note. The Crew tab strip draws "
        "Review between Inbox and Flow, as the app does since #1930 "
        "(web/src/product/state/route.ts CREW_TABS; the tab order is asserted by "
        "web/src/features/crew/autopilot/approvals/pages.test.tsx “Crew Preview off” and "
        "web/src/features/crew/needsyou/inbox.test.tsx “the Inbox tab of the Crew page”). The "
        "Planned pill on the Review tab stays: this frame draws a view inside the tab that the "
        "app’s Review tab (it lists the Review queue only) does not draw. Re-read at origin/main "
        "c19f895d9 (git show only, the app checkout never moved; tests read, not run). Built "
        "&amp; tested (app #2981, merge 3a0eb5101): scheduled runs reaching their daily cap stop "
        "cleanly without an error wait (a_scheduled_run_at_the_daily_cap_stops_cleanly_without_an_error_wait, "
        "background_daily_cap_reached), and Background.tsx (CrewRows + BackgroundCards) renders a "
        "muted “Daily budget reached” chip (.ap-chip-dim, never amber/error alert) with the "
        "next-window timestamp while keeping “Stopped · Budget” for per-run caps "
        "(background.test.tsx, CrewPanelTab.test.tsx), while the Review-queue StoppedBudgetItem "
        "row drawn here remains unmounted/Planned. Pass 543 (app #2981, merge 3a0eb5101).</p>"
    )
    new_p = (
        f"<p>Beta (jsdom-tested; app pull request #2997, merge {PIN}): "
        "web/src/features/crew/autopilot/review/{BackgroundReviewSection,ReviewTab}.tsx, "
        "web/src/features/crew/autopilot/approvals/{StoppedItem,CrewSurface,Background}.tsx, and "
        "web/src/features/crew/autopilot/approvals/runFocus.ts ship background run review rows in "
        "the live Review tab. ReviewTab mounts BackgroundReviewSection "
        '(aria-label="Background runs waiting for review") alongside the merge queue and even when '
        "the merge queue is empty, rendering StoppedBudgetItem with real turn/minute spend, "
        '"Stopped · Budget" chip, and "Open what it finished" action (focusing the run via '
        "useRunFocus and navigating to the Background tab), with no Planned pill, no $, no "
        '"Raise the budget", and no fabricated risk, Checks, or Not verified fields; it also '
        'lists non-budget waiting runs with their real state/stop_reason and "Open the run", and '
        'shows "Showing X of Y background runs waiting for review." when truncated. Verified in '
        "web/src/features/crew/autopilot/review/ReviewTab.test.tsx ('renders a budget-stopped run "
        "with real spend, no Planned pill, no $, no Raise the budget, and no fabricated "
        "risk/checks/notVerified', 'renders background_runs even when the merge queue is empty, "
        "and shows Showing X of Y when truncated', 'renders non-budget waiting runs with their "
        "real state/stop_reason, no fabricated fields, and Open the run', and 'wraps long card "
        "text cleanly at &lt;= 640px via .ap-box overflow-wrap'), "
        "web/src/features/crew/autopilot/approvals/run.test.tsx ('opens RunPanel on the asked "
        "project and clears the focus state', 'clears useRunFocus and useWatchFocus when "
        "BackgroundTab has no git project'), and pages.test.tsx ('shows a run that reached its "
        "budget as Stopped, with what it finished and no way to raise the budget'). "
        "From #2981 (merge 3a0eb5101): scheduled runs reaching their daily cap stop cleanly "
        "without an error wait (a_scheduled_run_at_the_daily_cap_stops_cleanly_without_an_error_wait, "
        "background_daily_cap_reached), and Background.tsx (CrewRows + BackgroundCards) renders a "
        'muted "Daily budget reached" chip (.ap-chip-dim, never amber/error alert) with the '
        'next-window timestamp while keeping "Stopped · Budget" for per-run caps '
        "(background.test.tsx, CrewPanelTab.test.tsx). Background crews are kept on this device "
        "in the service’s data folder (not in a repo file or shared through git), with triggers "
        "started by crates/orbyn-core/src/crew/background_listeners.rs behind Crew Preview; the "
        "Crew tab strip draws Review between Inbox and Flow (web/src/product/state/route.ts "
        "CREW_TABS). Per-crew Autopilot and the dependency-update reader (#1360) remain Planned. "
        "Pass 558.</p>"
    )
    s = rep(s, old_p, new_p)
    for old_seg, new_seg in BUDGET_STAGE_REPS:
        s = rep(s, old_seg, new_seg)
    return s


PANEL_H2_OLD = "<h2>Background crews in a 320 px panel (Planned)</h2>"
PANEL_H2_NEW = "<h2>Background crews in a 320 px panel</h2>"
PANEL_STAGE_REPS = [
    (
        '<div class="phd2"><b>Crew</b><span class="cwpv">Preview</span><span class="cwpv" title="Planned: not built in the beta">Planned</span><span class="pha">',
        '<div class="phd2"><b>Crew</b><span class="cwpv">Preview</span><span class="pha">',
    ),
]


def edit_background_narrow_panel(s):
    s = rep(s, PANEL_H2_OLD, PANEL_H2_NEW)
    old_p = (
        "<p>In the side panel each background crew is a small card with its trigger and its state "
        "chip (Needs review amber; Idle and Running the plain outline chip). Runs and settings "
        "open in Crew. Planned. BackgroundCards is exported and unit-tested (pages.test.tsx “is "
        "a small card per crew in the 320 px panel”), but the live app has no Crew tab in the "
        "right panel yet (its tabs are Changes, Browser, Activity, Side chat, Tools, Linked "
        "threads, Review and comments, Devices and Library; the Crew views item in the launcher "
        "is Planned and opens nothing; CrewPanel is sample data), so nothing mounts "
        "BackgroundCards. When the tab is built (lead ruling 30 Nov 2026) it is an icon-only Crew "
        "tab after Side chat, shown only while Crew Preview is on, and Background is its first "
        "live segment; the segmented control shows only the views that work. Per-crew Autopilot "
        "is Planned. Background crews are kept on this device, in the service’s data folder: not "
        "in a repo file and not shared through git. The page no longer says triggers are not "
        "built (origin/main 83b5c345e: Background.tsx and BackgroundCreate.tsx draw no “Not built "
        "yet” chip and no “Triggers not built yet” line; pages.test.tsx, background.test.tsx and "
        "watch.test.tsx assert none). The service starts runs from the schedule timer, the CI "
        "watch, the issue-label listener and the watch timer "
        "(crates/orbyn-core/src/crew/background_listeners.rs, behind Crew Preview); the "
        "dependency-update tick fires nothing yet because no reader reports one (follow-up "
        "#1360), and the app draws no label for that. Pass 226 note. Built &amp; tested (app "
        "#2981, merge 3a0eb5101): CrewPanelTab.test.tsx (“shows Daily budget reached as a muted "
        "chip with next window in the narrow panel without an error alert”) and "
        "web/src/features/crew/narrowFrames.test.tsx (“declares wrapped card headers and "
        "single-column background grids below 640 px” in autopilot.css) cover the narrow-panel "
        "card layout; mounting the right-panel Crew tab itself remains Planned. Pass 543 (app "
        "#2981, merge 3a0eb5101).</p>"
    )
    new_p = (
        f"<p>Beta (jsdom-tested; app pull requests #2981 and #2997, merges 3a0eb5101 and {PIN}): "
        "PanelBody.tsx mounts CrewPanelTab in the right side panel for the icon-only Crew tab "
        "after Side chat (opened via Crew views -&gt; Background in the panel launcher), rendering "
        'Preview, "Open in Crew", the Background segment in Crew views, and BackgroundCards '
        "(Background.tsx) with each background crew’s trigger and state chip (Needs review amber; "
        "Idle and Running outline; and muted “Daily budget reached” .ap-chip-dim with the "
        "next-window timestamp without an error alert). Clicking “Open in Crew” or a card "
        "navigates to #/crew/background (and focuses a watch via useWatchFocus without issuing a "
        "write). Verified in web/src/features/panels/PanelHost.tabs.test.tsx ('mounts "
        "CrewPanelTab with background cards when opened via Crew views -&gt; Background'), "
        "web/src/features/crew/autopilot/approvals/CrewPanelTab.test.tsx ('shows Daily budget "
        "reached as a muted chip with next window in the narrow panel without an error alert'), "
        "web/src/features/crew/autopilot/approvals/pages.test.tsx ('is a small card per crew in "
        "the 320 px panel, with no Planned chip now that it is mounted'), and "
        "web/src/features/crew/narrowFrames.test.tsx ('declares wrapped card headers and "
        "single-column background grids below 640 px'). Background crews are kept on this device "
        "in the service’s data folder (not in a repo file or shared through git), with triggers "
        "started by crates/orbyn-core/src/crew/background_listeners.rs behind Crew Preview. "
        "Per-crew Autopilot and the dependency-update reader (#1360) remain Planned. Pass 558.</p>"
    )
    s = rep(s, old_p, new_p)
    for old_seg, new_seg in PANEL_STAGE_REPS:
        s = rep(s, old_seg, new_seg)
    return s


def main():
    t = open(CD, encoding="utf-8", newline="").read()

    if t.count(PIN) == len(TARGET_IDS):
        print("Pass 558: already applied (0 changes)")
        sys.exit(0)

    base_bal = bal(t)
    assert base_bal == 34, ("unexpected base_bal", base_bal)

    t = edit_doc(
        t,
        "background-budget-stopped",
        edit_background_budget_stopped,
        expected_h2_after=BUDGET_H2_NEW,
        expected_tag_reps=BUDGET_STAGE_REPS,
    )
    t = edit_doc(
        t,
        "background-narrow-panel",
        edit_background_narrow_panel,
        expected_h2_after=PANEL_H2_NEW,
        expected_tag_reps=PANEL_STAGE_REPS,
    )

    assert t.count(PIN) == len(TARGET_IDS), (PIN, t.count(PIN))
    budget_sec = sec(t, "background-budget-stopped")
    panel_sec = sec(t, "background-narrow-panel")
    assert "<h2>A background run that reached its budget (Planned)</h2>" not in budget_sec
    assert "<h2>Background crews in a 320 px panel (Planned)</h2>" not in panel_sec
    assert "no screen mounts it" not in budget_sec
    assert "The Planned pill on the Review tab stays" not in budget_sec
    assert "the live app has no Crew tab in the right panel yet" not in panel_sec
    assert "nothing mounts BackgroundCards" not in panel_sec
    assert "mounting the right-panel Crew tab itself remains Planned" not in panel_sec

    double_esc = "&amp;lt;" in t or "&amp;gt;" in t or "&amp;amp;" in t
    assert not double_esc, "double-escaped entity"

    ids = re.findall(r'<section id="([^"]+)"', t)
    assert len(ids) == len(set(ids)) == 677, (len(ids), len(set(ids)))
    all_ids = re.findall(r'<section\b[^>]*\bid="([^"]+)"', t)
    assert len(all_ids) == len(set(all_ids)) == 677, "duplicate section ids"

    bad_bal = [i for i in ids if bal(sec(t, i)) != 0]
    assert bad_bal == EXPECTED_BAD_BAL, ("unexpected bad_bal", bad_bal)
    for tid in TARGET_IDS:
        assert bal(sec(t, tid)) == 0, ("target bad_bal", tid)
    head_bal = bal(t)
    assert base_bal == head_bal == 34, ("unexpected head_bal", base_bal, head_bal)

    size_bytes = len(t.encode("utf-8"))
    assert size_bytes < 16_600_000, ("size guard", size_bytes)

    if DRY:
        print(
            f"dry run ok: {size_bytes} bytes, unique_ids={len(ids)}, base_bal={base_bal}, head_bal={head_bal}, bad_bal={bad_bal}, double_esc={double_esc}"
        )
        sys.exit(0)

    open(CD, "w", encoding="utf-8", newline="").write(t)
    print(
        f"Pass 558 applied: {size_bytes} bytes, unique_ids={len(ids)}, base_bal={base_bal}, head_bal={head_bal}, bad_bal={bad_bal}, double_esc={double_esc}"
    )


if __name__ == "__main__":
    main()
