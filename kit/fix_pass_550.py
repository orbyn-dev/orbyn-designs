#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 550: promote report-add-check and pagecheck-narrow-window to Beta and
reconcile crew-card-addcheck in artifacts/crew-designs.html with shipped
orbyn-engineering#2985 (6f148a0a4) and orbyn-engineering#2987 (5ba6793b8).
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CD = os.path.join(ROOT, "artifacts", "crew-designs.html")
DRY = "--dry-run" in sys.argv

PIN_2985 = "Pass 550 (app #2985, merge 6f148a0a4)"
PIN_2987 = "Pass 550 (app #2987, merge 5ba6793b8)"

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


def edit_doc(t, i, fn, promote_h2=False, drop_stage_pill=None):
    o = sec(t, i)
    h2_before = re.search(r"<h2>.*?</h2>", o, re.S).group(0)
    expected_base = o.replace(drop_stage_pill[0], drop_stage_pill[1], 1) if drop_stage_pill else o
    tags_expected = tag_seq(expected_base)
    s = fn(o)
    h2_after = re.search(r"<h2>.*?</h2>", s, re.S).group(0)
    if promote_h2:
        assert " (Planned)</h2>" in h2_before, (i, "missing (Planned)", h2_before)
        assert h2_after == h2_before.replace(" (Planned)</h2>", "</h2>"), (i, h2_after)
    else:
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


def edit_report_add_check(s):
    s = rep(
        s,
        "<h2>Add a check, any kind, any time (Planned)</h2>",
        "<h2>Add a check, any kind, any time</h2>",
    )
    old_p = (
        "<p>Checks come in any number and kind: a command, test, lint or typecheck, a file-scope "
        "or diff-size rule, a schema, an HTTP probe, a preview check (a page loads with no "
        "console errors, with a screenshot), a screenshot only (no compare), a visual compare "
        "against a design frame, an accessibility audit, a performance budget (a timing under a "
        "threshold), a secret scan, a licence scan, the repo\u2019s own checks (from "
        ".orbyn/crew.json), your own manual check, or a custom script, which covers any other "
        "kind. The person or the lead can add one before or after a pass. Planned: proposing a "
        "check from the report is target design. Run all again (Re-run a check) is Planned on "
        "this page: the app has no Report page. The re-run the app has is Re-run checks on a "
        "task, in the Board card\u2019s menu and in the Flow zoom; it asks you to confirm first "
        "(web/src/features/crew/board/CardMenu.tsx, web/src/features/crew/flow/live/FlowZoom.tsx "
        "(the Cancel and Re-run checks buttons), web/src/features/crew/writes/TaskWrite.tsx; "
        "crates/orbyn-core/src/crew/rerun.rs). It re-runs the answer key\u2019s checks through "
        "the Crew verifier, not the repo\u2019s own checks. Pass 200 note. The line reference "
        "\u201cFlowZoom.tsx:57-90\u201d has drifted (the file changed), so it names the buttons "
        "instead. Re-run checks in the zoom still asks you to confirm first. Re-read at "
        "origin/main bb756aa89 (git show only; tests read, not run). Pass 217 note. The Crew "
        "tab strip draws Review between Inbox and Flow, as the app does since #1930 "
        "(web/src/product/state/route.ts CREW_TABS; the tab order is asserted by "
        "web/src/features/crew/autopilot/approvals/pages.test.tsx \u201cCrew Preview off\u201d "
        "and web/src/features/crew/needsyou/inbox.test.tsx \u201cthe Inbox tab of the Crew "
        "page\u201d). Re-read at origin/main c19f895d9 (git show only, the app checkout never "
        'moved; tests read, not run). Designer spec: Task report offers an "Add check" action '
        "that saves a new persistent check definition after a single confirmation dialog without "
        "re-running the closed task automatically. Pass 505.</p>"
    )
    new_p = (
        "<p>Beta (orbyn-engineering#2985, merge 6f148a0a4, Pass 505): closed task RunPage "
        "(web/src/features/crew/runpage/RunPage.tsx) offers Add check on finished live tasks "
        "(hidden on active tasks and saved-file snapshots, disabled with \u201cNot available "
        "from another computer\u201d on remote), opens the single-confirmation AddCheckDialog "
        "(web/src/features/crew/runpage/AddCheckDialog.tsx, 18 CheckKind values: command, test, "
        "lint, typecheck, custom_script, file_scope, diff_size, schema, http_probe, preview, "
        "screenshot_only, accessibility_audit, performance_budget, visual_compare, secret_scan, "
        "licence_scan, repo_required, manual) posting to POST /api/crew/tasks/{taskId}/checks "
        "(crates/orbyn-core/src/crew/task_checks.rs, "
        "crates/orbyn-core/src/store/crew_task_checks.rs; per-task cap 50; trust, preview, auth, "
        "person-key, secret, and command-screening gates), saves without re-running the closed "
        "task (\u201cCheck saved without re-running the task.\u201d toast), renders Added checks "
        "with \u201cSaved \u00b7 not run\u201d, and includes added_checks in export "
        "(web/src/features/crew/runpage/runExport.ts) only when finished. Verified in "
        "web/src/features/crew/runpage/RunPage.addCheck.test.tsx, "
        "web/src/features/crew/runpage/runExport.test.ts, "
        "crates/orbynd/src/routes/crew_add_check_tests.rs, and "
        "crates/orbyn-core/src/crew/tests/task_checks.rs. Context: standalone Run all again on a "
        "separate Report page remains Planned (the app\u2019s re-run is Re-run checks on a task, "
        "in the Board card\u2019s menu and in the Flow zoom; "
        "web/src/features/crew/board/CardMenu.tsx, web/src/features/crew/flow/live/FlowZoom.tsx, "
        "web/src/features/crew/writes/TaskWrite.tsx; crates/orbyn-core/src/crew/rerun.rs); "
        "proposing a check directly from a Board card remains Planned (crew-card-addcheck). "
        "Pass 217 note. The Crew tab strip draws Review between Inbox and Flow, as the app does "
        "since #1930 (web/src/product/state/route.ts CREW_TABS). "
        f"{PIN_2985}.</p>"
    )
    s = rep(s, old_p, new_p)
    s = rep(
        s,
        '<h4>Add a check<span class="cwpv">Planned</span></h4>',
        "<h4>Add a check</h4>",
    )
    s = rep(
        s,
        "<p>Checks run in the worker\u2019s worktree. The answer-key schema sets no maximum "
        "number of checks a task has, and a check is meant to be addable after the task passed. "
        "A claim with no check stays Unverified.</p>",
        "<p>Saves this persistent check definition without re-running the closed task. The "
        "answer-key schema sets no maximum number of checks a task has (service cap 50 saved "
        "checks per task), and a claim with no check stays Unverified.</p>",
    )
    s = rep(s, '<span class="btn">Add and run it</span>', '<span class="btn">Save check</span>')
    return s


