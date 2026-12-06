#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 507: promote t3gap-repos-thread-popover-narrow in
artifacts/engineer-designs-2.html from Planned to Beta for shipped app PR #2950
(merge f7265e303, Fixes #2905).
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P2 = os.path.join(ROOT, "artifacts", "engineer-designs-2.html")
DRY = "--dry-run" in sys.argv

TARGET_ID = "t3gap-repos-thread-popover-narrow"
PIN = "Pass 507 (app #2950, merge f7265e303, Fixes #2905)."

OLD_H2 = (
    "<h2>Thread across repositories: the Repos popover in a narrow window (640 px)"
    '<span class="sbb-label">Planned</span></h2>'
)
NEW_H2 = (
    "<h2>Thread across repositories: the Repos popover in a narrow window (640 px)"
    '<span class="sbb-label">Beta</span></h2>'
)

OLD_P = (
    "<p>Planned (#2905): compact <code>min(320px, calc(100vw - 24px))</code> (<code>320 px</code>) "
    "popover anchored under the <code>Repos 2</code> chip at <code>640 px</code> (matching "
    "<code>details-popover-narrow</code>; switches to the <code>t3gap-repos-phone</code> bottom sheet "
    "below <code>600 px</code>). Shows the task folder line, 2 repository rows with single-line ellipsis "
    "on long names, paths and branches (full text in the tooltip), line-change counts, trust state, "
    "<code>×</code> Remove on the secondary repository, and <code>Add a repository to this thread…</code> "
    "with zero horizontal overflow. Names, paths and branches in the frame are samples. Pass 492 (#2905).</p>"
)

NEW_P = (
    "<p>Beta (jsdom-tested; app #2950, merge f7265e303, web/src/features/repos/ReposChip.test.tsx "
    "‘t3gap-repos-thread-popover-narrow: keeps a popover at 640 px with full-text tooltips and a flex "
    "task-branch container’ and web/src/features/repos/reposLayout.test.ts ‘clamps the narrow Repos "
    "popover to 320 px and truncates names, paths and branches at &lt;= 640 px’): "
    "compact <code>min(320px, calc(100vw - 24px))</code> (<code>320 px</code>) "
    "popover anchored under the <code>Repos 2</code> chip at <code>640 px</code> (matching "
    "<code>details-popover-narrow</code>; switches to the <code>t3gap-repos-phone</code> bottom sheet "
    "below <code>600 px</code>). Shows the task folder line, 2 repository rows with single-line ellipsis "
    "on long names, paths and branches (full text in the tooltip), line-change counts, trust state, "
    "<code>×</code> Remove on the secondary repository, and <code>Add a repository to this thread…</code> "
    "with zero horizontal overflow. Names, paths and branches in the frame are samples. "
    "Pass 492 (#2905). Not asserted: pixels, colours, rendered Chromium layout/motion. "
    f"{PIN}</p>"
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


def update_section(s):
    s = rep(s, OLD_H2, NEW_H2)
    s = rep(s, OLD_P, NEW_P)
    assert '<span class="sbb-label">Beta</span>' in s
    assert '<span class="sbb-label">Planned</span>' not in s
    return s


def main():
    t2 = open(P2, encoding="utf-8", newline="").read()

    if PIN in t2:
        print("Pass 507: already applied (0 changes)")
        sys.exit(0)

    t2 = edit_doc(t2, TARGET_ID, update_section)

    assert t2.count(PIN) == 1, (PIN, t2.count(PIN))

    ids = re.findall(r'<section id="([^"]+)"', t2)
    assert len(ids) == len(set(ids)), "duplicate section ids"
    assert bal(t2) == 0, ("document tag imbalance", bal(t2))

    size_bytes = len(t2.encode("utf-8"))
    assert size_bytes < 16_600_000, ("size guard", size_bytes)

    if DRY:
        print(f"dry run ok: {size_bytes} bytes, {len(ids)} sections")
        sys.exit(0)

    open(P2, "w", encoding="utf-8", newline="").write(t2)
    print(f"Pass 507 applied: {size_bytes} bytes, {len(ids)} sections")


if __name__ == "__main__":
    main()
