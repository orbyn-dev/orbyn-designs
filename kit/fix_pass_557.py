#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 557: reconcile 4 Page 1 frames in artifacts/engineer-designs.html
(t-memory, t-memory-detail, t-memory-forget, t-memory-states) with shipped
orbyn-engineering#2996 (b889c0f27, Pass 508 persistent memory full-stack
vertical slice, Migration 113). Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P1 = os.path.join(ROOT, "artifacts", "engineer-designs.html")
DRY = "--dry-run" in sys.argv

PIN = "Pass 557 (app #2996, merge b889c0f27)."

SPECS = {
    "t-memory": {
        "old_h2": '<h2>Memory<span class="sbb-label">Planned</span></h2>',
        "new_h2": '<h2>Memory<span class="sbb-label">Beta</span></h2>',
        "old_p": (
            "<p>Not for the beta: no code and no spec (Lead ruling, pass 322); nothing in the "
            "app draws this. One memory for Claude, Codex and other agents. Lessons wait for "
            "approval; nothing is saved without you. Pass 322 (app origin/main 36579c5d6). "
            "Designer spec: thread memory lists project-scoped remembered facts in a read-only "
            "drawer (t-memory-detail) with a Forget action (t-memory-forget: single confirmation "
            "and Undo toast) and plain loading/empty/error states (t-memory-states). Pass 508.</p>"
        ),
        "new_p": (
            "<p>Beta (jsdom-tested + Rust core/daemon tests; app #2996, merge b889c0f27, "
            "Migration 113): One memory for Claude, Codex and other agents. Lessons wait for "
            "approval; nothing is saved without you. Implemented across "
            "web/src/features/memory/{MemoryPage,AddMemoryDialog,MemoryPreview}.tsx, "
            "crates/orbyn-contracts/src/memory.rs, crates/orbyn-core/src/memory.rs, "
            "crates/orbyn-core/src/store/memory.{rs,sql} (Redactor::locked() secret refusal, "
            "transactional audit_events), and crates/orbynd/src/routes/memory.rs "
            "(GET /api/memory, GET /api/memory/{id}, POST /api/memory, PATCH /api/memory/{id}, "
            "POST /api/memory/{id}/approve, DELETE /api/memory/{id}, "
            "POST /api/memory/{id}/restore with X-Orbyn-Person). Supports scope/search filters, "
            "Needs you Save/Discard, Add memory, and orbyn-memory MCP status. Verified in "
            "MemoryPage.test.tsx; crates/orbyn-core/src/memory.rs "
            "(create_list_filter_and_project_scoping, approve_update_forget_restore_and_discard, "
            "validation_and_secret_refusal); and crates/orbynd/tests/memory.rs "
            "(memory_crud_filtering_approve_forget_and_restore, "
            "memory_writes_require_person_key_and_reads_stay_local). Pass 322 (app origin/main "
            "36579c5d6). Designer spec: thread memory lists project-scoped remembered facts in "
            "a read-only drawer (t-memory-detail) with a Forget action (t-memory-forget: single "
            "confirmation and Undo toast) and plain loading/empty/error states "
            f"(t-memory-states). Pass 508 shipped in {PIN}</p>"
        ),
        "stage_reps": [],
    },
    "t-memory-detail": {
        "old_h2": '<h2>A memory in detail<span class="sbb-label">Planned</span></h2>',
        "new_h2": '<h2>A memory in detail<span class="sbb-label">Beta</span></h2>',
        "old_p": (
            "<p>Not for the beta: The lesson, why it exists and which agents found it. Pass 351 "
            "(app origin/main e306c7492).</p>"
        ),
        "new_p": (
            "<p>Beta (jsdom-tested + Rust tests; app #2996, merge b889c0f27): The lesson, why "
            "it exists and which agents found it. web/src/features/memory/MemoryDrawer.tsx "
            '(MemoryDrawer inline edit and "Checked against code", read-only ThreadMemoryButton '
            "project drawer mounted in ThreadView.tsx) and MemoryPreview.tsx implement the "
            "memory detail drawer. Verified in MemoryPage.test.tsx: "
            "'opens detail drawer, edits inline, and forgets with 10-second Undo toast', "
            "'opens read-only project memory drawer from ThreadMemoryButton', and "
            "'renders t-memory-detail with zero network calls and passes auditA11y'. "
            f"Pass 351 (app origin/main e306c7492). Pass 508 shipped in {PIN}</p>"
        ),
        "stage_reps": [],
    },
    "t-memory-forget": {
        "old_h2": '<h2>Forget a memory<span class="sbb-label">Planned</span></h2>',
        "new_h2": '<h2>Forget a memory<span class="sbb-label">Beta</span></h2>',
        "old_p": (
            "<p>Not for the beta: no code and no spec (Lead ruling, pass 322); nothing in the "
            "app draws this. Removed from this device, with a short undo. Pass 322 (app "
            "origin/main 36579c5d6).</p>"
        ),
        "new_p": (
            "<p>Beta (jsdom-tested + Rust tests; app #2996, merge b889c0f27): Removed from this "
            "device, with a short undo. web/src/features/memory/MemoryForgetDialog.tsx "
            '("Forget this memory?", single confirmation, soft-delete via '
            "DELETE /api/memory/{id} with 10-second Undo toast calling "
            "POST /api/memory/{id}/restore, deleted_at column in Migration 113). Verified in "
            "MemoryPage.test.tsx ('opens detail drawer, edits inline, and forgets with 10-second "
            "Undo toast', 'renders t-memory-forget with zero network calls and passes auditA11y') "
            "and crates/orbynd/tests/memory.rs. Pass 322 (app origin/main 36579c5d6). "
            f"Pass 508 shipped in {PIN}</p>"
        ),
        "stage_reps": [],
    },
    "t-memory-states": {
        "old_h2": '<h2>Memory: empty, offline and MCP<span class="sbb-label">Planned</span></h2>',
        "new_h2": '<h2>Memory: empty, offline and MCP<span class="sbb-label">Beta</span></h2>',
        "old_p": (
            "<p>Not for the beta: Empty says how memories arrive. Offline still works. The MCP "
            "server shows its own status. The sidebar count is left off here: each of the three "
            "states has its own count. Pass 351 (app origin/main e306c7492).</p>"
        ),
        "new_p": (
            "<p>Beta (jsdom-tested; app #2996, merge b889c0f27): Empty says how memories arrive. "
            "Offline still works. The MCP server shows its own status. The sidebar count is left "
            "off here: each of the three states has its own count. Implemented in MemoryPage.tsx "
            "(No memories yet, No matching memories, Couldn't load memory with Retry, "
            "Working offline banner, orbyn-memory MCP status) and MemoryPreview.tsx. Verified in "
            "MemoryPage.test.tsx: 'renders error state with Retry and offline working banner', "
            "'lists memories, filters by scope and search, and displays MCP status', and "
            "'renders t-memory-states with zero network calls and passes auditA11y'. "
            f"Pass 351 (app origin/main e306c7492). Pass 508 shipped in {PIN}</p>"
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
        print("Pass 557: already applied (0 changes)")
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
        f"Pass 557 applied: {size_bytes} bytes, unique_ids={len(ids)}, doc_bal={doc_bal}, sec_bals={sec_bals}"
    )


if __name__ == "__main__":
    main()
