#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 515: settle open Designer questions / Designer-worded placeholders
on 3 Planned frames in artifacts/engineer-designs.html
(engine-new-opencode-serve-stopped, enginehost-thread-send-disabled,
device-agent-panel-waiting-several). Keeps Planned status intact.
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P1 = os.path.join(ROOT, "artifacts", "engineer-designs.html")
DRY = "--dry-run" in sys.argv

PIN = "Pass 515"

SPECS = [
    (
        "engine-new-opencode-serve-stopped",
        "Whether the button reads Start or Restart when the server is stopped is an open question.",
        "Designer ruling (Pass 515): button reads &ldquo;Start&rdquo; while stopped, "
        "reserving &ldquo;Restart&rdquo; strictly for a running or faulted instance in "
        "engine-new-opencode-serve.",
    ),
    (
        "enginehost-thread-send-disabled",
        "(the same effect as Try again on the Providers row; see the open question on the two names)",
        "(same POST /api/engine-host/{family}/restart endpoint as Try again on the Providers row; "
        "Designer ruling, Pass 515: keep &ldquo;Try again&rdquo; on the Providers status row and "
        "&ldquo;Restart engine host&rdquo; in the thread composer banner so the recovery target is "
        "explicit outside Settings)",
    ),
    (
        "device-agent-panel-waiting-several",
        "; the count badge size and colour; the \u201cSame request\u201d line (Designer-worded).",
        ". Designer spec (Pass 515): Devices tab counter pill uses the 18 px / 11 px "
        "600-weight warning-tinted badge (--accent-amber fill/ink) matching sibling panel "
        "request counters, and the &ldquo;Same request \u00b7 mirrored in thread&rdquo; 11 px "
        "muted sub-line sits directly under the card title.",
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
    matches = re.findall(r'<section id="%s">.*?</section>' % re.escape(i), t, re.S)
    assert len(matches) == 1, (i, len(matches))
    return matches[0]


def edit_doc(t, i, old_text, new_text):
    o = sec(t, i)
    h2_before = re.search(r"<h2>.*?</h2>", o, re.S).group(0)
    assert "Planned" in h2_before, (i, "missing Planned marker in h2")
    s = rep(o, old_text, new_text)
    h2_after = re.search(r"<h2>.*?</h2>", s, re.S).group(0)
    assert h2_before == h2_after, (i, "h2 changed")
    assert bal(s) == 0, i
    return rep(t, o, s)


def main():
    t1 = open(P1, encoding="utf-8", newline="").read()

    if t1.count(PIN) == len(SPECS):
        print("Pass 515: already applied (0 changes)")
        sys.exit(0)

    for sec_id, old_text, new_text in SPECS:
        t1 = edit_doc(t1, sec_id, old_text, new_text)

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
    print(f"Pass 515 applied: {size_bytes} bytes, {len(ids)} sections")


if __name__ == "__main__":
    main()
