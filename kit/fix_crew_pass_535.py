#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 535: reconcile low-disk and autonomy-promoted/dashboard frames in
artifacts/crew-designs.html with shipped app PRs #2972 (merge 135d51e9c) and
#2973 (merge 86a02c9c5).
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CD = os.path.join(ROOT, "artifacts", "crew-designs.html")
DRY = "--dry-run" in sys.argv

PIN_2972 = "Pass 535 (app #2972, merge 135d51e9c)"
PIN_2973 = "Pass 535 (app #2973, merge 86a02c9c5)"

AUTONOMY_LEAD_NEW = (
    "Your Autopilot mode is the ceiling: no area goes higher. An area is the first two folders of a path, "
    "such as web/app. Under a Full ceiling, each area starts on On and earns Full after 10 consecutive "
    "clean merges in 30 days. Any revert, confirmed escape, or requested change drops it to On and says "
    "why; it returns when its record recovers. These thresholds are Proposed."
)

AUTONOMY_LEAD_OLD = (
    "Your Autopilot mode is the ceiling: no area goes higher. An area is the first two folders of a path, "
    "such as web/app. For each area Crew counts merges and reverts over a rolling window. If an area whose "
    "ceiling is Full has at least 5 merges in the window and at least 2 of them reverted, it drops to On "
    "and says why; it returns when its record recovers. Below 5 merges the row says “Not enough data” and "
    "nothing changes. Escapes are not measured. These thresholds are Proposed."
)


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


def edit_doc(t, i, fn, check_h2=True, check_stage=True):
    o = sec(t, i)
    h2_before = re.search(r"<h2>.*?</h2>", o, re.S).group(0)
    stage_before = o.split('<div class="stage">', 1)[1]
    s = fn(o)
    if check_h2:
        h2_after = re.search(r"<h2>.*?</h2>", s, re.S).group(0)
        assert h2_after == h2_before, (i, "heading changed", h2_after)
    if check_stage:
        stage_after = s.split('<div class="stage">', 1)[1]
        assert stage_after == stage_before, (i, "stage changed")
    assert bal(s) == 0, i
    return rep(t, o, s)


def _update_low_disk_shared_prose(s):
    s = rep(
        s,
        "Web built and tested, the service does not send it, so Planned.",
        f"Beta: built and tested in both the service and web ({PIN_2972}).",
    )
    s = rep(
        s,
        "Why it is Planned: nothing in the service produces that row. The guard refuses before anything is "
        "stored, so a refused start leaves no task, no lease and no worker (crew/tests/starts.rs "
        "a_start_under_the_disk_floor_is_refused_with_the_free_space asserts the code, both numbers, the "
        "sentence and that nothing was started), and with no task there is no could-not-start card. "
        "FlowCard (crates/orbyn-contracts/src/crew/flow_board.rs) and NeedsYouItem (crew/needs_you.rs) "
        "have no code, free_bytes or floor_gb; only CrewError carries them. The only source of the three "
        "fields is the web mock (web/mock/board.ts, scenario crew-could-not-start-disk), which the tests "
        "read.",
        "Both FlowCard (crates/orbyn-contracts/src/crew/flow_board.rs) and NeedsYouItem "
        "(crates/orbyn-contracts/src/crew/needs_you.rs) now carry optional code, free_bytes and floor_gb. "
        "When a scoped project’s volume falls below crew_min_free_gb, the service emits a live "
        "NeedsYouItem low-disk pause (id disk-low:{project_id}, kind could_not_start, code disk_low, "
        "dismissible: false, refusing dismissal with CoreError::Invalid and clearing automatically when "
        "space returns; crates/orbyn-core/src/crew/tests/needs_you.rs "
        "live_low_disk_pause_appears_with_structured_fields_and_clears_when_space_returns) and pauses "
        "creating new worktrees while still allowing reuse of existing worktrees "
        "(crates/orbyn-core/src/crew/tests/worktree.rs "
        "new_worktrees_are_paused_when_free_disk_falls_below_crew_min_free_gb). On the web "
        "(web/src/features/crew/needsyou/lowDisk.ts, NeedsYou.tsx, useNeedsYou.ts, needsyou.css), both "
        "refused task rows (Clean up link to #/settings/maintenance and Dismiss) and live project pauses "
        "(amber tone, Clean up link, and no Dismiss) are rendered and deduped against board cards "
        "(web/src/features/crew/needsyou/couldNotStart.test.tsx).",
    )
    s = rep(
        s,
        "web/src/features/crew/needsyou/couldNotStart.test.tsx, describe “a task refused for low disk”: "
        "“writes the disk sentence from the numbers, not from the reason, with the muted line and Dismiss only”, "
        "“writes free space in whole MB below 1 GB and the floor in whole GB”, “keeps the reason and Retry for "
        "every other code”, “draws Dismiss only on the narrow card, and no engine line”, “writes the disk "
        "sentence for a disk_low row in the inbox, with the muted line and Dismiss only”",
        "web/src/features/crew/needsyou/couldNotStart.test.tsx: "
        "“maps live NeedsYouItem low-disk pauses in GB and MB with amber tone and Clean up link”, "
        "“writes the disk sentence for a disk_low row in the inbox, amber-styled with Clean up link, Dismiss "
        "only, and deduped”, “shows live NeedsYouItem low-disk MB pause in the inbox as an amber row with "
        "Clean up link and no Dismiss”, “draws Dismiss only and Clean up link on the narrow card, amber-styled, "
        "with no engine line”, and “stacks the amber low-disk row below 640 px and switches to compact card "
        "below 480 px”",
    )
    s = rep(
        s,
        "No board card or needs-you item carries them, and a watch’s change row keeps only the code disk_low",
        "A live NeedsYouItem pause and disk_low FlowCard carry them too, while a watch’s change row keeps "
        "only the code disk_low",
    )
    return s


