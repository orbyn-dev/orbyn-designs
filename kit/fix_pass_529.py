#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 529: reconcile pull-detail-repo in artifacts/engineer-designs-2.html
with shipped app PR #2966 (merge 8441ab623, Fixes #2885) per-repo viewed marks.
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P2 = os.path.join(ROOT, "artifacts", "engineer-designs-2.html")
DRY = "--dry-run" in sys.argv

TARGET_ID = "pull-detail-repo"
PIN = "Pass 529 (app #2966, merge 8441ab623, Fixes #2885)."

OLD_CLAUSE = (
    "Designer spec (#2885): key pull/merge request viewed-file marks across all forges "
    "(GitHub, GitLab, Forgejo, Azure DevOps) by (project_id, repo_id, number, path) "
    "(defaulting repo_id to the primary repository on single-repo threads), so two "
    "repositories in one project sharing a PR/MR number never collide on viewed "
    "checkboxes; legacy (project_id, number) marks migrate to the project's primary "
    "repo_id. Pass 496 (#2885).</p>"
)

NEW_CLAUSE = (
    "Built &amp; tested (app #2966, merge 8441ab623, Fixes #2885): pull/merge request "
    "viewed-file marks across all forges (GitHub, GitLab, Forgejo, Azure DevOps) are "
    "keyed per repository by (project_id, repo_id, number, path) with legacy "
    "(project_id, number) marks migrated to the project's primary repo_id so two "
    "repositories sharing a PR/MR number never collide on viewed checkboxes (verified "
    "in crates/orbyn-core/src/store/pull_viewed_repos_tests.rs, "
    "crates/orbyn-core/src/source_control/scm/tests.rs, "
    "crates/orbynd/tests/scm/pull_repo.rs, web/src/api/pulls.operations.test.ts, "
    "web/src/features/pulls/detail/PullCode.test.tsx, PullDetail.test.tsx, and "
    'web/e2e/real/multi-repo-pulls.spec.ts "non-GitHub pull requests keep viewed '
    f'marks per repository across reloads"). {PIN}</p>'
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
    h2_before = re.search(r"<h2>.*?</h2>", s, re.S).group(0)
    assert '<span class="sbb-label">Beta</span>' in h2_before, "missing Beta chip"
    stage_before = s.split('<div class="stage">', 1)[1]

    s = rep(s, OLD_CLAUSE, NEW_CLAUSE)

    h2_after = re.search(r"<h2>.*?</h2>", s, re.S).group(0)
    assert h2_before == h2_after, "h2 changed"
    stage_after = s.split('<div class="stage">', 1)[1]
    assert stage_before == stage_after, "stage changed"
    assert PIN in s, "missing PIN"
    assert "Designer spec (#2885):" not in s, "stale Designer spec"
    assert "Pass 496 (#2885)" not in s, "stale Pass 496"
    assert "&amp;lt;" not in s and "&amp;gt;" not in s and "&amp;amp;" not in s, "double-escaped entity"
    return s


def main():
    t2 = open(P2, encoding="utf-8", newline="").read()

    if PIN in t2:
        print("Pass 529: already applied (0 changes)")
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
    print(f"Pass 529 applied: {size_bytes} bytes, {len(ids)} sections")


if __name__ == "__main__":
    main()
