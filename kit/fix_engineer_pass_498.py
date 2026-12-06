#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 498: record Designer specs in artifacts/engineer-designs.html
for #1024 (W8 Planned profile controls across profile-list, profile-in-use,
profile-picker-composer, and profile-picker-crew).
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P1 = os.path.join(ROOT, "artifacts", "engineer-designs.html")
DRY = "--dry-run" in sys.argv

PIN_1024 = "Pass 498 (#1024)."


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


def append_spec(s, spec):
    return rep(s, '</p><div class="stage">', f"{spec}</p><div class=\"stage\">")


SPECS = [
    (
        "profile-list",
        ' Designer spec (#1024): add a "Default" pill on the active default profile and a "Make default" action in each saved/built-in profile\'s row menu (persisting default_profile_id so new threads pre-select it; clearing default falls back to No profile). Pass 498 (#1024).',
    ),
    (
        "profile-in-use",
        ' Designer spec (#1024): when active threads reference a profile being deleted, display "Used by N active threads" inside the single confirmation dialog while still allowing deletion (existing threads keep their resolved engine/model/mode settings unchanged). Pass 498 (#1024).',
    ),
    (
        "profile-picker-composer",
        ' Designer spec (#1024): persist the applied profile chip across page reload from the thread record (showing "Name, edited" if the model/mode diverged), and inside the folded narrow composer overflow menu (&lt; NARROW_BAR) expose Profile as a submenu with the same grant-confirmation flow. Pass 498 (#1024).',
    ),
    (
        "profile-picker-crew",
        ' Designer spec (#1024): in the Start a crew dialog, offer the saved/built-in profile picker per role (defaulting to the project/global default profile when set) and apply the same non-startable disable reason and grant-confirmation rule as the composer picker. Pass 498 (#1024).',
    ),
]


def main():
    t1 = open(P1, encoding="utf-8", newline="").read()

    if t1.count(PIN_1024) == len(SPECS):
        print("Pass 498: already applied")
        sys.exit(0)

    for fid, spec in SPECS:
        t1 = edit_doc(t1, fid, lambda s, sp=spec: append_spec(s, sp))

    assert t1.count(PIN_1024) == len(SPECS), (PIN_1024, t1.count(PIN_1024))

    ids = re.findall(r'<section id="([^"]+)"', t1)
    assert len(ids) == len(set(ids)), "duplicate ids"
    size_bytes = len(t1.encode("utf-8"))
    assert size_bytes < 16_600_000, ("size guard", size_bytes)

    if DRY:
        print("dry run ok", size_bytes)
        sys.exit(0)

    open(P1, "w", encoding="utf-8", newline="").write(t1)
    print("Pass 498 applied", size_bytes)


if __name__ == "__main__":
    main()
