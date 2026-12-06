#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 484: update 6 frames in artifacts/engineer-designs.html with real-service
Playwright E2E citations against orbynd for:
- app #2925 (merge 1d7699c32, web/e2e/real/background-activity.spec.ts, K26 live 1-minute cadence — 3 frames),
- app #2916 (merge b419baa09, web/e2e/real/explorer-file-ops.spec.ts, multi-repo Explorer file operations — 3 frames).
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P1 = os.path.join(ROOT, "artifacts", "engineer-designs.html")
DRY = "--dry-run" in sys.argv

SPEC_2925 = "web/e2e/real/background-activity.spec.ts"
T_2925_PERSIST = (
    "'Settings \u203a General persists typed intervals, clamps 0 to 1, updates /api/shell profile, "
    "and resets to defaults'"
)
T_2925_LIVE = (
    "'a 1-minute typed interval fetches origin for a trusted checkout while an untrusted checkout does not move'"
)
PIN_2925 = "Pass 484 (app #2925, merge 1d7699c32, real-service E2E for K26 live 1-minute cadence)."

SPEC_2916 = "web/e2e/real/explorer-file-ops.spec.ts"
T_2916_MULTI = (
    "'creates, renames, and deletes in both the primary repository (no repo_id) and a secondary repository (?repo_id=)'"
)
PIN_2916 = "Pass 484 (app #2916, merge b419baa09, real-service E2E for multi-repo Explorer file operations)."

EXPECTED_COUNTS = {
    PIN_2925: 3,
    PIN_2916: 3,
}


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


def append_pin(s, citation):
    return rep(s, '</p><div class="stage">', " " + citation + '</p><div class="stage">')


def edit_s_x_general_background(s):
    citation = (
        f"Real-service Playwright E2E against orbynd (app #2925, merge 1d7699c32, {SPEC_2925}): "
        f"{T_2925_PERSIST} (verifying PUT /api/settings/preferences writes typed 12 and 30 minutes, "
        f"Saver/Performance/Balanced profile switching updates GET /api/shell .background.profile while keeping "
        f"stored intervals and persists Saver across reload, typing 0 clamps to 1 before sending with 0 never "
        f"sent on the wire, and Reset buttons restore balanced and 5) and {T_2925_LIVE} (setting Performance + "
        f"1-minute Git fetch interval against a bare origin.git remote verifies a trusted checkout's origin/main "
        f"advances to the pushed commit within the live 1-minute loop while an added untrusted checkout stays at "
        f"the initial commit). Not asserted: pixels, colours, motion. {PIN_2925}"
    )
    return append_pin(s, citation)


def edit_pb_k26_profile(s):
    citation = (
        f"Real-service Playwright E2E against orbynd (app #2925, merge 1d7699c32, {SPEC_2925}): "
        f"{T_2925_PERSIST} (Balanced/Saver/Performance switching updates GET /api/shell .background.profile while "
        f"keeping stored 12 and 30 minute intervals, persists Saver across reload alongside On battery power and "
        f"Low Power Mode rules, clamps 0 to 1, and Reset restores balanced and 5) and {T_2925_LIVE} (Performance + "
        f"1-minute Git fetch interval triggers a live git fetch against real origin for a trusted checkout while "
        f"an untrusted checkout does not move). Not asserted: pixels, colours, motion. {PIN_2925}"
    )
    return append_pin(s, citation)


def edit_pb_k26_cadence(s):
    citation = (
        f"Real-service Playwright E2E against orbynd (app #2925, merge 1d7699c32, {SPEC_2925}): "
        f"{T_2925_PERSIST} (asserts the exact cadence hint \"Saver waits 3 times longer, Performance half as long, "
        f"never under one minute.\", keeps typed 12 and 30 minute intervals across Saver/Performance/Balanced and "
        f"reload, clamps 0 to 1, and resets to defaults) and {T_2925_LIVE} (exercises the live 1-minute minimum "
        f"loop under Performance + 1-minute Git fetch interval: trusted checkout origin/main fetches the pushed "
        f"origin commit while an untrusted checkout does not move). Not asserted: pixels, colours, motion. {PIN_2925}"
    )
    return append_pin(s, citation)


