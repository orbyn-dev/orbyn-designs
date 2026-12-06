#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 527: cross-reference shipped app PR #2964 (merge d800d4636, Fixes #2879)
Ed25519 run manifest signing and Verify backend on proof-verify in
artifacts/crew-designs.html while keeping the PR-page Proof from Crew card,
orbyn verify CLI, and proof-stale check Planned.
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CD = os.path.join(ROOT, "artifacts", "crew-designs.html")
DRY = "--dry-run" in sys.argv

PIN_2964 = "Pass 527 (app #2964, merge d800d4636, Fixes #2879)"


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
    assert "(Planned)" in h2_before, (i, "expected Planned heading", h2_before)
    stage_before = o.split('<div class="stage">', 1)[1]
    s = fn(o)
    h2_after = re.search(r"<h2>.*?</h2>", s, re.S).group(0)
    assert h2_after == h2_before, (i, "heading changed", h2_after)
    stage_after = s.split('<div class="stage">', 1)[1]
    assert stage_after == stage_before, (i, "stage changed")
    assert bal(s) == 0, i
    return rep(t, o, s)


def edit_proof_verify(s):
    return rep(
        s,
        "Designer spec: Verify checks the run manifest digest via POST /api/crew/flow/runs/{id}/verify, "
        "displaying neutral green Verified on match, amber Stale (proof-stale) when HEAD moved, or red "
        "Proof does not match (proof-failed-verify) on mismatch. Pass 502.",
        "Partial built &amp; tested (app #2964, merge d800d4636, Fixes #2879): Ed25519 run manifest "
        "signing and POST /api/crew/flow/runs/{id}/verify verification are now built and verified on the "
        "Run page (Engineer Designs runpage-verify is Beta; verified in "
        "crates/orbyn-core/src/crew/flow/run_verify.rs, "
        "crates/orbynd/src/routes/crew_tasks_tests.rs, and "
        "web/src/features/crew/runpage/RunPage.test.tsx), while the PR-page \"Proof from Crew\" card, "
        f"orbyn verify CLI, and amber Stale (proof-stale) check stay Planned. {PIN_2964}.",
    )


EDITS = [
    ("proof-verify", edit_proof_verify),
]


def main():
    t = open(CD, encoding="utf-8", newline="").read()

    if t.count(PIN_2964) == 1:
        print("Pass 527: already applied (0 changes)")
        sys.exit(0)

    for fid, fn in EDITS:
        t = edit_doc(t, fid, fn)

    assert t.count(PIN_2964) == 1, t.count(PIN_2964)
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
    print(f"Pass 527 applied: {size_bytes} bytes, {len(ids)} sections")


if __name__ == "__main__":
    main()
