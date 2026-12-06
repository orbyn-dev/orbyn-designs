#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 463: label needsyou-demoted, dash-filters and dash-error as Beta in artifacts/crew-designs.html,
citing real-component jsdom tests in inbox.test.tsx, assemble.test.ts and live.test.tsx from
orbyn-engineering origin/main (225675373).
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CD = os.path.join(ROOT, "artifacts", "crew-designs.html")
PIN = "Pass 463 (app origin/main 225675373; needsyou-demoted, dash-filters and dash-error Beta)."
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
    print("Pass 463: already applied")
    sys.exit(0)

FRAMES = [
    (
        "needsyou-demoted",
        "Beta (jsdom-tested; web/src/features/crew/needsyou/inbox.test.tsx, "
        "‘a demoted area is one line with its record, ranked below what waits on you (needsyou-demoted)’, "
        "‘a demotion's Dismiss is remembered on this browser: nothing is sent, and another read does not bring it back’, "
        "‘a demotion's Review opens Autopilot by area on the row's repository; it writes nothing’, "
        "‘a demotion's Override… opens the page's menu, and Off asks first with the same warning’; "
        "web/src/features/crew/needsyou/assemble.test.ts, "
        "‘ranks an autonomy row below every item that waits on the person, whatever its age (needsyou-demoted)’). "
        "Not asserted: real-service run, pixels and colour (jsdom).",
    ),
    (
        "dash-filters",
        "Beta (jsdom-tested; web/src/features/crew/dashboard/live.test.tsx, "
        "‘asks for the counts only when the menu opens, with the page's period, and draws them’, "
        "‘reads the counts again for the period picked, and asks once for each period’, "
        "‘draws the served history read: autonomy and cycle time from the service, and the other periods choosable’). "
        "Not asserted: real-service run, pixels and colour (jsdom).",
    ),
    (
        "dash-error",
        "Beta (jsdom-tested; web/src/features/crew/dashboard/live.test.tsx, "
        "‘says it plainly when the trust record can't be read, and a retry reads again’). "
        "Not asserted: real-service run, pixels and colour (jsdom).",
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
print("Pass 463 applied", len(t.encode("utf-8")))
