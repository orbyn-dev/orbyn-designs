#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 555: reconcile 2 Page 1 frames in artifacts/engineer-designs.html
(x-browser-console, x-chat-suggest) with shipped orbyn-engineering#2994
(merge 7479b4766, Pass 508 read-only preview console drawer + chat suggestion
routing/accessibility). Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P1 = os.path.join(ROOT, "artifacts", "engineer-designs.html")
DRY = "--dry-run" in sys.argv

PIN = "Pass 555 (app #2994, merge 7479b4766)."

SPECS = {
    "x-browser-console": {
        "old_h2": '<h2>Browser: console open<span class="sbb-label">Planned</span></h2>',
        "new_h2": '<h2>Browser: console open<span class="sbb-label">Beta</span></h2>',
        "old_p": (
            "<p>Not for the beta: The console opens under the page. Errors are red, warnings stay "
            "ink, and a line can go to the agent. The Browser panel in the app has no console yet, "
            "so the console strip is Planned. Pass 372 (app origin/main 346b24852). Pass 374 (app "
            "origin/main 346b24852). Designer spec: Preview console drawer renders browser console "
            "errors, warnings, and logs read-only with level filter pills and a Clear button, "
            "keeping scroll contained inside the log pane. Pass 508.</p>"
        ),
        "new_p": (
            "<p>Beta (jsdom-tested + Rust preview tests; app #2994, merge 7479b4766): "
            "web/src/features/panels/browser/BrowserConsole.tsx, BrowserPanel.tsx, and "
            "BrowserConsole.css backed by crates/orbyn-core/src/browser/preview/console.rs, "
            "crates/orbyn-core/src/governance/computer/cdp.rs, "
            "crates/orbynd/src/routes/preview.rs (DELETE /api/threads/{id}/previews/{tab}/console), "
            "and crates/orbyn-contracts/src/preview.rs (PreviewConsoleEntry) implement the "
            "read-only preview console drawer under the page. Renders a toolbar error count badge "
            "(omitted when 0), level filter pills (All, Errors, Warnings, Info covering info and "
            "log entries), contained scroll inside the log pane (overscroll-behavior: contain and "
            "overflow-wrap: anywhere on narrow viewports), Copy, Clear console, and Send error to "
            "the agent (attaching the latest error as a composer chip without auto-sending). "
            "Verified in web/src/features/panels/browser/BrowserConsole.test.tsx: "
            "‘shows the error count badge, toggles the read-only console drawer, and filters by "
            "level’, ‘clears console logs via DELETE .../console and shows empty states’, "
            "‘copies filtered logs and sends the latest error to the thread composer without "
            "auto-sending’, and ‘omits the error badge when there are no errors and keeps scroll "
            "containment and narrow wrap CSS’; and in crates/orbynd/tests/preview.rs: "
            "‘preview_console_clear_returns_not_found_for_missing_tab_and_requires_auth’. Sample "
            "entries and counts in the mockup remain illustrative. Pass 372 (app origin/main "
            f"346b24852). Pass 374 (app origin/main 346b24852). Pass 508 shipped in {PIN}</p>"
        ),
        "stage_reps": [
            (
                '<span class="segx"><span class="on">All 5</span><span class="">Errors 1</span>'
                '<span class="">Warnings 1</span></span>'
                '<span class="st planned" style="margin-left:6px">Planned</span>',
                '<span class="segx"><span class="on">All 5</span><span class="">Errors 1</span>'
                '<span class="">Warnings 1</span></span>',
            ),
        ],
    },
    "x-chat-suggest": {
        "old_h2": '<h2>Empty thread, ready to start<span class="sbb-label">Planned</span></h2>',
        "new_h2": '<h2>Empty thread, ready to start<span class="sbb-label">Beta</span></h2>',
        "old_p": (
            "<p>Not for the beta: A thread in a fresh worktree before the first message. It says "
            "where the agent will work and offers starting points from the project. Pass 373 (app "
            "origin/main 346b24852). Designer spec: Plain English suggestion chip offers one-click "
            "routing to the engine versus keeping the line in the shell (Esc), never auto-sending "
            "a shell command to an engine without confirmation. Pass 508.</p>"
        ),
        "new_p": (
            "<p>Beta (jsdom-tested; app #2994, merge 7479b4766): "
            "web/src/features/panels/terminal/input/TerminalInput.tsx renders a plain-English "
            "suggestion chip offering one-click routing to the engine versus Keep in shell, never "
            "auto-sending a shell command to an engine without confirmation; and "
            "web/src/features/thread/composer/{Composer,ComposerField,MentionMenu}.tsx, "
            "composerKeys.ts, web/src/styles/composer.css, and web/src/styles/terminalInput.css "
            "implement accessible aria-controls / aria-expanded / aria-activedescendant "
            "suggestion listbox semantics (omitting DOM ids during MentionMenu close fades), "
            "loading / empty / error / NoSlashMatch states, Escape dismissal without clearing or "
            "sending the draft, and narrow scroll containment. Verified in "
            "web/src/features/panels/terminal/input/TerminalInput.english.test.tsx: "
            "‘x-chat-suggest: offers one-click routing on the plain English suggestion chip vs "
            "Keep in shell, never auto-sending a shell command’; and in "
            "web/src/features/thread/composer/ComposerSuggest.test.tsx (7 tests). Caveat: the "
            "empty-thread project starter prompts card shown in the illustrative mockup remains "
            "Planned (only suggestion accessibility and routing shipped in #2994). Pass 373 (app "
            f"origin/main 346b24852). Pass 508 shipped in {PIN}</p>"
        ),
        "stage_reps": [],
    },
}

