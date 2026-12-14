#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 561: reconcile capacity-over, capacity-resumed, capacity-settings-paused-banner,
and review-queue in artifacts/crew-designs.html with shipped CapacityBanner.tsx
(#1984 18e350f0e / #1987 331318446), ReviewTab actions (#2527 cb5e1b018),
ReviewViews (Review queue / Merge queue / Digest / Dashboard), and ReviewTab.test.tsx
on orbyn-engineering origin/main (a5b60622a34). Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CD = os.path.join(ROOT, "artifacts", "crew-designs.html")
DRY = "--dry-run" in sys.argv

PIN = "Pass 561 (app #1984 / #1987, merges 18e350f0e / 331318446; #2527, merge cb5e1b018)."

TARGET_IDS = [
    "capacity-over",
    "capacity-resumed",
    "capacity-settings-paused-banner",
    "review-queue",
]

EXPECTED_BAD_BAL = [
    "needsyou-could-not-start",
    "needsyou-could-not-start-narrow",
    "autonomy-override-warning",
    "autonomy-override-off-warning",
]

BADGE_REVIEW_TAB = (
    '<span class="cwpv" style="height:16px;margin-left:6px;vertical-align:middle" '
    'title="Planned: the app’s Review tab (after Inbox, #1930) lists the Review queue only; '
    'this view is drawn here and is reached another way">Planned</span>'
)

BADGE_OVER_BANNER = (
    '<span class="cwpv" style="margin-left:6px;height:16px" '
    'title="Planned: the app’s Review tab draws no capacity banner; the app draws it on the '
    'settings sheet instead">Planned</span>'
)

BADGE_RESUMED_BANNER = (
    '<span class="cwpv" style="margin-left:6px;height:16px" '
    'title="Planned: the app draws this only on sample data; it does not read the capacity '
    'routes">Planned</span>'
)

BADGE_CARD_ACTIONS = (
    '<span class="cwpv" title="Planned: a merge has no page of its own in the app yet, so the '
    'live Review tab draws neither Comment nor Revert, and its Looks good is disabled (not '
    'connected)">Planned</span>'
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


def edit_doc(t, i, fn, expected_h2_before, expected_h2_after, expect_same_tags=True):
    o = sec(t, i)
    h2_before = re.search(r"<h2>.*?</h2>", o, re.DOTALL).group(0)
    assert h2_before == expected_h2_before, (i, "unexpected h2_before", h2_before)
    tags_expected = tag_seq(o)

    s = fn(o)

    h2_after = re.search(r"<h2>.*?</h2>", s, re.DOTALL).group(0)
    assert h2_after == expected_h2_after, (i, "unexpected h2_after", h2_after)
    if expect_same_tags:
        assert tag_seq(s) == tags_expected, (i, "HTML tags changed unexpectedly")
    assert bal(s) == 0, (i, "unbalanced HTML", bal(s))
    assert PIN in s, (i, "missing PIN")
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


def edit_capacity_over(s):
    s = rep(
        s,
        "<h2>Review queue over its limit: starts paused (Planned)</h2>",
        "<h2>Review queue over its limit: starts paused</h2>",
    )
    old_p = (
        "<p>When the High and Medium changes waiting for you pass the limit (9 against 8), the Review queue says so in one banner: "
        "new Low-priority starts are paused, what carries on (running work, tasks the person starts, High-priority work), and what to do "
        "(open the oldest, or change the limit). The count and the limit sit in the tool row. It is neutral: Crew is holding, nothing failed, "
        "and no merge is blocked. Review one change and the queue is back at the limit. Sample: engines, areas, merges, lines, dates and counts "
        "are examples. The limit, the sampling plan and the date provenance began are Proposed: Engineering sets the real ones. Planned: the "
        "app’s Review tab (#1930) draws no capacity banner (liveQueue.ts sets none). It draws the same banner on the settings sheet "
        "(capacity-settings-paused-banner), read from the capacity route and with no buttons. The rest of this screen is sample data with every "
        "button disabled (“Crew is not connected to this app yet”). The rate-limit row changes web/server/rate-limit.ts, a plain source path: "
        "crates/orbyn-core/src/crew/autopilot/merge/risk.rs score() has no rule that fires for it (no sensitive word in the path, 2 files and "
        "31 lines are not large, no hot revert rate), so it is Medium, “ordinary feature work” (lines 334-338); the old path auth/login.ts would "
        "have been High (“it touches auth, keys or crypto”). Pass 217 note. The Crew tab strip draws Review between Inbox and Flow, as the app "
        "does since #1930 (web/src/product/state/route.ts CREW_TABS; the tab order is asserted by "
        "web/src/features/crew/autopilot/approvals/pages.test.tsx “Crew Preview off” and web/src/features/crew/needsyou/inbox.test.tsx "
        "“the Inbox tab of the Crew page”). The Planned pill on the Review tab stays: this frame draws a view inside the tab that the app’s "
        "Review tab (it lists the Review queue only) does not draw. A caption sentence that said the beta has no Review tab is corrected: the app "
        "has one (#1930), and it lists the Review queue only. The capacity banner and the “Show all 9” grouping are not drawn by the Review tab "
        "(liveQueue.ts sets no banner). The cards read as the app’s cards. Re-read at origin/main c19f895d9 (git show only, the app checkout never "
        "moved; tests read, not run). Designer spec: when concurrent crew slots or daily budget reach the cap, queued tasks pause with a neutral "
        '"Waiting for capacity" pill (capacity-paused-board / capacity-paused-card) and resume automatically in FIFO order when capacity frees '
        "(capacity-resumed). Pass 502.</p>"
    )
    new_p = (
        "<p>Beta (jsdom-tested; app pull requests #1984 / #1987, merges 18e350f0e / 331318446, and #2527, merge cb5e1b018): "
        "when the High and Medium changes waiting for you pass the limit (9 against 8), "
        "web/src/features/crew/autopilot/review/{CapacityBanner,ReviewTab}.tsx and capacityBannerModel.ts render the neutral "
        'role="status" over-limit banner above the Review queue ("New low-priority starts are paused: your review queue is over its limit." '
        "plus waiting and limit counts, what carries on, and \"Change the limit\" navigating to #/settings/crew/capacity, with no Dismiss button; "
        "while the capacity read loads or fails, the queue still renders with no banner and sends no writes), and every card renders enabled "
        "Looks good, Comment, and Revert actions (useReviewActions.tsx). "
        "Tests in web/src/features/crew/autopilot/review/ReviewTab.test.tsx: "
        "'draws the over banner with the paused counts, a link to the limit, and a Planned way to the oldest merge', "
        "'draws the over banner above Nothing to review as well', "
        "'keeps the queue and draws no banner when the capacity read fails', and "
        "'has no page to open: titles are text, and Looks good, Comment and Revert are drawn on every card and enabled'. "
        "The Crew tab strip draws Review between Inbox and Flow (web/src/product/state/route.ts CREW_TABS; asserted by "
        "pages.test.tsx \"Crew Preview off\" and inbox.test.tsx \"the Inbox tab of the Crew page\"), and ReviewViews renders 4 linked sub-views "
        "(Review queue, Merge queue, Digest, Dashboard). "
        'Planned: "Open the oldest" remains disabled and marked Planned in CapacityBanner.tsx (&lt;Act label="Open the oldest" planned /&gt;), '
        'Low-risk batch "Show all 9" grouping, the Trust sub-view (omitted until rework, precision, and solo reads exist), and Taskboard held-card '
        "pause rows (capacity-paused-board / capacity-paused-card; designer spec: queued tasks pause with a neutral \"Waiting for capacity\" pill "
        "and resume in FIFO order when capacity frees, Pass 502). "
        "Sample: engines, areas, merges, lines, dates and counts are examples (web/server/rate-limit.ts scores Medium in "
        "crates/orbyn-core/src/crew/autopilot/merge/risk.rs score(), lines 334-338; Pass 217 note). "
        f"Reconciled at orbyn-engineering origin/main a5b60622a34 (git show only; tests read, not run). {PIN}</p>"
    )
    s = rep(s, old_p, new_p)
    s = rep(s, f'<span class="on">Review{BADGE_REVIEW_TAB}</span>', '<span class="on">Review</span>')
    s = rep(
        s,
        f"<b>New low-priority starts are paused: your review queue is over its limit.{BADGE_OVER_BANNER}</b>",
        "<b>New low-priority starts are paused: your review queue is over its limit.</b>",
    )
    s = rep(
        s,
        f'<span class="ghost">Revert</span>{BADGE_CARD_ACTIONS}</div>',
        '<span class="ghost">Revert</span></div>',
        count=5,
    )
    return s


def edit_capacity_resumed(s):
    s = rep(
        s,
        "<h2>Review queue back under its limit: starts resumed (Planned)</h2>",
        "<h2>Review queue back under its limit: starts resumed</h2>",
    )
    old_p = (
        "<p>When the count is back at the limit or under it, the banner says the paused starts have resumed, how many began and when, and where "
        "to see them. Nothing needs the person: it is neutral and goes away when the person dismisses it or at the next pause. Sample: engines, "
        "areas, merges, lines, dates and counts are examples. The limit, the sampling plan and the date provenance began are Proposed: Engineering "
        "sets the real ones. Planned: the app draws this screen on sample data with every button disabled (“Crew is not connected to this app "
        "yet”). The Review capacity settings and Review coverage pages read the capacity routes (orbyn-engineering #707); this screen does not, "
        "so nothing on it is measured or stored. The rate-limit row changes web/server/rate-limit.ts, a plain source path: "
        "crates/orbyn-core/src/crew/autopilot/merge/risk.rs score() has no rule that fires for it (no sensitive word in the path, 2 files and "
        "31 lines are not large, no hot revert rate), so it is Medium, “ordinary feature work” (lines 334-338); the old path auth/login.ts would "
        "have been High (“it touches auth, keys or crypto”). Pass 217 note. The Crew tab strip draws Review between Inbox and Flow, as the app "
        "does since #1930 (web/src/product/state/route.ts CREW_TABS; the tab order is asserted by "
        "web/src/features/crew/autopilot/approvals/pages.test.tsx “Crew Preview off” and web/src/features/crew/needsyou/inbox.test.tsx "
        "“the Inbox tab of the Crew page”). The Planned pill on the Review tab stays: this frame draws a view inside the tab that the app’s "
        "Review tab (it lists the Review queue only) does not draw. The capacity banner and the “Show all 6” grouping are not drawn by the Review "
        "tab. The cards read as the app’s cards. Re-read at origin/main c19f895d9 (git show only, the app checkout never moved; tests read, not "
        "run). Dismiss: a ghost button beside Open the Board. The banner stays until the person dismisses it or the next pause turns the "
        "over-the-limit banner back on; it has no timer. Dismissing is remembered on this device for that one resume only, so a later pause and "
        "resume shows the banner again. Planned like the rest of this screen (agreed with Eng 1, 30 Nov 2026). Pass 226 note.</p>"
    )
    new_p = (
        "<p>Beta (jsdom-tested; app pull requests #1984 / #1987, merges 18e350f0e / 331318446, and #2527, merge cb5e1b018): "
        "when the count is back at or under the limit and held starts have begun, "
        "web/src/features/crew/autopilot/review/{CapacityBanner,ReviewTab}.tsx and capacityBannerModel.ts "
        "(dismissedResumedAt / dismissResumedAt) render the neutral role=\"status\" resumed banner above the Review queue "
        '("New low-priority starts have resumed." with waiting vs. limit count, how many paused tasks began in the newest one\'s minute '
        'in the viewer\'s local time, "Open the Board" navigating to #/crew/board, and a quiet "Dismiss" button remembered per resume '
        "timestamp on this device—with no timer, staying hidden on reloads for that resume, re-appearing on a newer resume, and falling back to "
        "session state if storage refuses), and every card renders enabled Looks good, Comment, and Revert actions (useReviewActions.tsx). "
        "Tests in web/src/features/crew/autopilot/review/ReviewTab.test.tsx: "
        "'draws the resumed banner with the starts in the newest one's minute, in the viewer's local time', "
        "'hides the resumed banner when dismissed, and a later render of the tab keeps it hidden', "
        "'draws the resumed banner again when a later resume has a newer at', "
        "'draws the resumed banner and dismisses it for the session where storage refuses', and "
        "'says at your limit when the queue is back exactly at it, in the singular'. "
        "The Crew tab strip draws Review between Inbox and Flow (CREW_TABS), and ReviewViews renders 4 linked sub-views "
        "(Review queue, Merge queue, Digest, Dashboard). "
        'Planned: Low-risk batch "Show all 6" grouping and the Trust sub-view. '
        "Sample: engines, areas, merges, lines, dates and counts are examples (web/server/rate-limit.ts scores Medium in "
        "crates/orbyn-core/src/crew/autopilot/merge/risk.rs score(), lines 334-338; Pass 217 and Pass 226 notes). "
        f"Reconciled at orbyn-engineering origin/main a5b60622a34 (git show only; tests read, not run). {PIN}</p>"
    )
    s = rep(s, old_p, new_p)
    s = rep(s, f'<span class="on">Review{BADGE_REVIEW_TAB}</span>', '<span class="on">Review</span>')
    s = rep(
        s,
        f"<b>New low-priority starts have resumed.{BADGE_RESUMED_BANNER}</b>",
        "<b>New low-priority starts have resumed.</b>",
    )
    s = rep(
        s,
        f'<span class="ghost">Revert</span>{BADGE_CARD_ACTIONS}</div>',
        '<span class="ghost">Revert</span></div>',
        count=4,
    )
    return s


def edit_capacity_settings_paused_banner(s):
    old_sentence = (
        "The frame that draws it on the Review queue page (capacity-over) is Planned because the app’s Review tab (#1930) "
        "draws no capacity banner, and it is not redrawn here."
    )
    new_sentence = (
        "ReviewTab now also renders the over and resumed banners above the Review queue via CapacityBanner.tsx "
        "(#1984 / #1987, merges 18e350f0e / 331318446; see capacity-over and capacity-resumed)."
    )
    s = rep(s, old_sentence, new_sentence)
    old_tail = "Re-read at origin/main c19f895d9 (git show only, the app checkout never moved; tests read, not run).</p>"
    new_tail = (
        "Re-read at origin/main c19f895d9 (git show only, the app checkout never moved; tests read, not run). "
        f"Reconciled at orbyn-engineering origin/main a5b60622a34. {PIN}</p>"
    )
    return rep(s, old_tail, new_tail)


def edit_review_queue(s):
    old_body = (
        "Looks good is drawn disabled (the app is not connected); Comment, Revert and the title link are not drawn. "
        "The chips count the list; a chip at zero is disabled, and so is Engine: any. "
        "Tests: web/src/features/crew/autopilot/review/ReviewTab.test.tsx “lists the service’s merges ranked as sent, with the proof its "
        "record holds and no guess where it holds none” and “has no page to open and no write: titles are text and Looks good says it is "
        "not connected”; the tab order is asserted by web/src/features/crew/autopilot/approvals/pages.test.tsx “Crew Preview off” and "
        "web/src/features/crew/needsyou/inbox.test.tsx “the Inbox tab of the Crew page”; "
        "web/src/features/crew/autopilot/review/WatchSection.test.tsx “says main is healthy and how many merges are not watched yet”. "
        "The sample is the app’s own mock (web/mock/needsyou.ts, scenario crew-review-queue), minus its “5 more” line, which "
        "needs-one-source-review-queue draws. Not in the read, so not drawn (they stay Planned in the frames that draw them): who built it, "
        "the engine, model and paths, tokens and minutes (the read’s cost is not read by the tab), the batch card for Low merges, the 4 h "
        "and 24 h window sentences and “h left” (the tab prints the due time), Comment, Revert and the title as a link (a merge has no page "
        "of its own yet), an enabled Looks good (the app is not connected), the Merge queue, Digest, Trust, Dashboard and Background "
        "sub-views, the “watched since” health line, the capacity banner, the area marker and the Reverted state (the tab never builds "
        "them). The width at 640 and 320 px has no test: review-narrow-window and review-narrow-panel stay Planned for layout. Sample data. "
        "Pass 217 note. The old frame drew builder, engine, model, paths, cost, a Low batch card and the sub-views; the app draws none of "
        "them. The earlier Medium sample’s risk-rule note (web/nav/redirect.ts scores Medium in "
        "crates/orbyn-core/src/crew/autopilot/merge/risk.rs score(), lines 334-338) no longer applies: the tab draws no path. Re-read at "
        "origin/main c19f895d9 (git show only, the app checkout never moved; tests read, not run).</p>"
    )
    new_body = (
        "Looks good, Comment, and Revert are drawn and enabled on every card (#2527, merge cb5e1b018, useReviewActions.tsx); the merge "
        "title remains plain text with no merge detail page yet. ReviewViews renders 4 linked sub-views (Review queue, Merge queue, Digest, "
        "Dashboard; Trust stays omitted until rework, per-finding reviewer precision, and solo runs reads exist, and Background is its own "
        "Crew tab). CapacityBanner (#1984 / #1987, merges 18e350f0e / 331318446) and BackgroundReviewSection (#2997, merge 41affae88) also "
        "render in ReviewTab. "
        "The chips count the list; a chip at zero is disabled, and so is Engine: any. "
        "Tests: web/src/features/crew/autopilot/review/ReviewTab.test.tsx "
        "\"lists the service's merges ranked as sent, with the proof its record holds and no guess where it holds none\", "
        "\"has no page to open: titles are text, and Looks good, Comment and Revert are drawn on every card and enabled\", "
        "plus the CapacityBanner and BackgroundReviewSection tests in ReviewTab.test.tsx and action tests in reviewActions.test.tsx; "
        "the tab order is asserted by web/src/features/crew/autopilot/approvals/pages.test.tsx “Crew Preview off” and "
        "web/src/features/crew/needsyou/inbox.test.tsx “the Inbox tab of the Crew page”; "
        "web/src/features/crew/autopilot/review/WatchSection.test.tsx “says main is healthy and how many merges are not watched yet”. "
        "The sample is the app’s own mock (web/mock/needsyou.ts, scenario crew-review-queue), minus its “5 more” line, which "
        "needs-one-source-review-queue draws. Still Planned / not drawn on live Review queue cards: who built it, the engine, model and "
        "paths, tokens and minutes (the read’s cost is not read by the tab), the Low-risk batch card, the 4 h and 24 h window sentences and "
        "“h left” (the tab prints the due time), clickable merge title / merge detail page, the Trust sub-view, the “watched since” health "
        "line, the area marker, and the Reverted state. "
        "The 640 and 320 px merge-card narrow layout frames (review-narrow-window and review-narrow-panel) stay Planned for layout "
        "(ReviewTab.test.tsx verifies .ap-box overflow-wrap: anywhere at &lt;= 640px for BackgroundReviewSection cards). Sample data. "
        "Pass 217 note: the earlier Pass 217 frame omitted Comment/Revert, ReviewViews, CapacityBanner, and BackgroundReviewSection, which "
        "have since shipped; the earlier Medium sample’s risk-rule note (web/nav/redirect.ts scores Medium in "
        "crates/orbyn-core/src/crew/autopilot/merge/risk.rs score(), lines 334-338) still does not apply because the tab draws no path. "
        f"Reconciled at orbyn-engineering origin/main a5b60622a34 (git show only; tests read, not run). {PIN}</p>"
    )
    return rep(s, old_body, new_body)


EDITS = [
    (
        "capacity-over",
        edit_capacity_over,
        "<h2>Review queue over its limit: starts paused (Planned)</h2>",
        "<h2>Review queue over its limit: starts paused</h2>",
        False,
    ),
    (
        "capacity-resumed",
        edit_capacity_resumed,
        "<h2>Review queue back under its limit: starts resumed (Planned)</h2>",
        "<h2>Review queue back under its limit: starts resumed</h2>",
        False,
    ),
    (
        "capacity-settings-paused-banner",
        edit_capacity_settings_paused_banner,
        "<h2>Settings › Crew › Review capacity: new Low-priority starts are paused</h2>",
        "<h2>Settings › Crew › Review capacity: new Low-priority starts are paused</h2>",
        True,
    ),
    (
        "review-queue",
        edit_review_queue,
        "<h2>Review queue: what reached main, ranked by risk</h2>",
        "<h2>Review queue: what reached main, ranked by risk</h2>",
        True,
    ),
]


def main():
    t = open(CD, encoding="utf-8", newline="").read()

    if t.count(PIN) == len(TARGET_IDS):
        print("Pass 561: already applied (0 changes)")
        sys.exit(0)

    base_bal = bal(t)
    assert base_bal == 34, ("unexpected base_bal", base_bal)

    for sid, fn, h2_before, h2_after, same_tags in EDITS:
        t = edit_doc(t, sid, fn, h2_before, h2_after, expect_same_tags=same_tags)

    assert t.count(PIN) == len(TARGET_IDS), (PIN, t.count(PIN))

    for sid in ("capacity-over", "capacity-resumed"):
        s = sec(t, sid)
        assert s.count('<span class="cwpv"') == 1, (sid, s.count('<span class="cwpv"'))
        assert '<span class="cwpv">Preview</span>' in s, (sid, "missing Preview badge")

    assert (
        "The frame that draws it on the Review queue page (capacity-over) is Planned because the app’s Review tab (#1930) draws no capacity banner, and it is not redrawn here."
        not in sec(t, "capacity-settings-paused-banner")
    )
    assert (
        "Looks good is drawn disabled (the app is not connected); Comment, Revert and the title link are not drawn."
        not in sec(t, "review-queue")
    )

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
        f"Pass 561 applied: {size_bytes} bytes, unique_ids={len(ids)}, base_bal={base_bal}, head_bal={head_bal}, bad_bal={bad_bal}, double_esc={double_esc}"
    )


if __name__ == "__main__":
    main()
