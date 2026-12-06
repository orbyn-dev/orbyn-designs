#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 520: reconcile lessons-card and lessons-from-correction in
artifacts/crew-designs.html with shipped app PR #2959 (merge 98ec1b0cd,
Fixes #2903).
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CD = os.path.join(ROOT, "artifacts", "crew-designs.html")
DRY = "--dry-run" in sys.argv

PIN_SPEC = "Pass 520 (app #2959, merge 98ec1b0cd, Fixes #2903)"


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
    assert "Planned" not in h2_before, (i, "unexpected Planned heading", h2_before)
    stage_before = o.split('<div class="stage">', 1)[1]
    s = fn(o)
    h2_after = re.search(r"<h2>.*?</h2>", s, re.S).group(0)
    assert h2_after == h2_before, (i, "heading changed", h2_after)
    stage_after = s.split('<div class="stage">', 1)[1]
    assert stage_after == stage_before, (i, "stage changed")
    assert bal(s) == 0, i
    return rep(t, o, s)


def edit_lessons_card(s):
    return rep(
        s,
        'Designer spec (#2903): when seen_count &gt; 1 within window_days (default 60), '
        'display "Seen on N tasks in 60 days" in muted metadata text under the lesson summary; '
        'omit the line when seen_count &lt;= 1. Pass 493 (#2903).',
        'Built &amp; tested (app #2959, merge 98ec1b0cd, Fixes #2903): when seen_count &gt; 1 '
        'within window_days (default 60), LessonCard renders muted "Seen on N tasks in 60 days" '
        'under the lesson summary and omits it when seen_count &lt;= 1 or absent '
        '(verified in web/src/features/crew/lessons/card.test.tsx, '
        'crates/orbynd/src/routes/crew_lessons_tests.rs, and '
        f'crates/orbyn-core/src/store/crew_lessons_tests.rs). {PIN_SPEC}.',
    )


def edit_lessons_from_correction(s):
    return rep(
        s,
        'Designer spec (#2903): represent the person correction source via correction_subtype '
        '("answer" | "override" | "finding_edit"), rendered as neutral muted metadata text '
        '("From your answer", "From your override", or "From your finding edit"), never an alert. '
        'Pass 493 (#2903).',
        'Built &amp; tested (app #2959, merge 98ec1b0cd, Fixes #2903): person correction source '
        'is carried via correction_subtype ("answer" | "override" | "finding_edit") and rendered '
        'as neutral muted metadata text ("From your answer", "From your override", or '
        '"From your finding edit"), never an alert (verified in '
        'web/src/features/crew/lessons/card.test.tsx and '
        f'crates/orbynd/src/routes/crew_lessons_tests.rs). {PIN_SPEC}.',
    )


EDITS = [
    ("lessons-card", edit_lessons_card),
    ("lessons-from-correction", edit_lessons_from_correction),
]


def main():
    t = open(CD, encoding="utf-8", newline="").read()

    if t.count(PIN_SPEC) == len(EDITS):
        print("Pass 520: already applied (0 changes)")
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
    print(f"Pass 520 applied: {size_bytes} bytes, {len(ids)} sections")


if __name__ == "__main__":
    main()
