#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 525: reconcile crew-map, lanes-main, lane-anatomy, lane-rules, and
lane-finding-states in artifacts/crew-designs.html with shipped app PRs #2962
(merge d740f31eb, Closes #2741) and #2963 (merge 383ef5892, #798).
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CD = os.path.join(ROOT, "artifacts", "crew-designs.html")
DRY = "--dry-run" in sys.argv

PIN_2962 = "Pass 525 (app #2962, merge d740f31eb, Closes #2741)"
PIN_2963 = "Pass 525 (app #2963, merge 383ef5892, #798)"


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
    h2_before = re.search(r"<h2>.*?</h2>", o, re.S).group(0)
    assert "Planned" not in h2_before, (i, "unexpected Planned heading", h2_before)
    stage_before = o.split('<div class="stage">', 1)[1]
    s = fn(o)
    h2_after = re.search(r"<h2>.*?</h2>", s, re.S).group(0)
    assert h2_after == h2_before, (i, "heading changed", h2_after)
    stage_after = s.split('<div class="stage">', 1)[1]
    assert stage_after == stage_before, (i, "stage changed")
    assert bal(s) == 0, i
    return rep(t, o, s)


def edit_crew_map(s):
    return rep(
        s,
        'Designer spec (#2741): when FlowNode.tokens ({ input, output, cached, unit }) '
        'is present, show the compact token count in the node footer and full breakdown in '
        'the details pane; when absent, show muted "Tokens not reported" (never 0). '
        'Render subagent rows indented under the worker when FlowNode.subagents is non-empty; '
        'ACP and unreported engines keep "Subagents not reported". Pass 495 (#2741).',
        'Built &amp; tested (app #2962, merge d740f31eb, Closes #2741): FlowNode exposes '
        'cumulative worker tokens (FlowNodeTokens), subagent rows (FlowSubagentRow), and '
        'ResultUsage aggregation while keeping lead tokens null and respecting reporting '
        'boundaries for unreported/ACP engines (verified in '
        'crates/orbyn-core/src/crew/tests/flow_map.rs, '
        'crates/orbynd/src/routes/crew_map_tests.rs, and '
        f'web/src/features/crew/map/model.test.ts). {PIN_2962}.',
    )


def edit_lanes_main(s):
    return rep(
        s,
        'Designer spec (#2741): display optional FlowLane.level ("lead" | "worker" | "reviewer") '
        'as a muted pill beside the engine and model in the lane header; omit when absent '
        '(never invent a level). Pass 495 (#2741).',
        'Built &amp; tested (app #2962, merge d740f31eb, Closes #2741): FlowLane exposes '
        'optional level ("lead" | "worker" | "reviewer") from the service contract '
        '(crates/orbyn-contracts/src/crew/flow.rs, web/src/generated/FlowLane.ts), '
        f'omitted when absent rather than invented. {PIN_2962}.',
    )


def edit_lane_anatomy(s):
    return rep(
        s,
        'Designer spec (#798): per-lane read GET /api/crew/flow/tasks/{id}/lanes/{lane_id} '
        'supplies what the reviewer lane received (base-to-head diff summary, check outcomes, '
        'read-only checkout badge, and an explicit "Author transcript not shared" line) above '
        'its findings list. Pass 500 (#798).',
        'Built &amp; tested (app #2963, merge 383ef5892, #798): GET '
        '/api/crew/flow/tasks/{id}/lanes/{lane_id} and read-only LaneDetail render what the '
        'reviewer lane received (base-to-head diff summary or diff_absent reason, check '
        'outcomes, read-only checkout badge, and explicit "Author transcript not shared" line) '
        'above findings, with 404 non-alert handling and hostile-text escaping (verified in '
        'web/src/features/crew/flow/live/LaneDetail.test.tsx, '
        'crates/orbynd/src/routes/crew_tasks_tests.rs, and '
        f'crates/orbyn-core/src/crew/tests/flow.rs). {PIN_2963}.',
    )


def edit_lane_rules(s):
    return rep(
        s,
        'Designer spec (#798): render the active review rubric rules applied to the lane as a '
        'read-only list of rule titles and source paths from the per-lane read (no inline rule '
        'editing). Pass 500 (#798).',
        'Built &amp; tested (app #2963, merge 383ef5892, #798): LaneDetail renders the active '
        'review rubric rules as a read-only list of rule titles and source paths (or '
        'rule_absent reason) from GET /api/crew/flow/tasks/{id}/lanes/{lane_id} with no '
        'inline write controls (verified in '
        f'web/src/features/crew/flow/live/LaneDetail.test.tsx and LaneRule.test.tsx). {PIN_2963}.',
    )


def edit_lane_finding_states(s):
    return rep(
        s,
        "Designer spec (#798): display each finding's lifecycle state from the per-lane read "
        "— Unconfirmed (muted pill, does not block), Confirmed (red pill, loops back to Build "
        "naming its repro check), and Dismissed (muted pill, resolved via #2893). "
        "Pass 500 (#798).",
        'Built &amp; tested (app #2963, merge 383ef5892, #798): LaneDetail renders finding '
        'lifecycle pills (Unconfirmed, Confirmed, Dismissed) from the per-lane read without '
        'write controls (verified in web/src/features/crew/flow/live/LaneDetail.test.tsx; '
        f'dismiss write flow remains #2893). {PIN_2963}.',
    )


EDITS = [
    ("crew-map", edit_crew_map),
    ("lanes-main", edit_lanes_main),
    ("lane-anatomy", edit_lane_anatomy),
    ("lane-rules", edit_lane_rules),
    ("lane-finding-states", edit_lane_finding_states),
]


def main():
    t = open(CD, encoding="utf-8", newline="").read()

    if t.count(PIN_2962) == 2 and t.count(PIN_2963) == 3:
        print("Pass 525: already applied (0 changes)")
        sys.exit(0)

    for fid, fn in EDITS:
        t = edit_doc(t, fid, fn)

    assert t.count(PIN_2962) == 2, t.count(PIN_2962)
    assert t.count(PIN_2963) == 3, t.count(PIN_2963)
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
    print(f"Pass 525 applied: {size_bytes} bytes, {len(ids)} sections")


if __name__ == "__main__":
    main()
