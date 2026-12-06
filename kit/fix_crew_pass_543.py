#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 543: reconcile kc4-low-disk-task-row, kc9-skills-added-group-narrow,
watch-flow, watch-flaky, watch-needsyou, background-budget-stopped, and
background-narrow-panel in artifacts/crew-designs.html with shipped
orbyn-engineering#2978 (merge c056474be) and orbyn-engineering#2981
(merge 3a0eb5101). Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CD = os.path.join(ROOT, "artifacts", "crew-designs.html")
DRY = "--dry-run" in sys.argv

PIN_2978 = "Pass 543 (app #2978, merge c056474be)"
PIN_2981 = "Pass 543 (app #2981, merge 3a0eb5101)"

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


def edit_doc(t, i, fn):
    o = sec(t, i)
    h2_before = re.search(r"<h2>.*?</h2>", o, re.S).group(0)
    tags_before = tag_seq(o)
    s = fn(o)
    h2_after = re.search(r"<h2>.*?</h2>", s, re.S).group(0)
    assert h2_after == h2_before, (i, "heading changed", h2_after)
    assert tag_seq(s) == tags_before, (i, "HTML tags changed unexpectedly")
    assert bal(s) == 0, (i, "unbalanced HTML", bal(s))
    for p_match in re.finditer(r"<p\b[^>]*>(.*?)</p>", s, re.S):
        text_only = re.sub(r"<[^>]+>", "", p_match.group(1))
        assert "<" not in text_only and ">" not in text_only, (
            i,
            "unescaped angle bracket in prose",
            text_only,
        )
    return rep(t, o, s)


def edit_kc4_low_disk_task_row(s):
    return rep(
        s,
        "and rows stack below 640 px (kc4-low-disk-task-row-narrow).</p>",
        "and rows stack below 640 px (kc4-low-disk-task-row-narrow). "
        "Reconciled with #2978 (merge c056474be): web/src/features/crew/needsyou/needsyou.css defines "
        f".ny-cleanup {{ text-decoration: none; }} for the Clean up link. {PIN_2978}.</p>",
    )


def edit_kc9_skills_added_group_narrow(s):
    return rep(
        s,
        "and web/e2e/real/crew-proposals.spec.ts. Pass 540 (app #2976, merge 1e561d730).</p>",
        "and web/e2e/real/crew-proposals.spec.ts. Pass 540 (app #2976, merge 1e561d730). "
        "Reconciled with #2978 (merge c056474be): web/src/features/skills/skills.css defines "
        f".skills-group-collapsible {{ min-width: 0; }} for the narrow collapsible group. {PIN_2978}.</p>",
    )


def edit_watch_flow(s):
    return rep(
        s,
        'Designer spec: link a failing watch directly to the Flow task it spawned, and label '
        'oscillating pass/fail checks with a neutral amber "Flaky" pill (watch-flaky) without '
        "creating duplicate Needs you rows. Pass 505.</p>",
        "Built &amp; tested (app #2981, merge 3a0eb5101): BackgroundWatchChange.task_id links a "
        "failing watch directly to its Flow task via \u201cOpen in Flow\u201d "
        "(#/crew/flow/task/&lt;task_id&gt;) alongside \u201cOpen the run\u201d in WatchPanel.tsx and "
        "RunPanel.tsx (watch.test.tsx, run.test.tsx, watchModel.test.ts), and oscillating watches "
        "carry flaky (WatchPanel.tsx, WatchSection.tsx) without creating duplicate Needs you rows "
        "(oscillating_watch_checks_keep_at_most_one_needs_you_row), while the dashed after-merge Flow "
        f"graph loops stay Planned. {PIN_2981}.</p>",
    )


def edit_watch_flaky(s):
    return rep(
        s,
        "Re-read at origin/main c19f895d9 (git show only, the app checkout never moved; tests read, not run).</p>",
        "Re-read at origin/main c19f895d9 (git show only, the app checkout never moved; tests read, not run). "
        "Built &amp; tested (app #2981, merge 3a0eb5101): is_watch_flaky + AutopilotWatchRow.flaky + "
        "BackgroundWatchStatus.flaky now tag oscillating watches with a neutral amber \u201cFlaky\u201d "
        "pill (.ap-chip.ap-chip-am) in WatchPanel.tsx, BackgroundCards, and WatchSection.tsx without "
        "creating duplicate Needs you rows "
        "(an_oscillating_watch_is_marked_flaky_without_marking_a_single_recovery, "
        "oscillating_watch_checks_keep_at_most_one_needs_you_row, watch.test.tsx, WatchSection.test.tsx), "
        "while the 3-run reasoning card and Re-run/Revert/Leave main actions remain Planned. "
        f"{PIN_2981}.</p>",
    )


