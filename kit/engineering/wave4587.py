"""Pass 644 — #4587 Settings Redesign Phase 0 frames (Master #4593)."""


def wave4587_frames(*, add, link, icon, logo):
    def native_select(select_id, aria_label, value, *, full=False):
        cls = "w4587-select-trigger full" if full else "w4587-select-trigger"
        return (
            f'<button type="button" class="{cls}" role="combobox" aria-haspopup="listbox" '
            f'aria-expanded="false" aria-label="{aria_label}" data-native-select="{select_id}">'
            f'<span class="w4587-select-value">{value}</span>'
            '<span class="w4587-select-chevron" aria-hidden="true">▾</span>'
            '</button>'
        )

    def switch_row(title, description, *, checked=False, data_setting=""):
        checked_attr = " checked" if checked else ""
        data_attr = f' data-setting="{data_setting}"' if data_setting else ""
        return (
            f'<div class="w4587-row"{data_attr}>'
            f'<div class="w4587-row-copy"><b>{title}</b><small>{description}</small></div>'
            f'<input class="w4587-switch" type="checkbox" role="switch" aria-label="{title}"{checked_attr}>'
            '</div>'
        )

    def segmented(group_label, options, selected, *, data_group=""):
        data_attr = f' data-segmented="{data_group}"' if data_group else ""
        buttons = "".join(
            f'<button type="button" class="w4587-seg-btn" role="radio" '
            f'aria-checked="{"true" if opt == selected else "false"}">{opt}</button>'
            for opt in options
        )
        return f'<div class="w4587-seg" role="radiogroup" aria-label="{group_label}"{data_attr}>{buttons}</div>'

    def scope_sentence(select_id, *, scope_value="All projects", hint="Global defaults · overridden per project"):
        return (
            '<div class="w4587-scope" role="region" aria-label="Settings scope" data-scope-sentence="true">'
            '<span class="w4587-scope-label">Applying settings for</span>'
            + native_select(select_id, "Settings scope", scope_value)
            + f'<span class="w4587-scope-hint">{hint}</span>'
            '</div>'
        )

    # ------------------------------------------------------------------
    # Shared 3-cluster, 9-core (+2 conditional) Settings sidebar
    # Zero outbound eject links.
    # ------------------------------------------------------------------
    def settings_sidebar(active_item):
        clusters = [
            (
                "preferences",
                "Preferences",
                [
                    ("general", "General", "settings-redesign-nav-general", "core"),
                    ("appearance", "Appearance", "settings-redesign-appearance", "core"),
                    ("keybindings", "Keybindings", "settings-redesign-nav-general", "core"),
                ],
            ),
            (
                "workspace-ai",
                "Workspace &amp; AI",
                [
                    ("chat-threads", "Chat &amp; Threads", "preferences-chat", "core"),
                    ("providers-models", "Providers &amp; Models", "settings-redesign-providers", "core"),
                    ("projects", "Projects", "preferences-projects", "core"),
                    ("git-prs", "Git &amp; Pull Requests", "settings-redesign-git-prs", "core"),
                    ("crew", "Crew", "preferences-crew", "conditional"),
                ],
            ),
            (
                "privacy-system",
                "Privacy &amp; System",
                [
                    ("privacy-redaction", "Privacy &amp; Redaction", "settings-redesign-nav-general", "core"),
                    ("account-sync", "Account &amp; Sync", "preferences-account", "conditional"),
                    ("system-about", "System &amp; About", "settings-redesign-system-about", "core"),
                ],
            ),
        ]
        nav_html = []
        for cluster_id, cluster_title, items in clusters:
            links_html = []
            for item_id, label, target, tier in items:
                is_active = item_id == active_item
                cls = "w4587-nav-item active" if is_active else "w4587-nav-item"
                current = ' aria-current="page"' if is_active else ""
                links_html.append(
                    f'<a class="{cls}" href="#{target}" data-nav-item="{item_id}" '
                    f'data-nav-tier="{tier}"{current}>{label}</a>'
                )
            nav_html.append(
                f'<div class="w4587-cluster" data-nav-cluster="{cluster_id}">'
                f'<p class="w4587-cluster-label">{cluster_title}</p>'
                + "".join(links_html)
                + '</div>'
            )

        return (
            '<aside class="w4587-aside" aria-label="Settings navigation" data-settings-nav="3-cluster">'
            + link("Return to workspace", "chat-live", "w4587-return", "back")
            + '<input class="w4587-search" type="search" aria-label="Search settings" placeholder="Search settings">'
            + "".join(nav_html)
            + '</aside>'
        )

    def settings_shell(active_item, section_title, page_body, *, narrow=False):
        narrow_bar = (
            '<div class="w4587-narrow-bar" data-narrow-settings-bar="true">'
            '<span class="w4587-narrow-crumb">'
            + icon("settings")
            + f'<span>Settings · {section_title}</span></span>'
            '<span class="w4587-pill muted">3 clusters · 11 sections</span>'
            '</div>'
        ) if narrow else ""
        return (
            settings_sidebar(active_item)
            + '<div class="w4587-workarea">'
            + narrow_bar
            + '<div class="w4587-scroll"><div class="w4587-page">'
            + page_body
            + '</div></div></div>'
        )

    # ------------------------------------------------------------------
    # 1 & 2: Navigation + streamlined General (wide & narrow 420px)
    # ------------------------------------------------------------------
    def general_body():
        notifications_card = (
            '<section class="w4587-card" role="region" aria-label="Notifications" data-section="notifications">'
            '<div class="w4587-card-head">'
            '<h2 class="w4587-card-title">Notifications</h2>'
            '<span class="w4587-pill muted">Desktop &amp; in-app</span>'
            '</div>'
            + switch_row("Threads", "Notify when a thread finishes or asks for input.", checked=True, data_setting="notify-threads")
            + switch_row("In-app toasts", "Show brief confirmation toasts inside the workspace window.", checked=True, data_setting="notify-toasts")
            + switch_row("Terminal agents waiting", "Alert when a terminal agent pauses for approval or input.", checked=True, data_setting="notify-terminal-waiting")
            + switch_row("Scheduled runs", "Notify when a scheduled task finishes or reports a failure.", checked=False, data_setting="notify-scheduled")
            + '</section>'
        )

        app_power_card = (
            '<section class="w4587-card" role="region" aria-label="App and Power" data-section="app-power">'
            '<div class="w4587-card-head">'
            '<h2 class="w4587-card-title">App &amp; Power</h2>'
            '</div>'
            + switch_row("Keep awake", "Prevent system sleep while a thread or terminal agent is actively running.", checked=True, data_setting="keep-awake")
            + switch_row("Quit confirmation", "Ask before quitting when active runs or unsaved edits are open.", checked=True, data_setting="quit-confirm")
            + '<div class="w4587-row" data-setting="activity-profile">'
            '<div class="w4587-row-copy"><b>Activity profile</b><small>Balance background polling cadence with battery life.</small></div>'
            + native_select("activity-profile", "Activity profile", "Balanced · recommended")
            + '</div>'
            '</section>'
        )

        desktop_card = (
            '<section class="w4587-card" role="region" aria-label="Desktop" data-section="desktop">'
            '<div class="w4587-card-head">'
            '<h2 class="w4587-card-title">Desktop</h2>'
            '<span class="w4587-pill good">macOS desktop</span>'
            '</div>'
            '<div class="w4587-row" data-setting="cli-tool">'
            '<div class="w4587-row-copy">'
            '<b>Command line tool</b>'
            '<small>Open projects and attach threads from your shell with <span class="w4587-mono">orbyn</span>.</small>'
            '</div>'
            '<div class="w4587-inline-group">'
            '<span class="w4587-pill good">Installed</span>'
            '<button type="button" class="w4587-btn">Reinstall CLI</button>'
            '</div>'
            '</div>'
            '<div class="w4587-row" data-setting="macos-permissions">'
            '<div class="w4587-row-copy">'
            '<b>macOS Accessibility &amp; Screen Recording permissions</b>'
            '<small>Required for window focus handoff and local screen capture previews.</small>'
            '<div class="w4587-inline-group w4587-perm-pills">'
            '<span class="w4587-pill good">Accessibility · Granted</span>'
            '<span class="w4587-pill wait">Screen Recording · Required</span>'
            '</div>'
            '</div>'
            '<div class="w4587-inline-group">'
            '<button type="button" class="w4587-btn">Open System Settings</button>'
            '<button type="button" class="w4587-btn">Check again</button>'
            '</div>'
            '</div>'
            '</section>'
        )

        return (
            '<div class="w4587-page-head">'
            '<h1>General</h1>'
            '<p class="w4587-muted">Notifications, power behavior, and desktop integration.</p>'
            '</div>'
            + notifications_card
            + app_power_card
            + desktop_card
        )

    add(
        "Settings",
        "settings-redesign-nav-general",
        "Settings redesign · Navigation & General",
        "Settings redesign Phase 0 (#4587, Master #4593): new 3-cluster, 9-core (+2 conditional) Settings sidebar (Preferences: General, Appearance, Keybindings; Workspace & AI: Chat & Threads, Providers & Models, Projects, Git & Pull Requests, Crew; Privacy & System: Privacy & Redaction, Account & Sync, System & About) with zero outbound eject links, clean Return to workspace and Search settings, and streamlined General body (Notifications, App & Power, visible Desktop group). Light/Dark/Dim; narrow in settings-redesign-nav-general-narrow.",
        settings_shell("general", "General", general_body(), narrow=False),
    )
    add(
        "Settings",
        "settings-redesign-nav-general-narrow",
        "Settings redesign · Navigation & General · narrow",
        "420 px narrow Settings redesign Navigation & General (#4587): 3-cluster sidebar drawer accessible from topbar, streamlined General cards (Notifications, App & Power, Desktop CLI & macOS permissions) stack cleanly with zero sideways scroll. Light/Dark/Dim.",
        settings_shell("general", "General", general_body(), narrow=True),
        narrow=True,
    )

    # ------------------------------------------------------------------
    # 3 & 4: Providers & Models (wide & narrow 420px)
    # ------------------------------------------------------------------
    def providers_body(*, narrow=False):
        suffix = "-narrow" if narrow else ""
        model_defaults_card = (
            '<section class="w4587-card" role="region" aria-label="Model defaults" data-section="model-defaults">'
            '<div class="w4587-card-head">'
            '<h2 class="w4587-card-title">Model defaults</h2>'
            '<span class="w4587-pill muted">Applies to new chats</span>'
            '</div>'
            '<div class="w4587-row">'
            '<div class="w4587-row-copy"><b>Default model</b><small>Primary model used for new threads and coding tasks.</small></div>'
            + native_select("default-model", "Default model", "Claude Sonnet 4.6 · Anthropic", full=True)
            + '</div>'
            '<div class="w4587-row">'
            '<div class="w4587-row-copy"><b>Effort</b><small>Reasoning depth used by default when supported by the model.</small></div>'
            + segmented("Effort", ["Low", "Medium", "High", "Max"], "Medium", data_group="effort")
            + '</div>'
            '<div class="w4587-row">'
            '<div class="w4587-row-copy"><b>Fallback model</b><small>Suggested when the default provider hits a quota or outage.</small></div>'
            + native_select("fallback-model", "Fallback model", "GPT-5.2 · OpenAI", full=True)
            + '</div>'
            '<div class="w4587-row">'
            '<div class="w4587-row-copy"><b>Utility model</b><small>Fast model for thread titles, summaries, and lightweight lookups.</small></div>'
            + native_select("utility-model", "Utility model", "Claude Haiku 4.5 · Anthropic", full=True)
            + '</div>'
            '</section>'
        )

        def provider_row(pid, name, kind, pill_cls, pill_text, *, action="", in_use=False, selected=False):
            sel_cls = " selected" if selected else ""
            action_btn = f'<button type="button" class="w4587-btn" data-provider-action="{pid}">{action}</button>' if action else ""
            checked = " checked" if in_use else ""
            return (
                f'<li class="w4587-provider-item{sel_cls}" data-provider-row="{pid}">'
                '<div class="w4587-provider-meta">'
                f'<div class="w4587-provider-title"><b>{name}</b><span class="w4587-pill {pill_cls}" data-readiness="{pid}">{pill_text}</span></div>'
                f'<small class="w4587-muted">{kind}</small>'
                '</div>'
                '<div class="w4587-provider-controls">'
                + action_btn
                + f'<label class="w4587-switch-label"><span>In use</span>'
                f'<input class="w4587-switch" type="checkbox" role="switch" aria-label="Use {name}"{checked}></label>'
                '</div>'
                '</li>'
            )

        providers_list_card = (
            '<section class="w4587-card" role="region" aria-label="Providers" data-section="providers-list" data-layout-mode="single-column">'
            '<div class="w4587-card-head">'
            '<div><h2 class="w4587-card-title">Providers</h2><p class="w4587-muted">Connect accounts, API keys, or local executables inline.</p></div>'
            '<button type="button" class="w4587-btn primary" data-action="add-provider">+ Add provider</button>'
            '</div>'
            '<ul class="w4587-provider-list" aria-label="Configured providers">'
            + provider_row("claude", "Claude Code", "OAuth session · Personal account", "good", "Ready", in_use=True, selected=True)
            + provider_row("codex", "Codex", "Browser sign-in · OpenAI", "wait", "Sign-in required", action="Sign in", in_use=False)
            + provider_row("deepseek", "DeepSeek", "API key · OS keychain", "wait", "Key missing", action="Add key", in_use=False)
            + provider_row("local-adapter", "Local Adapter", "External CLI executable", "bad", "Not found", action="Locate", in_use=False)
            + '</ul>'
            '</section>'
        )

        provider_detail_card = (
            '<section class="w4587-detail-card" role="region" aria-label="Claude Code details" data-provider-detail="claude">'
            '<div class="w4587-card-head plain">'
            '<div><h2 class="w4587-card-title">Claude Code</h2><p class="w4587-muted">Selected provider configuration</p></div>'
            '<span class="w4587-pill good">Ready</span>'
            '</div>'
            '<div class="w4587-tabs" role="tablist" aria-label="Provider detail tabs" data-provider-tabs="3">'
            f'<button type="button" class="w4587-tab" id="w4587-prov-tab-account{suffix}" role="tab" aria-selected="true" tabindex="0" aria-controls="w4587-prov-panel-account{suffix}" data-detail-tab="account-connection">Account &amp; Connection</button>'
            f'<button type="button" class="w4587-tab" id="w4587-prov-tab-models{suffix}" role="tab" aria-selected="false" tabindex="-1" data-detail-tab="models">Models</button>'
            f'<button type="button" class="w4587-tab" id="w4587-prov-tab-advanced{suffix}" role="tab" aria-selected="false" tabindex="-1" data-detail-tab="advanced">Advanced</button>'
            '</div>'
            f'<div id="w4587-prov-panel-account{suffix}" class="w4587-detail-panel" role="tabpanel" aria-labelledby="w4587-prov-tab-account{suffix}">'
            '<div class="w4587-row">'
            '<div class="w4587-row-copy"><b>Connection</b><small>Personal OAuth session · credentials stored in OS keychain</small></div>'
            '<div class="w4587-inline-group">'
            '<button type="button" class="w4587-btn">Check connection</button>'
            '<button type="button" class="w4587-btn">Sign out</button>'
            '</div>'
            '</div>'
            '<div class="w4587-row">'
            '<div class="w4587-row-copy"><b>Executable</b><small>Detected automatically · <span class="w4587-mono">claude v2.1.4</span></small></div>'
            '<button type="button" class="w4587-btn">Locate</button>'
            '</div>'
            '<div class="w4587-row">'
            '<div class="w4587-row-copy"><b>Models &amp; profile</b><small>6 models available (3 pinned in Models) · managed profile in Advanced</small></div>'
            '<span class="w4587-pill muted">Synced</span>'
            '</div>'
            '</div>'
            '</section>'
        )

        return (
            '<div class="w4587-page-head">'
            '<h1>Providers &amp; Models</h1>'
            '<p class="w4587-muted">Default models, provider readiness, and connection details in one column.</p>'
            '</div>'
            + scope_sentence("providers-scope", hint="")
            + model_defaults_card
            + providers_list_card
            + provider_detail_card
        )

    add(
        "Settings",
        "settings-redesign-providers",
        "Settings redesign · Providers & Models",
        "Settings redesign Phase 0 (#4587, Master #4593): Providers & Models with ScopeSentence (Applying settings for All projects), top Model defaults card (Default model, Effort, Fallback model, Utility model), single-column Providers master list (no nested left provider rail, no redundant amber SetupWatcher cards — inline readiness pills, Sign in / Add key / Locate actions, In use switches, single + Add provider button), and clean 3-tab detail layout (Account & Connection, Models, Advanced). Light/Dark/Dim; narrow in settings-redesign-providers-narrow.",
        settings_shell("providers-models", "Providers &amp; Models", providers_body(narrow=False), narrow=False),
    )
    add(
        "Settings",
        "settings-redesign-providers-narrow",
        "Settings redesign · Providers & Models · narrow",
        "420 px narrow Settings redesign Providers & Models (#4587): ScopeSentence, Model defaults, single-column Providers master list and 3-tab detail layout (Account & Connection, Models, Advanced) stack cleanly with zero sideways scroll. Light/Dark/Dim.",
        settings_shell("providers-models", "Providers &amp; Models", providers_body(narrow=True), narrow=True),
        narrow=True,
    )

    # ------------------------------------------------------------------
    # 5 & 6: Consolidated Git & Pull Requests (wide & narrow 420px)
    # ------------------------------------------------------------------
    def git_prs_body(*, narrow=False):
        suffix = "-narrow" if narrow else ""
        rules_target = "settings-github-identity-rules-narrow" if narrow else "settings-github-identity-rules"
        inner_tabs = (
            '<div class="w4587-tabs" role="tablist" aria-label="Git and Pull Requests sections" data-git-tabs="3">'
            f'<button type="button" class="w4587-tab" id="w4587-git-tab-prs{suffix}" role="tab" aria-selected="true" tabindex="0" aria-controls="w4587-git-panel-prs{suffix}" data-inner-tab="git-prs">Git &amp; PRs</button>'
            f'<button type="button" class="w4587-tab" id="w4587-git-tab-worktrees{suffix}" role="tab" aria-selected="false" tabindex="-1" data-inner-tab="worktrees">Worktrees</button>'
            f'<button type="button" class="w4587-tab" id="w4587-git-tab-forges{suffix}" role="tab" aria-selected="false" tabindex="-1" data-inner-tab="forges-accounts">Forges &amp; Accounts</button>'
            '</div>'
        )

        writing_card = (
            '<section class="w4587-card" role="region" aria-label="Writing style and templates" data-section="writing-templates">'
            '<div class="w4587-card-head">'
            '<h2 class="w4587-card-title">Writing style &amp; templates</h2>'
            '</div>'
            '<div class="w4587-row">'
            '<div class="w4587-row-copy"><b>Writing style</b><small>Tone used when drafting commit messages and PR descriptions.</small></div>'
            + native_select("writing-style", "Writing style", "Concise &amp; factual", full=True)
            + '</div>'
            + switch_row(
                "PR / MR templates",
                "Automatically fill .github/pull_request_template.md or GitLab MR templates when present.",
                checked=True,
                data_setting="pr-mr-templates",
            )
            + '</section>'
        )

        attribution_card = (
            '<section class="w4587-card" role="region" aria-label="Agent attribution" data-section="agent-attribution">'
            '<div class="w4587-card-head">'
            '<h2 class="w4587-card-title">Agent attribution</h2>'
            '<span class="w4587-pill muted">Unified control</span>'
            '</div>'
            '<div class="w4587-row">'
            '<div class="w4587-row-copy">'
            '<b>Commit &amp; PR attribution</b>'
            '<small>Single setting controlling commit trailers and PR body disclosure.</small>'
            '</div>'
            + native_select("agent-attribution", "Agent attribution", "None · keep trailers clean", full=True)
            + '</div>'
            '</section>'
        )

        workflow_card = (
            '<section class="w4587-card" role="region" aria-label="Sync, merging and review" data-section="sync-merge-review">'
            '<div class="w4587-card-head">'
            '<h2 class="w4587-card-title">Sync, merging &amp; review</h2>'
            '</div>'
            + switch_row(
                "Auto-pull",
                "Fast-forward clean local branches from upstream before starting a new task.",
                checked=True,
                data_setting="auto-pull",
            )
            + '<div class="w4587-row">'
            '<div class="w4587-row-copy"><b>PR merge method</b><small>Default strategy preselected when merging approved pull requests.</small></div>'
            + native_select("pr-merge-method", "PR merge method", "Squash and merge", full=True)
            + '</div>'
            + switch_row(
                "Review guides",
                "Apply repository checklists (REVIEW.md and .orbyn/review-guide.md) during PR review.",
                checked=True,
                data_setting="review-guides",
            )
            + '</section>'
        )

        github_rules_disclosure = (
            '<details class="w4587-disclosure" data-section="multi-account-github-rules">'
            '<summary><span>Multi-account GitHub rules</span><span class="w4587-pill muted">3 rules · github.com</span></summary>'
            '<div class="w4587-disclosure-body">'
            '<div class="w4587-row">'
            '<div class="w4587-row-copy"><b>Host default</b><small class="w4587-mono">github.com → @blue</small></div>'
            '<span class="w4587-pill good">Verified</span>'
            '</div>'
            '<div class="w4587-row">'
            '<div class="w4587-row-copy"><b>Org / Owner rule</b><small class="w4587-mono">github.com/team/* → @blue</small></div>'
            '<span class="w4587-pill good">Verified</span>'
            '</div>'
            '<div class="w4587-row">'
            '<div class="w4587-row-copy"><b>Repository override</b><small class="w4587-mono">github.com/team/a → @red</small></div>'
            + link("Manage rules", rules_target, "w4587-btn")
            + '</div>'
            '</div>'
            '</details>'
        )

        return (
            '<div class="w4587-page-head">'
            '<h1>Git &amp; Pull Requests</h1>'
            '<p class="w4587-muted">Commit writing, attribution, merge defaults, worktrees, and forge accounts.</p>'
            '</div>'
            + scope_sentence("git-prs-scope")
            + inner_tabs
            + f'<div id="w4587-git-panel-prs{suffix}" class="w4587-tabpanel-stack" role="tabpanel" aria-labelledby="w4587-git-tab-prs{suffix}">'
            + writing_card
            + attribution_card
            + workflow_card
            + github_rules_disclosure
            + '</div>'
        )

    add(
        "Settings",
        "settings-redesign-git-prs",
        "Settings redesign · Git & Pull Requests",
        "Settings redesign Phase 0 (#4587, Master #4593): consolidated Git & Pull Requests with ScopeSentence, 3 inner tabs (Git & PRs | Worktrees | Forges & Accounts), Writing style + PR/MR templates, unified Agent attribution, Auto-pull, PR merge method, Review guides, and collapsed Multi-account GitHub rules disclosure. Light/Dark/Dim; narrow in settings-redesign-git-prs-narrow.",
        settings_shell("git-prs", "Git &amp; Pull Requests", git_prs_body(narrow=False), narrow=False),
    )
    add(
        "Settings",
        "settings-redesign-git-prs-narrow",
        "Settings redesign · Git & Pull Requests · narrow",
        "420 px narrow Settings redesign Git & Pull Requests (#4587): ScopeSentence, 3 inner tabs (Git & PRs | Worktrees | Forges & Accounts), Writing style, unified Agent attribution, Auto-pull, PR merge method, Review guides and collapsed Multi-account GitHub rules stack cleanly with zero sideways scroll. Light/Dark/Dim.",
        settings_shell("git-prs", "Git &amp; Pull Requests", git_prs_body(narrow=True), narrow=True),
        narrow=True,
    )

    # ------------------------------------------------------------------
    # 7: System & About (wide)
    # ------------------------------------------------------------------
    def system_about_body():
        version_card = (
            '<section class="w4587-card" role="region" aria-label="Version and platform" data-section="version-platform">'
            '<div class="w4587-row top">'
            '<div class="w4587-about-brand">'
            f'<div class="w4587-brand-badge">{logo}</div>'
            '<div class="w4587-row-copy">'
            '<b>Orbyn Engineering</b>'
            '<small>Version <span class="w4587-mono">0.18.2</span> (build 4587) · macOS 15.4 · Apple Silicon (arm64)</small>'
            '</div>'
            '</div>'
            '<button type="button" class="w4587-btn">Copy system info</button>'
            '</div>'
            '<div class="w4587-row">'
            '<div class="w4587-row-copy"><b>Local service</b><small>Connected · <span class="w4587-mono">orbyn-service v0.18.2</span></small></div>'
            '<span class="w4587-pill good">Healthy</span>'
            '</div>'
            '</section>'
        )

        updates_card = (
            '<section class="w4587-card" role="region" aria-label="Updates" data-section="updates" data-unified-updates="true">'
            '<div class="w4587-card-head">'
            '<h2 class="w4587-card-title">Updates</h2>'
            '<span class="w4587-pill good">Up to date · checked 10:42</span>'
            '</div>'
            '<div class="w4587-row">'
            '<div class="w4587-row-copy"><b>Update behavior</b><small>Choose whether updates download automatically, notify first, or wait for manual checks.</small></div>'
            + segmented("Update behavior", ["Automatic", "Check &amp; notify", "Manual"], "Automatic", data_group="update-mode")
            + '</div>'
            '<div class="w4587-row">'
            '<div class="w4587-row-copy"><b>Update track</b><small>Stable releases are recommended for daily workspace work.</small></div>'
            + native_select("update-track", "Update track", "Stable · recommended", full=True)
            + '</div>'
            + switch_row(
                "Continue threads after update",
                "Restore open threads and unsent drafts automatically when relaunching after an update.",
                checked=True,
                data_setting="continue-after-update",
            )
            + '<div class="w4587-row">'
            '<div class="w4587-row-copy"><b>Check now</b><small>Current release matches the latest build on Stable.</small></div>'
            '<button type="button" class="w4587-btn">Check for updates</button>'
            '</div>'
            '</section>'
        )

        storage_card = (
            '<section class="w4587-card" role="region" aria-label="Storage retention" data-section="storage-retention">'
            '<div class="w4587-card-head">'
            '<h2 class="w4587-card-title">Storage retention</h2>'
            '<span class="w4587-pill muted">42 GB free</span>'
            '</div>'
            '<div class="w4587-row">'
            '<div class="w4587-row-copy"><b>Retain transcripts &amp; run artifacts</b><small>Automatically prune expired local logs older than the retention window.</small></div>'
            + native_select("storage-retention", "Storage retention window", "90 days", full=True)
            + '</div>'
            '<div class="w4587-row">'
            '<div class="w4587-row-copy"><b>Free disk space guard</b><small>Pause new runs and managed worktrees if free space drops below 5 GB.</small></div>'
            '<span class="w4587-pill muted">5 GB floor</span>'
            '</div>'
            '</section>'
        )

        diagnostics_disclosure = (
            '<details class="w4587-disclosure" data-section="service-diagnostics">'
            '<summary><span>Service &amp; Diagnostics</span><span class="w4587-pill good">Healthy · local</span></summary>'
            '<div class="w4587-disclosure-body">'
            '<div class="w4587-row">'
            '<div class="w4587-row-copy"><b>Diagnostics bundle</b><small>Export redacted local service logs and environment health checks.</small></div>'
            '<button type="button" class="w4587-btn">Export diagnostics</button>'
            '</div>'
            '<div class="w4587-row">'
            '<div class="w4587-row-copy"><b>Restart local service</b><small>Active commands may pause; unsent drafts stay saved.</small></div>'
            '<button type="button" class="w4587-btn">Restart service</button>'
            '</div>'
            '</div>'
            '</details>'
        )

        otel_disclosure = (
            '<details class="w4587-disclosure" data-section="opentelemetry">'
            '<summary><span>OpenTelemetry</span><span class="w4587-pill muted">Off</span></summary>'
            '<div class="w4587-disclosure-body">'
            + switch_row("Export local OTLP traces", "Send local run spans to a loopback OpenTelemetry collector.", checked=False, data_setting="otel-export")
            + '<div class="w4587-row">'
            '<div class="w4587-row-copy"><b>Collector endpoint</b><small class="w4587-mono">http://127.0.0.1:4318</small></div>'
            '<span class="w4587-pill muted">Loopback only</span>'
            '</div>'
            '</div>'
            '</details>'
        )

        legal_danger_card = (
            '<section class="w4587-card" role="region" aria-label="Legal and Danger zone" data-section="legal-danger">'
            '<div class="w4587-card-head">'
            '<h2 class="w4587-card-title">Legal &amp; Danger zone</h2>'
            '</div>'
            '<div class="w4587-row">'
            '<div class="w4587-row-copy"><b>Legal notices &amp; open-source licenses</b><small>Terms of use, privacy summary, and bundled dependency attributions.</small></div>'
            '<div class="w4587-inline-group">'
            '<button type="button" class="w4587-btn">View licenses</button>'
            '<button type="button" class="w4587-btn">Privacy notice</button>'
            '</div>'
            '</div>'
            '<div class="w4587-danger-zone" data-danger-zone="true">'
            '<p class="w4587-danger-label">Danger zone</p>'
            '<div class="w4587-row">'
            '<div class="w4587-row-copy"><b>Reset local settings</b><small>Restore default preferences on this device. Your repositories and commits are untouched.</small></div>'
            '<button type="button" class="w4587-btn danger">Reset settings</button>'
            '</div>'
            '<div class="w4587-row">'
            '<div class="w4587-row-copy"><b>Clear workspace cache</b><small>Delete cached file indexes and temporary run outputs.</small></div>'
            '<button type="button" class="w4587-btn danger">Clear cache</button>'
            '</div>'
            '</div>'
            '</section>'
        )

        return (
            '<div class="w4587-page-head">'
            '<h1>System &amp; About</h1>'
            '<p class="w4587-muted">Version info, unified updates, storage retention, diagnostics, and reset controls.</p>'
            '</div>'
            + version_card
            + updates_card
            + storage_card
            + diagnostics_disclosure
            + otel_disclosure
            + legal_danger_card
        )

    add(
        "Settings",
        "settings-redesign-system-about",
        "Settings redesign · System & About",
        "Settings redesign Phase 0 (#4587, Master #4593): System & About with Version & platform card, ONE unified Updates section (Automatic / Check & notify / Manual, Update track, Continue threads after update), Storage retention, collapsed Service & Diagnostics and OpenTelemetry disclosures, and Legal & Danger zone. Light/Dark/Dim.",
        settings_shell("system-about", "System &amp; About", system_about_body(), narrow=False),
    )

    # ------------------------------------------------------------------
    # 8: Appearance (wide)
    # ------------------------------------------------------------------
    def appearance_body():
        presets = [
            ("orbyn", "Orbyn", True),
            ("dim", "Dim", False),
            ("dusk", "Dusk", False),
            ("forest", "Forest", False),
            ("ember", "Ember", False),
        ]
        preset_chips = "".join(
            f'<button type="button" class="w4587-preset-chip" role="radio" '
            f'aria-checked="{"true" if active else "false"}" data-preset="{pid}">'
            f'<span class="w4587-swatch {pid}" aria-hidden="true"></span><span>{label}</span></button>'
            for pid, label, active in presets
        )

        theme_card = (
            '<section class="w4587-card" role="region" aria-label="Theme and presets" data-section="theme-presets">'
            '<div class="w4587-card-head">'
            '<h2 class="w4587-card-title">Theme &amp; presets</h2>'
            '</div>'
            '<div class="w4587-row">'
            '<div class="w4587-row-copy"><b>Theme</b><small>Match your operating system appearance or choose a fixed mode.</small></div>'
            + segmented("Theme", ["System", "Light", "Dark"], "System", data_group="theme-mode")
            + '</div>'
            '<div class="w4587-row stacked">'
            '<div class="w4587-row-copy"><b>Curated presets</b><small>Tuned surface and accent palettes with verified contrast.</small></div>'
            f'<div class="w4587-preset-grid" role="radiogroup" aria-label="Curated color presets" data-preset-chips="true">{preset_chips}</div>'
            '</div>'
            '</section>'
        )

        display_card = (
            '<section class="w4587-card" role="region" aria-label="Display and accessibility" data-section="display-accessibility">'
            '<div class="w4587-card-head">'
            '<h2 class="w4587-card-title">Display &amp; accessibility</h2>'
            '</div>'
            '<div class="w4587-row">'
            '<div class="w4587-row-copy"><b>Interface scale</b><small>Adjust workspace text and control density across windows.</small></div>'
            + segmented("Interface scale", ["90%", "100%", "110%", "125%"], "100%", data_group="interface-scale")
            + '</div>'
            '<div class="w4587-row">'
            '<div class="w4587-row-copy"><b>Contrast</b><small>Increase hairline border and secondary text contrast.</small></div>'
            + segmented("Contrast", ["Standard", "High"], "Standard", data_group="contrast")
            + '</div>'
            + switch_row(
                "Reduce motion",
                "Disable non-essential transitions and bot face animations across the workspace.",
                checked=False,
                data_setting="reduce-motion",
            )
            + '</section>'
        )

        fonts_disclosure = (
            '<details class="w4587-disclosure" data-section="fonts-code-size">'
            '<summary><span>Fonts &amp; code size</span><span class="w4587-pill muted">Geist · JetBrains Mono · 13 px</span></summary>'
            '<div class="w4587-disclosure-body">'
            '<div class="w4587-row">'
            '<div class="w4587-row-copy"><b>Interface font</b><small>Used for navigation, chat reading width, and settings.</small></div>'
            + native_select("ui-font", "Interface font", "Geist · default", full=True)
            + '</div>'
            '<div class="w4587-row">'
            '<div class="w4587-row-copy"><b>Code font</b><small>Used in Code editor, diffs, and terminal output.</small></div>'
            + native_select("code-font", "Code font", "JetBrains Mono · 13 px", full=True)
            + '</div>'
            '</div>'
            '</details>'
        )

        return (
            '<div class="w4587-page-head">'
            '<h1>Appearance</h1>'
            '<p class="w4587-muted">Theme, curated color presets, interface scale, and motion preferences.</p>'
            '</div>'
            + theme_card
            + display_card
            + fonts_disclosure
        )

    add(
        "Settings",
        "settings-redesign-appearance",
        "Settings redesign · Appearance",
        "Settings redesign Phase 0 (#4587, Master #4593): Appearance with System | Light | Dark theme selector, curated preset chips (Orbyn, Dim, Dusk, Forest, Ember), Interface scale (90% / 100% / 110% / 125%), Contrast, Reduce motion toggle, and collapsed Fonts & code size disclosure. Light/Dark/Dim.",
        settings_shell("appearance", "Appearance", appearance_body(), narrow=False),
    )

    # The shipping eight-page layout is separate from the Phase 0 exploration above.
    groups = [
        ("Preferences", [("general", "General", "settings"), ("keys", "Keybindings", "focus")]),
        ("Workspace", [("crew", "Crew &amp; Bots", "account"), ("providers", "Providers &amp; Models", "work"),
                       ("projects", "Projects", "folder")]),
        ("Access &amp; system", [("safety", "Permissions &amp; Safety", "shield"),
                                ("vault", "Vault", "files"), ("system", "System", "refresh")]),
    ]
    shortcuts = {
        "general": ["Appearance", "Readability", "Notifications", "App &amp; power", "Chat"],
        "providers": ["Saved logins", "Harness APIs", "Git &amp; PRs", "Worktrees", "Issue trackers"],
        "system": ["Updates", "Storage", "Diagnostics", "Support"],
    }

    def row(label, help_text, control=""):
        return (f'<div class="w4587-row"><div class="w4587-row-copy"><b>{label}</b>'
                f'<small>{help_text}</small></div>{control}</div>')

    def heading(title):
        return f'<h2 class="w4587-card-title">{title}</h2>'

    sections = {
        "general": (
            heading("Readability")
            + row("Interface scale", "Zoom level for the sidebar, settings, and menus.",
                  segmented("Interface scale", ["90%", "100%", "110%", "125%"], "100%"))
            + switch_row("Reduce motion", "Turns off panel slide animations.")
            + heading("Notifications")
            + row("Thread notifications", "Desktop alerts appear when Orbyn is in the background. Sound can play while you work.",
                  segmented("Thread notifications", ["Off", "Notifications", "Sound", "Both"], "Off"))
            + switch_row("In-app toasts", "Show a banner in Orbyn when another thread finishes, fails or needs input.", checked=True)
        ),
        "keys": (
            '<input class="w4587-search" aria-label="Filter keybindings" placeholder="Find a shortcut" value="F19">'
            + row("No matching shortcuts.", "", '<button class="w4587-seg-btn">Clear filter</button>')
        ),
        "crew": (
            '<p class="w4587-muted">Set team roles and safety limits. Projects with custom teams keep their own settings.</p>'
            + scope_sentence("crew-project", scope_value="Atlas", hint="Changes apply only to Atlas.")
        ),
        "providers": (
            scope_sentence("providers-scope", hint="")
            + switch_row("Prefer saved logins", "", checked=True)
            + row("Git, pull requests &amp; accounts", "Commit style, PR templates, worktrees, repository access and issue trackers", "›")
        ),
        "projects": (
            row("Base directory", "New projects start in this folder. Existing projects stay where they are.")
            + '<p class="w4587-muted">No projects yet. Add one from the workspace to manage it here.</p>'
        ),
        "safety": (
            heading("Access and workspace for new threads")
            + row("New threads start in", "Use the current checkout to edit files in place. A new worktree keeps changes separate.",
                  native_select("checkout", "New threads start in", "Current checkout"))
            + row("Stall &amp; crash-loop protection", "Orbyn pauses workers that get stuck or repeatedly crash. Your worktree stays intact.", "Active")
        ),
        "vault": (
            '<p class="w4587-muted">Orbyn stores secrets encrypted on this device. Open Redaction rules to choose which values to mask.</p>'
            + row("No saved secrets yet.", "", '<button class="w4587-seg-btn">Add item</button>')
            + heading("Redaction rules")
        ),
        "system": (
            row("Update mode", "Orbyn checks in the background and waits for you to install updates.",
                segmented("Update mode", ["Automatic", "Check &amp; notify", "Manual"], "Check &amp; notify"))
            + switch_row("Continue threads after an update", "Resume interrupted threads after an update", checked=True)
            + row("OpenTelemetry export", "Choose where to send traces, metrics and logs", "›")
        ),
    }
    planner_button = '<button type="button" class="w4587-btn{}">{}</button>'

    def planner_row(help_text, *buttons, code=False):
        controls = "".join(planner_button.format(" quiet-red" if text == "Remove" else "", text) for text in buttons)
        secret = '<code class="planner-code">orbyn_planner_EXAMPLE</code>' if code else ""
        return heading("Connected apps") + row("Connect Orbyn Planner", help_text + secret, f'<div class="planner-actions">{controls}</div>')

    planner_states = {
        "": ("", planner_row("Planner on this computer can see which coding work ran, is open or merged. It can’t change anything.", "Create code")),
        "-code": (" · code", planner_row("Paste this code in Planner, Settings, Connected apps. It is shown only once.", "Copy", "Done", code=True)),
        "-connected": (" · connected", planner_row("Code created 29 Dec 2026.", "New code", "Remove")),
    }
    notes = {
        "general": "Readability and notification rows. Keep theme and chat on General. Each shortcut reveals and focuses its row.",
        "keys": "Match a command or displayed shortcut. Clear filter restores focus to the search field.",
        "crew": "Keep the selected project visible. For defaults show “Choose a project to customize its team.”",
        "providers": "Open the matching disclosure for Git, worktrees or issue trackers without losing scope.",
        "projects": "When projects exist show “Choose Manage to change a project’s name, icon, checkouts or actions.”",
        "safety": "Explain isolation before selection. Show the Chief wake ceiling for the selected project.",
        "vault": "Show storage details only after a successful read. Replace the empty state with Try again on read failure.",
        "system": "Describe the effective update mode. Show diagnostics and export settings on demand.",
    }
    for _, items in groups:
        for key, title, _ in items:
            rail = link("Return to workspace", "chat-live", "w4587-return", "back")
            rail += '<input class="w4587-search" type="search" aria-label="Search settings" placeholder="Search settings">'
            for group, entries in groups:
                rail += f'<div class="w4587-cluster"><p class="w4587-cluster-label">{group}</p>'
                for target, label, glyph in entries:
                    current = ' aria-current="page"' if target == key else ""
                    rail += f'<a class="w4587-nav-item" href="#settings-find-{target}"{current}>{icon(glyph)}{label}</a>'
                rail += '</div>'
            jumps = ""
            if key in shortcuts:
                jumps = '<div class="find-jumps">' + "".join(f'<span>{text}</span>' for text in shortcuts[key]) + '</div>'
            for narrow in ([False, True] if key == "general" else [False]):
                strip = ('<div class="w4587-narrow-bar">' + icon("back") + '<b>General</b>Keybindings'
                         + icon("search") + '</div>') if narrow else ""
                body = (f'<aside class="w4587-aside find-rail" aria-label="Settings navigation">{rail}</aside>'
                        f'<div class="w4587-workarea">{strip}<div class="w4587-scroll"><div class="w4587-page find-page">'
                        f'<div class="w4587-page-head"><h1>{title}</h1></div>{jumps}<div>{sections[key]}</div></div></div></div>')
                add("Settings", "settings-find-" + key + ("-narrow" if narrow else ""),
                    "Settings · " + title.replace("&amp;", "&") + (" · narrow" if narrow else ""),
                    notes[key], body, narrow=narrow)
                if key != "general":
                    continue
                for state, (label, content) in planner_states.items():
                    if narrow and state != "-code":
                        continue
                    add("Settings", "settings-connect-planner" + ("-narrow" if narrow else state),
                        "Settings · Connect Orbyn Planner" + (" · narrow" if narrow else label),
                        "One row on General after App & power. The code shows once. New code and Remove ask first, because the earlier code stops at once.",
                        body.replace(sections[key], content), narrow=narrow)
