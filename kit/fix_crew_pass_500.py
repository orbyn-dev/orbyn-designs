#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 500: record Designer specs for #797 (flow-artifact-diff, flow-gates),
#798 (lane-anatomy, lane-finding-states, lane-rules), and #975
(dash-area-history, dash-many-repos) in artifacts/crew-designs.html.
Idempotent; --dry-run."""
import html
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CD = os.path.join(ROOT, "artifacts", "crew-designs.html")
DRY = "--dry-run" in sys.argv

PIN_797 = "Pass 500 (#797)."
PIN_798 = "Pass 500 (#798)."
PIN_975 = "Pass 500 (#975)."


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


def append_pin(s, note):
    safe_note = html.escape(note, quote=False)
    return rep(s, '</p><div class="stage">', " " + safe_note + '</p><div class="stage">')


def edit_flow_artifact_diff(s):
    note = (
        "Designer spec (#797): read per-task unified diff pinned to the task's base commit via "
        "GET /api/crew/flow/tasks/{id}/artifacts/diff; show a muted stale banner whenever checkout "
        "HEAD has moved past checked_commit, and keep the diff read-only with a file link into "
        f"Changes. {PIN_797}"
    )
    return append_pin(s, note)


def edit_flow_gates(s):
    note = (
        "Designer spec (#797): render read-only gate provenance from "
        "GET /api/crew/flow/tasks/{id}/gates showing rule name, decider "
        '("code", "finding", or "person"), commit short SHA (7-char monospace), and outcome. '
        f"{PIN_797}"
    )
    return append_pin(s, note)


def edit_lane_anatomy(s):
    note = (
        "Designer spec (#798): per-lane read GET /api/crew/flow/tasks/{id}/lanes/{lane_id} "
        "supplies what the reviewer lane received (base-to-head diff summary, check outcomes, "
        'read-only checkout badge, and an explicit "Author transcript not shared" line) above its '
        f"findings list. {PIN_798}"
    )
    return append_pin(s, note)


def edit_lane_finding_states(s):
    note = (
        "Designer spec (#798): display each finding's lifecycle state from the per-lane read — "
        "Unconfirmed (muted pill, does not block), Confirmed (red pill, loops back to Build naming "
        f"its repro check), and Dismissed (muted pill, resolved via #2893). {PIN_798}"
    )
    return append_pin(s, note)


def edit_lane_rules(s):
    note = (
        "Designer spec (#798): render the active review rubric rules applied to the lane as a "
        "read-only list of rule titles and source paths from the per-lane read (no inline rule "
        f"editing). {PIN_798}"
    )
    return append_pin(s, note)


def edit_dash_area_history(s):
    note = (
        "Designer spec (#975): render each earned promotion (On to Full after 10 clean merges in "
        "30 days) and demotion (Full to On on escape or revert) as a chronological row showing date, "
        f"window sample, and plain-text reason. {PIN_975}"
    )
    return append_pin(s, note)


def edit_dash_many_repos(s):
    note = (
        "Designer spec (#975): All projects table aggregates per-repository autonomy, median cycle "
        'time, and revert rate (each with sample count; "too few for a rate" below 10), per-engine '
        "cost in each engine's native unit, and an Open link per row; persist selected period and "
        f"project in the URL and local storage. {PIN_975}"
    )
    return append_pin(s, note)


EDITS = [
    ("flow-artifact-diff", edit_flow_artifact_diff),
    ("flow-gates", edit_flow_gates),
    ("lane-anatomy", edit_lane_anatomy),
    ("lane-finding-states", edit_lane_finding_states),
    ("lane-rules", edit_lane_rules),
    ("dash-area-history", edit_dash_area_history),
    ("dash-many-repos", edit_dash_many_repos),
]


def main():
    t = open(CD, encoding="utf-8", newline="").read()

    if (
        t.count(PIN_797) == 2
        and t.count(PIN_798) == 3
        and t.count(PIN_975) == 2
    ):
        print("Pass 500: already applied (0 changes)")
        sys.exit(0)

    for fid, fn in EDITS:
        t = edit_doc(t, fid, fn)

    assert t.count(PIN_797) == 2, t.count(PIN_797)
    assert t.count(PIN_798) == 3, t.count(PIN_798)
    assert t.count(PIN_975) == 2, t.count(PIN_975)

    ids = re.findall(r'<section id="([^"]+)"', t)
    assert len(ids) == len(set(ids)), "duplicate ids"
    size_bytes = len(t.encode("utf-8"))
    assert size_bytes < 16_600_000, ("size guard", size_bytes)

    if DRY:
        print(f"dry run ok: {size_bytes} bytes, {len(ids)} sections")
        sys.exit(0)

    open(CD, "w", encoding="utf-8", newline="").write(t)
    print(f"Pass 500 applied: {size_bytes} bytes, {len(ids)} sections")


if __name__ == "__main__":
    main()
