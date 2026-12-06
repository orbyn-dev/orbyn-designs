#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 534: reconcile escape-check-writing and escape-check-approve in
artifacts/crew-designs.html with shipped app PR #2971 (merge db8c1a44b, Closes #2738).
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CD = os.path.join(ROOT, "artifacts", "crew-designs.html")
DRY = "--dry-run" in sys.argv

PIN_2971 = "Pass 534 (app #2971, merge db8c1a44b, Closes #2738:"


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


def edit_escape_check_writing(s):
    s = rep(
        s,
        "On a Mac the proof then runs under the worker’s sandbox profile with no network "
        "and writes only to its own scratch folder: no approval is needed.",
        "On macOS (sandbox profile) and Linux (Landlock ABI v4+ or bwrap with "
        "--unshare-net --unshare-pid --ro-bind / /), the proof runs confined with no "
        "network and writes only to its own scratch folder: no approval is needed.",
    )
    return rep(
        s,
        '</p><div class="stage">',
        f" {PIN_2971} Linux Landlock/bwrap proof confinement in "
        "crates/orbyn-core/src/crew/escapes/check_proof.rs and "
        'crates/orbyn-core/src/host/confine/linux_tests.rs).</p><div class="stage">',
    )


def edit_escape_check_approve(s):
    s = rep(
        s,
        "Where the machine cannot confine the proof (Linux, Windows, or a Mac without its sandbox),",
        "Where the machine cannot confine the proof (Windows, or a Linux/macOS host without Landlock/bwrap/sandbox),",
    )
    s = rep(
        s,
        "Where the proof can be confined (a Mac) this box is never drawn and no approval is needed.",
        "Where the proof can be confined (macOS with sandbox or Linux with Landlock ABI v4+ / bwrap) "
        "this box is never drawn and no approval is needed.",
    )
    return rep(
        s,
        '</p><div class="stage">',
        f" {PIN_2971} Linux Landlock/bwrap confinement now satisfies check_proof::confined() "
        "on supported Linux hosts; crates/orbyn-core/src/crew/escapes/check_proof.rs, "
        "crates/orbyn-core/src/host/confine/linux_tests.rs, "
        'crates/orbyn-core/src/crew/tests/confined.rs).</p><div class="stage">',
    )


EDITS = [
    ("escape-check-writing", edit_escape_check_writing),
    ("escape-check-approve", edit_escape_check_approve),
]


def main():
    t = open(CD, encoding="utf-8", newline="").read()

    if t.count(PIN_2971) == len(EDITS):
        print("Pass 534: already applied (0 changes)")
        sys.exit(0)

    for fid, fn in EDITS:
        t = edit_doc(t, fid, fn)

    assert t.count(PIN_2971) == len(EDITS), t.count(PIN_2971)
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
    print(f"Pass 534 applied: {size_bytes} bytes, {len(ids)} sections")


if __name__ == "__main__":
    main()
