#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 494: record Designer specs/rulings in artifacts/engineer-designs.html
for #2879 (Run page Planned items: runpage-verify, runpage-other-device,
runpage-publish-menu) and #2750 (PR screen Planned actions: pr-detail-files,
pr-detail-thread).
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P1 = os.path.join(ROOT, "artifacts", "engineer-designs.html")
DRY = "--dry-run" in sys.argv

PIN_2879 = "Pass 494 (#2879)."
PIN_2750 = "Pass 494 (#2750)."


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
        "runpage-verify",
        ' Designer spec (#2879): Verify runs POST /api/crew/flow/runs/{id}/verify against the run manifest digest and local signing key, showing neutral green "Verified \u00b7 signed at {time}" on match, red "Proof does not match" on digest mismatch, or muted "Not signed on this device" when no local key exists; verification never blocks reading the run page. Pass 494 (#2879).',
    ),
    (
        "runpage-other-device",
        ' Designer spec (#2879): when opening a saved run page whose task_id is absent on this device, render the read-only snapshot from the saved HTML/JSON payload with a neutral muted banner ("Opened from a saved file \u00b7 live task not on this device") and disable live-task actions (Open thread, Re-run) cleanly without an error alert. Pass 494 (#2879).',
    ),
    (
        "runpage-publish-menu",
        ' Designer spec (#2879): add a Diff checkbox to the PublishDialog section chooser (off by default to keep exports compact; includes unified diff summary when enabled). Keep Share a link disabled with tooltip "Requires a hosted share link" whenever no hosted share URL is configured, never a dead click. Pass 494 (#2879).',
    ),
    (
        "pr-detail-files",
        ' Designer spec (#2750): Open the file opens the file in the workspace Editor tab for trusted checkouts (disabled with tooltip when untrusted or file deleted); View log opens the failing check run log drawer or host URL; Re-run calls the forge check re-run route after a single confirmation dialog (disabled with tooltip when no forge write token is available). Pass 494 (#2750).',
    ),
    (
        "pr-detail-thread",
        ' Designer spec (#2750): Fix in a thread opens a new thread pre-seeded with the review comment and file/line context chip (without auto-sending); Archive thread collapses and archives a resolved review thread locally with an Undo toast. Pass 494 (#2750).',
    ),
]


def main():
    t1 = open(P1, encoding="utf-8", newline="").read()

    if t1.count(PIN_2879) == 3 and t1.count(PIN_2750) == 2:
        print("Pass 494: already applied")
        sys.exit(0)

    for fid, spec in SPECS:
        t1 = edit_doc(t1, fid, lambda s, sp=spec: append_spec(s, sp))

    assert t1.count(PIN_2879) == 3, (PIN_2879, t1.count(PIN_2879))
    assert t1.count(PIN_2750) == 2, (PIN_2750, t1.count(PIN_2750))

    ids = re.findall(r'<section id="([^"]+)"', t1)
    assert len(ids) == len(set(ids)), "duplicate ids"
    size_bytes = len(t1.encode("utf-8"))
    assert size_bytes < 16_600_000, ("size guard", size_bytes)

    if DRY:
        print("dry run ok", size_bytes)
        sys.exit(0)

    open(P1, "w", encoding="utf-8", newline="").write(t1)
    print("Pass 494 applied", size_bytes)


if __name__ == "__main__":
    main()
