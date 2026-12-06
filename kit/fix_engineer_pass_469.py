#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 469 (app origin/main 706470c3d; app #2884): label 16 Batch B palette, credits,
linked PR and family frames on Page 1 (artifacts/engineer-designs.html) Beta with test
citations and honest caveats. Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P1 = os.path.join(ROOT, "artifacts", "engineer-designs.html")
PIN = "Pass 469 (app origin/main 706470c3d; Batch B palette, credits, linked PR and family Beta, app #2884)."
DRY = "--dry-run" in sys.argv

PALETTE_TEST = "web/src/features/workspace/palette/CommandPalette.frames.test.tsx"
MERGE_TEST = "web/src/features/pulls/detail/MergeDialog.frames.test.tsx"
PULL_DETAIL_TEST = "web/src/features/pulls/detail/PullDetail.frames.test.tsx"
FAMILY_TEST = "web/src/features/family/Family.test.tsx"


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


def append_pin(s):
    return rep(s, '</p><div class="stage">', " " + PIN + '</p><div class="stage">')


def edit_chipless_prepend(s, prefix):
    s = rep(s, "</h2><p>", '<span class="sbb-label">Beta</span></h2><p>' + prefix)
    return append_pin(s)


def edit_credits(s, prefix):
    s = rep(s, "</h2><p>Beta. ", '<span class="sbb-label">Beta</span></h2><p>' + prefix)
    return append_pin(s)


def edit_real_data_prepend(s, prefix):
    s = rep(s, '<span class="sbb-label">Real data</span></h2><p>', '<span class="sbb-label">Beta</span></h2><p>' + prefix)
    return append_pin(s)


PALETTE_FRAMES = [
    (
        "palette-prs-title",
        f"Beta (jsdom-tested; app #2884, merge 706470c3d, {PALETTE_TEST}, "
        "‘palette-prs-title: lists matching open pull requests after Threads and before Messages, "
        "ordered with word-start titles first and without showing project or branch’). "
        "Not asserted: real-service run, layout, pixels and colour (jsdom). ",
    ),
    (
        "palette-prs-project",
        f"Beta (jsdom-tested; app #2884, merge 706470c3d, {PALETTE_TEST}, "
        "‘palette-prs-project: finds pull requests and threads by project name without showing the project, "
        "and requires every typed word’). "
        "Not asserted: real-service run, layout, pixels and colour (jsdom). ",
    ),
    (
        "palette-prs-branch",
        f"Beta (jsdom-tested; app #2884, merge 706470c3d, {PALETTE_TEST}, "
        "‘palette-prs-branch: finds pull requests and threads by head branch without showing the branch in the row’). "
        "Not asserted: real-service run, layout, pixels and colour (jsdom). ",
    ),
    (
        "palette-prs-one-char",
        f"Beta (jsdom-tested; app #2884, merge 706470c3d, {PALETTE_TEST}, "
        "‘palette-prs-one-char: omits the Pull requests group, does not read pulls, and draws no hint on one typed character’). "
        "Not asserted: real-service run, layout, pixels and colour (jsdom). ",
    ),
    (
        "palette-prs-empty",
        f"Beta (jsdom-tested; app #2884, merge 706470c3d, {PALETTE_TEST}, "
        "‘palette-prs-empty: shows No results and keeps the footer when nothing matches, and draws a group only when it has rows’). "
        "Not asserted: real-service run, layout, pixels and colour (jsdom). ",
    ),
]

CREDITS_FRAMES = [
    (
        "shipped-merge-credits-chosen-on",
        f"Beta (jsdom-tested; app #2884, merge 706470c3d, {MERGE_TEST}, "
        "‘shipped-merge-credits-chosen-on: switching Remove agent credits on while the account setting is off "
        "updates the hint, sends true on merge, and leaves the setting unchanged’). "
        "Not asserted: real-service run, pixels and colour (jsdom). ",
    ),
    (
        "shipped-merge-credits-chosen-off",
        f"Beta (jsdom-tested; app #2884, merge 706470c3d, {MERGE_TEST}, "
        "‘shipped-merge-credits-chosen-off: switching Remove agent credits off while the account setting is on "
        "updates the hint, sends false on merge, and starts from the account setting next time’). "
        "Not asserted: real-service run, pixels and colour (jsdom). ",
    ),
    (
        "shipped-merge-credits-unknown",
        f"Beta (jsdom-tested; app #2884, merge 706470c3d, {MERGE_TEST}, "
        "‘shipped-merge-credits-unknown: when the account setting cannot be read, the switch starts off with only "
        "Follows your account setting., untouched Merge omits credits, and moving the switch sends the choice’). "
        "Not asserted: real-service run, pixels and colour (jsdom). ",
    ),
]

