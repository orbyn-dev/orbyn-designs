#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 537: reconcile autonomy-thresholds and 12 sibling autonomy-* frames in
artifacts/crew-designs.html with shipped orbyn-engineering#2973 (merge 86a02c9c5).
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CD = os.path.join(ROOT, "artifacts", "crew-designs.html")
DRY = "--dry-run" in sys.argv

PIN_2973 = "Pass 537 (app #2973, merge 86a02c9c5)"

AUTONOMY_LEAD_OLD = (
    "Your Autopilot mode is the ceiling: no area goes higher. An area is the first two folders of a path, "
    "such as web/app. For each area Crew counts merges and reverts over a rolling window. If an area whose "
    "ceiling is Full has at least 5 merges in the window and at least 2 of them reverted, it drops to On "
    "and says why; it returns when its record recovers. Below 5 merges the row says “Not enough data” and "
    "nothing changes. Escapes are not measured. These thresholds are Proposed."
)

AUTONOMY_LEAD_NEW = (
    "Your Autopilot mode is the ceiling: no area goes higher. An area is the first two folders of a path, "
    "such as web/app. Under a Full ceiling, each area starts on On and earns Full after 10 consecutive "
    "clean merges in 30 days. Any revert, confirmed escape, or requested change drops it to On and says "
    "why; it returns when its record recovers. These thresholds are Proposed."
)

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


def edit_doc(t, i, fn, allow_preexisting_bad_bal=False):
    o = sec(t, i)
    h2_before = re.search(r"<h2>.*?</h2>", o, re.S).group(0)
    tags_before = tag_seq(o)
    bal_before = bal(o)
    s = fn(o)
    h2_after = re.search(r"<h2>.*?</h2>", s, re.S).group(0)
    assert h2_after == h2_before, (i, "heading changed", h2_after)
    if allow_preexisting_bad_bal:
        assert tag_seq(s) == tags_before, (i, "HTML tags changed in bad_bal section")
        assert bal(s) == bal_before, (i, "balance changed", bal_before, bal(s))
    else:
        assert bal(s) == 0, (i, "unbalanced HTML", bal(s))
    return rep(t, o, s)


def _update_sibling_shared(s):
    s = rep(s, AUTONOMY_LEAD_OLD, AUTONOMY_LEAD_NEW)
    s = rep(s, "Window: 14 days", "Window: 30 days")
    return s


