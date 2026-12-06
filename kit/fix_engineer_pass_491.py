#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 491: record narrow-layout designer rulings in
artifacts/engineer-designs.html for app #2906 and #2905:
pb-k55-row-anchor, pb-k55-narrow, enginehost-keychain-list-narrow, and
layout-small-panel.
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P1 = os.path.join(ROOT, "artifacts", "engineer-designs.html")
DRY = "--dry-run" in sys.argv

PIN_2906 = "Pass 491 (#2906)."
PIN_2905 = "Pass 491 (#2905)."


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


def append_ruling(s, ruling):
    return rep(s, '</p><div class="stage">', f"{ruling}</p><div class=\"stage\">")


RULINGS = [
    (
        "pb-k55-row-anchor",
        " Designer ruling (#2906): keep the 2 px inset focus ring inside the row's border-box and constrain the transient 500 ms anchor halo spread (at most 2\u20133 px spread or inner gutter padding) so it never clips 1 px left/right at 375 px; stays off under prefers-reduced-motion: reduce. Pass 491 (#2906).",
    ),
    (
        "pb-k55-narrow",
        " Designer ruling (#2906): align the narrow Settings shell and breadcrumb swap on one single breakpoint at max-width: 599px (matching pages.css and layout-phone): at >= 600 px (including 640 px) show the desktop sidebar and full Settings \u203a Section breadcrumb; below 600 px (<= 599 px) switch to the horizontal section chip strip and compact header. Pass 491 (#2906).",
    ),
    (
        "enginehost-keychain-list-narrow",
        " Designer ruling (#2906): below 420 px (including 320 px), stack each Settings/EngineHost row's label/detail block above its status chip and action button (single-column minmax(0, 1fr)) so the engine name never squeezes; below 560 px, switch the Providers table from its 478 px multi-column table layout to stacked cards (row 1: engine name + status chip; row 2: wrapping version/detail; row 3: action buttons) with zero horizontal scroll down to 320 px. Pass 491 (#2906).",
    ),
    (
        "layout-small-panel",
        " Designer ruling (#2905): at 600\u2013899 px (including 640 px), the non-modal right panel overlays at 320 px (capped at <= 60% of window) and intentionally covers the right side of the composer (including Send) while open; do not shrink the panel below 320 px or compress the composer. Escape, Close side panel, or the header toggle closes the overlay and returns focus to the toggle; below 600 px the panel switches to a full-screen sheet (layout-phone). Pass 491 (#2905).",
    ),
]


def main():
    t1 = open(P1, encoding="utf-8", newline="").read()

    if t1.count(PIN_2906) == 3 and t1.count(PIN_2905) == 1:
        print("Pass 491: already applied")
        sys.exit(0)

    for fid, ruling in RULINGS:
        t1 = edit_doc(t1, fid, lambda s, r=ruling: append_ruling(s, r))

    assert t1.count(PIN_2906) == 3, (PIN_2906, t1.count(PIN_2906))
    assert t1.count(PIN_2905) == 1, (PIN_2905, t1.count(PIN_2905))

    ids = re.findall(r'<section id="([^"]+)"', t1)
    assert len(ids) == len(set(ids)), "duplicate ids"
    size_bytes = len(t1.encode("utf-8"))
    assert size_bytes < 16_600_000, ("size guard", size_bytes)

    if DRY:
        print("dry run ok", size_bytes)
        sys.exit(0)

    open(P1, "w", encoding="utf-8", newline="").write(t1)
    print("Pass 491 applied", size_bytes)


if __name__ == "__main__":
    main()
