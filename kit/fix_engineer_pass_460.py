#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 460: label 18 verified chipless built frames on Page 1 as Beta (pulls, panels,
editor, explorer, layouts) and refresh preview-more-menu with app #2858 real-spec citation.
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P1 = os.path.join(ROOT, "artifacts", "engineer-designs.html")
PIN = "Pass 460 (app origin/main 36b1efe77; pulls, panels, explorer, layouts Beta labels and #2858 real spec)."
DRY = "--dry-run" in sys.argv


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


def mark_beta(s, prefix, p_open="</h2><p>"):
    p_tag = p_open[len("</h2>"):]
    s = rep(s, p_open, '<span class="sbb-label">Beta</span></h2>' + p_tag + prefix + " ")
    return rep(s, '</p><div class="stage">', " " + PIN + '</p><div class="stage">')


t = open(P1, encoding="utf-8", newline="").read()
if PIN in t:
    print("Pass 460: already applied")
    sys.exit(0)

FRAMES = [
    (
        "pr-phone-list",
        "Beta (jsdom-tested; web/src/features/pulls/list/PullsCells.test.tsx, "
        "‘pr-phone-list, pr-list-narrow-580: carries the checks word, the neutral Changes requested label and the amber Review asked marker’). "
        "Not asserted: phone layout geometry, pixels and colour (jsdom).",
        "</h2><p>",
    ),
    (
        "pr-review-open",
        "Beta (jsdom-tested; web/src/features/pulls/detail/PullDetail.test.tsx, "
        "‘pr-review-open, pr-review-filled: opens a card under the merge row, and sends only once there is a note’). "
        "Not asserted: real-service run, pixels and colour (jsdom).",
        "</h2><p>",
    ),
    (
        "pr-review-filled",
        "Beta (jsdom-tested; web/src/features/pulls/detail/PullDetail.test.tsx, "
        "‘pr-review-open, pr-review-filled: opens a card under the merge row, and sends only once there is a note’). "
        "Not asserted: real-service run, pixels and colour (jsdom).",
        "</h2><p>",
    ),
    (
        "pr-tb-author",
        "Beta (jsdom-tested; web/src/features/pulls/list/PullsToolbar.test.tsx, "
        "‘pr-tb-author, pr-tb-author-none: says who matches, or that no one does, under the Author search’). "
        "Not asserted: real-service run, pixels and colour (jsdom).",
        "</h2><p>",
    ),
    (
        "pr-tb-author-none",
        "Beta (jsdom-tested; web/src/features/pulls/list/PullsToolbar.test.tsx, "
        "‘pr-tb-author, pr-tb-author-none: says who matches, or that no one does, under the Author search’). "
        "Not asserted: real-service run, pixels and colour (jsdom).",
        "</h2><p>",
    ),
    (
        "pull-detail",
        "Beta (jsdom-tested; web/src/features/pulls/detail/PullDetail.frames.test.tsx, "
        "‘pull-detail: the pull request opens as a page with five tabs, a side column of status, the checks and Merge, and Merge waits while checks run’). "
        "Not asserted: real-service run, pixels and colour (jsdom).",
        "</h2><p>",
    ),
    (
        "conn-service-down-files",
        "Beta (jsdom-tested; web/src/features/panels/PanelHost.tabs.test.tsx, "
        "‘conn-service-down-files, conn-service-down-activity, conn-service-down-side: tells each tab what is waiting while the service is away, and leaves the Browser usable’). "
        "Not asserted: real-service run, pixels and colour (jsdom).",
        "</h2><p>",
    ),
    (
        "conn-service-down-activity",
        "Beta (jsdom-tested; web/src/features/panels/PanelHost.tabs.test.tsx, "
        "‘conn-service-down-files, conn-service-down-activity, conn-service-down-side: tells each tab what is waiting while the service is away, and leaves the Browser usable’). "
        "Not asserted: real-service run, pixels and colour (jsdom).",
        "</h2><p>",
    ),
    (
        "conn-service-down-side",
        "Beta (jsdom-tested; web/src/features/panels/PanelHost.tabs.test.tsx, "
        "‘conn-service-down-files, conn-service-down-activity, conn-service-down-side: tells each tab what is waiting while the service is away, and leaves the Browser usable’). "
        "Not asserted: real-service run, pixels and colour (jsdom).",
        "</h2><p>",
    ),
    (
        "panel-tabs-overflow",
        "Beta (jsdom-tested; web/src/features/panels/PanelHost.tabs.test.tsx, "
        "‘panel-tabs-overflow: folds the last tabs into a ... menu that names them, and keeps the open tab visible’). "
        "Not asserted: real-service run, pixels and colour (jsdom).",
        '</h2><p class="ptabs-capacity-rule">',
    ),
    (
        "editor-unsaved",
        "Beta (jsdom-tested; web/src/features/panels/editor/FileEditor.test.tsx, "
        "‘x-files-edit, editor-unsaved: marks unsaved changes in the header and the status bar, and saves with the revision it started from’). "
        "Not asserted: real-service run, pixels and colour (jsdom).",
        "</h2><p>",
    ),
    (
        "editor-readonly",
        "Beta (jsdom-tested; web/src/features/workspace/explorer/Explorer.test.tsx, "
        "‘explorer-readonly-worktree, editor-readonly: reads another worktree's file read-only, with a way to start a thread there’). "
        "Not asserted: real-service run, pixels and colour (jsdom).",
        "</h2><p>",
    ),
    (
        "explorer-readonly-worktree",
        "Beta (jsdom-tested; web/src/features/workspace/explorer/Explorer.test.tsx, "
        "‘explorer-readonly-worktree, editor-readonly: reads another worktree's file read-only, with a way to start a thread there’). "
        "Not asserted: real-service run, pixels and colour (jsdom).",
        "</h2><p>",
    ),
    (
        "explorer-threads-files-pair",
        "Beta (jsdom-tested; web/src/features/workspace/explorer/Explorer.test.tsx, "
        "‘explorer-threads-files-pair, explorer-switch-narrow: switches between Threads and Files, remembers the choice, and shortens the switch to icons at the minimum width’). "
        "Not asserted: real-service run, narrow layout geometry, pixels and colour (jsdom).",
        "</h2><p>",
    ),
    (
        "explorer-switch-narrow",
        "Beta (jsdom-tested; web/src/features/workspace/explorer/Explorer.test.tsx, "
        "‘explorer-threads-files-pair, explorer-switch-narrow: switches between Threads and Files, remembers the choice, and shortens the switch to icons at the minimum width’). "
        "Not asserted: real-service run, narrow layout geometry, pixels and colour (jsdom).",
        "</h2><p>",
    ),
    (
        "layout-medium",
        "Beta (jsdom-tested; web/src/app/layouts.test.tsx, "
        "‘layout-medium, layout-medium-panel: keeps the sidebar docked from 900 to 1159 px and floats the panel over the thread’). "
        "Not asserted: real-browser viewport pixels and colour (jsdom).",
        "</h2><p>",
    ),
    (
        "layout-small",
        "Beta (jsdom-tested; web/src/app/layouts.test.tsx, "
        "‘layout-small, layout-small-sidebar: folds the sidebar into a drawer from 600 to 899 px, opened from the title bar over a scrim’). "
        "Not asserted: real-browser viewport pixels and colour (jsdom).",
        "</h2><p>",
    ),
    (
        "layout-minimum",
        "Beta (jsdom-tested; web/src/app/layouts.test.tsx, "
        "‘layout-minimum: at 720 px the thread keeps its title, Details, Terminal and Show side panel, the message box, with the sidebar folded away’). "
        "Not asserted: real-browser viewport pixels and colour (jsdom).",
        "</h2><p>",
    ),
]