def edit_watch_needsyou(s):
    return rep(
        s,
        "Re-read at origin/main c19f895d9 (git show only, the app checkout never moved; tests read, not run).</p>",
        "Re-read at origin/main c19f895d9 (git show only, the app checkout never moved; tests read, not run). "
        "Built &amp; tested (app #2981, merge 3a0eb5101): crates/orbyn-core/src/crew/tests/needs_you.rs "
        "(oscillating_watch_checks_keep_at_most_one_needs_you_row) guarantees oscillating watch checks "
        "keep at most one Needs you row alongside the flaky amber pill on watch status and Review Watch "
        f"rows. {PIN_2981}.</p>",
    )


def edit_background_budget_stopped(s):
    return rep(
        s,
        'Designer spec: when a scheduled background run hits its daily run or turn cap, stop cleanly '
        'with a muted "Daily budget reached" status and next-window timestamp (never an error alert); '
        "stack background cards single-column in a 320 px panel (background-narrow-panel). Pass 505.</p>",
        "Built &amp; tested (app #2981, merge 3a0eb5101): scheduled runs reaching their daily cap stop "
        "cleanly without an error wait "
        "(a_scheduled_run_at_the_daily_cap_stops_cleanly_without_an_error_wait, "
        "background_daily_cap_reached), and Background.tsx (CrewRows + BackgroundCards) renders a muted "
        "\u201cDaily budget reached\u201d chip (.ap-chip-dim, never amber/error alert) with the "
        "next-window timestamp while keeping \u201cStopped \u00b7 Budget\u201d for per-run caps "
        "(background.test.tsx, CrewPanelTab.test.tsx), while the Review-queue StoppedBudgetItem row "
        f"drawn here remains unmounted/Planned. {PIN_2981}.</p>",
    )


def edit_background_narrow_panel(s):
    return rep(
        s,
        "the dependency-update tick fires nothing yet because no reader reports one (follow-up #1360), "
        "and the app draws no label for that. Pass 226 note.</p>",
        "the dependency-update tick fires nothing yet because no reader reports one (follow-up #1360), "
        "and the app draws no label for that. Pass 226 note. "
        "Built &amp; tested (app #2981, merge 3a0eb5101): CrewPanelTab.test.tsx "
        "(\u201cshows Daily budget reached as a muted chip with next window in the narrow panel without "
        "an error alert\u201d) and web/src/features/crew/narrowFrames.test.tsx "
        "(\u201cdeclares wrapped card headers and single-column background grids below 640 px\u201d in "
        "autopilot.css) cover the narrow-panel card layout; mounting the right-panel Crew tab itself "
        f"remains Planned. {PIN_2981}.</p>",
    )


EDITS = [
    ("kc4-low-disk-task-row", edit_kc4_low_disk_task_row),
    ("kc9-skills-added-group-narrow", edit_kc9_skills_added_group_narrow),
    ("watch-flow", edit_watch_flow),
    ("watch-flaky", edit_watch_flaky),
    ("watch-needsyou", edit_watch_needsyou),
    ("background-budget-stopped", edit_background_budget_stopped),
    ("background-narrow-panel", edit_background_narrow_panel),
]


def main():
    t = open(CD, encoding="utf-8", newline="").read()

    if t.count(PIN_2978) == 2 and t.count(PIN_2981) == 5:
        print("Pass 543: already applied (0 changes)")
        sys.exit(0)

    for fid, fn in EDITS:
        t = edit_doc(t, fid, fn)

    assert t.count(PIN_2978) == 2, t.count(PIN_2978)
    assert t.count(PIN_2981) == 5, t.count(PIN_2981)
    assert "&amp;lt;" not in t and "&amp;gt;" not in t and "&amp;amp;" not in t, "double-escaped entity"

    ids = re.findall(r'<section id="([^"]+)"', t)
    assert len(ids) == len(set(ids)) == 677, (len(ids), len(set(ids)))
    all_ids = re.findall(r'<section\b[^>]*\bid="([^"]+)"', t)
    assert len(all_ids) == len(set(all_ids)), "duplicate section ids"

    bad_bal = [i for i in ids if bal(sec(t, i)) != 0]
    assert bad_bal == EXPECTED_BAD_BAL, ("unexpected bad_bal", bad_bal)

    size_bytes = len(t.encode("utf-8"))
    assert size_bytes < 16_600_000, ("size guard", size_bytes)

    if DRY:
        print(f"dry run ok: {size_bytes} bytes, {len(ids)} sections, bad_bal={bad_bal}")
        sys.exit(0)

    open(CD, "w", encoding="utf-8", newline="").write(t)
    print(f"Pass 543 applied: {size_bytes} bytes, {len(ids)} sections, bad_bal={bad_bal}")


if __name__ == "__main__":
    main()