def edit_kc4_low_disk_task_row(s):
    s = rep(
        s,
        "<h2>Needs you: a task that could not start, low disk (Planned)</h2>",
        "<h2>Needs you: a task that could not start, low disk</h2>",
    )
    s = _update_low_disk_shared_prose(s)
    s = rep(
        s,
        "This frame: two tasks the lead tried to start on a volume with 3.1 GB free; each row says the same "
        "sentence and offers Dismiss only. The Planned pill moved from the Crew page header to the row: the "
        "Crew page and the Inbox are built, the row’s source is not.",
        "This frame: two amber low-disk rows on a volume with 3.1 GB free; each row says the disk sentence, "
        "the muted line, Clean up (to Maintenance), and Dismiss (live project-level NeedsYouItem pauses omit "
        "Dismiss and clear when free space returns).",
    )
    s = rep(
        s,
        "Designer spec: when free disk falls below threshold, pause new worktrees and show an amber inline "
        "low-disk row displaying remaining space in GB or MB (kc4-low-disk-task-row-mb) with a Clean up link "
        "to Maintenance, stacking below 640 px (kc4-low-disk-task-row-narrow). Pass 505.",
        f"Built &amp; tested ({PIN_2972}): new worktrees pause below crew_min_free_gb, live NeedsYouItem "
        "pauses and disk_low rows render amber with remaining GB or MB and a Clean up link to Maintenance "
        "(kc4-low-disk-task-row-mb), and rows stack below 640 px (kc4-low-disk-task-row-narrow).",
    )
    s = rep(
        s,
        '<div class="nyi"><span class="rk">',
        '<div class="nyi hi"><span class="rk">',
        count=2,
    )
    s = rep(
        s,
        '<div style="display:flex;align-items:center;gap:8px"><b>Could not start</b>'
        '<span class="cwpv" title="Planned: no service route sends a disk refusal as a card. The guard '
        "refuses before anything is stored, so no task exists to carry it, and a board card has no code, "
        'free_bytes or floor_gb. Only the web mock does." '
        'style="margin-left:0;flex:none;white-space:nowrap">Planned</span></div>',
        "<b>Could not start</b>",
        count=2,
    )
    s = rep(
        s,
        '<div class="ac"><span class="ghost">Dismiss</span></div>',
        '<div class="ac"><span class="btn">Clean up</span><span class="ghost">Dismiss</span></div>',
        count=2,
    )
    return s


