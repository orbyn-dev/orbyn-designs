"""Crew follow-up pass (2026-11-14): Engineering 2's rulings (the code wins), then the by-eye pass of every frame changed.

Executed by crew.py (exec in its namespace, after fix_crew_final_pass.py, before build()). Idempotent: crew.py rebuilds the page from its sources, and every edit asserts
that the text it replaces is there. No CSS is added: the page head stays the one pinned by fix_crew_final_pass.py (kit/crew_head_pinned.html), so no other frame is restyled.

RULINGS
1. risk-high-on: the button "Review" is disabled (inert in the preview; in the app it opens the item in the Review queue). "Approve and merge" appears on no frame
   (the one near variant, "approve + merge" on the You node of guard-in-flow, now reads "review + merge"); merging stays a person's action through the Review queue.
2. proof-pr, proof-verify: Planned (Crew has no crew-to-PR link in v1: no table, no route). The PR card, the PR lanes and CI frames of the Flow group are Planned.
3. Areas are the first two folders of a path (web/app, crates/orbyn-core), path only, in digest-daily, escape-*, capacity-coverage-*. The escape log has no backend
   (not built), so every escape-* frame is Planned and, in the nine frames named by Engineering 2, escape counts read "Not measured".
"""
import re

_PLN = '<span class="cwpv">Planned</span>'


def _fu_idx(id_):
    for i, (g, i_, t, d, s) in enumerate(SECTIONS):
        if i_ == id_:
            return i
    raise SystemExit("fix_crew_followup: no section " + id_)


def _fu_get(id_, where):
    return SECTIONS[_fu_idx(id_)][{"t": 2, "d": 3, "s": 4}[where]]


def _fu_put(id_, where, txt):
    i = _fu_idx(id_)
    g, i_, t, d, s = SECTIONS[i]
    SECTIONS[i] = (g, i_, txt if where == "t" else t, txt if where == "d" else d, txt if where == "s" else s)


def _fu_sub(id_, old, new, where="s", count=1):
    txt = _fu_get(id_, where)
    assert txt.count(old) >= 1, ("fix_crew_followup", id_, where, old[:140])
    _fu_put(id_, where, txt.replace(old, new, count))


def _fu_title_planned(id_):
    t = _fu_get(id_, "t")
    assert "(Planned)" not in t, (id_, t)
    _fu_put(id_, "t", t + " (Planned)")


# ============================================================ 1. risk-high-on, guard-in-flow
_fu_sub("risk-high-on", '<span class="btn">Review</span><span class="ghost">Send back to Build</span>',
        '<span class="btn dis" aria-disabled="true">Review</span><span class="ghost">Send back to Build</span>')
_fu_sub("risk-high-on", "Under On, the same change doesn’t merge: it waits for you, with the reasons, and the task says how to switch back to Full.",
        "Under On, the same change doesn’t merge: it waits for you, with the reasons, and the task says how to switch back to Full. "
        "Review is drawn disabled because it does nothing in this preview; in the app it opens the item in the Review queue, and merging stays a person’s action there.", where="d")
_fu_sub("guard-in-flow", '<span class="s">approve + merge</span>', '<span class="s">review + merge</span>')

# ============================================================ 2. Proof from Crew on a PR page, and the PR parts of Flow
_PROOF = ("Planned: Crew has no crew-to-PR link in v1 (no table, no route), so the Proof from Crew card on a pull request page is not built.")
for _id in ("proof-pr", "proof-verify"):
    _fu_sub(_id, 'Proof from Crew<span class="cwpv">Preview</span></h6>', 'Proof from Crew<span class="cwpv">Preview</span>' + _PLN + '</h6>')
    _fu_put(_id, "d", _fu_get(_id, "d") + " " + _PROOF)
    _fu_title_planned(_id)

# proof-verify: the dialog covers the card's label, so the dialog heading carries Planned too
_fu_sub("proof-verify", "<h4>Verify this proof yourself</h4>", "<h4>Verify this proof yourself" + _PLN + "</h4>")

_PRPARTS = ("The pull request parts (the PR card, the PR lanes, CI on the PR and Open the PR) are Planned: Crew has no link to a pull request in v1.")
# the "PR" stop on the strip of artifacts (the PR card) in every Flow frame that draws the strip
FU_FLOW_STRIP = ["flow-task", "flow-artifact-diff", "flow-lanes-many", "flow-offline", "flow-pr-review", "flow-artifact-pruned"]
for _id in FU_FLOW_STRIP:
    _fu_sub(_id, "</i>PR</span>", "</i>PR" + _PLN + "</span>")
# frames that did not say it yet (flow-pr-review already does)
FU_FLOW_DESC = ["flow-task", "flow-artifact-diff", "flow-lanes-many", "flow-skipped", "flow-offline", "flow-artifact-pruned"]
for _id in FU_FLOW_DESC:
    assert "are Planned: Crew has no link to a pull request" not in _fu_get(_id, "d"), _id
    _fu_put(_id, "d", _fu_get(_id, "d") + " " + _PRPARTS)
