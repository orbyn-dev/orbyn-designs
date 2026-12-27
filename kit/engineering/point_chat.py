"""Point and Chat. The gallery uses fictional data and never captures the desktop."""


def point_chat_frames(add, link, icon):
    def frame(key, title, note, body, narrow=False):
        add("Point and Chat", "point-chat-" + key, title, note,
            f'<div class="pc-stage">{body}</div>', plain=True, narrow=narrow)

    def row(title, detail, action):
        return (f'<div class="pc-row"><div><b>{title}</b><small>{detail}</small></div>'
                f'<div class="pc-actions">{action}</div></div>')

    def card(title, body, footer=""):
        return (f'<div class="pc-card"><h3>{title}</h3>{body}'
                + (f'<div class="pc-foot">{footer}</div>' if footer else "") + '</div>')

    def button(label, state, primary=False):
        return link(label, "point-chat-" + state, "primary" if primary else "pc-button")

    settings = row("Screen Recording", "Required for Point and Chat, visual observation, and guidance overlays.",
                   '<small>Not granted</small>' + link("Point and Chat", "plugins-snap-shot", "pc-button"))
    frame("settings", "Settings · Permissions & Safety", "Search for snapshot, snap shot, screenshot or screen capture. The result opens Screen Recording. Point and Chat leads to the same plugin page as the composer setup.",
          card("Permissions &amp; Safety", settings, link("Return to workspace", "chat-live")))
    intro = '<p>Click a window or drag around an area. Your selection goes into a draft.</p>'
    keys = '<span class="plug-keys"><kbd>⌥</kbd><kbd>Space</kbd></span>'
    grant = row("Screen Recording", "Granted by macOS", '<small>Granted</small>')
    register = row("Shortcut", "⌥ Space is registered.", keys)
    blocked = row("Test selection", "Available once Screen Recording is allowed.", '<button disabled>Test selection</button>')
    ready = row("Test selection", "Try a selection without sending it.", button("Test selection", "test"))
    dismiss = link("Not now", "plugins-snap-shot")
    done = link("Done", "plugins-snap-shot", "primary")
    system = button("Open System Settings", "waiting", True)
    for state, title, note, rows, footer in [
        ("setup", "Set up Point and Chat", "A registered shortcut does not guarantee screen access. Opening macOS settings never grants permission.",
         row("Screen Recording", "Required to capture a window or area.", '<small>Not granted</small>' + system) + register + blocked, dismiss + done),
        ("waiting", "Waiting for macOS", "Refresh on return without capturing. Keep both recovery actions reachable at narrow widths.",
         row("Screen Recording", "Enable Orbyn in System Settings › Privacy &amp; Security.", system + button("Check again", "ready")) + register + blocked, dismiss + '<button class="primary" disabled>Done</button>'),
        ("ready", "Ready to test", "A test selection is local and disposable. A separate grant is required for optional text.",
         grant + register + ready, dismiss + done),
        ("shortcut", "Shortcut conflict", "Keep menu and composer actions available even when another app has the shortcut. Show the actual binding.",
         grant + row("Shortcut", "Another app uses ⌥ Space.", keys + link("Change shortcut", "plugins-snap-shot", "pc-button") + button("Try again", "ready")) + ready, dismiss + done),
        ("test", "Test selection · local preview", "Discard removes the test image. Try again replaces it. Neither action adds it to a chat.",
         grant + register + row("Test selection", "Your test stays on this device.", '<small>Works</small>' + button("Try again", "ready"))
         + row("CSV export", "Expected 3 columns, received 4.", button("Discard", "ready")), dismiss + done)
    ]:
        frame(state, title, note, card("Set up Point and Chat", intro + rows, footer), state == "waiting")

    solo = "Billing › Export bug · Solo"
    crew = "Billing › #release · Crew"
    question = "Why did the export fail?"
    target = '<div class="pc-target"><b>CSV export</b><span>Failed</span><small>Expected 3 columns, received 4.</small></div>'
    second = '<div class="pc-target"><b>Column mapping</b><small>Invoice, date, total, currency</small></div>'

    def example(label, cls="pc-button", glyph=""):
        visual = icon(glyph) if glyph else ""
        return f'<button class="{cls}" aria-disabled="true">{visual}{label}</button>'

    def chip(label, preview=None, remove=None):
        content = link(label, "point-chat-" + preview, "", "focus") if preview else example(label, "", "focus")
        close = (f'<a href="#point-chat-{remove}" aria-label="Remove {label}">×</a>' if remove
                 else f'<button aria-disabled="true" aria-label="Remove {label}">×</button>')
        return f'<span class="pc-chip">{content}{close}</span>'

    def prompt(multi=False, shared=False, error=""):
        prefix = "crew-" if shared else ""
        context = "single-" if shared and not multi else prefix
        recovered = multi and not shared
        picks = chip("CSV export", None if error or recovered else context + "preview")
        if multi:
            picks += chip("Column mapping") if error or recovered else chip("Column mapping", "mapping", "crew-single")
        add_more = link("Add another", "point-chat-crew", "", "plus") if shared and not multi else example("Add another", "", "plus")
        cancel = example("Cancel") if error or recovered else button("Cancel", context + "discard")
        header = picks + add_more + '<span class="grow"></span>' + cancel
        text = f'<textarea readonly aria-label="Question" placeholder="Ask about this selection…">{question}</textarea>'
        name = (crew if shared else solo) + " ▾"
        chooser = "recovery-destinations" if error else context + "destinations"
        audience = example(name, "pc-dest") if recovered else link(name, "point-chat-" + chooser, "pc-dest")
        send = '<button class="primary" disabled>Send</button>' if error else button("Send", prefix + "working", True)
        draft = '<button disabled>Add to draft</button>' if error else button("Add to draft", context + "draft")
        if recovered:
            draft = example("Add to draft")
        actions = audience + '<span class="grow"></span>' + draft + send
        notice = "Visible to members of #release after Send" if shared and not error else "Local until Send"
        if multi:
            notice = "2 selections · " + notice
        return (f'<div class="pc-card pc-prompt"><div class="pc-actions">{header}</div>{text}{error}'
                f'<div class="pc-actions">{actions}</div><small>{notice}</small></div>')

    for key, destination, cancel, title, note in [
        ("pick", "solo", "point-chat-settings", "Preview the target", "Click to select or drag an area. ⌘-click adds or removes. Escape cancels. A missed element never expands to a whole window."),
        ("composer-pick", "composer-draft", "ux-composer-menu", "Select from the composer", "Return directly to the draft with a local snapshot. Skip the floating question."),
    ]:
        frame(key, title, note, '<div class="pc-sample"><h3>Export checks</h3>'
              + link(target, "point-chat-" + destination, "pc-outline") + second + '<div class="pc-actions">'
              + button("Element", destination) + button("Window", destination) + link("Cancel", cancel) + '</div></div>')
    frame("solo", "Ask beside a selection", "Global shortcut or menu bar. Keep the selected content visible and the question focused. Sending never incorporates another unsent draft.",
          target + prompt())
    frame("crew", "Compare two selections · Crew", "One message, two ordered picks and one clearly named audience. Recheck access before Send. No automatic fan-out.",
          target + second + prompt(True, True))
    frame("narrow", "Crew · compact panel", "Wrap chips and actions without changing tab order. Clamp to the active display. Never cover the desktop Stop action.",
          target + prompt(True, True), True)
    frame("crew-single", "One selection · Crew", "Switching the audience keeps the question and the original selection.",
          target + prompt(shared=True))
    for context, origin in [("", "solo"), ("single-", "crew-single"), ("crew-", "crew")]:
        destinations = (example(solo) if origin == "crew" else button(solo, "solo"))
        destinations += example("Billing › New chat · Solo") + button(crew, "crew" if origin == "crew" else "crew-single")
        frame(context + "destinations", "Choose a conversation", "Keep the question and selections when changing destinations. Rows without a matching example are static.",
              card("Choose a conversation", '<div class="pc-list">' + destinations + '</div>', button("Cancel", origin)))
        frame(context + "preview", "Review the exact selection", "A crop contains only its own pixels. Do not include unrelated fields.",
              card("CSV export", target + '<p>Image only</p>', example("Remove") + button("Done", origin, True)))
        frame(context + "discard", "Discard or keep editing", "Escape closes the chooser first. Confirm before dropping unsent work.",
              card("Discard this question and selection?", '<p>Your original draft stays unchanged.</p>', button("Discard", "pick") + button("Keep editing", origin, True)))
    frame("mapping", "Review selected text", "Only opt-in element text is included. Remove text keeps the image.",
          card("Column mapping", second + '<p>Selected text</p><p>Invoice, date, total, currency</p>',
               button("Remove text", "mapping-image") + button("Done", "crew", True)))
    frame("mapping-image", "Text removed", "No removed text remains in the attachment metadata.",
          card("Column mapping", second + '<p>Image only</p>', example("Done", "primary")))
    original = "Please keep the existing header order."
    existing = f"<p>{original}</p>"
    local = '<small>Local until Send</small>'
    frame("composer-draft", "Return to the composer", "The composer shortcut adds only the snapshot. Keep the original draft, attachments and cursor.",
          card(solo, chip("CSV export") + existing + local, button("Send", "composer-working", True)))
    frame("draft", "Continue in the existing draft", "Add to draft keeps the existing text and inserts the panel question at the cursor.",
          card(solo, chip("CSV export") + existing + '<p>' + question + '</p>' + local, button("Send", "draft-working", True)))
    for key, message in [("composer-working", original), ("draft-working", original + "<br>" + question)]:
        frame(key, "Draft sent · Solo", "Send exactly the reviewed draft and its snapshot.",
              card(solo, '<p class="pc-question">' + message + '</p><b>Working</b>', link("Open thread", "chat-live", "primary")))
    for key, other in [("single-draft", ""), ("crew-draft", chip("Column mapping"))]:
        frame(key, "Continue in the Crew draft", "Retain the local selections and question in the named destination.",
              card(crew, chip("CSV export") + other + '<p>' + question + '</p>' + local, button("Send", "crew-working", True)))
    for key, label, message, action, destination in [
        ("working", "Working", "Checking the export columns…", "Open thread", "chat-live"),
        ("reply", "Reply", "The mapping includes currency as a fourth column. Check which schema the receiving system uses.", "Open thread", "chat-complete"),
        ("approval", "Needs approval", "Review the requested action in the conversation.", "Review request", "chat-approval"),
    ]:
        for prefix, audience in [("", solo), ("crew-", crew)]:
            frame(prefix + key, label + " · " + audience, "Keep the source app in front. Open the exact message in Orbyn. Closing or collapsing leaves the run alone.",
                  card(audience, '<p class="pc-question">' + question + '</p><b>' + label + '</b><p>' + message + '</p>',
                       button("Collapse", prefix + "collapsed") + link(action, destination, "primary")))
    for prefix, audience in [("", solo), ("crew-", crew)]:
        frame(prefix + "collapsed", "Collapsed · " + audience, "Reopen without sending a second message.",
              link(audience + " · Working", "point-chat-" + prefix + "reply", "pc-button", "chat"))
    frame("recovery", "Recipient unavailable", "If permission changes, hold the draft locally. Never send to a fallback conversation.",
          prompt(True, True, '<p class="pc-warning" role="alert">You no longer have access to #release. Choose another conversation.</p>'))
    frame("recovery-destinations", "Choose another conversation", "Only show eligible destinations. Cancel keeps both picks local.",
          card("Choose a conversation", button(solo, "recovered"), button("Cancel", "recovery")))
    frame("recovered", "Review the new destination", "Keep both snapshots and the question. Wait for an explicit Send.",
          target + second + prompt(multi=True))
    frame("retry", "Delivery interrupted", "Keep the question and selection. Retry the same send once, preserving the original destination and request identity.",
          card(solo, '<p>' + question + '</p><p role="alert">Couldn’t confirm delivery.</p>', link("Open in Orbyn", "chat-live") + button("Try again", "working", True)))
    frame("expiring", "Selection about to expire", "Warn before clearing the local selection. Retain the question.",
          card(solo, '<p>' + question + '</p><p role="status">This selection expires in 1 minute.</p>', button("Retake", "pick") + button("Add to draft", "draft", True)))
    frame("expired", "Selection expired", "Clear the thumbnail and text on expiry. Retake never captures automatically.",
          card("Selection expired", '<p>Choose the area again to include it in your message.</p>', button("Retake", "pick", True)))
