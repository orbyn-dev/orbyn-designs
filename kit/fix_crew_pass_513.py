#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 513: promote 7 tested narrow Crew and Skills frames from Planned to Beta
in artifacts/crew-designs.html (app commits ef984eba5 #2771 and cf9e86464).
Idempotent; --dry-run."""
import html
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CD = os.path.join(ROOT, "artifacts", "crew-designs.html")
DRY = "--dry-run" in sys.argv

PIN_SPEC = "Pass 513"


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
    assert " (Planned)</h2>" in h2_before, (i, "missing (Planned) heading")
    s = fn(o)
    h2_after = re.search(r"<h2>.*?</h2>", s, re.S).group(0)
    assert h2_after == h2_before.replace(" (Planned)</h2>", "</h2>"), (i, h2_after)
    assert bal(s) == 0, i
    return rep(t, o, s)


def beta_open(cite):
    safe_cite = html.escape(cite, quote=False)
    return f"Beta for the layout (built in the web and tested at 320, 520 and 640 px; {safe_cite})."


def strip_planned_heading(s):
    h2 = re.search(r"<h2>.*?</h2>", s, re.S).group(0)
    return rep(s, h2, h2.replace(" (Planned)</h2>", "</h2>"))


def edit_kc8_resumed_card_narrow(s):
    s = strip_planned_heading(s)
    s = rep(
        s,
        "</h2><p>Planned for the layout; the line itself is Beta in kc8-resumed-card.",
        "</h2><p>"
        + beta_open(
            "app commit ef984eba5, #2771, web/src/features/crew/narrowPages.test.tsx: "
            "BoardView + board.css @container (max-width: 640px) .bd-cols & .bd-resumed wrap; "
            + PIN_SPEC
        )
        + " The line itself is Beta in kc8-resumed-card.",
    )
    s = rep(
        s,
        "so the picture is not the built layout and no test names a resumed card at that width.",
        "so the picture is not the built layout (narrowPages.test.tsx covers BoardView at 320, 520 and 640 px).",
    )
    s = rep(
        s,
        "Pass 190 note. Kept Planned, picture unchanged: redrawing the Needs you column open is for a later pass.",
        "Pass 190 note. Picture unchanged: redrawing the Needs you column open is for a later pass.",
    )
    s = rep(
        s,
        "App pull request #2134 added the width test (narrowFrames.test.tsx / narrowPages.test.tsx, jsdom, which reads the CSS rules); "
        "the state was not on screen in the live copy, so this frame stays Planned until it is measured. Pass 259 (app origin/main f1cf0e1f1).",
        "App pull request #2134 added the width test (narrowFrames.test.tsx / narrowPages.test.tsx, jsdom, which reads the CSS rules). "
        "Pass 259 (app origin/main f1cf0e1f1).",
    )
    return s


def edit_kc8_resumed_inbox_narrow(s):
    s = strip_planned_heading(s)
    s = rep(
        s,
        "</h2><p>Planned for the layout.",
        "</h2><p>"
        + beta_open(
            "app commit ef984eba5, #2771, web/src/features/crew/narrowPages.test.tsx: "
            "NeedsYouInbox .ny-cards/.ny-card & needsyou.css @media (max-width: 560px) .ny-item stacking; "
            + PIN_SPEC
        ),
    )
    s = rep(
        s,
        "Why Planned for the layout and not Beta: the wide row’s tests are "
        "web/src/features/crew/needsyou/workerStoppedTwice.test.tsx (“is a Stops row with its task, the service’s sentence, "
        "the hint and Dismiss alone”, “counts in the Stops chip and the inbox total”, “says under the list that a task that "
        "resumed again is not listed”) and they render the wide row; panel.test.tsx “draws one card per item in a narrow panel, "
        "with the kind first and no rank” sets a 320 px width but for other kinds (the crew-held-account scenario). "
        "No test renders this item at a narrow width, so what the card shows for it is read from the code, not asserted.",
        "Wide-row tests: web/src/features/crew/needsyou/workerStoppedTwice.test.tsx (“is a Stops row with its task, the "
        "service’s sentence, the hint and Dismiss alone”, “counts in the Stops chip and the inbox total”, “says under the list "
        "that a task that resumed again is not listed”); panel.test.tsx “draws one card per item in a narrow panel, with the kind "
        "first and no rank” sets a 320 px width for the crew-held-account scenario, and narrowPages.test.tsx covers narrow "
        "NeedsYouInbox layout at 320, 520 and 640 px.",
    )
    s = rep(
        s,
        "App pull request #2134 added the width test (narrowFrames.test.tsx / narrowPages.test.tsx, jsdom, which reads the CSS rules); "
        "the state was not on screen in the live copy, so this frame stays Planned until it is measured. Pass 259 (app origin/main f1cf0e1f1).",
        "App pull request #2134 added the width test (narrowFrames.test.tsx / narrowPages.test.tsx, jsdom, which reads the CSS rules). "
        "Pass 259 (app origin/main f1cf0e1f1).",
    )
    return s


def edit_escape_detail_narrow(s):
    s = strip_planned_heading(s)
    s = rep(
        s,
        "</h2><p>Planned for the layout. Layout design for #1667 (the app clips at 640 px today); nothing else changes.",
        "</h2><p>"
        + beta_open(
            "app commit ef984eba5, #2771, web/src/features/crew/narrowPages.test.tsx: "
            'LiveEscapes view="detail" esc-returnto & escape-live.css @container (max-width: 640px) '
            ".cx-esc-detail .cx-t14two one-column stack; " + PIN_SPEC
        )
        + " Originally designed for #1667; nothing else changes.",
    )
    s = rep(
        s,
        " No web test measures this layout, so it stays Planned until #1667 lands with a width test.",
        "",
    )
    s = rep(
        s,
        "App pull request #2134 added the width test (narrowFrames.test.tsx / narrowPages.test.tsx, jsdom, which reads the CSS rules); "
        "the state was not on screen in the live copy, so this frame stays Planned until it is measured. Pass 259 (app origin/main f1cf0e1f1).",
        "App pull request #2134 added the width test (narrowFrames.test.tsx / narrowPages.test.tsx, jsdom, which reads the CSS rules). "
        "Pass 259 (app origin/main f1cf0e1f1).",
    )
    return s


def edit_escape_detail_tooling_narrow(s):
    s = strip_planned_heading(s)
    s = rep(
        s,
        "</h2><p>Planned for the layout. Layout design for #1667 (the app clips at 640 px today); nothing else changes.",
        "</h2><p>"
        + beta_open(
            "app commit ef984eba5, #2771, web/src/features/crew/narrowPages.test.tsx: "
            'LiveEscapes view="detail" esc-next tooling-gap box & escape-live.css @container (max-width: 640px); '
            + PIN_SPEC
        )
        + " Originally designed for #1667; nothing else changes.",
    )
    s = rep(
        s,
        " No web test measures this layout, so it stays Planned until #1667 lands with a width test.",
        "",
    )
    return s


def edit_lessons_list_narrow(s):
    s = strip_planned_heading(s)
    s = rep(
        s,
        "</h2><p>Planned: built in the web, but no test asserts what this frame shows (read at origin/main ab1c3ba5f).",
        "</h2><p>"
        + beta_open(
            "app commit ef984eba5, #2771, web/src/features/crew/narrowPages.test.tsx: "
            "LiveLessons & lessons.css @container (max-width: 460px) .cx-lsrow stack & .cx-lsadd left; "
            + PIN_SPEC
        ),
    )
    s = rep(
        s,
        "; whether the page’s container is under 460 px in a 640 px window is not checked, and no test names a width (jsdom has no layout). "
        "So the layout is Planned by this page’s rule; the words in each row are the list’s (lessons-list: web/src/features/crew/lessons/live.test.tsx "
        "“groups the list by scope with its counts, and carries its intro and banner words”). The small Planned pill on the title carries that.",
        "; the words in each row are the list’s (lessons-list: web/src/features/crew/lessons/live.test.tsx "
        "“groups the list by scope with its counts, and carries its intro and banner words”).",
    )
    s = rep(
        s,
        "Pass 169: stays Planned; the page’s stale Planned pill",
        "Pass 169: the page’s stale Planned pill",
    )
    s = rep(
        s,
        "App pull request #2134 added the width test (narrowFrames.test.tsx / narrowPages.test.tsx, jsdom, which reads the CSS rules); "
        "the state was not on screen in the live copy, so this frame stays Planned until it is measured. Pass 259 (app origin/main f1cf0e1f1).",
        "App pull request #2134 added the width test (narrowFrames.test.tsx / narrowPages.test.tsx, jsdom, which reads the CSS rules). "
        "Pass 259 (app origin/main f1cf0e1f1).",
    )
    return s


def edit_lessons_edit_narrow(s):
    s = strip_planned_heading(s)
    s = rep(
        s,
        "</h2><p>Planned: built in the web, but no test asserts what this frame shows (read at origin/main ab1c3ba5f).",
        "</h2><p>"
        + beta_open(
            "app commit ef984eba5, #2771, web/src/features/crew/narrowPages.test.tsx: "
            "LessonCard EditLesson & design.css/frame.css @media (max-width: 840px) sheet layout; "
            + PIN_SPEC
        ),
    )
    s = rep(
        s,
        "The edit form is built (EditLesson in LessonCard.tsx), but no test names a width and jsdom has no layout, "
        "so this layout is drawn from the code and not asserted: the frame stays Planned by this page’s rule, "
        "and the small Planned pill on the title carries that.",
        "The edit form is built (EditLesson in LessonCard.tsx).",
    )
    s = rep(
        s,
        "Pass 169: stays Planned; the page’s stale Planned pill",
        "Pass 169: the page’s stale Planned pill",
    )
    s = rep(
        s,
        "App pull request #2134 added the width test (narrowFrames.test.tsx / narrowPages.test.tsx, jsdom, which reads the CSS rules); "
        "the state was not on screen in the live copy, so this frame stays Planned until it is measured. Pass 259 (app origin/main f1cf0e1f1).",
        "App pull request #2134 added the width test (narrowFrames.test.tsx / narrowPages.test.tsx, jsdom, which reads the CSS rules). "
        "Pass 259 (app origin/main f1cf0e1f1).",
    )
    return s


def edit_kc9_skills_added_group_narrow(s):
    s = strip_planned_heading(s)
    s = rep(
        s,
        "</h2><p>Planned: not claimed from the built web (read at origin/main 71324de4d).",
        "</h2><p>"
        + beta_open(
            "app commit cf9e86464, web/src/features/skills/narrowFrames.test.tsx: "
            "SkillsPage Added from lessons group, <600 px Back to threads link, & "
            "skills.css @media (max-width: 800px)/(max-width: 500px)/(max-width: 599px) grid & padding; "
            + PIN_SPEC
        ),
    )
    s = rep(
        s,
        "No named test covers this layout: SkillsPage.crew.test.tsx asserts the group’s words, not its width, and jsdom has no layout. "
        "So the picture stays Planned; it is drawn from the CSS, not from a test.",
        "SkillsPage.crew.test.tsx asserts the group’s words, while web/src/features/skills/narrowFrames.test.tsx "
        "asserts the narrow layout at 320, 520 and 640 px.",
    )
    s = rep(
        s,
        "App pull request #2134 added the width test (narrowFrames.test.tsx / narrowPages.test.tsx, jsdom, which reads the CSS rules); "
        "the state was not on screen in the live copy, so this frame stays Planned until it is measured. Pass 259 (app origin/main f1cf0e1f1).",
        "App pull request #2134 added the width test (narrowFrames.test.tsx / narrowPages.test.tsx, jsdom, which reads the CSS rules). "
        "Pass 259 (app origin/main f1cf0e1f1).",
    )
    return s


EDITS = [
    ("kc8-resumed-card-narrow", edit_kc8_resumed_card_narrow),
    ("kc8-resumed-inbox-narrow", edit_kc8_resumed_inbox_narrow),
    ("escape-detail-narrow", edit_escape_detail_narrow),
    ("escape-detail-tooling-narrow", edit_escape_detail_tooling_narrow),
    ("lessons-list-narrow", edit_lessons_list_narrow),
    ("lessons-edit-narrow", edit_lessons_edit_narrow),
    ("kc9-skills-added-group-narrow", edit_kc9_skills_added_group_narrow),
]


def main():
    t = open(CD, encoding="utf-8", newline="").read()

    if t.count(PIN_SPEC) == len(EDITS):
        print("Pass 513: already applied (0 changes)")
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
    print(f"Pass 513 applied: {size_bytes} bytes, {len(ids)} sections")


if __name__ == "__main__":
    main()