# the PR review stage row of the skipped-stages table
_fu_sub("flow-skipped", "<b>PR review</b><span>Optional by default</span>", "<b>PR review</b><span>Optional by default" + _PLN + "</span>")
# the dashed PR lanes of flow-pr-review: their own label says Planned (the label is 205 px wide at left:498px; the pill fits in its free row)
_fu_sub("flow-pr-review", '<span class="flab" style="left:498px;top:62px">Dashed lanes: on PR #482</span>',
        '<span class="flab" style="left:498px;top:62px">Dashed lanes: on PR #482' + _PLN + '</span>')

# ============================================================ 3a. escape-*: the escape log is not built, so every escape frame is Planned
_ESC_P = ("Planned: the escape log is not built in v1 (there is no backend for it), so escapes are Not measured and no escape count feeds Autopilot by area.")
_ESC_OLD = "Proposed: the final shape comes with the escape log slice. There is no backend for it in the beta."
_ESC_SAMPLE = " The counts drawn here are samples of the target, not measurements."
FU_ESCAPE = [i_ for g, i_, t, d, s in SECTIONS if i_.startswith("escape-")]
FU_ESC_FIXED = ["escape-report", "escape-detail", "escape-detail-tooling", "escape-create-check-tooling", "escape-settings"]
assert len(FU_ESCAPE) == 17, FU_ESCAPE
for _id in FU_ESCAPE:
    _d = _fu_get(_id, "d")
    _extra = "" if _id in FU_ESC_FIXED or _id == "escape-create-check" else _ESC_SAMPLE
    if _ESC_OLD in _d:
        _fu_put(_id, "d", _d.replace(_ESC_OLD, _ESC_P + _extra))
    else:
        _fu_put(_id, "d", _d + " " + _ESC_P + _extra)
    _fu_title_planned(_id)

# the label inside the frame, at the escape feature's own heading
for _id in ("escape-log", "escape-possible", "escape-empty", "escape-low-sample", "escape-error", "escape-narrow-panel", "escape-narrow-window"):
    _fu_sub(_id, "Escape log</b>", "Escape log</b>" + _PLN)
for _id in ("escape-detail", "escape-detail-tooling", "escape-check-invalid"):
    _fu_sub(_id, '<span style="color:var(--t3)">Escape log</span>', '<span style="color:var(--t3)">Escape log</span>' + _PLN)
_fu_sub("escape-report", "<h4>Mark this merge as an escape</h4>", "<h4>Mark this merge as an escape" + _PLN + "</h4>")
_fu_sub("escape-create-check", "<h4>Propose a check from this revert</h4>", "<h4>Propose a check from this revert" + _PLN + "</h4>")
_fu_sub("escape-create-check-tooling", "<h4>Propose a check from this escape</h4>", "<h4>Propose a check from this escape" + _PLN + "</h4>")
_fu_sub("escape-settings", 'Crew › Escapes<span class="cwpv">Preview</span></h3>', 'Crew › Escapes<span class="cwpv">Preview</span>' + _PLN + '</h3>')
_fu_sub("escape-dashboard", 'By engine<span class="t10r">', 'By engine' + _PLN + '<span class="t10r">')
_fu_sub("escape-dashboard", 'By area<span class="t10r">', 'By area' + _PLN + '<span class="t10r">')
for _id in ("escape-route-counts", "escape-route-shifted"):
    _s = _fu_get(_id, "s")
    _m = re.search(r"(Escape counts in [a-z]+/ · last 60 days)</h5>", _s)
    assert _m, _id
    _fu_put(_id, "s", _s[:_m.end(1)] + _PLN + _s[_m.end(1):])

# ============================================================ 3b. the nine frames named by Engineering 2
# ---- digest-daily
_fu_sub("digest-daily", "<p>Auth moved from Full to On at 15:36", "<p>web/auth moved from Full to On at 15:36")

# ---- the Review queue behind two dialogs (escape-report, escape-create-check-tooling)
for _id in ("escape-report", "escape-create-check-tooling"):
    _fu_sub(_id, "crew/login-limit · auth/login.ts", "crew/login-limit · web/auth/login.ts")
    _fu_sub(_id, "Auth is on On: 2 reverts in 14 days", "web/auth is on On: 2 reverts in 14 days")
    _fu_sub(_id, "crew/redirect-impl · auth/redirect.ts", "crew/redirect-impl · web/auth/redirect.ts")
    _fu_sub(_id, "Sonnet 5.5 · docs/login.md", "Sonnet 5.5 · docs/guides/login.md")
    _fu_sub(_id, "<b>Claude Code · Sonnet 5.5 · auth/</b>", "<b>Claude Code · Sonnet 5.5 · web/auth</b>")

# ---- escape-create-check (the sibling of the tooling frame, not on the list: same area line)
_fu_sub("escape-create-check", "<b>Claude Code · Sonnet 5.5 · auth/</b>", "<b>Claude Code · Sonnet 5.5 · web/auth</b>")

# ---- escape-report
_fu_sub("escape-report", "A revert already counts. Crew counts it against the engine, model and area, and offers to propose a check.",
        "A revert is already in the log. Crew records it against the engine, model and area, and offers to propose a check.")
