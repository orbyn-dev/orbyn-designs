#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 503: update artifacts/engineer-designs-2.html (t3gap-repos-new-thread-branch)
to cite app PR #2944 (merge 6efd25ccc, Select all / Select none built in NewThreadDialog).
Keeps <span class="sbb-label">Planned</span> in <h2> since Branch name field is still Planned.
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P2 = os.path.join(ROOT, "artifacts", "engineer-designs-2.html")
DRY = "--dry-run" in sys.argv

TARGET_ID = "t3gap-repos-new-thread-branch"
PIN = "Pass 503 (app #2944, merge 6efd25ccc)."
APPEND_NOTE = (
    " Select all / Select none built (app #2944, merge 6efd25ccc, "
    "web/src/features/repos/NewThreadDialog.test.tsx: Select none clears all repos including primary, "
    "disables submit and hides Branch name; Select all restores joinable repos up to maxPerThread "
    f"while keeping per-repo base branches). {PIN}"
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


OLD_P = (
    "<p>Planned (#2929): multi-repo <code>NewThreadDialog</code> (<code>t3gap-repos-new-thread</code>) with the optional shared "
    "<code>Branch name</code> field (<code>StartThreadInput.branch_name</code>, placeholder “Leave blank to generate one name”, "
    "helper “Same branch name is cut across every chosen repository”, and an inline <code>400 CoreError::Invalid</code> error "
    "state per <code>docs/multi-repo.md:376</code> when a branch name is invalid or already used in a chosen repository), "
    "repository checklist with <code>Select all</code> / <code>Select none</code>, and per-repository base-branch "
    "<code>&lt;select&gt;</code> dropdowns (replacing the single shared base-branch input). "
    "Names, paths and branches in the frame are samples. Pass 492 (#2929). "
    "Pass 497 (align #2929 with per-repo base-branch selects and 400 CoreError::Invalid per Lead/Eng 1).</p>"
)

NEW_P = OLD_P[:-4] + APPEND_NOTE + "</p>"


def update_section(s):
    assert '<h2>New thread: pick repositories and branch name<span class="sbb-label">Planned</span></h2>' in s
    s = rep(s, OLD_P, NEW_P)
    assert '<span class="sbb-label">Planned</span>' in s
    return s


def main():
    t2 = open(P2, encoding="utf-8", newline="").read()

    if PIN in t2:
        print("Pass 503: already applied (0 changes)")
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
    print(f"Pass 503 applied: {size_bytes} bytes, {len(ids)} sections")


if __name__ == "__main__":
    main()
