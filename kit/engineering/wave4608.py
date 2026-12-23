"""Pass 644 — #4608 Multi-Project Orbyn Studio UI Redesign Phase 0 frames (Master #4613)."""


def wave4608_frames(*, add, face):
    # Crisp inline icons (1px-1.8px hairline stroke, currentColor, aria-hidden)
    def svg_ico(paths, size=15, stroke=1.8):
        return (
            f'<svg class="w4608-ico" width="{size}" height="{size}" viewBox="0 0 24 24" '
            f'fill="none" stroke="currentColor" stroke-width="{stroke}" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{paths}</svg>'
        )

    ICO_WORKFLOWS = svg_ico(
        '<rect x="3" y="3" width="6" height="6" rx="1.5"/><rect x="15" y="15" width="6" height="6" rx="1.5"/>'
        '<path d="M9 6h4a2 2 0 0 1 2 2v7"/>',
        16,
    )
    ICO_BOOK = svg_ico(
        '<path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/>'
        '<path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/>',
        16,
    )
    ICO_SETTINGS = svg_ico(
        '<circle cx="12" cy="12" r="3"/>'
        '<path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 1 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 '
        '1.65 1.65 0 0 0-1 1.51V21a2 2 0 1 1-4 0v-.09a1.65 1.65 0 0 0-1-1.51 1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 1 1-2.83-2.83'
        'l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 1 1 0-4h.09a1.65 1.65 0 0 0 1.51-1 '
        '1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 1 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3'
        'a2 2 0 1 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 1 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9'
        'c.26.6.85 1 1.51 1H21a2 2 0 1 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"/>',
        16,
    )
    ICO_SEARCH = svg_ico('<circle cx="11" cy="11" r="7"/><line x1="20" y1="20" x2="16.2" y2="16.2"/>', 13, 2)
    ICO_PLUS = svg_ico('<line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/>', 14, 2)
    ICO_BRANCH = svg_ico(
        '<line x1="6" y1="3" x2="6" y2="15"/><circle cx="18" cy="6" r="3"/>'
        '<circle cx="6" cy="18" r="3"/><path d="M18 9a9 9 0 0 1-9 9"/>',
        12,
        2,
    )
    ICO_CHECK = svg_ico('<polyline points="20 6 9 17 4 12"/>', 12, 2.3)
    ICO_SHIELD = svg_ico('<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>', 13, 2)
    ICO_PANEL = svg_ico('<rect x="3" y="3" width="18" height="18" rx="2"/><line x1="15" y1="3" x2="15" y2="21"/>', 15, 1.8)
    ICO_DOTS = (
        '<svg class="w4608-ico" width="15" height="15" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">'
        '<circle cx="5" cy="12" r="1.7"/><circle cx="12" cy="12" r="1.7"/><circle cx="19" cy="12" r="1.7"/></svg>'
    )
    ICO_ALERT = svg_ico(
        '<circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/>',
        13,
        2.1,
    )
    ICO_CHEV_DOWN = svg_ico('<polyline points="6 9 12 15 18 9"/>', 12, 2)
    ICO_SPINNER = svg_ico('<path d="M21 12a9 9 0 1 1-6.219-8.56"/>', 14, 2.2)
    ICO_STOP_SQ = (
        '<svg class="w4608-ico" width="11" height="11" viewBox="0 0 16 16" fill="currentColor" aria-hidden="true">'
        '<rect x="3" y="3" width="10" height="10" rx="2"/></svg>'
    )
    ICO_TERMINAL_BRAND = svg_ico(
        '<polyline points="5 8 10 12 5 16"/><line x1="12" y1="16" x2="19" y2="16"/>',
        17,
        2.2,
    )
    ICO_CONTEXT_RING = (
        '<svg class="w4608-ring-svg" width="15" height="15" viewBox="0 0 20 20" aria-hidden="true">'
        '<circle class="w4608-ring-track" cx="10" cy="10" r="7" fill="none" stroke-width="2.2"/>'
        '<circle class="w4608-ring-fill" cx="10" cy="10" r="7" fill="none" stroke-width="2.2" '
        'stroke-dasharray="11 44" stroke-linecap="round" transform="rotate(-90 10 10)"/></svg>'
    )

    def handoff_chip(role, label):
        return (
            f'<span class="w4608-mention" data-handoff-chip="{role}">'
            f'<span class="w4608-mention-face">{face(role, "", 14)}</span>'
            f'<span>@{label}</span></span>'
        )

    # ------------------------------------------------------------------
    # Plane 1: Far-left 64px Multi-Project Dock
    # ------------------------------------------------------------------
    def project_dock(active="atlas"):
        inbox_active = active == "inbox"
        inbox_cls = "w4608-dock-brand active" if inbox_active else "w4608-dock-brand"
        inbox_cur = ' aria-current="page"' if inbox_active else ""

        projects = [
            ("atlas", "AT", "Atlas", "builder", True, "", "studio-shell-workspace", "active run"),
            ("prophet", "PR", "Prophet", "researcher", True, "1", "studio-all-projects-inbox", "1 approval waiting, active run"),
            ("orbit", "OR", "Orbit", "reviewer", False, "1", "studio-all-projects-inbox", "1 approval waiting"),
            ("harbor", "HB", "Harbor", "chief", False, "!", "studio-all-projects-inbox", "1 failed check"),
        ]

        tiles_html = []
        for pid, mono, name, color_role, is_live, badge_text, target, status_text in projects:
            is_active = active == pid
            cls = "w4608-proj-tile active" if is_active else "w4608-proj-tile"
            cur = ' aria-current="page"' if is_active else ""
            live_cls = "w4608-proj-live secondary" if (is_live and badge_text) else "w4608-proj-live"
            live_dot = f'<span class="{live_cls}" data-project-live="true" aria-hidden="true"></span>' if is_live else ""
            badge_cls = "w4608-proj-badge bad" if badge_text == "!" else "w4608-proj-badge"
            badge = (
                f'<span class="{badge_cls}" data-project-badge="{badge_text}" aria-hidden="true">{badge_text}</span>'
                if badge_text
                else ""
            )
            status_desc = f", {status_text}" if status_text else ""
            tiles_html.append(
                f'<a class="{cls}" href="#{target}" data-project-tile="{pid}" '
                f'aria-label="{name}{status_desc}" title="{name}"{cur}>'
                f'<span>{mono}</span>'
                f'<span class="w4608-proj-dot {color_role}" aria-hidden="true"></span>'
                f'{live_dot}{badge}</a>'
            )

        return (
            '<nav class="w4608-dock" aria-label="Projects dock" data-studio-plane="dock">'
            f'<a class="{inbox_cls}" href="#studio-all-projects-inbox" data-dock-action="inbox" '
            f'aria-label="All projects and Inbox" title="All projects &amp; Inbox"{inbox_cur}>'
            f'{ICO_TERMINAL_BRAND}<span class="w4608-brand-dot" aria-hidden="true"></span></a>'
            '<span class="w4608-dock-sep" aria-hidden="true"></span>'
            '<div class="w4608-dock-tiles" role="group" aria-label="Project workspaces">'
            + "".join(tiles_html)
            + f'<a class="w4608-dock-add" href="#switch-project" data-dock-action="add-project" '
            f'aria-label="Add project" title="Add project">{ICO_PLUS}</a>'
            '</div>'
            '<span class="w4608-dock-spacer" aria-hidden="true"></span>'
            '<div class="w4608-dock-utils" data-dock-utils="true" role="group" aria-label="Global utilities">'
            f'<a class="w4608-dock-util" href="#crew-workflows-list" aria-label="Workflows" title="Workflows">{ICO_WORKFLOWS}</a>'
            f'<a class="w4608-dock-util" href="#work-skills" aria-label="Memory and Skills" title="Memory &amp; Skills">{ICO_BOOK}</a>'
            f'<a class="w4608-dock-util" href="#settings-redesign-nav-general" aria-label="Settings" title="Settings">{ICO_SETTINGS}</a>'
            '</div>'
            '</nav>'
        )

    # ------------------------------------------------------------------
    # Plane 2: Focused 272px Project Sidebar
    # ------------------------------------------------------------------
    def project_sidebar(*, active_thread="sidebar-chief", is_drawer=False, live_tag="QA running"):
        crew_members = [
            ("chief", "Chief", "chief", True),
            ("builder", "Builder", "working-builder", False),
            ("reviewer", "Reviewer", "working-reviewer", False),
            ("qa", "QA", "working-qa", False),
        ]
        crew_items = "".join(
            f'<a class="w4608-crew-item{" active" if selected else ""}" href="#crew-team" data-crew-role="{role}">'
            f'<span class="w4608-crew-avatar-wrap">'
            f'<span class="w4608-crew-ring {ring_cls}" aria-hidden="true"></span>'
            f'{face(role, "working" if ring_cls.startswith("working") else "", 28)}'
            f'</span>'
            f'<span class="w4608-crew-name">{label}</span></a>'
            for role, label, ring_cls, selected in crew_members
        )

        avatar_stack = (
            '<span class="w4608-avatar-stack" role="group" aria-label="Chief of Staff, Builder and Reviewer">'
            f'<span class="w4608-mini-face">{face("chief", "", 16)}</span>'
            f'<span class="w4608-mini-face">{face("builder", "", 16)}</span>'
            f'<span class="w4608-mini-face">{face("reviewer", "", 16)}</span>'
            '</span>'
        )

        drawer_project_strip = (
            '<nav class="w4608-drawer-projects" aria-label="Switch project" data-drawer-project-switcher="true">'
            '<a class="w4608-dpill" href="#studio-all-projects-inbox" data-drawer-project="inbox">Inbox</a>'
            '<a class="w4608-dpill active" href="#studio-shell-workspace" aria-current="page" data-drawer-project="atlas">'
            '<span class="w4608-dpill-dot builder" aria-hidden="true"></span>Atlas</a>'
            '<a class="w4608-dpill" href="#studio-all-projects-inbox" data-drawer-project="prophet" aria-label="Prophet, 1 approval waiting">'
            '<span class="w4608-dpill-dot researcher" aria-hidden="true"></span>Prophet'
            '<span class="w4608-dpill-badge" aria-hidden="true">1</span></a>'
            '<a class="w4608-dpill" href="#studio-all-projects-inbox" data-drawer-project="orbit" aria-label="Orbit, 1 approval waiting">'
            '<span class="w4608-dpill-dot reviewer" aria-hidden="true"></span>Orbit'
            '<span class="w4608-dpill-badge" aria-hidden="true">1</span></a>'
            '<a class="w4608-dpill" href="#studio-all-projects-inbox" data-drawer-project="harbor" aria-label="Harbor, 1 failed check">'
            '<span class="w4608-dpill-dot chief" aria-hidden="true"></span>Harbor'
            '<span class="w4608-dpill-badge bad" aria-hidden="true">!</span></a>'
            '</nav>'
        ) if is_drawer else ""

        cls = "w4608-sidebar w4608-narrow-drawer" if is_drawer else "w4608-sidebar"
        role_attr = ' role="dialog" aria-label="Projects and threads" data-narrow-drawer="open"' if is_drawer else ' aria-label="Project sidebar"'

        return (
            f'<aside class="{cls}"{role_attr} data-studio-plane="sidebar">'
            + drawer_project_strip
            + '<div class="w4608-sb-top" data-sidebar-header="true">'
            '<div class="w4608-sb-proj-title">'
            '<div class="w4608-sb-proj-name">'
            '<span class="w4608-sb-proj-dot builder" aria-hidden="true"></span>'
            '<span>Atlas</span>'
            '</div>'
            '<div class="w4608-sb-proj-meta">main · 2 worktrees</div>'
            '</div>'
            '<div class="w4608-sb-actions">'
            f'<a class="w4608-circle-btn" href="#search-chats" aria-label="Search threads (Cmd+K)" title="Search (⌘K)">{ICO_SEARCH}</a>'
            f'<a class="w4608-circle-btn primary-dot" href="#chat-empty" aria-label="New thread in Atlas" title="New thread">{ICO_PLUS}</a>'
            '</div>'
            '</div>'
            '<section class="w4608-crew-box" aria-label="Project Crew" data-crew-strip="true">'
            '<div class="w4608-crew-head">'
            '<span class="w4608-sec-label">Project Crew</span>'
            '<span class="w4608-crew-status"><span class="w4608-live-dot" aria-hidden="true"></span>3 active</span>'
            '</div>'
            f'<div class="w4608-crew-row">{crew_items}</div>'
            '</section>'
            '<div class="w4608-sb-threads" data-thread-list="task-first">'
            '<div class="w4608-thread-group" role="group" aria-label="Active threads">'
            '<div class="w4608-group-hd"><span class="w4608-sec-label">Active</span><span class="w4608-group-count">2</span></div>'
            f'<a class="w4608-thread-row{" selected" if active_thread == "sidebar-chief" else ""}" '
            f'href="#studio-shell-workspace" data-thread-selected="{"true" if active_thread == "sidebar-chief" else "false"}" '
            'data-parent-owner="chief">'
            '<div class="w4608-tr-top">'
            '<span class="w4608-tr-title">Fix sidebar parent thread identity</span>'
            '<span class="w4608-tr-time">now</span>'
            '</div>'
            '<div class="w4608-tr-meta">'
            + avatar_stack
            + f'<span class="w4608-tr-live-tag">{live_tag}</span>'
            '</div>'
            '</a>'
            '<a class="w4608-thread-row" href="#studio-multibot-timeline" data-parent-owner="chief">'
            '<div class="w4608-tr-top">'
            '<span class="w4608-tr-title">DraftView composer padding</span>'
            '<span class="w4608-tr-time">42m</span>'
            '</div>'
            '<div class="w4608-tr-meta">'
            '<span class="w4608-tr-branch">fix/draft-padding</span>'
            '<span aria-hidden="true">·</span>'
            '<span class="w4608-tr-ok-tag">Merged</span>'
            '</div>'
            '</a>'
            '</div>'
            '<div class="w4608-thread-group" role="group" aria-label="Recent threads">'
            '<div class="w4608-group-hd"><span class="w4608-sec-label">Recent</span><span class="w4608-group-count">4</span></div>'
            '<a class="w4608-thread-row" href="#chat-history">'
            '<div class="w4608-tr-top"><span class="w4608-tr-title">Verify SQLite upgrade migrations</span><span class="w4608-tr-time">2h</span></div>'
            '<div class="w4608-tr-meta"><span class="w4608-tr-branch">fix/sqlite-migrations</span></div>'
            '</a>'
            '<a class="w4608-thread-row" href="#chat-complete">'
            '<div class="w4608-tr-top"><span class="w4608-tr-title">Harden daemon reconnect backoff</span><span class="w4608-tr-time">5h</span></div>'
            '<div class="w4608-tr-meta"><span class="w4608-tr-branch">fix/reconnect-backoff</span></div>'
            '</a>'
            '<a class="w4608-thread-row" href="#chat-history">'
            '<div class="w4608-tr-top"><span class="w4608-tr-title">Accessibility focus-ring audit</span><span class="w4608-tr-time">1d</span></div>'
            '<div class="w4608-tr-meta"><span class="w4608-tr-branch">a11y/focus-rings</span></div>'
            '</a>'
            '<a class="w4608-thread-row" href="#chat-complete">'
            '<div class="w4608-tr-top"><span class="w4608-tr-title">Remote build cache telemetry</span><span class="w4608-tr-time">2d</span></div>'
            '<div class="w4608-tr-meta"><span class="w4608-tr-branch">perf/remote-cache</span></div>'
            '</a>'
            '</div>'
            '</div>'
            '<a class="w4608-cross-alert" href="#studio-all-projects-inbox" data-cross-project-nudge="true">'
            f'<span class="w4608-cross-alert-copy" role="status">{ICO_ALERT}<span>2 approvals · 1 failed</span></span>'
            '<span class="w4608-cross-jump">Inbox →</span>'
            '</a>'
            '<a class="w4608-sb-foot" href="#plugins-hub" data-connections-pill="true" data-route="#/plugins" '
            'aria-label="Connections — open Plugins">'
            '<span class="w4608-sb-foot-left"><span class="w4608-live-dot" aria-hidden="true"></span><span>Connections</span></span>'
            '<span class="w4608-tool-icons" aria-hidden="true">'
            '<span class="w4608-tool-pill">GH</span>'
            '<span class="w4608-tool-pill">MC</span>'
            '<span class="w4608-tool-pill">CR</span>'
            '</span>'
            '</a>'
            '</aside>'
        )

    # ------------------------------------------------------------------
    # All-Projects Sidebar (for studio-all-projects-inbox)
    # ------------------------------------------------------------------
    def inbox_sidebar():
        return (
            '<aside class="w4608-sidebar" aria-label="All projects overview" data-studio-plane="sidebar">'
            '<div class="w4608-sb-top" data-sidebar-header="true">'
            '<div class="w4608-sb-proj-title">'
            '<div class="w4608-sb-proj-name"><span>All Projects</span></div>'
            '<div class="w4608-sb-proj-meta">4 workspaces · 2 running</div>'
            '</div>'
            '<div class="w4608-sb-actions">'
            f'<a class="w4608-circle-btn" href="#search-chats" aria-label="Search all projects (Cmd+K)" title="Search (⌘K)">{ICO_SEARCH}</a>'
            '</div>'
            '</div>'
            '<div class="w4608-sb-threads">'
            '<div class="w4608-thread-group" role="group" aria-label="Inbox views">'
            '<div class="w4608-group-hd"><span class="w4608-sec-label">Triage</span><span class="w4608-group-count">5</span></div>'
            '<a class="w4608-thread-row selected" href="#studio-all-projects-inbox" aria-current="page">'
            '<div class="w4608-tr-top"><span class="w4608-tr-title">Inbox &amp; Attention</span><span class="w4608-inbox-count warn">3</span></div>'
            '<div class="w4608-tr-meta"><span>2 approvals · 1 failed check</span></div>'
            '</a>'
            '<a class="w4608-thread-row" href="#studio-shell-workspace">'
            '<div class="w4608-tr-top"><span class="w4608-tr-title">Active runs</span><span class="w4608-inbox-count good">2</span></div>'
            '<div class="w4608-tr-meta"><span>Atlas · Prophet</span></div>'
            '</a>'
            '</div>'
            '<div class="w4608-thread-group" role="group" aria-label="Projects">'
            '<div class="w4608-group-hd"><span class="w4608-sec-label">Projects</span><span class="w4608-group-count">4</span></div>'
            '<a class="w4608-thread-row" href="#studio-shell-workspace">'
            '<div class="w4608-tr-top"><span class="w4608-tr-title"><span class="w4608-inline-dot builder"></span>Atlas</span><span class="w4608-tr-ok-tag">Running</span></div>'
            '<div class="w4608-tr-meta"><span class="w4608-tr-branch">fix/sidebar-chief · 2 wt</span></div>'
            '</a>'
            '<a class="w4608-thread-row" href="#studio-all-projects-inbox">'
            '<div class="w4608-tr-top"><span class="w4608-tr-title"><span class="w4608-inline-dot researcher"></span>Prophet</span><span class="w4608-tr-warn-tag">1 approval</span></div>'
            '<div class="w4608-tr-meta"><span class="w4608-tr-branch">feat/forecast-cache</span></div>'
            '</a>'
            '<a class="w4608-thread-row" href="#studio-all-projects-inbox">'
            '<div class="w4608-tr-top"><span class="w4608-tr-title"><span class="w4608-inline-dot reviewer"></span>Orbit</span><span class="w4608-tr-warn-tag">1 approval</span></div>'
            '<div class="w4608-tr-meta"><span class="w4608-tr-branch">fix/token-refresh</span></div>'
            '</a>'
            '<a class="w4608-thread-row" href="#studio-all-projects-inbox">'
            '<div class="w4608-tr-top"><span class="w4608-tr-title"><span class="w4608-inline-dot chief"></span>Harbor</span><span class="w4608-tr-bad-tag">Failed</span></div>'
            '<div class="w4608-tr-meta"><span class="w4608-tr-branch">fix/tls-cert-rotation</span></div>'
            '</a>'
            '</div>'
            '</div>'
            '<a class="w4608-sb-foot" href="#plugins-hub" data-connections-pill="true" data-route="#/plugins" '
            'aria-label="Connections — open Plugins">'
            '<span class="w4608-sb-foot-left"><span class="w4608-live-dot" aria-hidden="true"></span><span>Connections</span></span>'
            '<span class="w4608-tool-icons" aria-hidden="true">'
            '<span class="w4608-tool-pill">GH</span>'
            '<span class="w4608-tool-pill">MC</span>'
            '<span class="w4608-tool-pill">CR</span>'
            '</span>'
            '</a>'
            '</aside>'
        )

    # ------------------------------------------------------------------
    # Calm 2-Zone ThreadTopBar
    # ------------------------------------------------------------------
    def thread_topbar(*, git_popover_open=False, narrow=False, ci_warning=False):
        if narrow:
            return (
                '<header class="w4608-topbar narrow" data-studio-topbar="2-zone">'
                '<div class="w4608-tb-left">'
                '<span class="w4608-tb-title">Fix sidebar parent…</span>'
                '</div>'
                '<div class="w4608-tb-right">'
                f'<a class="w4608-access-pill" href="#preferences-access" data-access-shield="supervised">'
                f'{ICO_SHIELD}<span>Supervised</span></a>'
                '</div>'
                '</header>'
            )

        if git_popover_open:
            pr_pill = (
                f'<button type="button" class="w4608-chip pr open" data-git-pr-pill="true" '
                f'aria-expanded="true" aria-controls="w4608-git-popover">'
                f'{ICO_CHECK}<span>PR #4604 · 5/5</span>{ICO_CHEV_DOWN}</button>'
            )
        elif ci_warning:
            pr_pill = (
                f'<a class="w4608-chip pr-warn" href="#studio-topbar-git-popover" data-git-pr-pill="true">'
                f'{ICO_ALERT}<span>PR #4604 · CI 4/5</span></a>'
            )
        else:
            pr_pill = (
                f'<a class="w4608-chip pr" href="#studio-topbar-git-popover" data-git-pr-pill="true">'
                f'{ICO_CHECK}<span>PR #4604 · 5/5</span></a>'
            )

        return (
            '<header class="w4608-topbar" data-studio-topbar="2-zone">'
            '<div class="w4608-tb-left">'
            '<span class="w4608-tb-title">Fix sidebar parent thread identity</span>'
            f'<a class="w4608-chip mono" href="#studio-topbar-git-popover">{ICO_BRANCH}<span>fix/sidebar-chief</span></a>'
            + pr_pill
            + '</div>'
            '<div class="w4608-tb-right">'
            '<div class="w4608-segmented" role="group" aria-label="Workspace view">'
            '<a class="w4608-seg-item active" href="#studio-shell-workspace" aria-current="page">Chat</a>'
            '<a class="w4608-seg-item" href="#work-diff">Diff <span class="w4608-diff-add">+48</span> '
            '<span class="w4608-diff-del">-19</span></a>'
            '</div>'
            f'<a class="w4608-access-pill" href="#preferences-access" data-access-shield="supervised">'
            f'{ICO_SHIELD}<span>Supervised</span></a>'
            f'<a class="w4608-icon-btn" href="#panel-crew" aria-label="Toggle side panel" title="Toggle side panel">{ICO_PANEL}</a>'
            f'<a class="w4608-icon-btn" href="#studio-mission-dock-expanded" aria-label="Thread actions" title="More actions">{ICO_DOTS}</a>'
            '</div>'
            '</header>'
        )

    # ------------------------------------------------------------------
    # Consolidated Git / PR / Issue Popover
    # ------------------------------------------------------------------
    def git_status_popover():
        return (
            '<div id="w4608-git-popover" class="w4608-git-popover" role="dialog" '
            'aria-label="Git, pull request and issue status" data-git-popover="open">'
            '<div class="w4608-gp-section">'
            '<div class="w4608-gp-label">Branch &amp; worktree</div>'
            '<div class="w4608-gp-row">'
            '<div><b class="w4608-mono">fix/sidebar-chief</b>'
            '<small><span class="w4608-mono">wt/sidebar-chief</span> · 2 ahead of main</small></div>'
            '<span class="w4608-status-pill good">Clean · 3 PR files</span>'
            '</div>'
            '</div>'
            '<div class="w4608-gp-section">'
            '<div class="w4608-gp-label">Pull request</div>'
            '<div class="w4608-gp-row">'
            '<div><b>PR #4604 · Fix sidebar parent thread identity</b>'
            '<small>Checks: Typecheck, Vitest, Arch, Contrast, Lint</small></div>'
            '<span class="w4608-status-pill good">✓ 5/5 passed</span>'
            '</div>'
            '</div>'
            '<div class="w4608-gp-section">'
            '<div class="w4608-gp-label">Linked issues</div>'
            '<div class="w4608-gp-issues">'
            '<a class="w4608-gp-issue" href="#work-issues"><span class="w4608-mono">#4604</span>'
            '<span>Parent sidebar rows keep Chief of Staff identity</span></a>'
            '<a class="w4608-gp-issue" href="#work-issues"><span class="w4608-mono">#4613</span>'
            '<span>Multi-Project Orbyn Studio UI tracker</span></a>'
            '</div>'
            '</div>'
            '<div class="w4608-gp-actions" role="group" aria-label="Git actions">'
            '<a class="w4608-btn" href="#code-git">Commit</a>'
            '<a class="w4608-btn" href="#scm-prewrite-identity-preview">Push branch</a>'
            '<a class="w4608-btn" href="#work-reviews">Open PR</a>'
            '<a class="w4608-btn" href="#switch-project">Worktrees</a>'
            '</div>'
            '</div>'
        )

    # ------------------------------------------------------------------
    # Editorial Multi-Bot Timeline
    # ------------------------------------------------------------------
    def editorial_timeline(*, include_failed_waiting=False, compact=False):
        user_turn = (
            '<div class="w4608-user-row">'
            '<div class="w4608-user-bubble">'
            'Keep parent sidebar rows as Chief of Staff when delegating to Reviewer, and verify with matched before/after screenshots.'
            '</div>'
            '</div>'
        )

        chief_turn = (
            '<article class="w4608-chief-turn" aria-label="Chief of Staff message">'
            f'<span class="w4608-turn-avatar">{face("chief", "", 30)}</span>'
            '<div class="w4608-turn-body">'
            '<div class="w4608-turn-hd">'
            '<span class="w4608-speaker-name">Chief of Staff</span>'
            '<span class="w4608-role-tag">Coordinator</span>'
            '</div>'
            '<p class="w4608-chief-text">'
            'Found the regression in <code class="w4608-code">ThreadRow.tsx</code>: delegated worker metadata was overwriting the parent row’s label and face. '
            'I assigned the patch to '
            + handoff_chip("builder", "Builder")
            + ' and independent review to '
            + handoff_chip("reviewer", "Reviewer")
            + (
                ' before visual verification with ' + handoff_chip("qa", "QA") + '.'
                if include_failed_waiting
                else '.'
            )
            + '</p>'
            '</div>'
            '</article>'
        )

        builder_card = (
            '<article class="w4608-dispatch-card builder" data-dispatch-role="builder" aria-label="Builder dispatch card">'
            '<div class="w4608-dc-head">'
            '<div class="w4608-dc-who">'
            f'{face("builder", "", 22)}'
            '<span class="w4608-dc-name builder">Builder</span>'
            '<span class="w4608-role-tag">Code</span>'
            '</div>'
            '<span class="w4608-dc-meta">wt/sidebar-chief · Sonnet 4.6</span>'
            '</div>'
            '<p class="w4608-dc-text">'
            'Added <code class="w4608-code">deriveChiefState(thread, bots)</code> in <code class="w4608-code">ThreadRow.tsx</code> '
            'and <code class="w4608-code">SidebarChrome.tsx</code> so parent threads keep Chief of Staff identity while rolling up live worker status.'
            '</p>'
            '<div class="w4608-dc-foot">'
            '<span class="w4608-dc-pass">✓ 283/283 sidebar Vitest</span>'
            '<span class="w4608-dc-stat">3 files (+48 -19)</span>'
            '<a class="w4608-dc-link" href="#work-diff">Inspect diff →</a>'
            '</div>'
            '</article>'
        )

        reviewer_card = (
            '<article class="w4608-dispatch-card reviewer" data-dispatch-role="reviewer" aria-label="Reviewer dispatch card">'
            '<div class="w4608-dc-head">'
            '<div class="w4608-dc-who">'
            f'{face("reviewer", "", 22)}'
            '<span class="w4608-dc-name reviewer">Reviewer</span>'
            '<span class="w4608-role-tag">Pre-PR</span>'
            '</div>'
            '<span class="w4608-dc-meta">read-only · 0 blockers</span>'
            '</div>'
            '<p class="w4608-dc-text">'
            'Verified paused-worker rollup and nested sub-bot click paths after '
            + handoff_chip("builder", "Builder")
            + '’s update. Ready for visual sign-off.'
            '</p>'
            '</article>'
        )

        failed_waiting_card = (
            '<article class="w4608-dispatch-card attention" data-dispatch-role="qa" data-dispatch-state="failed-waiting" '
            'aria-label="QA failed check waiting for approval">'
            '<div class="w4608-dc-head">'
            '<div class="w4608-dc-who">'
            f'{face("qa", "", 22, failed=True)}'
            '<span class="w4608-dc-name">QA</span>'
            '<span class="w4608-status-pill bad" data-non-color-status="failed">✕ Check failed</span>'
            '<span class="w4608-status-pill wait" data-non-color-status="waiting">⚠ Waiting for approval</span>'
            '</div>'
            '<span class="w4608-dc-meta">playwright · 390px baseline</span>'
            '</div>'
            '<p class="w4608-dc-text">'
            'Initial narrow-drawer snapshot differed by 4 px because <code class="w4608-code">drawer-narrow-light.png</code> '
            'baseline is missing. Approve writing the new baseline or retry with existing fixtures.'
            '</p>'
            '<div class="w4608-dc-actions">'
            '<a class="w4608-btn primary" href="#chat-approval">Approve baseline</a>'
            '<a class="w4608-btn" href="#crew-verified">Retry QA</a>'
            '</div>'
            '</article>'
        ) if include_failed_waiting else ""

        live_role = "reviewer" if include_failed_waiting else "qa"
        live_text = (
            '<strong>Reviewer</strong> is checking the updated diff · 9s'
            if include_failed_waiting
            else '<strong>QA</strong> is capturing matched before/after screenshots · 14s'
        )
        live_line = (
            '<div class="w4608-live-line" data-live-activity="true" role="status">'
            f'{face(live_role, "working", 20)}'
            '<span class="w4608-live-dots" aria-hidden="true"><i></i><i></i><i></i></span>'
            f'<span>{live_text}</span>'
            '</div>'
        )

        if compact:
            return (
                '<div class="w4608-canvas compact" data-studio-timeline="editorial">'
                '<div class="w4608-stream">'
                + user_turn
                + chief_turn
                + '<div class="w4608-dispatch-group compact">'
                + builder_card
                + '</div>'
                + live_line
                + '</div></div>'
            )

        return (
            '<div class="w4608-canvas" data-studio-timeline="editorial">'
            '<div class="w4608-stream">'
            + user_turn
            + chief_turn
            + '<div class="w4608-dispatch-group">'
            + builder_card
            + reviewer_card
            + failed_waiting_card
            + '</div>'
            + live_line
            + '</div></div>'
        )

    # ------------------------------------------------------------------
    # Unified Mission Dock (Collapsed or Expanded) + Composer Pill + Quiet Footer
    # ------------------------------------------------------------------
    def bottom_dock(*, expanded=False, narrow=False):
        if expanded:
            mission_card = (
                '<section class="w4608-mission-card expanded" data-mission-dock="expanded" aria-label="Mission dock">'
                '<div class="w4608-mc-head">'
                '<div class="w4608-mc-left">'
                f'<span class="w4608-spinner" aria-hidden="true">{ICO_SPINNER}</span>'
                '<div class="w4608-mc-copy">'
                '<div class="w4608-mc-goal">Keep parent sidebar rows as Chief of Staff and verify PR #4604</div>'
                '<div class="w4608-mc-sub">'
                '<span>3 of 4 tasks done</span><span aria-hidden="true">·</span>'
                '<span class="w4608-mc-pill">2 queued</span><span aria-hidden="true">·</span>'
                '<span>4m 18s</span>'
                '</div>'
                '</div>'
                '</div>'
                '<div class="w4608-mc-actions">'
                '<button type="button" class="w4608-mc-btn active" aria-expanded="true" aria-controls="w4608-dock-details">Details ▴</button>'
                '<button type="button" class="w4608-mc-btn">Pause</button>'
                '<a class="w4608-mc-btn stop" href="#crew-run-stop-confirm">Stop</a>'
                '</div>'
                '</div>'
                '<div id="w4608-dock-details" class="w4608-dock-panels">'
                '<div class="w4608-dock-panel" data-dock-section="todos" role="region" aria-label="To-dos">'
                '<div class="w4608-dock-panel-hd">'
                '<span class="w4608-sec-label">To-dos</span>'
                '<span class="w4608-mono-muted">3/4 done</span>'
                '</div>'
                '<ul class="w4608-todo-list">'
                '<li class="w4608-todo-item done"><span class="w4608-todo-mark good" aria-hidden="true">✓</span>'
                '<span class="w4608-todo-text">Preserve Chief of Staff label &amp; face in ThreadRow.tsx</span>'
                '<span class="w4608-todo-who">Builder</span></li>'
                '<li class="w4608-todo-item done"><span class="w4608-todo-mark good" aria-hidden="true">✓</span>'
                '<span class="w4608-todo-text">Run sidebar Vitest suite (283/283 passed)</span>'
                '<span class="w4608-todo-who">Builder</span></li>'
                '<li class="w4608-todo-item done"><span class="w4608-todo-mark good" aria-hidden="true">✓</span>'
                '<span class="w4608-todo-text">Pre-PR review of paused-worker rollup</span>'
                '<span class="w4608-todo-who">Reviewer</span></li>'
                '<li class="w4608-todo-item ongoing"><span class="w4608-todo-mark blue" aria-hidden="true">●</span>'
                '<span class="w4608-todo-text">Capture matched Light, Dark, and Dim screenshots</span>'
                '<span class="w4608-todo-who">QA · 14s</span></li>'
                '</ul>'
                '</div>'
                '<div class="w4608-dock-panel" data-dock-section="queued" role="region" aria-label="Queued prompts">'
                '<div class="w4608-dock-panel-hd">'
                '<span class="w4608-sec-label">Queued prompts</span>'
                '<span class="w4608-mono-muted">2 waiting</span>'
                '</div>'
                '<ul class="w4608-queue-list">'
                '<li class="w4608-queue-item">'
                '<span class="w4608-queue-text">Check narrow 390px drawer alignment after QA finishes</span>'
                '<span class="w4608-queue-actions">'
                '<button type="button" class="w4608-qbtn" data-queue-action="edit">Edit</button>'
                '<button type="button" class="w4608-qbtn" data-queue-action="steer">Steer</button>'
                '<button type="button" class="w4608-qbtn danger" data-queue-action="remove">Remove</button>'
                '</span>'
                '</li>'
                '<li class="w4608-queue-item">'
                '<span class="w4608-queue-text">Draft concise PR summary with before/after table</span>'
                '<span class="w4608-queue-actions">'
                '<button type="button" class="w4608-qbtn" data-queue-action="edit">Edit</button>'
                '<button type="button" class="w4608-qbtn" data-queue-action="steer">Steer</button>'
                '<button type="button" class="w4608-qbtn danger" data-queue-action="remove">Remove</button>'
                '</span>'
                '</li>'
                '</ul>'
                '</div>'
                '</div>'
                '<div class="w4608-dock-workflows" data-dock-section="workflows">'
                '<span class="w4608-mono-muted">1 background task · Playwright screenshot pass</span>'
                '<div class="w4608-wf-actions">'
                '<a class="w4608-qbtn" href="#crew-workflow-save" data-workflow-action="save">Save as workflow</a>'
                '<a class="w4608-qbtn" href="#crew-workflows-list" data-workflow-action="open">Workflows</a>'
                '</div>'
                '</div>'
                '</section>'
            )
        elif narrow:
            mission_card = (
                '<section class="w4608-mission-card compact" data-mission-dock="collapsed" aria-label="Mission dock">'
                '<div class="w4608-mc-left">'
                f'<span class="w4608-spinner" aria-hidden="true">{ICO_SPINNER}</span>'
                '<div class="w4608-mc-copy">'
                '<div class="w4608-mc-goal">Keep parent sidebar rows as Chief…</div>'
                '<div class="w4608-mc-sub"><span>3/4 tasks</span><span aria-hidden="true">·</span>'
                '<span class="w4608-mc-pill">1 queued</span></div>'
                '</div>'
                '</div>'
                '<div class="w4608-mc-actions">'
                '<a class="w4608-mc-btn" href="#studio-mission-dock-expanded">Details ▾</a>'
                '<a class="w4608-mc-btn stop" href="#crew-run-stop-confirm">Stop</a>'
                '</div>'
                '</section>'
            )
        else:
            mission_card = (
                '<section class="w4608-mission-card" data-mission-dock="collapsed" aria-label="Mission dock">'
                '<div class="w4608-mc-left">'
                f'<span class="w4608-spinner" aria-hidden="true">{ICO_SPINNER}</span>'
                '<div class="w4608-mc-copy">'
                '<div class="w4608-mc-goal">Keep parent sidebar rows as Chief of Staff and verify PR #4604</div>'
                '<div class="w4608-mc-sub">'
                '<span>3 of 4 tasks done</span><span aria-hidden="true">·</span>'
                '<span class="w4608-mc-pill">1 queued</span><span aria-hidden="true">·</span>'
                '<span>4m 18s</span>'
                '</div>'
                '</div>'
                '</div>'
                '<div class="w4608-mc-actions">'
                '<a class="w4608-mc-btn" href="#studio-mission-dock-expanded">Details ▾</a>'
                '<button type="button" class="w4608-mc-btn">Pause</button>'
                '<a class="w4608-mc-btn stop" href="#crew-run-stop-confirm">Stop</a>'
                '</div>'
                '</section>'
            )

        placeholder = (
            "Message Chief of Staff…"
            if narrow
            else "Message Chief of Staff… @ files, $ skills, / commands"
        )
        meter = (
            f'<span class="w4608-comp-meter" role="img" aria-label="Context usage 24 percent">{ICO_CONTEXT_RING}<span>24%</span></span>'
            if not narrow
            else ""
        )
        footer = (
            '<div class="w4608-comp-footer" data-composer-footer="quiet">'
            '<div class="w4608-comp-foot-left">'
            '<span>Atlas</span><span aria-hidden="true">·</span><span>worktree isolated</span>'
            '</div>'
            '<a class="w4608-comp-foot-right" href="#chief-settings">'
            f'<span>Team · Auto-route models</span>{ICO_CHEV_DOWN}'
            '</a>'
            '</div>'
        ) if not narrow else (
            '<div class="w4608-comp-footer compact" data-composer-footer="quiet">'
            '<span class="w4608-comp-foot-left">Atlas · isolated</span>'
            '<span class="w4608-comp-foot-right">Team</span>'
            '</div>'
        )

        return (
            f'<div class="w4608-dock-bottom{" narrow" if narrow else ""}">'
            '<div class="w4608-dock-inner">'
            + mission_card
            + '<div class="w4608-composer-pill" data-composer-pill="single-row">'
            f'<a class="w4608-comp-plus" href="#ux-composer-menu" aria-label="Composer actions" title="Attach, model, workflows">{ICO_PLUS}</a>'
            f'<input type="text" class="w4608-comp-input" aria-label="Message Chief of Staff" placeholder="{placeholder}">'
            + meter
            + f'<a class="w4608-comp-send" href="#crew-run-stop-confirm" aria-label="Stop active run" title="Stop">{ICO_STOP_SQ}</a>'
            '</div>'
            + footer
            + '</div></div>'
        )

    # ------------------------------------------------------------------
    # Frame 1: studio-shell-workspace (wide)
    # ------------------------------------------------------------------
    shell_workspace = (
        '<div class="w4608-shell" data-studio-shell="3-plane">'
        + project_dock("atlas")
        + project_sidebar(active_thread="sidebar-chief")
        + '<div class="w4608-main-wrap">'
        '<div class="w4608-sheet" data-studio-plane="sheet">'
        + thread_topbar()
        + editorial_timeline()
        + bottom_dock(expanded=False)
        + '</div></div></div>'
    )
    add(
        "Chat",
        "studio-shell-workspace",
        "Multi-Project Studio · Workspace shell",
        "Multi-Project Orbyn Studio Phase 0 (#4608, Master #4613): 3-plane workspace shell with 64 px Multi-Project Dock (top Inbox button, monogram project tiles with active indicator, green live dot, amber approval badge, + add project, bottom global utilities), 272 px focused Project Sidebar (project header with branch/worktree meta + circular Search & + New buttons, compact horizontal Project Crew strip with 4 role faces + status rings, task-first Active/Recent threads with clustered mini-avatars preserving Chief of Staff parent ownership, cross-project amber attention nudge, Connections footer pill linking to #/plugins), floating inset main sheet (8 px margin, 14 px radius), calm 2-zone ThreadTopBar, editorial multi-bot timeline, ONE unified Mission Dock above the single-row composer pill, and quiet composer footer strip. Light/Dark/Dim; narrow in studio-narrow-drawer.",
        shell_workspace,
    )

    # ------------------------------------------------------------------
    # Frame 2: studio-mission-dock-expanded (wide)
    # ------------------------------------------------------------------
    mission_dock_expanded = (
        '<div class="w4608-shell" data-studio-shell="3-plane">'
        + project_dock("atlas")
        + project_sidebar(active_thread="sidebar-chief")
        + '<div class="w4608-main-wrap">'
        '<div class="w4608-sheet" data-studio-plane="sheet">'
        + thread_topbar()
        + editorial_timeline(compact=True)
        + bottom_dock(expanded=True)
        + '</div></div></div>'
    )
    add(
        "Chat",
        "studio-mission-dock-expanded",
        "Multi-Project Studio · Unified Mission Dock expanded",
        "Multi-Project Orbyn Studio Phase 0 (#4608, Master #4613): expanded state of the ONE unified Mission Dock above the single-row composer pill showing To-dos steps, Queued prompts with Edit / Steer / Remove controls, Pause / Stop controls, and Workflow actions (Save as workflow, Workflows) integrated cleanly inside the expanded dock rather than stacked as a separate floating bar. Light/Dark/Dim.",
        mission_dock_expanded,
    )

    # ------------------------------------------------------------------
    # Frame 3: studio-all-projects-inbox (wide)
    # ------------------------------------------------------------------
    inbox_main = (
        '<header class="w4608-topbar" data-studio-topbar="2-zone">'
        '<div class="w4608-tb-left">'
        '<span class="w4608-tb-title">All Projects &amp; Inbox</span>'
        '<span class="w4608-chip">4 workspaces</span>'
        '<span class="w4608-status-pill wait">⚠ 2 approvals</span>'
        '</div>'
        '<div class="w4608-tb-right">'
        '<div class="w4608-segmented" role="group" aria-label="Inbox filter">'
        '<a class="w4608-seg-item active" href="#studio-all-projects-inbox" aria-current="page">All · 5</a>'
        '<a class="w4608-seg-item" href="#inbox">Approvals · 2</a>'
        '<a class="w4608-seg-item" href="#studio-shell-workspace">Active · 2</a>'
        '</div>'
        f'<a class="w4608-access-pill" href="#preferences-access" data-access-shield="supervised">'
        f'{ICO_SHIELD}<span>Supervised</span></a>'
        '</div>'
        '</header>'
        '<div class="w4608-canvas" data-studio-view="all-projects-inbox">'
        '<div class="w4608-inbox-stream">'
        '<section class="w4608-inbox-section" data-inbox-section="approvals" aria-label="Pending approvals">'
        '<div class="w4608-inbox-sec-hd">'
        '<h3 class="w4608-inbox-sec-title">Pending approvals</h3>'
        '<span class="w4608-status-pill wait">⚠ 2 waiting for you</span>'
        '</div>'
        '<article class="w4608-inbox-card warn">'
        '<div class="w4608-ic-head">'
        '<div class="w4608-ic-who">'
        '<span class="w4608-proj-chip researcher">PR · Prophet</span>'
        f'{face("qa", "waiting", 22)}'
        '<b>Run workspace test suite</b>'
        '</div>'
        '<span class="w4608-mono-muted">feat/forecast-cache · 2m ago</span>'
        '</div>'
        '<p class="w4608-ic-body">QA wants to run <code class="w4608-code">cargo test --workspace</code> in isolated worktree <code class="w4608-code">wt/forecast-cache</code>.</p>'
        '<div class="w4608-ic-actions">'
        '<a class="w4608-btn" href="#crew-cancelled">Deny</a>'
        '<a class="w4608-btn primary" href="#chat-restored">Allow once</a>'
        '<a class="w4608-dc-link" href="#studio-shell-workspace">Open thread →</a>'
        '</div>'
        '</article>'
        '<article class="w4608-inbox-card warn">'
        '<div class="w4608-ic-head">'
        '<div class="w4608-ic-who">'
        '<span class="w4608-proj-chip reviewer">OR · Orbit</span>'
        f'{face("builder", "waiting", 22)}'
        '<b>Grant scoped write access to config/scopes.json</b>'
        '</div>'
        '<span class="w4608-mono-muted">fix/token-refresh · 9m ago</span>'
        '</div>'
        '<p class="w4608-ic-body">Builder requested a 15-minute write lease for <code class="w4608-code">config/scopes.json</code> before running integration checks.</p>'
        '<div class="w4608-ic-actions">'
        '<a class="w4608-btn" href="#crew-cancelled">Deny</a>'
        '<a class="w4608-btn primary" href="#crew-workspace-grant-create">Approve lease</a>'
        '<a class="w4608-dc-link" href="#studio-shell-workspace">Open thread →</a>'
        '</div>'
        '</article>'
        '</section>'
        '<section class="w4608-inbox-section" data-inbox-section="attention" aria-label="Threads needing attention">'
        '<div class="w4608-inbox-sec-hd">'
        '<h3 class="w4608-inbox-sec-title">Needs attention</h3>'
        '<span class="w4608-status-pill bad">✕ 1 failed</span>'
        '</div>'
        '<article class="w4608-inbox-card bad">'
        '<div class="w4608-ic-head">'
        '<div class="w4608-ic-who">'
        '<span class="w4608-proj-chip chief">HB · Harbor</span>'
        f'{face("qa", "", 22, failed=True)}'
        '<b>TLS certificate rotation smoke test failed</b>'
        '</div>'
        '<span class="w4608-mono-muted">fix/tls-cert-rotation · 18m ago</span>'
        '</div>'
        '<p class="w4608-ic-body">Fixture certificate expired in <code class="w4608-code">tests/tls_fixture.pem</code> (exit code 1). Local branch changes are kept.</p>'
        '<div class="w4608-ic-actions">'
        '<a class="w4608-btn" href="#studio-multibot-timeline">Inspect failure</a>'
        '<a class="w4608-btn" href="#crew-activity">View logs</a>'
        '</div>'
        '</article>'
        '</section>'
        '<section class="w4608-inbox-section" data-inbox-section="active-runs" aria-label="Active runs across projects">'
        '<div class="w4608-inbox-sec-hd">'
        '<h3 class="w4608-inbox-sec-title">Active runs</h3>'
        '<span class="w4608-status-pill good">● 2 running</span>'
        '</div>'
        '<div class="w4608-inbox-run-row">'
        '<div class="w4608-run-info">'
        '<div class="w4608-ic-who">'
        '<span class="w4608-proj-chip builder">AT · Atlas</span>'
        f'{face("chief", "", 20)}'
        '<b>Fix sidebar parent thread identity</b>'
        '</div>'
        '<span class="w4608-mono-muted">fix/sidebar-chief · 3/4 tasks · QA running</span>'
        '</div>'
        '<a class="w4608-dc-link" href="#studio-shell-workspace">Open →</a>'
        '</div>'
        '<div class="w4608-inbox-run-row">'
        '<div class="w4608-run-info">'
        '<div class="w4608-ic-who">'
        '<span class="w4608-proj-chip researcher">PR · Prophet</span>'
        f'{face("reviewer", "working", 20)}'
        '<b>Optimize rolling quantile window</b>'
        '</div>'
        '<span class="w4608-mono-muted">perf/quantile-simd · 2/3 tasks · Reviewer checking</span>'
        '</div>'
        '<a class="w4608-dc-link" href="#studio-shell-workspace">Open →</a>'
        '</div>'
        '</section>'
        '</div></div>'
    )
    all_projects_inbox = (
        '<div class="w4608-shell" data-studio-shell="3-plane">'
        + project_dock("inbox")
        + inbox_sidebar()
        + '<div class="w4608-main-wrap">'
        '<div class="w4608-sheet" data-studio-plane="sheet">'
        + inbox_main
        + '</div></div></div>'
    )
    add(
        "Chat",
        "studio-all-projects-inbox",
        "Multi-Project Studio · All Projects & Inbox",
        "Multi-Project Orbyn Studio Phase 0 (#4608, Master #4613): global All Projects / Inbox triage view opened from the top Orbyn dock button showing pending human approvals, failed threads needing attention, and active runs across fictional projects (Atlas, Prophet, Orbit, Harbor) with non-color-only status pills. Light/Dark/Dim.",
        all_projects_inbox,
    )

    # ------------------------------------------------------------------
    # Frame 4: studio-topbar-git-popover (wide)
    # ------------------------------------------------------------------
    topbar_git_popover = (
        '<div class="w4608-shell" data-studio-shell="3-plane">'
        + project_dock("atlas")
        + project_sidebar(active_thread="sidebar-chief")
        + '<div class="w4608-main-wrap">'
        '<div class="w4608-sheet" data-studio-plane="sheet">'
        + thread_topbar(git_popover_open=True)
        + git_status_popover()
        + editorial_timeline()
        + bottom_dock(expanded=False)
        + '</div></div></div>'
    )
    add(
        "Chat",
        "studio-topbar-git-popover",
        "Multi-Project Studio · ThreadTopBar & Git/PR popover",
        "Multi-Project Orbyn Studio Phase 0 (#4608, Master #4613): streamlined 2-zone ThreadTopBar with the consolidated Git/PR/Issue status pill (PR #4604 · 5/5) expanded into a clean popover (branch, isolated worktree, PR checks, linked issues, commit/push/open PR/worktree actions) while keeping Chat | Diff +48 -19 and the Supervised access shield completely unobstructed on the right. Light/Dark/Dim.",
        topbar_git_popover,
    )

    # ------------------------------------------------------------------
    # Frame 5: studio-multibot-timeline (wide)
    # ------------------------------------------------------------------
    multibot_timeline = (
        '<div class="w4608-shell" data-studio-shell="3-plane">'
        + project_dock("atlas")
        + project_sidebar(active_thread="sidebar-chief", live_tag="Reviewer checking")
        + '<div class="w4608-main-wrap">'
        '<div class="w4608-sheet" data-studio-plane="sheet" data-timeline-showcase="full">'
        + thread_topbar(ci_warning=True)
        + editorial_timeline(include_failed_waiting=True)
        + bottom_dock(expanded=False)
        + '</div></div></div>'
    )
    add(
        "Chat",
        "studio-multibot-timeline",
        "Multi-Project Studio · Editorial multi-bot timeline",
        "Multi-Project Orbyn Studio Phase 0 (#4608, Master #4613): detailed editorial multi-bot timeline showing aligned PR #4604 · CI 4/5 header pill, Chief of Staff prose directly on canvas, Builder and Reviewer Crew Dispatch Cards with inset hairline left accent bars, worktree/model meta, verified test pass proof (283/283 sidebar Vitest), Inspect diff →, inline @Bot mini-avatar handoff chips, explicit failed/waiting QA card with non-color-only icon+label pills, and the calm inline live activity line (Reviewer is checking the updated diff · 9s). Light/Dark/Dim.",
        multibot_timeline,
    )

    # ------------------------------------------------------------------
    # Frame 6: studio-narrow-drawer (narrow=True, drawer=True, 390px)
    # ------------------------------------------------------------------
    narrow_drawer = (
        '<div class="w4608-shell narrow-mode" data-studio-shell="narrow-drawer" data-studio-width="390">'
        '<div class="w4608-main-wrap flush">'
        '<div class="w4608-sheet flush" data-studio-plane="sheet" data-sheet-mode="flush">'
        + thread_topbar(narrow=True)
        + editorial_timeline(compact=True)
        + bottom_dock(expanded=False, narrow=True)
        + '</div>'
        '</div>'
        '<div class="w4608-scrim" aria-hidden="true"></div>'
        + project_sidebar(active_thread="sidebar-chief", is_drawer=True)
        + '</div>'
    )
    add(
        "Chat",
        "studio-narrow-drawer",
        "Multi-Project Studio · Narrow drawer (390px)",
        "Multi-Project Orbyn Studio Phase 0 (#4608, Master #4613): 390 px narrow/phone layout combining project switcher pills + focused Project Sidebar in one slide-over drawer over a flush main sheet with compact Mission Dock and single-row composer pill, with zero horizontal overflow. Light/Dark/Dim.",
        narrow_drawer,
        narrow=True,
        drawer=True,
    )
