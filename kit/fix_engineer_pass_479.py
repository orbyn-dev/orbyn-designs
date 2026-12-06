#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 479: update 2 frames (redact-block, redact-chip) in
artifacts/engineer-designs.html with real-service Playwright E2E citations
against orbynd from app #2913 (merge 08fb5323b,
web/e2e/real/terminal-block-hidden.spec.ts).
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P1 = os.path.join(ROOT, "artifacts", "engineer-designs.html")
DRY = "--dry-run" in sys.argv

SPEC = "web/e2e/real/terminal-block-hidden.spec.ts"
T_RUNNING = "'running block shows 1 hidden in its header while ended_at is null and settles when finished'"
T_CHIP = "'Send to agent chip shows 2 hidden with full aria-label and hover sentence and no raw key text'"

PIN_BLOCK = "Pass 479 (app #2913, merge 08fb5323b, real-service E2E for running command block hidden-value mark)."
PIN_CHIP = "Pass 479 (app #2913, merge 08fb5323b, real-service E2E for Send to agent chip hidden-value mark)."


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


def edit_redact_block(s):
    citation = (
        f"Real-service Playwright E2E against orbynd and a real PTY (app #2913, merge 08fb5323b, {SPEC}): "
        f"{T_RUNNING} verifies that while ended_at is null and hidden_count is 1, the running card header "
        f".cb-hidden-meta shows \"1 hidden\" with aria-label \"1 value hidden\", .cb-hidden is absent, "
        f"live output hides the key, and on finish (exit 0) .cb-hidden-meta clears and .cb-hidden settles "
        f"to \"1 value hidden\" with no raw key text (note: live in-place count growth from 1 to 2 while "
        f"running remains jsdom-only in CommandBlocks.hidden.test.tsx; only api_key and aws_access_key "
        f"formats are exercised, not Settings › Secrets switches or engine runs). "
        f"Not asserted: pixels, colours, motion. {PIN_BLOCK}"
    )
    return append_pin(s, citation)


def edit_redact_chip(s):
    citation = (
        f"Real-service Playwright E2E against orbynd and a real PTY (app #2913, merge 08fb5323b, {SPEC}): "
        f"{T_CHIP} verifies that clicking Send to agent on a two-key finished block (hidden_count 2) adds a "
        f"li[data-kind=terminal] context chip containing the command with .context-chip-hidden showing "
        f"\"2 hidden\", aria-label \"2 values hidden\", and title \"They were hidden as dots in the block, "
        f"so the agent reads the same dots.\", and neither the chip text/title nor the composer textbox "
        f"contains raw key text (note: only api_key and aws_access_key formats are exercised, not the "
        f"1-value chip hover text, Settings › Secrets switches, or sending a message to an engine). "
        f"Not asserted: pixels, colours, motion. {PIN_CHIP}"
    )
    return append_pin(s, citation)


def main():
    t1 = open(P1, encoding="utf-8", newline="").read()

    if t1.count(PIN_BLOCK) == 1 and t1.count(PIN_CHIP) == 1:
        print("Pass 479: already applied")
        sys.exit(0)

    t1 = edit_doc(t1, "redact-block", edit_redact_block)
    t1 = edit_doc(t1, "redact-chip", edit_redact_chip)

    assert t1.count(PIN_BLOCK) == 1, t1.count(PIN_BLOCK)
    assert t1.count(PIN_CHIP) == 1, t1.count(PIN_CHIP)

    ids = re.findall(r'<section id="([^"]+)"', t1)
    assert len(ids) == len(set(ids)), "duplicate ids"
    size_bytes = len(t1.encode("utf-8"))
    assert size_bytes < 16_600_000, ("size guard", size_bytes)

    if DRY:
        print("dry run ok", size_bytes)
        sys.exit(0)

    open(P1, "w", encoding="utf-8", newline="").write(t1)
    print("Pass 479 applied", size_bytes)


if __name__ == "__main__":
    main()
