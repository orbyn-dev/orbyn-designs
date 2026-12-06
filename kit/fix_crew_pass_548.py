#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 548: promote proof-pr, proof-same-engine, proof-stale,
proof-failed-verify, proof-none, and proof-narrow-window to Beta and
reconcile proof-verify in artifacts/crew-designs.html with shipped
orbyn-engineering#2984 (merge 726357fc5). Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CD = os.path.join(ROOT, "artifacts", "crew-designs.html")
DRY = "--dry-run" in sys.argv

PIN_2984 = "Pass 548 (app #2984, merge 726357fc5)"

EXPECTED_BAD_BAL = [
    "needsyou-could-not-start",
    "needsyou-could-not-start-narrow",
    "autonomy-override-warning",
    "autonomy-override-off-warning",
]

OLD_TAIL_BASE = (
    "Planned: the Proof from Crew card on a pull request page is not built (the web draws no "
    "such card: git grep finds no \u201cProof from Crew\u201d under web/src). The old reason, "
    "that Crew has no crew-to-PR link (no table, no route), no longer holds: the service "
    "answers which task made a pull request (GET /api/crew/flow/run-link "
    "(crates/orbyn-core/src/crew/flow/run_page.rs crew_run_link; "
    "crates/orbyn-core/src/crew/tests/run_link.rs)), and a pull request page draws a Run tab "
    "from it (PullDetail.tsx; PullDetail.test.tsx \u201cthe Run tab\u201d). That tab is the "
    "task\u2019s Run page (the runpage frames of the Engineer designs), not this card; the "
    "signed proof, its Verify step and the stale-head check stay Planned (docs/crew-run-page.md: "
    "the pull request URL and head are not recorded, so the page cannot say a proof is stale). "
    "Pass 198 note. The reason \u201cno crew-to-PR link (no table, no route)\u201d is corrected; "
    "the card stays Planned. Label unchanged."
)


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


def tag_seq(x):
    return re.findall(r"</?[a-zA-Z0-9]+\b[^>]*>", x)


def rep(s, a, b, count=1):
    assert s.count(a) == count, ("mismatch", a[:90], s.count(a), count)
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


def edit_doc(t, i, fn, promote_h2=False, drop_stage_pill=None):
    o = sec(t, i)
    h2_before = re.search(r"<h2>.*?</h2>", o, re.S).group(0)
    expected_base = o.replace(drop_stage_pill, "", 1) if drop_stage_pill else o
    tags_expected = tag_seq(expected_base)
    s = fn(o)
    h2_after = re.search(r"<h2>.*?</h2>", s, re.S).group(0)
    if promote_h2:
        assert " (Planned)</h2>" in h2_before, (i, "missing (Planned)", h2_before)
        assert h2_after == h2_before.replace(" (Planned)</h2>", "</h2>"), (i, h2_after)
    else:
        assert h2_after == h2_before, (i, "heading changed", h2_after)
    assert tag_seq(s) == tags_expected, (i, "HTML tags changed unexpectedly")
    assert bal(s) == 0, (i, "unbalanced HTML", bal(s))
    for p_match in re.finditer(r"<p\b[^>]*>(.*?)</p>", s, re.S):
        inner = p_match.group(1)
        text_only = re.sub(r"<[^>]+>", "", inner)
        assert "<" not in text_only and ">" not in text_only, (
            i,
            "unescaped angle bracket in prose",
            text_only,
        )
        assert not re.search(r"&(?!(?:lt|gt|amp|quot|apos|#\d+|#x[0-9a-fA-F]+);)", inner), (
            i,
            "bare ampersand in <p>",
            inner,
        )
    return rep(t, o, s)


