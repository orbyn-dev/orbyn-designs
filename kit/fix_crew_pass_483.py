#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 483: update 6 dashboard frames (dash-default, dash-breakdown,
dash-area-history, dash-filters, dash-empty, dash-metric) in
artifacts/crew-designs.html with real-browser Playwright E2E citations from
app #2924 (merge ab1fac221, web/e2e/real/crew-dashboard.spec.ts, G18 Crew
Dashboard).
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CD = os.path.join(ROOT, "artifacts", "crew-designs.html")
DRY = "--dry-run" in sys.argv

SPEC = "web/e2e/real/crew-dashboard.spec.ts"
T_EMPTY = (
    "'the dashboard reads the real route with the period and offset, "
    "and draws its real zero figures'"
)
T_404 = "'a project the service does not know answers 404 on the dashboard route'"
T_POPULATED = (
    "'the populated dashboard clears min_rate_sample, renders real rates, "
    "breakdowns, reverts, live needs-you and project count'"
)

PIN = "Pass 483 (app #2924, merge ab1fac221, real-browser E2E for G18 Crew Dashboard)."

OLD_FILTERS_PREFIX = (
    "<p>Beta (jsdom-tested; web/src/features/crew/dashboard/live.test.tsx, "
    "‘asks for the counts only when the menu opens, with the page's period, and draws them’, "
    "‘reads the counts again for the period picked, and asks once for each period’, "
    "‘draws the served history read: autonomy and cycle time from the service, and the other periods choosable’). "
    "Not asserted: real-service run, pixels and colour (jsdom)."
)

