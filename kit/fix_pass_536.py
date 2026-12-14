#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 536: promote changes-staged and tc-phone-sheet in
artifacts/engineer-designs.html from Planned to Beta for shipped app PR #2974
(merge 605ca048a).
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P1 = os.path.join(ROOT, "artifacts", "engineer-designs.html")
DRY = "--dry-run" in sys.argv

PIN = "Pass 536 (app #2974, merge 605ca048a)."

OLD_CHIP = '<span class="sbb-label">Planned</span>'
NEW_CHIP = '<span class="sbb-label">Beta</span>'

REPLACEMENTS = {
    "changes-staged": (
        "<p>Not for the beta: Planned, not in the app today: the Changes list is one "
        "list and has no Staged or Unstaged groups. The design: in the Working tree "
        "scope the file list is grouped into Staged and Unstaged, each with its count. "
        "There are no stage buttons. The split appears only when something is staged. "
        "Stage and unstage are not done here: Orbyn shows the state and the git tools "
        "in the thread do the staging. Other scopes show one list. Shown when the "
        "service reports index state; until then Orbyn shows one list. Pass 352 "
        "(app origin/main e306c7492). Pass 353 (app origin/main e306c7492). Pass 372 "
        "(app origin/main 346b24852). Designer spec: Staged scope in Changes lists "
        "staged-only hunks with Unstage hunk and Copy hunk actions while disabling "
        'inline line edits with tooltip "Unstage to edit". Pass 504.</p>',
        "<p>Beta (app #2974, merge 605ca048a): the Changes panel ships a dedicated "
        "Staged diff scope (scope=staged, Scope: Staged, empty state “No changes in "
        "Staged.” offering Working tree) that lists staged-only hunks with Unstage "
        "hunk and Copy hunk actions (folded into More in narrow panels; Unstage hunk "
        "disabled with tip when Ignore whitespace is on) while disabling inline line "
        "edits with tooltip and aria-description “Unstage to edit” (and closing an "
        "open Working tree line editor when switching to Staged). Note: the "
        "Working-tree Staged/Unstaged split drawn in the frame remains a visual "
        "sketch; shipped behavior uses the dedicated Staged scope. Verified in Rust "
        "(crates/orbyn-core/src/source_control/hunk_staging/tests.rs: "
        "staged_diff_lists_only_staged_hunks_and_unstage_hunk_unstages_one, "
        "unstage_hunk_rejects_path_traversal_and_mismatched_patch, "
        "staged_diff_and_unstage_hunk_support_non_ascii_paths_and_no_newline; "
        "crates/orbynd/tests/diff_staging.rs), jsdom "
        "(web/src/features/panels/diff/DiffPanel.staged.test.tsx: “changes-staged: "
        "Staged scope reads scope=staged and shows Unstage hunk, Copy hunk, and "
        "disabled line edits with tooltip Unstage to edit”, “clicking Unstage hunk "
        "posts the single-hunk patch, toasts, and refreshes the staged diff”, narrow "
        "More folding, Ignore whitespace, empty state, and closing Working tree "
        "editor), and real-spec E2E (web/e2e/real/diff-staging.spec.ts: “Pass 504 "
        "changes-staged: Staged scope shows staged-only hunks with Unstage hunk and "
        "Copy hunk while disabling line edits with Unstage to edit”). Pass 352 "
        "(app origin/main e306c7492). Pass 353 (app origin/main e306c7492). Pass 372 "
        f"(app origin/main 346b24852). {PIN}</p>",
    ),
    "tc-phone-sheet": (
        "<p>Not for the beta: a phone frame; phone screens are out of the beta. "
        "Tapping a command opens a sheet from the bottom with the same block: "
        "command, output, footer. Output scrolls inside the sheet. The thread behind "
        "it does not move. Swipe down or tap Close to return. Pass 374 "
        "(app origin/main 346b24852). Designer spec: below 600 px, tapping a tool-call "
        "row opens a full-width bottom sheet (36x4 px grabber, max-height 80vh) with "
        "Copy and Close controls in the sticky header and horizontal scroll contained "
        "inside the command/output block only. Pass 504.</p>",
        "<p>Beta (app #2974, merge 605ca048a): below 600 px, tapping a tool-call row "
        "(or a child command row inside an expanded group) opens a full-width bottom "
        "sheet dialog (36×4 px grabber, max-height: 80vh) with sticky Copy and Close "
        "controls, horizontal scroll contained inside the command/output block only, "
        "Escape and backdrop dismiss, Tab focus trap with focus return to the trigger "
        "row, and auto-close when widening past 600 px. Verified in jsdom "
        "(web/src/features/thread/trail/ToolTrail.phoneSheet.test.tsx: “opens a "
        "bottom sheet dialog from a tool-call row with grabber, sticky Copy and Close, "
        "and command/output block”, “expands a group inline on phone and opens a child "
        "command row in the bottom sheet”, “closes on Escape and backdrop click, traps "
        "Tab inside the dialog, and returns focus to the row”, “closes the bottom "
        "sheet when widening past 600 px”, “pins 36x4 grabber, 80vh max-height, and "
        "contained horizontal scroll in the stylesheets”) and real-spec E2E "
        "(web/e2e/real/tool-output.spec.ts: “Pass 504 tc-phone-sheet: below 600 px "
        "tapping a tool-call row opens a bottom sheet with Copy, Close, and no "
        "horizontal overflow”). Pass 374 (app origin/main 346b24852). "
        f"{PIN}</p>",
    ),
}