def edit_kc4_low_disk_task_row_mb(s):
    s = rep(
        s,
        "<h2>Needs you: a task that could not start, low disk, under 1 GB free (Planned)</h2>",
        "<h2>Needs you: a task that could not start, low disk, under 1 GB free</h2>",
    )
    s = _update_low_disk_shared_prose(s)
    s = rep(
        s,
        "The row’s words do not otherwise change: “Not started: 640 MB free, Crew needs 5 GB. Free space and "
        "try again.” (couldNotStart.test.tsx “writes free space in whole MB below 1 GB and the floor in whole "
        "GB”), the muted line, Dismiss only. The Planned pill moved from the Crew page header to the row.",
        "The amber row shows “Not started: 640 MB free, Crew needs 5 GB. Free space and try again.”, the "
        "muted line, and Clean up (plus Dismiss on dismissible task cards; live project NeedsYouItem low-disk "
        "MB pauses render as an amber row with Clean up and no Dismiss, verified in couldNotStart.test.tsx "
        "“shows live NeedsYouItem low-disk MB pause in the inbox as an amber row with Clean up link and no "
        "Dismiss”).",
    )
    s = rep(
        s,
        '<div class="nyi"><span class="rk">',
        '<div class="nyi hi"><span class="rk">',
        count=2,
    )
    s = rep(
        s,
        '<div style="display:flex;align-items:center;gap:8px"><b>Could not start</b>'
        '<span class="cwpv" title="Planned: no service route sends a disk refusal as a card. The guard '
        "refuses before anything is stored, so no task exists to carry it, and a board card has no code, "
        'free_bytes or floor_gb. Only the web mock does." '
        'style="margin-left:0;flex:none;white-space:nowrap">Planned</span></div>',
        "<b>Could not start</b>",
        count=2,
    )
    s = rep(
        s,
        '<div class="ac"><span class="ghost">Dismiss</span></div>',
        '<div class="ac"><span class="btn">Clean up</span><span class="ghost">Dismiss</span></div>',
        count=2,
    )
    return s


def edit_kc4_low_disk_task_row_narrow(s):
    s = rep(
        s,
        "<h2>Needs you in a 320 px panel: a task that could not start, low disk (Planned)</h2>",
        "<h2>Needs you in a 320 px panel: a task that could not start, low disk</h2>",
    )
    s = _update_low_disk_shared_prose(s)
    s = rep(
        s,
        "This frame: the same refusal as a card in the 320 px panel (NeedsCard): the kind line “Could not "
        "start” with the Planned pill, the task’s name as the title, the sentence, the muted line and Dismiss, "
        "and no engine line",
        "This frame: the same amber low-disk refusal as a compact card in the 320 px panel (NeedsCard): the "
        "kind line “Could not start”, the task’s name as the title, the sentence, the muted line, Clean up and "
        "Dismiss, and no engine line",
    )
    s = rep(
        s,
        "The 320 px test, panel.test.tsx “draws one card per item in a narrow panel, with the kind first and "
        "no rank”, asserts the cards of another scenario and not the strip, so the strip at this width is "
        "read from the code and not asserted: that part is Planned for the layout. The cards are unchanged. "
        "Here: Needs you 2 and Could not start 2, with the Planned pills the two cards already carry. The "
        "sidebar’s 2 is the same field’s count (neutral).",
        "Responsive layout is now tested in couldNotStart.test.tsx (“stacks the amber low-disk row below "
        "640 px and switches to compact card below 480 px”, verifying @media (max-width: 639px) row stacking "
        "and ResizeObserver switching from ny-list at 520/640 px to ny-cards compact cards at 320 px) and "
        "web/src/features/crew/narrowPages.test.tsx (“declares the below-640 px row stacking that puts the "
        "actions under the title”). Here: Needs you 2 and Could not start 2. The sidebar’s 2 is the same "
        "field’s count (neutral).",
    )
    s = rep(
        s,
        '<div class="cwcard csm">',
        '<div class="cwcard csm cneeds">',
        count=2,
    )
    s = rep(
        s,
        '<div class="k"><b>Could not start</b>'
        '<span class="cwpv" title="Planned: no service route sends a disk refusal as a card. The guard '
        "refuses before anything is stored, so no task exists to carry it, and a board card has no code, "
        'free_bytes or floor_gb. Only the web mock does." '
        'style="margin-left:0;flex:none;white-space:nowrap">Planned</span></div>',
        '<div class="k"><b>Could not start</b></div>',
        count=2,
    )
    s = rep(
        s,
        '<div class="ca"><span class="ghost">Dismiss</span></div>',
        '<div class="ca"><span class="btn">Clean up</span><span class="ghost">Dismiss</span></div>',
        count=2,
    )
    return s


