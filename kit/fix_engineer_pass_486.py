#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 486: reconcile runpage-loading (chipless -> Beta, citing existing
RunPage.test.tsx coverage) and normalise 3 '(Beta)' -> '<span class="sbb-label">Beta</span>'
headings (engine-picker-welcome-agents, engine-picker-thread-header,
engine-picker-thread-history) in artifacts/engineer-designs.html.
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P1 = os.path.join(ROOT, "artifacts", "engineer-designs.html")
DRY = "--dry-run" in sys.argv

PIN_RUNPAGE_LOADING = "Pass 486 (cite existing RunPage.test.tsx runpage-loading coverage)."
PIN_BETA_NORM = "Pass 486 (normalise Beta chip)."

EXPECTED_COUNTS = {
    PIN_RUNPAGE_LOADING: 1,
    PIN_BETA_NORM: 3,
}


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


def append_pin(s, pin):
    return rep(s, '</p><div class="stage">', " " + pin + '</p><div class="stage">')


def edit_runpage_loading(s):
    s = rep(
        s,
        "<h2>Run page: loading the run</h2>",
        '<h2>Run page: loading the run<span class="sbb-label">Beta</span></h2>',
    )
    prefix = (
        "Beta (jsdom-tested; web/src/features/crew/runpage/RunPage.test.tsx, "
        "\u2018the Run tab while it reads (frame runpage-loading)\u2019 \u2014 "
        "\u2018draws no page for the first 400 ms, then the shape with the proof being checked\u2019, "
        "\u2018keeps its shape while a quick task read waits on a slow run read\u2019, "
        "\u2018keeps one 400 ms wait across both reads, so the shape does not restart when the page takes over\u2019, "
        "and \u2018draws the page itself, and no skeleton at all, when the read answers inside the wait\u2019; "
        "uses fake timers and stubbed fetch in jsdom). "
    )
    s = rep(s, "<p>The tab opens at once.", "<p>" + prefix + "The tab opens at once.")
    return append_pin(s, f"Not asserted: pixels, colours, motion. {PIN_RUNPAGE_LOADING}")


def edit_welcome_agents(s):
    s = rep(
        s,
        "<h2>Engine picker: Welcome, choosing the engine for new threads (Beta)</h2>",
        '<h2>Engine picker: Welcome, choosing the engine for new threads<span class="sbb-label">Beta</span></h2>',
    )
    return append_pin(s, PIN_BETA_NORM)


def edit_thread_header(s):
    s = rep(
        s,
        "<h2>Thread header on an Unmanaged engine (Beta)</h2>",
        '<h2>Thread header on an Unmanaged engine<span class="sbb-label">Beta</span></h2>',
    )
    return append_pin(s, PIN_BETA_NORM)


def edit_thread_history(s):
    s = rep(
        s,
        "<h2>Thread header, read-only history on an Unmanaged engine (Beta)</h2>",
        '<h2>Thread header, read-only history on an Unmanaged engine<span class="sbb-label">Beta</span></h2>',
    )
    return append_pin(s, PIN_BETA_NORM)


EDITS = [
    ("runpage-loading", edit_runpage_loading),
    ("engine-picker-welcome-agents", edit_welcome_agents),
    ("engine-picker-thread-header", edit_thread_header),
    ("engine-picker-thread-history", edit_thread_history),
]


def main():
    t1 = open(P1, encoding="utf-8", newline="").read()

    if all(t1.count(pin) == count for pin, count in EXPECTED_COUNTS.items()):
        print("Pass 486: already applied")
        sys.exit(0)

    for fid, fn in EDITS:
        t1 = edit_doc(t1, fid, fn)

    for pin, count in EXPECTED_COUNTS.items():
        assert t1.count(pin) == count, (pin, t1.count(pin))

    ids = re.findall(r'<section id="([^"]+)"', t1)
    assert len(ids) == len(set(ids)), "duplicate ids"
    size_bytes = len(t1.encode("utf-8"))
    assert size_bytes < 16_600_000, ("size guard", size_bytes)

    if DRY:
        print("dry run ok", size_bytes)
        sys.exit(0)

    open(P1, "w", encoding="utf-8", newline="").write(t1)
    print("Pass 486 applied", size_bytes)


if __name__ == "__main__":
    main()
