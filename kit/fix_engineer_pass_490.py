#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 490: promote 13 Batch D diff and editor frames to Beta in
artifacts/engineer-designs.html for app #2938 (merge 408e7df1a,
test/frames-diff-editor):
hunk-actions, hunk-revert-confirm, hunk-reverted, hunk-edit,
hunk-edit-error, hunk-revert-error, hunk-select, hunk-send-chip,
hunk-narrow, comment-hover, comment-select, details-popover, and
editor-narrow.
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P1 = os.path.join(ROOT, "artifacts", "engineer-designs.html")
DRY = "--dry-run" in sys.argv

APP_REF = "app #2938, merge 408e7df1a"
PIN = f"Pass 490 ({APP_REF})."
EXPECTED_COUNT = 13

HUNKS_TEST = "web/src/features/panels/diff/DiffPanel.hunks.test.tsx"
DIFF_TEST = "web/src/features/panels/diff/DiffPanel.test.tsx"
DETAILS_TEST = "web/src/app/details.frames.test.tsx"
EDITOR_TEST = "web/src/features/panels/editor/FileEditor.test.tsx"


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


def promote_beta(s, prefix, suffix):
    s = rep(s, "</h2><p>", '<span class="sbb-label">Beta</span></h2><p>' + prefix)
    return rep(s, '</p><div class="stage">', f' {suffix} {PIN}</p><div class="stage">')


def edit_hunk_actions(s):
    prefix = (
        f"Beta (jsdom-tested; {APP_REF}, {HUNKS_TEST}, "
        "\u2018hunk-actions: a hunk's header offers Revert hunk and Copy hunk and its added lines a pencil; "
        "a removed line has none\u2019 and "
        "\u2018hunk-actions: offers neither outside the Working tree scope\u2019 \u2014 "
        "verifies Revert hunk, Copy hunk (writing HUNK.trimEnd() to clipboard and raising the "
        "\u201cHunk copied\u201d toast), four Edit this line buttons on added/context lines with none on .l.del, "
        "and none of these controls in Thread scope). "
    )
    suffix = "Not asserted: pixels, colours, rendered CSS layout/motion (jsdom-only; stubbed clipboard and api)."
    return promote_beta(s, prefix, suffix)


def edit_hunk_revert_confirm(s):
    prefix = (
        f"Beta (jsdom-tested; {APP_REF}, {HUNKS_TEST}, "
        "\u2018hunk-revert-confirm: asks once in words that name the lines, with Cancel the default, "
        "danger tone on Revert hunk, and Esc cancels\u2019 and "
        "\u2018hunk-revert-confirm: a one-line hunk reads Line 15 goes back, in the same dialog\u2019 \u2014 "
        "verifies the \u201cRevert this hunk?\u201d dialog copy for multi-line and one-line hunks, "
        "focused Cancel default, .btn-danger on Revert hunk, and native cancel event dismissal without saving). "
    )
    suffix = "Not asserted: pixels, colours, rendered CSS layout/motion (jsdom-only; danger tone checked via .btn-danger class)."
    return promote_beta(s, prefix, suffix)


def edit_hunk_reverted(s):
    prefix = (
        f"Beta (jsdom-tested; {APP_REF}, {HUNKS_TEST}, "
        "\u2018hunk-reverted: reverting writes the hunk back through the file route at the revision read, "
        "refreshes the diff, and offers Undo for 10 seconds\u2019 and "
        "\u2018hunk-reverted: the undo message counts down and goes away after 10 seconds\u2019 \u2014 "
        "verifies saving the reverted content at base_revision r1, diff refresh, role=\"status\" toast "
        "\u201cHunk reverted in auth/redirect.ts.\u201d with Undo countdown, Undo restoring at base_revision r2, "
        "and timer dismissal after 10 seconds). "
    )
    suffix = "Not asserted: pixels, colours, rendered CSS layout/motion (jsdom-only; fake timers and stubbed api)."
    return promote_beta(s, prefix, suffix)


def edit_hunk_edit(s):
    prefix = (
        f"Beta (jsdom-tested; {APP_REF}, {HUNKS_TEST}, "
        "\u2018hunk-edit: the pencil turns the line into a field; \u2318\u21b5 writes only that line, "
        "Esc cancels\u2019 \u2014 verifies opening \u201cEdit line 16\u201d via pencil or double-click, "
        "the \u201cEsc cancels \u00b7 \u2318\u21b5 saves to the file\u201d hint, Esc closing without saving, "
        "and \u2318\u21b5 saving only the edited line at base_revision r1). "
    )
    suffix = "Not asserted: pixels, colours, rendered CSS layout/motion (jsdom-only; stubbed api and navigator.platform)."
    return promote_beta(s, prefix, suffix)


