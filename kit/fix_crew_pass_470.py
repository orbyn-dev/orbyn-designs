#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 470: append M25 revert-lesson (#2887, merge a527f8290) and M28 restart-history
(#2888, merge cf7f96917) real E2E evidence to five Beta frames in artifacts/crew-designs.html.
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CD = os.path.join(ROOT, "artifacts", "crew-designs.html")
PIN = "Pass 470 (app origin/main cf7f96917; M25 revert-lesson #2887 and M28 restart-history #2888 real E2E)."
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
    print("Pass 470: already applied")
    sys.exit(0)

FRAMES = [
    (
        "lessons-from-revert",
        "Real-browser tested on macOS (app #2887, merge a527f8290, web/e2e/real/crew-revert-lesson-brief.spec.ts, "
        "‘confirming the revert escape writes a revert lesson visible in Settings > Crew > Lessons’).",
    ),
    (
        "lessons-list",
        "Real-browser tested on macOS (app #2887, merge a527f8290, web/e2e/real/crew-revert-lesson-brief.spec.ts, "
        "‘confirming the revert escape writes a revert lesson visible in Settings > Crew > Lessons’ and "
        "‘a subsequent crew task on the repo receives the revert lesson in &lt;crew-lessons trust=\"data\"&gt; and updates UI usage’).",
    ),
    (
        "kc8-resumed-timeline",
        "Also real-service/browser tested on macOS (app #2888, merge cf7f96917, web/e2e/real/crew-restart-history.spec.ts, "
        "‘real worker resumes once, stops on second restart, renders Restart history, and dismisses worker_stopped_twice’; "
        "verifies restart #1 resume ledger via API and renders Restart history after restart #2 at 1280×792, not 640 px).",
    ),
    (
        "kc8-resumed-stopped-again-timeline",
        "Also real-browser tested on macOS (app #2888, merge cf7f96917, web/e2e/real/crew-restart-history.spec.ts, "
        "‘real worker resumes once, stops on second restart, renders Restart history, and dismisses worker_stopped_twice’; "
        "tested at 1280×792, not 640 px).",
    ),
    (
        "kc8-resumed-inbox",
        "Also real-browser tested on macOS (app #2888, merge cf7f96917, web/e2e/real/crew-restart-history.spec.ts, "
        "‘real worker resumes once, stops on second restart, renders Restart history, and dismisses worker_stopped_twice’).",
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
print("Pass 470 applied", len(t.encode("utf-8")))
