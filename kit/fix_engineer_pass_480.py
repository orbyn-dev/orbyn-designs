#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 480: update 5 frames (phone-panel-button, phone-panel-sheet,
english-undo, english-offline, english-signedout) in
artifacts/engineer-designs.html with real-browser / real-service Playwright E2E
citations from app #2919 (merge 4c0208cd4, web/e2e/real/panel-tabs.spec.ts
and web/e2e/real/terminal-input.spec.ts).
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P1 = os.path.join(ROOT, "artifacts", "engineer-designs.html")
DRY = "--dry-run" in sys.argv

SPEC_PANEL = "web/e2e/real/panel-tabs.spec.ts"
T_PANEL = "'a phone opens the panel as a sheet with no resize handle and no maximise'"

SPEC_TERM = "web/e2e/real/terminal-input.spec.ts"
T_UNDO = "'Plain English Undo within 10 seconds stops a started run and removes a queued prompt, restoring the input line'"
T_EDGE = "'an unreachable engine shows Try again and sends only on retry once reachable, and a signed-out engine shows Sign in'"

PIN_PANEL_BTN = "Pass 480 (app #2919, merge 4c0208cd4, real E2E for C31 phone toggle button)."
PIN_PANEL_SHEET = "Pass 480 (app #2919, merge 4c0208cd4, real E2E for C31 phone sheet return state)."
PIN_UNDO = "Pass 480 (app #2919, merge 4c0208cd4, real-service E2E for G16 Plain English Undo)."
PIN_OFFLINE = "Pass 480 (app #2919, merge 4c0208cd4, real-service E2E for G16 engine unreachable)."
PIN_SIGNEDOUT = "Pass 480 (app #2919, merge 4c0208cd4, real-service E2E for G16 engine signed out)."

PINS = [PIN_PANEL_BTN, PIN_PANEL_SHEET, PIN_UNDO, PIN_OFFLINE, PIN_SIGNEDOUT]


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


def append_pin(s, pin):
    return rep(s, '</p><div class="stage">', " " + pin + '</p><div class="stage">')


def edit_phone_panel_button(s):
    s = rep(
        s,
        "Also a real run: web/e2e/real/panel-tabs.spec.ts.",
        f"Real-browser Playwright E2E against orbynd (app #2919, merge 4c0208cd4, {SPEC_PANEL}, {T_PANEL}) "
        f"asserts the Layout group button order [\"Terminal\", \"Show side panel\", \"Thread menu\"], "
        f"data-panel-toggle non-null on Show side panel, and aria-pressed null before opening the sheet "
        f"and after both Close side panel and Back to thread.",
    )
    return append_pin(s, f"Not asserted: pixels, colours, motion. {PIN_PANEL_BTN}")


def edit_phone_panel_sheet(s):
    s = rep(
        s,
        "Also a real run: web/e2e/real/panel-tabs.spec.ts.",
        f"Real-browser Playwright E2E against orbynd (app #2919, merge 4c0208cd4, {SPEC_PANEL}, {T_PANEL}) "
        f"verifies that after both Close side panel and Back to thread the sheet closes, "
        f"Thread messages is visible, Show side panel is focused, and aria-pressed is null.",
    )
    return append_pin(s, f"Not asserted: pixels, colours, motion. {PIN_PANEL_SHEET}")