def edit_hunk_edit_error(s):
    prefix = (
        f"Beta (jsdom-tested; {APP_REF}, {HUNKS_TEST}, "
        "\u2018hunk-edit-error: Save line writes it too, and a file that changed keeps the typed text and "
        "offers Reload diff\u2019 \u2014 verifies Save line submitting the edit, 409 file_conflict showing "
        "role=\"alert\" \u201cCouldn\u2019t save the line. auth/redirect.ts changed on disk. Reload the diff, "
        "then edit again.\u201d while keeping the typed value, and Reload diff re-reading the diff). "
    )
    suffix = "Not asserted: pixels, colours, rendered CSS layout/motion (jsdom-only; stubbed api)."
    return promote_beta(s, prefix, suffix)


def edit_hunk_revert_error(s):
    prefix = (
        f"Beta (jsdom-tested; {APP_REF}, {HUNKS_TEST}, "
        "\u2018hunk-revert-error: says nothing was changed when the file moved on, and Refresh diff reads "
        "the diff again\u2019, \u2018hunk-revert-error: a write the service refuses as stale reads the same\u2019, "
        "and \u2018hunk-revert-error: a failed undo says so and that nothing was changed\u2019 \u2014 "
        "verifies disk-drift and 409 file_conflict revert alerts without writing, Refresh diff clearing the "
        "alert after re-reading, and failed Undo showing \u201cCouldn\u2019t undo the revert. Nothing was changed.\u201d). "
    )
    suffix = "Not asserted: pixels, colours, rendered CSS layout/motion (jsdom-only; stubbed api)."
    return promote_beta(s, prefix, suffix)


def edit_hunk_select(s):
    prefix = (
        f"Beta (jsdom-tested; {APP_REF}, {HUNKS_TEST}, "
        "\u2018hunk-select: a selection offers Comment, Send selection to engine and Copy; Copy shows "
        "Lines copied and sending adds a chip without sending\u2019 and "
        "\u2018hunk-select: Enter on a selection sends it to the engine\u2019 \u2014 "
        "verifies the Selection toolbar buttons, Copy writing the selected lines to clipboard and raising "
        "\u201cLines copied\u201d, Send selection to engine adding one fromDiff chip while keeping .l.lsel "
        "without duplicating on repeat clicks, and Enter adding the chip). "
    )
    suffix = "Not asserted: pixels, colours, rendered CSS layout/motion (jsdom-only; stubbed clipboard)."
    return promote_beta(s, prefix, suffix)


def edit_hunk_send_chip(s):
    prefix = (
        f"Beta (jsdom-tested; {APP_REF}, {HUNKS_TEST}, "
        "\u2018hunk-send-chip: a chip made from a selection takes the person back to its file in Changes and "
        "can be removed\u2019 \u2014 verifies ComposerChipShelf rendering the auth/redirect.ts:15\u201316 chip "
        "button (setting diffReveal on click) and Remove file chip invoking onRemove; "
        "note: this test mounts ComposerChipShelf directly rather than the full DiffPanel + running-thread "
        "Queue composer flow described below). "
    )
    suffix = "Not asserted: pixels, colours, rendered CSS layout/motion (jsdom-only; isolated ComposerChipShelf render)."
    return promote_beta(s, prefix, suffix)


def edit_hunk_narrow(s):
    prefix = (
        f"Beta (jsdom-tested; {APP_REF}, {HUNKS_TEST}, "
        "\u2018hunk-narrow: in a narrow panel the hunk's actions fold into one More menu: Revert hunk, "
        "Edit a line and Copy hunk\u2019, \u2018hunk-narrow: at the default panel width the hunk offers "
        "Revert hunk, Edit a line and Copy hunk in full\u2019, and "
        "\u2018hunk-narrow: Edit a line edits the line the pointer is on, else the hunk's first added line\u2019 \u2014 "
        "verifies at width: 320 (&lt; NARROW 360 px) folding into the \u201cHunk actions\u201d menu with "
        "Revert hunk, Edit a line\u2026, and Copy hunk, full inline buttons at width: 380, and Edit a line "
        "targeting the hovered line or first added line). "
    )
    suffix = "Not asserted: pixels, colours, rendered CSS layout/motion (jsdom-only; width passed as setup prop)."
    return promote_beta(s, prefix, suffix)


def edit_comment_hover(s):
    prefix = (
        f"Beta (jsdom-tested; {APP_REF}, {DIFF_TEST}, "
        "\u2018comment-hover: the keyboard moves between lines with the arrows, the gutter holds the line "
        "number and +, C comments on the line and Shift extends the range\u2019 \u2014 "
        "verifies arrow navigation setting .l.hov on line 15 with .gut .gn \u201c15\u201d and .gut .gp \u201c+\u201d, "
        "Shift+ArrowDown opening the Selection toolbar, Esc closing it, and C opening the review comment textbox). "
    )
    suffix = "Not asserted: pixels, colours, rendered CSS layout/motion (jsdom-only; hover visibility CSS not rendered)."
    return promote_beta(s, prefix, suffix)


