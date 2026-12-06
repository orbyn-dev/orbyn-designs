#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 541: reconcile lane-finding, lane-finding-states, lane-anatomy, lane-security,
and flow-gates in artifacts/crew-designs.html with shipped orbyn-engineering#2965
(merge f474d8069, Closes #2893). Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CD = os.path.join(ROOT, "artifacts", "crew-designs.html")
DRY = "--dry-run" in sys.argv

PIN_2965 = "Pass 541 (app #2965, merge f474d8069, Closes #2893)"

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
        assert "<" not in text_only and ">" not in text_only, (i, "unescaped angle bracket in prose", text_only)
    return rep(t, o, s)


def edit_lane_finding(s):
    return rep(
        s,
        "Designer ruling (#2893): display the lane's own commit short SHA (7-char monospace, copyable) in the "
        "lane header, and offer \"Mark as not a problem\" as a secondary confirmation action "
        "(POST /api/crew/flow/findings/{id}/dismiss; asks once with optional 1-line reason, flips status to "
        "Dismissed with muted badge, and stops blocking the gate). Pass 493 (#2893).",
        "Shipped service &amp; contract (app #2965, merge f474d8069, Closes #2893): "
        "POST /api/crew/flow/findings/{id}/dismiss is live (Person-key and local-only; returns 403 otherwise), "
        "validates an optional single-line reason (at most 200 chars), writes an immutable dismissal and "
        "crew.review.dismiss_finding audit row first, is idempotent (keeping the first reason), exposes "
        "FlowFinding.commit and FlowFindingDismissal { reason, at }, and rejects findings filed by a "
        "finding_check second-review run (verified in crates/orbyn-core/src/crew/tests/review.rs "
        "dismissing_a_finding_validates_audits_flips_lane_gate_and_later_confirmed_still_blocks, "
        "crates/orbynd/src/routes/crew_tasks_tests.rs "
        "dismiss_finding_route_requires_person_key_is_local_only_and_updates_flow, and "
        "crates/orbyn-core/src/crew/tests/flow.rs "
        "flow_task_and_lane_expose_route_rejections_titles_branch_and_dismissed_findings); the web UI commit "
        "short SHA header and \u201cMark as not a problem\u201d dismiss button/dialog remain Planned until web "
        f"wiring lands. {PIN_2965}.",
    )


def edit_lane_finding_states(s):
    return rep(
        s,
        "(verified in web/src/features/crew/flow/live/LaneDetail.test.tsx; dismiss write flow remains #2893). "
        "Pass 525 (app #2963, merge 383ef5892, #798).",
        "(verified in web/src/features/crew/flow/live/LaneDetail.test.tsx). "
        "Pass 525 (app #2963, merge 383ef5892, #798). App #2965 (merge f474d8069, Closes #2893) ships "
        "POST /api/crew/flow/findings/{id}/dismiss and wire status \"dismissed\" "
        "(FlowFindingDismissal { reason, at }, blocks: false, flipping the lane gate Fail -&gt; Pass while "
        "newer non-dismissed confirmed findings still block); the web UI dismissal trigger remains Planned "
        f"until web wiring lands. {PIN_2965}.",
    )


def edit_lane_anatomy(s):
    return rep(
        s,
        "Pass 525 (app #2963, merge 383ef5892, #798).</p>",
        "Pass 525 (app #2963, merge 383ef5892, #798). Shipped service &amp; contract (app #2965, merge "
        "f474d8069, Closes #2893): FlowLaneDetail now serves worker_branch, worker_thread_id, "
        "worker_thread_title, lane_thread_id, lane_thread_title, and route (FlowRoute.rejected carrying "
        "FlowRouteRejection entries), verified in crates/orbyn-core/src/crew/tests/flow.rs "
        "flow_task_and_lane_expose_route_rejections_titles_branch_and_dismissed_findings; web UI rendering of "
        f"branch/thread links and the rejected-engine list remains Planned until web wiring lands. {PIN_2965}.</p>",
    )


def edit_lane_security(s):
    return rep(
        s,
        "Designer ruling (#2893): display the author's worker branch (monospace, single-line ellipsis with "
        "tooltip) and clickable linked thread title (routing to #/threads/{thread_id}) in the Security lane "
        "header metadata row. Pass 493 (#2893).",
        "Shipped contract &amp; service (app #2965, merge f474d8069, Closes #2893): FlowLaneDetail now serves "
        "worker_branch, worker_thread_id/worker_thread_title, lane_thread_id/lane_thread_title (for "
        "#/threads/{thread_id} links), and route.rejected (FlowRouteRejection), verified in "
        "crates/orbyn-core/src/crew/tests/flow.rs "
        "flow_task_and_lane_expose_route_rejections_titles_branch_and_dismissed_findings; the web Security "
        f"lane header metadata UI row (branch and linked thread title) remains Planned until web wiring lands. {PIN_2965}.",
    )


def edit_flow_gates(s):
    return rep(
        s,
        "Pass 533 (app #2967, merge 980850fa3, #797).</p>",
        "Pass 533 (app #2967, merge 980850fa3, #797). Shipped service &amp; contract (app #2965, merge "
        "f474d8069, Closes #2893): POST /api/crew/flow/findings/{id}/dismiss (FlowFindingDismissal) now "
        "unblocks the lane gate (Fail -&gt; Pass) while later non-dismissed confirmed findings still block "
        "(verified in crates/orbyn-core/src/crew/tests/review.rs "
        "dismissing_a_finding_validates_audits_flips_lane_gate_and_later_confirmed_still_blocks). "
        f"{PIN_2965}.</p>",
    )


EDITS = [
    ("lane-finding", edit_lane_finding),
    ("lane-finding-states", edit_lane_finding_states),
    ("lane-anatomy", edit_lane_anatomy),
    ("lane-security", edit_lane_security),
    ("flow-gates", edit_flow_gates),
]


def main():
    t = open(CD, encoding="utf-8", newline="").read()

    if t.count(PIN_2965) == len(EDITS):
        print("Pass 541: already applied (0 changes)")
        sys.exit(0)

    for fid, fn in EDITS:
        t = edit_doc(t, fid, fn)

    assert t.count(PIN_2965) == len(EDITS), t.count(PIN_2965)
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
    print(f"Pass 541 applied: {size_bytes} bytes, {len(ids)} sections, bad_bal={bad_bal}")


if __name__ == "__main__":
    main()