def edit_autonomy_thresholds(s):
    s = rep(
        s,
        "The defaults that decide when an area drops and when it returns, read-only, each marked Proposed "
        "because Engineering sets the real values; they are not read from the repo file. Earning upward is "
        "Post-beta. The back link to Autopilot by area is built (app pull request #618). Sample: areas, "
        "counts, dates and thresholds are examples, and the thresholds are Proposed defaults that Engineering "
        "sets. The Return when row now states the Lead’s rule (10 merged crew tasks in 30 days, no escape, "
        "revert or requested change; not Proposed any more). Earn upward is Post-beta (autonomy-promoted). "
        "Pass 447 (restore 10 in 30).",
        "The defaults that decide when an area earns Full, drops to On, and returns, read-only, each marked "
        "Proposed because Engineering sets the real values; they are not read from the repo file. The back "
        "link to Autopilot by area is built (app pull request #618). Reconciled with #2973 (merge 86a02c9c5) "
        "across web/src/features/crew/autopilot/approvals/AutonomyThresholds.tsx, "
        "crates/orbyn-core/src/crew/autopilot/areas/mod.rs (WINDOW_DAYS = 30, PROMOTE_WINDOW_DAYS = 30, "
        "PROMOTE_MERGES = 10, MIN_MERGES = 10, TRIP_REVERTS = 1, RECOVERY_DAYS = 30, RECOVERY_MERGES = 10), "
        "and web/src/features/crew/autopilot/approvals/areas.test.tsx (describe “autonomy-thresholds”): "
        "Earn Full replaces Earn upward (removing the Post-beta pill), all five thresholds read Proposed, "
        "and An escape counts confirmed escapes in the window. Sample: areas, counts, dates and thresholds "
        f"are examples, and the thresholds are Proposed defaults that Engineering sets. {PIN_2973}.",
    )
    s = rep(
        s,
        '<div class="cwdlgx">'
        '<div class="setrow"><div><b>Window</b><small>How far back Crew counts merges and reverts for an area.</small></div><span class="sv ro">14 days · Proposed</span></div>'
        '<div class="setrow"><div><b>Merges needed</b><small>Below this many merges in the window an area says “Not enough data” and nothing changes.</small></div><span class="sv ro">5 · Proposed</span></div>'
        '<div class="setrow"><div><b>Demote when</b><small>An area whose ceiling is Full drops to On. A ceiling of On or Off is never changed.</small></div><span class="sv ro">5 merges, 2 reverted · Proposed</span></div>'
        '<div class="setrow"><div><b>Return when</b><small>A demoted area goes back to Full once 10 merged crew tasks have landed in 30 days with no escape, revert or requested change. Any escape or revert starts the count again. Checked at a merge; counts only.</small></div><span class="sv ro">10 merges in 30 days</span></div>'
        '<div class="setrow"><div><b>Earn upward</b><small>An area on On moves to Full after a clean record. Never above your ceiling.</small></div><span class="sv ro">20 merges in 30 days · Proposed<span class="cwpv">Post-beta</span></span></div>'
        "</div>",
        '<div class="cwdlgx">'
        '<div class="setrow"><div><b>Window</b><small>How far back Crew counts merges, reverts, and confirmed escapes for an area.</small></div><span class="sv ro">30 days · Proposed</span></div>'
        '<div class="setrow"><div><b>Earn Full</b><small>An area starts on On under a Full ceiling and earns Full once it has 10 clean merges in a row over 30 days.</small></div><span class="sv ro">10 clean merges, 30 days · Proposed</span></div>'
        '<div class="setrow"><div><b>Merges needed</b><small>Below this many merges in the window an area says “Not enough data” and nothing changes.</small></div><span class="sv ro">10 · Proposed</span></div>'
        '<div class="setrow"><div><b>Demote when</b><small>An area on Full drops to On on any revert, confirmed escape, or requested change in the window. A ceiling of On or Off is never changed.</small></div><span class="sv ro">1 reverted, escape, or requested change · Proposed</span></div>'
        '<div class="setrow"><div><b>Return when</b><small>A demoted area goes back to Full once it reaches 10 clean merges in a row within 30 days since the lowering, with zero reverts, escapes, or requested changes.</small></div><span class="sv ro">10 clean merges, 30 days · Proposed</span></div>'
        "</div>",
    )
    s = rep(
        s,
        "<span>An escape</span><b>Not measured</b>",
        "<span>An escape</span><b>A confirmed escape in the window; resets the clean streak and drops Full to On</b>",
    )
    return s