def edit_comment_select(s):
    prefix = (
        f"Beta (jsdom-tested; {APP_REF}, {DIFF_TEST}, "
        "\u2018comment-select: a line's number is the button that starts a comment; shift selects a range and "
        "the box opens under the last line\u2019, \u2018comment-select: dragging down the gutter selects the "
        "lines it passes over\u2019, \u2018comment-select: Comment adds the review chip with its range and "
        "excerpt, \u2318\u21b5 sends it, and the comment stays under its line until removed\u2019, and "
        "\u2018comment-select: Esc cancels a comment without adding anything\u2019 \u2014 "
        "verifies Shift+click and gutter-drag range selection (.l.lsel), the inline form under line 16, "
        "adding/updating/removing the review chip and role=\"note\" thread comment, and Esc cancelling cleanly). "
    )
    suffix = "Not asserted: pixels, colours, rendered CSS layout/motion (jsdom-only; Ctrl+Enter simulated in test)."
    return promote_beta(s, prefix, suffix)


def edit_details_popover(s):
    prefix = (
        f"Beta (jsdom-tested; {APP_REF}, {DETAILS_TEST}, "
        "\u2018details-popover: opens from the header Details button with the default rows in order (Usage off), "
        "chevrons on actionable rows, Not reported Limits, no collapse control, opens Changes, and returns focus "
        "on Escape\u2019; built differences: DetailsPopover.tsx labels the first row \u201cBranch\u201d (not "
        "\u201cBranch and path\u201d), includes \u201cEngine\u201d before \u201cOpen in an outside editor\u201d "
        "(plus \u201cIssues\u201d when shown), and omits (\u2318O) on \u201cOpen in an outside editor\u201d \u2014 "
        "verifies the default console-layout row order [Branch, Changes, Pull requests, Automations, Tools, "
        "Local servers, Limits, Scripts, Engine, Open in an outside editor], Usage omitted, Not reported Limits, "
        "no collapse/expand control, chevrons on the five actionable rows, Escape returning focus, and Changes "
        "opening the diff tab). "
    )
    suffix = "Not asserted: pixels, colours, rendered CSS layout/motion (jsdom-only; stubbed api, pullsApi, and threadApi)."
    return promote_beta(s, prefix, suffix)


def edit_editor_narrow(s):
    prefix = (
        f"Beta (jsdom-tested; {APP_REF}, {EDITOR_TEST}, "
        "\u2018editor-narrow: in a narrow panel Save becomes a check icon, crumb drops folders and truncates "
        "the name, and the status bar drops metadata to keep cursor and saved state\u2019; "
        "built differences: .ed-crumb b truncates the file name with text-overflow: ellipsis while code lines in "
        ".ed-hl / .ed-ta scroll horizontally rather than cutting with an ellipsis as written below, and the test "
        "renders a 320 px container directly without the surrounding 800 px window or folded left bar \u2014 "
        "verifies .ed-save-text / .ed-save-check, .ed-part / .ed-crumb b (title=\"auth/redirect.ts\"), "
        "Find and Go to line buttons, .ed-status (Ln 1, Col 1, .ed-meta, Saved/Unsaved), and regex rules in "
        "src/styles/editor.css for @container ed (max-width: 380px), @container ctx-title (max-width: 380px), "
        "and .ed-crumb b ellipsis). "
    )
    suffix = (
        "Not asserted: pixels, colours, rendered CSS layout/motion "
        "(jsdom-only; checks editor.css @container and ellipsis rules via regex)."
    )
    return promote_beta(s, prefix, suffix)


EDITS = [
    ("hunk-actions", edit_hunk_actions),
    ("hunk-revert-confirm", edit_hunk_revert_confirm),
    ("hunk-reverted", edit_hunk_reverted),
    ("hunk-edit", edit_hunk_edit),
    ("hunk-edit-error", edit_hunk_edit_error),
    ("hunk-revert-error", edit_hunk_revert_error),
    ("hunk-select", edit_hunk_select),
    ("hunk-send-chip", edit_hunk_send_chip),
    ("hunk-narrow", edit_hunk_narrow),
    ("comment-hover", edit_comment_hover),
    ("comment-select", edit_comment_select),
    ("details-popover", edit_details_popover),
    ("editor-narrow", edit_editor_narrow),
]


def main():
    t1 = open(P1, encoding="utf-8", newline="").read()

    if t1.count(PIN) == EXPECTED_COUNT:
        print("Pass 490: already applied")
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
    print("Pass 490 applied", size_bytes)


if __name__ == "__main__":
    main()
