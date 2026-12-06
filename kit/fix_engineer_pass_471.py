#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 471 (app origin/main fc2be4f0f; app #2886): label 21 Batch A details,
question-rich, tasklist, tools, acp and comment-pending frames on Page 1
(artifacts/engineer-designs.html) Beta with test citations and honest caveats.
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P1 = os.path.join(ROOT, "artifacts", "engineer-designs.html")
PIN = (
    "Pass 471 (app origin/main fc2be4f0f; Batch A details, question-rich, "
    "tasklist, tools, acp and comment-pending Beta, app #2886)."
)
DRY = "--dry-run" in sys.argv

DETAILS_FRAMES_TEST = "web/src/app/details.frames.test.tsx"
DETAILS_TEST = "web/src/app/details.test.tsx"
DIFF_PANEL_TEST = "web/src/features/panels/diff/DiffPanel.test.tsx"
PROVIDER_FRAMES_TEST = "web/src/features/settings/providers/ProviderFrames.test.tsx"
QUESTION_FRAMES_TEST = "web/src/features/thread/QuestionCard.frames.test.tsx"
TASKLIST_FRAMES_TEST = "web/src/features/thread/trail/TaskList.frames.test.tsx"
TOOLS_TAB_TEST = "web/src/features/tools/ToolsTab.test.tsx"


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


def edit_chipless_beta(s, prefix):
    s = rep(s, "</h2><p>", '<span class="sbb-label">Beta</span></h2><p>' + prefix)
    return append_pin(s)