def edit_autonomy_tripped(s):
    s = _update_sibling_shared(s)
    s = rep(
        s,
        "When an area has at least 5 merges in the window and at least 2 of them reverted, and the repo "
        "ceiling is Full, the area drops to On by itself, and the row says when and why in the same line: "
        "“Demoted Sat 7 Nov, 15:36: 2 reverts in 14 days”. That area moves and every other area keeps its "
        "mode. The effect is one thing: a High risk diff in web/auth waits for you at the merge gate; Low "
        "and Medium still merge by themselves, and the risk tier itself is unchanged. The panel gives the "
        "record, what changed and when the area returns, and offers Override…. It does not name the reverts "
        "or say who reverted them, because the service does not report that: “Open the two reverts” is "
        "Planned. Sample: areas, counts, dates and thresholds are examples, and the thresholds are Proposed "
        "defaults that Engineering sets. The “It returns when” line now states the Lead’s return rule "
        "(10 merged crew tasks in 30 days); it had read 14 days and 5 merges. Pass 447 (restore 10 in 30).",
        "Under #2973 (merge 86a02c9c5, crates/orbyn-core/src/crew/autopilot/areas/mod.rs: WINDOW_DAYS = 30, "
        "MIN_MERGES = 10, TRIP_REVERTS = 1, RECOVERY_DAYS = 30, RECOVERY_MERGES = 10), when an area on Full "
        "has at least 10 merges in the 30-day window and any revert, confirmed escape, or requested change, "
        "it drops to On by itself and the row says when and why in the same line: “Demoted Sat 7 Nov, 15:36: "
        "2 reverts in 14 days”. That area moves and every other area keeps its mode. The effect is one "
        "thing: a High risk diff in web/auth waits for you at the merge gate; Low and Medium still merge by "
        "themselves, and the risk tier itself is unchanged. The panel gives the record (“a trip needs 10 "
        "merges and 1 reverted”), what changed, and when the area returns (“30 days have passed since the "
        "last revert with none, and 10 merges since then with none reverted (Proposed)”), and offers "
        "Override…. It does not name the reverts or say who reverted them, because the service does not "
        "report that: “Open the two reverts” is Planned. Verified in "
        "web/src/features/crew/autopilot/approvals/areas.test.tsx (describe “autonomy-tripped”); note that "
        "the existing crew-areas-tripped scenario fixture in web/mock/crew.ts still carries 14 days and "
        "escapes: null (Not measured) for fixture compatibility while crew_escapes and the 30-day / "
        "10-merge rules are live in AutonomyAreas.tsx. Sample: areas, counts, dates and thresholds are "
        f"examples, and the thresholds are Proposed defaults that Engineering sets. {PIN_2973}.",
    )
    s = rep(
        s,
        "<span>The record</span><b>2 reverts in 14 days, in 9 merges (a trip needs 5 merges and 2 reverted)</b>",
        "<span>The record</span><b>2 reverts in 14 days, in 9 merges (a trip needs 10 merges and 1 reverted)</b>",
    )
    s = rep(
        s,
        "<span>It returns when</span><b>10 merged crew tasks land in 30 days with no escape, revert or requested change; any escape or revert starts the count again</b>",
        "<span>It returns when</span><b>30 days have passed since the last revert with none, and 10 merges since then with none reverted (Proposed)</b>",
    )
    return s


def edit_autonomy_demoted_ceiling_lowered(s):
    s = _update_sibling_shared(s)
    s = rep(
        s,
        "The page does not say when the ceiling was lowered, because the service does not report it. "
        "Sample: areas, counts, dates and thresholds are examples, and the thresholds are Proposed defaults "
        "that Engineering sets.",
        "The page does not say when the ceiling was lowered, because the service does not report it. "
        "Reconciled with #2973 (merge 86a02c9c5, AutonomyAreas.tsx and areas.test.tsx describe "
        "“autonomy-demoted-ceiling-lowered”): while crew_escapes and the 30-day / 10-merge rules "
        "(WINDOW_DAYS = 30, PROMOTE_MERGES = 10, MIN_MERGES = 10, TRIP_REVERTS = 1) are live in "
        "AutonomyAreas.tsx, the existing crew-areas-ceiling-off scenario fixture in web/mock/crew.ts still "
        "carries 14 days and escapes: null (Not measured) on its sample rows for fixture compatibility. "
        "Sample: areas, counts, dates and thresholds are examples, and the thresholds are Proposed defaults "
        f"that Engineering sets. {PIN_2973}.",
    )
    return s


