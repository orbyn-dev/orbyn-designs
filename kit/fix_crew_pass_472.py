#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 472: append M26 watch refusals (#2889, merge e81bf961a) real E2E evidence
to two Beta frames in artifacts/crew-designs.html.
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CD = os.path.join(ROOT, "artifacts", "crew-designs.html")
PIN = "Pass 472 (app origin/main e81bf961a; M26 watch refusals real E2E, app #2889)."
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


def append_caption(s, note):
    return rep(s, '</p><div class="stage">', " " + note + " " + PIN + '</p><div class="stage">')


t = open(CD, encoding="utf-8", newline="").read()
if PIN in t:
    print("Pass 472: already applied")
    sys.exit(0)

FRAMES = [
    (
        "watch-could-not-start-reasons",
        "Also real-service/browser tested on Linux box (app #2889, merge e81bf961a, web/e2e/real/crew-watch-refusals.spec.ts, "
        "‘each reachable refused template start keeps its fixed code and sentence on the failing change row’; "
        "covers no_engine, not_allowed, disk_low and refused on real orbynd; folder_untrusted and crew_gone remain unit-only, "
        "and run_in_progress requires macOS).",
    ),
    (
        "watch-failing-template",
        "Refused-start path also real-service/browser tested on Linux box (app #2889, merge e81bf961a, "
        "web/e2e/real/crew-watch-refusals.spec.ts, "
        "‘each reachable refused template start keeps its fixed code and sentence on the failing change row’; "
        "successful started_template run + Open the run still require macOS).",
    ),
]

for fid, note in FRAMES:
    t = edit_doc(t, fid, lambda s, n=note: append_caption(s, n))

assert t.count(PIN) == len(FRAMES), (t.count(PIN), len(FRAMES))
ids = re.findall(r'<section id="([^"]+)"', t)
assert len(ids) == len(set(ids)), "duplicate ids"
assert len(t.encode("utf-8")) < 16_600_000, "crew-designs size guard"

if DRY:
    print("dry run ok", len(t.encode("utf-8")))
    sys.exit(0)

open(CD, "w", encoding="utf-8", newline="").write(t)
print("Pass 472 applied", len(t.encode("utf-8")))
