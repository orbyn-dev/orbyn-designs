"""Pass 644 — #4668 Quiet Chief: Tool-Call-Only User Comms & Work Log frames (#4674)."""

WAVE4668_IDS = (
    "chat-chief-quiet-live",
    "chat-chief-quiet-comms",
    "chat-chief-quiet-worklog",
    "chat-chief-quiet-narrow",
    "chief-settings-comms",
)

HELPER_COPY = (
    "Keep Chief's steps in Activity and show only clear updates in chat. "
    "Engines without MCP automatically use Standard."
)


def _ico(paths, size=14, stroke=1.8):
    return (
        f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" '
        f'stroke="currentColor" stroke-width="{stroke}" stroke-linecap="round" '
        f'stroke-linejoin="round" aria-hidden="true">{paths}</svg>'
    )


ICO_BRANCH = _ico(
    '<line x1="6" y1="3" x2="6" y2="15"/><circle cx="18" cy="6" r="3"/>'
    '<circle cx="6" cy="18" r="3"/><path d="M18 9a9 9 0 0 1-9 9"/>',
    12,
    2,
)
ICO_SHIELD = _ico('<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>', 12, 1.9)
ICO_PANEL = _ico('<rect x="3" y="3" width="18" height="18" rx="2"/><line x1="15" y1="3" x2="15" y2="21"/>', 15, 1.7)
ICO_WARN = _ico(
    '<path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/>'
    '<line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/>',
    13,
    1.9,
)
ICO_DOTS = (
    '<svg width="15" height="15" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">'
    '<circle cx="5" cy="12" r="1.7"/><circle cx="12" cy="12" r="1.7"/><circle cx="19" cy="12" r="1.7"/></svg>'
)
ICO_BACK = _ico('<line x1="19" y1="12" x2="5" y2="12"/><polyline points="12 19 5 12 12 5"/>', 14, 1.9)