def edit_explorer_op_new_file_created(s):
    citation = (
        f"Real-service Playwright E2E against orbynd (app #2916, merge b419baa09, {SPEC_2916}): "
        f"{T_2916_MULTI} verifies creating primary-created.txt in the primary repository "
        f"(POST /api/threads/{{id}}/files/mutate with no repo_id, repo-relative path, x-orbyn-person header, 204, "
        f"written only in primaryWorktree) and second-created.txt after switching the Repository chip to the "
        f"secondary repository (?repo_id={{id}}, repo-relative path, 204, written only in secondWorktree); see also "
        f"web/src/features/workspace/explorer/Explorer.repos.test.tsx (jsdom) for create_file and opening the "
        f"created secondary file tab. Not asserted: pixels, colours, motion. {PIN_2916}"
    )
    return append_pin(s, citation)


def edit_explorer_op_rename(s):
    citation = (
        f"Real-service Playwright E2E against orbynd (app #2916, merge b419baa09, {SPEC_2916}): "
        f"{T_2916_MULTI} verifies F2 renaming notes.txt to primary-renamed.txt in the primary repository "
        f"(POST /api/threads/{{id}}/files/mutate with no repo_id, {{ action: \"move\", path: \"notes.txt\", "
        f"destination: \"primary-renamed.txt\" }}, x-orbyn-person header, 204, leaving secondWorktree notes.txt "
        f"untouched) and F2 renaming notes.txt to second-renamed.txt in the secondary repository (?repo_id={{id}}, "
        f"{{ action: \"move\", path: \"notes.txt\", destination: \"second-renamed.txt\" }}, 204, leaving "
        f"primaryWorktree primary-renamed.txt untouched); see also "
        f"web/src/features/workspace/explorer/Explorer.repos.test.tsx (jsdom) for F2 rename, open-tab "
        f"retargeting, and drag-move in both repositories. Not asserted: pixels, colours, motion. {PIN_2916}"
    )
    return append_pin(s, citation)


def edit_explorer_op_delete_file(s):
    citation = (
        f"Real-service Playwright E2E against orbynd (app #2916, merge b419baa09, {SPEC_2916}): "
        f"{T_2916_MULTI} verifies Delete and confirmation dialog removing primary-created.txt in the primary "
        f"repository (POST /api/threads/{{id}}/files/mutate with no repo_id, {{ action: \"delete\", "
        f"path: \"primary-created.txt\" }}, x-orbyn-person header, 204, deleted on disk) and second-created.txt "
        f"in the secondary repository (?repo_id={{id}}, {{ action: \"delete\", path: \"second-created.txt\" }}, "
        f"204, deleted on disk); see also web/src/features/workspace/explorer/Explorer.repos.test.tsx (jsdom) "
        f"for Delete confirmation in both repositories. Not asserted: pixels, colours, motion. {PIN_2916}"
    )
    return append_pin(s, citation)


EDITS = [
    ("s-x-general-background", edit_s_x_general_background),
    ("pb-k26-profile", edit_pb_k26_profile),
    ("pb-k26-cadence", edit_pb_k26_cadence),
    ("explorer-op-new-file-created", edit_explorer_op_new_file_created),
    ("explorer-op-rename", edit_explorer_op_rename),
    ("explorer-op-delete-file", edit_explorer_op_delete_file),
]


def main():
    t1 = open(P1, encoding="utf-8", newline="").read()

    if all(t1.count(pin) == count for pin, count in EXPECTED_COUNTS.items()):
        print("Pass 484: already applied")
        sys.exit(0)

    for fid, fn in EDITS:
        t1 = edit_doc(t1, fid, fn)

    for pin, count in EXPECTED_COUNTS.items():
        assert t1.count(pin) == count, (pin, t1.count(pin))

    ids = re.findall(r'<section id="([^"]+)"', t1)
    assert len(ids) == len(set(ids)), "duplicate ids"
    size_bytes = len(t1.encode("utf-8"))
    assert size_bytes < 16_600_000, ("size guard", size_bytes)

    if DRY:
        print("dry run ok", size_bytes)
        sys.exit(0)

    open(P1, "w", encoding="utf-8", newline="").write(t1)
    print("Pass 484 applied", size_bytes)


if __name__ == "__main__":
    main()