NEW_FILTERS_PREFIX = (
    "<p>Beta (jsdom and real-browser tested; app #2924, merge ab1fac221, "
    f"{SPEC}; web/src/features/crew/dashboard/live.test.tsx). "
    "Jsdom tests in live.test.tsx cover "
    "‘asks for the counts only when the menu opens, with the page's period, and draws them’, "
    "‘reads the counts again for the period picked, and asks once for each period’, and "
    "‘draws the served history read: autonomy and cycle time from the service, and the other periods choosable’. "
    f"Real-service Playwright E2E against orbynd ({SPEC}) verifies: "
    f"{T_EMPTY} confirms #/crew/review/dashboard requests GET /api/crew/dashboard with project, days=60, and "
    "utc_offset_minutes, and switching the Period radiogroup from 60 days to 30 days triggers a 200 read with "
    f"days=30 and marks 30 days checked; {T_404} confirms an unknown project answers 404 (not_found); and "
    f"{T_POPULATED} (10 merges seeded on Linux via the debug-only POST /api/crew/dev/seed-merges seam with "
    "ORBYN_DEV_SEED_MERGES=1 and fakeEngines: true) clicks Project: dashboard-repo, verifies menuitemradio "
    "'dashboard-repo, 10 merges' inside the Project menu, and closes it with Escape. "
    "Caveat: truncated project-count fallback and All projects are not exercised in crew-dashboard.spec.ts. "
    "Not asserted: pixels, colours, motion."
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


def rep(s, a, b):
    assert s.count(a) == 1, ("mismatch", a[:90], s.count(a))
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
    s = fn(o)
    assert bal(s) == 0, i
    return rep(t, o, s)


def prepend_beta(s, lead):
    return rep(s, "</h2><p>", "</h2><p>" + lead + " ")


def append_pin(s, note):
    return rep(s, '</p><div class="stage">', " " + note + '</p><div class="stage">')


def edit_dash_default(s):
    lead = f"Beta (real-browser tested; app #2924, merge ab1fac221, {SPEC})."
    note = (
        f"Real-service Playwright E2E against orbynd (app #2924, merge ab1fac221, {SPEC}): "
        f"{T_EMPTY} verifies GET /api/crew/dashboard returns min_rate_sample: 10 and min_median_sample &gt; 0 and "
        f"that #/crew/review/dashboard sends project, days=60, and utc_offset_minutes; {T_404} verifies an "
        f"unknown project returns 404 (not_found); and {T_POPULATED} verifies 10 seeded merges clear "
        f"min_rate_sample (10) and render 6 [data-tile] tiles without 'too few for a rate': live Right now "
        f"(Needs you: 1, 'A merge that waits'; Working: 'Nothing is running.'), Autonomy (100%, '10 of 10 merges "
        f"· last 60 days'), Cycle time ('Not measured', '10 merges'), Cost ('Per engine', 'No engine reported a "
        f"cost', '10 merges · last 60 days'), and Revert rate (10%, '1 of 10 merges reverted', '0 reverted "
        f"automatically, 1 by you · 10 merges'). Caveat: because Crew workers are refused off macOS, the "
        f"populated Linux suite seeds 10 real git commits via the debug-only POST /api/crew/dev/seed-merges seam "
        f"(ORBYN_DEV_SEED_MERGES=1, fakeEngines: true), leaving cost: null ('No engine reported a cost') and "
        f"cycle: null ('Not measured'). Not asserted: pixels, colours, motion. {PIN}"
    )
    return append_pin(prepend_beta(s, lead), note)


def edit_dash_breakdown(s):
    lead = f"Beta (real-browser tested; app #2924, merge ab1fac221, {SPEC})."
    note = (
        f"Real-service Playwright E2E against orbynd (app #2924, merge ab1fac221, {SPEC}): "
        f"{T_POPULATED} verifies GET /api/crew/dashboard and the rendered By engine and By area tables from 10 "
        f"seeded merges (6 under a codex lead thread, 4 under a claude lead thread, all touching src with 1 "
        f"person revert): By engine shows codex (6 merges), claude (4 merges), and 'No cost reported' (cost: "
        f"null on seeded rows); By area (headed 'By area' with 'Open Trust') shows Autonomy, src, 10 merges, "
        f"'100% merged without you · 10 of 10', '1 of 10', and 'reverted · 10%'. Caveat: populated rows are "
        f"seeded on Linux via the debug-only POST /api/crew/dev/seed-merges seam (ORBYN_DEV_SEED_MERGES=1, "
        f"fakeEngines: true), so per-engine token costs and 'too few for a rate' row labels inside By engine "
        f"(6 and 4 merges) are not asserted there. Not asserted: pixels, colours, motion. {PIN}"
    )
    return append_pin(prepend_beta(s, lead), note)


def edit_dash_area_history(s):
    lead = f"Beta (real-browser tested; app #2924, merge ab1fac221, {SPEC})."
    note = (
        f"Real-service Playwright E2E against orbynd (app #2924, merge ab1fac221, {SPEC}): "
        f"{T_POPULATED} verifies the rendered Autopilot by area table for 10 seeded merges in src: Now, src, "
        f"Full, 'Follows your ceiling', '1 of 10', 'reverted · 14 days · 10 merges', and 'Not measured' "
        f"(escapes). Caveats: populated merges are seeded on Linux via the debug-only POST /api/crew/dev/seed-merges "
        f"seam (ORBYN_DEV_SEED_MERGES=1, fakeEngines: true); the 'Changes of mode' history table, auto-demotion "
        f"rows, and Planned upward-earning promotion row drawn in this frame are not exercised by "
        f"crew-dashboard.spec.ts. Not asserted: pixels, colours, motion. {PIN}"
    )
    return append_pin(prepend_beta(s, lead), note)


def edit_dash_filters(s):
    s = rep(s, OLD_FILTERS_PREFIX, NEW_FILTERS_PREFIX)
    return append_pin(s, PIN)


def edit_dash_empty(s):
    lead = f"Beta (real-browser tested; app #2924, merge ab1fac221, {SPEC})."
    note = (
        f"Real-service Playwright E2E against orbynd (app #2924, merge ab1fac221, {SPEC}): "
        f"{T_EMPTY} verifies GET /api/crew/dashboard returns real zero figures (merges: 0, unaided: 0, "
        f"reverted: 0, empty weeks/engines/areas/reverts/recent, min_rate_sample: 10, min_median_sample &gt; 0, "
        f"live.needs_you: [], live.working: []) and the page renders 'No merges yet', 'When Crew merges a change "
        f"in my-repo...', and the live Right now group with 2 [data-tile] tiles (Needs you: 'Nothing waits for "
        f"you.'; Working: 'Nothing is running.') and zero window tiles; {T_404} verifies an unknown project "
        f"answers 404 (not_found). Caveat: runs on Linux with startProject({{ crewPreview: true, fakeEngines: "
        f"true }}); the disabled Planned 'Open the Review queue' button is not clicked. "
        f"Not asserted: pixels, colours, motion. {PIN}"
    )
    return append_pin(prepend_beta(s, lead), note)


def edit_dash_metric(s):
    lead = f"Beta (real-browser tested; app #2924, merge ab1fac221, {SPEC})."
    note = (
        f"Real-service Playwright E2E against orbynd (app #2924, merge ab1fac221, {SPEC}): "
        f"{T_POPULATED} clicks 'Open revert rate by week' on the Revert rate tile and verifies 'Reverted "
        f"merges by week', 'The revert', the .cx-t10list detail row ('Dev seed merge &lt;sha&gt;.', 'Reverted by "
        f"you'), and returning via 'All metrics' to all 6 [data-tile] tiles (plus reverted_reason: 'Broke the "
        f"build.' on GET /api/crew/autopilot/review). Caveats: populated merges are seeded on Linux via the "
        f"debug-only POST /api/crew/dev/seed-merges seam (ORBYN_DEV_SEED_MERGES=1, fakeEngines: true); the spec "
        f"exercises 10 seeded merges with 1 person revert ('The revert') rather than this frame's 38 sample "
        f"merges and 2 reverts ('The two reverts', auto-revert 'cause certain'), and does not open the Autonomy "
        f"or Cycle time weekly views. Not asserted: pixels, colours, motion. {PIN}"
    )
    return append_pin(prepend_beta(s, lead), note)


EDITS = [
    ("dash-default", edit_dash_default),
    ("dash-breakdown", edit_dash_breakdown),
    ("dash-area-history", edit_dash_area_history),
    ("dash-filters", edit_dash_filters),
    ("dash-empty", edit_dash_empty),
    ("dash-metric", edit_dash_metric),
]


def main():
    t = open(CD, encoding="utf-8", newline="").read()

    if t.count(PIN) == len(EDITS):
        print("Pass 483: already applied")
        sys.exit(0)

    for fid, fn in EDITS:
        t = edit_doc(t, fid, fn)

    assert t.count(PIN) == len(EDITS), (t.count(PIN), len(EDITS))

    ids = re.findall(r'<section id="([^"]+)"', t)
    assert len(ids) == len(set(ids)), "duplicate ids"
    size_bytes = len(t.encode("utf-8"))
    assert size_bytes < 16_600_000, ("size guard", size_bytes)

    if DRY:
        print("dry run ok", size_bytes)
        sys.exit(0)

    open(CD, "w", encoding="utf-8", newline="").write(t)
    print("Pass 483 applied", size_bytes)


if __name__ == "__main__":
    main()
