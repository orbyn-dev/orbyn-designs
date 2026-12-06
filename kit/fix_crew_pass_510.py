#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 510: record Planned Designer specs across the 5 remaining non-owner Crew
Planned cluster anchor frames in artifacts/crew-designs.html.
Idempotent; --dry-run."""
import html
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CD = os.path.join(ROOT, "artifacts", "crew-designs.html")
DRY = "--dry-run" in sys.argv

PIN_SPEC = "Pass 510."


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
    assert "(Planned)" in h2_before, (i, "missing (Planned) heading")
    s = fn(o)
    h2_after = re.search(r"<h2>.*?</h2>", s, re.S).group(0)
    assert h2_before == h2_after, (i, "h2 changed")
    assert bal(s) == 0, i
    return rep(t, o, s)


def append_pin(s, note):
    safe_note = html.escape(note, quote=False)
    return rep(s, '</p><div class="stage">', " " + safe_note + '</p><div class="stage">')


SPECS = [
    (
        "crew-card-reassign",
        'Designer spec: Board card menu "Reassign" opens an engine/worker picker without losing task history, '
        "confirming once if a run is active; sibling board-card actions (crew-card-addcheck, crew-card-answer, "
        f"crew-board-drag, crew-board-moved) follow the same single-confirmation and optimistic-row rules. {PIN_SPEC}",
    ),
    (
        "kc8-resumed-card-narrow",
        "Designer spec: below 640 px, stack the resumed-task badge and elapsed line under the card title; "
        "kc8-resumed-inbox-narrow stacks the resumed origin line under the inbox row header with zero horizontal "
        f"scroll. {PIN_SPEC}",
    ),
    (
        "kc10-notify-what-notifies",
        "Designer spec: Settings \u203a Crew notifications lists each trigger (questions, approvals, blocked merges, "
        f"failing watch, daily digest) with a per-trigger switch and an OS-permission state line. {PIN_SPEC}",
    ),
    (
        "needs-one-source-merge-gate-waiting",
        "Designer spec: Merge-gate held row displays branch name, passing check count, pending rule name, and "
        f"primary Looks good / secondary Review actions. {PIN_SPEC}",
    ),
    (
        "lessons-edit-saving",
        "Designer spec: inline saving state disables Save with a spinner, preserves typed text, and restores "
        "editable state on error; lessons-list-narrow and lessons-edit-narrow stack controls below 640 px. "
        f"{PIN_SPEC}",
    ),
]


def main():
    t = open(CD, encoding="utf-8", newline="").read()

    if t.count(PIN_SPEC) == len(SPECS):
        print("Pass 510: already applied (0 changes)")
        sys.exit(0)

    for fid, note in SPECS:
        t = edit_doc(t, fid, lambda s, n=note: append_pin(s, n))

    assert t.count(PIN_SPEC) == len(SPECS), t.count(PIN_SPEC)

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
    print(f"Pass 510 applied: {size_bytes} bytes, {len(ids)} sections")


if __name__ == "__main__":
    main()
