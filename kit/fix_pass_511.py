#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 511: promote t3gap-repos-new-thread-branch in
artifacts/engineer-designs-2.html from Planned to Beta for shipped app PR #2954
(merge ac0763583, Part of #2929).
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P2 = os.path.join(ROOT, "artifacts", "engineer-designs-2.html")
DRY = "--dry-run" in sys.argv

TARGET_ID = "t3gap-repos-new-thread-branch"
PIN = "Pass 511 (app #2954, merge ac0763583, Part of #2929):"

OLD_H2 = (
    "<h2>New thread: pick repositories and branch name"
    '<span class="sbb-label">Planned</span></h2>'
)
NEW_H2 = (
    "<h2>New thread: pick repositories and branch name"
    '<span class="sbb-label">Beta</span></h2>'
)

OLD_P = (
    "<p>Planned (#2929): multi-repo <code>NewThreadDialog</code> (<code>t3gap-repos-new-thread</code>) with the optional shared "
    "<code>Branch name</code> field (<code>StartThreadInput.branch_name</code>, placeholder “Leave blank to generate one name”, "
    "helper “Same branch name is cut across every chosen repository”, and an inline <code>400 CoreError::Invalid</code> error "
    "state per <code>docs/multi-repo.md:376</code> when a branch name is invalid or already used in a chosen repository), "
    "repository checklist with <code>Select all</code> / <code>Select none</code>, and per-repository base-branch "
    "<code>&lt;select&gt;</code> dropdowns (replacing the single shared base-branch input). "
    "Names, paths and branches in the frame are samples. Pass 492 (#2929). "
    "Pass 497 (align #2929 with per-repo base-branch selects and 400 CoreError::Invalid per Lead/Eng 1). "
    "Select all / Select none built (app #2944, merge 6efd25ccc, web/src/features/repos/NewThreadDialog.test.tsx: "
    "Select none clears all repos including primary, disables submit and hides Branch name; Select all restores "
    "joinable repos up to maxPerThread while keeping per-repo base branches). Pass 503 (app #2944, merge 6efd25ccc).</p>"
)

APPEND_NOTE = (
    f" {PIN} aligned Branch name field and inline 400 error state verified in "
    "web/src/features/repos/NewThreadDialog.test.tsx (invalid Git branch name inline error, "
    "server 400 branch-already-used inline error preserving inputs and per-repo base branches, "
    "clear on edit or repository-selection change, and non-branch 400 kept in dialog error slot)."
)

NEW_P = (
    "<p>Beta (jsdom-tested; app #2954, merge ac0763583, Part of #2929):"
    + OLD_P[len("<p>Planned (#2929):") : -len("</p>")]
    + APPEND_NOTE
    + "</p>"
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
    matches = re.findall(r'<section id="%s">.*?</section>' % re.escape(i), t, re.S)
    assert len(matches) == 1, (i, len(matches))
    return matches[0]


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
        print("Pass 511: already applied (0 changes)")
        sys.exit(0)

    t2 = edit_doc(t2, TARGET_ID, update_section)

    assert t2.count(PIN) == 1, (PIN, t2.count(PIN))

    ids = re.findall(r'<section id="([^"]+)"', t2)
    assert len(ids) == len(set(ids)), "duplicate section ids"
    all_ids = re.findall(r'<section\b[^>]*\bid="([^"]+)"', t2)
    assert len(all_ids) == len(set(all_ids)), "duplicate section ids"
    assert bal(t2) == 0, ("document tag imbalance", bal(t2))

    size_bytes = len(t2.encode("utf-8"))
    assert size_bytes < 16_600_000, ("size guard", size_bytes)

    if DRY:
        print(f"dry run ok: {size_bytes} bytes, {len(ids)} sections")
        sys.exit(0)

    open(P2, "w", encoding="utf-8", newline="").write(t2)
    print(f"Pass 511 applied: {size_bytes} bytes, {len(ids)} sections")


if __name__ == "__main__":
    main()
