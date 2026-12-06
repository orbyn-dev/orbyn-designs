#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 465: label dash-loading and dash-narrow-panel as Beta in artifacts/crew-designs.html,
citing Eng 1's merged real-component jsdom tests in web/src/features/crew/dashboard/live.test.tsx
(app #2874, merge fc82240c3).
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CD = os.path.join(ROOT, "artifacts", "crew-designs.html")
PIN = "Pass 465 (app origin/main fc82240c3; dash-loading and dash-narrow-panel Beta, app #2874)."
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


def mark_crew_beta(s, prefix):
    s = rep(s, "</h2><p>", "</h2><p>" + prefix + " ")
    return rep(s, '</p><div class="stage">', " " + PIN + '</p><div class="stage">')


t = open(CD, encoding="utf-8", newline="").read()
if PIN in t:
    print("Pass 465: already applied")
    sys.exit(0)

FRAMES = [
    (
        "dash-loading",
        "Beta (jsdom-tested; app #2874, merge fc82240c3, web/src/features/crew/dashboard/live.test.tsx, "
        "‘dash-loading: shows the header, tile labels and skeletons after 400 ms with no figures while the read is pending’). "
        "Not asserted: real-service run, pixels and colour (jsdom).",
    ),
    (
        "dash-narrow-panel",
        "Beta (jsdom-tested; app #2874, merge fc82240c3, web/src/features/crew/dashboard/live.test.tsx, "
        "‘dash-narrow-panel: renders compact single-column tiles with figures, Open in Crew, and no bars or tables’). "
        "Tested on Dashboard with compact (LiveDashboard does not forward compact); "
        "not asserted: 320 px layout pixels, real-service run and colour (jsdom).",
    ),
]

for fid, prefix in FRAMES:
    t = edit_doc(t, fid, lambda s, p=prefix: mark_crew_beta(s, p))

assert t.count(PIN) == len(FRAMES), (t.count(PIN), len(FRAMES))
ids = re.findall(r'<section id="([^"]+)"', t)
assert len(ids) == len(set(ids)), "duplicate ids"
assert len(t.encode("utf-8")) < 16.6e6, "crew-designs size guard"

if DRY:
    print("dry run ok", len(t.encode("utf-8")))
    sys.exit(0)

open(CD, "w", encoding="utf-8", newline="").write(t)
print("Pass 465 applied", len(t.encode("utf-8")))
