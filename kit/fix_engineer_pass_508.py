#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 508: record concrete Designer specs across 7 remaining local non-owner
Planned frames in artifacts/engineer-designs.html.
Idempotent; --dry-run."""
import html
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P1 = os.path.join(ROOT, "artifacts", "engineer-designs.html")
DRY = "--dry-run" in sys.argv

PIN = "Pass 508."

SPECS = [
    (
        "t-memory",
        " Designer spec: thread memory lists project-scoped remembered facts in a read-only drawer "
        "(t-memory-detail) with a Forget action (t-memory-forget: single confirmation and Undo toast) "
        f"and plain loading/empty/error states (t-memory-states). {PIN}",
    ),
    (
        "t-gate",
        " Designer spec: task gate bar shows check progress (x-gate-running), pass (x-gate-passed), "
        "selected check log (t-gate-log / x-gate-selected), and failure (x-gate-error) with plain "
        f"exit code and no automatic retry. {PIN}",
    ),
    (
        "x-browser-console",
        " Designer spec: Preview console drawer renders browser console errors, warnings, and logs "
        "read-only with level filter pills and a Clear button, keeping scroll contained inside the "
        f"log pane. {PIN}",
    ),
    (
        "x-chat-suggest",
        " Designer spec: Plain English suggestion chip offers one-click routing to the engine versus "
        "keeping the line in the shell (Esc), never auto-sending a shell command to an engine "
        f"without confirmation. {PIN}",
    ),
    (
        "unmanaged-thread-open",
        " Designer spec: opening an existing unmanaged-engine thread displays the non-blocking "
        "Unmanaged header pill and keeps the composer active without repeating the per-project "
        f"first-run notice (unmanaged-thread-first-action). {PIN}",
    ),
    (
        "acp-status-crew-reviewer-picker",
        " Designer spec: Crew reviewer picker lists ACP engines with their registry status pill "
        "(Ready, Needs sign-in, Not found), disables non-startable rows with their reason, and "
        f"stacks detail under name below 640 px (acp-status-crew-reviewer-picker-narrow). {PIN}",
    ),
    (
        "conn-defs",
        " Designer spec: Settings \u203a Connections lists local connection definitions read-only with "
        "status pills (Connected, Disconnected, Unavailable) and a capability Compare view "
        f"(conn-compare) without storing remote credentials. {PIN}",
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
    assert "Planned" in h2_before, (i, "missing Planned marker")
    s = fn(o)
    h2_after = re.search(r"<h2>.*?</h2>", s, re.S).group(0)
    assert h2_before == h2_after, (i, "h2 changed")
    assert bal(s) == 0, i
    return rep(t, o, s)


def append_tail(s, tail):
    safe_tail = html.escape(tail, quote=False)
    return rep(s, '</p><div class="stage">', f'{safe_tail}</p><div class="stage">')


def main():
    t1 = open(P1, encoding="utf-8", newline="").read()

    if t1.count(PIN) == len(SPECS):
        print("Pass 508: already applied (0 changes)")
        sys.exit(0)

    for sec_id, tail in SPECS:
        t1 = edit_doc(t1, sec_id, lambda s, tail=tail: append_tail(s, tail))

    assert t1.count(PIN) == len(SPECS), (PIN, t1.count(PIN))

    ids = re.findall(r'<section id="([^"]+)"', t1)
    assert len(ids) == len(set(ids)), "duplicate ids"
    all_ids = re.findall(r'<section\b[^>]*\bid="([^"]+)"', t1)
    assert len(all_ids) == len(set(all_ids)), "duplicate section ids"
    assert bal(t1) == 0, ("document tag imbalance", bal(t1))

    size_bytes = len(t1.encode("utf-8"))
    assert size_bytes < 16_600_000, ("size guard", size_bytes)

    if DRY:
        print(f"dry run ok: {size_bytes} bytes, {len(ids)} sections")
        sys.exit(0)

    open(P1, "w", encoding="utf-8", newline="").write(t1)
    print(f"Pass 508 applied: {size_bytes} bytes, {len(ids)} sections")


if __name__ == "__main__":
    main()