def edit_autonomy_promoted(s):
    s = rep(
        s,
        "<h2>Autopilot by area: earning upward (Post-beta)</h2>",
        "<h2>Autopilot by area: earning upward</h2>",
    )
    s = rep(
        s,
        "Post-beta (Lead ruling, orbyn-engineering#2748): the beta has no “start low” and no earning upward "
        "from a first On. In the beta an area is only ever restored to the person’s ceiling after the circuit "
        "breaker demoted it, once 10 merged crew tasks land in 30 days with no escape, revert or requested "
        "change (autonomy-recovering, autonomy-criteria-met and autonomy-restored draw that return; their "
        "counts and window are not yet changed to the 10-in-30 rule). This frame draws the idea for after "
        "the beta, and is not built. An area could also earn autonomy: web/app started on On because it had "
        "no record, and after 22 merges in 30 days with none reverted it moves to Full. The row would say when "
        "and on what record, the panel gives the rule, and the ceiling is stated: no area ever goes above the "
        "mode you chose. Only the table’s columns and the header follow the built page (one repo ceiling, no "
        "ceiling column). Sample: areas, counts, dates and thresholds are examples, and the thresholds are "
        "Proposed defaults that Engineering sets. Pass 446 (autonomy post-beta). Designer spec (#2748): under "
        'a Full ceiling, an area with 0 recorded merges starts at On (labelled "Started on On · no record '
        'yet"), tracks consecutive clean merges (N of 10 in 30 days with zero escapes, reverts, or requested '
        "changes), and promotes automatically to Full on merge 10 (resetting the counter on any escape, "
        "revert, or requested change). Pass 495 (#2748).",
        f"Beta: built and tested in the service and web ({PIN_2973}, #2748 + #486(4j)). Under a Full ceiling, "
        "an unpromoted area with 0 recorded merges starts on On (“Started on On · no record yet”), tracks "
        "consecutive clean merges (“Earning Full: N of 10 clean merges in 30 days”), and promotes "
        "automatically to Full on the 10th consecutive clean merge within 30 days (PROMOTE_MERGES = 10, "
        "PROMOTE_WINDOW_DAYS = 30; “Earned Full … after 10 clean merges”). Any revert, confirmed escape, or "
        "requested change resets the streak or demotes Full back to On "
        "(crates/orbyn-core/src/crew/tests/autopilot_areas.rs "
        "earning_full_promotes_on_tenth_clean_merge_and_demotes_on_escape_revert_or_comment). Escapes are "
        "measured in the Escaped column when present. Verified in "
        "web/src/features/crew/autopilot/approvals/areas.test.tsx (describe “autonomy-promoted and earning”: "
        "“shows earning progress and 0-merge start state with measured escapes” and “shows autonomy-promoted "
        "frame and panel from the trail”). Sample: areas, counts, dates and thresholds are examples, and the "
        "thresholds are Proposed defaults that Engineering sets.",
    )
    s = rep(
        s,
        'Crew › Autopilot by area<span class="cwpv">Preview</span><span class="cwpv">Planned</span></h3>',
        'Crew › Autopilot by area<span class="cwpv">Preview</span></h3>',
    )
    s = rep(s, AUTONOMY_LEAD_OLD, AUTONOMY_LEAD_NEW)
    s = rep(s, '<span class="t13mk">Window: 14 days</span>', '<span class="t13mk">Window: 30 days</span>')
    s = rep(s, "<div>14 days<span class=t13sub>", "<div>30 days<span class=t13sub>", count=5)
    s = rep(
        s,
        '<div><b>web/app</b></div><div><span class="apchip ">Full</span>'
        "<span class=t13sub>Promoted from On, Sat 31 Oct, 10:00</span></div>"
        "<div><b>0 of 22</b></div><div><b>Not measured</b></div>"
        "<div>30 days<span class=t13sub>22 merges</span></div>",
        '<div><b>web/app</b></div><div><span class="apchip ">Full</span>'
        "<span class=t13sub>Earned Full Sat 31 Oct, 10:00 after 10 clean merges</span></div>"
        "<div><b>0 of 10</b></div><div><b>0 escaped</b></div>"
        "<div>30 days<span class=t13sub>10 merges</span></div>",
    )
    s = rep(
        s,
        '<div class="fbx"><h6>web/app earned Full (Planned)</h6><div class="fkv"><span>It started on</span>'
        "<b>Started on On because web/app had no record when Autopilot was switched on</b><span>It earned "
        "Full</span><b>22 merges in 30 days with none reverted</b><span>The rule</span><b>20 merges in 30 "
        "days with none reverted moves an area from On to Full (Proposed)</b><span>Your ceiling</span>"
        '<b>Full: no area goes above it</b></div><p style="margin:6px 0 0;color:var(--t3);font-size:12px;'
        'line-height:1.5">If web/app gets 2 reverts in a window of at least 5 merges, the circuit breaker can '
        "move it back to On.</p></div>",
        '<div class="fbx"><h6>web/app earned Full</h6><div class="fkv"><span>It started on</span>'
        "<b>Started on On · no record yet when Autopilot was switched on</b><span>It earned Full</span>"
        "<b>10 consecutive clean merges in 30 days</b><span>The rule</span><b>10 consecutive clean merges in "
        "30 days moves an area from On to Full (Proposed)</b><span>Your ceiling</span><b>Full: no area goes "
        'above it</b></div><p style="margin:6px 0 0;color:var(--t3);font-size:12px;line-height:1.5">A revert, '
        "confirmed escape, or requested change drops it back to On.</p></div>",
    )
    return s