LINKED_PR_FRAMES = [
    (
        "t3gap-linked-pr-detail",
        f"Beta (jsdom-tested; app #2884, merge 706470c3d, {PULL_DETAIL_TEST}, "
        "‘t3gap-linked-pr-detail: shows Change breakdown and Linked threads on Summary with every kind, "
        "line counts and thread state, and clicking a row opens the thread’). "
        "Caveats: mocked pullsApi.* (not live orbynd); app draws coloured text only without the stage’s spinner/icon; "
        "pixels and colour not asserted (jsdom). ",
    ),
    (
        "t3gap-linked-pr-detail-none",
        f"Beta (jsdom-tested; app #2884, merge 706470c3d, {PULL_DETAIL_TEST}, "
        "‘t3gap-linked-pr-detail-none: says No thread is linked to this pull request when none is linked, "
        "while Change breakdown stays intact’). "
        "Caveats: mocked pullsApi.* (not live orbynd); pixels and colour not asserted (jsdom). ",
    ),
    (
        "t3gap-linked-pr-detail-loading",
        f"Beta (jsdom-tested; app #2884, merge 706470c3d, {PULL_DETAIL_TEST}, "
        "‘t3gap-linked-pr-detail-loading: keeps the Linked threads title and shows quiet static bars after 400 ms while loading’). "
        "Caveats: mocked pullsApi.* with fake timers (not live orbynd); pixels and colour not asserted (jsdom). ",
    ),
    (
        "t3gap-linked-pr-detail-error",
        f"Beta (jsdom-tested; app #2884, merge 706470c3d, {PULL_DETAIL_TEST}, "
        "‘t3gap-linked-pr-detail-error: each card fails on its own with Retry while the rest of the page stays’). "
        "Caveats: mocked pullsApi.* (not live orbynd); pixels and colour not asserted (jsdom). ",
    ),
    (
        "t3gap-linked-pr-phone",
        f"Beta (jsdom-tested; app #2884, merge 706470c3d, {PULL_DETAIL_TEST}, "
        "‘t3gap-linked-pr-phone: renders Change breakdown and Linked threads below the tabs for both linked and unlinked pull requests’). "
        "Caveats: mocked pullsApi.* (not live orbynd); jsdom with css: false checks DOM order only, "
        "not single-column CSS stacking or overflow. ",
    ),
]

FAMILY_FRAMES = [
    (
        "t3gap-family-header",
        f"Beta (jsdom-tested; app #2884, merge 706470c3d, {FAMILY_TEST}, "
        "‘t3gap-family-header: renders the relation line and Linked 4 chip for fork, side, subagent and root headers’). "
        "Caveats: mocked client.request (not live orbynd); stage draws “Linked to” where app draws “Side chat of”; "
        "pixels and colour not asserted (jsdom). ",
    ),
    (
        "t3gap-family-tree",
        f"Beta (jsdom-tested; app #2884, merge 706470c3d, {FAMILY_TEST}, "
        "‘t3gap-family-tree: opens the 5-member tree root-first with depths, archived members, engines and status, "
        "and a row opens that thread’). "
        "Caveats: mocked client.request (not live orbynd); stage pill reads “Linked” where app reads “Side chat”; "
        "pixels and colour not asserted (jsdom). ",
    ),
    (
        "t3gap-family-phone",
        f"Beta (jsdom-tested; app #2884, merge 706470c3d, {FAMILY_TEST}, "
        "‘t3gap-family-phone: on a phone renders the relation line and opens the family as a bottom sheet with Close and current-thread mark’). "
        "Caveats: mocked client.request (not live orbynd); stage heading reads “Linked threads · 5” where app reads "
        "“Linked threads · 5 in this family”; jsdom css: false does not measure bottom-sheet geometry. ",
    ),
]


def main():
    t1 = open(P1, encoding="utf-8", newline="").read()

    if PIN in t1:
        print("Pass 469: already applied")
        sys.exit(0)

    for fid, prefix in PALETTE_FRAMES:
        t1 = edit_doc(t1, fid, lambda s, p=prefix: edit_chipless_prepend(s, p))

    for fid, prefix in CREDITS_FRAMES:
        t1 = edit_doc(t1, fid, lambda s, p=prefix: edit_credits(s, p))

    for fid, prefix in LINKED_PR_FRAMES + FAMILY_FRAMES:
        t1 = edit_doc(t1, fid, lambda s, p=prefix: edit_real_data_prepend(s, p))

    assert t1.count(PIN) == 16, t1.count(PIN)

    ids = re.findall(r'<section id="([^"]+)"', t1)
    assert len(ids) == len(set(ids)), "duplicate ids"
    size_bytes = len(t1.encode("utf-8"))
    assert size_bytes < 16_600_000, ("size guard", size_bytes)

    if DRY:
        print("dry run ok", size_bytes)
        sys.exit(0)

    open(P1, "w", encoding="utf-8", newline="").write(t1)
    print("Pass 469 applied", size_bytes)


if __name__ == "__main__":
    main()
