#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 502: cite app #2948 (merge 025032801, M23 stop sentences real E2E) on
needs-one-source-inbox and needs-one-source-cleared, and record Planned Designer
specs for proof-pr, proof-verify, capacity-over, capacity-coverage-area, and
escape-detail-narrow in artifacts/crew-designs.html.
Idempotent; --dry-run."""
import html
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CD = os.path.join(ROOT, "artifacts", "crew-designs.html")
DRY = "--dry-run" in sys.argv

MAC_SPEC = "web/e2e/real/crew-needs-you-mac.spec.ts"
TRIPWIRE_SPEC = "crew-needs-you-tripwire.spec.ts"
RESTART_SPEC = "crew-restart-history.spec.ts"

PIN_INBOX = "Pass 502 (app #2948, merge 025032801, M23 stop sentences real E2E)."
PIN_CLEARED = "Pass 502 (app #2948, merge 025032801)."
PIN_SPEC = "Pass 502."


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


def append_pin(s, note):
    safe_note = html.escape(note, quote=False)
    return rep(s, '</p><div class="stage">', " " + safe_note + '</p><div class="stage">')


def edit_needs_one_source_inbox(s):
    note = (
        f"Real-service Playwright E2E against orbynd (app #2948, merge 025032801, {MAC_SPEC}) "
        "verifies 'a worker stopped for repeated check failure (repeated_failure) is one item "
        "across the board, review, dashboard, Inbox and sidebar, and Inbox dismissal clears all "
        "readers' and 'a task stopped by the lead (lead_stopped) stays out of Needs you and "
        f"renders its sentence on the Board Stopped rail', plus {TRIPWIRE_SPEC} and {RESTART_SPEC}. "
        f"{PIN_INBOX}"
    )
    return append_pin(s, note)


def edit_needs_one_source_cleared(s):
    s = re.sub(r"<h2>(.*?) \(Planned\)</h2>", r"<h2>\1</h2>", s, count=1)
    assert " (Planned)</h2>" not in s, "stale (Planned) left in needs-one-source-cleared"
    m = re.search(r"</h2><p>", s)
    assert m is not None, "missing </h2><p> in needs-one-source-cleared"
    if not s[m.end():].startswith("Beta"):
        s = rep(
            s,
            "</h2><p>",
            f"</h2><p>Beta (real-browser tested for Inbox dismissal; app #2948, merge 025032801, {MAC_SPEC}). ",
        )
    note = (
        f"Real-service Playwright E2E against orbynd (app #2948, merge 025032801, {MAC_SPEC}) "
        "verifies Inbox dismissal clears board, review, dashboard, Inbox, and sidebar readers "
        f"together. {PIN_CLEARED}"
    )
    return append_pin(s, note)


def edit_proof_pr(s):
    note = (
        "Designer spec: PR proof card summarises checks passed, reviewer lanes, commit short SHA, "
        "and local signature status (with proof-same-engine noting same-engine review plainly and "
        f"proof-none when no run made the PR). {PIN_SPEC}"
    )
    return append_pin(s, note)


def edit_proof_verify(s):
    note = (
        "Designer spec: Verify checks the run manifest digest via POST /api/crew/flow/runs/{id}/verify, "
        "displaying neutral green Verified on match, amber Stale (proof-stale) when HEAD moved, or red "
        f"Proof does not match (proof-failed-verify) on mismatch. {PIN_SPEC}"
    )
    return append_pin(s, note)


def edit_capacity_over(s):
    note = (
        "Designer spec: when concurrent crew slots or daily budget reach the cap, queued tasks pause "
        'with a neutral "Waiting for capacity" pill (capacity-paused-board / capacity-paused-card) and '
        f"resume automatically in FIFO order when capacity frees (capacity-resumed). {PIN_SPEC}"
    )
    return append_pin(s, note)


def edit_capacity_coverage_area(s):
    note = (
        "Designer spec: display per-area coverage ratio and gaps in a read-only table, stacking each "
        "area into a single-column card below 640 px (capacity-coverage-narrow-window / "
        f"capacity-coverage-narrow-panel) with zero horizontal scroll. {PIN_SPEC}"
    )
    return append_pin(s, note)


def edit_escape_detail_narrow(s):
    note = (
        "Designer spec: below 640 px stack escape metadata above timeline and repro check details "
        "using minmax(0, 1fr) with zero page-level horizontal scroll; tool-output code blocks "
        f"(escape-detail-tooling-narrow) scroll horizontally inside the code container only. {PIN_SPEC}"
    )
    return append_pin(s, note)


EDITS = [
    ("needs-one-source-inbox", edit_needs_one_source_inbox),
    ("needs-one-source-cleared", edit_needs_one_source_cleared),
    ("proof-pr", edit_proof_pr),
    ("proof-verify", edit_proof_verify),
    ("capacity-over", edit_capacity_over),
    ("capacity-coverage-area", edit_capacity_coverage_area),
    ("escape-detail-narrow", edit_escape_detail_narrow),
]


def main():
    t = open(CD, encoding="utf-8", newline="").read()

    if (
        t.count(PIN_INBOX) == 1
        and t.count(PIN_CLEARED) == 1
        and t.count(PIN_SPEC) == 5
    ):
        print("Pass 502: already applied (0 changes)")
        sys.exit(0)

    for fid, fn in EDITS:
        t = edit_doc(t, fid, fn)

    assert t.count(PIN_INBOX) == 1, t.count(PIN_INBOX)
    assert t.count(PIN_CLEARED) == 1, t.count(PIN_CLEARED)
    assert t.count(PIN_SPEC) == 5, t.count(PIN_SPEC)

    ids = re.findall(r'<section id="([^"]+)"', t)
    assert len(ids) == len(set(ids)), "duplicate ids"
    size_bytes = len(t.encode("utf-8"))
    assert size_bytes < 16_600_000, ("size guard", size_bytes)

    if DRY:
        print(f"dry run ok: {size_bytes} bytes, {len(ids)} sections")
        sys.exit(0)

    open(CD, "w", encoding="utf-8", newline="").write(t)
    print(f"Pass 502 applied: {size_bytes} bytes, {len(ids)} sections")


if __name__ == "__main__":
    main()
