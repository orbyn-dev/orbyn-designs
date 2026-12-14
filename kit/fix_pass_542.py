#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 542: promote acp-status-crew-reviewer-picker and
acp-status-crew-reviewer-picker-narrow in artifacts/engineer-designs.html from
Planned to Beta for shipped app PR #2977 (merge 045694eb5, Pass 508).
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P1 = os.path.join(ROOT, "artifacts", "engineer-designs.html")
DRY = "--dry-run" in sys.argv

PIN = "Pass 542 (app #2977, merge 045694eb5)."

OLD_CHIP = '<span class="sbb-label">Planned</span>'
NEW_CHIP = '<span class="sbb-label">Beta</span>'

REPLACEMENTS = {
    "acp-status-crew-reviewer-picker": (
        "<p>Not for the beta: the service is ready, the web does not draw it yet "
        "(Lead ruling, pass 326) (Eng 2: no add-lane route; parked, Lead ruling). "
        "Planned. Nothing on this frame is built: “Add reviewer lane” is inert in "
        "the beta (“Planned”: board/CardMenu.tsx) and no reviewer picker exists; "
        "the writer picker behind Reassign engine is built "
        "(acp-status-crew-writer-picker, app #2324). What is built is the rule: "
        "the service marks each managed:false engine reviewer_only with the reason "
        "“Orbyn cannot ask before it acts” (notice.rs) and the router never gives "
        "it a writing brief (crew/filters.rs, tests/unmanaged.rs). A reviewer lane "
        "may use an engine that cannot be gated (the router refuses only a writing "
        "pick), so the reviewer picker offers all eight engines, selectable. The "
        "five carry Unmanaged, Not verified and the Reviewer only chip (the same "
        "chip as Settings · Crew, with the reason as its tooltip); Kimi Code "
        "carries Not verified only. Add lane stays off until an engine is picked. "
        "Whether a reviewer lane must differ from the author’s engine is Crew’s "
        "own rule and is not drawn here. Sample: the brief and the engines are "
        "examples. Pass 326 (app origin/main 36579c5d6). Pass 335 (app origin/main "
        "235a62bf0). Pass 351 (app origin/main e306c7492). Pass 363 (app "
        "origin/main bf968dfa1). Designer spec: Crew reviewer picker lists ACP "
        "engines with their registry status pill (Ready, Needs sign-in, Not found), "
        "disables non-startable rows with their reason, and stacks detail under "
        "name below 640 px (acp-status-crew-reviewer-picker-narrow). Pass 508.</p>",
        "<p>Beta (app #2977, merge 045694eb5, Pass 508): "
        "web/src/features/crew/board/ReviewerPicker.tsx renders the Add reviewer "
        "lane dialog with search filtering, registry status pills (Ready, Needs "
        "sign-in, Not found, plus Start failed and Can’t start), Unmanaged, Not "
        "verified, and Reviewer only chips (with crew_role_reason / "
        "CREW_ROLE_TOOLTIP), allows selecting startable reviewer_only and "
        "unmanaged engines (keeping Add lane disabled until a startable engine is "
        "picked), disables non-startable rows with clear reasons, and registers "
        "#/preview/crew/acp-status-crew-reviewer-picker in "
        "web/src/features/crew/previews.ts (via "
        "web/src/features/crew/board/names.ts and screens.tsx). The service marks "
        "each managed:false engine reviewer_only with reason “Orbyn cannot ask "
        "before it acts” (notice.rs) and never gives it a writing brief "
        "(crew/filters.rs, tests/unmanaged.rs). Note: "
        "web/src/features/crew/board/CardMenu.tsx keeps Add reviewer lane gated "
        "Planned/disabled when onAddReviewer is omitted until the #2743 write "
        "route lands. Sample: the brief and the engines are examples. Verified in "
        "jsdom (web/src/features/crew/board/ReviewerPicker.test.tsx: “the "
        "reviewer picker”, “CardMenu Add reviewer lane gating”) and preview frame "
        "tests (web/src/features/crew/board/frames.test.tsx: “Crew board picker "
        "frames (Pass 508)”, auditA11y). Pass 326 (app origin/main 36579c5d6). "
        "Pass 335 (app origin/main 235a62bf0). Pass 351 (app origin/main "
        f"e306c7492). Pass 363 (app origin/main bf968dfa1). {PIN}</p>",
    ),
    "acp-status-crew-reviewer-picker-narrow": (
        "<p>Not for the beta: the service is ready, the web does not draw it yet "
        "(Lead ruling, pass 326) (Eng 2: no add-lane route; parked, Lead ruling). "
        "Planned. Nothing on this frame is built: “Add reviewer lane” is inert in "
        "the beta (“Planned”: board/CardMenu.tsx) and no reviewer picker exists; "
        "the writer picker behind Reassign engine is built "
        "(acp-status-crew-writer-picker, app #2324). What is built is the rule: "
        "the service marks each managed:false engine reviewer_only with the reason "
        "“Orbyn cannot ask before it acts” (notice.rs) and the router never gives "
        "it a writing brief (crew/filters.rs, tests/unmanaged.rs). In a 360 px "
        "window the dialog is the window less 32 px wide and the labels and the "
        "chip wrap under the name. Same rows as acp-status-crew-reviewer-picker. "
        "Pass 326 (app origin/main 36579c5d6). Pass 335 (app origin/main "
        "235a62bf0). Pass 351 (app origin/main e306c7492). Pass 363 (app "
        "origin/main bf968dfa1).</p>",
        "<p>Beta (app #2977, merge 045694eb5, Pass 508): "
        "web/src/features/crew/board/ReviewerPicker.tsx and "
        "web/src/features/crew/board/board.css (@media (max-width: 640px) "
        ".rv-dialog .rv-main flex-direction: column stacking, .rv-dialog.rv-narrow "
        "width min(328px, calc(100vw - 32px))) implement the narrow 360px layout "
        "where the labels and chips wrap under the engine name; registered as "
        "preview frame #/preview/crew/acp-status-crew-reviewer-picker-narrow in "
        "web/src/features/crew/previews.ts with the same rows and service "
        "reviewer_only rules as acp-status-crew-reviewer-picker. Note: "
        "CardMenu.tsx write gating (Add reviewer lane disabled when onAddReviewer "
        "is omitted) remains gated on #2743. Verified in jsdom "
        "(web/src/features/crew/board/ReviewerPicker.test.tsx: “supports a narrow "
        "360px layout and declares responsive stacking rules in board.css (frame "
        "acp-status-crew-reviewer-picker-narrow)”) and preview frame tests "
        "(web/src/features/crew/board/frames.test.tsx: “renders the narrow frame "
        "inside a 360px frame with .rv-narrow stacked layout”, auditA11y). Pass "
        "326 (app origin/main 36579c5d6). Pass 335 (app origin/main 235a62bf0). "
        "Pass 351 (app origin/main e306c7492). Pass 363 (app origin/main "
        f"bf968dfa1). {PIN}</p>",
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
    assert "Pass 508." not in s, (i, "stale Pass 508.")
    assert "Planned. Nothing on this frame is built:" not in s, (i, "stale Planned prose")
    assert bal(s) == 0, i
    return rep(t, o, s)


def main():
    t1 = open(P1, encoding="utf-8", newline="").read()

    if t1.count(PIN) == len(TARGET_IDS):
        print("Pass 542: already applied (0 changes)")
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
    print(f"Pass 542 applied: {size_bytes} bytes, {len(ids)} sections")


if __name__ == "__main__":
    main()