for fid, prefix, p_open in FRAMES:
    t = edit_doc(t, fid, lambda s, p=prefix, po=p_open: mark_beta(s, p, po))

PREVIEW_EXTRA = (
    " Also real-browser tested (app #2858, merge 34c638d5e, web/e2e/real/preview-menu-over-frame.spec.ts, "
    "‘every item of the more menu is topmost at its centre while the live frame streams, and a real click on Zoom in reaches the service’, "
    "‘Open in separate window takes a real click over the streaming frame and the service accepts it’, "
    "‘in a plain browser, with no desktop shell, Open in separate window is disabled yet on top of the frame, and sends nothing’; "
    "headless browser on Linux box, no native desktop window). " + PIN
)
t = edit_doc(
    t,
    "preview-more-menu",
    lambda s: rep(s, '</p><div class="stage">', PREVIEW_EXTRA + '</p><div class="stage">'),
)

assert t.count(PIN) == len(FRAMES) + 1, (t.count(PIN), len(FRAMES) + 1)
ids = re.findall(r'<section id="([^"]+)"', t)
assert len(ids) == len(set(ids)), "duplicate ids"
assert len(t.encode("utf-8")) < 16.6e6, "page 1 size guard"

if DRY:
    print("dry run ok", len(t.encode("utf-8")))
    sys.exit(0)

open(P1, "w", encoding="utf-8", newline="").write(t)
print("Pass 460 applied", len(t.encode("utf-8")))