def edit_autonomy_recovering(s):
    s = _update_sibling_shared(s)
    s = rep(
        s,
        "While an area is lowered the row counts toward its return in plain counts, never a bar: Lead ruling "
        "(orbyn-engineering#2748): a demoted area returns to your ceiling once 10 merged crew tasks have "
        "landed in 30 days with no escape, revert or requested change; any escape or revert starts the count "
        "again. It is checked at a merge, and it is counts only. Escapes are not measured, so the Escaped "
        "column still reads Not measured and the count resets on a revert or a requested change. While an area "
        "is lowered the row counts toward its return in plain counts, never a bar: the clean merged crew tasks "
        "in the last 30 days, out of the 10 needed. Any escape or revert starts the count again, and the "
        "panel says so. The page does not say when the count last started, because the service does not "
        "report it. Override… is on the panel. Sample: areas, counts, dates and thresholds are examples, and "
        "the thresholds are Proposed defaults that Engineering sets. Pass 447 (restore 10 in 30).",
        "While an area is lowered the row counts toward its return in plain counts, never a bar: under #2973 "
        "(merge 86a02c9c5, crates/orbyn-core/src/crew/autopilot/areas/mod.rs: RECOVERY_DAYS = 30, "
        "RECOVERY_MERGES = 10), a demoted area returns to Full once it reaches 10 clean merges in a row "
        "within 30 days with zero reverts, confirmed escapes, or requested changes; any revert, confirmed "
        "escape, or requested change resets the count. Confirmed escapes are live via crew_escapes and shown "
        "in the Escaped column when present (“Not measured” when absent). Note that the existing "
        "crew-areas-recovering scenario fixture in web/mock/crew.ts still carries 14 days / 5 merges and "
        "escapes: null (Not measured) for fixture compatibility (areas.test.tsx describe "
        "“autonomy-recovering”), while AutonomyAreas.tsx and this frame show the live 30-day / 10-merge "
        "rule. The page does not say when the count last started, because the service does not report it. "
        "Override… is on the panel. Sample: areas, counts, dates and thresholds are examples, and the "
        f"thresholds are Proposed defaults that Engineering sets. {PIN_2973}.",
    )
    return s


def edit_autonomy_criteria_met(s):
    s = _update_sibling_shared(s)
    s = rep(
        s,
        "Lead ruling (orbyn-engineering#2748): a demoted area returns to your ceiling once 10 merged crew "
        "tasks have landed in 30 days with no escape, revert or requested change; any escape or revert starts "
        "the count again. It is checked at a merge, and it is counts only. Escapes are not measured, so the "
        "Escaped column still reads Not measured and the count resets on a revert or a requested change. The "
        "criteria are met, and the area has not returned yet. The restore is checked at a merge in that area, "
        "not on a clock, so there can be a gap between meeting the criteria and the row changing. The row "
        "says “Criteria met; returns at the next merge”, and until then a High risk diff in web/auth still "
        "waits for you at the merge gate. Override… is on the panel. Sample: areas, counts, dates and "
        "thresholds are examples, and the thresholds are Proposed defaults that Engineering sets. Pass 447 "
        "(restore 10 in 30).",
        "Under #2973 (merge 86a02c9c5, crates/orbyn-core/src/crew/autopilot/areas/mod.rs: RECOVERY_DAYS = 30, "
        "RECOVERY_MERGES = 10), a demoted area returns to Full once it reaches 10 clean merges in a row "
        "within 30 days with zero reverts, confirmed escapes, or requested changes; any revert, confirmed "
        "escape, or requested change resets the count. Confirmed escapes are live via crew_escapes and shown "
        "in the Escaped column when present (“Not measured” when absent). The criteria are met, and the area "
        "has not returned yet. The restore is checked at a merge in that area, not on a clock, so there can "
        "be a gap between meeting the criteria and the row changing. The row says “Criteria met; returns at "
        "the next merge”, and until then a High risk diff in web/auth still waits for you at the merge gate. "
        "Note that the existing crew-areas-criteria-met scenario fixture in web/mock/crew.ts still carries "
        "14 days / 5 needed and escapes: null (Not measured) for fixture compatibility (areas.test.tsx "
        "describe “autonomy-criteria-met”), while the 30-day / 10-merge rules are live in AutonomyAreas.tsx. "
        "Override… is on the panel. Sample: areas, counts, dates and thresholds are examples, and the "
        f"thresholds are Proposed defaults that Engineering sets. {PIN_2973}.",
    )
    return s


