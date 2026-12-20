"""Pass 644 — Reality, Routine approval and Maintenance controls (#3920)."""
from html import escape


def nextgen_frames(*, add, panel, chat_nav, link, face, line, box, controls, field, icon, glyph):
    def back(target="crew-activity", label="Back to Activity"):
        return f'<a class="cng-back" href="#{target}">← {escape(label)}</a>'

    def activity_shell(key, title, content):
        return panel(key, title, content, "work", "crew-team")

    def tag(text, tone=""):
        cls = "cng-tag" + (f" cng-tag-{tone}" if tone else "")
        return f'<span class="{cls}">{escape(text)}</span>'

    def button(label, tone="", *, attrs="", kind="button"):
        cls = "cng-btn" + (f" cng-btn-{tone}" if tone else "")
        return f'<button type="{kind}" class="{cls}"{attrs}>{escape(label)}</button>'

    def text_input(label, name, value="", *, placeholder="", required=False, span=False, attrs=""):
        req = " required" if required else ""
        ph = f' placeholder="{escape(placeholder)}"' if placeholder else ""
        val = f' value="{escape(value)}"' if value else ""
        cls = "cng-field cng-span" if span else "cng-field"
        return (f'<label class="{cls}">{escape(label)}'
                f'<input class="cng-input" name="{escape(name)}"{val}{ph}{req}{attrs}></label>')

    def select_input(label, name, options, *, selected=None, span=False, attrs=""):
        opts = ""
        for value, text in options:
            sel = " selected" if value == selected else ""
            opts += f'<option value="{escape(value)}"{sel}>{escape(text)}</option>'
        cls = "cng-field cng-span" if span else "cng-field"
        return (f'<label class="{cls}">{escape(label)}'
                f'<select class="cng-input" name="{escape(name)}"{attrs}>{opts}</select></label>')

    def checkbox(label, name="", *, checked=False, attrs=""):
        chk = " checked" if checked else ""
        return (f'<label class="cng-toggle-row"><input type="checkbox" name="{escape(name)}"{chk}{attrs}>'
                f'{escape(label)}</label>')

    def notes(text):
        return f'<p class="cng-muted cng-foot-note">{text}</p>'

    # ---------------------------------------------------------------- Parallel Reality Testing
    start_form = (
        '<div class="cng-section" data-reality="start">'
        '<div class="cng-card cng-card-surface">'
        '<div class="cng-line"><strong class="cng-lead">Start a Parallel Reality run</strong>'
        + button("Close", attrs=' aria-expanded="true"') + '</div>'
        '<form class="cng-form" aria-label="Start a Parallel Reality run" data-reality-form="start">'
        + text_input("Title", "title", "Compare index structures", required=True)
        + text_input("Requirement", "requirement", "Speed up search queries under 50ms", required=True)
        + text_input("Base revision", "baseRevision", "a41c9e2", required=True)
        + text_input("Fixture digest", "fixtureDigest", "fixture-e421c7", required=True)
        + text_input("Time budget (seconds)", "timeBudgetSecs", "600", required=True, attrs=' type="number" min="1"')
        + text_input("Spend budget (cents)", "spendBudgetCents", "0", required=True, attrs=' type="number" min="0"')
        + text_input("Candidate 1 label", "candidateLabel", "BTree index", required=True)
        + text_input("Candidate 1 branch", "candidateBranch", "reality/btree", required=True, placeholder="reality/candidate-a")
        + text_input("Candidate 1 worktree path (optional)", "candidatePath", "worktrees/atlas-btree", placeholder="worktrees/atlas-btree")
        + text_input("Candidate 2 label", "candidateLabel", "Hash index", required=True)
        + text_input("Candidate 2 branch", "candidateBranch", "reality/hash", required=True, placeholder="reality/candidate-b")
        + text_input("Candidate 2 worktree path (optional)", "candidatePath", "worktrees/atlas-hash", placeholder="worktrees/atlas-hash")
        + '<div class="cng-row cng-gates">'
        + checkbox("Require offline compatibility", "requireOffline")
        + checkbox("Require accessibility", "requireAccessibility")
        + '</div>'
        + '<div class="cng-actions">' + button("Start run", "primary", kind="submit") + '</div>'
        + '</form></div>'
        + '<p class="cng-muted">A run starts Proposed with both candidates queued. Nothing runs until Start run; Close returns to Compare evidence.</p>'
        + '</div>'
    )
    add("Crew", "crew-reality-start", "Compare evidence · Start a Parallel Reality run",
        "Activity → Compare evidence destination (#3920, coordinates with #3805): Start comparison opens the Start a Parallel Reality run form in place. Fields: Title, Requirement, Base revision, Fixture digest, Time budget (seconds), Spend budget (cents), Candidate 1/2 label, branch and optional worktree path, Require offline compatibility and Require accessibility toggles, Start run / Close. Fictional Atlas values; Light/Dark/Dim; narrow in crew-reality-start-narrow.",
        activity_shell("crew-reality-start", "Compare evidence", back() + start_form))
    add("Crew", "crew-reality-start-narrow", "Compare evidence · Start a Parallel Reality run narrow",
        "420 px narrow Compare evidence destination with the same Start a Parallel Reality run fields, gates and Start run / Close actions stacked in one column with no sideways scroll. Light/Dark/Dim.",
        activity_shell("crew-reality-start", "Compare evidence", back() + start_form), narrow=True)

    matrix_rows = [
        ("Hard gates", tag("Fail · 0/4", "red"), tag("Fail · 0/4", "red")),
        ("p95 latency", "—", "—"),
        ("Peak memory", "—", "—"),
        ("Migration", '<span class="cng-red-txt">Fail</span>', '<span class="cng-red-txt">Fail</span>'),
        ("Offline", tag("N/A", "muted"), tag("N/A", "muted")),
        ("Accessibility", tag("N/A", "muted"), tag("N/A", "muted")),
        ("Security", '<span class="cng-red-txt">Fail</span>', '<span class="cng-red-txt">Fail</span>'),
    ]
    matrix_body = "".join(
        f'<tr><th scope="row">{escape(label)}</th><td>{a}</td><td>{b}</td></tr>'
        for label, a, b in matrix_rows)
    gate_placeholder = '{"unmetered":true,"tests":{...},"migration":{...},"security":{...}}'
    bind_import = (
        '<div class="cng-section" data-reality="bind-import" data-binding-state="bound" data-gate-profile="optional">'
        '<div class="cng-card cng-card-surface" role="status" aria-label="Comparison outcome">'
        '<div class="cng-line"><h3 class="cng-title">Comparison running</h3><div class="cng-tags">'
        + tag("Base rev a41c9e2", "muted") + tag("Fixture fixture-e421c7", "muted") + '</div></div>'
        + '<p class="cng-body">Compare the reported results for this base revision and fixture. Speed up search queries under 50ms</p></div>'
        '<div class="cng-card cng-card-surface">'
        '<div class="cng-line"><strong class="cng-lead">Parallel Reality Testing · Candidate matrix</strong>'
        + tag("2 candidates", "muted") + '</div>'
        '<div class="cng-table-wrap"><table class="cng-table" aria-label="Candidate comparison matrix">'
        '<thead><tr><th scope="col">Check / Metric</th><th scope="col">BTree index</th><th scope="col">Hash index</th></tr></thead>'
        '<tbody>' + matrix_body + '</tbody></table></div>'
        '<div class="cng-bucket"><strong>Trade-off summary</strong><p class="cng-body">No trade-off summary recorded yet.</p></div>'
        '<div class="cng-actions">' + button("Inspect BTree index") + button("Inspect Hash index") + button("Cancel", "danger") + '</div>'
        '</div>'
        '<div class="cng-card cng-card-surface cng-disclosure cng-open">'
        '<div class="cng-disclosure-summary" aria-expanded="true">Bind and import Counterexamples measurements</div>'
        '<div class="cng-stack">'
        '<form class="cng-form" aria-label="Bind comparison to Compare index structures" data-reality-form="bind">'
        + text_input("Comparison ID", "comparisonId", "cmp-index-7", required=True)
        + text_input("Comparison candidate ID for BTree index", "comparisonCandidateId", "cmp-a", required=True)
        + text_input("Comparison candidate ID for Hash index", "comparisonCandidateId", "cmp-b", required=True)
        + '<div class="cng-actions">' + button("Bind comparison", kind="submit") + '</div>'
        + '<p class="cng-wide cng-muted" role="status" aria-label="Reality binding">Bound comparison '
        + '<span class="cng-mono">cmp-index-7</span> · bound · digest <span class="cng-mono">7f3a9c2e1b4d…</span></p>'
        + '</form>'
        '<form class="cng-form" aria-label="Import measurements for Compare index structures" data-reality-form="import">'
        + text_input("Bound comparison ID", "comparisonId", "cmp-index-7", required=True)
        + '<label class="cng-field cng-span">Independent gate profile JSON (optional)'
        + f'<textarea class="cng-textarea" name="gateProfile" placeholder="{escape(gate_placeholder)}"></textarea></label>'
        + '<p class="cng-wide cng-muted">Invalid JSON shows <b>Gate profile must be valid JSON.</b> and leaves the run proposed.</p>'
        + '<div class="cng-actions">' + button("Import measurements", "primary", kind="submit") + '</div>'
        + '</form></div></div>'
        '<p class="cng-muted">Import is atomic; a refusal keeps the run proposed and writes no candidates. Unmeasured optional gates read N/A; a required unmeasured gate reads Unknown, never Fail.</p>'
        + '</div>'
    )
    add("Crew", "crew-reality-bind-import", "Compare evidence · Bind and import measurements",
        "Activity → Compare evidence proposed-run destination (#3920, coordinates with #3805): Comparison running banner, candidate matrix with unmeasured optional Offline/Accessibility gates N/A (never Fail), Inspect candidate and Cancel actions, then Bind and import Counterexamples measurements with Comparison ID, candidate map fields, Bind comparison status/digest, Bound comparison ID, Independent gate profile JSON (optional) textarea and Import measurements. Invalid JSON shows Gate profile must be valid JSON. Fictional Atlas values; Light/Dark/Dim; narrow in crew-reality-bind-import-narrow.",
        activity_shell("crew-reality-bind-import", "Compare evidence", back() + bind_import))
    add("Crew", "crew-reality-bind-import-narrow", "Compare evidence · Bind and import narrow",
        "420 px narrow Compare evidence destination with the same Comparison running banner, candidate matrix, Inspect/Cancel actions, bind form, binding status and gate-profile JSON import form; fields stack, table wraps, no sideways scroll. Light/Dark/Dim.",
        activity_shell("crew-reality-bind-import", "Compare evidence", back() + bind_import), narrow=True)

    # ---------------------------------------------------------------- Conditional Routines
    buckets = [
        ("Ledger outcomes", "1 verified", "", "3 checks passed · current head a41c9e2 · Fresh: Unit, types and lint checks passed on the current head."),
        ("Unresolved blockers", "1 blocker", "amber", "Approval needed: Check design drift: Routine paused before mutating step at revision a41c9e2 (hop 0)."),
        ("Challenged decisions", "1 challenged", "amber", "Theme rule v1: Challenged by offline restart replay."),
        ("Paused checkpoints", "1 paused", "amber", "Routine chain paused: Builder restart interrupted · turn-budget paused has an explicit Continue."),
        ("Discovered regressions", "0 regressions", "", "None recorded."),
    ]
    bucket_html = "".join(
        '<div class="cng-bucket"><div class="cng-line"><strong>' + escape(label) + '</strong>'
        + tag(count, tone) + f'</div><p class="cng-muted">{escape(summary)}</p></div>'
        for label, count, tone, summary in buckets)
    briefing_card = (
        '<div class="cng-card cng-card-surface" data-briefing="return-briefing">'
        '<div class="cng-line"><h3 class="cng-title">Return Briefing</h3><div class="cng-tags">'
        + tag("LLM-free · Ledger only") + tag("2026-11-07T15:00:00Z", "muted") + '</div></div>'
        '<p class="cng-muted">Deterministic summary compiled directly from verified ledger events. Zero generative text.</p>'
        '<div class="cng-stack">' + bucket_html + '</div>'
        '<div class="cng-bucket"><strong>Recommended next actions</strong><ul class="cng-list">'
        '<li class="cng-muted">Review paused routine confirmation</li></ul></div></div>'
    )
    paused_card = (
        '<div class="cng-card cng-card-amber" role="status" aria-label="Conditional routine chain pause" data-routine="rt-review" data-routine-status="paused_for_approval">'
        '<div class="cng-line"><strong class="cng-lead">Routine chain paused · Approval needed</strong>'
        + tag("Check design drift", "amber") + '</div>'
        '<p class="cng-body">Conditional guard paused <strong>Check design drift</strong> (compare_design_drift) at revision '
        '<span class="cng-mono">a41c9e2</span> (hop 0). No further routine steps will run until you approve.</p>'
        '<div class="cng-actions">'
        + button("Approve next step", "primary", attrs=' data-routine-action="approve"')
        + button("Stop routine", "danger", attrs=' data-routine-action="stop"') + '</div></div>'
    )
    approval = (
        '<div class="cng-section" data-routine-view="approval">' + briefing_card + paused_card
        + notes("Only an actual <span class=\"cng-mono\">paused_for_approval</span> receipt shows this card; an enabled approval routine that has never paused shows no banner. Approve next step posts <span class=\"cng-mono\">sourceRevision</span>; Stop routine removes the chain. Only the action in flight disables.")
        + '</div>'
    )
    add("Crew", "crew-routine-approval", "While you were away · Routine approval",
        "Activity → While you were away destination (#3920, coordinates with #3805): deterministic Return Briefing buckets and the amber Routine chain paused · Approval needed card shown only for an actual PausedForApproval receipt. Shows routine name tag, actionKind, revision, hop, and the wired Approve next step and Stop routine controls. Fictional Atlas data; Light/Dark/Dim; narrow in crew-routine-approval-narrow.",
        activity_shell("crew-routine-approval", "While you were away", back() + approval))
    add("Crew", "crew-routine-approval-narrow", "While you were away · Routine approval narrow",
        "420 px narrow While you were away destination with the same Return Briefing buckets and paused Routine chain card; Approve next step and Stop routine wrap below the copy with no sideways scroll. Light/Dark/Dim.",
        activity_shell("crew-routine-approval", "While you were away", back() + approval), narrow=True)

    routine_rows = (
        '<ul class="cng-list" aria-label="Routines">'
        '<li class="cng-item" data-routine="rt-review"><div><strong>Check design drift</strong>'
        '<p class="cng-muted">Design change → Compare design drift · Requires approval · Quiet hours 22–06 UTC · Next none</p></div>'
        '<div class="cng-row">' + button("Link next step") + button("Stop routine", "danger") + '</div></li>'
        '<li class="cng-item" data-routine="rt-ci"><div><strong>Review CI fix</strong>'
        '<p class="cng-muted">CI failure → Independent review · No approval required · Next none</p></div>'
        '<div class="cng-row">' + button("Link next step") + button("Stop routine", "danger") + '</div></li></ul>'
    )
    create_form = (
        '<div class="cng-section" data-routine-view="create">'
        '<div class="cng-card cng-card-surface">'
        '<div class="cng-line"><strong class="cng-lead">Routines</strong>' + button("Close", attrs=' aria-expanded="true"') + '</div>'
        '<p class="cng-muted">Conditional routines run only when a trigger matches, stop at approval or quiet hours, and never grant permission.</p>'
        + routine_rows + '</div>'
        '<div class="cng-card cng-card-surface">'
        '<div class="cng-line"><strong class="cng-lead">New routine</strong>' + tag("Design-ahead destination", "muted") + '</div>'
        '<form class="cng-form" aria-label="New routine" data-routine-form="create">'
        + text_input("Name", "name", "Nightly smoke check", required=True)
        + select_input("Trigger", "triggerKind", [("design_change", "Design change"), ("ci_failure", "CI failure"), ("dependency_update", "Dependency update"), ("decision_challenged", "Decision challenged"), ("schedule", "Schedule")], selected="schedule")
        + select_input("Action", "actionKind", [("compare_design_drift", "Compare design drift"), ("run_visual_check", "Run visual check"), ("prepare_correction", "Prepare correction"), ("independent_review", "Independent review"), ("prepare_linked_pr", "Prepare linked PR"), ("revalidate_feature", "Revalidate feature")], selected="revalidate_feature")
        + select_input("Next routine", "nextRoutineId", [("", "None (end chain)"), ("rt-review", "Check design drift"), ("rt-ci", "Review CI fix")], selected="")
        + text_input("Quiet hours start (UTC)", "quietHoursStart", "22", attrs=' type="number" min="0" max="23"')
        + text_input("Quiet hours end (UTC)", "quietHoursEnd", "06", attrs=' type="number" min="0" max="23"')
        + '<div class="cng-row cng-gates">' + checkbox("Require approval", "requiresApproval", checked=True) + checkbox("Enabled", "enabled", checked=True) + '</div>'
        + '<p class="cng-wide cng-muted">Require approval defaults on; mutating actions always require approval. Quiet hours use both fields or neither, 0–23 UTC, and start must differ from end. Links are cycle-checked.</p>'
        + '<div class="cng-actions">' + button("Cancel") + button("Create routine", "primary", kind="submit") + '</div>'
        + '</form></div></div>'
    )
    add("Crew", "crew-routine-create", "While you were away · New routine",
        "Activity → While you were away → Routines destination (#3920, routine create): existing routine chains with Link next step / Stop routine, then the inline New routine form with Name, Trigger, Action, Next routine, Quiet hours start/end (UTC), Require approval and Enabled toggles, Cancel and Create routine. Approval defaults on and mutating actions always require approval; quiet hours both or neither, 0–23 UTC, start differs from end. Fictional Atlas routines; Light/Dark/Dim; narrow in crew-routine-create-narrow.",
        activity_shell("crew-routine-create", "While you were away", back() + create_form))
    add("Crew", "crew-routine-create-narrow", "While you were away · New routine narrow",
        "420 px narrow While you were away destination with the same Routines list and New routine form fields, toggles, Cancel and Create routine stacked in one column; no sideways scroll. Light/Dark/Dim.",
        activity_shell("crew-routine-create", "While you were away", back() + create_form), narrow=True)

    link_form = (
        '<div class="cng-section" data-routine-view="link">'
        '<div class="cng-card cng-card-surface">'
        '<div class="cng-line"><strong class="cng-lead">Routines</strong>' + tag("Design-ahead destination", "muted") + '</div>'
        '<ul class="cng-list" aria-label="Routines">'
        '<li class="cng-item" data-routine="rt-review"><div><strong>Check design drift</strong>'
        '<p class="cng-muted">Design change → Compare design drift · Requires approval · Quiet hours 22–06 UTC · Next none</p></div>'
        '<div class="cng-row">' + button("Link next step") + button("Stop routine", "danger") + '</div>'
        '<form class="cng-form cng-wide" aria-label="Link next routine for Check design drift" data-routine-form="link">'
        + select_input("Next routine", "nextRoutineId", [("", "None (end chain)"), ("rt-ci", "Review CI fix"), ("rt-nightly", "Nightly smoke check")], selected="rt-ci")
        + '<div class="cng-span cng-chain" aria-label="Routine chain preview"><span>Check design drift</span>'
        '<span class="cng-chain-arrow" aria-hidden="true">→</span><span>Review CI fix</span></div>'
        + '<div class="cng-actions">' + button("Cancel") + button("Link next routine", "primary", kind="submit") + '</div>'
        + '</form></li>'
        '<li class="cng-item" data-routine="rt-ci"><div><strong>Review CI fix</strong>'
        '<p class="cng-muted">CI failure → Independent review · No approval required · Next none</p></div>'
        '<div class="cng-row">' + button("Link next step") + button("Stop routine", "danger") + '</div></li></ul>'
        + '<p class="cng-muted">Choosing None (end chain) clears the link. A loop is refused before save: <b>routine chain link would create a cycle.</b></p>'
        + '</div></div>'
    )
    add("Crew", "crew-routine-link", "While you were away · Link next routine",
        "Activity → While you were away → Routines link destination (#3920, routine link): Link next step opens the inline Next routine form for Check design drift, with current chain preview Check design drift → Review CI fix and Link next routine / Cancel. Choosing None (end chain) clears the link; static cycle check refuses loops with routine chain link would create a cycle. Fictional Atlas routines; Light/Dark/Dim; narrow in crew-routine-link-narrow.",
        activity_shell("crew-routine-link", "While you were away", back() + link_form))
    add("Crew", "crew-routine-link-narrow", "While you were away · Link next routine narrow",
        "420 px narrow While you were away destination with the same Routines rows and inline Next routine form, chain preview, Cancel and Link next routine actions stacked with no sideways scroll. Light/Dark/Dim.",
        activity_shell("crew-routine-link", "While you were away", back() + link_form), narrow=True)

    # ---------------------------------------------------------------- Continuous Feature Maintenance
    features = [
        ("feat-prefs", "Preferences survive restart", "1 bound decision · 1 check · rev a41c9e2", "Verified", "", True, True),
        ("feat-format", "New format not checked", "0 bound decisions · 0 checks", "At risk", "amber", True, False),
        ("feat-fixture", "Previous fixture changed", "0 bound decisions · 0 checks", "Invalidated", "red", True, False),
        ("feat-smoke", "Smoke test passed", "1 bound decision · 1 check · rev a41c9e2", "Restored", "", True, True),
    ]

    def feature_rows(*, paused=False):
        rows = ""
        for fid, title, meta, health, tone, watcher_on, has_decisions in features:
            repair = health in ("At risk", "Invalidated")
            watcher_button = ("Resume watcher" if paused or not watcher_on else "Pause watcher")
            actions = button(watcher_button)
            if repair:
                actions += button("Propose bounded repair", "primary" if health == "Invalidated" else "")
            if has_decisions:
                actions += '<a class="cng-btn cng-btn-quiet" href="#crew-feature-bound-decision">View bound decision</a>'
            rows += (
                f'<li class="cng-item" data-feature="{fid}" data-health="{escape(health.lower().replace(" ", "_"))}">'
                f'<div><strong>{escape(title)}</strong><p class="cng-muted">{escape(meta)}</p></div>'
                f'<div class="cng-row">{tag(health, tone)}{actions}</div></li>'
            )
        return '<ul class="cng-list" aria-label="Maintained features">' + rows + '</ul>'

    register_form = (
        '<div class="cng-disclosure cng-open">'
        '<div class="cng-disclosure-summary" aria-expanded="true">Register feature</div>'
        '<form class="cng-form" aria-label="Register feature watcher" data-feature-form="register">'
        + text_input("Feature key", "featureKey", "csv-export", required=True)
        + text_input("Title", "title", "Invoice CSV export", required=True)
        + text_input("Bound paths", "boundPaths", "export/csv.ts", placeholder="src/theme.ts, export/csv.ts")
        + text_input("Bound design frames", "boundDesignFrames", "crew-activity", placeholder="crew-activity")
        + text_input("Bound check IDs", "boundCheckIds", "chk-export", placeholder="check-id")
        + text_input("Bound decision IDs", "boundDecisionIds", "dec-export", placeholder="decision-id")
        + '<div class="cng-actions">' + button("Register watcher", "primary", kind="submit") + '</div>'
        + '</form></div>'
    )
    controls_card = (
        '<div class="cng-section" data-feature-health="controls">'
        '<div class="cng-card cng-card-surface" role="region" aria-label="Continuous Feature Maintenance">'
        '<div class="cng-line"><h3 class="cng-title">Continuous Feature Maintenance</h3>'
        '<label class="cng-toggle-row" data-bulk-watcher="false"><input type="checkbox" name="pauseAll">Pause watcher</label></div>'
        '<p class="cng-muted">Reversible pause stops scheduled checks while preserving all bound decisions and recorded evidence.</p>'
        + feature_rows() + register_form + '</div>'
        + notes("All watchers are on in this state. Bulk Pause watcher is one atomic request for every feature; per-row watcher controls and Register watcher use the same destination. Fictional Atlas features.")
        + '</div>'
    )
    add("Crew", "crew-feature-health-controls", "Feature health · Controls and register form",
        "Activity → Feature health destination (#3920, coordinates with #3805): Continuous Feature Maintenance with all watchers on, bulk Pause watcher checkbox, per-feature Verified / At risk / Invalidated / Restored badges, Pause watcher, Propose bounded repair on at-risk or invalidated features, View bound decision when bound decisions exist, and the expanded Register feature form (Feature key, Title, Bound paths, Bound design frames, Bound check IDs, Bound decision IDs, Register watcher). Fictional Atlas features; Light/Dark/Dim; narrow in crew-feature-health-controls-narrow.",
        activity_shell("crew-feature-health-controls", "Feature health", back() + controls_card))
    add("Crew", "crew-feature-health-controls-narrow", "Feature health · Controls and register form narrow",
        "420 px narrow Feature health destination with the same Continuous Feature Maintenance rows, bulk Pause watcher checkbox, per-row controls, View bound decision and Register feature fields stacked with no sideways scroll. Light/Dark/Dim.",
        activity_shell("crew-feature-health-controls", "Feature health", back() + controls_card), narrow=True)

    paused_card_fh = (
        '<div class="cng-card cng-card-surface" role="status" aria-label="Watcher paused">'
        '<div class="cng-line"><strong>Watcher paused · Evidence preserved</strong>' + button("Resume watcher") + '</div>'
        '<p class="cng-muted">2 bound decisions and 2 check records remain intact on this device while paused.</p></div>'
    )
    paused_view = (
        '<div class="cng-section" data-feature-health="paused">'
        '<div class="cng-card cng-card-surface" role="region" aria-label="Continuous Feature Maintenance">'
        '<div class="cng-line"><h3 class="cng-title">Continuous Feature Maintenance</h3>'
        '<label class="cng-toggle-row" data-bulk-watcher="true"><input type="checkbox" name="pauseAll" checked>Pause watcher</label></div>'
        '<p class="cng-muted">Reversible pause stops scheduled checks while preserving all bound decisions and recorded evidence.</p>'
        + feature_rows(paused=True)
        + '<div class="cng-disclosure"><div class="cng-disclosure-summary">Register feature</div></div></div>'
        + paused_card_fh
        + notes("Bulk pause updates every watcher in one atomic request so it cannot race per-row writes. Register feature stays available; Resume watcher restores all watchers.")
        + '</div>'
    )
    add("Crew", "crew-feature-health-paused", "Feature health · Watcher paused",
        "Activity → Feature health destination (#3920, coordinates with #3805): bulk Pause watcher checked, every feature row shows Resume watcher, bounded repair and View bound decision stay available, and Watcher paused · Evidence preserved reports 2 bound decisions and 2 check records intact on this device. Register feature collapses. Fictional Atlas features; Light/Dark/Dim; narrow in crew-feature-health-paused-narrow.",
        activity_shell("crew-feature-health-paused", "Feature health", back() + paused_view))
    add("Crew", "crew-feature-health-paused-narrow", "Feature health · Watcher paused narrow",
        "420 px narrow Feature health destination with the same paused watcher rows, Resume watcher controls and Watcher paused · Evidence preserved card with no sideways scroll. Light/Dark/Dim.",
        activity_shell("crew-feature-health-paused", "Feature health", back() + paused_view), narrow=True)

    bound_decision = (
        '<div class="cng-section" data-bound-decision="dec-theme" data-feature="feat-prefs">'
        '<div class="cng-card cng-card-surface">'
        '<div class="cng-line"><strong class="cng-lead">Explore consequences · Project rules</strong>' + tag("1 bound decision", "muted") + '</div>'
        '<p class="cng-muted">Opened from Preferences survive restart · Feature health. Rule edits stay in Explore consequences; Back returns to Feature health.</p>'
        '<div class="cng-bucket" role="region" aria-label="Bound project rule">'
        '<div class="cng-line"><strong>Keep explicit choices</strong><div class="cng-tags">'
        + tag("Project rule") + tag("v1", "muted") + tag("Evidence: Verified") + '</div></div>'
        '<p class="cng-body">Only use the team default when there is no saved choice.</p>'
        '<p class="cng-muted">notifications · Revision a41c9e2 · Bound decision dec-theme</p>'
        '<div class="cng-actions">' + button("Revise rule", "quiet") + button("Delete", "quiet") + '</div></div>'
        '<div class="cng-actions">' + link("Open Explore consequences", "crew-futures-entry", "cng-btn") + link("Back to Feature health", "crew-feature-health-controls", "cng-btn") + '</div>'
        '</div>'
        + notes("View bound decision opens the matching project rule for the feature's bound decision ID. With several bound decisions each rule is listed and opens in Explore consequences; Feature health never edits decisions.")
        + '</div>'
    )
    add("Crew", "crew-feature-bound-decision", "Feature health · Bound decision destination",
        "Destination for Feature health → View bound decision (#3920): the bound project rule Keep explicit choices (dec-theme) opens in Explore consequences · Project rules with Project rule, v1, Evidence: Verified, rule text, domain, revision and Revise rule / Delete, plus Back to Feature health and Open Explore consequences → crew-futures-entry. Multiple bound decisions list each matching rule; Feature health never edits decisions. Fictional Atlas rule; Light/Dark/Dim; narrow in crew-feature-bound-decision-narrow.",
        activity_shell("crew-feature-bound-decision", "Bound decision", back("crew-feature-health-controls", "Back to Feature health") + bound_decision))
    add("Crew", "crew-feature-bound-decision-narrow", "Feature health · Bound decision narrow",
        "420 px narrow bound decision destination with the same project rule, evidence tags, Revise rule / Delete actions and Back to Feature health link; rows wrap with no sideways scroll. Light/Dark/Dim.",
        activity_shell("crew-feature-bound-decision", "Bound decision", back("crew-feature-health-controls", "Back to Feature health") + bound_decision), narrow=True)

    # ---------------------------------------------------------------- Inbox repair proposal
    repair_row = (
        '<div class="scope-row"><label>Scope <select aria-label="Inbox scope" data-scope>'
        '<option value="inbox">All projects</option>'
        '<option value="inbox-project" selected>Atlas</option>'
        '<option value="inbox-docs">Atlas docs</option></select></label>'
        + link("Return to chat", "chat-live") + '</div>'
        '<div class="cng-inbox-chips" role="group" aria-label="Filter needs you">'
        '<button type="button" class="cng-chip" aria-pressed="false">Needs you <span>4</span></button>'
        '<button type="button" class="cng-chip" aria-pressed="false">Approvals <span>2</span></button>'
        '<button type="button" class="cng-chip" aria-pressed="false">Main <span>1</span></button>'
        '<button type="button" class="cng-chip" aria-pressed="true">Repairs <span>1</span></button></div>'
        '<div class="cng-card cng-card-surface cng-inbox-row" role="listitem" data-needs-kind="repair" data-service-kind="repair_proposal" data-service-id="prop-format" data-feature="feat-format">'
        '<div class="cng-line"><div class="cng-inbox-title"><span class="cng-chev" aria-hidden="true">›</span>'
        '<div><strong>New format not checked</strong><div class="cng-tags">'
        '<span class="cng-tag cng-tag-amber">Waiting on you</span>'
        + tag("Atlas", "muted") + tag("Feature health", "muted") + '</div></div></div>'
        '<a class="cng-btn cng-btn-primary" href="#crew-feature-health-controls">View feature health</a></div>'
        '<p class="cng-body">bounded repair proposal authorized; independent review required before restoration.</p>'
        '</div>'
        '<p class="cng-muted">Repairs filters open repair_proposal rows. Repair proposals are not dismissible; they close when passing revalidation restores the feature, and View feature health opens Activity → Feature health.</p>'
    )
    add("Work", "inbox-repair-proposal", "Inbox · Repair proposal",
        "Inbox destination (#3920, coordinates with #3805): kind chips Needs you 4, Approvals 2, Main 1 and Repairs 1 with Repairs selected; one repair_proposal row New format not checked with Waiting on you, Atlas, Feature health, the service reason bounded repair proposal authorized; independent review required before restoration., and View feature health primary action opening Activity → Feature health. Not dismissible; closes when passing revalidation restores the feature. Light/Dark/Dim; narrow in inbox-repair-proposal-narrow.",
        panel("inbox-repair-proposal", "Inbox", repair_row, count="4", project_count=True))
    add("Work", "inbox-repair-proposal-narrow", "Inbox · Repair proposal narrow",
        "420 px narrow Inbox with the same kind chips (Repairs selected) and repair_proposal row; title, tags, reason and View feature health wrap without sideways scroll. Light/Dark/Dim.",
        panel("inbox-repair-proposal-narrow", "Inbox", repair_row, count="4", project_count=True), narrow=True)

    # ---------------------------------------------------------------- Destination specs
    def spec_row(control, surface, action, result):
        return f'<tr><td><b>{control}</b></td><td>{surface}</td><td>{action}</td><td>{result}</td></tr>'

    spec_rows = "".join([
        spec_row("Start comparison",
                 link("Activity → Compare evidence", "crew-reality-compare") + ' · ' + link("crew-reality-start", "crew-reality-start"),
                 'Start run → <span class="cng-mono">POST /api/crew/projects/{id}/reality</span> with Title, Requirement, Base revision, Fixture digest, time and spend budgets, two candidate label/branch/optional worktree fields and Require offline compatibility / Require accessibility.',
                 'New Proposed run appears as Comparison running with two candidates. Nothing starts until Start run; Close returns to Compare evidence.'),
        spec_row("Bind and import",
                 link("Activity → Compare evidence", "crew-reality-compare") + ' · ' + link("crew-reality-bind-import", "crew-reality-bind-import"),
                 'Bind comparison → <span class="cng-mono">POST /api/crew/projects/{id}/reality/{run_id}/bind</span> with comparisonId and candidateMap; Import measurements → <span class="cng-mono">POST /api/crew/projects/{id}/reality/{run_id}/import</span> with comparisonId and optional gateProfile JSON.',
                 'Binding shows Bound comparison · state · digest. Optional gate profile runs tests, migration and security (and optional offline/accessibility/metrics) at each bound candidate commit. Invalid JSON shows Gate profile must be valid JSON. Refusal leaves the run proposed. Unmeasured optional gates N/A; required unmeasured Unknown, never Fail.'),
        spec_row("Routine approval",
                 link("Activity → While you were away", "crew-return-briefing") + ' · ' + link("crew-routine-approval", "crew-routine-approval"),
                 'Approve next step → <span class="cng-mono">POST /api/crew/projects/{id}/routines/{routine_id}/approve</span> with sourceRevision; Stop routine → <span class="cng-mono">DELETE /api/crew/projects/{id}/routines/{routine_id}</span>.',
                 'Only an actual PausedForApproval receipt shows Routine chain paused · Approval needed. Approval executes that step and continues linked steps behind their own gates; Stop removes the chain. An enabled approval routine that never paused shows no banner.'),
        spec_row("New routine",
                 link("Activity → While you were away → Routines", "crew-return-briefing") + ' · ' + link("crew-routine-create", "crew-routine-create"),
                 'Create routine → <span class="cng-mono">POST /api/crew/projects/{id}/routines</span> with name, triggerKind, actionKind, optional nextRoutineId, requiresApproval, quietHoursStart, quietHoursEnd and enabled.',
                 'New chain appears in Routines. requiresApproval defaults on and mutating actions always require approval. Quiet hours take both fields or neither, 0–23 UTC, start differs from end.'),
        spec_row("Link next routine",
                 link("Activity → While you were away → Routines", "crew-return-briefing") + ' · ' + link("crew-routine-link", "crew-routine-link"),
                 'Link next routine → <span class="cng-mono">POST /api/crew/projects/{id}/routines/{routine_id}/link</span> with nextRoutineId; None (end chain) clears the link.',
                 'Chain preview Check design drift → Review CI fix updates in place. Static cycle check refuses loops with routine chain link would create a cycle. No new route or page.'),
        spec_row("Feature health controls",
                 link("Activity → Feature health", "crew-feature-health") + ' · ' + link("crew-feature-health-controls", "crew-feature-health-controls") + ' · ' + link("crew-feature-health-paused", "crew-feature-health-paused"),
                 'Bulk Pause watcher → one <span class="cng-mono">POST /api/crew/projects/{id}/maintenance/watcher</span> with enabled; per-row Pause/Resume watcher → <span class="cng-mono">POST .../maintenance/features/{id}/watcher</span>; Register watcher → <span class="cng-mono">POST .../maintenance/features</span>; Propose bounded repair → <span class="cng-mono">POST .../maintenance/features/{id}/repair</span>.',
                 'Register feature adds a watcher without asserting a verified revision. Bulk pause is atomic, preserves all bound decisions and recorded evidence, and cannot race per-row writes; Watcher paused · Evidence preserved offers Resume watcher. Bounded repair creates an Inbox repair_proposal.'),
        spec_row("View bound decision",
                 link("Activity → Feature health", "crew-feature-health") + ' · ' + link("crew-feature-bound-decision", "crew-feature-bound-decision"),
                 'View bound decision on a row with bound decisions; opens its matching project rule in Explore consequences · Project rules.',
                 'Project rule shows evidence, revision and Revise rule / Delete with Back to Feature health. Several bound decisions list each matching rule; Feature health never edits decisions.'),
        spec_row("Repair proposal",
                 link("Inbox → Repairs", "inbox-repair-proposal"),
                 'View feature health opens Activity → Feature health for the watched feature; repair_proposal rows are shown under the Repairs chip.',
                 'Row is not dismissible and closes only when passing revalidation restores the feature. Filter counts stay honest; no dismiss action.'),
    ])
    destinations = (
        '<div class="cng-section" data-control-destinations="#3920">'
        '<p class="cng-muted">Every new #3805 control stays inside the existing Activity destinations (While you were away, Compare evidence, Feature health) or Inbox. Existing frames reused: crew-activity, crew-return-briefing, crew-reality-compare, crew-feature-health. No new route, tab or dashboard.</p>'
        '<div class="cng-table-wrap"><table class="cng-dest-table" aria-label="Control destinations">'
        '<thead><tr><th scope="col">Control</th><th scope="col">Where it lives</th><th scope="col">Action and route</th><th scope="col">Result and destination</th></tr></thead>'
        f'<tbody>{spec_rows}</tbody></table></div>'
        '<p class="cng-muted cng-foot-note">Same Orbyn tokens and cng-* classes across Light/Dark/Dim. Narrow frames keep the same copy and hooks with no sideways scroll. Fictional Atlas values only.</p>'
        '</div>'
    )
    add("Crew", "crew-control-destinations", "Controls · Destination specs",
        "Destination specs for the #3920 control family (#3805): Reality start/bind/import with gate-profile form; Routine approve/stop, create and link; Feature health register form, bulk watcher, bounded repair and View bound decision; Inbox repair_proposal row and Repairs filter. Records the route, fields, defaults, disabled/gated behavior, return path and destination frame for each control with no new route, tab or dashboard. Light/Dark/Dim.",
        activity_shell("crew-control-destinations", "Control destinations", back() + destinations))
