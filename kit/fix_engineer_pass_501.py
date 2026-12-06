#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 501: update artifacts/engineer-designs.html for PR #2943 (ae2173163),
PR #2944 (6efd25ccc), and Planned Designer specs for summary-crew-collapsed
and engine-new-list.
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P1 = os.path.join(ROOT, "artifacts", "engineer-designs.html")
DRY = "--dry-run" in sys.argv

PIN_2943 = "Pass 501 (app #2943, merge ae2173163)."
PIN_2944 = "Pass 501 (app #2944, merge 6efd25ccc)."
PIN_SPEC = "Pass 501."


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
    s = fn(o)
    h2_after = re.search(r"<h2>.*?</h2>", s, re.S).group(0)
    assert h2_before == h2_after, (i, "h2 changed")
    assert bal(s) == 0, i
    return rep(t, o, s)


def append_tail(s, tail):
    return rep(s, '</p><div class="stage">', f"{tail}</p><div class=\"stage\">")


def edit_runpage_publish_menu(s):
    s = rep(
        s,
        "The diff is drawn as a Planned row that cannot be turned on.",
        "When the run has a diff, Diff starts on and toggles inclusion in Save as file and Copy PR comment; "
        "when absent or empty, Diff says why and cannot be turned on (the earlier stage snapshot still shows the Planned Diff row).",
    )
    s = rep(
        s,
        "Caveats: The app does not draw the Diff section (it appears only as a Planned row that cannot be turned on), and it has no per-task route table.",
        "Caveats: The app has no per-task route table. Diff export is built and tested "
        "(app #2943, merge ae2173163, web/src/features/crew/runpage/RunPage.publish.test.tsx and "
        "web/e2e/real/run-page.spec.ts, ‘the Run page reads real plan steps and diff and toggles Plan and Diff in the save-or-copy chooser and preview’); "
        "the earlier stage snapshot still shows the Planned Diff row.",
    )
    s = rep(
        s,
        '(off by default to keep exports compact; includes unified diff summary when enabled). Keep Share a link disabled with tooltip "Requires a hosted share link" whenever no hosted share URL is configured, never a dead click. Pass 494 (#2879).',
        "(built in app #2943, merge ae2173163: when the run has a diff, Diff starts on and toggles inclusion in Save as file and Copy PR comment; "
        "when absent or empty, Diff says why and cannot be turned on; includes unified diff summary when enabled). "
        'Keep Share a link Planned and disabled with tooltip "Requires a hosted share link" whenever no hosted share URL is configured, never a dead click. '
        f"Pass 494 (#2879). {PIN_2943}",
    )
    return s


def edit_runpage_publish_preview(s):
    s = rep(
        s,
        "and the Diff section has no data, while Plan is listed with its step count when reported and moves to Not included when turned off "
        "(app #2878, 2731070d6, web/e2e/real/run-page.spec.ts, ‘the Run page reads real plan steps and toggles Plan in the save-or-copy chooser and preview’; "
        "RunPage.publish.test.tsx, ‘runpage-publish-preview: when the run has a plan, Preview lists Plan with its step count and moves it to Not included when turned off’).",
        "while Plan is listed with its step count when reported and moves to Not included when turned off "
        "(app #2878, 2731070d6, web/e2e/real/run-page.spec.ts, ‘the Run page reads real plan steps and toggles Plan in the save-or-copy chooser and preview’; "
        "RunPage.publish.test.tsx, ‘runpage-publish-preview: when the run has a plan, Preview lists Plan with its step count and moves it to Not included when turned off’), "
        "and Diff is listed with its file count, moves to Not included when turned off, and omits Not included when every chooser section is available and checked "
        "(app #2943, merge ae2173163, RunPage.publish.test.tsx and web/e2e/real/run-page.spec.ts, "
        "‘the Run page reads real plan steps and diff and toggles Plan and Diff in the save-or-copy chooser and preview’).",
    )
    return append_tail(s, f" {PIN_2943}")


def edit_runpage_static(s):
    return append_tail(
        s,
        " Diff summary export is built and tested (app #2943, merge ae2173163, "
        "web/src/features/crew/runpage/runExport.test.ts): sanitized diff summary, base commit, "
        "files and counts in saved HTML, and escaped diff lines in PR comment honoring "
        f"include.diff and RUN_COMMENT_CAP. {PIN_2943}",
    )


def edit_t3gap_repos_new_thread(s):
    return append_tail(
        s,
        " Built and tested (app #2944, merge 6efd25ccc, web/src/features/repos/NewThreadDialog.test.tsx): "
        'Select all and Select none type="button" in Repositories header when more than one repo is listed; '
        "Select none clears all including primary, disables submit and hides Branch name; "
        "Select all restores joinable repos up to maxPerThread while keeping chosen base branches. "
        f"{PIN_2944}",
    )


SPEC_SUMMARY_CREW_COLLAPSED = (
    " Designer spec: render a compact collapsed Crew summary card at the top of a crew-run thread "
    "showing task title, status pill, elapsed time, and an Expand toggle; expanding "
    "(summary-crew-expanded) reveals stage progress, active reviewer lanes, and Open in Crew, "
    "with running, failed, stale, empty, and narrow variants reusing the same card tokens. "
    f"{PIN_SPEC}"
)

SPEC_ENGINE_NEW_LIST = (
    " Designer spec: Settings \u203a Providers \u203a Add engine lists detected and registry engines "
    "with install/sign-in status pills (found, needs sign-in, not found, error rendered inline "
    "without modals) and marks unbuilt engines Planned with no active install button. "
    f"{PIN_SPEC}"
)


def main():
    t1 = open(P1, encoding="utf-8", newline="").read()

    if (
        t1.count(PIN_2943) == 3
        and t1.count(PIN_2944) == 1
        and t1.count(PIN_SPEC) == 2
    ):
        print("Pass 501: already applied (0 changes)")
        sys.exit(0)

    t1 = edit_doc(t1, "runpage-publish-menu", edit_runpage_publish_menu)
    t1 = edit_doc(t1, "runpage-publish-preview", edit_runpage_publish_preview)
    t1 = edit_doc(t1, "runpage-static", edit_runpage_static)
    t1 = edit_doc(t1, "t3gap-repos-new-thread", edit_t3gap_repos_new_thread)
    t1 = edit_doc(
        t1,
        "summary-crew-collapsed",
        lambda s: append_tail(s, SPEC_SUMMARY_CREW_COLLAPSED),
    )
    t1 = edit_doc(
        t1,
        "engine-new-list",
        lambda s: append_tail(s, SPEC_ENGINE_NEW_LIST),
    )

    assert t1.count(PIN_2943) == 3, (PIN_2943, t1.count(PIN_2943))
    assert t1.count(PIN_2944) == 1, (PIN_2944, t1.count(PIN_2944))
    assert t1.count(PIN_SPEC) == 2, (PIN_SPEC, t1.count(PIN_SPEC))

    ids = re.findall(r'<section id="([^"]+)"', t1)
    assert len(ids) == len(set(ids)), "duplicate ids"
    assert bal(t1) == 0, ("document tag imbalance", bal(t1))

    size_bytes = len(t1.encode("utf-8"))
    assert size_bytes < 16_600_000, ("size guard", size_bytes)

    if DRY:
        print(f"dry run ok: {size_bytes} bytes, {len(ids)} sections")
        sys.exit(0)

    open(P1, "w", encoding="utf-8", newline="").write(t1)
    print(f"Pass 501 applied: {size_bytes} bytes, {len(ids)} sections")


if __name__ == "__main__":
    main()