TARGET_IDS = list(SPECS.keys())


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
    open_re = re.compile(r'<section\b[^>]*\bid="%s"[^>]*>' % re.escape(i))
    matches = list(open_re.finditer(t))
    assert len(matches) == 1, (i, len(matches))
    start = matches[0].start()
    depth = 0
    end = -1
    for tag in re.finditer(r"<(/?)section\b[^>]*>", t[start:], re.DOTALL):
        depth += -1 if tag.group(1) else 1
        if depth == 0:
            end = start + tag.end()
            break
    assert end > start, (i, "unclosed section")
    return t[start:end]


def edit_doc(t, i, spec):
    old_h2 = spec["old_h2"]
    new_h2 = spec["new_h2"]
    old_p = spec["old_p"]
    new_p = spec["new_p"]
    stage_reps = spec["stage_reps"]

    assert new_p.startswith("<p>") and new_p.endswith("</p>"), i
    inner = new_p[3:-4]
    assert "<" not in inner and ">" not in inner, (i, "raw angle bracket in prose")
    assert "&amp;lt;" not in inner and "&amp;gt;" not in inner and "&amp;amp;" not in inner, (
        i,
        "double-escaped entity",
    )
    assert not re.search(r"&(?!(?:lt|gt|amp|quot|apos|#\d+|#x[0-9a-fA-F]+);)", inner), (
        i,
        "bare ampersand in prose",
    )

    o = sec(t, i)
    h2_before = re.search(r"<h2>.*?</h2>", o, re.DOTALL).group(0)
    assert h2_before == old_h2, (i, "unexpected h2_before", h2_before)
    stage_before = o.split('<div class="stage">', 1)[1]

    s = o
    if old_h2 != new_h2:
        s = rep(s, old_h2, new_h2)
    s = rep(s, old_p, new_p)
    for a, b in stage_reps:
        s = rep(s, a, b)

    h2_after = re.search(r"<h2>.*?</h2>", s, re.DOTALL).group(0)
    assert h2_after == new_h2, (i, "unexpected h2_after", h2_after)
    stage_after = s.split('<div class="stage">', 1)[1]
    if not stage_reps:
        assert stage_before == stage_after, (i, "stage changed unexpectedly")
    else:
        assert stage_before != stage_after, (i, "stage should have changed")
    assert PIN in s, (i, "missing PIN")
    sec_bal = bal(s)
    assert sec_bal == 0, (i, "section tag imbalance", sec_bal)
    return rep(t, o, s)


def main():
    t1 = open(P1, encoding="utf-8", newline="").read()

    if t1.count(PIN) == len(TARGET_IDS):
        print("Pass 555: already applied (0 changes)")
        sys.exit(0)

    for sec_id in TARGET_IDS:
        t1 = edit_doc(t1, sec_id, SPECS[sec_id])

    assert t1.count(PIN) == len(TARGET_IDS), (PIN, t1.count(PIN))
    assert "&amp;lt;" not in t1 and "&amp;gt;" not in t1 and "&amp;amp;" not in t1, (
        "double-escaped entity"
    )

    ids = re.findall(r'<section id="([^"]+)"', t1)
    assert len(ids) == len(set(ids)), "duplicate ids"
    all_ids = re.findall(r'<section\b[^>]*\bid="([^"]+)"', t1)
    assert len(all_ids) == len(set(all_ids)), "duplicate section ids"
    assert len(ids) == 1761 and len(all_ids) == 1761, (len(ids), len(all_ids))

    sec_bals = {i: bal(sec(t1, i)) for i in TARGET_IDS}
    assert all(v == 0 for v in sec_bals.values()), sec_bals
    doc_bal = bal(t1)
    assert doc_bal == 0, ("document tag imbalance", doc_bal)

    size_bytes = len(t1.encode("utf-8"))
    assert size_bytes < 16_600_000, ("size guard", size_bytes)

    if DRY:
        print(
            f"dry run ok: {size_bytes} bytes, unique_ids={len(ids)}, doc_bal={doc_bal}, sec_bals={sec_bals}"
        )
        sys.exit(0)

    open(P1, "w", encoding="utf-8", newline="").write(t1)
    print(
        f"Pass 555 applied: {size_bytes} bytes, unique_ids={len(ids)}, doc_bal={doc_bal}, sec_bals={sec_bals}"
    )


if __name__ == "__main__":
    main()
