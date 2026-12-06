#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 467 (app origin/main 2731070d6): update 12 Page 1 captions in artifacts/engineer-designs.html
for runpage plan export (app #2878), runpage-stale prove-head (app #2881, merge d836bdbc9),
and K15 theme element inspector (app #2880, merge 92adfeede).
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P1 = os.path.join(ROOT, "artifacts", "engineer-designs.html")
PIN = "Pass 467 (app origin/main 2731070d6; runpage plan export #2878, prove-head #2881, and K15 inspector #2880)."
DRY = "--dry-run" in sys.argv


class Bal(HTMLParser):
    V = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}

    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.st = []
        self.bad = 0

    def handle_starttag(self, tg, a):
        if tg not in self.V:
            self.st.append(tg)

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
    m = re.findall(r'<section id="%s">.*?</section>' % i, t, re.S)
    assert len(m) == 1, (i, len(m))
    return m[0]


def edit_doc(t, i, fn):
    o = sec(t, i)
    s = fn(o)
    assert bal(s) == 0, i
    return t.replace(o, s)


def append_tail(s, tail):
    return rep(s, '</p><div class="stage">', " " + tail + '</p><div class="stage">')


t1 = open(P1, encoding="utf-8", newline="").read()

if PIN in t1:
    print("Pass 467: already applied")
    sys.exit(0)


def edit_runpage(s):
    s = rep(
        s,
        "The plan is marked Planned, because nothing stores a task’s plan steps.",
        "Plan steps are read from the run and included in Save as file and Copy PR comment when reported "
        "(app #2878, 2731070d6, web/e2e/real/run-page.spec.ts, "
        "‘the Run page reads real plan steps and toggles Plan in the save-or-copy chooser and preview’).",
    )
    return append_tail(s, PIN)


def edit_runpage_plan_long(s):
    s = rep(
        s,
        "Not built: the saved HTML file and the PR comment do not carry the plan yet.",
        "Built and tested (app #2878, 2731070d6, web/e2e/real/run-page.spec.ts, "
        "‘the Run page reads real plan steps and toggles Plan in the save-or-copy chooser and preview’; "
        "web/src/features/crew/runpage/runExport.test.ts, "
        "‘includes ordered, sanitized plan steps and status in the saved HTML and honors include.plan’ and "
        "‘includes escaped numbered plan steps in the PR comment and honors include.plan’): "
        "the saved HTML file and the PR comment carry the plan when reported and included.",
    )
    return append_tail(s, PIN)


def edit_runpage_publish_menu(s):
    s = rep(
        s,
        "The plan and the diff are drawn as Planned rows that cannot be turned on.",
        "When the run has plan steps, Plan starts on and toggles inclusion in Save as file and Copy PR comment; "
        "with no plan reported the Plan row says so and cannot be turned on. "
        "The diff is drawn as a Planned row that cannot be turned on.",
    )
    s = rep(
        s,
        "“runpage-publish-menu: the plan, the diff and a shared link are named Planned and cannot be turned on”",
        "‘runpage-publish-menu: the diff and a shared link are named Planned and cannot be turned on’, "
        "‘runpage-publish-menu: when the run has plan steps, Plan starts on and toggles inclusion in Save as file and Copy PR comment’ and "
        "‘runpage-publish-menu: with no plan reported the Plan row says so and cannot be turned on’",
    )
    s = rep(
        s,
        "Caveats: The app does not draw the Plan and Diff sections (the run page has no data for them; they appear only as Planned rows that cannot be turned on), and it has no per-task route table.",
        "Caveats: The app does not draw the Diff section (it appears only as a Planned row that cannot be turned on), "
        "and it has no per-task route table. Plan export is built and tested (app #2878, 2731070d6, "
        "web/e2e/real/run-page.spec.ts, "
        "‘the Run page reads real plan steps and toggles Plan in the save-or-copy chooser and preview’); "
        "the earlier stage snapshot still shows the Planned Plan row.",
    )
    return append_tail(s, PIN)


def edit_runpage_publish_preview(s):
    s = rep(
        s,
        "and the Plan and Diff sections have no data.",
        "and the Diff section has no data, while Plan is listed with its step count when reported and moves to Not included when turned off "
        "(app #2878, 2731070d6, web/e2e/real/run-page.spec.ts, "
        "‘the Run page reads real plan steps and toggles Plan in the save-or-copy chooser and preview’; "
        "RunPage.publish.test.tsx, "
        "‘runpage-publish-preview: when the run has a plan, Preview lists Plan with its step count and moves it to Not included when turned off’).",
    )
    return append_tail(s, PIN)


def edit_runpage_static(s):
    s = rep(
        s,
        "The plan, the pull request URL and head, and the signed proof are Planned, so the page names them as not on it and draws no key, statement or verify command.",
        "Plan steps are exported in the saved HTML when reported and included, and omitted when the run reported no plan or has no run read "
        "(app #2878, 2731070d6, runExport.test.ts, "
        "‘includes ordered, sanitized plan steps and status in the saved HTML and honors include.plan’ and "
        "‘omits the Plan section when the run reported no plan or has no run read, and sizes it as 0’); "
        "the signed proof stays Planned (and the earlier stage snapshot names Plan and pull request URL and head as Planned), "
        "so the page draws no key, statement or verify command.",
    )
    return append_tail(s, PIN)


def edit_runpage_stale(s):
    s = rep(
        s,
        " ‘runpage-stale: draws no Run the checks again button while no route can clear the banner’,",
        "",
    )
    s = rep(
        s,
        "Not built: “Run the checks again”. The banner has no button, because the only re-run route runs the key’s checks in the task’s own checkout and stores no proof, so it could not move the proof onto the new commit and the banner would stay until the heads agree; the frame draws none.",
        "Built and real-browser tested (app #2881, d836bdbc9, web/e2e/real/crew-prove-head.spec.ts, "
        "\"proving checks on a pull request's new head passes in a real checkout, stores the proof, and clears the stale banner\" and "
        "\"proving checks that fail on the pull request's new head shows the failure alert and keeps Run the checks again offered\"): "
        "“Run the checks again” proves checks on the pull request’s new head, stores the proof, and clears the stale banner when passing, "
        "or shows the failure alert and keeps Run the checks again offered on failure (the earlier stage snapshot omits the button).",
    )
    return append_tail(s, PIN)


K15_OLD = "Beta: the app’s theme editor edits the palette token by token and has no element inspector yet, and Engineering 1 builds it this sprint (parity K15)."
K15_NEW = (
    "Beta (element inspector built, K15; app #2880 merge 92adfeede, "
    "web/e2e/theme-inspector.spec.ts ‘K15 element inspector reveals .main-view and .terminal-drawer-body .xterm while Settings is hidden’, "
    "web/src/app/App.test.tsx ‘toggles data-inspecting while keeping the covered thread mounted in .main-view’, "
    "web/src/features/settings/pages/ThemeEditor.test.tsx ‘reveals .main-view[hidden] with display: contents !important while inspecting (#2877)’)."
)


def edit_k15(s):
    s = rep(s, K15_OLD, K15_NEW)
    return append_tail(s, PIN)


t1 = edit_doc(t1, "runpage", edit_runpage)
t1 = edit_doc(t1, "runpage-plan-long", edit_runpage_plan_long)
t1 = edit_doc(t1, "runpage-publish-menu", edit_runpage_publish_menu)
t1 = edit_doc(t1, "runpage-publish-preview", edit_runpage_publish_preview)
t1 = edit_doc(t1, "runpage-static", edit_runpage_static)
t1 = edit_doc(t1, "runpage-stale", edit_runpage_stale)

for fid in ["pb-k15-start", "pb-k15-picking", "pb-k15-selected", "pb-k15-shared", "pb-k15-unmapped", "pb-k15-cancelled"]:
    t1 = edit_doc(t1, fid, edit_k15)

assert t1.count(PIN) == 12, t1.count(PIN)

ids = re.findall(r'<section id="([^"]+)"', t1)
assert len(ids) == len(set(ids)), "duplicate ids"
assert len(t1.encode("utf-8")) < 16_600_000, "size guard"

if DRY:
    print("dry run ok", len(t1.encode("utf-8")))
    sys.exit(0)

open(P1, "w", encoding="utf-8", newline="").write(t1)
print("Pass 467 applied", len(t1.encode("utf-8")))
