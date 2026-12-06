#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 552: reconcile flow-artifact-pruned and 6 sibling Flow sections in
artifacts/crew-designs.html with shipped orbyn-engineering#2988 (bbc838fd7,
Closes #2742: closed-task 30-day artifact retention, manual /artifacts/prune
endpoint, Migration 112, and TaskArtifacts.tsx pruned metadata).
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CD = os.path.join(ROOT, "artifacts", "crew-designs.html")
DRY = "--dry-run" in sys.argv

PIN = "Pass 552 (app pull request #2988, merge bbc838fd7, Closes #2742)."

EXPECTED_BAD_BAL = [
    "needsyou-could-not-start",
    "needsyou-could-not-start-narrow",
    "autonomy-override-warning",
    "autonomy-override-off-warning",
]

OLD_PASS_198_STILL_PLANNED = (
    "Still Planned there (the view says so itself): the brief, the findings, "
    "the pull request, the author, branch and lease, and a pruned mark."
)
NEW_PASS_198_STILL_PLANNED = (
    "Still Planned there (the view says so itself): the brief, the findings, "
    "the pull request, and the author, branch and lease (pruned artifact "
    "metadata shipped in #2988 / bbc838fd7)."
)

SIBLING_IDS = [
    "flow-check-failed",
    "flow-artifacts",
    "flow-gates",
    "lane-anatomy",
    "lane-security",
    "lane-finding",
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


def edit_doc(t, i, fn, expected_tag_reps=()):
    o = sec(t, i)
    h2_before = re.search(r"<h2>.*?</h2>", o, re.S).group(0)
    expected_base = o
    for old_tag, new_tag in expected_tag_reps:
        assert expected_base.count(old_tag) == 1, (i, "missing tag_rep", old_tag[:90])
        expected_base = expected_base.replace(old_tag, new_tag, 1)
    tags_expected = tag_seq(expected_base)
    s = fn(o)
    h2_after = re.search(r"<h2>.*?</h2>", s, re.S).group(0)
    assert h2_after == h2_before, (i, "heading changed", h2_after)
    assert tag_seq(s) == tags_expected, (i, "HTML tags changed unexpectedly")
    assert bal(s) == 0, (i, "unbalanced HTML", bal(s))
    for p_match in re.finditer(r"<p\b[^>]*>(.*?)</p>", s, re.S):
        inner = p_match.group(1)
        text_only = re.sub(r"<[^>]+>", "", inner)
        assert "<" not in text_only and ">" not in text_only, (
            i,
            "unescaped angle bracket in prose",
            text_only,
        )
        assert not re.search(r"&(?!(?:lt|gt|amp|quot|apos|#\d+|#x[0-9a-fA-F]+);)", inner), (
            i,
            "bare ampersand in <p>",
            inner,
        )
    return rep(t, o, s)


FPOP_TITLE_OLD = (
    '<span class="cwpv" style="height:16px;margin-left:6px;vertical-align:middle" '
    'title="Planned: the artifacts route is not built, so a check’s name and result are a preview">'
    "Planned</span>"
)
FPOP_TITLE_NEW = (
    '<span class="cwpv" style="height:16px;margin-left:6px;vertical-align:middle" '
    'title="Planned: the zoomed Flow graph popover is target design; the live Artifacts view reads GET /api/crew/flow/tasks/{id}/artifacts">'
    "Planned</span>"
)
FPOP_STATUS_OLD = (
    '<span>Status</span><b>Artifact pruned · hash kept'
    '<span class="cwpv">Preview only: no retention window yet</span></b>'
)
FPOP_STATUS_NEW = "<span>Status</span><b>Artifact pruned · hash kept</b>"


def edit_flow_artifact_pruned(s):
    old_p = (
        "<p>Replay is meant to keep the full event log for every task (the app has no replay yet); "
        "a hash-chained ledger is Planned. Large artifacts such as logs and screenshots can be "
        "pruned once a retention window exists (v1 has none yet: the 30 days here is an example), "
        "and the artifact says “Artifact pruned · hash kept”, with its result still recorded and a "
        "way to verify a copy you still have. Preview only: no retention window yet. The pull "
        "request parts (the PR card, the PR lanes, CI on the PR and Open the PR) are Planned: The "
        "Flow zoom draws none of them (no PR card, PR lanes or CI on the PR: git grep finds none "
        "under web/src/features/crew/flow/live). The link from a pull request to the task that "
        "made it does exist since the Run page: a pull request page draws a Run tab from GET "
        "/api/crew/flow/run-link (crates/orbyn-core/src/crew/flow/run_page.rs crew_run_link; "
        "crates/orbyn-core/src/crew/tests/run_link.rs), and the Run page carries the pull "
        "request’s number, branch and commit (web/src/features/pulls/detail/PullDetail.tsx; "
        "PullDetail.test.tsx “the Run tab”), so “no link in v1” no longer holds; that tab is the "
        "Run page, not the PR parts drawn here. Add reviewer, which adds a reviewer lane, is "
        "Planned. Re-run the check is Planned here: the app’s Artifacts view (TaskArtifacts.tsx) "
        "is read only and has no re-run. The beta’s re-run is Re-run checks on a task (the Board "
        "card’s menu and the Flow zoom; it asks you to confirm first): it re-runs the answer key’s "
        "checks through the Crew verifier, not the repo’s own checks "
        "(crates/orbyn-core/src/crew/rerun.rs). The wide graph is Planned: in the app the zoom of "
        "a task is the stage list at every width (flow-narrow-window). Pause crew and Stop crew "
        "are marked Planned: no Flow route pauses or stops a crew, and a task has its own Cancel, "
        "which is built and asks you to confirm first. The usage line is Planned: no Flow route "
        "reports it. A check’s name and result: the artifacts route is built "
        "(GET /api/crew/flow/tasks/{id}/artifacts, crates/orbynd/src/routes/crew_tasks.rs; "
        "crew_tasks_tests.rs the_artifacts_read_answers_one_task_and_keeps_the_key_out) and the "
        "web’s Artifacts view reads it, naming each check by its kind and id while open "
        "(withholding command and proves text until the task closes, when scrubbed and capped "
        "command and proves text appear; excluding lead repro checks), with its outcome "
        "(web/src/features/crew/flow/live/TaskArtifacts.tsx, opened from the task zoom; "
        "TaskArtifacts.test.tsx “draws the checks, the artifacts they named and the diff pinned to "
        "the commit the task started from”), so a check’s name and result are built, and the graph "
        "and popovers drawn here are still the design’s; the finding’s fixed label, severity and "
        "status are served, and a confirmed finding means the check fails. Pass 198 note. The "
        "sentence “the artifacts route is not built” is corrected: the route is built and the "
        "web’s Artifacts view reads it (see the sentence above). Still Planned there (the view "
        "says so itself): the brief, the findings, the pull request, the author, branch and lease, "
        "and a pruned mark. The Gates view (TaskGates.tsx; TaskGates.test.tsx) is built the same "
        "way. The Artifacts view exists, so “no artifact view” is corrected to “read only”. The "
        "sentence “Crew has no link to a pull request in v1” is corrected too: a pull request page "
        "now draws a Run tab from the run link. The PR card, the PR lanes and CI on the PR stay "
        "Planned. Pass 217 note. The Crew tab strip draws Review between Inbox and Flow, as the "
        "app does since #1930 (web/src/product/state/route.ts CREW_TABS; the tab order is asserted "
        "by web/src/features/crew/autopilot/approvals/pages.test.tsx “Crew Preview off” and "
        "web/src/features/crew/needsyou/inbox.test.tsx “the Inbox tab of the Crew page”). Re-read "
        "at origin/main c19f895d9 (git show only, the app checkout never moved; tests read, not "
        "run). Pass 475 (app #2892 / #2740, merge a278e18b1): TaskArtifacts.tsx now gates scrubbed "
        "check command (label) and proves text behind read.finished, hiding them while open and "
        "showing them once closed (jsdom-tested: web/src/features/crew/flow/live/TaskArtifacts.test.tsx "
        "“hides check text while open and displays scrubbed command and proves once closed, "
        "escaping hostile text”; Rust unit tests in crates/orbyn-core/src/crew/tests/flow_artifacts.rs; "
        "open-task failed-check text and check output stay withheld). Designer spec (#2742): "
        "default 30-day retention for captured check artifacts on closed tasks only (never prune "
        "artifacts of open/active tasks). To distinguish pruned from never-written, keep the "
        "artifact descriptor row with pruned_at (ISO-8601) and pruned_reason (\"retention\" | "
        "\"manual\") while deleting only the underlying blob bytes; UI renders neutral muted "
        "\"Pruned after 30 days (not stored on this device)\" when pruned_at is set, versus "
        "\"No artifact captured\" when no descriptor exists. Pass 493 (#2742).</p>"
    )
    new_p = (
        "<p>Beta (jsdom-tested + real Playwright E2E; app pull request #2988, merge bbc838fd7, "
        "Closes #2742): the closed-task 30-day artifact retention window "
        "(DEFAULT_ARTIFACT_RETENTION_DAYS = 30, hourly cleanup_checks sweep, "
        "crates/orbyn-core/src/crew/artifact_retention.rs, Migration 112 crew_artifact_prunes in "
        "crates/orbyn-core/src/store/crew_artifact_prunes.{sql,rs}), Person-class manual prune "
        "endpoint (POST /api/crew/flow/tasks/{id}/artifacts/prune, "
        "crates/orbynd/src/routes/crew_tasks.rs), and live "
        "web/src/features/crew/flow/live/TaskArtifacts.tsx rendering are built. TaskArtifacts.tsx "
        "reads FlowArtifact.pruned_at and pruned_reason (\"retention\" | \"manual\"), renders "
        "neutral muted \"Pruned after 30 days (not stored on this device)\" with a timestamp and "
        "reason tooltip, shows \"No artifact captured\" when no artifact is named, and renders "
        "\"An artifact keeps its hash only; its bytes are not served.\" without a &lt;Planned&gt; "
        "chip. Verified in web/src/features/crew/flow/live/TaskArtifacts.test.tsx (\"renders "
        "neutral muted retention metadata for pruned artifacts (retention and manual), shows 'No "
        "artifact captured' when none named, and escapes hostile values\"), "
        "web/e2e/real/crew-artifact-pruned.spec.ts, "
        "crates/orbyn-core/src/crew/tests/artifact_retention.rs "
        "(closed_tasks_respect_30_day_retention_window_and_preserve_immutable_evidence, "
        "open_live_task_is_refused_by_manual_and_auto_prune, "
        "manual_prune_is_idempotent_handles_linked_fixes_and_distinguishes_no_artifacts, "
        "prune_refuses_symlinks_without_touching_targets), and "
        "crates/orbynd/src/routes/crew_tasks_tests.rs "
        "(manual_artifact_prune_enforces_person_key_closed_state_and_updates_artifacts_view). "
        "Still Planned: Replay is meant to keep the full event log for every task (the app has no "
        "replay yet) and a hash-chained ledger is Planned; verifying a copy you still have "
        "(Verify a copy…) remains Planned; Re-run the check in Artifacts is Planned (the app’s "
        "TaskArtifacts.tsx is read only and has no re-run; the beta’s re-run is Re-run checks on a "
        "task in the Board card’s menu and the Flow zoom, which asks you to confirm first and "
        "re-runs the answer key’s checks through the Crew verifier, crates/orbyn-core/src/crew/rerun.rs); "
        "the wide Flow graph and .fpop popover remain Planned (in the app the zoom of a task is "
        "the stage list at every width, flow-narrow-window); the PR card, PR lanes, CI on the PR, "
        "and Open the PR are Planned (the Flow zoom draws none of them, though a pull request page "
        "draws a Run tab from GET /api/crew/flow/run-link, crates/orbyn-core/src/crew/flow/run_page.rs "
        "crew_run_link, web/src/features/pulls/detail/PullDetail.tsx); Add reviewer is Planned; "
        "Pause crew and Stop crew are marked Planned (no Flow route pauses or stops a crew, and a "
        "task has its own Cancel, which is built and asks you to confirm first); and the usage line "
        "is Planned (no Flow route reports it). A check’s name and result: the artifacts route is "
        "built (GET /api/crew/flow/tasks/{id}/artifacts, crates/orbynd/src/routes/crew_tasks.rs; "
        "crew_tasks_tests.rs the_artifacts_read_answers_one_task_and_keeps_the_key_out) and the "
        "web’s Artifacts view reads it, naming each check by its kind and id while open "
        "(withholding command and proves text until the task closes, when scrubbed and capped "
        "command and proves text appear; excluding lead repro checks), with its outcome "
        "(TaskArtifacts.tsx, opened from the task zoom; TaskArtifacts.test.tsx \"draws the checks, "
        "the artifacts they named and the diff pinned to the commit the task started from\"); the "
        "finding’s fixed label, severity and status are served, and a confirmed finding means the "
        "check fails. Pass 198 note. The sentence “the artifacts route is not built” is corrected: "
        "the route is built and the web’s Artifacts view reads it. "
        f"{NEW_PASS_198_STILL_PLANNED} The Gates view (TaskGates.tsx; TaskGates.test.tsx) is built "
        "the same way. The Artifacts view exists, so “no artifact view” is corrected to “read only”. "
        "The sentence “Crew has no link to a pull request in v1” is corrected too: a pull request "
        "page draws a Run tab from the run link while the PR card, PR lanes, and CI on the PR "
        "stay Planned. Pass 217 note. The Crew tab strip draws Review between Inbox and Flow, as "
        "the app does since #1930 (web/src/product/state/route.ts CREW_TABS; "
        "web/src/features/crew/autopilot/approvals/pages.test.tsx “Crew Preview off” and "
        "web/src/features/crew/needsyou/inbox.test.tsx “the Inbox tab of the Crew page”). "
        "Pass 475 (app #2892 / #2740, merge a278e18b1): TaskArtifacts.tsx gates scrubbed check "
        "command (label) and proves text behind read.finished, hiding them while open and showing "
        "them once closed (TaskArtifacts.test.tsx “hides check text while open and displays "
        "scrubbed command and proves once closed, escaping hostile text”; "
        "crates/orbyn-core/src/crew/tests/flow_artifacts.rs). Pass 493 (#2742) designer spec "
        f"shipped in {PIN}</p>"
    )
    s = rep(s, old_p, new_p)
    s = rep(s, FPOP_TITLE_OLD, FPOP_TITLE_NEW)
    s = rep(s, FPOP_STATUS_OLD, FPOP_STATUS_NEW)
    old_fpop_p = (
        '<p style="margin:0;color:var(--t3);font-size:11.5px">Large artifacts (logs, screenshots) '
        "can be pruned once a retention window exists; v1 has none yet. The hash is kept in the "
        "ledger, so the log can be checked if you still have a copy. Replay is meant to keep every "
        "event.</p>"
    )
    new_fpop_p = (
        '<p style="margin:0;color:var(--t3);font-size:11.5px">Large artifacts (logs, screenshots) '
        "are pruned after the 30-day closed-task retention window (#2988) or manually. The hash is "
        "kept in the ledger; verifying a copy you still have and replay remain Planned.</p>"
    )
    s = rep(s, old_fpop_p, new_fpop_p)
    return s


def edit_sibling_flow_section(s):
    return rep(s, OLD_PASS_198_STILL_PLANNED, NEW_PASS_198_STILL_PLANNED)


def main():
    t = open(CD, encoding="utf-8", newline="").read()

    if t.count(NEW_PASS_198_STILL_PLANNED) == 7 and t.count(PIN) == 1:
        print("Pass 552: already applied (0 changes)")
        sys.exit(0)

    t = edit_doc(
        t,
        "flow-artifact-pruned",
        edit_flow_artifact_pruned,
        expected_tag_reps=[
            (FPOP_TITLE_OLD, FPOP_TITLE_NEW),
            (FPOP_STATUS_OLD, FPOP_STATUS_NEW),
        ],
    )
    for fid in SIBLING_IDS:
        t = edit_doc(t, fid, edit_sibling_flow_section)

    assert t.count(PIN) == 1, t.count(PIN)
    assert t.count(NEW_PASS_198_STILL_PLANNED) == 7, t.count(NEW_PASS_198_STILL_PLANNED)
    assert "and a pruned mark" not in t, "stale pruned mark phrase still present"
    assert "Preview only: no retention window yet" not in t, "stale preview-only retention claim still present"
    assert "v1 has none yet: the 30 days here is an example" not in t, "stale v1 example claim still present"
    assert "&amp;lt;" not in t and "&amp;gt;" not in t and "&amp;amp;" not in t, "double-escaped entity"

    ids = re.findall(r'<section id="([^"]+)"', t)
    assert len(ids) == len(set(ids)) == 677, (len(ids), len(set(ids)))
    all_ids = re.findall(r'<section\b[^>]*\bid="([^"]+)"', t)
    assert len(all_ids) == len(set(all_ids)), "duplicate section ids"

    bad_bal = [i for i in ids if bal(sec(t, i)) != 0]
    assert bad_bal == EXPECTED_BAD_BAL, ("unexpected bad_bal", bad_bal)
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
        f"Pass 552 applied: {size_bytes} bytes, {len(ids)} sections, doc_bal={doc_bal}, bad_bal={bad_bal}"
    )


if __name__ == "__main__":
    main()
