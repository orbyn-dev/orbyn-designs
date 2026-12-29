"""Wave 2 UX simplification frames (#3811, #3795, #3796, #3797)."""

from .harness_keys import harness_frames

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
    _UX_ICON = {
        "attach": "M21 11L12 20C8 24 3 19 7 15L16 6C19 3 22 7 19 10L11 18C9 20 7 18 9 16L17 8",
        "model": "M12 3L14.2 9.8L21 12L14.2 14.2L12 21L9.8 14.2L3 12L9.8 9.8Z",
        "effort": "M4 7H20M4 12H20M4 17H20M8 5V9M16 10V14M10 15V19",
        "permissions": "M12 2L21 6V12Q20 19 12 22Q4 19 3 12V6ZM8 12L11 15L16 10",
        "snapshot": "M4 8V4H8M20 8V4H16M4 16V20H8M20 16V20H16M8 12H16",
        "voice": "M9 3H15V11A3 3 0 0 1 9 11ZM5 11A7 7 0 0 0 19 11M12 18V21",
        "stash": "M3 7H21V20H3ZM8 7V4H16V7M9 12H15",
        "changes": "M14 3H6V21H18V7ZM9 12H15M9 16H13",
        "terminal": "M4 6H20V18H4ZM7 10L10 12L7 14M12 14H16",
        "browser": "M21 12A9 9 0 1 1 3 12A9 9 0 1 1 21 12M3 12H21M12 3Q17 12 12 21Q7 12 12 3",
        "review": "M3 5H21V17H10L5 21V17H3Z",
        "activity": "M3 12H7L10 4L14 20L17 12H21",
        "tools": "M9 3V8M15 3V8M6 8H18V12A6 6 0 0 1 6 12ZM12 18V21",
        "crew": "M5 5H10V10H5ZM14 14H19V19H14ZM10 7H17V14M7 10V17H14",
        "devices": "M8 3H16V21H8ZM11 18H13",
        "files": "M7 7H16L20 11V21H7ZM4 17H3V3H13V5",
    }

    def ux_icon(name):
        return f'<svg class="ico" viewBox="0 0 24 24" aria-hidden="true"><path d="{_UX_ICON[name]}"/></svg>'

    def calm_sidebar(active="chief", *, rows=None, drawer=False, new_target="ux-onboarding-card"):
        rows = rows or [
            ("chief", "Chief of Staff", "2m", "Keep explicit notification choices", "ux-thread-inline-receipts"),
            ("builder", "Builder", "14m", "Added focus trap to settings.ts", "ux-sidebar-calm"),
            ("reviewer", "Reviewer", "1h", "Checked explicit false preference", "crew-worker-record"),
            ("qa", "QA", "Yesterday", "3 keyboard tests passed", "crew-verified"),
            ("designer", "Designer", "Tue", "Checked narrow settings spacing", "settings-sidebar-synced"),
        ]
        items = []
        for row in rows:
            role, name, time, preview, target = row[:5]
            motion = row[5] if len(row) > 5 else ""
            cls = "ux-sb-row active" if role == active else "ux-sb-row"
            cur = ' aria-current="page"' if role == active else ""
            items.append(
                f'<a class="{cls}" href="#{target}"{cur}>'
                + face(role, motion, 28)
                + f'<span class="ux-sb-row-body"><span class="ux-sb-row-head"><b>{name}</b><small>{time}</small></span>'
                + f'<span class="ux-sb-preview">{preview}</span></span></a>'
            )
        cls = "ux-sidebar is-drawer" if drawer else "ux-sidebar"
        return (
            f'<aside class="{cls}" aria-label="Workspace sidebar">'
            '<div class="ux-sb-top">'
            f'<a class="ux-sb-search" href="#search-chats">{icon("search")}<span>Search</span><span class="ux-kbd">⌘K</span></a>'
            f'<a class="ux-sb-new" href="#{new_target}" aria-label="New chat" title="New chat">{icon("plus")}</a>'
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

    def calm_rail(active="chief", *, expand_target="ux-sidebar-calm", new_target="ux-onboarding-card"):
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
            + glyph("side", "Expand sidebar", expand_target)
            + glyph("plus", "New chat", new_target)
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

    def plus_menu(narrow):
        history = "ux-prompt-history-narrow" if narrow else "ux-prompt-history"
        return (
            '<div class="ux-plus-menu" role="menu" aria-label="Composer actions">'
            f'<a class="ux-pm-item" role="menuitem" href="#chat-attachments">{ux_icon("attach")}<span class="ux-pm-label">Attach files</span></a>'
            '<div class="ux-pm-sep" role="separator"></div>'
            f'<a class="ux-pm-item" role="menuitem" href="#picker-readiness">{ux_icon("model")}<span class="ux-pm-label">Model</span><span class="ux-pm-val">Sonnet 4.6</span><span class="ux-pm-chev" aria-hidden="true">›</span></a>'
            f'<a class="ux-pm-item" role="menuitem" href="#crew-composer-controls">{ux_icon("effort")}<span class="ux-pm-label">Effort</span><span class="ux-pm-val">Medium</span><span class="ux-pm-chev" aria-hidden="true">›</span></a>'
            f'<a class="ux-pm-item" role="menuitem" href="#crew-composer-controls">{ux_icon("permissions")}<span class="ux-pm-label">Permissions</span><span class="ux-pm-val">Supervised</span><span class="ux-pm-chev" aria-hidden="true">›</span></a>'
            '<div class="ux-pm-sep" role="separator"></div>'
            '<div class="ux-pm-chief" role="group" aria-label="Chief of Staff and reply scope">'
            + face("chief", "", 24)
            + '<span class="ux-pm-chief-name"><b>Chief of Staff</b><small>Reply scope</small></span>'
            + '<span class="ux-mode-toggle" role="tablist" aria-label="Reply scope">'
            + '<button type="button" role="tab" aria-selected="true" tabindex="0">Team</button>'
            + '<button type="button" role="tab" aria-selected="false" tabindex="-1">Solo</button>'
            + '</span></div>'
            f'<a class="ux-pm-item" role="menuitem" href="#point-chat-composer-pick">{ux_icon("snapshot")}<span class="ux-pm-label">Point and Chat</span></a>'
            f'<a class="ux-pm-item" role="menuitem" href="#plugins-streaming-voice">{ux_icon("voice")}<span class="ux-pm-label">Talk to Chief of Staff</span></a>'
            f'<a class="ux-pm-item" role="menuitem" href="#chat-queued">{ux_icon("stash")}<span class="ux-pm-label">Stashed prompts</span><span class="ux-pm-val">2</span></a>'
            f'<a class="ux-pm-item" role="menuitem" href="#{history}">{icon("search")}<span class="ux-pm-label">Search previous prompts</span></a>'
            '</div>'
        )

    def clean_composer(placeholder="Message Chief of Staff…", *, menu_open=False, plus_target="ux-composer-menu", close_target="ux-thread-inline-receipts"):
        menu = plus_menu(close_target.endswith("-narrow")) if menu_open else ""
        plus_cls = "ux-pill-btn open" if menu_open else "ux-pill-btn"
        expanded = "true" if menu_open else "false"
        target = close_target if menu_open else plus_target
        return (
            '<div class="ux-composer">' + menu + '<div class="ux-composer-pill">'
            f'<a class="{plus_cls}" href="#{target}" aria-label="Composer actions" title="Composer actions" aria-haspopup="menu" aria-expanded="{expanded}">{icon("plus")}</a>'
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

    # ---------------------------------------------------------------- #3811 follow-ups (#3975)
    def short_thread_body():
        return (
            '<div class="scroll"><div class="measure copy">'
            '<p class="user">Keep my notification choices when the team changes its defaults.</p>'
            '<p class="reply">Explicit notification choices now stay intact when team defaults change.</p>'
            '</div></div>'
        )

    narrow_sidebar_rows = [
        ("chief", "Chief of Staff", "2m", "Keep explicit notification choices", "ux-thread-inline-receipts"),
        ("builder", "Builder", "14m", "Added focus trap to settings.ts", "ux-sidebar-calm-narrow"),
        ("reviewer", "Reviewer", "1h", "Checked explicit false preference", "crew-worker-record"),
        ("qa", "QA", "Yesterday", "3 keyboard tests passed", "crew-verified"),
        ("designer", "Designer", "Tue", "Checked narrow settings spacing", "settings-sidebar-synced"),
    ]
    add("Chat", "ux-sidebar-calm-narrow", "Calm sidebar · teammate-first · narrow",
        "390px narrow expanded sidebar (#3811): teammate-first list opens as a 260px drawer over the thread with a scrim; Search + New chat, [Avatar] Name + Timestamp + 1-line preview rows (Builder active), quiet Atlas project link, and a single profile/settings footer stay reachable without sideways scroll.",
        calm_sidebar("builder", rows=narrow_sidebar_rows, drawer=True, new_target="ux-onboarding-card-narrow")
        + '<div class="ux-scrim" aria-hidden="true"></div>'
        + f'<div class="workarea" data-width="390">{thread_header("Settings dialog focus trap", "Atlas · Builder", panel_target="ux-panel-tabs-narrow")}{builder_thread_body()}{clean_composer(plus_target="ux-composer-menu-narrow")}</div>',
        narrow=True)

    add("Chat", "ux-sidebar-rail-narrow", "Collapsed avatar rail · narrow",
        "390px narrow collapsed avatar rail (#3811): the 56px rail keeps 40px expand, new chat, search, recent bot faces, separator and a single settings control while the thread keeps its one-icon header, inline receipts and clean composer; no overflow or dense badges.",
        calm_rail("chief", expand_target="ux-sidebar-calm-narrow", new_target="ux-onboarding-card-narrow")
        + f'<div class="workarea" data-width="390">{thread_header(panel_target="ux-panel-tabs-narrow")}{calm_thread_body()}{clean_composer(plus_target="ux-composer-menu-narrow")}</div>',
        narrow=True)

    add("Chat", "ux-thread-inline-receipts-narrow", "Thread · one-icon header & inline receipts · narrow",
        "390px narrow thread (#3811): one-icon header with only the panel toggle, inline ✓ Tool → outcome receipts, Messages from @Builder and @Reviewer handoff, inline approval and Created routine receipts, and the single composer pill [+], message, send; rows wrap and the composer + menu opens as ux-composer-menu-narrow with no sideways scroll.",
        f'<div class="workarea" data-width="390">{thread_header(panel_target="ux-panel-tabs-narrow")}{calm_thread_body()}{clean_composer(plus_target="ux-composer-menu-narrow")}</div>',
        narrow=True)

    onboarding_body_narrow = (
        f'<div class="workarea" data-width="390">{thread_header("New chat", "Atlas")}'
        + '<div class="ux-onboard-wrap"><div class="ux-onboard-card">'
        + face("chief", "", 48, halo=True)
        + '<h1>Chief of Staff</h1>'
        + '<p>Coordinates tasks, code changes, and checks for Atlas.</p>'
        + controls(("Start chat", "ux-thread-inline-receipts-narrow", "primary"), ("Create my own", "crew-setup"))
        + '</div></div></div>'
    )
    add("Chat", "ux-onboarding-card-narrow", "Onboarding · calm single card · narrow",
        "390px narrow calm 1-card onboarding (#3811): Chief Bot Face + Chief of Staff + 1-line description + Start chat / Create my own; the card fits within the narrow window with no sideways scroll and no setup walls or telemetry prose.",
        onboarding_body_narrow, narrow=True)

    def browser_drop(destination, count):
        return (
            '<div class="browser-drop"><div role="status">'
            '<svg aria-hidden="true" width="26" height="26" viewBox="0 0 24 24" fill="none" '
            'stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
            '<path d="M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7Z"/>'
            '<path d="M14 2v4a2 2 0 0 0 2 2h4M12 18v-7m-3 3 3-3 3 3"/></svg>'
            f'<strong>{destination}</strong><span>{count}</span></div></div>'
        )

    add("Chat", "browser-drop-thread", "Browser · attach to this thread",
        "Dragging two files over the conversation shows the destination. Dropping adds both to the draft without sending.",
        calm_sidebar() + f'<div class="workarea">{thread_header()}{calm_thread_body()}{clean_composer()}</div>'
        + browser_drop("Attach to Remember notifications", "2 files"))
    add("Chat", "browser-drop-new", "Browser · new thread · narrow",
        "Outside a thread, show where the file will go. Dropping opens an editable draft.",
        onboarding_body_narrow + browser_drop("Start a new thread", "1 file"), narrow=True)

    expanded_rows = [
        ("chief", "Chief of Staff", "2m", "Keep explicit notification choices", "ux-sidebar-expanded"),
        ("builder", "Builder", "14m", "Added focus trap to settings.ts", "ux-sidebar-calm", "working"),
        ("reviewer", "Reviewer", "1h", "Checked explicit false preference", "crew-worker-record"),
        ("qa", "QA", "Yesterday", "3 keyboard tests passed", "crew-verified"),
        ("designer", "Designer", "Tue", "Checked narrow settings spacing and button focus", "settings-sidebar-synced"),
        ("researcher", "Researcher", "Mon", "Compared saved notification defaults", "crew-worker-record"),
    ]
    add("Chat", "ux-sidebar-expanded", "Expanded sidebar · teammate-first",
        "Teammate-first expanded sidebar list treatment (#3811): the 260px expanded sidebar lists teammates as [Avatar] Name + Timestamp + 1-line preview rows (active Chief of Staff, Builder face working, long Designer preview ellipsized, Researcher), with Search + New chat, quiet Atlas project link, and a single profile/settings footer; follows ux-sidebar-calm and uses ux-sidebar-calm-narrow for the 390px drawer.",
        calm_sidebar("chief", rows=expanded_rows)
        + f'<div class="workarea">{thread_header("Remember notifications", "Atlas · Chief of Staff")}{calm_thread_body()}{clean_composer()}</div>')

    add("Chat", "ux-composer-menu", "Composer · + menu",
        "Composer + menu (#3811): + opens a calm popover above the composer anchored to its left edge; the pill stays [+], message, send. Rows cover Attach files, Model (Sonnet 4.6), Effort (Medium), Permissions (Supervised), Chief of Staff face with Reply scope Team | Solo, Point and Chat, Talk to Chief of Staff (voice), Stashed prompts (2), and Search previous prompts. Each value row shows its current value; Escape or an outside click closes and returns focus to +.",
        calm_sidebar()
        + f'<div class="workarea">{thread_header()}{short_thread_body()}{clean_composer(menu_open=True)}</div>')

    add("Chat", "ux-composer-menu-narrow", "Composer · + menu · narrow",
        "390px narrow composer + menu (#3811): the menu opens upward from + inside the composer width, stays within the window, and wraps values without sideways scroll; the pill keeps [+], message, send. Rows: Attach files, Model (Sonnet 4.6), Effort (Medium), Permissions (Supervised), Chief face + Reply scope Team | Solo, Point and Chat, Talk to Chief of Staff, Stashed prompts (2), Search previous prompts. Escape or an outside click closes and returns focus to +.",
        f'<div class="workarea" data-width="390">{thread_header(panel_target="ux-panel-tabs-narrow")}{short_thread_body()}{clean_composer(menu_open=True, plus_target="ux-thread-inline-receipts-narrow", close_target="ux-thread-inline-receipts-narrow")}</div>',
        narrow=True)

    for narrow in (False, True):
        suffix = "-narrow" if narrow else ""
        for state, title, notice, stages in [
            ("", "Model fallback", "Atlas is unavailable. This turn uses Vega.", [
                ("Requested", "Atlas · High effort"), ("Driver", "Vega · Medium effort")]),
            ("-confirmed", "Provider response", "", [
                ("Requested", "Vega · High effort"), ("Driver", "Vega · High effort"),
                ("Sent", "Vega · High effort"), ("Provider confirmed", "Vega · Medium effort")]),
            ("-partial", "Partial model details", "", [
                ("Requested", "Atlas"), ("Driver", "Atlas")]),
        ]:
            rows = "".join(f"<dt>{label}</dt><dd>{value}</dd>" for label, value in stages)
            warning = f'<p class="notice">{notice}</p>' if notice else ""
            add("Chat", "ux-turn-routing" + state + suffix, title + (" · 320 px" if narrow else ""),
                "Close the work summary to return to chat. Only fields recorded for this attempt appear. The examples use fictional models.",
                ("" if narrow else calm_sidebar()) + '<div class="workarea">' + thread_header()
                + '<div class="scroll"><div class="measure copy">'
                '<p class="user">Check my notification settings.</p>'
                '<details open class="turn-routing"><summary>Worked for 8s</summary>'
                + warning + f'<dl aria-label="Model details">{rows}</dl></details>'
                '<p class="reply">Email notifications are on.</p></div></div>'
                + clean_composer(plus_target="ux-composer-menu" + suffix) + '</div>', narrow=narrow)

    for narrow in (False, True):
        suffix = "-narrow" if narrow else ""
        parent = "ux-transcripts" + suffix
        rail = "" if narrow else calm_sidebar()
        rows = ""
        children = []
        for key, task, result, duration in [
            ("defaults", "Check team defaults", "The team default is on.", "6s"),
            ("saved", "Check saved preferences", "A saved choice takes priority.", "9s"),
            ("", "Check email delivery", "Email delivery is enabled.", "4s"),
        ]:
            child = "ux-transcript-" + key + suffix
            action = (f'<a href="#{child}" aria-label="Open transcript for {task}">Open transcript</a>'
                      if key else '<span>Transcript unavailable.</span>')
            rows += (
                f'<article aria-label="Reviewer · {task}"><b>Reviewer</b>'
                f'<dl><dt>Task</dt><dd>{task}</dd><dt>Result</dt><dd>{result}</dd></dl>'
                f'<footer>{duration}{action}<button type="button">Raw result</button></footer></article>'
            )
            if key:
                children.append((child, task, result))
        composer = clean_composer(plus_target="ux-composer-menu" + suffix)
        add("Chat", parent, "Subagent history" + (" · 320 px" if narrow else ""),
            "Open either Reviewer by task. Missing or denied history has no link. Raw result is shown for placement only.",
            rail + '<div class="workarea">' + thread_header()
            + '<div class="scroll"><div class="measure copy transcript-calls">'
            '<p class="user">Check my notification settings.</p>' + rows + '</div></div>'
            + composer + '</div>', narrow=narrow)
        for child, task, result in children:
            add("Chat", child, task + (" · 320 px" if narrow else ""),
                "Return with Open parent, Back or Escape. Keep the selected call and draft in the parent conversation.",
                rail + '<div class="workarea">' + thread_header("Reviewer")
                + f'<div class="transcript-parent"><span>Completed</span><a href="#{parent}">Open parent</a></div>'
                + f'<div class="scroll"><div class="measure copy"><p class="user">{task}</p>'
                + f'<p class="reply">{result}</p></div></div></div>', narrow=narrow)

    for state, label, note in [
        ("", "Failed worker", "Open session inspects the recorded Researcher attempt. Details expands in place without repeating the request."),
        ("-details", "Failed worker · details", "Keep the approved explanation as plain text. Hide private identifiers, paths and credentials."),
        ("-missing", "Failed worker · missing session", "Keep the result after the worker becomes unavailable. Hide stale controls and omit Details when there is no safe context."),
    ]:
        for narrow in (False, True):
            missing = state == "-missing"
            cause = "The worker couldn’t finish this task." if missing else "Read-only access blocked this action."
            disclosure = "" if missing else (
                '<details' + (' open' if state == "-details" else '') + '><summary>Details</summary>'
                '<div>The worker requested a tool outside its allowed set.</div></details>'
            )
            destination = ('<span class="sub">Session unavailable.</span>' if missing else
                           '<button type="button">Open session <span aria-hidden="true">›</span></button>')
            card = (
                '<article class="bot-result worker-failure" aria-label="Researcher result: Failed">'
                '<div class="bot-result-head">' + face("researcher", "", 24, failed=True)
                + '<b>Researcher</b><span class="worker-role">Research</span>'
                '<span class="worker-outcome"><span aria-hidden="true">×</span> Failed</span></div>'
                f'<div role="alert">{cause}</div>{disclosure}<footer>{destination}</footer></article>'
            )
            body = ('<div class="scroll"><div class="measure copy">'
                    '<p class="user">Check how Atlas saves notification preferences.</p>'
                    '<p class="reply">I asked Researcher to check the settings code.</p>'
                    + card + '</div></div>')
            composer = clean_composer(plus_target="ux-composer-menu-narrow" if narrow else "ux-composer-menu")
            add("Chat", "ux-worker-failure" + state + ("-narrow" if narrow else ""),
                label + (" · 320 px" if narrow else ""), note,
                ("" if narrow else calm_sidebar()) + '<div class="workarea">'
                + thread_header() + body + composer + '</div>', narrow=narrow)

    for checking in (False, True):
        status = "Checking status…" if checking else "Decision not confirmed."
        disabled = " disabled" if checking else ""
        note = ("Announce the read once. Keep Check status disabled and never replay the decision." if checking else
                "Keep the request visible. Check status only reads the decision. Hide all decision controls until verified.")
        for suffix, width in (("", None), ("-narrow", 390), ("-320", 320)):
            narrow = width is not None
            rail = "" if narrow else calm_sidebar()
            size = f' data-width="{width}" data-approval-width="{width}"' if narrow else ""
            body = (
                '<div class="scroll"><div class="measure copy">'
                '<p class="user">Check notification settings.</p>'
                '<article class="approval-status" aria-label="Run the core test suite">'
                '<b>Needs you · command</b><code>npm test</code>'
                '<dl><dt>Why</dt><dd>Run the core test suite</dd><dt>Runs in</dt><dd>Atlas</dd></dl>'
                f'<footer><span role="status">{status}</span><button type="button"{disabled}>Check status</button></footer>'
                '</article></div></div>'
            )
            add("Chat", "ux-approval-unconfirmed" + ("-checking" if checking else "") + suffix,
                "Approval · " + status + (f" · {width} px" if narrow else ""), note,
                rail + f'<div class="workarea"{size}>' + thread_header("Check notification settings")
                + body + clean_composer("Check dark mode too.") + '</div>', narrow=narrow)

    for suffix, title, query, note in [
        ("", "Previous prompts", "notification", "Search the current chat, newest first. Select a prompt to preview its full text. Insert returns to the unsent draft."),
        ("-narrow", "Previous prompts · narrow", "notification", "Tap a row to preview it. Insert replaces the selected draft text. Close preserves the draft."),
        ("-empty", "Previous prompts · no match", "calendar", "Keep the query editable. Clearing it shows recent prompts again."),
        ("-none", "Previous prompts · new chat", "", "This chat has no earlier prompts. Keep Close available and Insert disabled."),
    ]:
        narrow = suffix == "-narrow"
        key = "ux-prompt-history" + suffix
        back = "ux-thread-inline-receipts" + ("-narrow" if narrow else "")
        prompts = [] if suffix == "-none" else [
            "Check notification settings after restart.\nKeep my choices when the team changes its defaults.",
            "Show the diff for the notification settings.",
            "Which notification rules apply to new teammates?",
            "How often does Atlas sync?",
        ]
        rows = "".join(
            f'<div id="{key}-{idx}" role="option" aria-selected="{str(idx == 0).lower()}">{prompt}</div>'
            for idx, prompt in enumerate(prompts)
        )
        picker = (
            '<div class="quality-dialog prompt-history" role="dialog" aria-modal="true" aria-label="Previous prompts">'
            '<div class="row"><h3>Previous prompts</h3><span class="grow"></span>'
            + link("Close", back, "close-search") + '</div>'
            f'<input class="field" type="search" role="combobox" aria-expanded="true" aria-controls="{key}-list" '
            f'aria-label="Search this chat" placeholder="Search this chat" value="{query}">'
            f'<div id="{key}-list" role="listbox" aria-label="Previous prompts">{rows}</div>'
            f'<p role="status">{"No matching prompts" if prompts else "No previous prompts in this chat"}</p>'
            '<div class="row"><span class="grow"></span><button class="primary">Insert</button></div></div>'
        )
        context = '<div class="scroll"></div>' if not prompts else short_thread_body()
        composer = clean_composer().replace("</textarea>", "Also check dark mode.</textarea>") if prompts else clean_composer()
        add("Chat", key, title, note, ("" if narrow else calm_sidebar())
            + f'<div class="workarea">{thread_header()}{context}{composer}</div>' + picker, narrow=narrow)

    for narrow in (False, True):
        suffix = "-narrow" if narrow else ""
        rail = "" if narrow else calm_sidebar()
        for state, title in [("", "Report summary"), ("-technical", "Technical details"), ("-historical", "Historical report")]:
            historical = state == "-historical"
            status = ("Historical · The current revision is e7d03bb." if historical
                      else "Needs work · Two findings remain.")
            report = (
                '<div class="quality-dialog run-report" role="dialog" aria-modal="true" aria-label="Run report">'
                '<h3>Preview what is saved or copied</h3>'
                '<div class="report-body"><header><strong>Keyboard navigation</strong>'
                '<small>Reviewer · a41c9e2 · 11:58</small></header>'
                f'<p class="proof-banner warn">{status}</p>'
                '<p>Closing Settings loses focus. Restore focus to the Settings button and check the tab order.</p>'
                '<details' + (' open' if state else '') + '><summary>Technical details</summary>'
                '<dl><dt>Check</dt><dd>Keyboard navigation · Failed</dd>'
                '<dt>Evidence</dt><dd>settings.ts · line 42 · a41c9e2</dd>'
                '<dt>Review</dt><dd>2 open findings · Reviewer</dd></dl></details>'
                '<small>Prompt and diff excluded. Secrets hidden.</small></div>'
                '<footer><button>Back</button><button>Copy PR comment</button>'
                '<button>Print</button><button>Save JSON</button><button class="primary">Save as file…</button></footer></div>'
            )
            add("Chat", "ux-run-report" + state + suffix, title + (" · 320 px" if narrow else ""),
                "Expand Technical details. One saved revision has no version picker. The footer illustrates placement only. No files are written.",
                rail + '<div class="workarea">' + thread_header("Run proof") + '<div class="scroll"></div></div>' + report,
                narrow=narrow)

    samples = [
        ("Open Settings", "Focus entered the dialog."),
        ("Change tabs", "The active tab received focus."),
        ("Close Settings", "Focus moved to the page instead of the Settings button."),
        ("Return to navigation", "Tab skipped the next control."),
    ]
    records = "".join(
        f'<article><b>Check {i} · {task} · {width} px</b>'
        f'<p>{finding}</p><small>Receipt {i} · Reviewer · a41c9e2</small></article>'
        for i, (width, task, finding) in enumerate(
            ((width, task, finding) for width in (320, 390, 768, 1120, 1440) for task, finding in samples), 1)
    )
    add("Chat", "ux-run-report-print", "Run report · print",
        "Print this frame to preview two recurring findings across five widths. Each check stays with its receipt.",
        '<div class="scroll report-print-sample"><h3>Keyboard navigation</h3>'
        '<p>Needs work · Reviewer · a41c9e2 · 11:58</p>'
        '<p>Restore focus to the Settings button and check the tab order.</p>'
        '<h3>Technical details</h3>' + records + '</div>', plain=True)

    def panel_host(*, menu_open=False, close_target="ux-thread-inline-receipts"):
        plus_target = "ux-panel-tabs" if menu_open else "ux-panel-tabs-menu"
        menu = ""
        if menu_open:
            items = [
                ("changes", "Changes"), ("terminal", "Terminal"), ("browser", "Browser"), ("review", "Review"),
                ("activity", "Activity"), ("tools", "Tools"), ("crew", "Crew"), ("devices", "Devices"),
            ]
            menu = (
                '<div class="ux-tabmenu" role="menu" aria-label="Open a tab">'
                '<div class="ux-tabmenu-h">Open a tab</div>'
                + "".join(
                    f'<button type="button" class="ux-tabmi" role="menuitem">{ux_icon(key)}<span>{label}</span></button>'
                    for key, label in items
                )
                + '</div>'
            )
        return (
            '<section class="ux-panelhost" aria-label="Panel">'
            '<header class="ux-pstrip">'
            '<div class="ux-ptabs" role="tablist" aria-label="Panel tabs">'
            f'<button type="button" class="ux-ptab active" role="tab" aria-selected="true">{ux_icon("changes")}<span>Changes</span><span class="ux-ptab-x" aria-hidden="true">×</span></button>'
            f'<button type="button" class="ux-ptab" role="tab" aria-selected="false" tabindex="-1">{ux_icon("terminal")}<span>Terminal</span></button>'
            '</div>'
            f'<a class="ux-padd{" open" if menu_open else ""}" href="#{plus_target}" aria-label="Open a tab" title="Open a tab" aria-haspopup="menu" aria-expanded="{str(menu_open).lower()}">{icon("plus")}</a>'
            '<span class="grow"></span>'
            f'<a class="ux-pclose" href="#{close_target}" aria-label="Close side panel" title="Close side panel">×</a>'
            '</header>'
            + menu
            + '<div class="ux-pbody" role="tabpanel" aria-label="Changes">'
            '<div class="ux-phead"><div><b>2 files changed</b><small>Uncommitted · Atlas</small></div>'
            '<span class="ux-pdiff"><span class="good">+18</span><span class="bad">−4</span></span></div>'
            '<div class="ux-pfiles">'
            f'<a class="ux-pfile" href="#work-diff"><span class="ux-pfile-ico">{ux_icon("files")}</span><span class="ux-pfile-meta"><b>src/settings.ts</b><small>Modified</small></span><span class="ux-pcount"><span class="good">+12</span><span class="bad">−3</span></span></a>'
            f'<a class="ux-pfile" href="#work-diff"><span class="ux-pfile-ico">{ux_icon("files")}</span><span class="ux-pfile-meta"><b>src/settings.test.ts</b><small>Modified</small></span><span class="ux-pcount"><span class="good">+6</span><span class="bad">−1</span></span></a>'
            '</div>'
            '</div></section>'
        )

    add("Chat", "ux-panel-tabs", "Panel · minimal tabs",
        "Minimal PanelHost tabs (#3811 follow-up): the focused panel shows only open tabs (Changes active, Terminal) plus +, and the thread header's single panel toggle closes it; all 8 built-in tabs remain available from + (Changes, Terminal, Browser, Review, Activity, Tools, Crew, Devices); no nested tab groups or extra bar rows; the active tab closes back to the next open tab.",
        calm_sidebar()
        + f'<div class="workarea">{thread_header("Remember notifications", "Atlas · main", panel_open=True, panel_target="ux-panel-tabs")}{short_thread_body()}{clean_composer()}</div>'
        + panel_host())

    add("Chat", "ux-panel-tabs-menu", "Panel · Open a tab",
        "Minimal PanelHost tabs + menu (#3811 follow-up, 8 built-in tabs remain): + opens the Open a tab menu with Changes, Terminal, Browser, Review, Activity, Tools, Crew, and Devices; the strip stays just Changes, Terminal and +; choosing one opens or focuses that tab. Crew appears only while Crew Preview is on; Devices only when the service reports devices.",
        calm_sidebar()
        + f'<div class="workarea">{thread_header("Remember notifications", "Atlas · main", panel_open=True, panel_target="ux-panel-tabs-menu")}{short_thread_body()}{clean_composer()}</div>'
        + panel_host(menu_open=True))

    add("Chat", "ux-panel-tabs-narrow", "Panel · minimal tabs · narrow",
        "390px narrow PanelHost (#3811 follow-up): the focused panel is a full-width sheet in place of the thread; the strip keeps Changes active, Terminal, +, and Close side panel; all 8 built-in tabs stay reachable from +; Changes summary and file rows stack with change counts at the right and no sideways scroll; closing returns to the thread.",
        '<div class="workarea" data-width="390">' + panel_host(close_target="ux-thread-inline-receipts-narrow") + '</div>',
        narrow=True)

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

    for narrow in (False, True):
        suffix = "-narrow" if narrow else ""
        rail = "" if narrow else calm_sidebar()
        current, unavailable, draft = [f"ux-proof-{part}{suffix}" for part in ("saved", "missing", "draft")]
        for key, title, pos, caption, body in [
            (current, "Keyboard focus", 1, "Saved preview · settings.ts · line 42",
             '<code>closeDialog()</code><p>Focus moved to the page instead of the Settings button.</p>'),
            (unavailable, "Tab order", 2, "Preview unavailable.",
             '<p>The saved file has expired.</p>'),
        ]:
            previous = link("Previous", current) if pos == 2 else '<button disabled>Previous</button>'
            following = link("Next", unavailable) if pos == 1 else '<button disabled>Next</button>'
            action = link("Draft follow-up", draft, "primary") if pos == 1 else ""
            content = (
                '<div class="proof-card proof-visit"><div class="proof-head"><div>'
                '<b>Run proof · settings.ts</b><small>Reviewer · a41c9e2 · 11:58</small></div>'
                '<span class="pill wait">Needs work</span></div>'
                f'<nav aria-label="Check evidence">{previous}<span>{pos} of 2</span>{following}</nav>'
                f'<div class="proof-rows"><div class="proof-row"><small>Check</small><div><b>{title}</b>'
                '<p>Keyboard navigation · Failed</p></div></div>'
                f'<div class="proof-row"><small>Evidence</small><div><b>{caption}</b>{body}</div></div></div>'
                '<details><summary>Open check</summary><p>11:57 · Reviewer started the keyboard check.</p>'
                '<p>11:58 · Two findings recorded on a41c9e2.</p></details>'
                + ('<div class="controls">' + action + '</div>' if action else '') + '</div>'
            )
            add("Chat", key, title + (" · 320 px" if narrow else ""),
                "Move between recorded items without running a check. Missing files expose no link. Open check illustrates the historical receipt.",
                rail + '<div class="workarea">' + thread_header("Run proof")
                + '<div class="scroll"><div class="measure copy">' + content + '</div></div></div>', narrow=narrow)
        composer = clean_composer(plus_target="ux-composer-menu" + suffix).replace(
            'rows="1"', 'rows="4"').replace('</textarea>',
            'Keep the current layout.\n\nFix keyboard focus in settings.ts (a41c9e2, line 42).</textarea>')
        add("Chat", draft, "Follow-up draft" + (" · 320 px" if narrow else ""),
            "The original draft remains editable above the reference. Return to the same evidence. The gallery sends nothing.",
            rail + '<div class="workarea">' + thread_header() + '<div class="scroll"><div class="measure copy">'
            '<p class="user">Check keyboard navigation.</p><p class="reply">Closing Settings loses focus.</p>'
            + link("Back to evidence", current) + '</div></div><div class="proof-draft">' + composer + '</div></div>', narrow=narrow)

    harness_frames(add, link, settings_sidebar)