def edit_proof_pr(s):
    s = rep(s, "<h2>Proof on the pull request (Planned)</h2>", "<h2>Proof on the pull request</h2>")
    s = rep(
        s,
        'Proof from Crew<span class="cwpv">Preview</span><span class="cwpv">Planned</span></h6>',
        'Proof from Crew<span class="cwpv">Preview</span></h6>',
    )
    old_tail = (
        OLD_TAIL_BASE
        + " Designer spec: PR proof card summarises checks passed, reviewer lanes, commit short "
        "SHA, and local signature status (with proof-same-engine noting same-engine review "
        "plainly and proof-none when no run made the PR). Pass 502.</p>"
    )
    new_tail = (
        "Beta (app #2984, merge 726357fc5): PullDetail.tsx renders ProofFromCrewCard.tsx on PR "
        "Summary when Crew Preview is on (Checks, commit SHA, Reviewers lanes + vendors, Findings, "
        "expandable Not verified list, Signature Verify, Open the full report, footer), tested in "
        "web/src/features/crew/runpage/ProofFromCrewCard.test.tsx (\u201cproof-pr: summarizes "
        "checks, commit SHA, reviewer lanes + vendors, findings, expandable not-verified list, "
        "and footer\u201d, \u201csanitizes hostile text and degrades gracefully on minimal/partial "
        "responses\u201d, \u201caborts and ignores in-flight verify when switching tasks or "
        "unmounting\u201d) and web/src/features/pulls/detail/PullDetail.test.tsx (\u201cproof-pr: "
        "renders Proof from Crew on Summary when Crew Preview is on and opens Run tab via Open "
        "the full report\u201d); orbyn verify CLI and offline Verify from file remain Planned "
        f"(proof-verify). {PIN_2984}.</p>"
    )
    return rep(s, old_tail, new_tail)


def edit_proof_same_engine(s):
    s = rep(
        s,
        "<h2>A same-engine review, labelled (Planned)</h2>",
        "<h2>A same-engine review, labelled</h2>",
    )
    s = rep(
        s,
        'Proof from Crew<span class="cwpv">Preview</span><span class="cwpv">Planned</span></h6>',
        'Proof from Crew<span class="cwpv">Preview</span></h6>',
    )
    old_tail = OLD_TAIL_BASE + "</p>"
    new_tail = (
        "Beta (app #2984, merge 726357fc5): ProofFromCrewCard.tsx displays the amber Same engine "
        "as author pill (.rp-pr-pill-warn) and high-risk security warning (\u201cSame engine as "
        "author \u00b7 Same-engine Security review raises this task to High risk.\u201d, "
        "web/src/features/crew/runpage/ProofFromCrewCard.test.tsx \u201cproof-same-engine: notes "
        f"Same engine as author and high-risk security warning\u201d). {PIN_2984}.</p>"
    )
    return rep(s, old_tail, new_tail)


def edit_proof_stale(s):
    s = rep(
        s,
        "<h2>The PR moved on after the proof (Planned)</h2>",
        "<h2>The PR moved on after the proof</h2>",
    )
    s = rep(
        s,
        'Proof from Crew<span class="cwpv">Preview</span><span class="cwpv">Planned</span><span class="rtag">Covers an earlier commit</span></h6>',
        'Proof from Crew<span class="cwpv">Preview</span><span class="rtag">Covers an earlier commit</span></h6>',
    )
    old_tail = OLD_TAIL_BASE + "</p>"
    new_tail = (
        "Beta (app #2984, merge 726357fc5): ProofFromCrewCard.tsx renders the amber Stale pill "
        "(.rp-pr-pill-warn), \u201cNew commits since this run: proof covers &lt;proof&gt;; pull "
        "request is now at &lt;now&gt;.\u201d, and the Check &lt;nowShort&gt; action refreshing "
        "the run on proof (web/src/features/crew/runpage/ProofFromCrewCard.test.tsx "
        "\u201cproof-stale: shows amber Stale badge and Check &lt;nowShort&gt; action that "
        f"refreshes run on proof\u201d). {PIN_2984}.</p>"
    )
    return rep(s, old_tail, new_tail)


