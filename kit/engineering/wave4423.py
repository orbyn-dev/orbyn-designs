"""Pass 644 — #4423 Repository-scoped GitHub identity selector and pre-write preview frames."""


def wave4423_frames(*, add, panel, link, glyph, face, line, icon):
    spacer = '<span class="grow"></span>'

    def native_select_trigger(select_id, label, value, *, unavailable=False, focused=False):
        cls = "w4423-select-trigger"
        if unavailable:
            cls += " unavailable"
        if focused:
            cls += " w4423-focus-ring"
        focus_attr = ' data-keyboard-focus="true"' if focused else ""
        return (
            f'<button type="button" class="{cls}" role="combobox" aria-haspopup="listbox" '
            f'aria-expanded="false" aria-label="{label}" data-native-select="{select_id}"{focus_attr}>'
            f'<span class="w4423-select-value">{value}</span>'
            '<span class="w4423-select-chevron" aria-hidden="true">⌄</span>'
            '</button>'
        )

    # ------------------------------------------------------------------
    # #4423 (1): Settings -> Source Control -> GitHub account rules
    # ------------------------------------------------------------------
    def github_identity_rules_content(narrow=False):
        preview_target = "scm-prewrite-identity-preview-narrow" if narrow else "scm-prewrite-identity-preview"

        hosts_card = (
            '<section class="w4423-card" role="region" aria-label="GitHub hosts" data-github-hosts="active">'
            '<div class="w4423-head">'
            '<div><b>Hosts</b><p class="w4423-muted">Connected GitHub hosts and discovered CLI / keychain accounts.</p></div>'
            '<span class="w4423-pill verified">1 host connected</span>'
            '</div>'
            '<div class="w4423-rule-item">'
            '<div class="w4423-head">'
            '<div><b class="w4423-mono">github.com</b><p class="w4423-muted">Signed in as <b>@blue</b> (personal) · <b>@red</b> (revoked on team/legacy)</p></div>'
            '<span class="w4423-pill verified" data-host-status="connected">Connected</span>'
            '</div>'
            '<div class="w4423-row" data-host-controls="preserved">'
            '<button type="button" class="w4423-btn" data-host-action="turn-off">Turn off</button>'
            '<button type="button" class="w4423-btn" data-host-action="rescan">Rescan</button>'
            '<button type="button" class="w4423-btn" data-host-action="check-access">Check access</button>'
            '</div>'
            '</div>'
            '</section>'
        )

        rules_card = (
            '<section class="w4423-card" role="region" aria-label="GitHub account rules" data-github-identity-rules="active">'
            '<div class="w4423-head">'
            '<div><b>GitHub account rules</b><p class="w4423-muted">Precedence: Repository override → Org/Owner rule → Host default.</p></div>'
            '<span class="w4423-pill scope">3 scopes</span>'
            '</div>'
            '<ul class="w4423-rule-list" aria-label="GitHub identity resolution rules">'

            # 1. Host default
            '<li class="w4423-rule-item" data-rule-scope="host-default" data-identity-status="ready">'
            '<div class="w4423-head">'
            '<div><b>Host default</b><p class="w4423-muted"><span class="w4423-mono">github.com</span> · fallback when no org or repo rule matches</p></div>'
            '<span class="w4423-pill verified">Verified</span>'
            '</div>'
            + native_select_trigger(
                "host-default",
                "Host default account for github.com",
                "@blue · Personal (host default)",
            )
            + '</li>'

            # 2. Org/Owner rule
            '<li class="w4423-rule-item" data-rule-scope="org-owner" data-identity-status="ready">'
            '<div class="w4423-head">'
            '<div><b>Org/Owner rule</b><p class="w4423-muted"><span class="w4423-mono">github.com/team/*</span> · applies to repositories under team</p></div>'
            '<span class="w4423-pill verified">Verified</span>'
            '</div>'
            + native_select_trigger(
                "org-owner-rule",
                "Org or owner account rule for github.com/team",
                "@blue · Team default (org/owner rule)",
            )
            + '</li>'

            # 3. Repository override (active verified)
            '<li class="w4423-rule-item" data-rule-scope="repository-override" data-identity-status="ready">'
            '<div class="w4423-head">'
            '<div><b>Repository override</b><p class="w4423-muted"><span class="w4423-mono">github.com/team/a</span> · pinned for Atlas</p></div>'
            '<span class="w4423-pill verified">Verified</span>'
            '</div>'
            + native_select_trigger(
                "repo-override-active",
                "Repository override account for github.com/team/a",
                "@red · Repository override",
                focused=True,
            )
            + '</li>'

            # 4. Repository override (revoked/unavailable pin warning)
            '<li class="w4423-rule-item warn" data-rule-scope="repository-override" data-identity-status="blocked">'
            '<div class="w4423-head">'
            '<div><b>Repository override</b><p class="w4423-muted"><span class="w4423-mono">github.com/team/legacy</span> · pinned account unavailable</p></div>'
            '<span class="w4423-pill warn" data-pin-warning="unavailable">Revoked / unavailable pin</span>'
            '</div>'
            + native_select_trigger(
                "repo-override-unavailable",
                "Repository override account for github.com/team/legacy",
                "@red · unavailable (logged out or revoked)",
                unavailable=True,
            )
            + '<div class="w4423-banner" role="alert" data-identity-status="blocked">'
            '<span><b>@red is unavailable</b> — logged out or token revoked. Git and PR writes to <span class="w4423-mono">github.com/team/legacy</span> stay blocked until you re-authenticate or pick another account.</span>'
            '</div>'
            '</li>'

            '</ul>'
            '<div class="w4423-row">'
            '<button type="button" class="w4423-btn primary" data-rule-action="add-rule">Add rule</button>'
            + link("Preview pre-write banner", preview_target, "w4423-btn")
            + '</div>'
            '</section>'
        )

        return (
            '<p class="w4423-muted">Settings › Source Control › GitHub account rules</p>'
            '<div class="w4423-stack">'
            + hosts_card
            + rules_card
            + '</div>'
        )

    add(
        "Settings",
        "settings-github-identity-rules",
        "GitHub account rules",
        "Settings → Source Control → GitHub account rules (#4423): preserves Hosts / Turn off / Rescan / Check access controls alongside Host default, Org/Owner rule and Repository override using NativeSelect-style combobox triggers (zero raw <select>), visible :focus-visible ring, and revoked/unavailable pin warning pill. Light/Dark/Dim; narrow in settings-github-identity-rules-narrow.",
        panel("settings-github-identity-rules", "Source Control", github_identity_rules_content(narrow=False), "settings"),
    )
    add(
        "Settings",
        "settings-github-identity-rules-narrow",
        "GitHub account rules · narrow",
        "420 px narrow Settings → Source Control → GitHub account rules (#4423): Hosts controls, Host default / Org/Owner / Repository override NativeSelect-style triggers and revoked/unavailable pin warning pill stack cleanly with no sideways scroll. Light/Dark/Dim.",
        panel("settings-github-identity-rules-narrow", "Source Control", github_identity_rules_content(narrow=True), "settings"),
        narrow=True,
    )

    # ------------------------------------------------------------------
    # #4423 (2): Pre-write identity preview (Git/PR dialog + agent approval card)
    # ------------------------------------------------------------------
    def prewrite_preview_body(narrow=False):
        settings_target = "settings-github-identity-rules-narrow" if narrow else "settings-github-identity-rules"

        rail = (
            '<div class="code-rail">'
            + glyph("files", "Explorer", "code-editor")
            + glyph("search", "Search files", "code-search")
            + glyph("branch", "Source Control", "code-git", "active")
            + '</div>'
        )
        tree = (
            '<aside class="tree">'
            '<b class="over">SOURCE CONTROL</b>'
            '<p class="over">Branch</p>'
            + link("feat/identity-rules", "code-git", "active", "branch")
            + '<p class="over">Changes · 2</p>'
            + link("src/identity.ts · M", "code-editor", "nested")
            + link("src/prewrite.ts · M", "code-editor", "nested")
            + '</aside>'
        )
        bar = (
            '<div class="bar">'
            + link("Atlas · github.com/team/a", "switch-project", "", "folder")
            + spacer
            + link("GitHub account rules", settings_target, "w4423-btn")
            + '</div>'
        )

        # Surface A: Git / PR write dialog (Ready + Blocked states)
        git_pr_dialog = (
            '<section class="w4423-dialog" role="region" aria-label="Git and PR write dialog" data-prewrite-surface="git-pr-dialog">'
            '<div class="w4423-head">'
            '<h3>Create pull request</h3>'
            '<span class="w4423-pill scope">Git / PR write dialog</span>'
            '</div>'
            '<p class="w4423-muted">Target: <span class="w4423-mono">feat/identity-rules → main</span> on <span class="w4423-mono">github.com/team/a</span></p>'

            # Ready state
            '<div class="w4423-state-box" data-preview-variant="ready">'
            '<div class="w4423-head"><b>Ready state</b><span class="w4423-pill verified">Write allowed</span></div>'
            '<div class="w4423-banner" role="region" aria-label="Pre-write identity preview" data-identity-status="ready">'
            '<div class="w4423-head">'
            '<span class="w4423-mono"><b>github.com/team/a · @red · repository rule</b></span>'
            '<span class="w4423-pill verified" data-identity-badge="verified">Verified</span>'
            '</div>'
            '<p class="w4423-muted">Active session verified for repository override. Push and PR creation will authenticate as @red.</p>'
            '</div>'
            '<div class="w4423-row">'
            '<button type="button" class="w4423-btn primary" data-write-action="create-pr">Create pull request</button>'
            + link("Change rule", settings_target, "w4423-btn")
            + '</div>'
            '</div>'

            # Blocked state
            '<div class="w4423-state-box" data-preview-variant="blocked">'
            '<div class="w4423-head"><b>Blocked state</b><span class="w4423-pill blocked">Write blocked</span></div>'
            '<div class="w4423-banner" role="alert" data-identity-status="blocked">'
            '<div class="w4423-head">'
            '<span class="w4423-mono"><b>github.com/team/a · @red unavailable (logged out or revoked)</b></span>'
            '<span class="w4423-pill blocked" data-identity-badge="unavailable">Blocked</span>'
            '</div>'
            '<p class="w4423-muted">Pinned account @red cannot write right now. Re-authenticate or update the repository rule before writing.</p>'
            '</div>'
            '<div class="w4423-row">'
            '<button type="button" class="w4423-btn primary" disabled aria-disabled="true" data-write-action="create-pr-blocked">Create pull request</button>'
            + link("Manage accounts", settings_target, "w4423-btn danger")
            + '</div>'
            '</div>'

            '</section>'
        )

        # Surface B: Agent approval card (Ready + Blocked states)
        agent_approval_card = (
            '<section class="w4423-dialog" role="region" aria-label="Agent approval card" data-prewrite-surface="agent-approval-card">'
            '<div class="w4423-head">'
            '<div class="w4423-row">'
            + face("builder", "waiting", 24)
            + '<h3>Builder wants to push branch &amp; open PR</h3>'
            '</div>'
            '<span class="w4423-pill scope">Agent approval card</span>'
            '</div>'
            '<p class="w4423-muted">Command: <code>git push -u origin feat/identity-rules</code> &amp; <code>gh pr create</code></p>'

            # Ready state
            '<div class="w4423-state-box" data-preview-variant="ready">'
            '<div class="w4423-head"><b>Ready state</b><span class="w4423-pill verified">Approval ready</span></div>'
            '<div class="w4423-banner" role="region" aria-label="Agent pre-write identity preview" data-identity-status="ready">'
            '<div class="w4423-head">'
            '<span class="w4423-mono"><b>github.com/team/a · @red · repository rule</b></span>'
            '<span class="w4423-pill verified" data-identity-badge="verified">Verified</span>'
            '</div>'
            '<p class="w4423-muted">Resolved from repository rule before execution. Verified token ready.</p>'
            '</div>'
            '<div class="w4423-row">'
            '<button type="button" class="w4423-btn primary" data-approval-action="approve">Approve &amp; push</button>'
            '<button type="button" class="w4423-btn" data-approval-action="deny">Deny</button>'
            '</div>'
            '</div>'

            # Blocked state
            '<div class="w4423-state-box" data-preview-variant="blocked">'
            '<div class="w4423-head"><b>Blocked state</b><span class="w4423-pill blocked">Approval blocked</span></div>'
            '<div class="w4423-banner" role="alert" data-identity-status="blocked">'
            '<div class="w4423-head">'
            '<span class="w4423-mono"><b>github.com/team/a · @red unavailable (logged out or revoked)</b></span>'
            '<span class="w4423-pill blocked" data-identity-badge="unavailable">Blocked</span>'
            '</div>'
            '<p class="w4423-muted">Agent write cannot run with an unavailable pinned account. Manage accounts to restore or reassign @red.</p>'
            '</div>'
            '<div class="w4423-row">'
            '<button type="button" class="w4423-btn primary" disabled aria-disabled="true" data-approval-action="approve-blocked">Approve &amp; push</button>'
            + link("Manage accounts", settings_target, "w4423-btn danger")
            + '</div>'
            '</div>'

            '</section>'
        )

        workarea = (
            f'<div class="workarea">{bar}'
            f'<div class="w4423-preview-grid">{git_pr_dialog}{agent_approval_card}</div>'
            f'<div class="status row">{icon("branch")} feat/identity-rules{spacer}<span class="wide">github.com/team/a</span></div>'
            '</div>'
        )
        return rail + workarea if narrow else rail + tree + workarea

    add(
        "Code",
        "scm-prewrite-identity-preview",
        "Pre-write GitHub identity preview",
        "Pre-write identity preview banner inside a Git/PR write dialog and agent approval card (#4423): Ready state (github.com/team/a · @red · repository rule with Verified badge and enabled primary write action) and Blocked state (github.com/team/a · @red unavailable (logged out or revoked) with role=alert danger banner, disabled write action and Manage accounts link). Light/Dark/Dim; narrow in scm-prewrite-identity-preview-narrow.",
        prewrite_preview_body(narrow=False),
        code=True,
    )
    add(
        "Code",
        "scm-prewrite-identity-preview-narrow",
        "Pre-write GitHub identity preview · narrow",
        "420 px narrow pre-write identity preview (#4423): Git/PR write dialog and agent approval card stack cleanly with Ready and Blocked banners, disabled write actions and Manage accounts link with no sideways scroll. Light/Dark/Dim.",
        prewrite_preview_body(narrow=True),
        code=True,
        narrow=True,
    )