FRAMES = [
    (
        "details-popover-loading",
        DETAILS_FRAMES_TEST,
        "details-popover-loading: keeps labels while loading, waits 400 ms before showing still bars on Pull requests and Local servers without holding up the other rows, and shows no bars when filled sooner",
        "Not asserted: real-service run, bar CSS/animation, pixels and colour (jsdom with fake timers).",
    ),
    (
        "details-popover-empty",
        DETAILS_FRAMES_TEST,
        "details-popover-empty: shows quiet empty words with no chevron for rows with nothing to show",
        "Not asserted: real-service run, computed styles, pixels and colour (jsdom).",
    ),
    (
        "details-popover-error",
        DETAILS_FRAMES_TEST,
        "details-popover-error: keeps the card title and loaded rows when reads fail, shows one error row with Try again, and restores the rows on retry",
        "Not asserted: real-service run, pixels and colour (jsdom).",
    ),
    (
        "details-popover-many-servers",
        DETAILS_FRAMES_TEST,
        "details-popover-many-servers: shows count, first three addresses and +N more, opens the full submenu, and hides Stop for servers outside this checkout",
        "Not asserted: real-service run, Open/Copy browser or clipboard side effects, pixels and colour (jsdom).",
    ),
    (
        "details-popover-tools-not-reported",
        DETAILS_FRAMES_TEST,
        "details-popover-tools-not-reported: shows Not reported by OpenCode on the row and Tools tab without an error, Couldn’t read on a failed reporting engine, and Shown once this engine has run before a run",
        "Not asserted: real-service run, pixels and colour (jsdom).",
    ),
    (
        "details-popover-narrow",
        DETAILS_FRAMES_TEST,
        "details-popover-narrow: keeps a popover with Branch tooltip at 640 px, becomes a bottom sheet with grabber below 600 px, and closes on drag-down, Escape, or outside press",
        "Not asserted: real-browser 640 px layout, right-edge anchoring or visual ellipsis truncation (jsdom css: false checks stylesheet rules via regex).",
    ),
    (
        "acp-details-popover",
        DETAILS_TEST,
        "acp-details-popover: shows the standard rows for an ACP agent thread with no protocol row and nothing in the thread header",
        "Not asserted: real-service run, pixels and colour (jsdom).",
    ),
    (
        "comment-pending",
        DIFF_PANEL_TEST,
        "comment-pending: a comment reads Sent with your next message until the message is sent, then Sent to the agent",
        "Not asserted: full App composer send or real-service run, pixels and colour (jsdom).",
    ),
    (
        "acp-label",
        PROVIDER_FRAMES_TEST,
        "acp-label: an ACP registry agent row in Settings › Providers shows its name, version and Ready with no ACP protocol label or row",
        "Not asserted: real-service run, pixels and colour (jsdom).",
    ),
    (
        "acp-detail",
        PROVIDER_FRAMES_TEST,
        "acp-detail: an ACP agent detail page shows its name, Version and Check for update with no protocol row",
        "Not asserted: real-service run, pixels and colour (jsdom).",
    ),
    (
        "question-rich-markdown",
        QUESTION_FRAMES_TEST,
        "question-rich-markdown: renders headings, emphasis, lists, quotes, tables, code, a strict inline Mermaid diagram, and code fallback for invalid Mermaid above the choices",
        "Not asserted: visual Mermaid SVG layout (jsdom stubs getBBox/getComputedTextLength), pixels and colour.",
    ),
    (
        "question-rich-image",
        QUESTION_FRAMES_TEST,
        "question-rich-image: resolves checkout images, opens the lightbox with zoom, Copy path, Copy image and Save, and shows Image unavailable on load error",
        "Not asserted: real image decode, clipboard clicks, pixels and colour (jsdom).",
    ),
    (
        "question-rich-remote",
        QUESTION_FRAMES_TEST,
        "question-rich-remote: renders remote images as links (falling back to Image) and honours the linkTarget setting without loading media",
        "Not asserted: real browser navigation or BrowserPanel mount, pixels and colour (jsdom).",
    ),
    (
        "question-rich-inert",
        QUESTION_FRAMES_TEST,
        "question-rich-inert: keeps raw HTML/SVG, outside/file paths, and no-thread paths as literal text and marks failed local loads unavailable",
        "Not asserted: real image requests, pixels and colour (jsdom).",
    ),
    (
        "question-rich-narrow",
        QUESTION_FRAMES_TEST,
        "question-rich-narrow: keeps the same rich card content at 640 px and pairs it with wrapping and diagram-scroll CSS rules (real 640 px layout needs a browser spec)",
        "Not asserted: real 640 px browser box layout or surrounding shell drawer (jsdom css: false checks stylesheet rules).",
    ),
    (
        "tasklist-row",
        TASKLIST_FRAMES_TEST,
        "tasklist-row: shows the prompt and a closed Updated plan · 2 of 5 done row with icon, chevron and no verification pill",
        "Synthetic AG-UI events in jsdom (live Claude run not observed); stage uses aria-label/.chev while app derives text from .tla+.tln and uses .tcv.",
    ),
    (
        "tasklist-expanded",
        TASKLIST_FRAMES_TEST,
        "tasklist-expanded: shows Updated plan · 5 of 5 done closed at first, then opens on click to 5 checked steps and 5 steps",
        "Synthetic AG-UI events in jsdom (live Claude run not observed); pixels and colour not asserted.",
    ),
    (
        "tasklist-failed",
        TASKLIST_FRAMES_TEST,
        "tasklist-failed: a failed TaskUpdate keeps the 2 of 5 done list intact and shows a failed TaskUpdate tool row with the engine reason",
        "Synthetic AG-UI events in jsdom; stage draws an inline .pa-sum card while app renders a failed ToolCallRow whose opened block holds the reason.",
    ),
    (
        "tasklist-none",
        TASKLIST_FRAMES_TEST,
        "tasklist-none: shows no Plan/Tasks row when no task tools run or when steps are empty, while keeping plan checklists for engines that emit them",
        "Synthetic AG-UI events in jsdom; stage draws “Working… no task list.” while app renders the Working status row with no Plan row.",
    ),
    (
        "tools-error",
        TOOLS_TAB_TEST,
        "tools-error: says why and keeps what was read last, dimmed with its time, when the check came back with an error",
        "Not asserted: real-service run, dimmed/red visual styling, pixels and colour (jsdom).",
    ),
    (
        "tools-not-reported",
        TOOLS_TAB_TEST,
        "tools-not-reported: says Not reported by the engine, in plain words with no error, for one that lists no tools",
        "Not asserted: real-service run, Open Skills click, pixels and colour (jsdom).",
    ),
]


def format_prefix(test_file, title, caveat):
    return f"Beta (jsdom-tested; app #2886, merge fc2be4f0f, {test_file}, ‘{title}’). {caveat} "


def main():
    t1 = open(P1, encoding="utf-8", newline="").read()

    if PIN in t1:
        print("Pass 471: already applied")
        sys.exit(0)

    for fid, test_file, title, caveat in FRAMES:
        prefix = format_prefix(test_file, title, caveat)
        t1 = edit_doc(t1, fid, lambda s, p=prefix: edit_chipless_beta(s, p))

    assert t1.count(PIN) == 21, t1.count(PIN)

    ids = re.findall(r'<section id="([^"]+)"', t1)
    assert len(ids) == len(set(ids)), "duplicate ids"
    size_bytes = len(t1.encode("utf-8"))
    assert size_bytes < 16_600_000, ("size guard", size_bytes)

    if DRY:
        print("dry run ok", size_bytes)
        sys.exit(0)

    open(P1, "w", encoding="utf-8", newline="").write(t1)
    print("Pass 471 applied", size_bytes)


if __name__ == "__main__":
    main()
