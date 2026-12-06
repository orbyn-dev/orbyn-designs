#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 522: promote lessons-edit-saving from Planned to Beta in
artifacts/crew-designs.html (app commits f776455f3 & bdb5fd4c6,
web/src/features/crew/lessons/states.test.tsx).
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CD = os.path.join(ROOT, "artifacts", "crew-designs.html")
DRY = "--dry-run" in sys.argv

PIN_SPEC = (
    'Beta: built in the web and tested (app commits f776455f3 &amp; bdb5fd4c6, '
    'web/src/features/crew/lessons/states.test.tsx: "a lesson\'s edit save while it runs" '
    'asserts readOnly textarea, disabled "Saving…" button blocking duplicate PATCH, '
    '"Saving to this device.", and "Saved." on completion; Pass 522).'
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
    h2_before = re.search(r"<h2>.*?</h2>", o, re.S).group(0)
    assert " (Planned)</h2>" in h2_before, (i, "missing (Planned) heading", h2_before)
    expected_h2 = h2_before.replace(" (Planned)</h2>", "</h2>")
    stage_before = o.split('<div class="stage">', 1)[1]
    s = fn(o)
    h2_after = re.search(r"<h2>.*?</h2>", s, re.S).group(0)
    assert h2_after == expected_h2, (i, "heading mismatch", h2_after)
    stage_after = s.split('<div class="stage">', 1)[1]
    assert stage_after == stage_before, (i, "stage changed")
    assert bal(s) == 0, i
    return rep(t, o, s)


def edit_lessons_edit_saving(s):
    s = rep(
        s,
        "<h2>A lesson: saving the edit (Planned)</h2>",
        "<h2>A lesson: saving the edit</h2>",
    )
    s = rep(
        s,
        "Planned: built in the web, but no test asserts what this frame shows (read at origin/main ab1c3ba5f).",
        PIN_SPEC,
    )
    s = rep(
        s,
        "EditLesson in LessonCard.tsx draws this (the box is read-only, Cancel and Save are disabled, "
        "the hint reads “Saving to this device.”), but no test asserts the saving state: the edit tests "
        "assert the form before and the “Saved.” line after. So the frame stays Planned by this page’s "
        "rule; the small Planned pill on the title carries that.",
        "EditLesson in LessonCard.tsx draws this (the box is read-only, Cancel and Save are disabled, "
        "the hint reads “Saving to this device.”).",
    )
    s = rep(
        s,
        "Pass 169: stays Planned; the page’s stale Planned pill",
        "Pass 169: the page’s stale Planned pill",
    )
    return s


EDITS = [
    ("lessons-edit-saving", edit_lessons_edit_saving),
]


def main():
    t = open(CD, encoding="utf-8", newline="").read()

    if t.count(PIN_SPEC) == len(EDITS):
        print("Pass 522: already applied (0 changes)")
        sys.exit(0)

    for fid, fn in EDITS:
        t = edit_doc(t, fid, fn)

    assert t.count(PIN_SPEC) == len(EDITS), t.count(PIN_SPEC)
    assert "&amp;lt;" not in t and "&amp;gt;" not in t and "&amp;amp;" not in t, "double-escaped entity"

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
    print(f"Pass 522 applied: {size_bytes} bytes, {len(ids)} sections")


if __name__ == "__main__":
    main()