def edit_pagecheck_narrow_window(s):
    s = rep(
        s,
        "<h2>Run page: page checks in a narrow window (640 px) (Planned)</h2>",
        "<h2>Run page: page checks in a narrow window (640 px)</h2>",
    )
    old_p = (
        "<p>Planned. The page checks of the four kinds on the Run page in a narrow window "
        "(640 px, the width of the runpage-narrow frame of the Engineer designs): one column, "
        "each Checks card full width, one state each (Preview skipped, Accessibility audit failed, "
        "Performance budget failed, Visual compare failed) and a Preview error. The rows and the "
        "lines under them are the built ones, as pagecheck-preview, pagecheck-a11y, "
        "pagecheck-performance and pagecheck-visual draw them (app pull request #2199, merge "
        "3dd2f4251; pageEvidence.test.ts and RunPage.test.tsx), so the old screenshot, address, "
        "Open image button and pictures are gone. The frame stays Planned because the 640 px "
        "layout is not confirmed: no web test mounts the Run page at a width, and runpage.css "
        "has one width rule, at 480 px (the page padding goes from 16 to 12 px and the Commit "
        "and pull request list becomes one column). At 640 px the Checks section is the same "
        "plain column as at any wider width, with long words wrapping (overflow-wrap: anywhere), "
        "so nothing in the code says what the pull request page around it (the header, the tab "
        "bar and the Open button) does at 640 px; that is what this frame draws. Where the page "
        "checks run: only through the desktop app\u2019s browser host, run by hand on macOS on a "
        "real WKWebView, built and not observed on Windows (docs/crew.md); elsewhere every page "
        "kind is skipped. Sample data: the page, the numbers and the times are examples. "
        "Pass 273 (app origin/main 3dd2f4251). Designer spec: below 640 px, stack Preview, "
        "Accessibility, Performance, and Visual check cards in one minmax(0, 1fr) column with "
        "any wide detail table scrolling horizontally inside its own card only. Pass 505.</p>"
    )
    new_p = (
        "<p>Beta (jsdom-tested; app pull request #2987, merge 5ba6793b8, Pass 505): "
        "web/src/features/crew/runpage/runpage.css adds @media (max-width: 639px) and "
        "@container (max-width: 639px) rules stacking .rp .rp-checks into one minmax(0, 1fr) "
        "column with min-width: 0, max-width: 100%, and overflow-wrap: anywhere on .rp-check / "
        ".rp-checks &gt; li, alongside overflow-x: auto containment on .rp-table-wrap, "
        ".rp-evidence, and direct detail tables (.rp-check &gt; table, .rp-evidence &gt; table) "
        "wired in web/src/features/crew/runpage/RunPage.tsx and "
        "web/src/features/crew/runpage/PublishDialog.tsx; web/src/features/pulls/pulls.css adds "
        "@media (max-width: 640px) wrapping .pull-page-tabs and constraining .pull-page-body. "
        "Verified in web/src/features/crew/runpage/RunPageFrames.test.tsx "
        "\u2018pagecheck-narrow-window: stacks Preview, Accessibility, Performance, and Visual "
        "check cards in one column below 640 px with contained tables and evidence\u2019 and "
        "web/src/features/crew/narrowPages.test.tsx \u2018declares the below-640 px minmax(0, 1fr) "
        "check card grid, min-width: 0, overflow-x: auto tables, and Run tab wrap in CSS\u2019. "
        "This frame draws the Checks and Not verified sections of one finished run page at 640 px "
        "(Preview skipped, Accessibility audit failed, Performance budget failed, Visual compare "
        "failed, and Preview error), matching pagecheck-preview, pagecheck-a11y, "
        "pagecheck-performance, and pagecheck-visual. Where the page checks run: only through the "
        "desktop app\u2019s browser host, observed by hand on macOS on a real WKWebView, built "
        "and not observed on Windows (docs/crew.md); elsewhere every page kind is skipped. "
        "Sample data: the page, the numbers, and the times are examples. Pass 273 (app "
        f"origin/main 3dd2f4251). {PIN_2987}.</p>"
    )
    return rep(s, old_p, new_p)


