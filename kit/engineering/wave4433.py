"""Pass 644 — #4433 Live Crew Board & Worker Strip design frames."""


def wave4433_frames(*, add, chat_nav, link, face, icon):
    spacer = '<span class="grow"></span>'

    def evidence_pill(state_key, label):
        return f'<span class="w4433-pill {state_key}" data-evidence-state="{state_key}">{label}</span>'

    def task_card(
        task_id,
        title,
        elapsed,
        role,
        worker_label,
        state_key,
        state_label,
        *,
        dep="",
        selected=False,
        focus_source=False,
        motion="",
        listitem=False,
    ):
        cls = "w4433-task"
        if selected:
            cls += " selected"
        if focus_source:
            cls += " w4433-focus-ring"
        dep_html = f'<span class="w4433-dep-chip" data-dependency-chip="true">{dep}</span>' if dep else ""
        focus_attr = f' data-focus-source="{task_id}" tabindex="0"' if focus_source else ""
        role_attr = ' role="listitem"' if listitem else ""
        return (
            f'<article class="{cls}"{role_attr} data-task-id="{task_id}" data-evidence-state="{state_key}"{focus_attr}>'
            f'<div class="w4433-head"><span class="w4433-task-title">{title}</span>'
            f'<span class="w4433-mono">{elapsed}</span></div>'
            f'<div class="w4433-head">'
            f'<span class="w4433-worker-id">{face(role, motion, 20)}<span>{worker_label}</span></span>'
            f'{evidence_pill(state_key, state_label)}'
            '</div>'
            f'{dep_html}'
            '</article>'
        )

    def pause_menu(open_menu=False):
        open_attr = " open" if open_menu else ""
        return (
            f'<details class="w4433-pause-menu" data-pause-menu="single"{open_attr}>'
            '<summary aria-label="Pause options">Pause</summary>'
            '<div class="w4433-pause-popover" role="menu" aria-label="Pause crew run">'
            '<button type="button" class="w4433-pause-item" role="menuitem" data-pause-action="stop-new-work">'
            '<b>Stop new work</b><small>Finish active steps; do not start queued tasks</small></button>'
            '<button type="button" class="w4433-pause-item" role="menuitem" data-pause-action="pause-worker-input">'
            '<b>Pause worker input</b><small>Hold live tool/browser input until resumed</small></button>'
            '<button type="button" class="w4433-pause-item danger" role="menuitem" data-pause-action="cancel-run">'
            '<b>Cancel run</b><small>End active workers and keep recorded receipts</small></button>'
            '</div></details>'
        )

    def topbar(active_key, *, lead_open=False, pause_open=False, narrow=False):
        controls_attr = ' aria-controls="w4433-lead-drawer"' if lead_open else ""
        lead_label = "Hide lead chat" if lead_open else "Show lead chat"
        lead_btn = (
            f'<button type="button" class="w4433-btn" data-lead-chat-toggle '
            f'aria-expanded="{"true" if lead_open else "false"}"{controls_attr}>'
            f'{face("chief", "", 18)}<span>{lead_label}</span></button>'
        )
        nav_links = ""
        if not narrow:
            nav_links = (
                '<div class="w4433-row" role="navigation" aria-label="Live Crew board views">'
                + link("Wide", "crew-live-board-wide", "w4433-btn" + (" primary" if active_key == "crew-live-board-wide" else ""))
                + link("Compact", "crew-live-board-compact", "w4433-btn" + (" primary" if active_key == "crew-live-board-compact" else ""))
                + link("States", "crew-live-board-states", "w4433-btn" + (" primary" if active_key == "crew-live-board-states" else ""))
                + '</div>'
            )
        return (
            '<div class="w4433-topbar" role="region" aria-label="Live Crew goal header">'
            '<div class="w4433-row">'
            '<strong>Atlas · Remember notifications</strong>'
            '<span class="w4433-pill executing">2 active · 7 steps</span>'
            '</div>'
            '<div class="w4433-row">'
            + lead_btn
            + pause_menu(open_menu=pause_open)
            + nav_links
            + '</div></div>'
        )

    def lead_drawer():
        return (
            '<aside id="w4433-lead-drawer" class="w4433-lead-drawer" aria-label="Lead discussion">'
            '<div class="w4433-head">'
            f'<span class="w4433-row">{face("chief", "", 22)}<b>Chief of Staff</b></span>'
            '<span class="w4433-muted">Lead chat</span>'
            '</div>'
            '<div class="w4433-lead-msg"><b>You</b><p class="w4433-muted">Keep explicit notification preferences and verify the browser form.</p></div>'
            '<div class="w4433-lead-msg"><b>Chief</b><p class="w4433-muted">Builder is patching <code>src/settings.ts</code> while Tester checks the live settings form on <code>browser · gen 2</code>.</p></div>'
            + link("Open full thread", "chat-live", "w4433-btn")
            + '</aside>'
        )

    def worker_a_card():
        return (
            '<section class="w4433-worker-card" aria-label="Worker A Builder Code" '
            'data-worker-card="builder" data-worker-surface="code-terminal">'
            '<div class="w4433-head">'
            f'<div class="w4433-row">{face("builder", "working", 24)}<b>Builder · Code</b></div>'
            '<div class="w4433-row">'
            '<span class="w4433-mono">src/settings.ts</span>'
            + evidence_pill("executing", "Executing")
            + '</div></div>'
            '<div class="w4433-code-split">'
            '<pre class="w4433-snippet" aria-label="Changed file diff">'
            '<span class="del">- const enabled = team.enabled</span>'
            '<span class="add">+ const enabled = choice ?? team.enabled</span>'
            '  return { ...local, enabled }</pre>'
            '<pre class="w4433-snippet" aria-label="Bounded terminal test output">'
            'atlas % npm test -- settings\n'
            '✓ keeps explicit false (12ms)\n'
            '✓ inherits unset default (8ms)\n'
            '… running migration suite (2/3)</pre>'
            '</div></section>'
        )

    def worker_b_card():
        cursor_svg = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M2 1l11 6-5 1.5L6.5 14z"/></svg>'
        return (
            '<section class="w4433-worker-card" aria-label="Worker B Tester Browser" '
            'data-worker-card="tester" data-worker-surface="isolated-browser">'
            '<div class="w4433-head">'
            f'<div class="w4433-row">{face("qa", "working", 24)}<b>Tester · Browser</b></div>'
            '<div class="w4433-row">'
            '<span class="w4433-pill lease" data-workspace-lease="browser · gen 2">browser · gen 2</span>'
            + evidence_pill("executing", "Executing")
            + '</div></div>'
            '<div class="w4433-browser-thumb" role="img" aria-label="Isolated browser preview for Tester">'
            '<div class="w4433-browser-chrome">'
            '<span>Isolated</span>'
            '<span class="w4433-browser-url">http://localhost:4173/settings</span>'
            '</div>'
            '<div class="w4433-browser-page">'
            '<span><b>Notifications</b> · Explicit Off</span>'
            '<span class="w4433-btn primary">Save</span>'
            '</div>'
            f'<span class="w4433-cursor-marker" data-action-marker="tester">{cursor_svg}<span>Tester</span></span>'
            '</div></section>'
        )

    def inspector_pane(*, pinned=False, compact=False):
        title = "Inspector drawer" if compact else "Inspector"
        return (
            f'<aside class="w4433-inspector" aria-label="{title}" data-inspector-pane="4412">'
            '<div class="w4433-head">'
            f'<b>{title} · U3 Tester</b>'
            f'<button type="button" class="w4433-btn" data-pin-compare aria-pressed="{"true" if pinned else "false"}">Pin 2 for comparison</button>'
            '</div>'
            '<div class="w4433-tabs" role="tablist" aria-label="Inspector tabs">'
            '<button type="button" role="tab" aria-selected="true" data-inspector-tab="screen">Screen</button>'
            '<button type="button" role="tab" aria-selected="false" data-inspector-tab="changes">Changes</button>'
            '<button type="button" role="tab" aria-selected="false" data-inspector-tab="checks">Checks</button>'
            '</div>'
            '<div class="w4433-card" role="tabpanel" aria-label="Screen evidence">'
            '<div class="w4433-head"><b>Isolated browser stream</b><span class="w4433-pill lease">browser · gen 2</span></div>'
            '<p class="w4433-muted">Live preview bound to <code>localhost:4173/settings</code>. Action marker shows Tester verifying explicit Off persistence.</p>'
            '<div class="w4433-row">'
            + link("Open diff", "work-diff", "w4433-btn")
            + link("Activity", "crew-activity", "w4433-btn")
            + '</div></div>'
            '<div class="w4433-card">'
            '<div class="w4433-head"><b>Recent checks</b>' + evidence_pill("waiting", "2/3 passed · pending") + '</div>'
            '<p class="w4433-muted"><code>settings.test.ts</code> · rev <code>a41c9e2</code> · Tester waiting for final migration assertion.</p>'
            '</div>'
            '</aside>'
        )

    def board_columns():
        cols = [
            ("Ready", "1", [
                task_card("u6", "U6 · Update migration docs", "0m 00s", "designer", "Docs", "queued", "Queued", dep="After U5"),
            ]),
            ("Working", "2", [
                task_card("u2", "U2 · Preserve explicit false", "2m 14s", "builder", "Builder", "executing", "Executing", dep="src/settings.ts", motion="working"),
                task_card("u3", "U3 · Verify settings form", "1m 38s", "qa", "Tester", "executing", "Executing", dep="browser · gen 2", selected=True, motion="working"),
            ]),
            ("Checking", "2", [
                task_card("u5", "U5 · Review settings diff", "0m 45s", "reviewer", "Reviewer", "waiting", "Waiting", dep="Blocked by U2", motion="waiting"),
                task_card("u8", "U8 · Perf baseline check", "—", "researcher", "Researcher", "unknown", "Unknown evidence", dep="Stream interrupted"),
            ]),
            ("Needs you", "1", [
                task_card("u7", "U7 · Fixture schema check", "0m 32s", "qa", "QA", "failed", "Failed", dep="Exit 1 · needs input", motion="waiting"),
            ]),
            ("Done", "1", [
                task_card("u1", "U1 · Audit reset path", "1m 05s", "researcher", "Researcher", "verified", "Verified", dep="rev a41c9e2", motion="done"),
            ]),
        ]
        rendered = []
        for stage, count, cards in cols:
            rendered.append(
                f'<section class="w4433-col" aria-label="{stage} stage" data-stage="{stage.lower().replace(" ", "-")}">'
                f'<div class="w4433-col-head"><span>{stage}</span><span class="w4433-pill">{count}</span></div>'
                + "".join(cards)
                + '</section>'
            )
        return '<div class="w4433-board" role="region" aria-label="Live Crew stage board">' + "".join(rendered) + '</div>'

    # ------------------------------------------------------------------
    # Frame 1: crew-live-board-wide (1440px desktop)
    # ------------------------------------------------------------------
    def wide_body():
        worker_strip = (
            '<details open class="w4433-worker-strip" data-worker-strip="expanded">'
            '<summary><span>Worker strip · 2 active workers</span><span class="w4433-muted">Builder · Code + Tester · Browser</span></summary>'
            f'<div class="w4433-worker-grid">{worker_a_card()}{worker_b_card()}</div>'
            '</details>'
        )
        workspace = (
            '<div class="w4433-workspace">'
            + lead_drawer()
            + f'<div class="w4433-main"><div class="w4433-board-scroll">{board_columns()}</div>{worker_strip}</div>'
            + inspector_pane(pinned=False, compact=False)
            + '</div>'
        )
        return chat_nav(True) + f'<div class="workarea"><div class="w4433-shell" data-layout="wide">{topbar("crew-live-board-wide", lead_open=True, pause_open=True)}{workspace}</div></div>'

    add(
        "Crew session",
        "crew-live-board-wide",
        "Live Crew board · wide",
        "Wide 1440 px Live Crew Board & Worker Strip (#4433): 5 stage columns (Ready, Working, Checking, Needs you, Done), compact task cards with step title, elapsed time, worker identity, blocker/dependency chip and strict 6-state evidence pills (Queued, Executing, Waiting, Failed, Verified, Unknown evidence), collapsible Lead discussion drawer (Show lead chat), single Pause menu (Stop new work, Pause worker input, Cancel run), collapsible bottom Worker Strip with Builder · Code (diff + bounded terminal output, no fabricated cursor) beside Tester · Browser (isolated browser preview + Tester action marker + browser · gen 2 lease badge), and reused #4412 right inspector pane (Screen, Changes, Checks) with Pin 2 for comparison. Light/Dark/Dim.",
        wide_body(),
    )

    # ------------------------------------------------------------------
    # Frame 2: crew-live-board-compact (1024px / 768px intermediate)
    # ------------------------------------------------------------------
    def compact_body():
        worker_strip = (
            '<details open class="w4433-worker-strip" data-worker-strip="selected-tile">'
            '<summary><span>Worker preview · Tester · Browser</span>'
            '<span class="w4433-row"><span class="w4433-pill">Builder · Code</span><span class="w4433-pill executing">Tester · Browser</span></span></summary>'
            f'<div class="w4433-worker-grid">{worker_b_card()}</div>'
            '</details>'
        )
        workspace = (
            '<div class="w4433-workspace">'
            + f'<div class="w4433-main"><div class="w4433-board-scroll" data-sticky-headers="true">{board_columns()}</div>{worker_strip}</div>'
            + inspector_pane(pinned=False, compact=True)
            + '</div>'
        )
        return (
            '<div class="workarea">'
            f'<div class="w4433-shell w4433-compact-frame" data-layout="compact">'
            + topbar("crew-live-board-compact", lead_open=False, pause_open=False)
            + workspace
            + '</div></div>'
        )

    add(
        "Crew session",
        "crew-live-board-compact",
        "Live Crew board · compact",
        "Intermediate 1024 px / 768 px Live Crew Board (#4433): horizontally scrollable 5-stage board with sticky stage headers, Lead discussion collapsed by default (Show lead chat aria-expanded=false), single Pause menu, selected worker preview tile (Tester · Browser with browser · gen 2 lease), and single right inspector drawer (Screen, Changes, Checks + Pin 2 for comparison). Light/Dark/Dim.",
        compact_body(),
    )

    # ------------------------------------------------------------------
    # Frame 3: crew-live-board-narrow (420px / 360px mobile/narrow)
    # ------------------------------------------------------------------
    def narrow_body():
        stage_pills = (
            '<div class="w4433-stage-pills" role="group" aria-label="Stage counts">'
            '<span class="w4433-pill queued">Ready · 1</span>'
            '<span class="w4433-pill executing">Working · 2</span>'
            '<span class="w4433-pill waiting">Checking · 2</span>'
            '<span class="w4433-pill failed">Needs you · 1</span>'
            '<span class="w4433-pill verified">Done · 1</span>'
            '</div>'
        )
        vertical_list = (
            '<div class="w4433-stack" role="list" aria-label="Crew tasks">'
            + task_card("u3", "U3 · Verify settings form", "1m 38s", "qa", "Tester", "executing", "Executing", dep="browser · gen 2", selected=True, focus_source=True, motion="working", listitem=True)
            + task_card("u2", "U2 · Preserve explicit false", "2m 14s", "builder", "Builder", "executing", "Executing", dep="src/settings.ts", motion="working", listitem=True)
            + task_card("u5", "U5 · Review settings diff", "0m 45s", "reviewer", "Reviewer", "waiting", "Waiting", dep="Blocked by U2", motion="waiting", listitem=True)
            + task_card("u7", "U7 · Fixture schema check", "0m 32s", "qa", "QA", "failed", "Failed", dep="Exit 1 · needs input", motion="waiting", listitem=True)
            + '</div>'
        )
        detail_sheet = (
            '<section class="w4433-detail-sheet" role="dialog" aria-label="Task detail sheet" data-return-focus="u3">'
            '<div class="w4433-head">'
            '<b>U3 · Verify settings form</b>'
            '<button type="button" class="w4433-btn" data-close-sheet data-return-focus-target="u3">Close · return focus</button>'
            '</div>'
            '<div class="w4433-tabs" role="tablist" aria-label="Detail sheet tabs">'
            '<button type="button" role="tab" aria-selected="true">Screen</button>'
            '<button type="button" role="tab" aria-selected="false">Changes</button>'
            '<button type="button" role="tab" aria-selected="false">Checks</button>'
            '</div>'
            '<p class="w4433-muted">Closing returns keyboard focus to the source task card (<code>U3</code>) in the vertical list.</p>'
            '</section>'
        )
        stacked_workers = (
            '<div class="w4433-stack" role="region" aria-label="Stacked worker strip">'
            + worker_a_card()
            + worker_b_card()
            + '</div>'
        )
        return (
            '<div class="workarea"><div class="w4433-shell" data-layout="narrow">'
            + topbar("crew-live-board-narrow", lead_open=False, pause_open=False, narrow=True)
            + f'<div class="w4433-narrow-scroll">{stage_pills}{vertical_list}{detail_sheet}{stacked_workers}</div>'
            '</div></div>'
        )

    add(
        "Crew session",
        "crew-live-board-narrow",
        "Live Crew board · narrow",
        "420 px / 360 px narrow Live Crew Board (#4433): vertical task list with stage count pills (Ready · 1, Working · 2, Checking · 2, Needs you · 1, Done · 1; no 5-column squeeze), tap-to-open detail sheet returning focus to the source task card, and stacked Builder · Code and Tester · Browser worker strip cards with no sideways scroll. Light/Dark/Dim.",
        narrow_body(),
        narrow=True,
    )

    # ------------------------------------------------------------------
    # Frame 4: crew-live-board-states (edge & safety states matrix)
    # ------------------------------------------------------------------
    def states_body():
        cards = [
            # 1. empty
            '<section class="w4433-card" data-board-state="empty">'
            '<div class="w4433-head"><b>1. Empty</b><span class="w4433-pill">No active run</span></div>'
            '<p class="w4433-muted">No Crew workers are running for Atlas. Ask Chief of Staff to start a multi-step goal.</p>'
            '<div class="w4433-row">' + link("Start with Chief of Staff", "chat-live", "w4433-btn primary") + '</div>'
            '</section>',

            # 2. queued
            '<section class="w4433-card" data-board-state="queued">'
            '<div class="w4433-head"><b>2. Queued</b>' + evidence_pill("queued", "Queued") + '</div>'
            '<p class="w4433-muted"><b>U6 · Update migration docs</b> is queued behind U5 Reviewer. No worker computer leased yet.</p>'
            '<span class="w4433-dep-chip">Waiting for slot · After U5</span>'
            '</section>',

            # 3. busy
            '<section class="w4433-card" data-board-state="busy">'
            '<div class="w4433-head"><b>3. Busy</b>' + evidence_pill("executing", "Executing") + '</div>'
            f'<div class="w4433-row">{face("builder", "working", 22)}{face("qa", "working", 22)}'
            '<span>2 workers executing in parallel · Overlap 1m 38s</span></div>'
            '<p class="w4433-muted">Builder · Code editing <code>src/settings.ts</code> while Tester · Browser runs on <code>browser · gen 2</code>.</p>'
            '</section>',

            # 4. disconnected (stale timestamp + frozen face)
            '<section class="w4433-card warn" data-board-state="disconnected">'
            '<div class="w4433-head"><b>4. Disconnected</b>' + evidence_pill("unknown", "Unknown evidence") + '</div>'
            f'<div class="w4433-row" data-face-frozen="true">{face("builder", "", 28)}'
            '<div><b>Builder · stream lost</b><p class="w4433-muted">Last seen 10:41 UTC · Stale · Face frozen (no motion)</p></div></div>'
            '<div class="w4433-row"><button type="button" class="w4433-btn primary" data-action="reconnect">Reconnect</button></div>'
            '</section>',

            # 5. paused (worker A paused while worker B continues)
            '<section class="w4433-card warn" data-board-state="paused">'
            '<div class="w4433-head"><b>5. Paused (scoped)</b>' + evidence_pill("waiting", "Waiting") + '</div>'
            '<p class="w4433-muted"><b>Worker A (Builder) paused</b> (input held) while <b>Worker B (Tester) continues</b> executing on <code>browser · gen 2</code>.</p>'
            '<div class="w4433-row">'
            '<span class="w4433-pill waiting">Builder · Paused</span>'
            '<span class="w4433-pill executing">Tester · Continuing</span>'
            '<button type="button" class="w4433-btn" data-action="resume-builder">Resume Builder</button>'
            '</div></section>',

            # 6. blocked (dependency chain)
            '<section class="w4433-card warn" data-board-state="blocked">'
            '<div class="w4433-head"><b>6. Blocked</b>' + evidence_pill("waiting", "Waiting") + '</div>'
            '<div class="w4433-dep-chain" aria-label="Dependency chain">'
            + evidence_pill("executing", "U2 Builder")
            + '<span aria-hidden="true">→</span>'
            + evidence_pill("waiting", "U5 Reviewer (blocked)")
            + '<span aria-hidden="true">→</span>'
            + evidence_pill("queued", "U6 Docs (queued)")
            + '</div>'
            '<p class="w4433-muted">U5 waits for U2 to finish <code>src/settings.ts</code> before review starts.</p>'
            '</section>',

            # 7. private screen (blanked stream with reason badge: Private origin hidden)
            '<section class="w4433-card warn" data-board-state="private-screen">'
            '<div class="w4433-head"><b>7. Private screen</b>'
            '<span class="w4433-pill privacy" data-privacy-reason="private-origin-hidden">Private origin hidden</span></div>'
            '<div class="w4433-private-blank" role="status" data-stream-blanked="true">'
            f'{icon("shield")}'
            '<b>Stream blanked for privacy</b>'
            '<span class="w4433-muted">Private origin hidden · Worker navigated outside allowed local preview origin.</span>'
            '</div></section>',

            # 8. permission lost
            '<section class="w4433-card bad" data-board-state="permission-lost">'
            '<div class="w4433-head"><b>8. Permission lost</b>' + evidence_pill("waiting", "Waiting") + '</div>'
            '<p class="w4433-muted">Browser workspace lease <code>browser · gen 2</code> was revoked or expired. Tester input halted cleanly.</p>'
            '<div class="w4433-row">' + link("Re-grant workspace access", "crew-workspaces-takeover", "w4433-btn primary") + '</div>'
            '</section>',

            # 9. checks failed
            '<section class="w4433-card bad" data-board-state="checks-failed">'
            '<div class="w4433-head"><b>9. Checks failed</b>' + evidence_pill("failed", "Failed") + '</div>'
            '<p class="w4433-muted"><code>npm test -- settings</code> exited with code 1 (1 failed assertion). Recorded receipt and diff kept.</p>'
            '<div class="w4433-row">' + link("Inspect failure", "work-diff", "w4433-btn danger") + '</div>'
            '</section>',

            # 10. verified
            '<section class="w4433-card good" data-board-state="verified">'
            '<div class="w4433-head"><b>10. Verified</b>' + evidence_pill("verified", "Verified") + '</div>'
            '<p class="w4433-muted">3/3 checks passed on current revision <code>a41c9e2</code> · Fresh evidence recorded for Atlas.</p>'
            '<div class="w4433-row">' + link("Review diff", "work-diff", "w4433-btn primary") + '</div>'
            '</section>',
        ]
        return (
            chat_nav(True)
            + '<div class="workarea"><div class="w4433-shell" data-layout="states">'
            + topbar("crew-live-board-states", lead_open=False, pause_open=False)
            + '<div class="w4433-states-grid" role="region" aria-label="Live Crew edge and safety states">'
            + "".join(cards)
            + '</div></div></div>'
        )

    add(
        "Crew session",
        "crew-live-board-states",
        "Live Crew board · edge & safety states",
        "Edge and safety states matrix for Live Crew Board & Worker Strip (#4433): empty, queued, busy, disconnected (with stale timestamp 10:41 UTC and frozen static face), paused (Worker A paused while Worker B continues), blocked (dependency chain U2 → U5 → U6), private screen (blanked stream with reason badge Private origin hidden), permission lost (revoked browser · gen 2 lease), checks failed (Failed evidence pill, exit 1 receipt kept), and verified (Verified evidence pill, 3/3 checks passed on a41c9e2). Light/Dark/Dim.",
        states_body(),
    )
