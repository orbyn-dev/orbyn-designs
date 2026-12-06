#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 493: clean up 2 stale (Planned) headings on already-Beta Crew frames
(dash-right-now-idle, guard-held-second-key) and record Designer specs/rulings
for #2742 (flow-artifact-pruned), #2893 (lane-finding, lane-security), and
#2903 (lessons-card, lessons-from-correction) in artifacts/crew-designs.html.
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CD = os.path.join(ROOT, "artifacts", "crew-designs.html")
DRY = "--dry-run" in sys.argv

PIN_HEADING = "Pass 493 (remove stale Planned suffix from Beta heading)."
PIN_2742 = "Pass 493 (#2742)."
PIN_2893 = "Pass 493 (#2893)."
PIN_2903 = "Pass 493 (#2903)."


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


def edit_dash_right_now_idle(s):
    s = rep(
        s,
        "<h2>Dashboard: Right now, idle (Planned)</h2>",
        "<h2>Dashboard: Right now, idle</h2>",
    )
    return append_pin(s, PIN_HEADING)


def edit_guard_held_second_key(s):
    s = rep(
        s,
        "<h2>Guard under Full: held for a second vendor (Planned)</h2>",
        "<h2>Guard under Full: held for a second vendor</h2>",
    )
    return append_pin(s, PIN_HEADING)


def edit_flow_artifact_pruned(s):
    note = (
        'Designer spec (#2742): default 30-day retention for captured check artifacts on closed tasks only '
        '(never prune artifacts of open/active tasks). To distinguish pruned from never-written, keep the '
        'artifact descriptor row with pruned_at (ISO-8601) and pruned_reason ("retention" | "manual") while '
        'deleting only the underlying blob bytes; UI renders neutral muted "Pruned after 30 days (not '
        'stored on this device)" when pruned_at is set, versus "No artifact captured" when no descriptor '
        f"exists. {PIN_2742}"
    )
    return append_pin(s, note)


def edit_lane_finding(s):
    note = (
        "Designer ruling (#2893): display the lane's own commit short SHA (7-char monospace, copyable) in "
        'the lane header, and offer "Mark as not a problem" as a secondary confirmation action '
        "(POST /api/crew/flow/findings/{id}/dismiss; asks once with optional 1-line reason, flips status to "
        f"Dismissed with muted badge, and stops blocking the gate). {PIN_2893}"
    )
    return append_pin(s, note)


def edit_lane_security(s):
    note = (
        "Designer ruling (#2893): display the author's worker branch (monospace, single-line ellipsis with "
        "tooltip) and clickable linked thread title (routing to #/threads/{thread_id}) in the Security lane "
        f"header metadata row. {PIN_2893}"
    )
    return append_pin(s, note)


def edit_lessons_card(s):
    note = (
        'Designer spec (#2903): when seen_count &gt; 1 within window_days (default 60), display "Seen on N '
        'tasks in 60 days" in muted metadata text under the lesson summary; omit the line when seen_count '
        f"&lt;= 1. {PIN_2903}"
    )
    return append_pin(s, note)


def edit_lessons_from_correction(s):
    note = (
        'Designer spec (#2903): represent the person correction source via correction_subtype ("answer" | '
        '"override" | "finding_edit"), rendered as neutral muted metadata text ("From your answer", "From '
        f'your override", or "From your finding edit"), never an alert. {PIN_2903}'
    )
    return append_pin(s, note)


EDITS = [
    ("dash-right-now-idle", edit_dash_right_now_idle),
    ("guard-held-second-key", edit_guard_held_second_key),
    ("flow-artifact-pruned", edit_flow_artifact_pruned),
    ("lane-finding", edit_lane_finding),
    ("lane-security", edit_lane_security),
    ("lessons-card", edit_lessons_card),
    ("lessons-from-correction", edit_lessons_from_correction),
]


def main():
    t = open(CD, encoding="utf-8", newline="").read()

    if (
        t.count(PIN_HEADING) == 2
        and t.count(PIN_2742) == 1
        and t.count(PIN_2893) == 2
        and t.count(PIN_2903) == 2
    ):
        print("Pass 493: already applied (0 changes)")
        sys.exit(0)

    for fid, fn in EDITS:
        t = edit_doc(t, fid, fn)

    assert t.count(PIN_HEADING) == 2, t.count(PIN_HEADING)
    assert t.count(PIN_2742) == 1, t.count(PIN_2742)
    assert t.count(PIN_2893) == 2, t.count(PIN_2893)
    assert t.count(PIN_2903) == 2, t.count(PIN_2903)

    assert "(Planned)" not in sec(t, "dash-right-now-idle"), "(Planned) left in dash-right-now-idle"
    assert "(Planned)" not in sec(t, "guard-held-second-key"), "(Planned) left in guard-held-second-key"

    ids = re.findall(r'<section id="([^"]+)"', t)
    assert len(ids) == len(set(ids)), "duplicate ids"
    size_bytes = len(t.encode("utf-8"))
    assert size_bytes < 16_600_000, ("size guard", size_bytes)

    if DRY:
        print(f"dry run ok: {size_bytes} bytes, {len(ids)} sections")
        sys.exit(0)

    open(CD, "w", encoding="utf-8", newline="").write(t)
    print(f"Pass 493 applied: {size_bytes} bytes, {len(ids)} sections")


if __name__ == "__main__":
    main()
