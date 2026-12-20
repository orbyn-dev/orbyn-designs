"""Pass 644 — inline project-record receipts (#3976)."""


def receipts_frames(*, add, link, glyph, face, line, controls, icon):
    def calm_sidebar(active=""):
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

    def activity_shell(content, *, title="Project activity", with_tabs=True, wrap_class="ux-cr-wrap"):
        header = (
            '<div class="ux-thread-head">'
            f'<div class="ux-thread-id">{face("chief", "", 24)}<strong>{title}</strong><span class="sub">Atlas · main</span></div>'
            f'<a class="ux-panel-toggle" href="#session-team-clean" aria-label="Toggle panel" aria-expanded="false" title="Toggle panel">{icon("side")}</a>'
            '</div>'
        )
        tabs = (
            '<div class="ux-crew-tabs" role="tablist" aria-label="Crew views">'
            '<a role="tab" aria-selected="false" href="#crew-team">Team</a>'
            '<a role="tab" aria-selected="true" class="active" href="#crew-activity-receipts">Activity</a>'
            '</div>'
        ) if with_tabs else ""
        return (
            calm_sidebar()
            + f'<div class="workarea">{header}{tabs}<div class="scroll"><div class="{wrap_class}">{content}</div></div></div>'
        )

    def filter_bar():
        return (
            '<div class="ux-cr-filters" role="group" aria-label="Filter activity">'
            '<button type="button" class="ux-filter-pill" aria-pressed="true">All</button>'
            '<button type="button" class="ux-filter-pill" aria-pressed="false">Reviewer</button>'
            '</div>'
        )

    def receipt(key, label, tone, mark, summary, *, destination=None, actions="", state="ready", meta=""):
        attrs = f' data-record="{key}" data-state="{state}"'
        if destination:
            attrs += f' data-destination="{destination}"'
        meta_html = f' <span class="ux-rec-meta">{meta}</span>' if meta else ""
        acts_html = f'<span class="ux-rec-acts">{actions}</span>' if actions else ""
        return (
            f'<div class="ux-receipt ux-rec" role="listitem"{attrs}>'
            f'<span class="ux-rc-mark {tone}" aria-hidden="true">{mark}</span>'
            f'<span class="ux-rc-text"><b>{label}</b> '
            f'<span class="ux-rc-arrow">→</span> {summary}{meta_html}</span>'
            f'{acts_html}</div>'
        )

    def records_section(rows):
        return (
            '<section class="ux-records" aria-label="Project records">'
            '<div class="ux-records-head"><span>Project records</span></div>'
            '<div class="ux-receipts" role="list">' + rows + '</div></section>'
        )

    def feed(rows=None):
        items = rows if rows is not None else [
            line("11:41　 Proof · settings.ts", "3 checks passed · current head a41c9e2 · Fresh · 1 reviewer lane", "Open proof", "crew-proof-detail", face("qa")),
            line("11:34　 Builder stopped", "Stopped · Stopped by you · recorded changes, checks and receipts kept", "Inspect", "crew-cancelled", face("builder")),
        ]
        return (
            '<div class="ux-feed-head"><span>Recent activity</span></div>'
            '<div class="ux-feed">' + "".join(items) + '</div>'
        )

    def open_act(target, label="Open", aria="Open record detail"):
        return f'<a class="ux-rec-act" href="#{target}" aria-label="{aria}">{label}</a>'

    records = (
        receipt(
            "while-away", "While you were away", "wait", "!",
            "1 blocker · 1 challenged decision · 1 approval needed",
            destination="crew-return-briefing", meta="· Morning checks",
            actions='<a class="ux-rec-act primary" href="#crew-return-briefing" aria-label="Review while you were away">Review</a>',
        )
        + receipt(
            "continuity", "Continuity", "wait", "!",
            "Builder paused after a provider disconnect",
            destination="crew-continuity-fallback", meta="· Strict (NoSilentModelSwap) · PauseForOwner",
            actions='<button type="button" class="ux-rec-act primary">Resume</button>'
                    + open_act("crew-continuity-fallback", aria="Open Continuity detail"),
        )
        + receipt(
            "workspace", "Workspace access", "blue", "↻",
            "1 workspace · 1 grant · browser control idle",
            destination="crew-workspaces-takeover", meta="· Read granted · Write ask first",
            actions=open_act("crew-workspaces-takeover", aria="Open workspace access detail"),
        )
        + receipt(
            "always-on", "Always-On", "wait", "!",
            "1 open observation · 1 runner lease",
            destination="crew-always-on", meta="· Design drift at e7d03bb",
            actions='<button type="button" class="ux-rec-act">Dismiss</button>'
                    + '<a class="ux-rec-act" href="#crew-always-on" aria-label="Open Always-On detail">Open</a>',
        )
        + receipt(
            "compare", "Compare evidence", "wait", "!",
            "No winner · Inconclusive",
            destination="crew-reality-compare", meta="· 2 candidates · Base e421c7 · Fixture notifications",
            actions=open_act("crew-reality-compare", aria="Open compare evidence detail"),
        )
        + receipt(
            "feature-health", "Feature health", "wait", "!",
            "1 at risk · 1 invalidated · 1 restored",
            destination="crew-feature-health", meta="· Watcher on",
            actions=open_act("crew-feature-health", aria="Open feature health detail"),
        )
    )

    add("Crew", "crew-activity-receipts", "Activity · inline record receipts",
        "Inline project-record receipts (#3976) replace the closed ActivityRecords disclosures and the top While you were away disclosure. One calm receipt row each for While you were away, Continuity, Workspace access (Workspaces), Always-On, Compare evidence and Feature health with a visible summary, tone mark, safe one-click action (Resume, Dismiss) and destination link; zero details cards, zero Project records wrapper and no record telemetry wall. Destinations: crew-return-briefing, crew-continuity-fallback, crew-workspaces-takeover, crew-always-on (Always-On detail, #3863), crew-reality-compare, crew-feature-health; checkpoint inspect and create grant frames are crew-checkpoint-inspect and crew-workspace-grant-create (#3863); destination specs in crew-record-destinations. Existing run-proof, run-state and goal rows stay in Activity. Light/Dark/Dim; narrow in crew-activity-receipts-narrow.",
        activity_shell(filter_bar() + records_section(records) + feed()))

    state_rows = (
        receipt(
            "while-away", "While you were away", "blue", "…",
            '<span role="status">Loading…</span>',
            state="loading",
        )
        + receipt(
            "continuity", "Continuity", "bad", "!",
            '<span role="alert">Could not refresh continuity.</span>',
            state="error",
            actions='<button type="button" class="ux-rec-act">Retry</button>',
        )
        + receipt(
            "workspace", "Workspace access", "good", "✓",
            "No active workspaces or grants",
            destination="crew-workspaces-takeover", state="empty",
            actions=open_act("crew-workspaces-takeover", aria="Open workspace access detail"),
        )
        + receipt(
            "always-on", "Always-On", "wait", "!",
            "Design drift open · 1 runner lease",
            destination="crew-always-on", meta="· Design drift at e7d03bb", state="busy",
            actions='<button type="button" class="ux-rec-act" disabled>Dismissing…</button>'
                    + '<a class="ux-rec-act" href="#crew-always-on" aria-label="Open Always-On detail">Open</a>',
        )
        + receipt(
            "compare", "Compare evidence", "blue", "↻",
            "Comparison running · 2 candidates",
            destination="crew-reality-compare", meta="· Base e421c7 · Fixture notifications", state="running",
            actions=open_act("crew-reality-compare", aria="Open compare evidence detail"),
        )
        + receipt(
            "feature-health", "Feature health", "wait", "!",
            "Watcher paused · Evidence preserved",
            destination="crew-feature-health", meta="· 2 bound decisions · 1 check", state="paused",
            actions=open_act("crew-feature-health", aria="Open feature health detail"),
        )
    )
    states_note = (
        '<p class="ux-rec-note">States stay inline on the same receipt: loading, error with Retry (no stale data), '
        'empty copy, a safe action in flight (only that action disables) and server-paused watchers. A failed write keeps '
        'the last good summary and offers Retry; a project change or loss of trust clears record values before refetching. '
        'No closed disclosure returns.</p>'
    )
    add("Crew", "crew-activity-receipts-states", "Activity · inline record receipt states",
        "Inline record receipt states (#3976): loading placeholder, error with Retry and no stale data, empty copy, attention summary, action in flight (only that action disables) and watcher paused with evidence preserved. A failed write keeps the last good summary and offers Retry; switching project or losing trust clears values before refetching; no collapsed details fallback. Light/Dark/Dim.",
        activity_shell(filter_bar() + records_section(state_rows) + states_note))

    add("Crew", "crew-activity-receipts-narrow", "Activity · inline record receipts narrow",
        "420 px narrow Activity (#3976) with the same six inline receipts as crew-activity-receipts; receipt text wraps beside the action strip with no horizontal scroll, filter and all six receipts reachable. Calm header, zero closed record disclosures. Light/Dark/Dim.",
        activity_shell(
            filter_bar() + records_section(records)
        ), narrow=True)

    def dest_cell(title, href, text):
        link_html = f'<a href="#{href}">{title}</a>' if href else f'<b>{title}</b>'
        return f'{link_html} — {text}'

    rows = [
        ("while-away", "While you were away", "<b>Review</b>",
         dest_cell("Return briefing", "crew-return-briefing", "ledger buckets, proof/run rows; routine approval only for an actual PausedForApproval receipt (#3805)"),
         "Back to Activity keeps All and scroll; no second records stack"),
        ("continuity", "Continuity", "<b>Resume</b> · <b>Open</b>",
         dest_cell("Continuity", "crew-continuity-fallback", "checkpoint inspect (crew-checkpoint-inspect, #3863), Authorized fallback policy, active holds Clear hold"),
         "Resume refreshes the receipt in place; Abandon and policy stay in the destination"),
        ("workspace", "Workspace access", "<b>Open</b>",
         dest_cell("Workspace access", "crew-workspaces-takeover", "workspaces, grants Revoke, takeover Take control / Release control, create grant (crew-workspace-grant-create, #3863)"),
         "Leaving releases the takeover heartbeat; Back returns to Activity"),
        ("always-on", "Always-On", "<b>Dismiss</b> · <b>Open</b>",
         dest_cell("Always-On detail", "crew-always-on", "observations and runner leases card (#3863)"),
         "Dismiss updates the receipt count in place; Back returns to Activity"),
        ("compare", "Compare evidence", "<b>Open</b>",
         dest_cell("Compare evidence", "crew-reality-compare", "candidate matrix, unmeasured optional gates N/A not Fail (#3805), Inspect candidate, start/bind/import (#3920)"),
         "Run changes refresh the receipt; Back returns to Activity"),
        ("feature-health", "Feature health", "<b>Open</b>",
         dest_cell("Feature health", "crew-feature-health", "feature badges, pause/resume, bulk watcher (#3805/#3920), Propose bounded repair → Inbox proposal (#3805), View bound decision (#3920)"),
         "Watcher change refreshes the receipt; Back returns to Activity"),
    ]
    body_rows = "".join(
        f'<tr data-receipt="{rid}"><td><b>{label}</b></td><td>{inline}</td><td>{dest}</td><td>{ret}</td></tr>'
        for rid, label, inline, dest, ret in rows
    )
    dest_content = (
        '<p class="ux-dest-lead">Each receipt opens one focused destination with Back to Activity. Inline keeps only the summary and safe one-click confirmations; new #3805 controls stay in destinations (frames tracked by #3920; Always-On card, checkpoint inspect and create grant by #3863).</p>'
        '<div class="ux-dest-demo" aria-label="Destination header pattern"><a href="#crew-activity-receipts">← Activity</a><b>Continuity</b><span class="pill wait">Paused</span><span class="sub">Back keeps All and scroll</span></div>'
        '<div class="ux-dest-scroll"><table class="ux-dest-table" aria-label="Record receipt destinations">'
        '<thead><tr><th scope="col">Receipt</th><th scope="col">Inline in Activity</th><th scope="col">Destination</th><th scope="col">Return and state</th></tr></thead>'
        f'<tbody>{body_rows}</tbody></table></div>'
        '<p class="ux-dest-foot">Inline receipts replace the closed ActivityRecords and Project records disclosures. No new route, tab or dashboard: destinations keep existing record content and add Back to Activity. #3805 updates stay in destinations; states are in crew-activity-receipts-states.</p>'
    )
    add("Crew", "crew-record-destinations", "Project records · receipt destinations",
        "Destination specs (#3976) for the six inline record receipts. Each receipt opens one focused destination with Back to Activity preserving the All filter and scroll; destination content stays in existing record frames (crew-return-briefing, crew-continuity-fallback, crew-workspaces-takeover, crew-always-on, crew-reality-compare, crew-feature-health; checkpoint inspect is crew-checkpoint-inspect and create grant is crew-workspace-grant-create, #3863). Inline keeps the summary plus safe one-click confirmations (Resume, Dismiss); #3805 updates stay in destinations — actual PausedForApproval routine approval only, optional gates N/A not Fail, bounded repair → Inbox proposal, bulk watcher; frames tracked in #3920. No new route, tab or dashboard. Light/Dark/Dim.",
        activity_shell(dest_content, title="Receipt destinations", with_tabs=False, wrap_class="ux-cr-wrap ux-dest-wrap"))
