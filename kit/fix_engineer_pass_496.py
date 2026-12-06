#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 496: record Designer spec (#2885) in artifacts/engineer-designs-2.html
(pull-detail-repo) for multi-repo per-repository viewed-file marks across all
forges.
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P2 = os.path.join(ROOT, "artifacts", "engineer-designs-2.html")
DRY = "--dry-run" in sys.argv

PIN = "Pass 496 (#2885)."
SPEC = (
    " Designer spec (#2885): key pull/merge request viewed-file marks across "
    "all forges (GitHub, GitLab, Forgejo, Azure DevOps) by "
    "(project_id, repo_id, number, path) (defaulting repo_id to the primary "
    "repository on single-repo threads), so two repositories in one project "
    "sharing a PR/MR number never collide on viewed checkboxes; legacy "
    "(project_id, number) marks migrate to the project's primary repo_id. "
    f"{PIN}"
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


def edit_pull_detail_repo(s):
    assert '<h2>Pull request: its repository named<span class="sbb-label">Beta</span></h2>' in s
    return rep(s, '</p><div class="stage">', f'{SPEC}</p><div class="stage">')


def main():
    t2 = open(P2, encoding="utf-8", newline="").read()

    if PIN in t2:
        print("Pass 496: already applied")
        sys.exit(0)

    t2 = edit_doc(t2, "pull-detail-repo", edit_pull_detail_repo)

    assert t2.count(PIN) == 1, (PIN, t2.count(PIN))

    ids = re.findall(r'<section id="([^"]+)"', t2)
    assert len(ids) == len(set(ids)), "duplicate ids"
    size_bytes = len(t2.encode("utf-8"))
    assert size_bytes < 16_600_000, ("size guard", size_bytes)

    if DRY:
        print("dry run ok", size_bytes)
        sys.exit(0)

    open(P2, "w", encoding="utf-8", newline="").write(t2)
    print("Pass 496 applied", size_bytes)


if __name__ == "__main__":
    main()