def edit_proof_failed_verify(s):
    s = rep(
        s,
        "<h2>A proof that can\u2019t be verified (Planned)</h2>",
        "<h2>A proof that can\u2019t be verified</h2>",
    )
    s = rep(
        s,
        'Proof from Crew<span class="cwpv">Preview</span><span class="cwpv">Planned</span><span class="rtag" style="color:var(--red)">Couldn\u2019t verify</span></h6>',
        'Proof from Crew<span class="cwpv">Preview</span><span class="rtag" style="color:var(--red)">Couldn\u2019t verify</span></h6>',
    )
    old_tail = OLD_TAIL_BASE + "</p>"
    new_tail = (
        "Beta (app #2984, merge 726357fc5): ProofFromCrewCard.tsx switches to .rp-pr-card-bad "
        '(role="alert"), hides claims on mismatch or HTTP verify error (\u201cProof does not '
        "match\u201d / \u201cCouldn't verify\u201d), and offers \u201cCheck again\u201d recovery "
        "(web/src/features/crew/runpage/ProofFromCrewCard.test.tsx \u201cproof-failed-verify: "
        "hides claims on mismatch, shows red error surface and Check again, and recovers when "
        "retry succeeds\u201d and \u201cproof-failed-verify: shows Couldn't verify and hides "
        f"claims when verify returns an HTTP error\u201d). {PIN_2984}.</p>"
    )
    return rep(s, old_tail, new_tail)


def edit_proof_none(s):
    s = rep(
        s,
        "<h2>A pull request with no Crew proof (Planned)</h2>",
        "<h2>A pull request with no Crew proof</h2>",
    )
    s = rep(
        s,
        'No proof from Crew<span class="cwpv">Planned</span></h6>',
        "No proof from Crew</h6>",
    )
    old_tail = OLD_TAIL_BASE + "</p>"
    new_tail = (
        "Beta (app #2984, merge 726357fc5): ProofFromCrewCard.tsx + PullDetail.tsx render nothing "
        "when Crew Preview is off and render the quiet No proof from Crew card (\u201cThis pull "
        "request wasn't made by a crew, so there is nothing to verify here. You can still run "
        "Crew's checks on it.\u201d) when run-link resolves with no task / 404 "
        "(web/src/features/crew/runpage/ProofFromCrewCard.test.tsx \u201crenders nothing and "
        "makes zero requests when Crew Preview is off\u201d, \u201cproof-none: renders quiet No "
        "proof from Crew card once run-link resolves with no task\u201d; "
        "web/src/features/pulls/detail/PullDetail.test.tsx \u201cproof-none: renders nothing "
        "when Crew Preview is off, and renders No proof from Crew on Summary when run-link "
        f"returns 404\u201d); no direct Run checks button is drawn on this card. {PIN_2984}.</p>"
    )
    return rep(s, old_tail, new_tail)


def edit_proof_narrow_window(s):
    s = rep(
        s,
        "<h2>Proof on a PR in a narrow window (640 px) (Planned)</h2>",
        "<h2>Proof on a PR in a narrow window (640 px)</h2>",
    )
    s = rep(
        s,
        'Proof from Crew<span class="cwpv">Preview</span><span class="cwpv">Planned</span></h6>',
        'Proof from Crew<span class="cwpv">Preview</span></h6>',
    )
    old_tail = OLD_TAIL_BASE + "</p>"
    new_tail = (
        "Beta (app #2984, merge 726357fc5): web/src/features/crew/runpage/runpage.css narrow "
        "640 px stacking rules (.rp-pr-row, .rp-pr-head, .rp-pr-stale) and layout verified in "
        "web/src/features/crew/runpage/ProofFromCrewCard.test.tsx (\u201cstacks cleanly at "
        f"640 px and declares narrow stacking rules in runpage.css\u201d). {PIN_2984}.</p>"
    )
    return rep(s, old_tail, new_tail)


