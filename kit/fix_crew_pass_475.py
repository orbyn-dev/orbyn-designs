#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 475: cite #2892 (#2740, merge a278e18b1) post-close check text in TaskArtifacts
across 7 frames in artifacts/crew-designs.html.
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CD = os.path.join(ROOT, "artifacts", "crew-designs.html")

OLD = "naming each check by its kind and id and never by its own text, with its outcome"
NEW = (
    "naming each check by its kind and id while open (withholding command and proves text "
    "until the task closes, when scrubbed and capped command and proves text appear; "
    "excluding lead repro checks), with its outcome"
)
PIN = (
    "Pass 475 (app #2892 / #2740, merge a278e18b1): TaskArtifacts.tsx now gates scrubbed "
    "check command (label) and proves text behind read.finished, hiding them while open and "
    "showing them once closed (jsdom-tested: "
    "web/src/features/crew/flow/live/TaskArtifacts.test.tsx "
    "“hides check text while open and displays scrubbed command and proves once closed, "
    "escaping hostile text”; Rust unit tests in "
    "crates/orbyn-core/src/crew/tests/flow_artifacts.rs; open-task failed-check text and "
    "check output stay withheld)."
)
DRY = "--dry-run" in sys.argv

FRAMES = [
    "flow-check-failed",
    "flow-artifacts",
    "flow-gates",
    "flow-artifact-pruned",
    "lane-anatomy",
    "lane-security",
    "lane-finding",
]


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


def update_frame(s):
    s = rep(s, OLD, NEW)
    s = rep(s, '</p><div class="stage">', " " + PIN + '</p><div class="stage">')
    return s


t = open(CD, encoding="utf-8", newline="").read()
if PIN in t:
    print("Pass 475: already applied")
    sys.exit(0)

for fid in FRAMES:
    t = edit_doc(t, fid, update_frame)

assert t.count(PIN) == len(FRAMES), (t.count(PIN), len(FRAMES))
assert OLD not in t, "leftover old wording"
ids = re.findall(r'<section id="([^"]+)"', t)
assert len(ids) == len(set(ids)), "duplicate ids"
assert len(t.encode("utf-8")) < 16_600_000, "crew-designs size guard"

if DRY:
    print("dry run ok", len(t.encode("utf-8")))
    sys.exit(0)

open(CD, "w", encoding="utf-8", newline="").write(t)
print("Pass 475 applied", len(t.encode("utf-8")))
