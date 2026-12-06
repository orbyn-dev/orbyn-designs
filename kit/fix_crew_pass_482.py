#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 482: update 4 watch frames (watch-failing-template, watch-recovered,
watch-failing, watch-history) in artifacts/crew-designs.html with real-service
Playwright E2E citations from app #2921 (merge fa1398780,
web/e2e/real/crew-watch-recovery.spec.ts, 2 passed on macOS).
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CD = os.path.join(ROOT, "artifacts", "crew-designs.html")
DRY = "--dry-run" in sys.argv

SPEC = "web/e2e/real/crew-watch-recovery.spec.ts"
T_NEEDS = (
    "'a watch passes, fails, passes again and is turned off: "
    "one row each, one Needs you row raised and resolved'"
)
T_TEMPLATE = (
    "'a failing template watch starts a run, Open the run opens that run_id, "
    "and recovery writes Passing again with action none'"
)

PIN_TEMPLATE = (
    "Pass 482 (app #2921, merge fa1398780, macOS real-service E2E for M26 template watch recovery)."
)
PIN_RECOVERED = (
    "Pass 482 (app #2921, merge fa1398780, macOS real-service E2E for M26 watch recovery)."
)
PIN_FAILING = (
    "Pass 482 (app #2921, merge fa1398780, real-service E2E for M26 watch failing/recovery)."
)
PIN_HISTORY = (
    "Pass 482 (app #2921, merge fa1398780, macOS real-service E2E for M26 watch transition history)."
)

PINS = [PIN_TEMPLATE, PIN_RECOVERED, PIN_FAILING, PIN_HISTORY]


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


def append_pin(s, citation):
    return rep(s, '</p><div class="stage">', " " + citation + '</p><div class="stage">')


def edit_watch_failing_template(s):
    citation = (
        f"Real-service macOS Playwright E2E against orbynd (app #2921, merge fa1398780, {SPEC}): "
        f"{T_TEMPLATE} exercises a confined fake Claude worker (fakeEngines: true, default_engine: \"claude\", "
        f"custom_models sonnet, watchWindowSecs: 20, devBackgroundWatchIntervalMs: 500): passing baseline keeps "
        f"run_id: null and 0 Needs you rows, breaking the check (.watch-broken) transitions to failing "
        f"(exit_code: 1, action: \"started_template\", non-null run_id) with 0 Needs you rows, clicking "
        f"\"Open the run\" in the watch panel fetches GET /api/crew/background/runs/{{runId}} (200) and opens "
        f"the \"Template build run\" region for that exact run_id and crew_id, and removing .watch-broken "
        f"recovers to \"Passing again\" with action: \"none\". Note: runs with the stand-in fake Claude engine "
        f"on macOS rather than a live LLM. Not asserted: pixels, colours, motion. {PIN_TEMPLATE}"
    )
    return append_pin(s, citation)


def edit_watch_recovered(s):
    citation = (
        f"Real-service Playwright E2E against orbynd (app #2921, merge fa1398780, {SPEC}): "
        f"{T_NEEDS} verifies that after failing raises 1 Needs you row, repairing the check transitions state "
        f"to passing, writes kind: \"passing\" with action: \"resolved\" and exit_code: 0, resolves Needs you "
        f"back to 0, and renders \"Passing again\" in the \"Watch changes\" table in #/crew/background; and on "
        f"macOS with a confined fake Claude worker, {T_TEMPLATE} verifies that after action: \"started_template\", "
        f"repairing the check writes \"Passing again\" (kind: \"passing\", action: \"none\", exit_code: 0, "
        f"run_id: null) with \"Recorded.\" in the \"Watch changes\" table (debug overrides watchWindowSecs: 20, "
        f"devBackgroundWatchIntervalMs: 500). Not asserted: pixels, colours, motion. {PIN_RECOVERED}"
    )
    return append_pin(s, citation)


def edit_watch_failing(s):
    citation = (
        f"Real-service browser Playwright E2E against orbynd (app #2921, merge fa1398780, {SPEC}): "
        f"{T_NEEDS} verifies with debug overrides (watchWindowSecs: 20, devBackgroundWatchIntervalMs: 500) that "
        f"a passing baseline raises 0 Needs you rows, breaking the check transitions to state: \"failing\" with "
        f"history total 2 (kind: \"failing\", action: \"needs_you\", exit_code: 1) and raises 1 Needs you row, "
        f"and repairing the check resolves that Needs you row back to 0 and renders \"Passing again\" in the "
        f"\"Watch changes\" table. Not asserted: pixels, colours, motion. {PIN_FAILING}"
    )
    return append_pin(s, citation)


def edit_watch_history(s):
    citation = (
        f"Real-service Playwright E2E against orbynd (app #2921, merge fa1398780, {SPEC}): both {T_NEEDS} and "
        f"{T_TEMPLATE} verify one change row per transition in GET /api/crew/background/{{id}}/watch/changes "
        f"(newest first) and the \"Watch changes\" UI table: passing baseline (kind: \"baseline\", action: "
        f"\"none\", exit_code: 0, run_id: null) -> failing (kind: \"failing\", exit_code: 1, action: "
        f"\"needs_you\" or action: \"started_template\" with non-null run_id) -> passing again (kind: "
        f"\"passing\", exit_code: 0, action: \"resolved\" after needs_you or action: \"none\" after template "
        f"start) -> turned_off (kind: \"turned_off\", action: \"none\", total 4 after disable). Uses debug "
        f"watchWindowSecs: 20 and devBackgroundWatchIntervalMs: 500 overrides (macOS with confined fake Claude "
        f"worker for the template test). Not asserted: pixels, colours, motion. {PIN_HISTORY}"
    )
    return append_pin(s, citation)


EDITS = [
    ("watch-failing-template", edit_watch_failing_template),
    ("watch-recovered", edit_watch_recovered),
    ("watch-failing", edit_watch_failing),
    ("watch-history", edit_watch_history),
]


def main():
    t = open(CD, encoding="utf-8", newline="").read()

    if all(t.count(pin) == 1 for pin in PINS):
        print("Pass 482: already applied")
        sys.exit(0)

    for fid, fn in EDITS:
        t = edit_doc(t, fid, fn)

    for pin in PINS:
        assert t.count(pin) == 1, (pin, t.count(pin))

    ids = re.findall(r'<section id="([^"]+)"', t)
    assert len(ids) == len(set(ids)), "duplicate ids"
    size_bytes = len(t.encode("utf-8"))
    assert size_bytes < 16_600_000, ("size guard", size_bytes)

    if DRY:
        print("dry run ok", size_bytes)
        sys.exit(0)

    open(CD, "w", encoding="utf-8", newline="").write(t)
    print("Pass 482 applied", size_bytes)


if __name__ == "__main__":
    main()
