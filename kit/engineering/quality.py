"""Interactive quality examples for the canonical Engineering gallery."""


def quality_frames(add, chat, chat_nav, panel, link, glyph, face, line, box, controls, code_lines, icon):
    def workspace(key, title, note, content, *, narrow=False):
        add("Desktop quality", key, title, note, panel(key, title, content), narrow=narrow)

    def inbox(key, state, note, narrow=False):
        scoped = state in ("filtered", "empty")
        scope = "Atlas docs" if state == "docs" else "Atlas" if scoped else "All projects"
        head = ('<div class="scope-row"><label>Scope <select aria-label="Inbox scope" data-scope>'
                + ''.join(f'<option value="{dest}"{" selected" if label == scope else ""}>{label}</option>'
                          for label, dest in [("All projects", "inbox"), ("Atlas", "inbox-project"), ("Atlas docs", "inbox-docs")])
                + '</select></label>' + link("Return to chat", "panel-resize") + '</div>')
        items = '<h3>Needs a decision</h3>'
        qa = ('<details class="request"><summary>' + face("qa") +
              '<span><b>Allow the test run?</b><small>Atlas · QA · 2 min ago</small></span></summary>'
              '<p>Running <code>npm test</code> can change project files. Check the request in the original chat.</p>'
              + controls(("Open request", "chat-approval", "primary"), ("Already handled?", "inbox-resolved")) + '</details>')
        docs = ('<details class="request" open><summary>' + face("builder")
                + '<span><b>Unblock the documentation check</b><small>Atlas docs · Builder · now</small></span></summary>'
                '<p>The scheduled check cannot start until you choose a replacement folder. No files have changed.</p>'
                + controls(("Inspect source", "inbox-source", "primary"),) + '</details>')
        if state == "checking":
            items += '<p role="status">Checking for requests…</p>'
        elif state == "empty":
            items += '<p role="status">No decisions waiting in this project</p>' + controls(("View activity", "crew-activity"), ("View all projects", "inbox"))
        elif state == "failed":
            items += box("Couldn’t refresh Atlas docs", "Last checked at 10:32. Showing the last known requests.", ("Retry", "inbox-checking")) + qa
        elif state == "resolved":
            items += box("Already resolved", "QA’s request changed before you responded. No decision was sent.", ("Open next request", "inbox-docs")) + docs
        elif state == "paused":
            items += '<p role="status">No decisions waiting across all projects</p>'
        else:
            items += ("" if state == "docs" else qa) + ("" if scoped else docs)
            if state == "ready":
                items += '<h3>Without a project</h3>' + line("Account sync is paused", "Service · Sign in to refresh sync", "Account", "account")
        if state not in ("checking", "docs", "failed", "empty"):
            items += '<h3>Paused</h3>' + line("Review checkout changes", "Atlas · Reviewer · " + ("Limit reset at 10:40" if state == "paused" else "Rate limit resets at 10:40"),
                    "Resume" if state == "paused" else "", "chat-restored", face("reviewer"))
        count = {"ready":"2","filtered":"2","docs":"2","resolved":"1","empty":"1","paused":""}.get(state, "…")
        body = panel(key, "Inbox", head + items, count=count, project_count=state in ("ready", "filtered", "docs"))
        add("Work", key, "Inbox · " + state, note, body, narrow=narrow)

    for args in [
        ("inbox", "ready", "Open a row to preview consequences. Only the specific decision control grants approval. Paused work is separate."),
        ("inbox-checking", "checking", "Refresh on entry, focus and reconnect. Never infer zero from an unverified response."),
        ("inbox-project", "filtered", "Scope the list to Atlas without clearing the global decision badge."),
        ("inbox-docs", "docs", "The blocked start belongs to Atlas docs. Keep the original Atlas draft intact."),
        ("inbox-empty", "empty", "Verified for Atlas only. A decision still waits in another project."),
        ("inbox-retry", "failed", "Keep last good results, timestamp and retry when a source fails."),
        ("inbox-paused", "paused", "A reset makes Resume available. A passive limit does not count as a decision."),
        ("inbox-resolved", "resolved", "Refresh a stale request without sending a duplicate answer. Move focus to the next item."),
        ("inbox-narrow", "ready", "Wrap long requests without displacing the action.", True),
    ]:
        inbox(*args)
    workspace("inbox-source", "Morning checks", "Keep the source checkout visible before any change.",
              line("Atlas docs · draft", "Scheduled at 09:00 · Australia/Melbourne", prefix=face("builder"))
              + box("Folder moved", "The previous checkout is unavailable. Choose the replacement and confirm access before a new run.",
                    ("Choose folder", "switch-project", "primary"), ("Return to Inbox", "inbox-docs")))
    add("Chat", "chat-unscoped", "Chat without a project", "The prompt stays first. Choose a folder before granting file access.",
        chat("chat-empty").replace("Atlas　 /", "No project　 /").replace("Local workspace", "No folder access")
        .replace(link("main", "code-git", "wide", "branch"), link("Choose folder", "project-picker")))
    narrow_values = ('<div class="draft-values">' + link("Sonnet 4.6", "chief-settings", "draft-model")
                     + link("Effort: Default", "chief-settings", "draft-effort") + '</div>')
    add("Chat", "chat-draft-narrow", "New chat · narrow controls",
        "Show the model name alone, then the selected effort on its own row. Keep both controls available.",
        chat("chat-empty").replace(link("Sonnet 4.6 · Medium", "chief-settings", "chief-config"), narrow_values), narrow=True)
    history = chat("chat-history").removeprefix(chat_nav(True))
    slim = ('<aside class="slim">' + glyph("side", "Expand sidebar", "chat-history") + glyph("new", "New chat", "chat-empty")
            + glyph("search", "Search chats", "search-chats")
            + '<a class="" href="#inbox" aria-label="Inbox, 2 decisions" title="Inbox, 2 decisions">'
            + icon("inbox") + '<span class="slim-count" aria-hidden="true">2</span></a></aside>')
    for key in ("panel-resize", "panel-maximized", "panel-overlay", "panel-recovery", "panel-closed", "panel-mismatch"):
        closed = key == "panel-closed"
        full = key == "panel-maximized"
        content = code_lines(["export function preference(local, team) {", "  return local ?? team.default", "}"])
        if key == "panel-recovery":
            content = box("Couldn’t load settings.ts", "The checkout is offline. Your unsaved copy stays here.", ("Retry", "panel-resize", "primary"))
        if key == "panel-mismatch":
            content = box("Pinned from Atlas docs", "This preview belongs to a different checkout. Editing is unavailable here.", ("Switch checkout", "switch-project"))
        owner = "Atlas docs · draft" if key == "panel-mismatch" else "Atlas · main"
        tools = ('<button class="pane-toggle" aria-expanded="' + str(not closed).lower() + '">Files</button>')
        reading = (history.replace('<div class="bar">', '<div class="bar">' + tools, 1)
                   .replace('placeholder="Ask Chief of Staff…"></textarea>', 'placeholder="Ask Chief of Staff…">Check dark mode too</textarea>'))
        pane = ('<div class="panel-stage" data-state="' + ("closed" if closed else "full" if full else "open") + '">' + reading
                + '<div class="quality-pane"><div role="separator" tabindex="0" aria-label="Resize files" aria-orientation="vertical"></div>'
                '<div class="pane-inner"><div class="bar"><strong>settings.ts</strong><span class="grow"></span><button data-max>'
                + ("Restore" if full else "Maximize") + '</button><button data-dismiss>Close</button></div><div class="scroll">'
                + '<p class="sub">' + owner + ' · Read only</p>' + content
                + (link("Open in Code", "code-editor") if key not in ("panel-mismatch", "panel-recovery") else "")
                + '<div class="controls"><output></output><button data-reset>Reset width</button></div></div></div></div></div>')
        if key == "panel-resize":
            dirty = pane.replace("Atlas · main · Read only", "Atlas · main · Unsaved").replace(
                link("Open in Code", "code-editor"), '<button>Save</button>')
        add("Panels", key, {"panel-resize":"Resize files", "panel-closed":"Files closed", "panel-overlay":"Files · overlay",
            "panel-maximized":"Files · maximized", "panel-recovery":"Files · retry", "panel-mismatch":"Pinned preview"}[key],
            "Drag the edge or use arrows and Shift. Double-click to reset. Escape closes and resets maximization. Files reopens with the saved width and draft.",
            chat_nav(True) + pane, narrow=key == "panel-overlay")

    add("Chat", "chat-collapsed", "Collapsed sidebar", "Keep all 48 pixels of the shortcut rail clear of the unsaved file. Search returns to the same draft.", slim + dirty)
    for key, query, narrow in [("search-chats", "", False), ("search-empty", "never indexed", False), ("search-narrow", "notifications", True)]:
        search = ('<div class="quality-dialog" role="dialog" aria-label="Search chats"><div class="row"><h3>Search chats</h3>'
                  '<span class="grow"></span>' + link("Close", "chat-collapsed", "close-search") + '</div>'
                  f'<input class="field" type="search" aria-label="Search chats" value="{query}" placeholder="Search chats, projects and commands">'
                  '<div class="matches"><h3>Recent chats</h3>'
                  + line("Remember notifications", "Atlas · main", "Open", "panel-resize", prefix=icon("chat")) + line("Remember notifications", "Atlas docs · draft", "Open", "inbox-source", prefix=icon("chat"))
                  + '<h3>Projects</h3>' + line("Atlas", "…/clients/atlas", "Open", "project-picker", prefix=icon("folder"))
                  + '<h3>Commands</h3>'
                  + line("Focus view", "⌘⌥F", "Enter", "chat-focus")
                  + line("Search chats", "⌘K", "Show", "search-chats")
                  + line("Usage", "Account & usage", "Open", "usage-overview")
                  + line("Scheduled tasks", "Work · Automations", "Open", "work-scheduled")
                  + line("Skills", "Project guidance", "Open", "skills")
                  + line("Memory", "Project memory", "Open", "memory")
                  + line("Reviews", "Work · Pull requests", "Open", "work-reviews")
                  + line("Issues", "Work · Issue queue", "Open", "work-issues")
                  + line("Review gate", "Verification · Required checks", "Open", "verification-evidence")
                  + line("Security review", "Connections & access · Permissions", "Open", "preferences-access")
                  + '</div><p role="status" hidden>No results. Try another name.</p></div>')
        add("Chat", key, "Search chats" + (" · narrow" if narrow else " · no results" if query else ""),
            "Type to filter. Enter opens the first match. Escape restores the control that opened Search chats.", slim + (history if narrow else dirty) + search, narrow=narrow)

    scrubber = ('<nav class="dense-prompts" aria-label="Prompts in this thread">'
                '<i class="decision" aria-hidden="true"></i><i class="failure" aria-hidden="true"></i>'
                '<input type="range" min="0" max="4999" value="2499" aria-label="Go to prompt" '
                'aria-orientation="vertical" aria-valuetext="2500 of 5000: Remember notifications">'
                '<output>2500 of 5000 · Remember notifications</output></nav>')
    add("Chat", "chat-long-prompts", "Long chat · prompt navigation",
        "The right edge reveals one vertical control for every prompt. Use the arrow keys to move one prompt at a time.",
        chat_nav(True) + history.replace('<div class="workarea">', '<div class="workarea with-prompts">' + scrubber))

    actions = ("Commit", "Commit and push", "Commit, push and create pull request",
               "Push", "Create pull request", "Publish repository")
    checking = ('<details open class="thread-menu"><summary aria-label="Git actions">Git ▾</summary>'
                '<div role="menu" aria-label="Git actions" aria-busy="true" tabindex="-1">'
                + ''.join(f'<button role="menuitem" disabled>{label}</button>' for label in actions)
                + '<small role="status">Checking branches…</small></div></details>')
    add("Chat", "chat-git-checking", "Git · checking repository",
        "The repository picker stays available while Git checks branches and remotes. Wait for a response before enabling actions.",
        chat_nav(True) + history.replace(link("main", "code-git", "wide", "branch"), link("Atlas", "project-picker") + checking))

    for key, title, note, body, narrow in [
        ("crew-setup-narrow", "Team · Atlas", "Stack long role names above switches. Preserve one vertical scroll owner.",
         ''.join(f'<section class="setup-role"><header>{face(role)}<strong>{label}</strong></header>'
                 f'<label>Model<select aria-label="{label} model"><option>Codex · Default</option><option>Claude · Default</option></select></label>'
                 f'<label>Effort<select aria-label="{label} effort"><option>Provider default</option><option>Low</option><option>Medium</option><option>High</option><option>Max</option><option>Ultracode</option></select></label>'
                 + (f'<label>Isolated<input type="checkbox" role="switch" aria-label="Isolated worktree for {label}" checked></label>'
                    if role == "builder" else '<span>Read-only</span>')
                 + f'<label>Enabled<input type="checkbox" role="switch" aria-label="Enable {label}" checked></label></section>'
                 for role,label in [("chief","Chief of Staff"),("builder","Builder"),("qa","Quality assurance and verification")]), True),
        ("crew-evidence-missing", "Activity · Atlas", "Maintain the result when a supporting record is unavailable.",
         line("Tests completed", "QA · 3 checks passed", prefix=face("qa")) + box("Log unavailable", "The evidence service is offline.", ("Retry","crew-activity")), False),
        ("settings-notice","Notifications", "Reserve space for notices outside interactive rows.",
         '<p class="notice" role="status">Your notification preferences are saved.</p>'
         + ''.join(f'<label class="quality-setting"><span>{label}</span><input type="checkbox" checked></label>' for label in ["Questions from your team", "Results of scheduled checks", "New updates"]), True),
        ("work-host-error", "Reviews · Atlas", "Keep selected review, query and scroll when a host is unavailable.",
         '<input class="field" aria-label="Search reviews" value="label:settings">' + line("#84 · Keep preferences","Local copy · 10:32")
         + box("Host unavailable", "Showing saved reviews.", ("Retry", "work-reviews"), ("Issues", "work-issues")), False),
        ("schedule-missed","Morning checks", "Expose the local zone, missed run and disabled state together.",
         line("09:00 · Australia/Melbourne","Disabled · Last start missed during daylight saving change", "Edit", "work-schedule-edit"), False),
        ("archive-return", "Scheduled · Atlas", "Return links name the real destination.",
         link("Back to Archive", "archive", "", "back") + line("Morning checks", "Weekdays · 09:00", "Open", "schedule-missed"), False),
        ("project-denied", "Folder access declined", "Offer a safe alternative without silently trusting the folder.",
         box("Atlas stays closed", "No commands ran in this folder.", ("Choose another folder", "switch-project"), ("Chat without a project", "chat-unscoped")), True),
        ("chat-tools-narrow", "Thread menu", "Keep the popup within the viewport. Escape restores its trigger.",
         '<details open class="request"><summary>Thread menu</summary>' + link("Files", "panel-overlay") + link("Focus view", "chat-focus")
         + link("Activity", "crew-activity") + '<button disabled>Rename during sync</button></details>', True),
        ("ui-states", "Control states", "Tab for focus, hover for help, and hold a button to inspect pressed feedback.",
         '<div class="controls"><button title="Open thread actions">Thread menu</button><button aria-pressed="true" class="active">Pinned</button><button disabled>Unavailable</button></div>'
         + line("Checking for requests…", "Last updated at 10:32", prefix=face("chief","scan",28))
         + box("Couldn’t connect", "Draft saved locally.", ("Retry", "chat-restored")), False),
    ]:
        workspace(key, title, note, body, narrow=narrow)
    for key, title, note, body in [
        ("skills-retry", "Skills · Atlas", "Show which library is unavailable and retain the query.", '<input class="field" aria-label="Search skills" value="accessibility">' + box("Library unavailable", "Your project is still open.", ("Retry", "skills"))),
        ("memory-denied", "Memory · Atlas", "Keep proposed edits when write permission is denied.", '<textarea class="field" aria-label="Memory draft">Use the saved notification preference first.</textarea>' + box("Read-only memory", "The draft is still here. Check project access before saving.", ("Review access", "project-settings"))),
        ("usage-narrow", "Usage · Atlas", "Long model labels wrap before the value.", line("Provider · Extended context reasoning model", "1,284 processed tokens", "Details", "preferences-account")),
        ("update-failed", "Update interrupted", "Keep a safe retry and an exit when offline.", box("Download incomplete", "Your installed version remains available.", ("Later", "chat-history"), ("Retry", "launch"))),
    ]:
        workspace(key, title, note, body, narrow=True)
    for key, title, body in [
        ("code-recent", "Recent folders", line("Atlas", "…/services/notifications/team/atlas · main", "Open", "code-editor") + line("Atlas", "…/services/notifications/docs/atlas · draft", "Open", "switch-project")),
        ("code-diff-error", "Source Control", line("settings.ts", "Working tree · modified") + box("Couldn’t read the diff", "Your editor and unsaved changes are still available.", ("Retry", "code-git"))),
        ("code-diff-states", "Changes", ''.join(line(path, state, "Inspect", "code-git") for path,state in [
            ("settings.ts","Conflict"),("events.ts","Untracked"),("old.ts → new.ts","Renamed"),("icon.png","Binary"),("test.ts","Staged")]))
    ]:
        add("Code", key, title, "Retain the editor and isolate failures to the active tool. Use distinguishing checkout names.",
            '<nav class="code-rail">' + glyph("files", "Explorer", "code-editor") + glyph("branch", "Changes", "code-git")
            + '</nav><div class="workarea"><div class="scroll"><div class="measure form"><h1>' + title + '</h1>' + body + '</div></div></div>', code=True)