def edit_autonomy_restored(s):
    s = _update_sibling_shared(s)
    s = rep(
        s,
        "Lead ruling (orbyn-engineering#2748): a demoted area returns to your ceiling once 10 merged crew "
        "tasks have landed in 30 days with no escape, revert or requested change; any escape or revert starts "
        "the count again. It is checked at a merge, and it is counts only. Escapes are not measured, so the "
        "Escaped column still reads Not measured and the count resets on a revert or a requested change. At "
        "the first merge after the criteria are met the area returns to the repo ceiling and the row says "
        "when: “Restored Sat 21 Nov, 16:10 at a merge”. The history is kept: the dashboard shows each change "
        "of mode with its reason. Override… is on the panel. Sample: areas, counts, dates and thresholds are "
        "examples, and the thresholds are Proposed defaults that Engineering sets. Pass 447 (restore 10 in 30).",
        "Under #2973 (merge 86a02c9c5, crates/orbyn-core/src/crew/autopilot/areas/mod.rs: RECOVERY_DAYS = 30, "
        "RECOVERY_MERGES = 10), a demoted area returns to Full once it reaches 10 clean merges in a row "
        "within 30 days with zero reverts, confirmed escapes, or requested changes; any revert, confirmed "
        "escape, or requested change resets the count. Confirmed escapes are live via crew_escapes and shown "
        "in the Escaped column when present (“Not measured” when absent). At the first merge after the "
        "criteria are met the area returns to the repo ceiling and the row says when: “Restored Sat 21 Nov, "
        "16:10 at a merge”. The history is kept: the dashboard shows each change of mode with its reason. "
        "Note that the existing crew-areas-restored scenario fixture in web/mock/crew.ts still carries "
        "window_days: 14 and escapes: null (Not measured) for fixture compatibility (areas.test.tsx describe "
        "“autonomy-restored”), while the 30-day / 10-merge rules are live in AutonomyAreas.tsx. Override… is "
        "on the panel. Sample: areas, counts, dates and thresholds are examples, and the thresholds are "
        f"Proposed defaults that Engineering sets. {PIN_2973}.",
    )
    return s


def edit_autonomy_empty(s):
    s = _update_sibling_shared(s)
    s = rep(
        s,
        "Nothing is demoted and nothing changes; the first merges show up as rows that say “No change until "
        "there is data”. Sample: areas, counts, dates and thresholds are examples, and the thresholds are "
        "Proposed defaults that Engineering sets.",
        "Nothing is demoted and nothing changes; under a Full ceiling in #2973 (merge 86a02c9c5, "
        "AutonomyAreas.tsx and areas/mod.rs), new areas start on On and earn Full after 10 consecutive clean "
        "merges in 30 days, while areas under MIN_MERGES = 10 stay unchanged. Verified in "
        "web/src/features/crew/autopilot/approvals/areas.test.tsx (describe “autonomy-empty”, checking "
        "Window: 30 days and the empty table header). Sample: areas, counts, dates and thresholds are "
        f"examples, and the thresholds are Proposed defaults that Engineering sets. {PIN_2973}.",
    )
    return s


def edit_autonomy_repos(s):
    s = _update_sibling_shared(s)
    s = rep(
        s,
        "The repo ceiling and the table are the selected repo’s; the window and the thresholds are the same "
        "for every repo. Sample: areas, counts, dates and thresholds are examples, and the thresholds are "
        "Proposed defaults that Engineering sets.",
        "The repo ceiling and the table are the selected repo’s; the 30-day window and the thresholds are the "
        "same for every repo. Reconciled with #2973 (merge 86a02c9c5, AutonomyAreas.tsx and areas.test.tsx "
        "describe “autonomy-repos”): while crew_escapes and the 30-day / 10-merge rules are live in "
        "AutonomyAreas.tsx, the crew-areas sample rows in web/mock/crew.ts still keep 14 days and escapes: "
        "null (Not measured) for fixture compatibility. Sample: areas, counts, dates and thresholds are "
        f"examples, and the thresholds are Proposed defaults that Engineering sets. {PIN_2973}.",
    )
    return s


