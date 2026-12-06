#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 516: promote 4 real-component-tested NeedsYouInbox Crew frames from
Planned to Beta in artifacts/crew-designs.html (app commits 02da86dc5,
ef984eba5 #2771, and 94ac16a90).
Idempotent; --dry-run."""
import html
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CD = os.path.join(ROOT, "artifacts", "crew-designs.html")
DRY = "--dry-run" in sys.argv

PIN_SPEC = "Pass 516"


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


def strip_planned_h2(h2):
    return h2.replace(" (Planned)</h2>", "</h2>").replace(
        '<span class="sbb-label">Planned</span></h2>', "</h2>"
    )


def strip_planned_heading(s):
    h2 = re.search(r"<h2>.*?</h2>", s, re.S).group(0)
    cleaned = strip_planned_h2(h2)
    assert cleaned != h2, ("missing Planned heading", h2)
    return rep(s, h2, cleaned)


def edit_doc(t, i, fn):
    o = sec(t, i)
    h2_before = re.search(r"<h2>.*?</h2>", o, re.S).group(0)
    expected_h2 = strip_planned_h2(h2_before)
    assert expected_h2 != h2_before, (i, "missing Planned heading")
    s = fn(o)
    h2_after = re.search(r"<h2>.*?</h2>", s, re.S).group(0)
    assert h2_after == expected_h2, (i, h2_after)
    assert bal(s) == 0, i
    return rep(t, o, s)


def beta_open(cite):
    safe_cite = html.escape(cite, quote=False)
    return f"Beta: built in the web and tested ({safe_cite}; {PIN_SPEC})."


def edit_merge_gate_waiting(s):
    s = strip_planned_heading(s)
    s = rep(
        s,
        "</h2><p>Planned: the service names this wait and the web draws only part of it.",
        "</h2><p>"
        + beta_open(
            "app commit 02da86dc5, web/src/features/crew/needsyou/mergeGate.test.tsx: "
            "NeedsYouInbox renders merge_gate_waiting as a Merges row with task, "
            "service sentence, and Open the merge alone, counted in Merges chip and inbox total"
        ),
    )
    s = rep(
        s,
        "The frame stays Planned: the Taskboard card and the Merge queue tab are not built and no web test names the card’s sentence.",
        "The Taskboard card and the Merge queue tab are not built and no web test names the card’s sentence.",
    )
    return s


def edit_manual_check(s):
    s = strip_planned_heading(s)
    s = rep(
        s,
        "</h2><p>Planned: the Inbox draws no row for this kind today.",
        "</h2><p>"
        + beta_open(
            "app commit ef984eba5, #2771, web/src/features/crew/needsyou/manualCheck.test.tsx: "
            "NeedsYouInbox renders manual_check as a Needs you row with task name, "
            "reason or fixed sentence, and Open the check alone with no Dismiss"
        ),
    )
    return s


def edit_attention_inbox(s):
    s = strip_planned_heading(s)
    s = rep(
        s,
        "</h2><p>Planned: the Inbox draws no row for this kind today (orbyn-engineering#2737).",
        "</h2><p>"
        + beta_open(
            "app commit 94ac16a90, web/src/features/crew/needsyou/terminalAttention.test.tsx: "
            "NeedsYouInbox renders terminal_attention with engine prompt, "
            "Thread \u00b7 terminal, silence duration, Open terminal, and local Dismiss"
        ),
    )
    return s


def edit_attention_inbox_secret(s):
    s = strip_planned_heading(s)
    s = rep(
        s,
        "</h2><p>Planned: the Inbox draws no row for this kind today (orbyn-engineering#2737).",
        "</h2><p>"
        + beta_open(
            "app commit 94ac16a90, web/src/features/crew/needsyou/terminalAttention.test.tsx: "
            "NeedsYouInbox shows a secret as its label alone with where-to-type sentence "
            "and never the prompt text"
        ),
    )
    return s


EDITS = [
    ("needs-one-source-merge-gate-waiting", edit_merge_gate_waiting),
    ("needs-one-source-inbox-manual-check", edit_manual_check),
    ("attention-inbox", edit_attention_inbox),
    ("attention-inbox-secret", edit_attention_inbox_secret),
]


def main():
    t = open(CD, encoding="utf-8", newline="").read()

    if t.count(PIN_SPEC) == len(EDITS):
        print("Pass 516: already applied (0 changes)")
        sys.exit(0)

    for fid, fn in EDITS:
        t = edit_doc(t, fid, fn)

    assert t.count(PIN_SPEC) == len(EDITS), t.count(PIN_SPEC)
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
    print(f"Pass 516 applied: {size_bytes} bytes, {len(ids)} sections")


if __name__ == "__main__":
    main()
