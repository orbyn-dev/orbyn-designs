"""Pass 644 — inline Team thread callout for stale Living Decisions (#3939)."""


def decision_callout_frames(*, add, face, glyph, icon):
    def sidebar():
        rows = [
            ("chief", "Chief of Staff", "2m", "Keep explicit notification choices", "crew-decision-callout"),
            ("builder", "Builder", "14m", "Added focus trap to settings.ts", "ux-sidebar-calm"),
            ("reviewer", "Reviewer", "1h", "Checked explicit false preference", "crew-worker-record"),
            ("qa", "QA", "Yesterday", "3 keyboard tests passed", "crew-verified"),
            ("designer", "Designer", "Tue", "Checked narrow settings spacing", "settings-sidebar-synced"),
        ]
        items = []
        for role, name, time, preview, target in rows:
            cls = "ux-sb-row active" if role == "chief" else "ux-sb-row"
            cur = ' aria-current="page"' if role == "chief" else ""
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

    def header():
        return (
            '<div class="ux-thread-head">'
            f'<div class="ux-thread-id">{face("chief", "", 24)}<strong>Remember notifications</strong><span class="sub">Atlas · Team</span></div>'
            f'<a class="ux-panel-toggle" href="#session-team-clean" aria-label="Toggle panel" aria-expanded="false" title="Toggle panel">{icon("side")}</a>'
            '</div>'
        )

    def composer(target):
        return (
            '<div class="ux-composer"><div class="ux-composer-pill">'
            f'<a class="ux-pill-btn" href="#ux-composer-menu" aria-label="Composer actions" title="Composer actions" aria-haspopup="menu" aria-expanded="false">{icon("plus")}</a>'
            '<textarea rows="1" aria-label="Message Chief of Staff" placeholder="Message Chief of Staff…"></textarea>'
            f'<a class="ux-pill-send primary" href="#{target}" aria-label="Send" title="Send">{icon("send")}</a>'
            '</div></div>'
        )

    def callout():
        mark = (
            '<span class="dc-mark" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            'stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3.5L21.5 20H2.5Z"/>'
            '<path d="M12 9.5V14"/><circle cx="12" cy="16.8" r=".9" fill="currentColor" stroke="none"/></svg></span>'
        )
        return (
            '<div class="dc-callout" role="status" data-decision-callout="stale">'
            + mark
            + '<div class="dc-body"><b>An earlier decision may be affected</b>'
            '<p>The restart check passed on the previous revision. The new format has not been checked.</p>'
            '<div class="dc-actions">'
            '<a class="dc-act" data-decision-action="view" href="#crew-futures-recorded">View original decision</a>'
            '<a class="dc-act dc-revise" data-decision-action="revise" href="#crew-futures-setup">Revise rule</a>'
            '</div></div></div>'
        )

    def receipt(head, outcome):
        return (
            '<div class="ux-receipt"><span class="ux-rc-mark good" aria-hidden="true">✓</span>'
            f'<span class="ux-rc-text">{head} <span class="ux-rc-arrow">→</span> {outcome}</span></div>'
        )

    request = "Change how notification preferences are stored and keep explicit notification choices when the team changes its defaults."
    receipts = (
        '<div class="ux-receipts" aria-label="Work receipts">'
        + receipt('<b>Read</b> <code>src/settings.ts</code>', 'found the saved preference reset in <code>resolveSettings</code>')
        + receipt('<b>Edit</b> <code>src/settings.ts</code>', 'kept explicit Off when team defaults change')
        + '</div>'
    )
    handoff = (
        '<div class="ux-handoff" role="status">'
        f'<span class="ux-handoff-faces" aria-hidden="true">{face("builder", "", 20)}{face("reviewer", "", 20)}</span>'
        '<span>Messages from <b>@Builder</b> and <b>@Reviewer</b></span><span class="sub">· 2 files checked</span></div>'
    )
    checks = (
        '<div class="ux-receipts" aria-label="Checks">'
        + receipt('<b>Approved</b> <code>npm test</code> in Atlas', '3 checks passed')
        + '</div>'
    )
    reply = '<p class="reply">Explicit notification choices now stay intact when team defaults change.</p>'
    thread = (
        '<div class="scroll"><div class="measure copy">'
        f'<p class="user">{request}</p>'
        + callout() + receipts + handoff + checks + reply
        + '</div></div>'
    )
    narrow_thread = (
        '<div class="scroll"><div class="measure copy">'
        f'<p class="user">{request}</p>'
        + callout()
        + '<div class="ux-receipts" aria-label="Work receipts">'
        + receipt('<b>Edit</b> <code>src/settings.ts</code>', 'kept explicit Off when team defaults change')
        + '</div>'
        + '<p class="reply">Explicit notification choices now stay intact when team defaults change.</p>'
        + '</div></div>'
    )

    add("Futures", "crew-decision-callout", "Stale decision callout",
        "Inline Team thread callout (#3939) when a live turn matches an earlier Living Decision whose check passed on the previous revision: exact copy and both actions sit inline under the user message, not in a modal, and the thread, receipts, handoff, reply and composer stay in place. View original decision opens crew-futures-recorded; Revise rule opens crew-futures-setup. Light/Dark/Dim; narrow in crew-decision-callout-narrow.",
        sidebar() + f'<div class="workarea">{header()}{thread}{composer("crew-decision-callout")}</div>')

    add("Futures", "crew-decision-callout-narrow", "Stale decision callout · narrow",
        "390 px narrow Team thread with the same inline stale-decision callout: title, stale-revision sentence and both actions wrap inside the reading column with no sideways scroll, the inline receipt and reply stay readable, and the composer remains reachable. Light/Dark/Dim.",
        f'<div class="workarea" data-width="390">{header()}{narrow_thread}{composer("crew-decision-callout-narrow")}</div>',
        narrow=True)