def edit_dash_area_history(s):
    s = rep(
        s,
        "A row says why it is where it is in the code’s words (“Demoted …”, “Follows your ceiling”, “No change "
        "until there is data”), the window is 14 days, and escapes are not measured, so that column reads "
        "“Not measured”. Earning upward is Planned: the promotion in the history is drawn with its Planned "
        "pill, and no row shows an area that earned Full.",
        "A row says why it is where it is in the code’s words (“Demoted …”, “Follows your ceiling”, “Earning "
        "Full: N of 10 clean merges in 30 days”, “No change until there is data”), the window is 30 days, and "
        "confirmed escapes are measured in the Escaped column (“confirmed · 30 days”, falling back to “Not "
        "measured” when absent). Earning upward is built: promoted areas and demotions render chronologically "
        "(oldest to newest) in Changes of mode with no Planned pill.",
    )
    s = rep(
        s,
        "the 'Changes of mode' history table, auto-demotion rows, and Planned upward-earning promotion row "
        "drawn in this frame are not exercised by crew-dashboard.spec.ts.",
        "the 'Changes of mode' history table, auto-demotion rows, and upward-earning promotion row were "
        "later built and tested in #2973.",
    )
    s = rep(
        s,
        "Designer spec (#975): render each earned promotion (On to Full after 10 clean merges in 30 days) and "
        "demotion (Full to On on escape or revert) as a chronological row showing date, window sample, and "
        "plain-text reason. Pass 500 (#975).",
        f"Built &amp; tested ({PIN_2973}, #975 + #2748 + #486(4j)): AreaModes.tsx renders the 30-day window, "
        "earning progress (“Earning Full: 7 of 10 clean merges in 30 days”), confirmed escapes (“confirmed · "
        "30 days”), below-10 threshold (“3 merges, below the 10 needed”), and chronological Changes of mode "
        "rows (On → Full promotions and Full → On demotions with date, plain-text reason, and sample counts), "
        "removing the stale Planned earning/escapes notice (verified in "
        "web/src/features/crew/dashboard/Dashboard.test.tsx “shows Autopilot by area: the mode each area is "
        "on now and chronological changes with their reasons”, frames.test.tsx, live.test.tsx, and "
        "crates/orbyn-core/src/crew/tests/autopilot_areas.rs).",
    )
    s = rep(
        s,
        "<div><b>web/auth</b></div><div><b>On</b><span class=t13sub>Demoted Sat 7 Nov, 15:36: 2 reverts in "
        "14 days</span></div><div><b>2 of 9</b><span class=t13sub>reverted · 14 days · 9 merges</span></div>"
        "<div><b>Not measured</b></div>"
        "<div><b>docs/guides</b></div><div><b>Full</b><span class=t13sub>Follows your ceiling</span></div>"
        "<div><b>0 of 12</b><span class=t13sub>reverted · 14 days · 12 merges</span></div>"
        "<div><b>Not measured</b></div>"
        "<div><b>web/app</b></div><div><b>Full</b><span class=t13sub>Follows your ceiling</span></div>"
        "<div><b>0 of 7</b><span class=t13sub>reverted · 14 days · 7 merges</span></div>"
        "<div><b>Not measured</b></div>"
        "<div><b>.github/workflows</b></div><div><b>Full</b><span class=t13sub>No change until there is "
        "data</span></div><div><b>Not measured</b><span class=t13sub>3 merges, below the 5 needed</span></div>"
        "<div><b>Not measured</b></div>",
        "<div><b>web/auth</b></div><div><b>On</b><span class=t13sub>Demoted Sat 7 Nov, 15:36: 2 reverts in "
        "30 days</span></div><div><b>2 of 9</b><span class=t13sub>reverted · 30 days · 9 merges</span></div>"
        "<div><b>0</b><span class=t13sub>confirmed · 30 days</span></div>"
        "<div><b>docs/guides</b></div><div><b>Full</b><span class=t13sub>Follows your ceiling</span></div>"
        "<div><b>0 of 12</b><span class=t13sub>reverted · 30 days · 12 merges</span></div>"
        "<div><b>0</b><span class=t13sub>confirmed · 30 days</span></div>"
        "<div><b>web/app</b></div><div><b>Full</b><span class=t13sub>Follows your ceiling</span></div>"
        "<div><b>0 of 10</b><span class=t13sub>reverted · 30 days · 10 merges</span></div>"
        "<div><b>0</b><span class=t13sub>confirmed · 30 days</span></div>"
        "<div><b>.github/workflows</b></div><div><b>Full</b><span class=t13sub>No change until there is "
        "data</span></div><div><b>Not measured</b><span class=t13sub>3 merges, below the 10 needed</span></div>"
        "<div><b>0</b><span class=t13sub>confirmed · 30 days</span></div>",
    )
    s = rep(
        s,
        '<div style="grid-template-columns:124px 138px 168px minmax(0,1.6fr)"><span>Sat 7 Nov, 15:36</span>'
        "<b>web/auth</b><span>Full → On</span><span>2 reverts in 14 days, in 9 merges</span></div>"
        '<div style="grid-template-columns:124px 138px 168px minmax(0,1.6fr)"><span>Sat 31 Oct, 10:00</span>'
        '<b>web/app</b><span>On → Full <span class="cwpv">Planned</span></span><span>Earned: 22 merges in '
        "30 days, none reverted</span></div>"
        '<div style="grid-template-columns:124px 138px 168px minmax(0,1.6fr)"><span>Sun 25 Oct, 09:00</span>'
        "<b>.github/workflows</b><span>No change</span><span>Not enough data: 3 of 5 merges. Not "
        "measured</span></div>",
        '<div style="grid-template-columns:124px 138px 168px minmax(0,1.6fr)"><span>Sun 25 Oct, 09:00</span>'
        "<b>.github/workflows</b><span>No change</span><span>Not enough data: 3 of 10 merges · 3 merges, 0 "
        "reverts, 0 escapes</span></div>"
        '<div style="grid-template-columns:124px 138px 168px minmax(0,1.6fr)"><span>Sat 31 Oct, 10:00</span>'
        "<b>web/app</b><span>On → Full</span><span>10 clean merges in 30 days · 10 merges, 0 reverts, 0 "
        "escapes</span></div>"
        '<div style="grid-template-columns:124px 138px 168px minmax(0,1.6fr)"><span>Sat 7 Nov, 15:36</span>'
        "<b>web/auth</b><span>Full → On</span><span>Revert in 30 days · 9 merges, 2 reverts, 0 "
        "escapes</span></div>",
    )
    s = rep(
        s,
        "A rate shows from 5 merges in the window.",
        "A rate shows from 10 merges in the window.",
    )
    return s