def edit_english_undo(s):
    citation = (
        f"Real-service Playwright E2E against orbynd and a real shell (app #2919, merge 4c0208cd4, {SPEC_TERM}): "
        f"{T_UNDO} verifies with fakeEngines: true (ORBYN_FAKE_HANG_ALL=1) that sending a question dispatches "
        f"POST /api/threads/{{id}}/runs (purpose: terminal_proposal) and shows .term-input-undo "
        f"(\"Sent to Claude Code as a prompt. Undo stops the run that started.\"), clicking Undo cancels the run "
        f"(POST /api/runs/{{id}}/cancel), toasts \"Stopped the run that started. Your text is back in the line.\", "
        f"and restores and focuses the input line; and sending while busy queues via POST /api/threads/{{id}}/queue "
        f"(\"Queued behind the current run. Undo takes it out of the queue.\") and clicking Undo deletes it "
        f"(DELETE /api/queue/{{id}}), toasts \"Took it out of the queue. Your text is back in the line.\", "
        f"restores and focuses the line, and keeps both prompts out of command rows and terminal scrollback "
        f"(note: Cmd+Z Undo shortcut remains jsdom-only in TerminalInput.english.test.tsx). "
        f"Not asserted: pixels, colours, motion. {PIN_UNDO}"
    )
    return append_pin(s, citation)


def edit_english_offline(s):
    citation = (
        f"Real-service Playwright E2E against orbynd and a real shell (app #2919, merge 4c0208cd4, {SPEC_TERM}): "
        f"{T_EDGE} verifies with a missing ORBYN_CLAUDE_BIN that .term-input-chip reads \"Not sent\", "
        f".term-input-note reads \"Claude Code can't be reached, so this was not sent. It is not run in the shell either.\" "
        f"with Try again, Enter keeps the input intact with active_run null, clicking Try again calls "
        f"POST /api/engines/refresh and toasts \"Claude Code still can't be reached.\" while down, and once the "
        f"binary exists (fake-engine stand-in), clicking Try again refreshes engines and sends "
        f"POST /api/threads/{{id}}/runs (purpose: terminal_proposal), clearing the line and showing .term-input-undo "
        f"\"Sent to Claude Code as a prompt.\" (note: clicking Run in the shell instead is not exercised by this real E2E). "
        f"Not asserted: pixels, colours, motion. {PIN_OFFLINE}"
    )
    return append_pin(s, citation)


def edit_english_signedout(s):
    citation = (
        f"Real-service Playwright E2E against orbynd and a real shell (app #2919, merge 4c0208cd4, {SPEC_TERM}): "
        f"{T_EDGE} verifies with an ORBYN_CODEX_BIN stand-in reporting Not logged in on login status that "
        f".term-input-chip reads \"Not sent\", .term-input-note reads \"Codex is not signed in, so this was not sent. "
        f"It is not run in the shell either.\" with Sign in, Enter keeps the input intact with active_run null, "
        f"and clicking Sign in toasts \"Copied the Codex sign-in command. Run it in a terminal.\" and copies "
        f"\"codex login\" to the clipboard while keeping the input and active_run null "
        f"(note: Run in the shell instead and real interactive sign-in are not exercised; stage illustrates Claude Code "
        f"while the real E2E exercises Codex). "
        f"Not asserted: pixels, colours, motion. {PIN_SIGNEDOUT}"
    )
    return append_pin(s, citation)


EDITS = [
    ("phone-panel-button", edit_phone_panel_button),
    ("phone-panel-sheet", edit_phone_panel_sheet),
    ("english-undo", edit_english_undo),
    ("english-offline", edit_english_offline),
    ("english-signedout", edit_english_signedout),
]


def main():
    t1 = open(P1, encoding="utf-8", newline="").read()

    if all(t1.count(pin) == 1 for pin in PINS):
        print("Pass 480: already applied")
        sys.exit(0)

    for fid, fn in EDITS:
        t1 = edit_doc(t1, fid, fn)

    for pin in PINS:
        assert t1.count(pin) == 1, (pin, t1.count(pin))

    ids = re.findall(r'<section id="([^"]+)"', t1)
    assert len(ids) == len(set(ids)), "duplicate ids"
    size_bytes = len(t1.encode("utf-8"))
    assert size_bytes < 16_600_000, ("size guard", size_bytes)

    if DRY:
        print("dry run ok", size_bytes)
        sys.exit(0)

    open(P1, "w", encoding="utf-8", newline="").write(t1)
    print("Pass 480 applied", size_bytes)


if __name__ == "__main__":
    main()
