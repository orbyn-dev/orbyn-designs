#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 474 (app #2898, merge 87870990e): cite web/e2e/real/welcome-history-pick.spec.ts
on welcome-history and welcome-history-importing in artifacts/engineer-designs.html.
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P1 = os.path.join(ROOT, "artifacts", "engineer-designs.html")
PIN_WH = "Pass 474 (app #2898, merge 87870990e, real E2E for Welcome history import table)."
PIN_WHI = "Pass 474 (app #2898, merge 87870990e, real E2E for Welcome history import progress and Finish)."
DRY = "--dry-run" in sys.argv

SPEC = "web/e2e/real/welcome-history-pick.spec.ts"
T_REAL = (
    "‘Welcome history picker lists 4 sessions newest-first, defaults to 3, "
    "and imports only the chosen subset’"
)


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


def edit_welcome_history(s):
    s = rep(
        s,
        "Beta (jsdom-tested;",
        "Beta (jsdom and real-browser tested;",
    )
    s = rep(
        s,
        "‘welcome-history: Select all and Scan again stay in Settings, not in the ready step’).",
        "‘welcome-history: Select all and Scan again stay in Settings, not in the ready step’; "
        f"app #2898, merge 87870990e, {SPEC}, {T_REAL}, verifying SessionPickTable "
        "(“Sessions to import”: columns “”, Session, Project, Last used), newest-first 4-row ordering "
        "across Claude + Pi and 2 projects, default 3 checked (“Import 3 sessions” enabled), "
        "0 checked (“Import 0 sessions” disabled), and 2-session subset selection (“Import 2 sessions”) "
        "against the real orbynd service).",
    )
    s = rep(
        s,
        "Not asserted: real-service browser run, Light and Dim themes, narrow width, pixels, colours, motion; the stepper, Back and Skip.",
        "Not asserted: Light and Dim themes, narrow width, pixels, colours, motion; the stepper, Back and Skip.",
    )
    s = rep(
        s,
        "Pass 458 (app origin/main ca2ab36c4; Welcome session picker built, app #2828).</p>",
        "Pass 458 (app origin/main ca2ab36c4; Welcome session picker built, app #2828). " + PIN_WH + "</p>",
    )
    return s


def edit_welcome_history_importing(s):
    s = rep(
        s,
        "<p>Beta. Importing shows progress",
        "<p>Beta (jsdom and real-browser tested). Importing shows progress",
    )
    s = rep(
        s,
        "Tests (vitest, jsdom only; no layout or colour is measured): "
        "HistoryImportStep.test.tsx “welcome-history-importing: imports each session, shows progress and the heading takes focus (frame welcome-history-importing)”.",
        "Tests: HistoryImportStep.test.tsx “welcome-history-importing: imports each session, shows progress and the heading takes focus (frame welcome-history-importing)”; "
        f"real Playwright E2E (app #2898, merge 87870990e, {SPEC}, {T_REAL}) verifying heading "
        "\"Bringing in your agent history\", progressbar \"Import progress\" reaching aria-valuenow=\"100\", "
        "\"2 of 2\", \"Finish\" enabled and clicked, and GET /api/threads confirming only the 2 chosen sessions "
        "(Claude + Pi, matching project_id) are imported.",
    )
    s = rep(
        s,
        "Caveats: Not asserted: \"Run in background\" and \"Finish\" buttons; Back. "
        "Differences: fixture only (stage shows \"Importing 3 sessions\" and \"2 of 3\" mid-run; test ends at \"2 of 2\").",
        "Caveats: Not asserted: pixels, colours, motion; \"Run in background\" and Back. "
        "Differences: fixture only (stage shows \"Importing 3 sessions\" and \"2 of 3\" mid-run; tests assert completion at \"2 of 2\").",
    )
    s = rep(
        s,
        "Pass 388 (app origin/main 99fdc02a6).</p>",
        "Pass 388 (app origin/main 99fdc02a6). " + PIN_WHI + "</p>",
    )
    return s


EDITS = [
    ("welcome-history", edit_welcome_history),
    ("welcome-history-importing", edit_welcome_history_importing),
]


def main():
    t1 = open(P1, encoding="utf-8", newline="").read()

    if PIN_WH in t1 and PIN_WHI in t1:
        print("Pass 474: already applied")
        sys.exit(0)

    for fid, fn in EDITS:
        t1 = edit_doc(t1, fid, fn)

    assert t1.count(PIN_WH) == 1, t1.count(PIN_WH)
    assert t1.count(PIN_WHI) == 1, t1.count(PIN_WHI)

    ids = re.findall(r'<section id="([^"]+)"', t1)
    assert len(ids) == len(set(ids)), "duplicate ids"
    size_bytes = len(t1.encode("utf-8"))
    assert size_bytes < 16_600_000, ("size guard", size_bytes)

    if DRY:
        print("dry run ok", size_bytes)
        sys.exit(0)

    open(P1, "w", encoding="utf-8", newline="").write(t1)
    print("Pass 474 applied", size_bytes)


if __name__ == "__main__":
    main()