_fu_sub("escape-report", "It starts counting at once, and shows in the escape log, the dashboard and Autopilot by area. You can remove it later with Not an escape.",
        "It is added to the escape log at once. Escape counts are Not measured, so it changes no count in the dashboard or in Autopilot by area. You can remove it later with Not an escape.")
_fu_sub("escape-report", "It counts at once, and the dialog says where it will show.",
        "It is added to the escape log at once, and the dialog says that escape counts are Not measured.", where="d")

# ---- escape-detail
_fu_sub("escape-detail", "the check, what it counts against with the sample (2 escapes in 21 merges for this engine, 2 in 9 in auth/, too few for a rate), and where the count is used.",
        "the check, what it counts against (the engine, the model and the area web/auth), the escape counts, which read Not measured, and where the counts are used.", where="d")
_fu_sub("escape-detail", "<span>Area</span><b>auth/</b>", "<span>Area</span><b>web/auth</b>")
_fu_sub("escape-detail", "<span>This engine, last 60 days</span><b>2 escapes in 21 merges · 10%</b><span>In auth/, by this engine</span><b>2 escapes in 9 merges · too few for a rate</b>",
        "<span>This engine, last 60 days</span><b>Not measured</b><span>In web/auth, by this engine</span><b>Not measured</b>")
_fu_sub("escape-detail", "The Route card, as a tie-break between engines that suit a task equally, and Autopilot by area, where auth/ is on On after 2 reverts in 14 days.",
        "Escape counts are Not measured, so none is used yet. Autopilot by area counts merges and reverts, not escapes: web/auth is on On after 2 reverts in 14 days.")

# ---- escape-detail-tooling
_fu_sub("escape-detail-tooling", "it counted at once (and moved auth/ from Full to On, as Autopilot by area says).",
        "it is recorded in the log. Escapes are Not measured, so it adds to no count and does not move web/auth: Autopilot by area counts merges and reverts, not escapes.", where="d")
_fu_sub("escape-detail-tooling", "From the item’s menu. It counted from this moment: auth/ then had 1 revert and 1 escape in 14 days.",
        "From the item’s menu. It is recorded here; escape counts are Not measured.")
_fu_sub("escape-detail-tooling", "<b>auth/ moved from Full to On</b><small>The circuit breaker used the count.",
        "<b>web/auth moved from Full to On</b><small>The circuit breaker counted 2 reverts in 14 days, in 9 merges. This escape was not reverted, so it did not count.")
_fu_sub("escape-detail-tooling", "<span>Area</span><b>auth/</b>", "<span>Area</span><b>web/auth</b>")
_fu_sub("escape-detail-tooling", "<span>This engine, last 60 days</span><b>2 escapes in 21 merges · 10%</b><span>In auth/, by this engine</span><b>2 escapes in 9 merges · too few for a rate</b>",
        "<span>This engine, last 60 days</span><b>Not measured</b><span>In web/auth, by this engine</span><b>Not measured</b>")

# ---- escape-settings
_fu_sub("escape-settings", "Each escape counts against the engine, model and area that wrote the merge. Autopilot by area and the Route card read the counts.",
        "Each escape counts against the engine, model and area (the first two folders of a path) that wrote the merge. Escape counts are Not measured, and nothing reads them yet.")

_fu_sub("escape-settings", "Escape counts decide between equal engines when both have", "Escape counts will decide between equal engines when both have")

# ---- capacity-coverage-area
_fu_sub("capacity-coverage-area", "(auth/login.ts: 40 lines in no queue)", "(web/auth/login.ts: 40 lines in no queue)", where="d")
_fu_sub("capacity-coverage-area", "<b>auth/</b></div><div class=\"t14pg\">", "<b>web/auth</b></div><div class=\"t14pg\">")
_fu_sub("capacity-coverage-area", "Open the auth/ changes", "Open the web/auth changes")
for _f in ("redirect", "login", "session", "oauth", "tokens"):
    _fu_sub("capacity-coverage-area", "<b>auth/%s.ts</b>" % _f, "<b>web/auth/%s.ts</b>" % _f)
_fu_sub("capacity-coverage-area", "<b>auth/</b><small>9 merges since", "<b>web/auth</b><small>9 merges since")
_s = _fu_get("capacity-coverage-area", "s")
assert "Review coverage" in _s

# ---- capacity-coverage-gaps
_fu_sub("capacity-coverage-gaps", "Codex · GPT-5.5 · web/</small>", "Codex · GPT-5.5 · web/app</small>")
_fu_sub("capacity-coverage-gaps", "Sonnet 5.5 · docs/</small>", "Sonnet 5.5 · docs/guides</small>")

# ---- capacity-coverage-error
_fu_sub("capacity-coverage-error", '<b class="a">auth/</b>', '<b class="a">web/auth</b>')
_fu_sub("capacity-coverage-error", '<b class="a">docs/</b>', '<b class="a">docs/guides</b>')
_fu_sub("capacity-coverage-error", '<b class="a">web/</b>', '<b class="a">web/app</b>')