def edit_dash_many_repos(s):
    return rep(
        s,
        "Designer spec (#975): All projects table aggregates per-repository autonomy, median cycle time, and "
        'revert rate (each with sample count; "too few for a rate" below 10), per-engine cost in each '
        "engine's native unit, and an Open link per row; persist selected period and project in the URL and "
        "local storage. Pass 500 (#975).",
        f"Built &amp; tested ({PIN_2973}, #975): AllRepos.tsx renders per-repository autonomy, median cycle "
        "time, and revert rate (showing “too few for a rate” below min_rate_sample = 10), per-engine cost in "
        "native units, and an Open button per row; Dashboard.tsx, LiveDashboard.tsx, ReviewTab.tsx, and "
        "route.ts sync both selected project (repo) and period (days) with the URL hash and localStorage "
        "(orbyn.crew-dashboard) without remounting or losing focus (verified in "
        "web/src/features/crew/dashboard/live.test.tsx “syncs project and days with the URL and localStorage "
        "when changed in the UI without losing focus”, web/src/product/state/route.test.ts, and "
        "web/src/features/crew/dashboard/Dashboard.test.tsx).",
    )


def edit_autonomy_table(s):
    s = rep(
        s,
        "Escapes are not measured, so that column reads “Not measured”. Here every area follows the ceiling. "
        "crates/orbyn-keys is already on On, so the breaker has nothing to lower: its row shows the record "
        "(2 of 6 reverted) and nothing changes, because the breaker only demotes an area from Full to On. "
        ".github/workflows has too few merges, so the row says “No change until there is data”. Sample: "
        "areas, counts, dates and thresholds are examples, and the thresholds are Proposed defaults that "
        "Engineering sets.",
        "Under a Full ceiling, areas now start on On and earn Full after 10 consecutive clean merges in a "
        "30-day window (WINDOW_DAYS = 30, PROMOTE_MERGES = 10, MIN_MERGES = 10, TRIP_REVERTS = 1; any revert, "
        "confirmed escape, or requested change demotes Full to On), and confirmed escapes are shown in the "
        "Escaped column when present (“Not measured” when absent). Here every active area follows the "
        "ceiling. crates/orbyn-keys is already on On, so the breaker has nothing to lower: its row shows the "
        "record (2 of 6 reverted) and nothing changes, because the breaker only demotes an area from Full to "
        "On. .github/workflows has too few merges, so the row says “No change until there is data”. "
        f"Reconciled with {PIN_2973} (web/src/features/crew/autopilot/approvals/areas.test.tsx "
        "describe “autonomy-table” and crates/orbyn-core/src/crew/autopilot/areas/mod.rs; note that the "
        "crew-areas mock row helper in web/mock/crew.ts still defaults sample row window_days to 14 and "
        "escapes to null while the header chip and rules use 30 days and 10 clean merges). Sample: areas, "
        "counts, dates and thresholds are examples, and the thresholds are Proposed defaults that Engineering "
        "sets.",
    )
    s = rep(s, AUTONOMY_LEAD_OLD, AUTONOMY_LEAD_NEW)
    s = rep(s, '<span class="t13mk">Window: 14 days</span>', '<span class="t13mk">Window: 30 days</span>')
    s = rep(s, "<div>14 days<span class=t13sub>", "<div>30 days<span class=t13sub>", count=6)
    return s


