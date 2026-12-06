#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 531: reconcile trust-crew-vs-solo in artifacts/crew-designs.html
with shipped app PR #2969 (merge aaed39ec4, Fixes #2744).
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CD = os.path.join(ROOT, "artifacts", "crew-designs.html")
DRY = "--dry-run" in sys.argv

PIN_2969 = "Pass 531 (app #2969, merge aaed39ec4, Fixes #2744)"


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
    stage_before = o.split('<div class="stage">', 1)[1]
    s = fn(o)
    h2_after = re.search(r"<h2>.*?</h2>", s, re.S).group(0)
    assert h2_after == h2_before, (i, "heading changed", h2_after)
    stage_after = s.split('<div class="stage">', 1)[1]
    assert stage_after == stage_before, (i, "stage changed")
    assert bal(s) == 0, i
    return rep(t, o, s)


def edit_trust_crew_vs_solo(s):
    return rep(
        s,
        "Designer spec (#2744): solo baseline reads only recorded local non-crew merges "
        "(requiring at least 10 merges in the window); below 10 recorded solo merges, render "
        'neutral muted "Not enough solo history yet (N of 10)" and never invent or extrapolate '
        'a solo baseline. Rework rate and reviewer finding precision each show "too few for a rate" '
        "below min_sample. Pass 495 (#2744).",
        "Built &amp; tested (app #2969, merge aaed39ec4, Fixes #2744): solo baseline records and "
        "scans real local non-crew merges (requiring at least 10 solo merges in the window; "
        'below 10 shows neutral muted "Not enough solo history yet (N of 10)" without inventing a '
        'baseline), and tracks rework rates and reviewer finding precision with "too few for a rate" '
        "below min_sample (verified in crates/orbyn-core/src/crew/tests/autopilot_areas.rs, "
        "crates/orbyn-core/src/store/crew_solo_merges_tests.rs, and "
        f"web/src/features/crew/autopilot/approvals/pages.test.tsx). {PIN_2969}.",
    )


EDITS = [
    ("trust-crew-vs-solo", edit_trust_crew_vs_solo),
]


def main():
    t = open(CD, encoding="utf-8", newline="").read()

    if t.count(PIN_2969) == 1:
        print("Pass 531: already applied (0 changes)")
        sys.exit(0)

    for fid, fn in EDITS:
        t = edit_doc(t, fid, fn)

    assert t.count(PIN_2969) == 1, t.count(PIN_2969)
    assert "&amp;lt;" not in t and "&amp;gt;" not in t and "&amp;amp;" not in t, "double-escaped entity"

    ids = re.findall(r'<section id="([^"]+)"', t)
    assert len(ids) == len(set(ids)), "duplicate ids"
    all_ids = re.findall(r'<section\b[^>]*\bid="([^"]+)"', t)
    assert len(all_ids) == len(set(all_ids)), "duplicate section ids"
    size_bytes = len(t.encode("utf-8"))
    assert size_bytes < 16_600_000, ("size guard", size_bytes)

    if DRY:
        print(f"dry run ok: {size_bytes} bytes, {len(ids)} sections")
        sys.exit(0)

    open(CD, "w", encoding="utf-8", newline="").write(t)
    print(f"Pass 531 applied: {size_bytes} bytes, {len(ids)} sections")


if __name__ == "__main__":
    main()