def edit_autonomy_override(s):
    s = _update_sibling_shared(s)
    s = rep(
        s,
        "Keep the ceiling and Off each ask first, in a warning with an acknowledgement, and a new trip clears "
        "Keep the ceiling: the area then follows the record again. Sample: areas, counts, dates and "
        "thresholds are examples, and the thresholds are Proposed defaults that Engineering sets.",
        "Keep the ceiling and Off each ask first, in a warning with an acknowledgement, and a new trip clears "
        "Keep the ceiling: the area then follows the record again. Reconciled with #2973 (merge 86a02c9c5, "
        "AutonomyAreas.tsx and areas.test.tsx describe “autonomy-override”): the panel reflects MIN_MERGES = "
        "10, TRIP_REVERTS = 1, RECOVERY_DAYS = 30, and RECOVERY_MERGES = 10 while preserving the existing "
        "crew-areas-tripped sample rows (14 days, escapes: null) in web/mock/crew.ts for fixture "
        "compatibility. Sample: areas, counts, dates and thresholds are examples, and the thresholds are "
        f"Proposed defaults that Engineering sets. {PIN_2973}.",
    )
    s = rep(
        s,
        "<span>The record</span><b>2 reverts in 14 days, in 9 merges (a trip needs 5 merges and 2 reverted)</b>",
        "<span>The record</span><b>2 reverts in 14 days, in 9 merges (a trip needs 10 merges and 1 reverted)</b>",
    )
    s = rep(
        s,
        "<span>It returns when</span><b>14 days have passed since the last revert with none, and 5 merges since then with none reverted (Proposed)</b>",
        "<span>It returns when</span><b>30 days have passed since the last revert with none, and 10 merges since then with none reverted (Proposed)</b>",
    )
    return s


def edit_autonomy_overridden(s):
    s = _update_sibling_shared(s)
    s = rep(
        s,
        "The record stays in the row (2 of 9 reverted, 14 days, 9 merges). Sample: areas, counts, dates and "
        "thresholds are examples, and the thresholds are Proposed defaults that Engineering sets.",
        "The record stays in the row (2 of 9 reverted, 14 days, 9 merges). Reconciled with #2973 (merge "
        "86a02c9c5, AutonomyAreas.tsx and areas.test.tsx describe “override choices” / “switching between "
        "overrides”): crew_escapes and the 30-day / 10-merge rules are live in AutonomyAreas.tsx while the "
        "crew-areas-tripped mock rows in web/mock/crew.ts retain 14 days and escapes: null (Not measured) for "
        "fixture compatibility. Sample: areas, counts, dates and thresholds are examples, and the thresholds "
        f"are Proposed defaults that Engineering sets. {PIN_2973}.",
    )
    return s


def edit_autonomy_narrow(s):
    s = _update_sibling_shared(s)
    s = rep(
        s,
        "The panel of a lowered area sits under the cards, and Override… is at the foot (the ledger button "
        "is hidden at this width). Sample: areas, counts, dates and thresholds are examples, and the "
        "thresholds are Proposed defaults that Engineering sets.",
        "The panel of a lowered area sits under the cards, and Override… is at the foot (the ledger button "
        "is hidden at this width). Reconciled with #2973 (merge 86a02c9c5, AutonomyAreas.tsx and "
        "areas.test.tsx describe “autonomy-narrow”): the panel reflects MIN_MERGES = 10, TRIP_REVERTS = 1, "
        "RECOVERY_DAYS = 30, and RECOVERY_MERGES = 10 while the crew-areas-tripped fixture in "
        "web/mock/crew.ts retains 14 days and escapes: null (Not measured) for fixture compatibility. "
        "Sample: areas, counts, dates and thresholds are examples, and the thresholds are Proposed defaults "
        f"that Engineering sets. {PIN_2973}.",
    )
    s = rep(
        s,
        "<span>The record</span><b>2 reverts in 14 days, in 9 merges (a trip needs 5 merges and 2 reverted)</b>",
        "<span>The record</span><b>2 reverts in 14 days, in 9 merges (a trip needs 10 merges and 1 reverted)</b>",
    )
    s = rep(
        s,
        "<span>It returns when</span><b>14 days have passed since the last revert with none, and 5 merges since then with none reverted (Proposed)</b>",
        "<span>It returns when</span><b>30 days have passed since the last revert with none, and 10 merges since then with none reverted (Proposed)</b>",
    )
    return s


