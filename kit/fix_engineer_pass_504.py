#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 504: record concrete Designer specs in artifacts/engineer-designs.html
across 9 remaining local non-owner Planned frames.
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P1 = os.path.join(ROOT, "artifacts", "engineer-designs.html")
DRY = "--dry-run" in sys.argv

PIN_SPEC = "Pass 504."

SPECS = [
    (
        "changes-staged",
        ' Designer spec: Staged scope in Changes lists staged-only hunks with Unstage hunk and Copy hunk actions while disabling inline line edits with tooltip "Unstage to edit". '
        f"{PIN_SPEC}",
    ),
    (
        "tc-phone-sheet",
        " Designer spec: below 600 px, tapping a tool-call row opens a full-width bottom sheet (36x4 px grabber, max-height 80vh) with Copy and Close controls in the sticky header and horizontal scroll contained inside the command/output block only. "
        f"{PIN_SPEC}",
    ),
    (
        "workflow-env-apply",
        " Designer spec: applying an environment set asks once, listing key names without echoing secret values, and writes project-scoped overrides without modifying the tracked template file. "
        f"{PIN_SPEC}",
    ),
    (
        "workflow-readonly",
        ' Designer spec: repository-tracked workflows render read-only with a muted "Read-only" badge and a single "Duplicate to edit" action that creates a user-editable copy. '
        f"{PIN_SPEC}",
    ),
    (
        "redact-off-indicator",
        ' Designer spec: when a project turns off "What agents read" redaction, show a neutral muted "Redaction off" chip beside the branch in its thread headers (never red), clicking through to Settings \u203a Secrets \u203a Manage. '
        f"{PIN_SPEC}",
    ),
    (
        "redact-ledger",
        ' Designer spec: Crew ledger entries always redact recognised formats on write, displaying a non-interactive "On, locked" badge and muted "N values hidden" count with no reveal control. '
        f"{PIN_SPEC}",
    ),
    (
        "pb-h16-agent-active",
        ' Designer spec: while an agent drives Preview, show the blue focus ring and top banner "Agent is using Preview" with a "Take over" button; pressing Take over pauses agent browser actions immediately without reloading the page. '
        f"{PIN_SPEC}",
    ),
    (
        "pb-h16-handed-back",
        ' Designer spec: after the person takes over Preview, show "You have control" with a "Hand back" button that resumes the paused agent turn on the current page state. '
        f"{PIN_SPEC}",
    ),
    (
        "update-tracks-switch",
        ' Designer spec: switching from Stable to Beta or Nightly asks once, shows the active track pill, and keeps a one-click "Back to Stable" action (update-tracks-back) on the Updates screen. '
        f"{PIN_SPEC}",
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
    assert '<span class="sbb-label">Planned</span>' in h2_before, (i, "missing Planned badge")
    s = fn(o)
    h2_after = re.search(r"<h2>.*?</h2>", s, re.S).group(0)
    assert h2_before == h2_after, (i, "h2 changed")
    assert bal(s) == 0, i
    return rep(t, o, s)


def append_tail(s, tail):
    return rep(s, '</p><div class="stage">', f"{tail}</p><div class=\"stage\">")


def main():
    t1 = open(P1, encoding="utf-8", newline="").read()

    if t1.count(PIN_SPEC) == len(SPECS):
        print("Pass 504: already applied (0 changes)")
        sys.exit(0)

    for sec_id, tail in SPECS:
        t1 = edit_doc(t1, sec_id, lambda s, tail=tail: append_tail(s, tail))

    assert t1.count(PIN_SPEC) == len(SPECS), (PIN_SPEC, t1.count(PIN_SPEC))

    ids = re.findall(r'<section id="([^"]+)"', t1)
    assert len(ids) == len(set(ids)), "duplicate ids"
    assert bal(t1) == 0, ("document tag imbalance", bal(t1))

    size_bytes = len(t1.encode("utf-8"))
    assert size_bytes < 16_600_000, ("size guard", size_bytes)

    if DRY:
        print(f"dry run ok: {size_bytes} bytes, {len(ids)} sections")
        sys.exit(0)

    open(P1, "w", encoding="utf-8", newline="").write(t1)
    print(f"Pass 504 applied: {size_bytes} bytes, {len(ids)} sections")


if __name__ == "__main__":
    main()
