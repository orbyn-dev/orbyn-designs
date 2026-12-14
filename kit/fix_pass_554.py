#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 554: reconcile 5 Reviewer backtest sections in artifacts/crew-designs.html
(backtest-settings-unset, backtest-settings, backtest-over-budget,
backtest-estimate, entry-crew-backtest-page) with shipped orbyn-engineering#2992
(c760aceab, Pass 505 opt-in backtest settings and over-budget handling).
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CD = os.path.join(ROOT, "artifacts", "crew-designs.html")
DRY = "--dry-run" in sys.argv

PIN = "c760aceab"
PIN_LONG = "app pull request #2992, merge c760aceab"

TARGET_IDS = [
    "backtest-settings-unset",
    "backtest-settings",
    "backtest-over-budget",
    "backtest-estimate",
    "entry-crew-backtest-page",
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
    assert PIN in s and "#2992" in s, (i, "missing PIN")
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


UNSET_H2_OLD = "<h2>Settings › Crew › Reviewer backtest: no run budget set (Planned)</h2>"
UNSET_H2_NEW = "<h2>Settings › Crew › Reviewer backtest: no run budget set</h2>"
UNSET_BADGE_OLD = (
    '<span class="cwpv" style="margin-left:6px;height:16px" '
    'title="Planned: setting a run budget or a lane set is not built: no route sets or edits '
    'either, and nothing stores them before a first backtest. Drawn on sample data; the live '
    'lane runner is not approved">Planned</span>'
)

SET_H2_OLD = "<h2>Settings › Crew › Reviewer backtest: budgets set (Planned)</h2>"
SET_H2_NEW = "<h2>Settings › Crew › Reviewer backtest: budgets set</h2>"
SET_BADGE_OLD = (
    '<span class="cwpv" style="margin-left:6px;height:16px" '
    'title="Planned: setting a budget or a lane set is not built: no route sets or edits either. '
    'Drawn on sample data; the live lane runner is not approved">Planned</span>'
)

OVER_H2_OLD = "<h2>Run a reviewer backtest: the estimate is over a budget (Planned)</h2>"
OVER_H2_NEW = "<h2>Run a reviewer backtest: the estimate is over a budget</h2>"
OVER_HDR_BADGE_OLD = (
    '<span class="cwpv" style="margin-left:6px;height:16px" '
    'title="Planned: the estimate route serves no token figures (4n PR 3), and the app has no '
    'refusal against a budget, so no lane can be shown against its budget. Drawn on sample data; '
    'the live lane runner is not approved">Planned</span>'
)
OVER_DLG_BADGE_OLD = (
    '<span class="cwpv" style="height:16px;margin-left:6px;vertical-align:middle" '
    'title="Planned: the estimate route serves no token figures (4n PR 3), and the app has no '
    'refusal against a budget, so no lane can be shown against its budget. Drawn on sample data; '
    'the live lane runner is not approved">Planned</span>'
)

EST_NOTE_OLD = (
    '<div class="t14opt"><svg class="ic sm" aria-hidden="true"><use href="#i-info"/></svg>'
    "<span><b>The lanes and the token estimate per engine are not served yet.</b>"
    "<small> The app has no read of your lanes, their engines and models, or of the per-engine "
    "token budgets, so no estimate per lane is shown. "
    '<span class="cwpv" style="height:16px;margin-left:2px;vertical-align:middle;white-space:nowrap" '
    'title="Planned: the app has no read of the reviewer-backtest lanes, their engines or their '
    'models, and the estimate route serves no token figures, so no estimate per lane is shown">'
    "Planned</span></small></span></div>"
)
EST_NOTE_NEW = (
    '<div class="t14opt"><svg class="ic sm" aria-hidden="true"><use href="#i-info"/></svg>'
    "<span><b>Per-lane token estimates load from saved settings.</b>"
    "<small> Configured lanes show replays, estimated tokens and per-engine budgets; Start stays "
    "disabled until budgets are set, and surfaces 422 Unsupported when no live runner is "
    "connected.</small></span></div>"
)
EST_START_OLD = (
    '<div class="ra" style="align-items:center">'
    '<span class="cwpv" style="height:16px;margin-left:0;white-space:nowrap" '
    'title="Planned: a start needs the lane list (lane, engine, model, review or check) and a '
    'token budget per engine, and no route serves the lanes or budgets before a run exists, so '
    'the app cannot send a start without inventing them; the service also refuses a start until '
    'a live replay engine is connected (A5)">Planned</span>'
    '<span style="flex:1"></span><span class="ghost">Cancel</span>'
    '<span class="btn" aria-disabled="true" style="opacity:.6">Start the backtest</span></div>'
)
EST_START_NEW = (
    '<div class="ra" style="align-items:center">'
    '<span style="flex:1"></span><span class="ghost">Cancel</span>'
    '<span class="btn">Start the backtest</span></div>'
)

ENTRY_LANES_BADGE_OLD = (
    '<span class="cwpv" style="height:16px;margin-left:6px;vertical-align:middle;white-space:nowrap" '
    'title="Planned: choosing lanes before a first backtest. The service stores a lane set only '
    'with a run, and no settings write for lanes is designed yet">Planned</span>'
)
ENTRY_BUDGET_BADGE_OLD = (
    '<span class="cwpv" style="height:16px;margin-left:6px;vertical-align:middle;white-space:nowrap" '
    'title="Planned: setting a budget before a first backtest. The service stores budgets only '
    'with a run, and no route sets or edits one yet">Planned</span>'
)


def edit_backtest_settings_unset(s):
    s = rep(s, UNSET_H2_OLD, UNSET_H2_NEW)
    s = rep(s, UNSET_BADGE_OLD, "")
    old_p = (
        "<p>Where a person sets up the backtest: what it replays (the review lanes and the checks, "
        "never the builder), which pull requests (merged, from the last 180 days, 30 days old or "
        "more), which lanes, and the run budget for each engine. With no budget the page says a "
        "backtest can’t start and that nothing has run. It is neutral: nothing failed and it "
        "doesn’t block any work. The page also says what a backtest does and doesn’t tell you. "
        "Sample: the repo, pull requests, engines, counts and tokens are examples. The history "
        "window (180 days), the outcome window (30 days) and the thresholds (a recall rate from 5 "
        "confirmed escapes, a precision rate from 10 findings) are the values the service uses; a "
        "budget is the person’s, one per engine in its own unit, and nothing stores one before a "
        "first backtest. Planned: setting a run budget or a lane set is not built: no route sets "
        "or edits either, and nothing stores them before a first backtest. The page that is built "
        "is entry-crew-backtest-page, which only reads. The service is built behind Preview (the "
        "estimate, start, stop and report routes, the store and the escape-log scoring), but the "
        "live lane runner is not approved, so a start is refused and no run exists to measure. The "
        "app reads the estimate and the report (backtest-estimate, backtest-report, "
        "backtest-stopped) and, on the Reviewer backtest page, the start view: the last run’s "
        "lanes, kinds and per-engine budgets, read only (entry-crew-backtest-page; "
        "web/src/features/crew/backtest/live/start-view.test.tsx). This screen is drawn on sample "
        "data with every button disabled (“Crew is not connected to this app yet”), so nothing "
        "here is measured or stored. Escapes in these numbers are confirmed escapes only: a revert "
        "is a possible escape at once and a confirmed escape only after a person confirms it, the "
        "two are counted separately, and a possible escape is not in these counts. Pass 200 note. "
        "The sentence “the app reads only the estimate and the report” is corrected: the page also "
        "reads the start view (judged in pass 198 on the page frames). The other claims of this "
        "caption were read against the code and left as they are. Re-read at origin/main bb756aa89 "
        "(git show only; tests read, not run).</p>"
    )
    new_p = (
        f"<p>Beta (jsdom-tested + Rust service/route tests; {PIN_LONG}): "
        "web/src/features/crew/backtest/live/SettingsEditor.tsx and LivePage.tsx implement the "
        "opt-in setup view when no run budget is saved yet, showing the neutral unset banner and "
        "Set a run budget CTA without Planned pills or invented defaults, and saving per-project "
        "history window, lanes, and per-engine token budgets via GET/POST "
        "/api/crew/backtest/settings. Service persistence lives in "
        "crates/orbyn-core/src/crew/backtest/settings.rs (crew_backtest_settings in existing "
        "project preferences, zero SQLite migrations, marked APP_ONLY / never_sync and "
        "SERVICE_OWNED, with personKey required for writes). Verified in "
        "web/src/features/crew/backtest/live/start-view.test.tsx (‘draws the unset banner and Set "
        "a run budget CTA when unconfigured, without Planned pills’ and ‘opens the opt-in editor "
        "and saves via POST /api/crew/backtest/settings’) and in "
        "crates/orbyn-core/src/crew/tests/backtest_api.rs and "
        "crates/orbynd/src/routes/crew_backtest_tests.rs "
        "(‘settings_routes_enforce_preview_local_only_and_audit’). Live LaneRunner stays None, so "
        "starting a run returns 422 Unsupported cleanly when no replay engine is connected and no "
        "live run exists to measure. What it replays (the review lanes and the checks, never the "
        "builder), which pull requests (merged, from the last 180 days, 30 days old or more), "
        "per-engine budgets in each engine’s own unit (never summed), and the explainer box follow "
        "the service model; sample repo, pull requests, engines, counts, and tokens in the mockup "
        "are illustrative examples. The history window (180 days), outcome window (30 days), and "
        "thresholds (recall from 5 confirmed escapes, precision from 10 findings) are the values "
        "the service uses; escapes are confirmed escapes only (a revert is a possible escape at "
        "once and a confirmed escape only after a person confirms it, counted separately). Pass 200 "
        "note: LivePage.tsx reads GET /api/crew/backtest/start-view as well as "
        "GET /api/crew/backtest/estimate (entry-crew-backtest-page, backtest-estimate, "
        "backtest-report, backtest-stopped).</p>"
    )
    return rep(s, old_p, new_p)


def edit_backtest_settings(s):
    s = rep(s, SET_H2_OLD, SET_H2_NEW)
    s = rep(s, SET_BADGE_OLD, "")
    old_p = (
        "<p>The same page once each engine has a budget (claude 1.5M tokens, codex 1M tokens, "
        "opencode 500k tokens, Proposed; never added into one figure). It names the last backtest "
        "(Sat 7 Nov, 64 PRs, 9 confirmed escapes) with what it used, and offers to open its report "
        "or run another. Sample: the repo, pull requests, engines, counts and tokens are examples. "
        "The history window (180 days), the outcome window (30 days) and the thresholds (a recall "
        "rate from 5 confirmed escapes, a precision rate from 10 findings) are the values the "
        "service uses; a budget is the person’s, one per engine in its own unit, and nothing stores "
        "one before a first backtest. Planned: setting a budget or a lane set is not built: no "
        "route sets or edits either. The page that is built is entry-crew-backtest-page, and its "
        "last-backtest rows are entry-crew-backtest-page-last-finished and -last-stopped. The "
        "service is built behind Preview (the estimate, start, stop and report routes, the store "
        "and the escape-log scoring), but the live lane runner is not approved, so a start is "
        "refused and no run exists to measure. The app reads the estimate and the report "
        "(backtest-estimate, backtest-report, backtest-stopped) and, on the Reviewer backtest "
        "page, the start view: the last run’s lanes, kinds and per-engine budgets, read only "
        "(entry-crew-backtest-page; web/src/features/crew/backtest/live/start-view.test.tsx). This "
        "screen is drawn on sample data with every button disabled (“Crew is not connected to this "
        "app yet”), so nothing here is measured or stored. Escapes in these numbers are confirmed "
        "escapes only: a revert is a possible escape at once and a confirmed escape only after a "
        "person confirms it, the two are counted separately, and a possible escape is not in these "
        "counts. Pass 200 note. The sentence “the app reads only the estimate and the report” is "
        "corrected: the page also reads the start view (judged in pass 198 on the page frames). "
        "The other claims of this caption were read against the code and left as they are. Re-read "
        "at origin/main bb756aa89 (git show only; tests read, not run). Designer spec: backtest "
        "replays historical merges against configured review lanes behind an explicit opt-in "
        "token/cost budget cap; hitting the cap (backtest-over-budget) pauses cleanly with partial "
        "results rather than spending past budget, low/empty history shows plain muted notes, and "
        "tables stack below 640 px (backtest-narrow-window / backtest-narrow-panel). Pass 505.</p>"
    )
    new_p = (
        f"<p>Beta (jsdom-tested + Rust service/route tests; {PIN_LONG}): "
        "web/src/features/crew/backtest/live/SettingsEditor.tsx and LivePage.tsx render and edit "
        "configured opt-in lanes, kinds, history window, and per-engine token caps (claude 1.5M "
        "tokens, codex 1M tokens, opencode 500k tokens in this sample — never summed, with no "
        "money wording), name the last backtest (entry-crew-backtest-page-last-finished and "
        "-last-stopped), and offer Open the report or Run a backtest. Persistence uses GET/POST "
        "/api/crew/backtest/settings and crew_backtest_settings in project preferences "
        "(never_sync / APP_ONLY + SERVICE_OWNED, personKey required for writes, zero SQLite "
        "migrations). Verified in web/src/features/crew/backtest/live/start-view.test.tsx "
        "(‘reads the configured lanes, kinds and per-engine budgets without Planned pills’ and "
        "‘opens the opt-in editor and saves via POST /api/crew/backtest/settings’), "
        "crates/orbyn-core/src/crew/tests/backtest_api.rs "
        "(‘settings_persist_in_project_preferences_validate_strictly_and_feed_estimate_overruns’ "
        "and ‘generic_preference_writes_and_agent_mcp_cannot_bypass_service_owned_backtest_settings’), "
        "and crates/orbynd/src/routes/crew_backtest_tests.rs "
        "(‘settings_routes_enforce_preview_local_only_and_audit’). Live LaneRunner stays None, so "
        "starting a run returns 422 Unsupported cleanly when no replay engine is connected. Sample "
        "repo, pull requests, engines, counts, and tokens remain illustrative examples; history "
        "window (180 days), outcome window (30 days), thresholds (recall from 5 confirmed escapes, "
        "precision from 10 findings), and confirmed-only escapes (reverts counted separately as "
        "possible escapes) match the service rules. Pass 505 shipped in #2992: opt-in per-engine "
        "token caps feed over-budget estimation (backtest-over-budget), low/empty history shows "
        "plain muted notes, and rows/tables stack below 640 px (backtest-narrow-window / "
        "backtest-narrow-panel; backtest-live.css).</p>"
    )
    return rep(s, old_p, new_p)


def edit_backtest_over_budget(s):
    s = rep(s, OVER_H2_OLD, OVER_H2_NEW)
    s = rep(s, OVER_HDR_BADGE_OLD, "")
    s = rep(s, OVER_DLG_BADGE_OLD, "")
    old_p = (
        "<p>When the chosen range needs more than a budget (365 days: 130 pull requests, so every "
        "lane is over), Crew doesn’t start. It asks in amber, because it needs the person, and "
        "shows each lane against its budget. The choices are written out: use the last 180 days "
        "(which fits), raise the budgets, or replay one lane. Nothing has run. Sample: the repo, "
        "pull requests, engines, counts and tokens are examples. The history window (180 days), the "
        "outcome window (30 days) and the thresholds (a recall rate from 5 confirmed escapes, a "
        "precision rate from 10 findings) are the values the service uses; a budget is the "
        "person’s, one per engine in its own unit, and nothing stores one before a first backtest. "
        "Planned: the estimate route serves no token figures (4n PR 3), and the app has no "
        "refusal against a budget, so no lane can be shown against its budget. The service is "
        "built behind Preview (the estimate, start, stop and report routes, the store and the "
        "escape-log scoring), but the live lane runner is not approved, so a start is refused and "
        "no run exists to measure. The app reads the estimate and the report (backtest-estimate, "
        "backtest-report, backtest-stopped) and, on the Reviewer backtest page, the start view: "
        "the last run’s lanes, kinds and per-engine budgets, read only (entry-crew-backtest-page; "
        "web/src/features/crew/backtest/live/start-view.test.tsx). This screen is drawn on sample "
        "data with every button disabled (“Crew is not connected to this app yet”), so nothing "
        "here is measured or stored. Pass 200 note. The sentence “the app reads only the estimate "
        "and the report” is corrected: the page also reads the start view (judged in pass 198 on "
        "the page frames). The other claims of this caption were read against the code and left as "
        "they are. Re-read at origin/main bb756aa89 (git show only; tests read, not run). Pass 217 "
        "note. The Crew tab strip draws Review between Inbox and Flow, as the app does since #1930 "
        "(web/src/product/state/route.ts CREW_TABS; the tab order is asserted by "
        "web/src/features/crew/autopilot/approvals/pages.test.tsx “Crew Preview off” and "
        "web/src/features/crew/needsyou/inbox.test.tsx “the Inbox tab of the Crew page”). The "
        "Planned pill on the Review tab stays: this frame draws a view inside the tab that the "
        "app’s Review tab (it lists the Review queue only) does not draw. Re-read at origin/main "
        "c19f895d9 (git show only, the app checkout never moved; tests read, not run).</p>"
    )
    new_p = (
        f"<p>Beta (jsdom-tested + Rust service tests; {PIN_LONG}): "
        "web/src/features/crew/backtest/live/OverBudgetDialog.tsx and LiveEstimate.tsx read "
        "BacktestBudgetOverrun (over_budget and per-lane estimated_tokens) from "
        "GET /api/crew/backtest/estimate when a chosen range exceeds a per-engine token cap, mark "
        "Needs you in amber without starting, show each lane against its budget, and offer three "
        "explicit resolutions: Use the last 180 days instead (re-estimates with the shorter "
        "history window), Raise the budgets (saves higher per-engine caps via POST "
        "/api/crew/backtest/settings), and Run one lane (scopes the estimate to a single lane). "
        "Verified in web/src/features/crew/backtest/live/live.test.tsx (‘renders the "
        "backtest-over-budget dialog and handles Use the last 180 days instead, Raise the "
        "budgets, and Run one lane’ and ‘raises budgets via POST /api/crew/backtest/settings from "
        "the over-budget dialog’) and crates/orbyn-core/src/crew/tests/backtest_api.rs "
        "(‘settings_persist_in_project_preferences_validate_strictly_and_feed_estimate_overruns’). "
        "Live LaneRunner stays None, so starting an in-budget run returns 422 Unsupported cleanly "
        "when no replay engine is connected. Sample repo, pull requests (365 days / 130 pull "
        "requests), engines, counts, and tokens in the mockup are illustrative examples; the "
        "180-day default history window, 30-day outcome window, and recall/precision thresholds "
        "(5 confirmed escapes, 10 findings) follow the service rules. Pass 217 note: the Crew tab "
        "strip draws Review between Inbox and Flow (web/src/product/state/route.ts CREW_TABS; "
        "web/src/features/crew/autopilot/approvals/pages.test.tsx “Crew Preview off” and "
        "web/src/features/crew/needsyou/inbox.test.tsx “the Inbox tab of the Crew page”); the "
        "Planned pill on the Review tab stays because this frame draws a view inside the tab that "
        "the app’s Review tab (which lists the Review queue only) does not draw.</p>"
    )
    return rep(s, old_p, new_p)


def edit_backtest_estimate(s):
    s = rep(s, EST_NOTE_OLD, EST_NOTE_NEW)
    s = rep(s, EST_START_OLD, EST_START_NEW)
    old_p = (
        "<p>The estimate before a backtest starts, as the app reads it from GET "
        "/api/crew/backtest/estimate. The page says how many merged pull requests a backtest may "
        "replay (the last 180 days, 30 days old or more), whether outcomes can be measured from "
        "the escape log (Measured, or Not measured with finding counts only and never a zero) and "
        "the run in progress, if any (a banner then offers its report). Run a backtest opens a "
        "dialog that says what would be replayed: the review lanes and the checks, never the "
        "builder, and nothing is merged, reverted or changed. Built: the page and its dialog; they "
        "read the estimate and send and store nothing. Planned, each with a pill: the estimate per "
        "lane and the tokens per engine (the route serves no token figures and the app has no read "
        "of the lanes or budgets here, so no row per lane is drawn), and Start the backtest, drawn "
        "disabled. The live lane runner is not approved: the service refuses a start, no screen "
        "here starts or stops a run, and this one does not try. Sample: the repo, the 64 pull "
        "requests, the lanes, the engines and the counts are examples. The history window (180 "
        "days), the outcome window (30 days) and the thresholds (a recall rate from 5 confirmed "
        "escapes, a precision rate from 10 findings) are the values the service uses; a budget is "
        "the person’s, one per engine in its own unit, and nothing stores one before a first "
        "backtest. Escapes in these numbers are confirmed escapes only: a revert is a possible "
        "escape at once and a confirmed escape only after a person confirms it, the two are counted "
        "separately, and a possible escape is not in these counts. Pass 217 note. The Crew tab "
        "strip draws Review between Inbox and Flow, as the app does since #1930 "
        "(web/src/product/state/route.ts CREW_TABS; the tab order is asserted by "
        "web/src/features/crew/autopilot/approvals/pages.test.tsx “Crew Preview off” and "
        "web/src/features/crew/needsyou/inbox.test.tsx “the Inbox tab of the Crew page”). The "
        "Planned pill on the Review tab stays: this frame draws a view inside the tab that the "
        "app’s Review tab (it lists the Review queue only) does not draw. Re-read at origin/main "
        "c19f895d9 (git show only, the app checkout never moved; tests read, not run).</p>"
    )
    new_p = (
        "<p>The estimate before a backtest starts, updated in orbyn-engineering#2992 (c760aceab): "
        "web/src/features/crew/backtest/live/LiveEstimate.tsx reads saved crew_backtest_settings "
        "from GET /api/crew/backtest/start-view together with estimate.lanes (estimated_tokens "
        "and over_budget) from GET /api/crew/backtest/estimate. The page shows how many merged "
        "pull requests a backtest may replay (the last 180 days, 30 days old or more), whether "
        "outcomes can be measured from the escape log (Measured, or Not measured with finding "
        "counts only and never a zero), and any run in progress (a banner offers its report). When "
        "settings are configured, LiveEstimate.tsx renders the per-lane Lane / Replays / Estimate "
        "/ Your budget table cleanly without Planned pills, routes over-budget ranges to "
        "OverBudgetDialog (backtest-over-budget), and wires Start the backtest (disabled only when "
        "no run budget is saved yet; when configured, clicking sends POST "
        "/api/crew/backtest/start and cleanly surfaces 422 Unsupported when LaneRunner is None "
        "without faking a run). Verified in web/src/features/crew/backtest/live/live.test.tsx "
        "(‘keeps Start disabled when no run budget is saved yet, and cancels cleanly’ and ‘wires "
        "Start the backtest and surfaces 422 Unsupported cleanly without faking a run’). Sample: "
        "the repo, 64 pull requests, lanes, engines, and counts are examples. The history window "
        "(180 days), outcome window (30 days), and thresholds (recall from 5 confirmed escapes, "
        "precision from 10 findings) are the service values; budgets are per engine in each "
        "engine’s own unit; escapes are confirmed escapes only (reverts are possible escapes, "
        "counted separately). Pass 217 note: the Crew tab strip draws Review between Inbox and "
        "Flow (web/src/product/state/route.ts CREW_TABS; "
        "web/src/features/crew/autopilot/approvals/pages.test.tsx “Crew Preview off” and "
        "web/src/features/crew/needsyou/inbox.test.tsx “the Inbox tab of the Crew page”); the "
        "Planned pill on the Review tab stays because this frame draws a view inside the tab that "
        "the app’s Review tab (which lists the Review queue only) does not draw.</p>"
    )
    return rep(s, old_p, new_p)


def edit_entry_crew_backtest_page(s):
    s = rep(s, ENTRY_LANES_BADGE_OLD, "")
    s = rep(s, ENTRY_BUDGET_BADGE_OLD, "")
    s = rep(
        s,
        "<small>No backtest has run in this project, so no lane is stored, and the service doesn’t "
        "guess a set. Choosing lanes before a first backtest is not built.</small>",
        "<small>No backtest has run in this project yet, and no opt-in lanes are configured; the "
        "service doesn’t guess a set.</small>",
    )
    s = rep(
        s,
        "<small>No backtest has run in this project, so no budget is stored. Each engine will have "
        "its own, in its own unit and never added up. Setting one before a first backtest is not "
        "built.</small>",
        "<small>No opt-in budget is stored yet. Each engine has its own token budget, in its own "
        "unit and never added up.</small>",
    )
    old_p = (
        "<p>The page the Reviewer backtest row opens. It says plainly at the top that the live "
        "runner is not approved and a backtest can’t start. Below, the rows: what a backtest "
        "replays (fixed text), which pull requests it may replay (from the estimate: 64 merged "
        "pull requests 30 days old or more, in the last 180 days) and whether outcomes are "
        "measured (from the escape log). This project never ran a backtest, so start-view answers "
        "run: null: Which lanes and Run budget read Not set, each with a Planned pill (nothing "
        "stores a lane set or a budget before a first run, and no route sets one), and Last "
        "backtest reads None yet. Open the estimate opens backtest-estimate, which reads and "
        "starts nothing. The two limits of what a backtest tells you are the box at the foot. "
        "Built, read against orbyn-engineering origin/main: the estimate and the report reads, and "
        "since #1041 GET /api/crew/backtest/start-view?project=, which serves the project’s most "
        "recent run: its id and state, each lane’s lane, engine, model and kind (review, check, or "
        "null for a lane recorded before kinds were kept) and one token budget per engine, never "
        "summed; with no run it serves run: null and nothing is defaulted. The report serves each "
        "lane’s kind too (the web fix #1103). Built since this was written: the page reads "
        "start-view and draws the last run’s lanes, kinds and per-engine budgets "
        "(web/src/features/crew/backtest/live/, web/src/features/crew/entry.test.tsx, "
        "start-view.test.tsx). Tests that name this frame’s state: entry.test.tsx “shows the "
        "not-approved line first, then the rows from the estimate and the last run’s lanes and "
        "budgets” and start-view.test.tsx “draws Not set and None yet without inventing a lane "
        "when the project never ran a backtest”. The page still draws no Start and no Stop "
        "(entry.test.tsx “draws no start and no stop, and opening it sends only the two reads”). "
        "Still Planned, with a pill: choosing lanes or a budget before a first backtest (nothing "
        "stores them before a run, and no route sets or edits a budget; a budget is per engine, "
        "not per lane, so there is no per-lane budget to edit and no refusal to draw). The live "
        "runner is not approved: the service refuses a start, no screen sends one, and the page "
        "says so in plain words; nothing here starts, stops or changes a backtest. Sample: the "
        "project, dates, lanes, engines, models, budgets and tokens are examples.  Pass 198 note. "
        "The sentence “Not built … the web page reads the estimate only today” is corrected: the "
        "page reads start-view. The other claims of this caption were not re-judged here.</p>"
    )
    new_p = (
        "<p>The page the Reviewer backtest row opens, reconciled with orbyn-engineering#2992 "
        "(c760aceab). Below the banner, the rows show what a backtest replays (fixed text), which "
        "pull requests it may replay (from the estimate: 64 merged pull requests 30 days old or "
        "more, in the last 180 days), whether outcomes are measured (from the escape log), and "
        "saved opt-in settings or the last run from GET /api/crew/backtest/start-view?project=. "
        "When this project has never run a backtest and has no saved opt-in settings yet, Which "
        "lanes and Run budget read Not set without Planned pills, and Last backtest reads None "
        "yet; Open the estimate opens backtest-estimate, and the explainer box sits at the foot. "
        "LivePage.tsx now supports opt-in settings via SettingsEditor.tsx and POST "
        "/api/crew/backtest/settings (persisted as crew_backtest_settings in project preferences, "
        "never_sync / SERVICE_OWNED, personKey required, zero SQLite migrations) without Planned "
        "pills on Which lanes or Run budget, and offers Set a run budget / Edit (and Run a "
        "backtest once configured). Verified in "
        "web/src/features/crew/backtest/live/start-view.test.tsx (‘draws the unset banner and Set "
        "a run budget CTA when unconfigured, without Planned pills’ and ‘opens the opt-in editor "
        "and saves via POST /api/crew/backtest/settings’) and web/src/features/crew/entry.test.tsx "
        "(‘shows the unset banner when no run budget is saved, and opening sends only the two "
        "reads’ and ‘shows the configured banner, then the rows from the estimate and saved opt-in "
        "lanes and budgets’). Live LaneRunner stays None, so starting a run from the estimate "
        "returns 422 Unsupported cleanly when no replay engine is connected, and opening this page "
        "still sends only the two reads (estimate and start-view). The report and start-view serve "
        "each lane’s kind (review, check, or null for legacy runs recorded before kinds were "
        "kept) and per-engine budgets, never summed. Sample: the project, dates, lanes, engines, "
        "models, budgets, and tokens are examples. Pass 198 note: the page reads start-view as "
        "well as estimate.</p>"
    )
    return rep(s, old_p, new_p)


def main():
    t = open(CD, encoding="utf-8", newline="").read()

    if t.count(PIN) == len(TARGET_IDS):
        print("Pass 554: already applied (0 changes)")
        sys.exit(0)

    t = edit_doc(
        t,
        "backtest-settings-unset",
        edit_backtest_settings_unset,
        expected_h2_after=UNSET_H2_NEW,
        expected_tag_reps=[
            (UNSET_H2_OLD, UNSET_H2_NEW),
            (UNSET_BADGE_OLD, ""),
        ],
    )
    t = edit_doc(
        t,
        "backtest-settings",
        edit_backtest_settings,
        expected_h2_after=SET_H2_NEW,
        expected_tag_reps=[
            (SET_H2_OLD, SET_H2_NEW),
            (SET_BADGE_OLD, ""),
        ],
    )
    t = edit_doc(
        t,
        "backtest-over-budget",
        edit_backtest_over_budget,
        expected_h2_after=OVER_H2_NEW,
        expected_tag_reps=[
            (OVER_H2_OLD, OVER_H2_NEW),
            (OVER_HDR_BADGE_OLD, ""),
            (OVER_DLG_BADGE_OLD, ""),
        ],
    )
    t = edit_doc(
        t,
        "backtest-estimate",
        edit_backtest_estimate,
        expected_tag_reps=[
            (EST_NOTE_OLD, EST_NOTE_NEW),
            (EST_START_OLD, EST_START_NEW),
        ],
    )
    t = edit_doc(
        t,
        "entry-crew-backtest-page",
        edit_entry_crew_backtest_page,
        expected_tag_reps=[
            (ENTRY_LANES_BADGE_OLD, ""),
            (ENTRY_BUDGET_BADGE_OLD, ""),
        ],
    )

    assert t.count(PIN) == len(TARGET_IDS), (PIN, t.count(PIN))
    assert "setting a run budget or a lane set is not built" not in t
    assert "setting a budget or a lane set is not built" not in t
    assert "the estimate route serves no token figures" not in t
    assert "the route serves no token figures and the app has no read of the lanes or budgets here" not in t
    assert "and Start the backtest, drawn disabled" not in t
    assert "draws Not set and None yet without inventing a lane when the project never ran a backtest" not in t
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
        f"Pass 554 applied: {size_bytes} bytes, {len(ids)} sections, doc_bal={doc_bal}, bad_bal={bad_bal}"
    )


if __name__ == "__main__":
    main()
