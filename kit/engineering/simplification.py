"""Wave 2 UX simplification frames (#3811, #3795, #3796, #3797)."""

_CHECKLIST_SVG = (
    '<svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" '
    'stroke-width="1.35" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<path d="M2.5 4.2l1.2 1.2 2.2-2.2M8 4.5h5.5M2.5 8.5l1.2 1.2 2.2-2.2M8 8.8h5.5M2.5 12.8h11"/></svg>'
)
_CHEV_UP_SVG = (
    '<svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" '
    'stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<path d="M4 10l4-4 4 4"/></svg>'
)
_CHEV_DOWN_SVG = (
    '<svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" '
    'stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<path d="M4 6l4 4 4-4"/></svg>'
)


def simplification_frames(*, add, link, glyph, face, line, controls, icon):
    def calm_sidebar(active="chief"):
        rows = [
            ("chief", "Chief of Staff", "2m", "Keep explicit notification choices", "ux-thread-inline-receipts"),
            ("builder", "Builder", "14m", "Added focus trap to settings.ts", "ux-sidebar-calm"),
            ("reviewer", "Reviewer", "1h", "Checked explicit false preference", "crew-worker-record"),
            ("qa", "QA", "Yesterday", "3 keyboard tests passed", "crew-verified"),
            ("designer", "Designer", "Tue", "Checked narrow settings spacing", "settings-sidebar-synced"),
        ]
        items = []
        for role, name, time, preview, target in rows:
            cls = "ux-sb-row active" if role == active else "ux-sb-row"
            cur = ' aria-current="page"' if role == active else ""
            items.append(
                f'<a class="{cls}" href="#{target}"{cur}>'
                + face(role, "", 28)
                + f'<span class="ux-sb-row-body"><span class="ux-sb-row-head"><b>{name}</b><small>{time}</small></span>'
                + f'<span class="ux-sb-preview">{preview}</span></span></a>'
            )
        return (
            '<aside class="ux-sidebar" aria-label="Workspace sidebar">'
            '<div class="ux-sb-top">'
            f'<a class="ux-sb-search" href="#search-chats">{icon("search")}<span>Search</span><span class="ux-kbd">⌘K</span></a>'
            f'<a class="ux-sb-new" href="#ux-onboarding-card" aria-label="New chat" title="New chat">{icon("plus")}</a>'
            '</div>'
            '<div class="ux-sb-label">Teammates</div>'
            '<nav class="ux-sb-list" aria-label="Conversations">' + "".join(items) + '</nav>'
            '<div class="ux-sb-label">Projects</div>'
            f'<a class="ux-sb-project" href="#project-settings">{icon("folder")}<span>Atlas</span><small>main</small></a>'
            '<div class="ux-sb-foot">'
            f'<a class="ux-sb-profile" href="#account">{icon("account")}<span>Personal · Atlas</span></a>'
            f'{glyph("settings", "Settings", "settings-sidebar-synced", "ux-sb-gear")}'
            '</div></aside>'
        )

    def calm_rail(active="chief"):
        bots = [
            ("chief", "Chief of Staff", "", "ux-thread-inline-receipts"),
            ("builder", "Builder · Working", "working", "crew-direct-empty"),
            ("reviewer", "Reviewer", "", "crew-worker-record"),
            ("qa", "QA · Done", "done", "crew-verified"),
        ]
        bot_links = []
        for role, label, motion, target in bots:
            cls = "active" if role == active else ""
            cur = ' aria-current="page"' if role == active else ""
            bot_links.append(
                f'<a class="{cls}" href="#{target}" aria-label="{label}" title="{label}"{cur}>{face(role, motion, 28)}</a>'
            )
        return (
            '<aside class="ux-rail" aria-label="Collapsed sidebar">'
            + glyph("side", "Expand sidebar", "ux-sidebar-calm")
            + glyph("plus", "New chat", "ux-onboarding-card")
            + glyph("search", "Search chats", "search-chats")
            + '<span class="ux-rail-sep" aria-hidden="true"></span>'
            + '<div class="ux-rail-bots">' + "".join(bot_links) + '</div>'
            + '<span class="grow"></span>'
            + glyph("settings", "Settings", "settings-sidebar-synced")
            + '</aside>'
        )

    def thread_header(title="Remember notifications", subtitle="Atlas · main", *, panel_open=False, panel_target="session-team-clean", close_target="ux-thread-inline-receipts"):
        target = close_target if panel_open else panel_target
        pressed = "true" if panel_open else "false"
        active_cls = " active" if panel_open else ""
        return (
            '<div class="ux-thread-head">'
            f'<div class="ux-thread-id">{face("chief", "", 24)}<strong>{title}</strong><span class="sub">{subtitle}</span></div>'
            f'<a class="ux-panel-toggle{active_cls}" href="#{target}" aria-label="Toggle panel" aria-expanded="{pressed}" title="Toggle panel">{icon("side")}</a>'
            '</div>'
        )

    def clean_composer(placeholder="Message Chief of Staff…"):
        return (
            '<div class="ux-composer"><div class="ux-composer-pill">'
            f'<a class="ux-pill-btn" href="#chat-attachments" aria-label="Attach" title="Attach">{icon("plus")}</a>'
            f'<textarea rows="1" aria-label="Message Chief of Staff" placeholder="{placeholder}"></textarea>'
            f'<a class="ux-pill-send primary" href="#ux-thread-inline-receipts" aria-label="Send" title="Send">{icon("send")}</a>'
            '</div></div>'
        )

    def calm_thread_body():
        return (
            '<div class="scroll"><div class="measure copy">'
            '<p class="user">Keep my notification choices when the team changes its defaults, and run the check every weekday at 9 am.</p>'
            '<div class="ux-receipts" aria-label="Work receipts">'
            '<div class="ux-receipt"><span class="ux-rc-mark good" aria-hidden="true">✓</span>'
            '<span class="ux-rc-text"><b>Read</b> <code>settings.ts</code> <span class="ux-rc-arrow">→</span> found reset in <code>resolveSettings</code></span></div>'
            '<div class="ux-receipt"><span class="ux-rc-mark good" aria-hidden="true">✓</span>'
            '<span class="ux-rc-text"><b>Edit</b> <code>settings.ts</code> <span class="ux-rc-arrow">→</span> preserved explicit Off choice</span></div>'
            '</div>'
            '<div class="ux-handoff" role="status">'
            f'<span class="ux-handoff-faces" aria-hidden="true">{face("builder", "", 20)}{face("reviewer", "", 20)}</span>'
            '<span>Messages from <b>@Builder</b> and <b>@Reviewer</b></span>'
            '<span class="sub">· 2 files checked</span>'
            '</div>'
            '<div class="ux-receipts">'
            '<div class="ux-receipt"><span class="ux-rc-mark good" aria-hidden="true">✓</span>'
            '<span class="ux-rc-text"><b>Approved</b> <code>npm test</code> in Atlas <span class="ux-rc-arrow">→</span> 3 checks passed</span></div>'
            '<div class="ux-receipt"><span class="ux-rc-mark blue" aria-hidden="true">↻</span>'
            '<span class="ux-rc-text"><b>Created routine</b> Morning checks <span class="ux-rc-arrow">→</span> Weekdays at 09:00 · <a href="#work-scheduled">View</a></span></div>'
            '</div>'
            '<p class="reply">Explicit notification choices now stay intact when team defaults change, all three checks pass, and your weekday check is scheduled.</p>'
            '</div></div>'
        )

    def builder_thread_body():
        return (
            '<div class="scroll"><div class="measure copy">'
            '<p class="user">Add a focus trap to the settings dialog and return focus to the trigger on close.</p>'
            '<div class="ux-receipts" aria-label="Work receipts">'
            '<div class="ux-receipt"><span class="ux-rc-mark good" aria-hidden="true">✓</span>'
            '<span class="ux-rc-text"><b>Edit</b> <code>settings.ts</code> <span class="ux-rc-arrow">→</span> added focus trap and trigger return</span></div>'
            '</div>'
            '<p class="reply">Added the focus trap to the settings dialog. Escape returns focus to the trigger button.</p>'
            '</div></div>'
        )

    # ---------------------------------------------------------------- #3811
    add("Chat", "ux-sidebar-calm", "Calm sidebar · teammate-first",
        "Minimalist teammate-first sidebar (#3811): Search + New chat at top, clean [Avatar] Name + Timestamp + 1-line preview rows with Orbyn bot faces (Builder active), quiet Atlas project link, and a single profile/settings footer.",
        calm_sidebar("builder") + f'<div class="workarea">{thread_header("Settings dialog focus trap", "Atlas · Builder")}{builder_thread_body()}{clean_composer()}</div>')

    add("Chat", "ux-sidebar-rail", "Collapsed avatar rail",
        "Collapsed pure expressive avatar rail (#3811): expand, new chat, search, pure Orbyn bot face identities, and a single settings icon at the foot with zero dense multi-badge chrome.",
        calm_rail() + f'<div class="workarea">{thread_header()}{calm_thread_body()}{clean_composer()}</div>')

    add("Chat", "ux-thread-inline-receipts", "Thread · one-icon header & inline receipts",
        "Calm thread layout (#3811): one-icon header (identity left + single panel toggle right, zero dual Session/Panel buttons), calm inline work receipts (✓ Tool → outcome), cross-bot handoffs (Messages from @Builder and @Reviewer), inline approval and routine creation receipts (Created routine ↻ Morning checks), and a single clean composer pill.",
        calm_sidebar() + f'<div class="workarea">{thread_header()}{calm_thread_body()}{clean_composer()}</div>')

    onboarding_body = (
        calm_sidebar(active="")
        + f'<div class="workarea">{thread_header("New chat", "Atlas")}'
        + '<div class="ux-onboard-wrap"><div class="ux-onboard-card">'
        + face("chief", "", 48, halo=True)
        + '<h1>Chief of Staff</h1>'
        + '<p>Coordinates tasks, code changes, and checks for Atlas.</p>'
        + controls(("Start chat", "ux-thread-inline-receipts", "primary"), ("Create my own", "crew-setup"))
        + '</div></div></div>'
    )
    add("Chat", "ux-onboarding-card", "Onboarding · calm single card",
        "Calm 1-card onboarding (#3811): [Chief Bot Face] + Chief of Staff + 1-line description + Start chat / Create my own. Simple mode first; zero multi-step setup walls or telemetry prose.",
        onboarding_body)

    # ---------------------------------------------------------------- #3795
    def todo_pill(*, expanded=False, items=None, summary="3 done&ensp;·&ensp;1 active&ensp;·&ensp;6 pending"):
        chev = _CHEV_DOWN_SVG if expanded else _CHEV_UP_SVG
        list_html = ""
        if expanded and items:
            rows = []
            for state, label, text in items:
                rows.append(
                    f'<li class="ux-todo-item" data-status="{state}">'
                    f'<span class="ux-todo-glyph" role="img" aria-label="{label}"><i class="ux-todo-dot {state}"></i></span>'
                    f'<span class="ux-todo-content">{text}</span></li>'
                )
            list_html = '<ul class="ux-todo-list">' + "".join(rows) + '</ul>'
        return (
            '<section class="ux-todo-pill" aria-label="To-dos">'
            '<div class="ux-todo-body">'
            f'<button type="button" class="ux-todo-head" aria-expanded="{str(expanded).lower()}">'
            f'<span class="ux-todo-lead">{_CHECKLIST_SVG}</span>'
            '<span class="ux-todo-title">To-dos</span>'
            f'<span class="ux-todo-progress">{summary}</span>'
            f'<span class="ux-todo-chev">{chev}</span>'
            '</button>'
            + list_html
            + '</div></section>'
        )

    pill_items = [
        ("done", "Done", "Read settings.ts and existing preference store"),
        ("done", "Done", "Audit team default sync path in resolveSettings"),
        ("done", "Done", "Preserve explicit Off choice across sync"),
        ("ongoing", "Active", "Update keyboard focus return on settings dialog close and Escape handler"),
        ("failed", "Failed", "Verify legacy profile fixture migration in offline mode"),
        ("idle", "Pending", "Check dark and dim contrast on preference toggles"),
        ("idle", "Pending", "Update notification settings tests"),
        ("idle", "Pending", "Confirm morning check schedule timezone"),
        ("idle", "Pending", "Review diff with Reviewer"),
        ("idle", "Pending", "Summarize verified checks in thread"),
    ]

    add("Chat", "todo-pill-collapsed", "To-do pill · collapsed",
        "Unified composer-tucked To-do pill (#3795): symmetrical floating pill above the composer with a single header row ([Checklist] To-dos · 3 done · 1 active · 6 pending · [Chevron]). Zero policy or projection telemetry; works identically across Solo, Chief, and Bot threads.",
        calm_sidebar() + f'<div class="workarea">{thread_header()}{calm_thread_body()}{todo_pill(expanded=False)}{clean_composer()}</div>')

    exp_summary = "3 done&ensp;·&ensp;1 active&ensp;·&ensp;5 pending&ensp;·&ensp;1 failed"
    add("Chat", "todo-pill-expanded", "To-do pill · expanded",
        "Unified composer-tucked To-do pill expanded (#3795): single-line ellipsized items with 16×16 colored status dots (done/ongoing/idle/failed) and max-height: 180px scroll container. Identical layout across Solo, Chief, and Bot threads; zero policy telemetry.",
        calm_sidebar() + f'<div class="workarea">{thread_header()}{calm_thread_body()}{todo_pill(expanded=True, items=pill_items, summary=exp_summary)}{clean_composer()}</div>')

    add("Chat", "todo-pill-narrow", "To-do pill · 390px narrow",
        "390px narrow To-do pill (#3795): symmetrical floating pill above the narrow composer with clean single-line header and item ellipsis truncation, 16×16 colored status dots, max-height: 180px, and zero horizontal overflow.",
        f'<div class="workarea" data-width="390">{thread_header()}{calm_thread_body()}{todo_pill(expanded=True, items=pill_items, summary=exp_summary)}{clean_composer()}</div>',
        narrow=True)

    # ---------------------------------------------------------------- #3796
    solo_panel = (
        '<div class="session-panel ux-sp" role="complementary" aria-label="Session panel">'
        '<div class="sp-head"><div class="sp-title"><b>Session</b><small>Remember notifications · Atlas</small></div>'
        '<a href="#ux-thread-inline-receipts" aria-label="Close session panel">×</a></div>'
        '<div class="sp-scroll">'
        '<section class="ux-sp-section" aria-label="Plan">'
        '<div class="ux-sp-head"><span>Plan</span><span class="ux-sp-count">3 steps</span>'
        '<button type="button" class="ux-sp-edit">Edit</button></div>'
        '<div class="ux-sp-step"><span class="ux-todo-glyph" role="img" aria-label="Done"><i class="ux-todo-dot done"></i></span><span>Read existing preferences in settings.ts</span></div>'
        '<div class="ux-sp-step"><span class="ux-todo-glyph" role="img" aria-label="Active"><i class="ux-todo-dot ongoing"></i></span><span>Keep explicit Off when team defaults sync</span></div>'
        '<div class="ux-sp-step"><span class="ux-todo-glyph" role="img" aria-label="Pending"><i class="ux-todo-dot idle"></i></span><span>Run notification preference tests</span></div>'
        '</section>'
        '<section class="ux-sp-section" aria-label="Files">'
        '<div class="ux-sp-head"><span>Files</span><span class="ux-sp-count">1 changed</span></div>'
        '<div class="ux-sp-deliv"><div class="ux-sp-deliv-meta"><b>src/settings.ts</b><small>Modified</small></div><span class="pill sm">Changed</span></div>'
        '</section>'
        '<details class="ux-sp-details"><summary>Details</summary>'
        '<dl class="sp-env"><dt>Project</dt><dd>Atlas · main</dd><dt>Workspace</dt><dd>Local</dd></dl>'
        '</details>'
        '</div></div>'
    )
    add("Crew session", "session-solo-clean", "Session panel · Solo clean",
        "Simplified Solo Session panel (#3796): shows plan steps inline with Edit (no modal bounce), changed files, and a single collapsed Details disclosure. Zero 5× Unknown stats wall and zero empty Crew placeholders.",
        calm_sidebar() + f'<div class="workarea">{thread_header("Remember notifications", "Atlas · Solo", panel_open=True)}{calm_thread_body()}{clean_composer()}</div>' + solo_panel)

    team_panel = (
        '<div class="session-panel ux-sp" role="complementary" aria-label="Session panel">'
        '<div class="sp-head"><div class="sp-title"><b>Session</b><small>Remember notifications · Atlas</small></div>'
        '<a href="#ux-thread-inline-receipts" aria-label="Close session panel">×</a></div>'
        '<div class="sp-scroll">'
        '<section class="ux-sp-section" aria-label="Workers">'
        '<div class="ux-sp-head"><span>Workers</span><span class="ux-sp-count">2</span></div>'
        '<details class="ux-sp-worker" open>'
        f'<summary>{face("builder", "", 22)}<span class="ux-sp-wname"><b>Builder</b><small>Paused · 2 files changed</small></span><span class="pill sm wait">Paused</span></summary>'
        '<div class="ux-sp-worker-body"><p>Saved edits in <code>settings.ts</code> and <code>settings.test.ts</code>.</p>'
        f'<div class="controls">{link("Continue", "ux-thread-inline-receipts", "primary")}{link("View changes", "work-diff")}</div></div>'
        '</details>'
        '<details class="ux-sp-worker">'
        f'<summary>{face("reviewer", "", 22)}<span class="ux-sp-wname"><b>Reviewer</b><small>Waiting for Builder</small></span><span class="pill sm muted">Waiting</span></summary>'
        '<div class="ux-sp-worker-body"><p>Ready to check explicit preference handling.</p></div>'
        '</details>'
        '</section>'
        '<section class="ux-sp-section" aria-label="Shared tasks">'
        '<div class="ux-sp-head"><span>Shared tasks</span><span class="ux-sp-count">3</span></div>'
        '<div class="ux-sp-step"><span class="ux-todo-glyph" role="img" aria-label="Active"><i class="ux-todo-dot ongoing"></i></span><span>Keep explicit notification choices · Builder</span></div>'
        '<div class="ux-sp-step"><span class="ux-todo-glyph" role="img" aria-label="Pending"><i class="ux-todo-dot idle"></i></span><span>Review keyboard and focus checks · Reviewer</span></div>'
        '<div class="ux-sp-step"><span class="ux-todo-glyph" role="img" aria-label="Done"><i class="ux-todo-dot done"></i></span><span>Read current preferences · Done</span></div>'
        '</section>'
        '<section class="ux-sp-section" aria-label="Deliverables">'
        '<div class="ux-sp-head"><span>Deliverables</span><span class="ux-sp-count">2</span></div>'
        '<div class="ux-sp-deliv"><div class="ux-sp-deliv-meta"><b>src/settings.ts</b><small>Builder</small></div><span class="pill sm good">Verified</span></div>'
        '<div class="ux-sp-deliv"><div class="ux-sp-deliv-meta"><b>src/settings.test.ts</b><small>Builder</small></div><span class="pill sm">Changed</span></div>'
        '</section>'
        '<details class="ux-sp-details"><summary>Details</summary>'
        '<dl class="sp-env"><dt>Project</dt><dd>Atlas · main</dd><dt>Workspace</dt><dd>Local</dd></dl>'
        '</details>'
        '</div></div>'
    )
    add("Crew session", "session-team-clean", "Session panel · Team clean",
        "Simplified Team Session panel (#3796): 3 calm sections (Workers with click-to-expand disclosure + reachable Continue, Shared tasks, Deliverables) plus a single collapsed Details disclosure. Zero internal jargon or duplicated metrics.",
        calm_sidebar() + f'<div class="workarea">{thread_header("Remember notifications", "Atlas · Team", panel_open=True)}{calm_thread_body()}{clean_composer()}</div>' + team_panel)

    # ---------------------------------------------------------------- #3797
    def settings_sidebar(active="settings-sidebar-synced", drawer=False):
        groups = [
            ("settings-sidebar-synced", "General"),
            ("preferences-chat", "Chat & Code"),
            ("preferences-projects", "Projects"),
            ("preferences-crew", "Crew & automation"),
            ("preferences-access", "Connections & access"),
            ("preferences-account", "Account & usage"),
        ]
        nav_links = "".join(
            f'<a class="{"active" if target == active else ""}" href="#{target}">{label}</a>'
            for target, label in groups
        )
        cls = "ux-settings-aside is-drawer" if drawer else "ux-settings-aside"
        return (
            f'<aside class="{cls}" aria-label="Settings navigation">'
            f'{link("Return to workspace", "ux-thread-inline-receipts", "ux-sb-return", "back")}'
            '<input class="ux-sb-search-input" type="search" aria-label="Search settings" placeholder="Search settings">'
            + nav_links
            + '</aside>'
        )

    def settings_content(*, narrow_bar=False, width_attr=""):
        rows = [
            ("Launch at login", "Open Orbyn automatically when you sign in", False),
            ("Desktop notifications", "Show updates for questions and approvals", True),
            ("Reduce motion", "Disable non-essential animations across the workspace", False),
            ("Spell check", "Highlight spelling issues while drafting messages", True),
        ]
        switches = "".join(
            f'<div class="ux-setting-row"><div><b>{title}</b><small>{desc}</small></div>'
            f'<input class="ux-switch" type="checkbox" role="switch" aria-label="{title}"{" checked" if on else ""}></div>'
            for title, desc, on in rows
        )
        top_bar = (
            '<div class="ux-settings-narrow-bar">'
            f'{glyph("side", "Open Settings navigation", "settings-sidebar-synced")}'
            '<strong>Settings · General</strong></div>'
        ) if narrow_bar else ""
        attr = f' data-width="{width_attr}"' if width_attr else ""
        return (
            f'<div class="ux-settings-workarea"{attr}>{top_bar}'
            '<div class="ux-settings-scroll"><div class="measure form">'
            '<h1>General</h1>'
            + switches
            + line("Appearance", "System", "Change", "preferences")
            + '</div></div>'
            '<div class="ux-toast" role="status"><span class="ux-rc-mark good" aria-hidden="true">✓</span><span>Saved · Preferences updated</span></div>'
            '</div>'
        )

    add("Settings", "settings-sidebar-synced", "Settings · synced sidebar",
        "Synced Settings sidebar (#3797): matches Chat sidebar width (260px / var(--sidebar-w)), top padding, 32px row height, and hover tokens; single scroll container with hidden desktop scrollbar; distinct Return to workspace vs History Back label; bottom-right toast clearance above Settings switches.",
        settings_sidebar() + settings_content())

    add("Settings", "settings-sidebar-narrow", "Settings · 640px narrow",
        "640px responsive Settings variant (#3797): synced 260px Settings sidebar drawer with 32px row height, single scroll container, Return to workspace label, and bottom-right toast clearance above Settings switches.",
        settings_sidebar(drawer=True) + '<div class="ux-settings-scrim" aria-hidden="true"></div>' + settings_content(narrow_bar=True, width_attr="640"),
        narrow=True)
