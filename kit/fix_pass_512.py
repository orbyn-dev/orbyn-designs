#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 512: cite shipped app PR #2953 (merge 1fd56e6de) Motion Wave 2
on shell-console, composer, and details-popover in artifacts/engineer-designs.html.
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P1 = os.path.join(ROOT, "artifacts", "engineer-designs.html")
DRY = "--dry-run" in sys.argv

PIN = "Pass 512 (app #2953, merge 1fd56e6de)"

SPECS = [
    (
        "shell-console",
        f" {PIN}: Motion Wave 2 aligns shell drawer scrim (--m-slow/--m-out), "
        "sidebar drawer reduced-motion fallback, .filter-popup/.hero-picker "
        "@starting-style transitions, and nav/folder/group/route-tab "
        "micro-transitions in web/src/styles/shell.css "
        "(verified in web/src/styles/motionWave2.test.ts).",
    ),
    (
        "composer",
        f" {PIN}: Motion Wave 2 aligns .composer-box, .send-btn press scale (0.97) "
        "with reduced-motion fallback, and .subagent-chip @starting-style entrance "
        "in web/src/styles/composer.css "
        "(verified in web/src/styles/motionWave2.test.ts).",
    ),
    (
        "details-popover",
        f" {PIN}: Motion Wave 2 aligns .details-popover, [data-sheet] bottom-sheet "
        "transitions, panel tabs/slots/chips, and switches/settings motion tokens "
        "with prefers-reduced-motion fallbacks across thread-panels.css, "
        "panelTabs.css, panelStrip.css, pages.css, and devices.css "
        "(verified in web/src/styles/motionWave2.test.ts).",
    ),
]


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
    assert '<span class="sbb-label">Beta</span>' in h2_before, (i, "missing Beta chip")
    s = fn(o)
    h2_after = re.search(r"<h2>.*?</h2>", s, re.S).group(0)
    assert h2_before == h2_after, (i, "h2 changed")
    assert bal(s) == 0, i
    return rep(t, o, s)


def append_tail(s, tail):
    return rep(s, '</p><div class="stage">', f'{tail}</p><div class="stage">')


def main():
    t1 = open(P1, encoding="utf-8", newline="").read()

    if t1.count(PIN) == len(SPECS):
        print("Pass 512: already applied (0 changes)")
        sys.exit(0)

    for sec_id, tail in SPECS:
        t1 = edit_doc(t1, sec_id, lambda s, tail=tail: append_tail(s, tail))

    assert t1.count(PIN) == len(SPECS), (PIN, t1.count(PIN))

    ids = re.findall(r'<section id="([^"]+)"', t1)
    assert len(ids) == len(set(ids)), "duplicate ids"
    all_ids = re.findall(r'<section\b[^>]*\bid="([^"]+)"', t1)
    assert len(all_ids) == len(set(all_ids)), "duplicate section ids"
    assert bal(t1) == 0, ("document tag imbalance", bal(t1))

    size_bytes = len(t1.encode("utf-8"))
    assert size_bytes < 16_600_000, ("size guard", size_bytes)

    if DRY:
        print(f"dry run ok: {size_bytes} bytes, {len(ids)} sections")
        sys.exit(0)

    open(P1, "w", encoding="utf-8", newline="").write(t1)
    print(f"Pass 512 applied: {size_bytes} bytes, {len(ids)} sections")


if __name__ == "__main__":
    main()