TARGET_IDS = list(REPLACEMENTS.keys())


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
    for tag in re.finditer(r"<(/?)section\b[^>]*>", t[start:]):
        depth += -1 if tag.group(1) else 1
        if depth == 0:
            end = start + tag.end()
            break
    assert end > start, (i, "unclosed section")
    return t[start:end]


def edit_doc(t, i, old_p, new_p):
    assert new_p.startswith("<p>") and new_p.endswith("</p>"), i
    inner = new_p[3:-4]
    assert "<" not in inner and ">" not in inner, (i, "raw angle bracket in prose")

    o = sec(t, i)
    h2_before = re.search(r"<h2>.*?</h2>", o, re.S).group(0)
    assert OLD_CHIP in h2_before, (i, "missing Planned chip")
    assert "sbb-note" not in o, (i, "unexpected sbb-note")
    stage_before = o.split('<div class="stage">', 1)[1]

    s = rep(o, h2_before, rep(h2_before, OLD_CHIP, NEW_CHIP))
    s = rep(s, old_p, new_p)

    h2_after = re.search(r"<h2>.*?</h2>", s, re.S).group(0)
    assert h2_after == h2_before.replace(OLD_CHIP, NEW_CHIP), (i, "unexpected h2 change")
    assert NEW_CHIP in h2_after and OLD_CHIP not in h2_after, (i, "chip promotion failed")
    stage_after = s.split('<div class="stage">', 1)[1]
    assert stage_before == stage_after, (i, "stage changed")
    assert PIN in s, (i, "missing PIN")
    assert "Not for the beta:" not in s, (i, "stale Not for the beta")
    assert "Designer spec:" not in s, (i, "stale Designer spec")
    assert "Pass 504." not in s, (i, "stale Pass 504.")
    assert "Planned, not in the app today:" not in s, (i, "stale Planned prose")
    assert bal(s) == 0, i
    return rep(t, o, s)


def main():
    t1 = open(P1, encoding="utf-8", newline="").read()

    if t1.count(PIN) == len(TARGET_IDS):
        print("Pass 536: already applied (0 changes)")
        sys.exit(0)

    for sec_id in TARGET_IDS:
        old_p, new_p = REPLACEMENTS[sec_id]
        t1 = edit_doc(t1, sec_id, old_p, new_p)

    assert t1.count(PIN) == len(TARGET_IDS), (PIN, t1.count(PIN))
    assert "&amp;lt;" not in t1 and "&amp;gt;" not in t1 and "&amp;amp;" not in t1, "double-escaped entity"

    ids = re.findall(r'<section id="([^"]+)"', t1)
    assert len(ids) == len(set(ids)), "duplicate ids"
    all_ids = re.findall(r'<section\b[^>]*\bid="([^"]+)"', t1)
    assert len(all_ids) == len(set(all_ids)), "duplicate section ids"
    assert bal(t1) == 0, ("document tag imbalance", bal(t1))

    size_bytes = len(t1.encode("utf-8"))
    assert size_bytes < 16_600_000, ("size guard", size_bytes)

    if DRY:
        print(f"dry run ok: {size_bytes} bytes, {len(ids)} sections")
        sys.exit(0)

    open(P1, "w", encoding="utf-8", newline="").write(t1)
    print(f"Pass 536 applied: {size_bytes} bytes, {len(ids)} sections")


if __name__ == "__main__":
    main()
