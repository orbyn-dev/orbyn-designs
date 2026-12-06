#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 468 (app origin/main 724a8dce5; app #2883): flip 7 per-repository pull requests
frames on Page 2 (artifacts/engineer-designs-2.html) from Planned to Beta with test
citations and honest caveats, preserving Pass 443 (design).
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P2 = os.path.join(ROOT, "artifacts", "engineer-designs-2.html")
PIN = "Pass 468 (app origin/main 724a8dce5; per-repository pull requests built, app #2883)."
DRY = "--dry-run" in sys.argv

OLD_PREFIX = (
    "<p>Planned: waits on an app PR (orbyn-engineering#2684 makes the pull request route "
    "repository-aware; the screen is orbyn-engineering#2735). Today the Pull requests page "
    "is keyed by project and has no repository choice. A project can have several "
    "repositories (Settings · Projects: several repositories), and a thread can span them. "
)
OLD_SUFFIX = (
    "Sample names, numbers and branches. Designer-worded: the Repository menu, its counts "
    "and every sentence in this frame, since no app code draws them yet.  "
    "Pass 443 (per-repository pull requests).</p><div class=\"stage\">"
)

REPOS_TEST = "web/src/features/pulls/list/PullsPage.repos.test.tsx"
DETAIL_TEST = "web/src/features/pulls/detail/PullDetail.test.tsx"
REAL_SPEC = "web/e2e/real/multi-repo-pulls.spec.ts"


class Bal(HTMLParser):
    V = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}

    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.st = []
        self.bad = 0

    def handle_starttag(self, tg, a):
        if tg not in self.V:
            self.st.append(tg)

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
    m = re.findall(r'<section id="%s">.*?</section>' % i, t, re.S)
    assert len(m) == 1, (i, len(m))
    return m[0]


def edit_doc(t, i, fn):
    o = sec(t, i)
    s = fn(o)
    assert bal(s) == 0, i
    return t.replace(o, s)


def flip_label(s):
    return rep(s, '<span class="sbb-label">Planned</span></h2>', '<span class="sbb-label">Beta</span></h2>')


def update_section(s, new_prefix, new_suffix, extra_drop=None):
    s = flip_label(s)
    s = rep(s, OLD_PREFIX, "<p>" + new_prefix + " ")
    if extra_drop is not None:
        s = rep(s, extra_drop, "")
    s = rep(s, OLD_SUFFIX, new_suffix + " Pass 443 (design). " + PIN + '</p><div class="stage">')
    return s


FRAMES = [
    (
        "pulls-repo-menu",
        (
            f"Beta (jsdom and real-browser tested; app #2883, merge 724a8dce5, {REPOS_TEST}, "
            "‘pulls-repo-menu & pulls-repo-one: shows Repository button only for multi-repo projects, "
            "lists counts, and scopes rows/sublines’, "
            "‘keeps same-numbered PRs in two repositories separate in details lookup and row actions’; "
            f"{REAL_SPEC}, "
            "‘the Pull requests screen filters a multi-repository project by Repository and opens the "
            "second repository's pull request with repository naming’)."
        ),
        (
            "Caveat: repoByProject is component-local state while PullsPage stays mounted "
            "(not persisted across reloads); sample names, numbers and branches."
        ),
        None,
    ),
    (
        "pulls-repo-one",
        (
            f"Beta (jsdom and real-browser tested; app #2883, merge 724a8dce5, {REPOS_TEST}, "
            "‘pulls-repo-menu & pulls-repo-one: shows Repository button only for multi-repo projects, "
            f"lists counts, and scopes rows/sublines’; {REAL_SPEC}, "
            "‘the Pull requests screen filters a multi-repository project by Repository and opens the "
            "second repository's pull request with repository naming’)."
        ),
        "Sample names, numbers and branches.",
        None,
    ),
    (
        "pulls-repo-many",
        (
            f"Beta (jsdom-tested; app #2883, merge 724a8dce5, {REPOS_TEST}, "
            "‘pulls-repo-many: adds search above a scrollable list from 7 repositories on, "
            "keeps All repositories first, and mutes 0 counts’)."
        ),
        (
            "Caveat: jsdom-only (no real-browser run with 7+ repos); layout, pixels and colour not asserted. "
            "Sample names, numbers and branches."
        ),
        None,
    ),
    (
        "pulls-repo-loading",
        (
            f"Beta (jsdom-tested; app #2883, merge 724a8dce5, {REPOS_TEST}, "
            "‘pulls-repo-loading: renders arrived repositories immediately beside skeletons for "
            "still-pending repositories’)."
        ),
        (
            "Caveat: jsdom-only; once the first repository responds, the page-bar status updates while "
            "remaining repositories show &lt;PullsSkeleton /&gt; immediately beneath arrived rows; "
            "pixels and colour not asserted. Sample names, numbers and branches."
        ),
        None,
    ),
    (
        "pulls-repo-empty",
        (
            f"Beta (jsdom-tested; app #2883, merge 724a8dce5, {REPOS_TEST}, "
            "‘pulls-repo-empty: renders the repository-named empty state and Git menu hint’)."
        ),
        "Caveat: jsdom-only; pixels and colour not asserted. Sample names, numbers and branches.",
        None,
    ),
    (
        "pulls-repo-read-failed",
        (
            f"Beta (jsdom-tested; app #2883, merge 724a8dce5, {REPOS_TEST}, "
            "‘pulls-repo-read-failed: isolates partial failure with banner, per-repo Retry, and "
            "Could not read in menu’)."
        ),
        (
            "Caveat: jsdom-only; the partial-failure banner shows under All repositories, whereas "
            "picking only the failing repository shows Can’t reach GitHub; pixels and colour not asserted. "
            "Sample names, numbers and branches."
        ),
        "The words are designer-worded. ",
    ),
    (
        "pull-detail-repo",
        (
            f"Beta (jsdom and real-browser tested; app #2883, merge 724a8dce5, {DETAIL_TEST}, "
            "‘pull-detail-repo: names the repository under the title, first in the status card, and in the "
            "merge/review note’, ‘reads its detail, files, checks, breakdown and linked threads from that "
            "repository’, ‘asks the batched details for that repository, not the project's own’; "
            f"{REAL_SPEC}, "
            "‘the Pull requests screen filters a multi-repository project by Repository and opens the "
            "second repository's pull request with repository naming’)."
        ),
        (
            "Stage difference: the stage mockup draws a Thread row inside .pull-status, while the built "
            "PullDetail.tsx places linked threads in LinkedThreadsCard directly below .pull-status. "
            "Sample names, numbers and branches."
        ),
        None,
    ),
]


def main():
    t2 = open(P2, encoding="utf-8", newline="").read()

    if PIN in t2:
        print("Pass 468: already applied")
        sys.exit(0)

    for fid, new_prefix, new_suffix, extra_drop in FRAMES:
        t2 = edit_doc(
            t2,
            fid,
            lambda s, np=new_prefix, ns=new_suffix, ed=extra_drop: update_section(s, np, ns, ed),
        )

    assert t2.count(PIN) == 7, t2.count(PIN)

    ids = re.findall(r'<section id="([^"]+)"', t2)
    assert len(ids) == len(set(ids)), "duplicate ids"
    size_bytes = len(t2.encode("utf-8"))
    assert size_bytes < 16_600_000, ("size guard", size_bytes)

    if DRY:
        print("dry run ok", size_bytes)
        sys.exit(0)

    open(P2, "w", encoding="utf-8", newline="").write(t2)
    print("Pass 468 applied", size_bytes)


if __name__ == "__main__":
    main()
