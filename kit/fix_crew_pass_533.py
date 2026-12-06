#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 533: reconcile flow-artifact-diff and flow-gates in artifacts/crew-designs.html
with shipped app PR #2967 (merge 980850fa3, #797).
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CD = os.path.join(ROOT, "artifacts", "crew-designs.html")
DRY = "--dry-run" in sys.argv

PIN_2967 = "Pass 533 (app #2967, merge 980850fa3, #797)"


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
    stage_before = o.split('<div class="stage">', 1)[1]
    s = fn(o)
    h2_after = re.search(r"<h2>.*?</h2>", s, re.S).group(0)
    assert h2_after == h2_before, (i, "heading changed", h2_after)
    stage_after = s.split('<div class="stage">', 1)[1]
    assert stage_after == stage_before, (i, "stage changed")
    assert bal(s) == 0, i
    return rep(t, o, s)


def edit_flow_artifact_diff(s):
    return rep(
        s,
        "Designer spec (#797): read per-task unified diff pinned to the task's base commit "
        "via GET /api/crew/flow/tasks/{id}/artifacts/diff; show a muted stale banner whenever "
        "checkout HEAD has moved past checked_commit, and keep the diff read-only with a file "
        "link into Changes. Pass 500 (#797).",
        "Built &amp; tested (app #2967, merge 980850fa3, #797): "
        "GET /api/crew/flow/tasks/{id}/artifacts/diff and TaskArtifactDiff render the read-only "
        "unified diff pinned to base_commit with a muted stale banner when checkout HEAD moved "
        "past checked_commit (and absent-head note without false staleness), file links into "
        "Changes when a local thread exists (disabled with tooltip otherwise), 404/503 Retry, "
        "and hostile-XSS escaping (verified in "
        "web/src/features/crew/flow/live/TaskArtifactDiff.test.tsx, TaskArtifacts.test.tsx, "
        "crates/orbyn-core/src/crew/tests/flow_artifacts.rs, and "
        f"crates/orbynd/src/routes/crew_tasks_tests.rs). {PIN_2967}.",
    )


def edit_flow_gates(s):
    return rep(
        s,
        "Designer spec (#797): render read-only gate provenance from "
        "GET /api/crew/flow/tasks/{id}/gates showing rule name, decider "
        '("code", "finding", or "person"), commit short SHA (7-char monospace), and outcome. '
        "Pass 500 (#797).",
        "Built &amp; tested (app #2967, merge 980850fa3, #797): "
        "GET /api/crew/flow/tasks/{id}/gates and TaskGates render read-only gate provenance "
        'cards showing rule name, decider ("code", "finding", or "person"), 7-char monospace '
        "commit SHA, lane, reason, time, and outcome with open-gate refresh and hostile-text "
        "escaping (verified in web/src/features/crew/flow/live/TaskGates.test.tsx, "
        "crates/orbyn-core/src/crew/tests/flow.rs, and "
        f"crates/orbynd/src/routes/crew_tasks_tests.rs). {PIN_2967}.",
    )


EDITS = [
    ("flow-artifact-diff", edit_flow_artifact_diff),
    ("flow-gates", edit_flow_gates),
]


def main():
    t = open(CD, encoding="utf-8", newline="").read()

    if t.count(PIN_2967) == len(EDITS):
        print("Pass 533: already applied (0 changes)")
        sys.exit(0)

    for fid, fn in EDITS:
        t = edit_doc(t, fid, fn)

    assert t.count(PIN_2967) == len(EDITS), t.count(PIN_2967)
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
    print(f"Pass 533 applied: {size_bytes} bytes, {len(ids)} sections")


if __name__ == "__main__":
    main()
