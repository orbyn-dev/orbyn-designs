#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 499: record Designer spec in artifacts/engineer-designs.html
for #511 (OpenCode provider page Crew tiers link & version probe on provider-opencode).
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P1 = os.path.join(ROOT, "artifacts", "engineer-designs.html")
DRY = "--dry-run" in sys.argv

TARGET_ID = "provider-opencode"
PIN_511 = "Pass 499 (#511)."
SPEC_511 = (
    ' Designer spec (#511): include a "Crew tiers" row linking to Settings \u203a '
    "Crew tier mapping (matching Claude Code and Codex detail pages), and probe "
    "the installed OpenCode version against the 2.0.0 minimum (1.x renders a "
    'neutral amber "Limited support" pill with note "OpenCode 1.x has limited '
    'support; upgrade to 2.0+ for full tool support", while an unreadable '
    'version renders muted "Version not reported" without an error alert). '
    f"{PIN_511}"
)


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
    s = fn(o)
    assert bal(s) == 0, i
    return rep(t, o, s)


def append_spec(s, spec):
    assert '<h2>Settings · Providers: OpenCode, an older version<span class="sbb-label">Beta</span></h2>' in s
    return rep(s, '</p><div class="stage">', f'{spec}</p><div class="stage">')


def main():
    t1 = open(P1, encoding="utf-8", newline="").read()

    if PIN_511 in t1:
        print("Pass 499: already applied (0 changes)")
        sys.exit(0)

    t1 = edit_doc(t1, TARGET_ID, lambda s: append_spec(s, SPEC_511))

    assert t1.count(PIN_511) == 1, (PIN_511, t1.count(PIN_511))

    ids = re.findall(r'<section id="([^"]+)"', t1)
    assert len(ids) == len(set(ids)), "duplicate ids"
    assert bal(t1) == 0, ("document tag imbalance", bal(t1))

    size_bytes = len(t1.encode("utf-8"))
    assert size_bytes < 16_600_000, ("size guard", size_bytes)

    if DRY:
        print(f"dry run ok: {size_bytes} bytes, {len(ids)} sections")
        sys.exit(0)

    open(P1, "w", encoding="utf-8", newline="").write(t1)
    print(f"Pass 499 applied: {size_bytes} bytes, {len(ids)} sections")


if __name__ == "__main__":
    main()
