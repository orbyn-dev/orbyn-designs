#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 518: promote t3gap-repos-scan-dialog in
artifacts/engineer-designs-2.html from Planned to Beta for shipped app PR #2956
(merge fec97be96, Fixes #2929).
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P2 = os.path.join(ROOT, "artifacts", "engineer-designs-2.html")
DRY = "--dry-run" in sys.argv

TARGET_ID = "t3gap-repos-scan-dialog"
PIN = "Pass 518 (app #2956, merge fec97be96, Fixes #2929):"

OLD_H2 = (
    "<h2>Settings \u00b7 Projects: scan a folder for repositories"
    '<span class="sbb-label">Planned</span></h2>'
)
NEW_H2 = (
    "<h2>Settings \u00b7 Projects: scan a folder for repositories"
    '<span class="sbb-label">Beta</span></h2>'
)

OLD_P = (
    "<p>Planned (#2929): the <code>POST /api/projects/{id}/repos/scan</code> dialog per "
    "<code>docs/multi-repo.md</code> \u2014 path input (folder or <code>.code-workspace</code> file), "
    "<code>Scan</code> action, scanned <code>child</code> / <code>code_workspace</code> rows showing "
    "Git vs plain folder (<code>is_git</code>), already <code>in_project</code> marked and disabled, "
    "<code>refused</code> (<code>outside</code> / <code>missing</code> / <code>not_directory</code>) "
    "inline note, <code>truncated</code> (<code>64</code> cap) notice, empty-scan note (plain message, "
    "not an error), and <code>Add N repositories</code> primary action. Names, paths and workspace "
    "entries in the frame are samples. Pass 492 (#2929).</p>"
)

APPEND_NOTE = (
    f" {PIN} batch-selection checklist, Workspace/Refused/In-project pills, "
    "truncated warning banner, plain empty-scan message, Add N repositories batch flow "
    "with TrustDialog &amp; partial-failure retry verified in "
    "web/src/features/repos/Scan.test.tsx, scanModel.test.ts, "
    "RepositoriesSection.test.tsx, and web/e2e/real/multi-repo-scan.spec.ts."
)

NEW_P = (
    "<p>Beta (jsdom and real-browser E2E tested; app #2956, merge fec97be96, Fixes #2929):"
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
        print("Pass 518: already applied (0 changes)")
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
    print(f"Pass 518 applied: {size_bytes} bytes, {len(ids)} sections")


if __name__ == "__main__":
    main()