def wave4668_frames(*, add, face):
    def topbar(*, title="Remember notifications", panel_open=False, menu_open=False, narrow=False):
        project_prefix = "" if narrow else '<span class="w4668-muted">Atlas /</span>'
        back_btn = f'<a class="w4668-icon-btn" href="#chat-chief-quiet-live" aria-label="Back to threads">{ICO_BACK}</a>' if narrow else ""
        access_slot = (
            ""
            if narrow
            else f'<span class="w4668-slot-access" data-topbar-slot="access" title="Supervised access">{ICO_SHIELD}<span>Supervised</span></span>'
        )
        panel_attrs = "" if narrow else f' aria-pressed="{"true" if panel_open else "false"}"'
        return (
            '<header class="w4668-topbar" data-topbar-budget="4">'
            f'<div class="w4668-slot-title" data-topbar-slot="title">{back_btn}{project_prefix}<strong>{title}</strong></div>'
            f'<span class="w4668-slot-branch w4668-mono" data-topbar-slot="branch-diff">{ICO_BRANCH}<span>main</span><span class="w4668-muted">+48 -19</span></span>'
            f'{access_slot}'
            '<div class="w4668-slot-inspector" role="group" aria-label="Layout" data-topbar-slot="inspector">'
            f'<button type="button" class="w4668-icon-btn" aria-label="Show side panel"{panel_attrs}>{ICO_PANEL}</button>'
            f'<button type="button" class="w4668-icon-btn" aria-label="Thread menu" aria-haspopup="menu" aria-expanded="{"true" if menu_open else "false"}">{ICO_DOTS}</button>'
            '</div></header>'
        )

    def sidebar(active_target="chat-chief-quiet-live"):
        links = [
            ("New chat", "chat-empty", False),
            ("Quick jump · ⌘K", "search-chats", False),
            ("Inbox", "inbox", False),
            ("Crew", "crew-team", False),
        ]
        threads = [
            ("Remember notifications", "chat-chief-quiet-live"),
            ("Quiet message kinds", "chat-chief-quiet-comms"),
            ("Work log inspector", "chat-chief-quiet-worklog"),
        ]
        top_html = "".join(
            f'<a class="w4668-nav{" active" if cur else ""}" href="#{tgt}">{lbl}</a>'
            for lbl, tgt, cur in links
        )
        thread_html = "".join(
            f'<a class="w4668-nav{" active" if tgt == active_target else ""}" href="#{tgt}"'
            + (' aria-current="page"' if tgt == active_target else "")
            + f'>{lbl}</a>'
            for lbl, tgt in threads
        )
        return (
            '<nav class="w4668-rail" aria-label="Workspace navigation">'
            + top_html
            + '<p class="w4668-rail-label">Atlas</p>'
            + thread_html
            + '<span class="grow"></span>'
            + '<a class="w4668-nav" href="#chief-settings-comms">Crew settings</a>'
            + '</nav>'
        )

    def worker_chip(role, label):
        return (
            f'<a class="w4668-worker-chip" href="#crew-worker-record" data-worker-ref="{role}">'
            f'{face(role, "", 15)}<span>{label}</span></a>'
        )

    def worklog_entries(*, compact=False):
        scratchpad = (
            '<article class="w4668-wl-card scratchpad" data-worklog-entry="internal-text" data-event-type="chief.internal_text">'
            '<div class="w4668-wl-head"><b>Private scratchpad</b>'
            '<code class="w4668-mono w4668-muted">chief.internal_text</code>'
            '<span class="w4668-time">11:42:03</span></div>'
            '<p class="w4668-wl-body">Check callers of resolveSettings first, then assign Builder to src/settings.ts and Reviewer to migration edge cases.</p>'
            '</article>'
        )
        reasoning = (
            '<details class="w4668-wl-disclosure" data-worklog-entry="reasoning">'
            '<summary><span>Reasoning</span><span class="w4668-muted">1.2s</span><span class="w4668-time">11:42:04</span></summary>'
            '<p>Comparing saved local preference precedence against team default sync behavior.</p>'
            '</details>'
        )
        sem_tool = (
            '<details class="w4668-wl-disclosure" data-worklog-entry="tool" data-tool-name="sem_impact">'
            '<summary><code class="w4668-mono">sem_impact</code><span class="w4668-muted">src/settings.ts · 3 callers</span><span class="w4668-time">11:42:05</span></summary>'
            '<p>Affected callers: syncPreferences, ProfileLoader, settings.test.ts.</p>'
            '</details>'
        )
        del_tool = (
            '<details class="w4668-wl-disclosure" data-worklog-entry="tool" data-tool-name="crew_delegate">'
            '<summary><code class="w4668-mono">crew_delegate</code><span class="w4668-muted">Builder, Reviewer · 2 tasks</span><span class="w4668-time">11:42:07</span></summary>'
            '<p>Dispatched U2 (Builder) and U3 (Reviewer) in isolated worktrees.</p>'
            '</details>'
        )
        wake = (
            '<article class="w4668-wl-card" data-worklog-entry="wake">'
            '<div class="w4668-wl-head"><b>Wake</b>'
            '<code class="w4668-mono">&lt;crew-bot-results&gt;</code>'
            '<span class="w4668-time">11:42:21</span></div>'
            '<p class="w4668-wl-body">Builder completed (42/42 tests) · Reviewer completed (0 blockers) · silent intermediate wake.</p>'
            '</article>'
        )
        tell = (
            '<article class="w4668-wl-card comms" data-worklog-entry="comms" data-tool-name="crew_tell_user">'
            '<div class="w4668-wl-head"><code class="w4668-mono">crew_tell_user</code>'
            '<span class="w4668-pill">final</span>'
            '<span class="w4668-time">11:42:24</span>'
            '<button type="button" class="w4668-btn-sm" data-jump-to-chat="true">Jump to chat</button></div>'
            '<p class="w4668-wl-body">Explicit local choices now survive team default syncs, and all 42 preference tests pass.</p>'
            '</article>'
        )
        if compact:
            return scratchpad + del_tool + tell
        return scratchpad + reasoning + sem_tool + del_tool + wake + tell

    # ------------------------------------------------------------------
    # Frame 1: chat-chief-quiet-live
    # ------------------------------------------------------------------
    f1 = (
        '<div class="w4668-wrap" data-quiet-chief-frame="live" data-chief-comms-mode="tool_only">'
        + sidebar("chat-chief-quiet-live")
        + '<div class="w4668-main">'
        + topbar(panel_open=False)
        + '<div class="w4668-scroll"><div class="w4668-thread" data-quiet-transcript="true" data-raw-chief-steps-hidden="true">'
        + '<p class="w4668-user">Keep my notification choices when the team changes its defaults, and check migration edge cases in parallel.</p>'
        + '<article class="w4668-msg w4668-msg-update" data-chief-message-kind="update">'
        + '<span class="w4668-micro-label">Update</span>'
        + '<p>I assigned Builder to preserve explicit local preferences before team default syncs, and Reviewer to audit migration edge cases. I’ll share the verified result once both finish.</p>'
        + '<div class="w4668-refs" data-worker-refs="true">'
        + worker_chip("builder", "Builder")
        + worker_chip("reviewer", "Reviewer")
        + '</div></article>'
        + '</div></div>'
        + '<div class="w4668-live-dock" data-quiet-live-footer="true">'
        + '<div class="w4668-status-strip">'
        + '<a class="w4668-status-line" href="#chat-chief-quiet-worklog" data-chief-live-status="coordinating">'
        + '<span class="row"><i class="w4668-live-dot" aria-hidden="true"></i>'
        + '<span class="w4668-shimmer">Chief is coordinating… 14s</span></span>'
        + '<span class="w4668-muted">Activity ›</span></a>'
        + '<div class="w4668-bot-activity" data-live-bot-activity="true">'
        + '<span class="w4668-face-stack" aria-hidden="true">'
        + face("builder", "", 16) + face("reviewer", "", 16)
        + '</span><span>2 bots working · Builder, Reviewer</span></div>'
        + '</div>'
        + '<div class="w4668-drafting-preview" data-chief-live-status="drafting">'
        + '<span class="w4668-muted">While <code class="w4668-mono">crew_tell_user</code> streams:</span>'
        + '<span class="w4668-pill"><i class="w4668-live-dot" aria-hidden="true"></i>Drafting update…</span>'
        + '</div>'
        + '<div class="w4668-composer">'
        + '<button type="button" class="w4668-icon-btn" aria-label="Composer actions">+</button>'
        + '<input aria-label="Message Chief of Staff" placeholder="Ask Chief of Staff…">'
        + '<a class="w4668-btn" href="#crew-stop">Stop</a>'
        + '</div>'
        + '<div class="w4668-foot"><span>Chief of Staff · Team · Tool-only comms</span><span>Raw steps stay in Activity</span></div>'
        + '</div></div></div>'
    )
    add(
        "Chat",
        "chat-chief-quiet-live",
        "Quiet Chief · Live Parallel Coordination",
        "Quiet Chief (#4668) live thread while coordinating internally with 2 parallel delegated bots: clean main chat with user prompt and quiet Update message (zero raw Chief tool rows or thinking traces), calm clickable 'Chief is coordinating… 14s' and 'Drafting update…' status line opening Activity Work log, LiveBotActivityLine ('2 bots working · Builder, Reviewer'), and untouched 4-slot ThreadTopBar. Light/Dark/Dim.",
        f1,
    )

    # ------------------------------------------------------------------
    # Frame 2: chat-chief-quiet-comms
    # ------------------------------------------------------------------
    f2 = (
        '<div class="w4668-wrap" data-quiet-chief-frame="comms" data-chief-comms-mode="tool_only">'
        + sidebar("chat-chief-quiet-comms")
        + '<div class="w4668-main">'
        + topbar(panel_open=False)
        + '<div class="w4668-scroll"><div class="w4668-thread" data-chief-message-kinds="4">'
        + '<article class="w4668-msg w4668-msg-update" data-chief-message-kind="update">'
        + '<span class="w4668-micro-label">Update</span>'
        + '<p>Builder is updating preference resolution in <code class="w4668-mono">src/settings.ts</code> while Reviewer checks restart persistence.</p>'
        + '</article>'
        + '<article class="w4668-msg w4668-msg-question" data-chief-message-kind="question">'
        + '<div class="w4668-head-row"><span class="w4668-pill warn" data-decision-pill="true">' + ICO_WARN + 'Needs your decision</span></div>'
        + '<p>Should existing profiles keep a saved Off choice when a workspace enforces a new default, or only newly created profiles?</p>'
        + '</article>'
        + '<article class="w4668-msg w4668-msg-final msg-assistant" data-chief-message-kind="final">'
        + '<p>Done — explicit local notification choices now survive team default syncs, and all 42 preference tests pass.</p>'
        + '<div class="w4668-refs" data-worker-refs="true">'
        + worker_chip("builder", "Builder")
        + worker_chip("reviewer", "Reviewer")
        + '</div></article>'
        + '<article class="w4668-msg w4668-msg-fallback msg-assistant" data-chief-message-kind="fallback">'
        + '<p>Checked the fallback migration path — legacy JSON profiles still deserialize without resetting notification flags.</p>'
        + '<div class="w4668-fallback-foot" data-fallback-footer="true">'
        + '<span>Captured from work log ·</span>'
        + '<a class="w4668-inline-link" href="#chat-chief-quiet-worklog">Inspect</a>'
        + '</div></article>'
        + '<div class="w4668-notice-warn" role="status" data-notice-kind="crew.chief_empty_notice" data-notice-tone="warn">'
        + f'<span class="w4668-notice-copy">{ICO_WARN}<span>Chief finished without posting an update. Open Activity to inspect.</span></span>'
        + '<a class="w4668-btn-sm" href="#chat-chief-quiet-worklog">Open Activity</a>'
        + '</div>'
        + '</div></div>'
        + '<div class="w4668-live-dock">'
        + '<div class="w4668-composer">'
        + '<button type="button" class="w4668-icon-btn" aria-label="Composer actions">+</button>'
        + '<input aria-label="Message Chief of Staff" placeholder="Reply to Chief of Staff…">'
        + '<a class="w4668-btn primary" href="#chat-chief-quiet-live">Send</a>'
        + '</div></div></div></div>'
    )
    add(
        "Chat",
        "chat-chief-quiet-comms",
        "Quiet Chief · Message Kinds & Empty-Turn Notice",
        "Quiet Chief (#4668) main chat displaying all four ChiefMessageKind treatments plus the empty-turn warning: update (quiet muted 'Update' micro-label + subtle neutral left accent), question (subtle amber accent + 'Needs your decision' pill), final (clean .msg-assistant reply + clickable Builder/Reviewer worker_refs chips), fallback (.msg-assistant reply + quiet 'Captured from work log · Inspect' footer), and crew.chief_empty_notice amber warning row. Light/Dark/Dim.",
        f2,
    )

    # ------------------------------------------------------------------
    # Frame 3: chat-chief-quiet-worklog
    # ------------------------------------------------------------------
    filters_html = "".join(
        f'<button type="button" class="w4668-chip-btn" role="radio" aria-checked="{"true" if f == "All" else "false"}">{f}</button>'
        for f in ("All", "Scratchpad", "Tools", "Comms", "Failures")
    )
    f3 = (
        '<div class="w4668-wrap" data-quiet-chief-frame="worklog" data-split-view="worklog">'
        + '<div class="w4668-main">'
        + topbar(panel_open=True)
        + '<div class="w4668-scroll"><div class="w4668-thread" data-quiet-transcript="true">'
        + '<p class="w4668-user">Keep my notification choices when the team changes its defaults.</p>'
        + '<article class="w4668-msg w4668-msg-update" data-chief-message-kind="update">'
        + '<span class="w4668-micro-label">Update</span>'
        + '<p>Delegated the preference fix to Builder and migration review to Reviewer.</p>'
        + '</article>'
        + '<article class="w4668-msg w4668-msg-final msg-assistant jumped" data-chief-message-kind="final" data-jumped-target="true">'
        + '<p>Explicit local choices now survive team default syncs, and all 42 preference tests pass.</p>'
        + '<div class="w4668-refs" data-worker-refs="true">'
        + worker_chip("builder", "Builder")
        + worker_chip("reviewer", "Reviewer")
        + '</div></article>'
        + '</div></div>'
        + '<section class="w4668-session-preview" aria-label="Session panel preview" data-session-panel-preview="true">'
        + '<div class="w4668-head-row"><b class="w4668-setting-title">Session</b><span class="w4668-muted">Quiet entry point</span></div>'
        + '<a class="w4668-session-jump" href="#chat-chief-quiet-worklog" data-session-chief-worklog="true">'
        + face("chief", "", 20)
        + '<span class="grow"><b>Chief work log</b><br><span class="w4668-muted">Private scratchpad, tools &amp; wakes</span></span>'
        + '<span class="w4668-muted">Activity ›</span></a>'
        + '<div class="w4668-session-workers">'
        + '<span class="w4668-muted">Workers:</span>'
        + worker_chip("builder", "Builder · Done")
        + worker_chip("reviewer", "Reviewer · Done")
        + '</div></section></div>'
        + '<aside class="w4668-panel-host" aria-label="Side panel" data-panel-host="docked">'
        + '<div class="w4668-panel-tabs" role="tablist" aria-label="Panel tabs">'
        + '<button type="button" class="w4668-ptab" role="tab" aria-selected="true">Activity</button>'
        + '<button type="button" class="w4668-ptab" role="tab" aria-selected="false">Session</button>'
        + '<button type="button" class="w4668-ptab" role="tab" aria-selected="false">Changes</button>'
        + '<span class="grow"></span>'
        + '<button type="button" class="w4668-icon-btn" aria-label="Close panel">×</button>'
        + '</div>'
        + '<div class="w4668-panel-body">'
        + '<div class="w4668-segment" role="group" aria-label="Activity section" data-activity-sections="4">'
        + '<button type="button" class="w4668-seg-btn" aria-pressed="true" data-activity-section="worklog">Work log</button>'
        + '<button type="button" class="w4668-seg-btn" aria-pressed="false" data-activity-section="events">Events</button>'
        + '<button type="button" class="w4668-seg-btn" aria-pressed="false" data-activity-section="details">Details</button>'
        + '<button type="button" class="w4668-seg-btn" aria-pressed="false" data-activity-section="linked">Linked threads</button>'
        + '</div>'
        + '<div class="w4668-wl-toolbar">'
        + '<span class="w4668-pill" data-worklog-mode="tool_only">Tool-only comms</span>'
        + '<span class="w4668-muted w4668-mono">Run #14 · 11:42</span>'
        + '</div>'
        + '<div class="w4668-wl-toolbar">'
        + f'<div class="w4668-filter-row" role="radiogroup" aria-label="Work log filter" data-worklog-filters="5">{filters_html}</div>'
        + '<input class="w4668-search" type="search" aria-label="Search work log" placeholder="Search work log…">'
        + '</div>'
        + '<div class="w4668-wl-list" data-worklog-timeline="true">'
        + worklog_entries(compact=False)
        + '</div></div></aside></div>'
    )
    add(
        "Chat",
        "chat-chief-quiet-worklog",
        "Quiet Chief · Activity Work Log & Session Entry",
        "Quiet Chief (#4668) split desktop view with right-side PanelHost open on Activity (Work log | Events | Details | Linked threads): Tool-only comms mode pill, Private scratchpad muted card (chief.internal_text), collapsed reasoning and raw tools (sem_impact, crew_delegate), <crew-bot-results> wake entry, crew_tell_user entry with Jump to chat, filter chips (All | Scratchpad | Tools | Comms | Failures) + search pill, plus SessionPanel quiet Chief work log jump row preview. Light/Dark/Dim.",
        f3,
    )

    # ------------------------------------------------------------------
    # Frame 4: chat-chief-quiet-narrow (390px)
    # ------------------------------------------------------------------
    narrow_filters = "".join(
        f'<button type="button" class="w4668-chip-btn" role="radio" aria-checked="{"true" if f == "All" else "false"}">{f}</button>'
        for f in ("All", "Scratchpad", "Tools", "Comms", "Failures")
    )
    f4 = (
        '<div class="w4668-wrap narrow-stack" data-quiet-chief-frame="narrow" data-quiet-width="390" data-chief-comms-mode="tool_only">'
        + topbar(panel_open=True, narrow=True)
        + '<div class="w4668-narrow-chat" data-quiet-transcript="true">'
        + '<p class="w4668-user">Keep my notification choices when defaults change.</p>'
        + '<article class="w4668-msg w4668-msg-final msg-assistant" data-chief-message-kind="final">'
        + '<p>Explicit local choices now survive team default syncs, and all 42 tests pass.</p>'
        + '<div class="w4668-refs" data-worker-refs="touch">'
        + worker_chip("builder", "Builder")
        + worker_chip("reviewer", "Reviewer")
        + '</div></article></div>'
        + '<section class="w4668-sheet" role="dialog" aria-label="Activity Work log sheet" data-panel-mode="sheet">'
        + '<div class="w4668-sheet-handle" aria-hidden="true"></div>'
        + '<div class="w4668-sheet-head">'
        + '<div class="row"><strong>Activity</strong><span class="w4668-pill" data-worklog-mode="tool_only">Tool-only comms</span></div>'
        + '<button type="button" class="w4668-icon-btn" aria-label="Close Activity sheet">×</button>'
        + '</div>'
        + '<div class="w4668-sheet-body">'
        + '<div class="w4668-segment" role="group" aria-label="Activity section">'
        + '<button type="button" class="w4668-seg-btn" aria-pressed="true" data-activity-section="worklog">Work log</button>'
        + '<button type="button" class="w4668-seg-btn" aria-pressed="false" data-activity-section="events">Events</button>'
        + '<button type="button" class="w4668-seg-btn" aria-pressed="false" data-activity-section="details">Details</button>'
        + '<button type="button" class="w4668-seg-btn" aria-pressed="false" data-activity-section="linked">Linked threads</button>'
        + '</div>'
        + f'<div class="w4668-filter-row" role="radiogroup" aria-label="Work log filter">{narrow_filters}</div>'
        + '<div class="w4668-wl-list">'
        + worklog_entries(compact=True)
        + '</div></div></section></div>'
    )
    add(
        "Chat",
        "chat-chief-quiet-narrow",
        "Quiet Chief · 390px Narrow Chat & Work Log Sheet",
        "Quiet Chief (#4668) 390px narrow mobile layout pairing clean Quiet Chief main chat (touch-friendly Builder/Reviewer worker_refs chips, zero horizontal overflow) with PanelHost sheet mode for Activity -> Work log. Light/Dark/Dim.",
        f4,
        narrow=True,
    )

    # ------------------------------------------------------------------
    # Frame 5: chief-settings-comms
    # ------------------------------------------------------------------
    settings_nav = (
        '<nav class="w4668-rail" aria-label="Settings navigation">'
        '<a class="w4668-nav" href="#chat-chief-quiet-live">← Return to workspace</a>'
        '<p class="w4668-rail-label">Settings</p>'
        '<a class="w4668-nav" href="#preferences">General</a>'
        '<a class="w4668-nav" href="#settings-redesign-appearance">Appearance</a>'
        '<a class="w4668-nav" href="#settings-redesign-providers">Providers &amp; Models</a>'
        '<a class="w4668-nav" href="#preferences-projects">Projects</a>'
        '<a class="w4668-nav active" href="#chief-settings-comms" aria-current="page">Crew</a>'
        '</nav>'
    )
    f5 = (
        '<div class="w4668-wrap" data-quiet-chief-frame="settings">'
        + settings_nav
        + '<div class="w4668-settings-page" data-crew-settings="comms">'
        + '<div><p class="w4668-setting-title">Crew · Chief communication</p>'
        + '<p class="w4668-muted">Choose whether Chief of Staff keeps internal steps in Activity across global defaults, project overrides, or a single thread.</p></div>'
        + '<section class="w4668-card" aria-label="Global Chief communication setting" data-crew-scope="global">'
        + '<div class="w4668-head-row"><span class="w4668-pill">Global · All projects</span><span class="w4668-muted">Default rollout mode</span></div>'
        + '<div class="w4668-setting-row">'
        + '<div class="w4668-setting-copy"><p class="w4668-setting-title">Chief communication</p>'
        + f'<p class="w4668-muted">{HELPER_COPY}</p></div>'
        + '<div class="w4668-segment" role="radiogroup" aria-label="Chief communication (Global)" data-segmented="chief-comms-global">'
        + '<button type="button" class="w4668-seg-btn" role="radio" aria-checked="true">Standard</button>'
        + '<button type="button" class="w4668-seg-btn" role="radio" aria-checked="false">Comms only</button>'
        + '</div></div></section>'
        + '<section class="w4668-card raised" aria-label="Project Chief communication setting" data-crew-scope="project">'
        + '<div class="w4668-head-row"><span class="w4668-pill">Project · Atlas</span><span class="w4668-pill muted">Project override</span></div>'
        + '<div class="w4668-setting-row">'
        + '<div class="w4668-setting-copy"><p class="w4668-setting-title">Chief communication</p>'
        + f'<p class="w4668-muted">{HELPER_COPY}</p></div>'
        + '<div class="w4668-segment" role="radiogroup" aria-label="Chief communication (Atlas)" data-segmented="chief-comms-project">'
        + '<button type="button" class="w4668-seg-btn" role="radio" aria-checked="false">Standard</button>'
        + '<button type="button" class="w4668-seg-btn" role="radio" aria-checked="true">Comms only</button>'
        + '</div></div>'
        + '<p class="w4668-muted">Atlas Chief uses Claude Code (MCP ready). Engines without MCP or missing ACP bridge automatically fall back to Standard.</p>'
        + '</section>'
        + '<section class="w4668-card" aria-label="Per-thread ThreadHeaderMenu override" data-thread-header-menu-preview="true">'
        + '<div class="w4668-head-row"><p class="w4668-setting-title">Per-thread override · ThreadHeaderMenu (•••)</p>'
        + '<span class="w4668-muted">Effective on next turn · past turns stay immutable</span></div>'
        + '<div class="w4668-menu-stage">'
        + topbar(panel_open=False, menu_open=True)
        + '<div class="w4668-menu-demo">'
        + '<p class="w4668-muted">Zero new top-bar buttons: the per-thread Quiet Chief toggle lives inside the existing ••• Thread menu, preserving the 4-slot header budget.</p>'
        + '<div class="w4668-menu-pop" role="menu" aria-label="Thread menu" data-thread-menu="open">'
        + '<button type="button" class="w4668-menu-item" role="menuitem"><span class="w4668-check" aria-hidden="true"></span><span>Session plan</span></button>'
        + '<button type="button" class="w4668-menu-item" role="menuitem"><span class="w4668-check" aria-hidden="true"></span><span>Linked threads</span></button>'
        + '<button type="button" class="w4668-menu-item" role="menuitem"><span class="w4668-check" aria-hidden="true"></span><span>Details</span></button>'
        + '<div class="w4668-menu-sep" role="separator"></div>'
        + '<button type="button" class="w4668-menu-item selected" role="menuitemcheckbox" aria-checked="true" data-menu-item="quiet-chief-toggle">'
        + '<span class="w4668-check" aria-hidden="true">✓</span><span class="grow">Quiet Chief (comms only)</span><span class="w4668-muted">Next turn</span></button>'
        + '<button type="button" class="w4668-menu-item" role="menuitemcheckbox" aria-checked="false">'
        + '<span class="w4668-check" aria-hidden="true"></span><span>Screen-sharing privacy mode</span></button>'
        + '</div></div></div></section></div></div>'
    )
    add(
        "Chat",
        "chief-settings-comms",
        "Quiet Chief · Crew Settings & Thread Header Toggle",
        "Quiet Chief (#4668) settings controls: CrewSettingsPage Chief communication segmented control (Standard | Comms only) at Global and Project scope with 1-line helper explaining MCP auto-fallback, plus ThreadHeaderMenu (•••) per-thread 'Quiet Chief (comms only)' toggle keeping the 4-slot top bar unchanged. Light/Dark/Dim.",
        f5,
    )
