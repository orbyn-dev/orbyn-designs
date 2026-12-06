#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 495: record Designer specs/rulings for #2741 (crew-map, lanes-main),
#2743 (lane-add, lane-after-pass), #2744 (trust-crew-vs-solo), #2745
(oracle-settings), and #2748 (autonomy-promoted) in artifacts/crew-designs.html.
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CD = os.path.join(ROOT, "artifacts", "crew-designs.html")
DRY = "--dry-run" in sys.argv

PIN_2741 = "Pass 495 (#2741)."
PIN_2743 = "Pass 495 (#2743)."
PIN_2744 = "Pass 495 (#2744)."
PIN_2745 = "Pass 495 (#2745)."
PIN_2748 = "Pass 495 (#2748)."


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
    return rep(s, '</p><div class="stage">', " " + note + '</p><div class="stage">')


def edit_crew_map(s):
    note = (
        "Designer spec (#2741): when FlowNode.tokens ({ input, output, cached, unit }) is present, "
        "show the compact token count in the node footer and full breakdown in the details pane; when "
        'absent, show muted "Tokens not reported" (never 0). Render subagent rows indented under the '
        "worker when FlowNode.subagents is non-empty; ACP and unreported engines keep \"Subagents not "
        f'reported". {PIN_2741}'
    )
    return append_pin(s, note)


def edit_lanes_main(s):
    note = (
        'Designer spec (#2741): display optional FlowLane.level ("lead" | "worker" | "reviewer") as a '
        "muted pill beside the engine and model in the lane header; omit when absent (never invent a "
        f"level). {PIN_2741}"
    )
    return append_pin(s, note)


def edit_lane_add(s):
    note = (
        "Designer spec (#2743): Add reviewer submits POST /api/crew/flow/tasks/{id}/lanes ({ role, "
        "engine, tier }), validates a distinct engine when cross-engine review is enabled, shows inline "
        "error copy on 400/409 without closing the popover, and appends the new lane immediately on "
        f"201. {PIN_2743}"
    )
    return append_pin(s, note)


def edit_lane_after_pass(s):
    note = (
        "Designer spec (#2743): adding a reviewer after checks and prior review lanes passed reopens "
        "the Review stage without discarding earlier passed rounds or checks, starts only the new lane "
        f"against the current commit, and gates merge on the new lane's outcome. {PIN_2743}"
    )
    return append_pin(s, note)


def edit_trust_crew_vs_solo(s):
    note = (
        "Designer spec (#2744): solo baseline reads only recorded local non-crew merges (requiring at "
        'least 10 merges in the window); below 10 recorded solo merges, render neutral muted "Not '
        'enough solo history yet (N of 10)" and never invent or extrapolate a solo baseline. Rework rate '
        f'and reviewer finding precision each show "too few for a rate" below min_sample. {PIN_2744}'
    )
    return append_pin(s, note)


def edit_oracle_settings(s):
    note = (
        "Designer spec (#2745): independent oracle is an opt-in per-project check layer (default Off, "
        "requiring a second distinct engine or mutation/property runner). It runs read-only after "
        "author checks pass; surviving mutants or failures appear in oracle-report and block merge "
        "only when the area is on Full or On with oracle gating enabled; a missing runner shows "
        f'neutral "Oracle tool not installed" with a setup hint (never fails silently). {PIN_2745}'
    )
    return append_pin(s, note)


def edit_autonomy_promoted(s):
    note = (
        "Designer spec (#2748): under a Full ceiling, an area with 0 recorded merges starts at On "
        '(labelled "Started on On \u00b7 no record yet"), tracks consecutive clean merges (N of 10 in '
        "30 days with zero escapes, reverts, or requested changes), and promotes automatically to Full "
        f"on merge 10 (resetting the counter on any escape, revert, or requested change). {PIN_2748}"
    )
    return append_pin(s, note)


EDITS = [
    ("crew-map", edit_crew_map),
    ("lanes-main", edit_lanes_main),
    ("lane-add", edit_lane_add),
    ("lane-after-pass", edit_lane_after_pass),
    ("trust-crew-vs-solo", edit_trust_crew_vs_solo),
    ("oracle-settings", edit_oracle_settings),
    ("autonomy-promoted", edit_autonomy_promoted),
]


def main():
    t = open(CD, encoding="utf-8", newline="").read()

    if (
        t.count(PIN_2741) == 2
        and t.count(PIN_2743) == 2
        and t.count(PIN_2744) == 1
        and t.count(PIN_2745) == 1
        and t.count(PIN_2748) == 1
    ):
        print("Pass 495: already applied (0 changes)")
        sys.exit(0)

    for fid, fn in EDITS:
        t = edit_doc(t, fid, fn)

    assert t.count(PIN_2741) == 2, t.count(PIN_2741)
    assert t.count(PIN_2743) == 2, t.count(PIN_2743)
    assert t.count(PIN_2744) == 1, t.count(PIN_2744)
    assert t.count(PIN_2745) == 1, t.count(PIN_2745)
    assert t.count(PIN_2748) == 1, t.count(PIN_2748)

    ids = re.findall(r'<section id="([^"]+)"', t)
    assert len(ids) == len(set(ids)), "duplicate ids"
    size_bytes = len(t.encode("utf-8"))
    assert size_bytes < 16_600_000, ("size guard", size_bytes)

    if DRY:
        print(f"dry run ok: {size_bytes} bytes, {len(ids)} sections")
        sys.exit(0)

    open(CD, "w", encoding="utf-8", newline="").write(t)
    print(f"Pass 495 applied: {size_bytes} bytes, {len(ids)} sections")


if __name__ == "__main__":
    main()
