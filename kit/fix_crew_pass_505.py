#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 505: record Planned Designer specs across the 10 remaining non-owner Crew
Planned cluster anchor frames in artifacts/crew-designs.html.
Idempotent; --dry-run."""
import html
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CD = os.path.join(ROOT, "artifacts", "crew-designs.html")
DRY = "--dry-run" in sys.argv

PIN_SPEC = "Pass 505."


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


SPECS = [
    (
        "backtest-settings",
        "Designer spec: backtest replays historical merges against configured review lanes behind an explicit "
        "opt-in token/cost budget cap; hitting the cap (backtest-over-budget) pauses cleanly with partial results "
        "rather than spending past budget, low/empty history shows plain muted notes, and tables stack below 640 px "
        f"(backtest-narrow-window / backtest-narrow-panel). {PIN_SPEC}",
    ),
    (
        "kc4-low-disk-task-row",
        "Designer spec: when free disk falls below threshold, pause new worktrees and show an amber inline low-disk "
        "row displaying remaining space in GB or MB (kc4-low-disk-task-row-mb) with a Clean up link to Maintenance, "
        f"stacking below 640 px (kc4-low-disk-task-row-narrow). {PIN_SPEC}",
    ),
    (
        "kc9-skill-proposal-skill-added",
        'Designer spec: when a lesson graduates into a skill, display a neutral "Added as skill" pill with a '
        "read-only link to the skill file and group added skills in a collapsible list on narrow widths "
        f"(kc9-skills-added-group-narrow). {PIN_SPEC}",
    ),
    (
        "background-budget-stopped",
        "Designer spec: when a scheduled background run hits its daily run or turn cap, stop cleanly with a muted "
        '"Daily budget reached" status and next-window timestamp (never an error alert); stack background cards '
        f"single-column in a 320 px panel (background-narrow-panel). {PIN_SPEC}",
    ),
    (
        "watch-flow",
        "Designer spec: link a failing watch directly to the Flow task it spawned, and label oscillating pass/fail "
        f'checks with a neutral amber "Flaky" pill (watch-flaky) without creating duplicate Needs you rows. {PIN_SPEC}',
    ),
    (
        "attention-inbox",
        "Designer spec: order inbox rows by risk tier then oldest first, and mask any secret values in previews "
        f'(attention-inbox-secret) with a neutral "Hidden value" note and no reveal control. {PIN_SPEC}',
    ),
    (
        "lanes-message",
        "Designer spec: sending a message from Swim Lanes posts to the target worker's bus (labelled \"next turn\" "
        'for ACP engines and "live" for Codex) and shows inline delivery status without leaving the Lanes view. '
        f"{PIN_SPEC}",
    ),
    (
        "worker-question-inbox-row",
        "Designer spec: a worker's crew_ask question renders in Needs you with worker role, question text, inline "
        f"reply input, and Submit button, delivering the answer directly to the paused crew_ask call. {PIN_SPEC}",
    ),
    (
        "report-add-check",
        'Designer spec: Task report offers an "Add check" action that saves a new persistent check definition after '
        f"a single confirmation dialog without re-running the closed task automatically. {PIN_SPEC}",
    ),
    (
        "pagecheck-narrow-window",
        "Designer spec: below 640 px, stack Preview, Accessibility, Performance, and Visual check cards in one "
        f"minmax(0, 1fr) column with any wide detail table scrolling horizontally inside its own card only. {PIN_SPEC}",
    ),
]


def main():
    t = open(CD, encoding="utf-8", newline="").read()

    if t.count(PIN_SPEC) == len(SPECS):
        print("Pass 505: already applied (0 changes)")
        sys.exit(0)

    for fid, note in SPECS:
        t = edit_doc(t, fid, lambda s, n=note: append_pin(s, n))

    assert t.count(PIN_SPEC) == len(SPECS), t.count(PIN_SPEC)

    ids = re.findall(r'<section id="([^"]+)"', t)
    assert len(ids) == len(set(ids)), "duplicate ids"
    all_ids = re.findall(r'<section\b[^>]*\bid="([^"]+)"', t)
    assert len(all_ids) == len(set(all_ids)), "duplicate section ids"
    size_bytes = len(t.encode("utf-8"))
    assert size_bytes < 16_600_000, ("size guard", size_bytes)

    if DRY:
        print(f"dry run ok: {size_bytes} bytes, {len(ids)} sections")
        sys.exit(0)

    open(CD, "w", encoding="utf-8", newline="").write(t)
    print(f"Pass 505 applied: {size_bytes} bytes, {len(ids)} sections")


if __name__ == "__main__":
    main()
