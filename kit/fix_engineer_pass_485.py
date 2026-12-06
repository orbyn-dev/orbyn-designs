#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 485 (app #2916, merge b419baa09): update repo-choice-explorer in
artifacts/engineer-designs-2.html with real-service Playwright E2E and jsdom
multi-repo Explorer file-mutation test citations.
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P2 = os.path.join(ROOT, "artifacts", "engineer-designs-2.html")
PIN = "Pass 485 (app #2916, merge b419baa09, multi-repo Explorer real-service E2E and jsdom mutation tests)."
DRY = "--dry-run" in sys.argv

SPEC = "web/e2e/real/explorer-file-ops.spec.ts"
T_REAL = "'creates, renames, and deletes in both the primary repository (no repo_id) and a secondary repository (?repo_id=)'"

REPOS_TEST = "web/src/features/workspace/explorer/Explorer.repos.test.tsx"
T_REPOS_PRIMARY = "'mutates the primary repository with repo-relative paths and no repo_id'"
T_REPOS_SECONDARY = "'mutates a secondary repository with its repo_id and repo-relative paths'"
T_REPOS_UNTRUSTED = "'offers no file mutations on an untrusted secondary repository'"

OPS_TEST = "web/src/features/workspace/explorer/fileOpsModel.test.ts"
DRAG_TEST = "web/src/features/workspace/explorer/fileDragModel.test.ts"
T_DRAG_CROSS = "'refuses cross-repository and cross-worktree drops'"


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


def edit_repo_choice_explorer(s):
    assert '<h2>Left bar, Files: the Repository chip<span class="sbb-label">Beta</span></h2>' in s
    s = rep(s, "Beta (jsdom-tested;", "Beta (jsdom and real-browser tested;")
    citation = (
        f"Real-service Playwright E2E against orbynd (app #2916, merge b419baa09, {SPEC}, {T_REAL}) "
        f"verifies creating, F2-renaming, and deleting files in both the primary repository "
        f"(POST /api/threads/{{id}}/files/mutate with repo-relative paths and no repo_id) and after "
        f"switching the Repository chip to a trusted secondary repository (?repo_id= and repo-relative "
        f"paths), updating only that repository's worktree on disk; jsdom tests add {REPOS_TEST} "
        f"({T_REPOS_PRIMARY}, {T_REPOS_SECONDARY}, {T_REPOS_UNTRUSTED}), {OPS_TEST} "
        f"(repo-relative checkout paths, readRepoId routing, and null refusal on untrusted or "
        f"foreign-thread checkouts), and {DRAG_TEST} ({T_DRAG_CROSS}). "
        f"Not asserted: pixels, colours, motion. {PIN}"
    )
    return rep(s, '</p><div class="stage">', " " + citation + '</p><div class="stage">')


def main():
    t2 = open(P2, encoding="utf-8", newline="").read()

    if PIN in t2:
        print("Pass 485: already applied")
        sys.exit(0)

    t2 = edit_doc(t2, "repo-choice-explorer", edit_repo_choice_explorer)

    assert t2.count(PIN) == 1, t2.count(PIN)

    ids = re.findall(r'<section id="([^"]+)"', t2)
    assert len(ids) == len(set(ids)), "duplicate ids"
    size_bytes = len(t2.encode("utf-8"))
    assert size_bytes < 16_600_000, ("size guard", size_bytes)

    if DRY:
        print("dry run ok", size_bytes)
        sys.exit(0)

    open(P2, "w", encoding="utf-8", newline="").write(t2)
    print("Pass 485 applied", size_bytes)


if __name__ == "__main__":
    main()