def edit_crew_card_addcheck(s):
    return rep(
        s,
        "Re-read at origin/main c19f895d9 (git show only, the app checkout never moved; tests read, not run).</p>",
        "Re-read at origin/main c19f895d9 (git show only, the app checkout never moved; tests read, not run). "
        f"{PIN_2985}: closed-task report Add check (report-add-check) is now Beta "
        "(POST /api/crew/tasks/{taskId}/checks, AddCheckDialog.tsx, RunPage.addCheck.test.tsx), "
        "while proposing a check from a Board card remains Planned.</p>",
    )


DIALOG_PILL = (
    '<h4>Add a check<span class="cwpv">Planned</span></h4>',
    "<h4>Add a check</h4>",
)

EDITS = [
    ("report-add-check", edit_report_add_check, True, DIALOG_PILL),
    ("pagecheck-narrow-window", edit_pagecheck_narrow_window, True, None),
    ("crew-card-addcheck", edit_crew_card_addcheck, False, None),
]


def main():
    t = open(CD, encoding="utf-8", newline="").read()

    if t.count(PIN_2985) == 2 and t.count(PIN_2987) == 1:
        print("Pass 550: already applied (0 changes)")
        sys.exit(0)

    for fid, fn, promote_h2, drop_pill in EDITS:
        t = edit_doc(t, fid, fn, promote_h2=promote_h2, drop_stage_pill=drop_pill)

    assert t.count(PIN_2985) == 2, t.count(PIN_2985)
    assert t.count(PIN_2987) == 1, t.count(PIN_2987)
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
    print(f"Pass 550 applied: {size_bytes} bytes, {len(ids)} sections, bad_bal={bad_bal}")


if __name__ == "__main__":
    main()
