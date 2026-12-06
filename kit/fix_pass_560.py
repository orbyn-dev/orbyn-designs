#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 560: reconcile lane-anatomy, lane-security, lane-finding, and flow-gates
in artifacts/crew-designs.html with shipped orbyn-engineering#2998 (e34d221c1,
Pass 541 Crew lane anatomy, security split, route rejections, and finding dismissal
Web UI). Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CD = os.path.join(ROOT, "artifacts", "crew-designs.html")
DRY = "--dry-run" in sys.argv

PIN_SHA = "e34d221c1"
PIN = f"Pass 560 (app #2998, merge {PIN_SHA})."

TARGET_IDS = [
    "lane-anatomy",
    "lane-security",
    "lane-finding",
    "flow-gates",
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


def edit_doc(t, i, fn, expected_h2):
    o = sec(t, i)
    h2_before = re.search(r"<h2>.*?</h2>", o, re.DOTALL).group(0)
    assert h2_before == expected_h2, (i, "unexpected h2_before", h2_before)
    tags_expected = tag_seq(o)

    s = fn(o)

    h2_after = re.search(r"<h2>.*?</h2>", s, re.DOTALL).group(0)
    assert h2_after == expected_h2, (i, "unexpected h2_after", h2_after)
    assert tag_seq(s) == tags_expected, (i, "HTML tags changed unexpectedly")
    assert bal(s) == 0, (i, "unbalanced HTML", bal(s))
    assert PIN in s and PIN_SHA in s and "#2998" in s, (i, "missing PIN")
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


def edit_lane_anatomy(s):
    old_tail = (
        "verified in crates/orbyn-core/src/crew/tests/flow.rs "
        "flow_task_and_lane_expose_route_rejections_titles_branch_and_dismissed_findings; "
        "web UI rendering of branch/thread links and the rejected-engine list remains Planned "
        "until web wiring lands. Pass 541 (app #2965, merge f474d8069, Closes #2893).</p>"
    )
    new_tail = (
        "verified in crates/orbyn-core/src/crew/tests/flow.rs "
        "flow_task_and_lane_expose_route_rejections_titles_branch_and_dismissed_findings. "
        "Pass 541 (app #2965, merge f474d8069, Closes #2893). "
        f"Built &amp; tested web UI (app #2998, merge {PIN_SHA}): "
        "web/src/features/crew/flow/live/{LaneDetail,LaneFindingRow,FindingExtras,FlowZoom}.tsx "
        "render worker_branch, worker_thread_id/worker_thread_title, "
        "lane_thread_id/lane_thread_title, RouteRejected for route.rejected, "
        '"Author transcript not shared", and finding lifecycle pills with zero mutation before '
        "confirmation (verified in web/src/features/crew/flow/live/LaneDetail.test.tsx: "
        "'renders lane-anatomy, lane-rules, Author transcript not shared, and finding lifecycle "
        "pills with zero mutation before confirmation' and "
        "'falls back to Open worker’s thread and Open lane’s thread labels when thread titles are "
        "absent'). Pause crew, Stop crew, Add reviewer, the usage line, and PR card/lanes "
        f"remain Planned. {PIN}</p>"
    )
    return rep(s, old_tail, new_tail)


def edit_lane_security(s):
    old_tail = (
        "verified in crates/orbyn-core/src/crew/tests/flow.rs "
        "flow_task_and_lane_expose_route_rejections_titles_branch_and_dismissed_findings; "
        "the web Security lane header metadata UI row (branch and linked thread title) remains "
        "Planned until web wiring lands. Pass 541 (app #2965, merge f474d8069, Closes #2893).</p>"
    )
    new_tail = (
        "verified in crates/orbyn-core/src/crew/tests/flow.rs "
        "flow_task_and_lane_expose_route_rejections_titles_branch_and_dismissed_findings. "
        "Pass 541 (app #2965, merge f474d8069, Closes #2893). "
        f"Built &amp; tested web UI (app #2998, merge {PIN_SHA}): "
        "LaneDetail.tsx renders the fv-sec-split Author’s run vs Security review run split with "
        "#/threads/{id} thread links, truncated worker_branch with tooltip, and RouteRejected for "
        "route.rejected (verified in web/src/features/crew/flow/live/LaneDetail.test.tsx: "
        "'renders security Author’s run vs Security review run split, branch truncation, thread "
        f"navigation, and route rejections'). {PIN}</p>"
    )
    return rep(s, old_tail, new_tail)


def edit_lane_finding(s):
    old_tail = (
        "flow_task_and_lane_expose_route_rejections_titles_branch_and_dismissed_findings); "
        "the web UI commit short SHA header and “Mark as not a problem” dismiss button/dialog "
        "remain Planned until web wiring lands. Pass 541 (app #2965, merge f474d8069, Closes #2893).</p>"
    )
    new_tail = (
        "flow_task_and_lane_expose_route_rejections_titles_branch_and_dismissed_findings). "
        "Pass 541 (app #2965, merge f474d8069, Closes #2893). "
        f"Built &amp; tested web UI (app #2998, merge {PIN_SHA}): "
        "LaneFindingRow.tsx, FindingExtras.tsx, and FlowZoom.tsx render the finding.commit short "
        'SHA with full-SHA clipboard Copy button, the "Mark as not a problem" single-confirm '
        "dialog with optional single-line 200-codepoint reason validation and double-submit guard "
        "(disabled for remote viewers, browser tabs without desktop shell, and finding_check "
        "findings), and dismissal badge, reason, and timestamp on already-dismissed findings "
        "(verified in web/src/features/crew/flow/live/LaneDetail.test.tsx: "
        "'copies full finding.commit SHA via clipboard and reports clipboard unavailability cleanly', "
        "'displays dismissal badge, reason, and formatted timestamp on already-dismissed findings', "
        "'disables Mark as not a problem for remote viewers, browser tabs without desktop shell, "
        "and finding_check findings', "
        "'confirms finding dismissal with optional single-line reason, guards double-submit, "
        "preserves reason on error, and reloads on success', "
        "'validates dismiss reason single-line and 200-codepoint rules', and "
        f"'validates findingId before sending dismissFinding requests'). {PIN}</p>"
    )
    return rep(s, old_tail, new_tail)


def edit_flow_gates(s):
    old_tail = "Pass 541 (app #2965, merge f474d8069, Closes #2893).</p>"
    new_tail = (
        "Pass 541 (app #2965, merge f474d8069, Closes #2893). "
        f"Built &amp; tested web UI (app #2998, merge {PIN_SHA}): "
        "FlowZoom.tsx renders RouteRejected and finding.commit on the task zoom and propagates "
        "LaneDetail finding dismissal back to FlowZoom (verified in "
        "web/src/features/crew/flow/live/flow.test.tsx: 'shows route.rejected and finding.commit "
        f"on the task zoom, and propagates LaneDetail finding dismissal back to FlowZoom'). {PIN}</p>"
    )
    return rep(s, old_tail, new_tail)


EDITS = [
    ("lane-anatomy", edit_lane_anatomy, "<h2>A reviewer lane</h2>"),
    (
        "lane-security",
        edit_lane_security,
        "<h2>The Security lane: its own run, outside the author’s engine</h2>",
    ),
    ("lane-finding", edit_lane_finding, "<h2>One finding, in full</h2>"),
    ("flow-gates", edit_flow_gates, "<h2>Flow: who decided each gate</h2>"),
]


def main():
    t = open(CD, encoding="utf-8", newline="").read()

    if t.count(PIN) == len(TARGET_IDS):
        print("Pass 560: already applied (0 changes)")
        sys.exit(0)

    base_bal = bal(t)
    assert base_bal == 34, ("unexpected base_bal", base_bal)

    for sid, fn, expected_h2 in EDITS:
        t = edit_doc(t, sid, fn, expected_h2)

    assert t.count(PIN) == len(TARGET_IDS), (PIN, t.count(PIN))
    assert t.count(PIN_SHA) == len(TARGET_IDS) * 2, (PIN_SHA, t.count(PIN_SHA))
    assert (
        "web UI rendering of branch/thread links and the rejected-engine list remains Planned until web wiring lands."
        not in sec(t, "lane-anatomy")
    )
    assert (
        "the web Security lane header metadata UI row (branch and linked thread title) remains Planned until web wiring lands."
        not in sec(t, "lane-security")
    )
    assert (
        "the web UI commit short SHA header and “Mark as not a problem” dismiss button/dialog remain Planned until web wiring lands."
        not in sec(t, "lane-finding")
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
        f"Pass 560 applied: {size_bytes} bytes, unique_ids={len(ids)}, base_bal={base_bal}, head_bal={head_bal}, bad_bal={bad_bal}, double_esc={double_esc}"
    )


if __name__ == "__main__":
    main()
