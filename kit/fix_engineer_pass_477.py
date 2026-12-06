#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 477 (app #2901, merge 7981bf567): cite web/e2e/real/limits-throttle.spec.ts
(J19 wake expiry and manual refresh recovery) on usage-checked-row-fresh,
usage-checked-row-minutes, and usage-checked-row-failed in
artifacts/engineer-designs-2.html.
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P2 = os.path.join(ROOT, "artifacts", "engineer-designs-2.html")
PIN_FRESH = "Pass 477 (app #2901, merge 7981bf567, real E2E for J19 wake expiry and manual refresh recovery)."
PIN_SHORT = "Pass 477 (app #2901, merge 7981bf567)."
DRY = "--dry-run" in sys.argv

SPEC = "web/e2e/real/limits-throttle.spec.ts"
T_WAKE = "'waking after five minutes with a failing read keeps the old figures and shows no alert'"
T_MANUAL = "'a failed manual refresh keeps the figures, reads Try again, and a retry recovers'"


class Bal(HTMLParser):
    V = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}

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


def edit_fresh(s):
    s = rep(
        s,
        "The row has no refresh control in the app today: this one is new.",
        "The Refresh limits control is built and real-browser E2E verified.",
    )
    s = rep(
        s,
        '</p><div class="stage">',
        f' Real Playwright E2E (app #2901, merge 7981bf567, {SPEC}, {T_WAKE}) '
        f'verifies "Checked just now" on initial load and after manual "Refresh limits" recovery '
        f'(force=true, against the real service with fakeEngines: true Codex protocol double). '
        f'Not asserted: pixels, colours, motion, Usage page and /usage-limits panel. {PIN_FRESH}</p><div class="stage">',
    )
    return s


def edit_minutes(s):
    s = rep(
        s,
        '</p><div class="stage">',
        f' Real Playwright E2E (app #2901, merge 7981bf567, {SPEC}, {T_WAKE}) '
        f'verifies that the age clock pauses while hidden across the 5-minute window with no request sent, '
        f'catches up to "Checked 5 min ago" on wake, and keeps old figures with no alert or "Try again" button '
        f'if the automatic force=false wake read fails (fakeEngines: true Codex protocol double, route.abort). '
        f'Not asserted: pixels, colours, motion. {PIN_SHORT}</p><div class="stage">',
    )
    return s


def edit_failed(s):
    s = rep(
        s,
        '</p><div class="stage">',
        f' Real Playwright E2E ({SPEC}, {T_MANUAL}, and app #2901, merge 7981bf567, {T_WAKE}) '
        f'verifies that a failed manual force=true refresh shows "Try again" and "Couldn’t check limits" '
        f'error copy while keeping the figures and recovering on retry, whereas a failed automatic wake read '
        f'(force=false) keeps the old figures with no alert and keeps "Refresh limits" enabled '
        f'(fakeEngines: true Codex protocol double, route.abort). '
        f'Not asserted: pixels, colours, motion. {PIN_SHORT}</p><div class="stage">',
    )
    return s


EDITS = [
    ("usage-checked-row-fresh", edit_fresh),
    ("usage-checked-row-minutes", edit_minutes),
    ("usage-checked-row-failed", edit_failed),
]


def main():
    t2 = open(P2, encoding="utf-8", newline="").read()

    if PIN_FRESH in t2 and t2.count(PIN_SHORT) == 2:
        print("Pass 477: already applied")
        sys.exit(0)

    for fid, fn in EDITS:
        t2 = edit_doc(t2, fid, fn)

    assert t2.count(PIN_FRESH) == 1, t2.count(PIN_FRESH)
    assert t2.count(PIN_SHORT) == 2, t2.count(PIN_SHORT)

    ids = re.findall(r'<section id="([^"]+)"', t2)
    assert len(ids) == len(set(ids)), "duplicate ids"
    size_bytes = len(t2.encode("utf-8"))
    assert size_bytes < 16_600_000, ("size guard", size_bytes)

    if DRY:
        print("dry run ok", size_bytes)
        sys.exit(0)

    open(P2, "w", encoding="utf-8", newline="").write(t2)
    print("Pass 477 applied", size_bytes)


if __name__ == "__main__":
    main()