def edit_proof_verify(s):
    s = rep(
        s,
        'Proof from Crew<span class="cwpv">Preview</span><span class="cwpv">Planned</span></h6>',
        'Proof from Crew<span class="cwpv">Preview</span></h6>',
    )
    old_tail = (
        OLD_TAIL_BASE
        + " Partial built &amp; tested (app #2964, merge d800d4636, Fixes #2879): Ed25519 run "
        "manifest signing and POST /api/crew/flow/runs/{id}/verify verification are now built and "
        "verified on the Run page (Engineer Designs runpage-verify is Beta; verified in "
        "crates/orbyn-core/src/crew/flow/run_verify.rs, "
        "crates/orbynd/src/routes/crew_tasks_tests.rs, and "
        "web/src/features/crew/runpage/RunPage.test.tsx), while the PR-page \"Proof from Crew\" "
        "card, orbyn verify CLI, and amber Stale (proof-stale) check stay Planned. Pass 527 "
        "(app #2964, merge d800d4636, Fixes #2879).</p>"
    )
    new_tail = (
        "Partial built &amp; tested: Ed25519 run manifest signing and POST "
        "/api/crew/flow/runs/{id}/verify verification shipped on the Run page in app #2964 "
        "(merge d800d4636, Fixes #2879; Engineer Designs runpage-verify is Beta; verified in "
        "crates/orbyn-core/src/crew/flow/run_verify.rs, "
        "crates/orbynd/src/routes/crew_tasks_tests.rs, and "
        "web/src/features/crew/runpage/RunPage.test.tsx; Pass 527). App #2984 (merge 726357fc5, "
        "ProofFromCrewCard.tsx, useRunVerify.ts, "
        "web/src/features/crew/runpage/ProofFromCrewCard.test.tsx \u201cproof-verify: verifies "
        "signature on click (verified, unsigned, and 404)\u201d) now ships the PR-page Proof "
        "from Crew card Verify action (\u201cVerified \u00b7 signed at &lt;utc&gt;\u201d, "
        "\u201cNot signed on this device\u201d, mismatch/error handling) and amber Stale check "
        "(proof-stale), leaving only orbyn verify CLI and offline Verify from file Planned "
        f"(label stays Planned). {PIN_2984}.</p>"
    )
    return rep(s, old_tail, new_tail)


PILL = '<span class="cwpv">Planned</span>'

EDITS = [
    ("proof-pr", edit_proof_pr, True, PILL),
    ("proof-same-engine", edit_proof_same_engine, True, PILL),
    ("proof-stale", edit_proof_stale, True, PILL),
    ("proof-failed-verify", edit_proof_failed_verify, True, PILL),
    ("proof-none", edit_proof_none, True, PILL),
    ("proof-narrow-window", edit_proof_narrow_window, True, PILL),
    ("proof-verify", edit_proof_verify, False, PILL),
]


def main():
    t = open(CD, encoding="utf-8", newline="").read()

    if t.count(PIN_2984) == len(EDITS):
        print("Pass 548: already applied (0 changes)")
        sys.exit(0)

    for fid, fn, promote_h2, drop_pill in EDITS:
        t = edit_doc(t, fid, fn, promote_h2=promote_h2, drop_stage_pill=drop_pill)

    assert t.count(PIN_2984) == len(EDITS), t.count(PIN_2984)
    assert "&amp;lt;" not in t and "&amp;gt;" not in t and "&amp;amp;" not in t, "double-escaped entity"

    ids = re.findall(r'<section id="([^"]+)"', t)
    assert len(ids) == len(set(ids)) == 677, (len(ids), len(set(ids)))
    all_ids = re.findall(r'<section\b[^>]*\bid="([^"]+)"', t)
    assert len(all_ids) == len(set(all_ids)), "duplicate section ids"

    bad_bal = [i for i in ids if bal(sec(t, i)) != 0]
    assert bad_bal == EXPECTED_BAD_BAL, ("unexpected bad_bal", bad_bal)

    size_bytes = len(t.encode("utf-8"))
    assert size_bytes < 16_600_000, ("size guard", size_bytes)

    if DRY:
        print(f"dry run ok: {size_bytes} bytes, {len(ids)} sections, bad_bal={bad_bal}")
        sys.exit(0)

    open(CD, "w", encoding="utf-8", newline="").write(t)
    print(f"Pass 548 applied: {size_bytes} bytes, {len(ids)} sections, bad_bal={bad_bal}")


if __name__ == "__main__":
    main()
