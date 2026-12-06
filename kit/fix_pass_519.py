#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 519: reconcile pr-detail-failed, pr-detail-checks, pr-detail-files,
and pr-detail-thread in artifacts/engineer-designs.html with shipped app PR #2957
(merge 43c2f3d4f, Fixes #2750, feat(pulls): wire PR screen actions).
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P1 = os.path.join(ROOT, "artifacts", "engineer-designs.html")
DRY = "--dry-run" in sys.argv

PIN = "Pass 519 (app #2957, merge 43c2f3d4f, Fixes #2750)"

TARGET_IDS = [
    "pr-detail-failed",
    "pr-detail-checks",
    "pr-detail-files",
    "pr-detail-thread",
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


def edit_doc(t, i, fn):
    o = sec(t, i)
    h2_before = re.search(r"<h2>.*?</h2>", o, re.S).group(0)
    assert '<span class="sbb-label">Beta</span>' in h2_before, (i, "missing Beta chip")
    stage_before = o.split('<div class="stage">', 1)[1]
    s = fn(o)
    h2_after = re.search(r"<h2>.*?</h2>", s, re.S).group(0)
    assert h2_before == h2_after, (i, "h2 changed")
    stage_after = s.split('<div class="stage">', 1)[1]
    assert stage_before == stage_after, (i, "stage changed")
    assert bal(s) == 0, i
    return rep(t, o, s)


def update_failed(s):
    tail = (
        f" {PIN}: View log, Re-run, and Fix in a thread are now wired and "
        "verified in web/src/features/pulls/detail/PullSummaryCards.test.tsx and "
        "web/e2e/real/pulls-actions.spec.ts (failing checks offer View log, "
        "Re-run, and Fix in a thread)."
    )
    return rep(s, '</p><div class="stage">', f'{tail}</p><div class="stage">')


def update_checks(s):
    s = rep(
        s,
        "Planned: the check log pane and Re-run wait on an app PR "
        "(parity rows F (pull requests) and R12 (checks)).",
        "Planned: the inline check log pane waits on an app PR "
        "(parity rows F (pull requests) and R12 (checks)); Re-run shipped in app #2957.",
    )
    s = rep(
        s,
        "Planned: waits on an app PR: the log pane (with Copy log) and Re-run. "
        "Not for the beta: Fix in a thread.",
        "Built &amp; tested (app #2957, merge 43c2f3d4f, Fixes #2750): "
        "Re-run (disabled with tooltip when without a forge write token), View log, "
        "and Fix in a thread (pre-seeded thread without auto-sending; asks to install "
        "an engine when none is installed) are verified in PullSummaryCards.test.tsx "
        "and web/e2e/real/pulls-actions.spec.ts; only the inline log pane "
        f"(with Copy log) stays Planned. {PIN}.",
    )
    return s


def update_files(s):
    return rep(
        s,
        "Designer spec (#2750): Open the file opens the file in the workspace "
        "Editor tab for trusted checkouts (disabled with tooltip when untrusted or "
        "file deleted); View log opens the failing check run log drawer or host URL; "
        "Re-run calls the forge check re-run route after a single confirmation dialog "
        "(disabled with tooltip when no forge write token is available). Pass 494 (#2750).",
        "Built &amp; tested (app #2957, merge 43c2f3d4f, Fixes #2750): "
        "Open the file opens the file in the workspace explorer tab or thread file tab "
        "(passing repo_id for multi-repo pull requests; disabled with a tooltip when "
        "the file is deleted or the repository is untrusted), View log and Re-run are "
        "wired on checks, verified in web/src/features/pulls/detail/PullCode.test.tsx, "
        "PullSummaryCards.test.tsx, and web/e2e/real/pulls-actions.spec.ts "
        f"(Unified / Split switch stays Planned). {PIN}.",
    )


def update_thread(s):
    return rep(
        s,
        "Designer spec (#2750): Fix in a thread opens a new thread pre-seeded with "
        "the review comment and file/line context chip (without auto-sending); "
        "Archive thread collapses and archives a resolved review thread locally with "
        "an Undo toast. Pass 494 (#2750).",
        "Built &amp; tested (app #2957, merge 43c2f3d4f, Fixes #2750): "
        "Fix in a thread opens a pre-seeded thread without auto-sending "
        "(verified in PullSummaryCards.test.tsx), and Archive thread archives a "
        "linked thread with an Undo toast, updates the card and workspace, disables "
        "while running, and shows an error toast if archiving fails (verified in "
        "PullLinkedCards.test.tsx and web/e2e/real/pull-linked-cards.spec.ts). "
        f"{PIN}.",
    )


UPDATERS = {
    "pr-detail-failed": update_failed,
    "pr-detail-checks": update_checks,
    "pr-detail-files": update_files,
    "pr-detail-thread": update_thread,
}


def main():
    t1 = open(P1, encoding="utf-8", newline="").read()

    if t1.count(PIN) == len(TARGET_IDS):
        print("Pass 519: already applied (0 changes)")
        sys.exit(0)

    for sec_id in TARGET_IDS:
        t1 = edit_doc(t1, sec_id, UPDATERS[sec_id])

    assert t1.count(PIN) == len(TARGET_IDS), (PIN, t1.count(PIN))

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
    print(f"Pass 519 applied: {size_bytes} bytes, {len(ids)} sections")


if __name__ == "__main__":
    main()