def edit_autonomy_lowdata(s):
    s = rep(
        s,
        "Crew does not demote an area on fewer than 5 merges in the window. Sample: areas, counts, dates and "
        "thresholds are examples, and the thresholds are Proposed defaults that Engineering sets.",
        "Crew does not demote an area on fewer than 10 merges in the 30-day window (WINDOW_DAYS = 30, "
        f"MIN_MERGES = 10; {PIN_2973}, verified in web/src/features/crew/autopilot/approvals/areas.test.tsx "
        "describe “autonomy-lowdata”: “Not enough data: each area has fewer than 10 merges” and “A trip "
        "needs at least 10 merges in the window”). Sample: areas, counts, dates and thresholds are examples, "
        "and the thresholds are Proposed defaults that Engineering sets.",
    )
    s = rep(s, AUTONOMY_LEAD_OLD, AUTONOMY_LEAD_NEW)
    s = rep(s, '<span class="t13mk">Window: 14 days</span>', '<span class="t13mk">Window: 30 days</span>')
    s = rep(s, "<div>14 days<span class=t13sub>", "<div>30 days<span class=t13sub>", count=4)
    s = rep(
        s,
        "<h6>Not enough data: each area has fewer than 5 merges</h6>"
        "<p>A trip needs at least 5 merges in the window.",
        "<h6>Not enough data: each area has fewer than 10 merges</h6>"
        "<p>A trip needs at least 10 merges in the window.",
    )
    return s


