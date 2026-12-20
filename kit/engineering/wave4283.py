"""Pass 644 — Wave #4283 missing Engineering design frames (#4286, #4288, #4287, #4290, #4285)."""


def wave4283_frames(*, add, panel, chat_nav, link, glyph, face, line, controls, field, icon):
    spacer = '<span class="grow"></span>'

    # ------------------------------------------------------------------
    # #4286: Parallel run inspector & compact in-thread overlap/blocker summary
    # ------------------------------------------------------------------
    def parallel_overlap_strip(narrow=False):
        target = "crew-parallel-overlap-inspector-narrow" if narrow else "crew-parallel-overlap-inspector"
        return (
            '<div class="w4283-overlap-strip" role="region" aria-label="Parallel run overlap and blocker summary" '
            'data-parallel-summary="active">'
            '<div class="w4283-row">'
            f'{face("builder", "working", 22)}{face("researcher", "working", 22)}'
            '<b>2 executing in parallel</b>'
            '<span class="w4283-pill waiting">1 waiting on U2</span>'
            '<span class="w4283-pill executing">Overlap 1m 42s</span>'
            '</div>'
            '<div class="w4283-row">'
            f'<a class="w4283-btn" href="#{target}" aria-current="true">Inspector open</a>'
            '</div></div>'
        )

    def parallel_inspector_panel(narrow=False):
        states = [
            ("U2 · Builder", "executing", "Executing", "Editing src/settings.ts · elapsed 2m 14s · rev a41c9e2", True),
            ("U4 · Researcher", "executing", "Executing", "Scanning migration fixtures · elapsed 1m 42s (overlaps U2)", False),
            ("U5 · Reviewer", "waiting", "Waiting", "Blocked by U2 (src/settings.ts) · starts after U2 finishes", False),
            ("U6 · Docs", "queued", "Queued", "Queued behind U5 · waiting for dependency and slot", False),
            ("U7 · Lint", "failed", "Failed", "Exit 1 · fixture schema mismatch · recorded receipt kept", False),
            ("U3 · QA", "verified", "Verified", "3 checks passed · rev a41c9e2 · fresh evidence", False),
            ("U8 · Perf", "unknown", "Unknown evidence", "Telemetry stream interrupted · no verified result recorded", False),
        ]
        items = []
        for name, state_key, badge, detail, focused in states:
            focus_cls = " w4283-focus-ring" if focused else ""
            focus_attr = ' tabindex="0" data-keyboard-focus="true"' if focused else ' tabindex="-1"'
            items.append(
                f'<li class="w4283-state-item{focus_cls}" data-worker-state="{state_key}"{focus_attr}>'
                f'<div class="w4283-head"><b>{name}</b><span class="w4283-pill {state_key}">{badge}</span></div>'
                f'<small>{detail}</small></li>'
            )
        head = (
            '<div class="w4283-head">'
            '<strong>Parallel run inspector</strong>'
            f'<span class="w4283-muted">Atlas · 7 units</span>'
            '</div>'
        )
        overlap_card = (
            '<div class="w4283-card" data-overlap-source="actual-events">'
            '<div class="w4283-head"><b>Elapsed overlap from actual events</b><span class="w4283-pill executing">1m 42s</span></div>'
            '<p class="w4283-muted">Computed from recorded start/active timestamps only (<code>10:40:18–10:42:00 UTC</code> · U2 ∩ U4). Never estimated.</p>'
            '</div>'
        )
        dep_card = (
            '<div class="w4283-card" data-dependency-chain="true">'
            '<b>Dependency chain</b>'
            '<div class="w4283-dep-chain" aria-label="Dependency chain">'
            '<span class="w4283-pill executing">U2 Builder</span>'
            '<span aria-hidden="true">→</span>'
            '<span class="w4283-pill waiting">U5 Reviewer (blocked)</span>'
            '<span aria-hidden="true">→</span>'
            '<span class="w4283-pill queued">U6 Docs (queued)</span>'
            '</div>'
            '<p class="w4283-muted">U5 waits for U2 to finish editing <code>src/settings.ts</code> before review starts.</p>'
            '</div>'
        )
        stop_card = (
            '<div class="w4283-card warn" data-stop-scope="explicit">'
            '<b>Stop scope</b>'
            '<p class="w4283-muted">Choose whether to stop one worker or the entire parallel run. Recorded changes, checks and receipts are kept.</p>'
            '<div class="w4283-row">'
            '<button type="button" class="w4283-btn" data-stop-action="worker">Stop U2 only</button>'
            '<button type="button" class="w4283-btn danger" data-stop-action="run">Stop parallel run (2 active)</button>'
            '</div></div>'
        )
        inner = (
            head
            + overlap_card
            + dep_card
            + '<ul class="w4283-state-list" aria-label="Parallel run worker states">' + "".join(items) + '</ul>'
            + stop_card
        )
        if narrow:
            return f'<section class="w4283-stack" aria-label="Parallel run inspector">{inner}</section>'
        return f'<aside class="w4283-inspector" aria-label="Parallel run inspector">{inner}</aside>'

    def parallel_frame_body(narrow=False):
        bar = (
            f'<div class="bar"><span class="sub wide">Atlas　 /</span><strong>Remember notifications</strong>{spacer}'
            + link("main", "code-git", "wide", "branch")
            + link("Inspector", "crew-parallel-overlap-inspector", "active")
            + '</div>'
        )
        thread_content = (
            '<p class="user">Update notification preferences, check migration fixtures, and run QA in parallel.</p>'
            '<p class="reply">Builder and Researcher are running in parallel. Reviewer is waiting on Builder’s edit to <code>src/settings.ts</code>.</p>'
            + parallel_overlap_strip(narrow=narrow)
            + (parallel_inspector_panel(narrow=True) if narrow else "")
        )
        comp = (
            '<div class="composer"><div class="composer-box">'
            '<textarea aria-label="Message Chief of Staff" rows="1" placeholder="Ask Chief of Staff…"></textarea>'
            '<div class="tools">' + glyph("plus", "Attach context", "chat-attachments") + spacer
            + link("Stop", "crew-run-stop-confirm", "active") + '</div></div></div>'
        )
        workarea = f'<div class="workarea">{bar}<div class="scroll"><div class="measure copy">{thread_content}</div></div>{comp}</div>'
        if narrow:
            return workarea
        return chat_nav(True) + workarea + parallel_inspector_panel(narrow=False)

    add("Crew session", "crew-parallel-overlap-inspector", "Parallel run overlap & inspector",
        "Compact in-thread overlap/blocker summary strip plus inspector view (#4286) separating Queued, Executing, Waiting, Failed, Verified and Unknown evidence states, elapsed overlap from actual events (1m 42s), dependency chain (U2 → U5 → U6), explicit stop scope (Stop U2 only vs Stop parallel run) and visible keyboard focus ring. Light/Dark/Dim; narrow in crew-parallel-overlap-inspector-narrow.",
        parallel_frame_body(narrow=False))
    add("Crew session", "crew-parallel-overlap-inspector-narrow", "Parallel run overlap & inspector · narrow",
        "420 px narrow parallel run summary strip and stacked inspector (#4286): all six states, elapsed overlap, dependency chain, stop scope and focus ring wrap cleanly with no sideways scroll. Light/Dark/Dim.",
        parallel_frame_body(narrow=True), narrow=True)

    # ------------------------------------------------------------------
    # #4288: Composer queue reorder & compact queue count
    # ------------------------------------------------------------------
    def queued_reorder_body(narrow=False):
        bar = (
            f'<div class="bar"><span class="sub wide">Atlas　 /</span><strong>Remember notifications</strong>{spacer}'
            + link("main", "code-git", "wide", "branch") + '</div>'
        )
        thread = (
            '<div class="scroll"><div class="measure copy">'
            '<p class="user">Keep my notification choices when the team changes its defaults.</p>'
            '<p class="reply">Builder is updating <code>src/settings.ts</code>. Queued follow-ups stay editable and reorderable while the run continues.</p>'
            '</div></div>'
        )
        rows = [
            (1, "Check dark mode contrast on Settings", True, False, False),
            (2, "Verify keyboard focus after queue reorder", False, False, True),
            (3, "Update migration notes in README.md", False, True, False),
        ]
        row_html = []
        for idx, text, is_first, is_last, focused_up in rows:
            up_cls = "w4283-btn icon-btn w4283-focus-ring" if focused_up else "w4283-btn icon-btn"
            up_attr = ' data-keyboard-focus="true"' if focused_up else ""
            up_dis = " disabled" if is_first else ""
            dn_dis = " disabled" if is_last else ""
            row_html.append(
                f'<li class="w4283-queue-row" draggable="true" data-queue-index="{idx}">'
                '<span class="w4283-drag-handle" role="button" tabindex="0" aria-label="Drag to reorder" title="Drag to reorder">⋮⋮</span>'
                f'<span class="w4283-queue-text"><b>{idx}.</b> {text}</span>'
                '<div class="w4283-row">'
                f'<button type="button" class="{up_cls}" aria-label="Move up" title="Move up"{up_dis}{up_attr}>↑</button>'
                f'<button type="button" class="w4283-btn icon-btn" aria-label="Move down" title="Move down"{dn_dis}>↓</button>'
                '<button type="button" class="w4283-btn" data-queue-action="edit">Edit</button>'
                '<button type="button" class="w4283-btn" data-queue-action="send-now">Send now</button>'
                '<button type="button" class="w4283-btn danger" data-queue-action="remove">Remove</button>'
                '</div></li>'
            )
        stale_notice = (
            '<div class="w4283-stale-banner" role="status" data-queue-stale="409">'
            '<span><b>Queue order changed (409)</b> · Another window or completed turn updated the queue. Refresh order before moving items.</span>'
            '<button type="button" class="w4283-btn primary" data-queue-action="refresh">Refresh order</button>'
            '</div>'
        )
        queue_tray = (
            '<div class="w4283-queue-tray" role="region" aria-label="Queued messages" data-queue-count="3">'
            '<div class="w4283-head">'
            '<div class="w4283-row"><b>Queued messages</b><span class="w4283-pill executing" data-queue-badge="3">Queued · 3</span></div>'
            '<span class="w4283-muted">Keyboard ↑/↓ preserves focus on the moved button</span>'
            '</div>'
            + stale_notice
            + '<ol class="w4283-queue-list">' + "".join(row_html) + '</ol>'
            '</div>'
        )
        comp = (
            '<div class="composer">'
            + queue_tray
            + '<div class="composer-box">'
            '<textarea aria-label="Message Chief of Staff" rows="1" placeholder="Queue another follow-up…"></textarea>'
            '<div class="tools">' + glyph("plus", "Attach context", "chat-attachments") + spacer
            + link("Stop", "crew-stop", "active") + link("Queue", "chat-queued-reorder", "primary") + '</div></div>'
            '<div class="foot">' + icon("shield") + 'Ask before changes' + spacer + '<span class="compact-hide">Local workspace</span></div></div>'
        )
        workarea = f'<div class="workarea">{bar}{thread}{comp}</div>'
        return workarea if narrow else chat_nav(True) + workarea

    add("Chat", "chat-queued-reorder", "Composer queue reorder",
        "Compact queue count badge (Queued · 3) above the composer (#4288) with pointer drag handle, keyboard Move up / Move down buttons preserving focus on the moved control, Edit / Send now / Remove row actions, and non-destructive stale-order 409 refresh notice. Light/Dark/Dim; narrow in chat-queued-reorder-narrow.",
        queued_reorder_body(narrow=False))
    add("Chat", "chat-queued-reorder-narrow", "Composer queue reorder · narrow",
        "420 px narrow composer queue reorder (#4288): compact queue count badge, stale-order 409 banner, drag handle, keyboard ↑/↓ and Edit / Send now / Remove controls wrap cleanly with no sideways scroll. Light/Dark/Dim.",
        queued_reorder_body(narrow=True), narrow=True)

    # ------------------------------------------------------------------
    # #4287: Scheduled checkout selector & run-history destination
    # ------------------------------------------------------------------
    def schedule_checkout_content():
        selector = (
            '<label>Checkout or worktree'
            '<select class="w4283-select" aria-label="Checkout or worktree" data-schedule-checkout="true">'
            '<option value="atlas-main" selected>Atlas · main (~/Projects/Atlas)</option>'
            '<option value="atlas-wt-docs">Atlas · wt/docs-refresh (~/Projects/Atlas-wt/docs-refresh)</option>'
            '<option value="atlas-wt-beta">Atlas · wt/beta-prep (~/Projects/Atlas-wt/beta-prep)</option>'
            '</select></label>'
            '<p class="w4283-muted">Scheduled runs target the chosen checkout and record the actual verified checkout and branch on each run.</p>'
        )
        form_card = (
            '<div class="w4283-card" data-schedule-form="edit">'
            '<div class="w4283-head"><b>Edit schedule</b><span class="w4283-pill queued">Read only · Atlas</span></div>'
            + field("Task", "Report failing checks to Inbox")
            + field("Schedule", "Weekdays at 09:00")
            + field("Time zone", "Australia/Melbourne")
            + selector
            + controls(("Cancel", "work-scheduled"), ("Save schedule", "schedule-checkout-target", "primary"))
            + '</div>'
        )
        runs = [
            ("#42", "Today · 09:00", "verified", "Passed", "Verified · Atlas · main · a41c9e2", "~/Projects/Atlas", "All 3 checks passed."),
            ("#41", "Yesterday · 09:00", "verified", "Passed", "Verified · Atlas · wt/docs-refresh · 9b3e110", "~/Projects/Atlas-wt/docs-refresh", "Docs links verified."),
            ("#40", "Fri · 09:00", "failed", "Failed", "Verified · Atlas · main · 8c204f1", "~/Projects/Atlas", "Exit 1 · fixture missing."),
        ]
        run_items = []
        for run_id, when, tone, status, dest_badge, path, summary in runs:
            run_items.append(
                f'<li class="w4283-run-item" data-task-run="{run_id}" data-run-destination-verified="true">'
                f'<div class="w4283-head"><b>TaskRun {run_id} · {when}</b><span class="w4283-pill {tone}">{status}</span></div>'
                f'<div class="w4283-row"><span class="w4283-pill verified" data-destination-badge>{dest_badge}</span>'
                f'<span class="w4283-mono">{path}</span></div>'
                f'<small>{summary}</small></li>'
            )
        history = (
            '<h3>TaskRun history</h3>'
            '<p class="w4283-muted">Each run displays the actual verified checkout and branch destination observed by the runner.</p>'
            '<ul class="w4283-run-list" aria-label="Scheduled task run history">' + "".join(run_items) + '</ul>'
        )
        return form_card + history

    add("Work", "schedule-checkout-target", "Scheduled checkout target",
        "Schedule create/edit form with explicit checkout/worktree selector (#4287) plus TaskRun history showing the actual verified checkout and branch destination badge on each run. Light/Dark/Dim; narrow in schedule-checkout-target-narrow.",
        panel("schedule-checkout-target", "Morning checks", schedule_checkout_content(), "work", "work-scheduled"))
    add("Work", "schedule-checkout-target-narrow", "Scheduled checkout target · narrow",
        "420 px narrow scheduled checkout selector and TaskRun history (#4287): form fields, checkout selector and verified destination badges stack cleanly with no sideways scroll. Light/Dark/Dim.",
        panel("schedule-checkout-target-narrow", "Morning checks", schedule_checkout_content(), "work", "work-scheduled"), narrow=True)

    # ------------------------------------------------------------------
    # #4290: Files panel missing worktree restore preview & confirmation
    # ------------------------------------------------------------------
    def files_worktree_restore_body(narrow=False):
        rail = (
            '<div class="code-rail">'
            + glyph("files", "Explorer", "files-worktree-restore", "active")
            + glyph("search", "Search files", "code-search")
            + glyph("branch", "Source Control", "code-git")
            + '</div>'
        )
        tree = (
            '<aside class="tree">'
            '<select aria-label="Checkout">'
            '<option selected>Atlas · wt/notifications · Missing</option>'
            '<option>Atlas · main</option>'
            '</select>'
            '<b class="over">EXPLORER</b>'
            '<p class="w4283-muted" style="padding:4px 8px">Managed worktree folder not found on disk.</p>'
            '</aside>'
        )
        missing_callout = (
            '<div class="w4283-card warn" role="region" aria-label="Missing managed worktree" data-worktree-state="missing" data-restore-preview="true">'
            '<div class="w4283-head"><b>Managed worktree missing</b><span class="w4283-pill waiting">Restore preview</span></div>'
            '<p class="w4283-muted">The managed worktree directory is missing on disk. Review the restore preview before recreating it.</p>'
            '<div class="w4283-kv">'
            '<div><small>Branch tip</small><b class="w4283-mono">feat/notifications · a41c9e2</b></div>'
            '<div><small>Destination path</small><b class="w4283-mono">~/Projects/Atlas-wt/notifications</b></div>'
            '</div>'
            '<p class="w4283-muted"><b>Uncommitted work:</b> Restoring recreates the worktree at the recorded branch tip. Any uncommitted local edits from the removed directory cannot be recovered.</p>'
            '<div class="w4283-row">'
            '<button type="button" class="w4283-btn primary" data-restore-action="confirm">Restore worktree</button>'
            + link("Switch checkout", "switch-project", "w4283-btn")
            + '</div></div>'
        )
        error_state = (
            '<div class="w4283-card bad-card" role="alert" data-worktree-state="error">'
            '<div class="w4283-head"><b>Couldn’t restore worktree</b><span class="w4283-pill failed">Retry needed</span></div>'
            '<p class="w4283-muted">Destination path <code>~/Projects/Atlas-wt/notifications</code> is locked by another process. Close the process and retry.</p>'
            '<div class="w4283-row">'
            '<button type="button" class="w4283-btn primary" data-restore-action="retry">Retry restore</button>'
            '</div></div>'
        )
        restored_state = (
            '<div class="w4283-card good-card" role="status" data-worktree-state="restored">'
            '<div class="w4283-head"><b>Worktree restored</b><span class="w4283-pill verified">Explorer ready</span></div>'
            '<p class="w4283-muted">Recreated <code>~/Projects/Atlas-wt/notifications</code> at <code>feat/notifications · a41c9e2</code>.</p>'
            '<div class="w4283-stack">'
            + line("src/settings.ts", "Clean · ready to edit", "Open", "code-editor")
            + line("src/types.ts", "Clean · ready to edit", "Open", "code-split")
            + line("tests/settings.test.ts", "Clean · ready to edit", "Open", "code-editor")
            + '</div></div>'
        )
        bar = (
            '<div class="bar">' + link("Atlas · wt/notifications", "switch-project", "", "folder") + spacer
            + glyph("refresh", "Refresh checkout", "files-worktree-restore") + '</div>'
        )
        workarea = (
            f'<div class="workarea">{bar}<div class="w4283-restore-grid">'
            + missing_callout + error_state + restored_state
            + '</div><div class="status row">' + icon("branch") + ' feat/notifications' + spacer
            + '<span class="wide">Managed worktree</span></div></div>'
        )
        return rail + workarea if narrow else rail + tree + workarea

    add("Code", "files-worktree-restore", "Missing worktree restore",
        "Files panel missing managed worktree callout (#4290) with explicit restore preview (branch tip, destination path, uncommitted-work note), Restore worktree confirmation action, retry/error state, and restored Explorer state. Light/Dark/Dim; narrow in files-worktree-restore-narrow.",
        files_worktree_restore_body(narrow=False), code=True)
    add("Code", "files-worktree-restore-narrow", "Missing worktree restore · narrow",
        "420 px narrow Files panel missing worktree restore (#4290): restore preview metadata, confirmation button, retry error card and restored Explorer rows stack cleanly with no sideways scroll. Light/Dark/Dim.",
        files_worktree_restore_body(narrow=True), code=True, narrow=True)

    # ------------------------------------------------------------------
    # #4285: Composer & new-chat API key paste review
    # ------------------------------------------------------------------
    def paste_key_review_body(narrow=False):
        bar = (
            f'<div class="bar"><span class="sub wide">Atlas　 /</span><strong>New chat</strong>{spacer}'
            + link("main", "code-git", "wide", "branch") + '</div>'
        )
        cand_1 = (
            '<div class="w4283-key-item" data-key-candidate="openai">'
            '<div class="w4283-head"><b>OpenAI-style key · <span class="w4283-mono">sk-••••1234</span></b><span class="w4283-pill waiting">Line 2</span></div>'
            '<label>Destination connection'
            '<select class="w4283-select" aria-label="Destination connection for sk-••••1234" data-key-destination="openai">'
            '<option value="openai-personal" selected>OpenAI · Personal (existing key)</option>'
            '<option value="openai-team">OpenAI · Atlas Team</option>'
            '<option value="new">Create new connection…</option>'
            '</select></label>'
            '<label class="w4283-check"><input type="checkbox" checked data-key-overwrite="true">'
            '<span>Confirm overwriting the existing keychain secret for OpenAI · Personal</span></label>'
            '<div class="w4283-row">'
            '<button type="button" class="w4283-btn primary" data-key-action="store">Store in connection keychain</button>'
            '<button type="button" class="w4283-btn danger" data-key-action="remove">Remove from message</button>'
            '<button type="button" class="w4283-btn" data-key-action="keep">Keep as text</button>'
            '</div></div>'
        )
        cand_2 = (
            '<div class="w4283-key-item" data-key-candidate="anthropic">'
            '<div class="w4283-head"><b>Anthropic-style key · <span class="w4283-mono">sk-ant-••••9876</span></b><span class="w4283-pill waiting">Line 4</span></div>'
            '<div class="w4283-row">'
            '<button type="button" class="w4283-btn primary" data-key-action="store">Store in connection keychain</button>'
            '<button type="button" class="w4283-btn danger" data-key-action="remove">Remove from message</button>'
            '<button type="button" class="w4283-btn" data-key-action="keep">Keep as text</button>'
            '</div></div>'
        )
        partial_failure = (
            '<div class="w4283-card bad-card" role="alert" data-paste-partial-failure="true">'
            '<div class="w4283-head"><b>Stored 1 of 2 keys</b><span class="w4283-pill failed">Partial failure</span></div>'
            '<p class="w4283-muted"><span class="w4283-mono">sk-ant-••••9876</span> could not be saved because the OS keychain is locked. Retry storing or remove it from the message before sending.</p>'
            '<div class="w4283-row">'
            '<button type="button" class="w4283-btn primary" data-key-action="retry-failed">Retry failed</button>'
            '<button type="button" class="w4283-btn danger" data-key-action="remove-remaining">Remove remaining</button>'
            '</div></div>'
        )
        review_card = (
            '<div class="w4283-paste-card" role="region" aria-label="API key paste review" data-paste-key-review="active">'
            '<div class="w4283-head">'
            '<b>2 possible API keys detected in paste</b>'
            '<span class="w4283-pill waiting">Not saved or uploaded</span>'
            '</div>'
            '<p class="w4283-muted">Review pasted credentials before draft persistence or upload. Nothing has been written to draft storage or sent.</p>'
            + cand_1 + cand_2 + partial_failure +
            '<div class="w4283-row" data-paste-batch-actions="true">'
            '<button type="button" class="w4283-btn danger" data-batch-action="remove-all">Remove all from message</button>'
            '<button type="button" class="w4283-btn primary" data-batch-action="store-selected">Store selected in keychain</button>'
            '<button type="button" class="w4283-btn" data-batch-action="keep-all">Keep all as text</button>'
            '</div></div>'
        )
        comp = (
            '<div class="composer">'
            + review_card
            + '<div class="composer-box">'
            '<textarea aria-label="Message Chief of Staff" rows="2" placeholder="Ask Chief of Staff…">Use these keys for the local test run:\nsk-••••1234\nsk-ant-••••9876</textarea>'
            '<div class="tools">' + glyph("plus", "Attach context", "chat-attachments") + spacer
            + '<button type="button" class="w4283-btn" disabled aria-label="Send blocked until keys reviewed">Review keys before sending</button>'
            + '</div></div>'
            '<div class="foot">' + icon("shield") + 'Draft persistence paused while secrets are under review' + spacer + '<span class="compact-hide">Local workspace</span></div></div>'
        )
        scroll = (
            '<div class="scroll"><div class="measure copy">'
            '<p class="sub">New chat · Atlas · Paste review intercepts credentials in both active threads and new-chat composers before persistence or upload.</p>'
            '</div></div>'
        )
        workarea = f'<div class="workarea">{bar}{scroll}{comp}</div>'
        return workarea if narrow else chat_nav(False) + workarea

    add("Chat", "chat-paste-key-review", "API key paste review",
        "Inline paste review card above the composer and new-chat input (#4285) before draft persistence or upload: masked key candidates (sk-••••1234, sk-ant-••••9876), per-candidate and batch actions (Remove from message, Store in connection keychain with explicit destination connection selector and overwrite confirmation, Keep as text false-positive dismissal), and partial-failure state. Light/Dark/Dim; narrow in chat-paste-key-review-narrow.",
        paste_key_review_body(narrow=False))
    add("Chat", "chat-paste-key-review-narrow", "API key paste review · narrow",
        "420 px narrow API key paste review (#4285): masked candidates, connection selector, overwrite confirmation, partial-failure alert and batch actions stack cleanly above the composer with no sideways scroll. Light/Dark/Dim.",
        paste_key_review_body(narrow=True), narrow=True)
