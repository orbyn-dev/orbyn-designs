#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 488: promote 7 Batch F core surface frames to Beta in
artifacts/engineer-designs.html for app #2935 (merge 5508c298d,
test/frames-core-surfaces):
composer, find, terminal, usage-env-scanning, thread-background-stopped,
shell-sidebar-dragging, and toasts.
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P1 = os.path.join(ROOT, "artifacts", "engineer-designs.html")
DRY = "--dry-run" in sys.argv

APP_REF = "app #2935, merge 5508c298d"
PIN = f"Pass 488 ({APP_REF})."
EXPECTED_COUNT = 7


class Bal(HTMLParser):
    V = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}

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


def promote_beta(s, prefix, tail_marker='</p><div class="stage">'):
    s = rep(s, "</h2><p>", '<span class="sbb-label">Beta</span></h2><p>' + prefix)
    return rep(s, tail_marker, f" {PIN}{tail_marker}")


def edit_composer(s):
    prefix = (
        f"Beta (jsdom-tested; {APP_REF}, web/src/features/thread/composer/Composer.frames.test.tsx, "
        "\u2018composer: shows model and effort values as pills, attaches files as chips, "
        "offers @ mentions, and keeps Effort/Fast out of the model picker\u2019; "
        "built difference: when the composer bar is narrow (&lt; NARROW_BAR), the app folds controls "
        "into a \u201cComposer controls\u201d overflow menu rather than combining model and effort into "
        "a single \u201cSonnet 5.5 \u00b7 Medium\u201d pill). "
        "Not asserted: pixels, colours, rendered CSS layout/motion (jsdom-only; stubbed api); "
        "slash-command menu (covered by composer-menus) or multi-model send (Planned). "
    )
    return promote_beta(s, prefix)


def edit_find(s):
    prefix = (
        f"Beta (jsdom-tested; {APP_REF}, web/src/features/thread/Transcript.test.tsx, "
        "\u2018find: counts matches in rows that are not mounted and scrolls to each one\u2019, "
        "\u2018find: reports no matches for text that is nowhere in the thread\u2019, and "
        "\u2018find: marks your messages, failures and pending decisions on the minimap, "
        "and steps or closes find from the keyboard\u2019; "
        "built difference: \u201cRelated threads\u201d (threads touching the same files) is not built yet). "
        "Not asserted: pixels, colours, rendered CSS layout/motion (jsdom-only); "
        "\u2318F (chat.find) shortcut wiring in ThreadView, and unbuilt \u201cRelated threads\u201d. "
    )
    return promote_beta(s, prefix)


def edit_terminal(s):
    prefix = (
        f"Beta (jsdom-tested; {APP_REF}, web/src/features/panels/terminal/TerminalDrawerBody.test.tsx, "
        "\u2018terminal: names the first tab Terminal, shows a spinner on a running process tab, "
        "and switches into Watch only mode\u2019; "
        "note: CommandBlocks mounts alongside TerminalPanel in both interactive and Watch only modes, "
        "and clickable links/file paths plus ANSI colours in the raw terminal are tested in "
        "TerminalPanel.test.tsx). "
        "Not asserted: pixels, colours, rendered CSS layout/motion (jsdom-only; TerminalPanel is mocked "
        "in TerminalDrawerBody.test.tsx). "
    )
    return promote_beta(s, prefix)


def edit_usage_env_scanning(s):
    prefix = (
        f"Beta (jsdom-tested; {APP_REF}, web/src/features/usage/UsageScan.test.tsx, "
        "\u2018usage-env-scanning, usage-scan: asks how far the scan is only while a refresh is pending, "
        "and says files done of files total\u2019 and "
        "\u2018usage-env-scanning: dims figures only after the 400 ms wait while keeping old figures, "
        "and ignores replies for an older period\u2019; "
        "built difference: UsagePage dims figures via useWaited() using MOTION.wait (400 ms) rather than "
        "the 150 ms wait stated below). "
        "Not asserted: pixels, colours, rendered CSS layout/motion (jsdom-only; fake timers and stubbed API). "
    )
    return promote_beta(s, prefix)


def edit_thread_background_stopped(s):
    prefix = (
        f"Beta (jsdom-tested; {APP_REF}, web/src/features/thread/ThreadStates.test.tsx, "
        "\u2018thread-background-stopped: labels a stopped Claude or Codex subagent Subagent, "
        "a shell Shell and anything else Background task\u2019). "
        "Not asserted: pixels, colours, rendered CSS layout/motion (jsdom-only); "
        "single-line CSS ellipsis truncation on long descriptions and the surrounding shell/diff pane. "
    )
    return promote_beta(s, prefix)


def edit_shell_sidebar_dragging(s):
    prefix = (
        f"Beta (jsdom-tested; {APP_REF}, web/src/features/workspace/sidebar/Sidebar.frames.test.tsx, "
        "\u2018shell-sidebar-dragging: drags the rail with live preview clamped to 180\u2013420 px, "
        "commits on pointer release, double-clicks back to 224 px, and checks shell.css rail rules\u2019; "
        "built difference: the live width pill (.sbpill) drawn in this frame is not built yet). "
        "Not asserted: pixels, colours, rendered CSS layout/motion (jsdom-only; checks shell.css rail "
        "rules via regex and asserts .sbpill is absent). "
    )
    return promote_beta(s, prefix)


def edit_toasts(s):
    prefix = (
        f"Beta (jsdom-tested; {APP_REF}, web/src/product/ui/Toasts.test.tsx, "
        "\u2018toasts: leads a thread notice with a dot, finished/copied with icons, "
        "a failure with a red cross, and a plain toast with none\u2019, "
        "\u2018toasts: runs a toast's action and closes the toast\u2019, and "
        "\u2018toasts: keeps a busy toast with its spinner until the work ends\u2019). "
        "Not asserted: pixels, colours, rendered CSS layout/motion (jsdom-only); "
        "bottom-right viewport positioning, and the dialogs shown alongside toasts in this frame "
        "(covered by their own dialog tests). "
    )
    return promote_beta(s, prefix, tail_marker='</p><div class="app"')


EDITS = [
    ("composer", edit_composer),
    ("find", edit_find),
    ("terminal", edit_terminal),
    ("usage-env-scanning", edit_usage_env_scanning),
    ("thread-background-stopped", edit_thread_background_stopped),
    ("shell-sidebar-dragging", edit_shell_sidebar_dragging),
    ("toasts", edit_toasts),
]


def main():
    t1 = open(P1, encoding="utf-8", newline="").read()

    if t1.count(PIN) == EXPECTED_COUNT:
        print("Pass 488: already applied")
        sys.exit(0)

    for fid, fn in EDITS:
        t1 = edit_doc(t1, fid, fn)

    assert t1.count(PIN) == EXPECTED_COUNT, (PIN, t1.count(PIN))

    ids = re.findall(r'<section id="([^"]+)"', t1)
    assert len(ids) == len(set(ids)), "duplicate ids"
    size_bytes = len(t1.encode("utf-8"))
    assert size_bytes < 16_600_000, ("size guard", size_bytes)

    if DRY:
        print("dry run ok", size_bytes)
        sys.exit(0)

    open(P1, "w", encoding="utf-8", newline="").write(t1)
    print("Pass 488 applied", size_bytes)


if __name__ == "__main__":
    main()