EDITS = [
    ("kc4-low-disk-task-row", edit_kc4_low_disk_task_row, False, False),
    ("kc4-low-disk-task-row-mb", edit_kc4_low_disk_task_row_mb, False, False),
    ("kc4-low-disk-task-row-narrow", edit_kc4_low_disk_task_row_narrow, False, False),
    ("autonomy-promoted", edit_autonomy_promoted, False, False),
    ("dash-area-history", edit_dash_area_history, True, False),
    ("dash-many-repos", edit_dash_many_repos, True, True),
    ("autonomy-table", edit_autonomy_table, True, False),
    ("autonomy-lowdata", edit_autonomy_lowdata, True, False),
]


def main():
    t = open(CD, encoding="utf-8", newline="").read()

    if t.count(PIN_2972) == 4 and t.count(PIN_2973) == 5:
        print("Pass 535: already applied (0 changes)")
        sys.exit(0)

    review_promoted_before = sec(t, "review-promoted")

    for fid, fn, check_h2, check_stage in EDITS:
        t = edit_doc(t, fid, fn, check_h2=check_h2, check_stage=check_stage)

    assert sec(t, "review-promoted") == review_promoted_before, "review-promoted must remain untouched"
    assert t.count(PIN_2972) == 4, t.count(PIN_2972)
    assert t.count(PIN_2973) == 5, t.count(PIN_2973)
    assert "&amp;lt;" not in t and "&amp;gt;" not in t and "&amp;amp;" not in t, "double-escaped entity"

    ids = re.findall(r'<section id="([^"]+)"', t)
    assert len(ids) == len(set(ids)), "duplicate ids"
    all_ids = re.findall(r'<section\b[^>]*\bid="([^"]+)"', t)
    assert len(all_ids) == len(set(all_ids)), "duplicate section ids"
    size_bytes = len(t.encode("utf-8"))
    assert size_bytes < 16_600_000, ("size guard", size_bytes)

    if DRY:
        print(f"dry run ok: {size_bytes} bytes, {len(ids)} sections")
        sys.exit(0)

    open(CD, "w", encoding="utf-8", newline="").write(t)
    print(f"Pass 535 applied: {size_bytes} bytes, {len(ids)} sections")


if __name__ == "__main__":
    main()