def edit_autonomy_override_warning(s):
    s = _update_sibling_shared(s)
    s = rep(
        s,
        "Turning the area Off asks in the same way (autonomy-override-off-warning). Sample: areas, counts, "
        "dates and thresholds are examples, and the thresholds are Proposed defaults that Engineering sets.",
        "Turning the area Off asks in the same way (autonomy-override-off-warning). Reconciled with #2973 "
        "(merge 86a02c9c5, AutonomyAreas.tsx, areaOverride.tsx, and areas.test.tsx): crew_escapes and the "
        "30-day / 10-merge rules are live in AutonomyAreas.tsx while the crew-areas-tripped sample rows in "
        "web/mock/crew.ts retain 14 days and escapes: null (Not measured) for fixture compatibility. Sample: "
        "areas, counts, dates and thresholds are examples, and the thresholds are Proposed defaults that "
        f"Engineering sets. {PIN_2973}.",
    )
    return s


def edit_autonomy_override_off_warning(s):
    s = _update_sibling_shared(s)
    s = rep(
        s,
        "It is logged with the time, it does not raise an area above the ceiling, and the hard-denied list "
        "still applies. Sample: areas, counts, dates and thresholds are examples, and the thresholds are "
        "Proposed defaults that Engineering sets.",
        "It is logged with the time, it does not raise an area above the ceiling, and the hard-denied list "
        "still applies. Reconciled with #2973 (merge 86a02c9c5, AutonomyAreas.tsx, areaOverride.tsx, and "
        "areas.test.tsx describe “autonomy-override”): crew_escapes and the 30-day / 10-merge rules are "
        "live in AutonomyAreas.tsx while the crew-areas-tripped sample rows in web/mock/crew.ts retain 14 "
        "days and escapes: null (Not measured) for fixture compatibility. Sample: areas, counts, dates and "
        f"thresholds are examples, and the thresholds are Proposed defaults that Engineering sets. {PIN_2973}.",
    )
    return s


EDITS = [
    ("autonomy-thresholds", edit_autonomy_thresholds, False),
    ("autonomy-tripped", edit_autonomy_tripped, False),
    ("autonomy-demoted-ceiling-lowered", edit_autonomy_demoted_ceiling_lowered, False),
    ("autonomy-recovering", edit_autonomy_recovering, False),
    ("autonomy-criteria-met", edit_autonomy_criteria_met, False),
    ("autonomy-restored", edit_autonomy_restored, False),
    ("autonomy-empty", edit_autonomy_empty, False),
    ("autonomy-repos", edit_autonomy_repos, False),
    ("autonomy-override", edit_autonomy_override, False),
    ("autonomy-overridden", edit_autonomy_overridden, False),
    ("autonomy-narrow", edit_autonomy_narrow, False),
    ("autonomy-override-warning", edit_autonomy_override_warning, True),
    ("autonomy-override-off-warning", edit_autonomy_override_off_warning, True),
]


def main():
    t = open(CD, encoding="utf-8", newline="").read()

    if t.count(PIN_2973) == len(EDITS):
        print("Pass 537: already applied (0 changes)")
        sys.exit(0)

    for fid, fn, allow_bad in EDITS:
        t = edit_doc(t, fid, fn, allow_preexisting_bad_bal=allow_bad)

    assert t.count(PIN_2973) == len(EDITS), t.count(PIN_2973)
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
    print(f"Pass 537 applied: {size_bytes} bytes, {len(ids)} sections, bad_bal={bad_bal}")


if __name__ == "__main__":
    main()
