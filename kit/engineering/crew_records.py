"""#3863 · Crew project records: checkpoint inspect, expiring grants and Always-On cards."""


def crew_records_frames(*, add, panel):
    def view(key, title, note, content, *, narrow=False):
        add("Crew", key, title, note, panel(key, title, content, "work", "crew-team"), narrow=narrow)

    def detail_list(title, items):
        if items:
            inner = ('<ul class="cng-list" aria-label="' + title + '">'
                     + "".join('<li class="cng-item"><span>' + item + '</span></li>' for item in items)
                     + '</ul>')
        else:
            inner = '<p class="cng-muted">None recorded.</p>'
        return '<div class="cng-stack"><strong class="cng-lead">' + title + '</strong>' + inner + '</div>'

    checkpoint = (
        '<section class="cng-section" aria-label="Continuity and fallback policy">'
        '<div class="cng-card cng-card-amber" role="status" aria-label="Continuity pause" data-checkpoint="ckpt-4f91a2">'
        '<div class="cng-line"><h3 class="cng-title">Continuity paused · PauseForOwner</h3>'
        '<div class="cng-tags"><span class="cng-tag cng-tag-amber">Persisted hold reset</span>'
        '<span class="cng-tag cng-tag-muted">After external action</span></div></div>'
        '<p class="cng-body">Provider quota reached after pushing feat/invoice-export. Crew paused at checkpoint '
        '<span class="cng-mono">ckpt-4f91a2</span> instead of silently swapping models.</p>'
        '<div class="cng-actions"><button type="button" class="cng-btn cng-btn-primary">Resume</button>'
        '<button type="button" class="cng-btn cng-btn-danger">Abandon</button>'
        '<button type="button" class="cng-btn" aria-expanded="true">Inspect checkpoint</button></div>'
        '<div class="cng-stack" role="region" aria-label="Checkpoint details">'
        + detail_list("Completed steps", ["unit tests"])
        + detail_list("Changed files", ["src/export.ts"])
        + detail_list("Remaining tasks", ["open PR"])
        + detail_list("Assumptions", [])
        + detail_list("Verified evidence", ["48/48 tests"])
        + '</div></div></section>'
    )
    view("crew-checkpoint-inspect", "Continuity · checkpoint inspect",
         "Continuity pause card with Inspect checkpoint expanded (#3863): Continuity paused · PauseForOwner; tags Persisted hold reset and After external action; body Provider quota reached after pushing feat/invoice-export. Crew paused at checkpoint ckpt-4f91a2 instead of silently swapping models.; actions Resume, Abandon and Inspect checkpoint (aria-expanded=true); Checkpoint details region lists Completed steps (unit tests), Changed files (src/export.ts), Remaining tasks (open PR), Assumptions (None recorded.) and Verified evidence (48/48 tests). Copy matches the app ContinuityCard test fixture; details are read-only and Resume/Abandon stay in the card. Fictional placeholder data only. Light, Dark and Dim; narrow in crew-checkpoint-inspect-narrow.",
         checkpoint)
    view("crew-checkpoint-inspect-narrow", "Continuity · checkpoint inspect · narrow",
         "Narrow 420 px checkpoint inspect (#3863): Resume, Abandon and Inspect checkpoint wrap in order; the Checkpoint details region stacks its five lists, long values wrap and Assumptions shows None recorded.; no sideways scroll; same copy and fixture as crew-checkpoint-inspect. Light, Dark and Dim.",
         checkpoint, narrow=True)

    roles = [("frontend", "Builder"), ("backend", "Backend"), ("designer", "Designer"), ("qa", "QA"), ("reviewer", "Reviewer"), ("delivery", "Previewer")]
    scopes = [("read", "Read"), ("write", "Write"), ("deploy_preview", "Deploy preview")]
    expiry = [("300", "5 minutes"), ("900", "15 minutes"), ("3600", "1 hour"), ("86400", "24 hours")]
    grants = [
        ("Reviewer", "wt/invoice-ro", "Read", "", "42m left", "", "read"),
        ("Builder", "wt/invoice-export", "Write", "", "18m left", "", "write"),
        ("Previewer", "staging-pr-412", "Deploy preview", " cng-tag-amber", "9m left", " cng-amber-txt", "deploy_preview"),
    ]
    grant_rows = "".join(
        '<tr data-grant-scope="' + key + '"><th scope="row">' + role + ' · <span class="cng-mono">' + app_id + '</span></th>'
        '<td><span class="cng-tag' + tint + '">' + scope + '</span></td>'
        '<td' + (' class="cng-amber-txt"' if amber else '') + '>' + expiry_label + '</td>'
        '<td><button type="button" class="cng-btn cng-btn-danger">Revoke</button></td></tr>'
        for role, app_id, scope, tint, expiry_label, amber, key in grants
    )
    grant_form = (
        '<section class="cng-section" aria-label="Role-scoped workspaces and browser takeover">'
        '<div class="cng-card cng-card-surface">'
        '<div class="cng-line"><h3 class="cng-title">Role-scoped workspaces</h3>'
        '<span class="cng-tag cng-tag-muted">3 isolated grants</span></div>'
        '<div class="cng-strip">'
        '<div class="cng-ws"><div class="cng-line"><strong>Builder</strong>'
        '<button type="button" class="cng-btn cng-btn-quiet">Teardown</button></div>'
        '<span class="cng-mono">wt/invoice-export</span><span class="cng-tag cng-tag-muted">Active</span></div>'
        '<div class="cng-ws"><div class="cng-line"><strong>Previewer</strong>'
        '<button type="button" class="cng-btn cng-btn-quiet">Teardown</button></div>'
        '<span class="cng-mono">staging-pr-412</span><span class="cng-tag cng-tag-amber">Paused for takeover</span></div>'
        '</div>'
        '<form class="cng-stack" aria-label="Create role grant" onsubmit="return false">'
        '<strong class="cng-lead">Create expiring grant</strong><div class="cng-grid2">'
        '<label class="cng-opt"><span class="cng-opt-head">Role</span><select class="cng-input" aria-label="Role">'
        + "".join('<option value="' + key + '"' + (' selected' if key == "delivery" else '') + '>' + label + '</option>' for key, label in roles)
        + '</select></label>'
        '<label class="cng-opt"><span class="cng-opt-head">Scope</span><select class="cng-input" aria-label="Scope">'
        + "".join('<option value="' + key + '"' + (' selected' if key == "read" else '') + '>' + label + '</option>' for key, label in scopes)
        + '</select></label>'
        '<label class="cng-opt"><span class="cng-opt-head">App id</span><input class="cng-input" aria-label="App id" placeholder="github" value="github"></label>'
        '<label class="cng-opt"><span class="cng-opt-head">Expiry TTL</span><select class="cng-input" aria-label="Expiry TTL">'
        + "".join('<option value="' + key + '"' + (' selected' if key == "300" else '') + '>' + label + '</option>' for key, label in expiry)
        + '</select></label></div>'
        '<div class="cng-actions"><button type="submit" class="cng-btn cng-btn-primary">Create grant</button></div>'
        '</form>'
        '<div class="cng-table-wrap"><table class="cng-table" aria-label="Expiring role grants">'
        '<thead><tr><th scope="col">Role &amp; workspace</th><th scope="col">Grant</th>'
        '<th scope="col">Expiry TTL</th><th scope="col">Action</th></tr></thead>'
        '<tbody>' + grant_rows + '</tbody></table></div>'
        '</div></section>'
    )
    view("crew-workspace-grant-create", "Workspace access · create grant",
         "Role-scoped workspaces card with the Create expiring grant form (#3863): 3 isolated grants; workspace strip Builder · wt/invoice-export · Active and Previewer · staging-pr-412 · Paused for takeover with Teardown; form fields Role (Builder, Backend, Designer, QA, Reviewer, Previewer; Previewer selected), Scope (Read selected, Write, Deploy preview), App id (placeholder github, filled github for the enabled Create grant; disabled while App id is blank and cleared after a successful submit, kept on failure), Expiry TTL (5 minutes selected, 15 minutes, 1 hour, 24 hours) and Create grant; expiring role grants table with Read/Write/Deploy preview tags, amber Deploy preview expiry, Revoke actions and Expired/Revoked labels when they apply. Fictional fixture data only (wt/invoice-ro, wt/invoice-export, staging-pr-412). Light, Dark and Dim; narrow in crew-workspace-grant-create-narrow.",
         grant_form)
    view("crew-workspace-grant-create-narrow", "Workspace access · create grant · narrow",
         "Narrow 420 px create expiring grant (#3863): workspace cards, form fields and Create grant stack in one column with actions full width; the expiring role grants table wraps without sideways scroll; all controls and labels reachable; same copy and fixture as crew-workspace-grant-create. Light, Dark and Dim.",
         grant_form, narrow=True)

    def observation(kind, status, tone, summary, source, revision, seen, linked="", evidence="", *, dismissed=False):
        extra = (" · " + linked) if linked else ""
        evidence_line = '<span class="cng-mono">' + evidence + '</span>' if evidence else ""
        return (
            '<li class="cng-item"><div class="cng-stack">'
            '<div class="cng-row"><strong>' + kind + '</strong><span class="cng-tag ' + tone + '">' + status + '</span></div>'
            '<span>' + summary + '</span>'
            '<span class="cng-muted"><span class="cng-mono">' + source + '</span> · revision '
            '<span class="cng-mono">' + revision + '</span> · seen ' + seen + extra + '</span>'
            + evidence_line + '</div>'
            '<button type="button" class="cng-btn"' + (' disabled' if dismissed else '') + '>'
            + ('Dismissed' if dismissed else 'Dismiss') + '</button></li>'
        )

    always_on = (
        '<section class="cng-section" aria-label="Always-On observations and runner leases">'
        '<div class="cng-card cng-card-surface">'
        '<div class="cng-line"><h3 class="cng-title">Always-On observations</h3>'
        '<span class="cng-tag cng-tag-muted">1 open observation</span></div>'
        '<ul class="cng-list" aria-label="Always-On observations">'
        + observation("CI failure", "Open", "cng-tag-amber", "Unit test failed", "github:ci", "abc1234", "2026-12-14T06:00:00Z", "1 linked decision")
        + observation("Design drift", "Unknown coverage", "cng-tag-red", "Dark-mode contrast changed in the settings dialog", "github:designs", "e7d03bb", "2026-12-14T05:40:00Z", evidence="https://example.com/evidence/design-drift-e7d03bb")
        + observation("Issue triage", "Dismissed", "cng-tag-muted", "Flaky keyboard test already triaged", "github:issues", "9c2e410", "2026-12-13T18:20:00Z", dismissed=True)
        + '</ul></div>'
        '<div class="cng-card cng-card-surface">'
        '<div class="cng-line"><h3 class="cng-title">Runner leases</h3>'
        '<span class="cng-tag cng-tag-muted">1 lease</span></div>'
        '<ul class="cng-list" aria-label="Runner leases">'
        '<li class="cng-item"><div class="cng-stack"><div class="cng-row">'
        '<strong class="cng-mono">step-watch</strong><span class="cng-tag cng-tag-muted">atlas-dev-mac</span></div>'
        '<span class="cng-muted">Acquired 2026-12-14T06:00:00Z · expires 2026-12-14T07:00:00Z · stuck deadline 2026-12-14T07:30:00Z</span>'
        '</div></li></ul></div></section>'
    )
    view("crew-always-on", "Always-On · observations and runner leases",
         "Always-On records card (#3863): Always-On observations with 1 open observation and Always-On rows for CI failure (Open, Unit test failed, github:ci · revision abc1234 · seen 2026-12-14T06:00:00Z · 1 linked decision, Dismiss), Design drift (Unknown coverage, Dark-mode contrast changed in the settings dialog, github:designs · revision e7d03bb, evidence https://example.com/evidence/design-drift-e7d03bb, Dismiss) and Issue triage (Dismissed, Flaky keyboard test already triaged, github:issues · revision 9c2e410, disabled Dismissed button); Runner leases with 1 lease for step-watch on atlas-dev-mac with Acquired 2026-12-14T06:00:00Z · expires 2026-12-14T07:00:00Z · stuck deadline 2026-12-14T07:30:00Z. All seven kinds exist (CI failure, Issue triage, Design drift, Dependency compatibility, Performance regression, Flaky test, Stale pull request) and statuses Open/Resolved/Unknown coverage/Dismissed; empty lists read No observations. and No runner leases.; Dismiss updates in place and only disabled while busy or dismissed. Fictional placeholders only. Light, Dark and Dim; narrow in crew-always-on-narrow.",
         always_on)
    view("crew-always-on-narrow", "Always-On · observations and runner leases · narrow",
         "Narrow 420 px Always-On records (#3863): observation rows and runner lease metadata wrap without sideways scroll, Dismiss stays reachable beside each open observation, dismissed rows keep the disabled Dismissed label; same copy and fixture as crew-always-on. Light, Dark and Dim.",
         always_on, narrow=True)
