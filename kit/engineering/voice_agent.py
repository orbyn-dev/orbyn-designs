"""Illustrative voice states. No recording, inference or dispatch in the gallery."""


def voice_agent_frames(add, link, face, icon):
    def frame(key, title, note, body, narrow=False):
        add("Voice", "voice-" + key, title, note,
            f'<div class="pc-stage va-stage"><section class="pc-card va-sheet">{body}</section></div>',
            plain=True, narrow=narrow)

    def row(*items):
        return '<div class="va-line">' + ''.join(items) + '</div>'

    def action(label, target):
        return link(label, target, "pc-button")

    def select(label, options, current):
        items = ''.join(f'<option{" selected" if name == current else ""}>{name}</option>' for name in options)
        return f'<label class="va-field">{label}<select>{items}</select></label>'

    settings = (
        '<h3>Smart Dictation</h3><p>Clean up speech before it goes into your draft. You decide when to send.</p>'
        + select("Dictation mode", ("Dictation", "Smart Dictation"), "Smart Dictation")
        + select("Correction level", ("Light", "Balanced", "Advanced"), "Balanced")
        + '<p>Balanced removes filler words and clarifies phrasing.</p>'
        + select("Correction model", ("Use chat model", "Local · Editor", "Atlas Cloud · Editor"), "Atlas Cloud · Editor")
        + '<label class="va-field">Project glossary<input value="Orbyn, OAuth" placeholder="Names separated by commas"></label>'
        + '<label class="va-consent"><input type="checkbox">Allow Atlas Cloud to receive this transcript and glossary for correction.</label>'
        + '<p>Until you allow this, Orbyn keeps the original text.</p>'
        + row(link("Back to chat", "voice-origin-chat"), action("Preview correction", "voice-smart-compare"))
    )
    frame("smart-settings", "Smart Dictation · Settings",
          "Start with Dictation. Balanced is the first Smart Dictation preset. Ask again when the remote connection changes. Preview uses sample text only.",
          settings)
    raw = "um check login in auth.ts maybe OAuth don’t push"
    edited = "Check login in auth.ts. Maybe OAuth. Don’t push."

    prior = "Use the staging environment."

    def composer(text, detail, actions, *, solo=False):
        destination = "Solo" if solo else "Chief of Staff"
        if solo:
            heading = '<b>Atlas · Login investigation</b>'
        elif text:
            heading = row('<b>Smart Dictation</b>', link("Settings", "voice-smart-settings", "", "settings"))
        else:
            heading = row('<b>Atlas · Login investigation</b>', link("Settings", "voice-smart-settings", "", "settings"))
        message = f"{prior} {text}".strip()
        return (heading
                + detail + f'<textarea rows="3" aria-label="Message">{message}</textarea>'
                + row(*actions) + '<div class="va-tools"><button aria-label="Add attachment">'
                + icon("plus") + f'</button><small>{destination}</small><button aria-label="Dictate">'
                + '<svg class="ico" viewBox="0 0 24 24" aria-hidden="true"><rect x="9" y="3" width="6" height="12" rx="3"/>'
                + '<path d="M5 11a7 7 0 0 0 14 0M12 18v3"/></svg></button>'
                + '<button class="primary" aria-label="Send">' + icon("send") + '</button></div>')

    original = f'<div class="va-note"><small>Original</small><p>{raw}</p></div>'
    undo = action("Undo correction", "voice-smart-original")
    discard = link("Discard", "voice-origin-chat")
    frame("origin-chat", "Login investigation · Chat composer",
          "Discard removes only dictated text. Use dictation returns to this same composer. Only the chat picker changes the conversation model.",
          composer("", "", [select("Chat model", ("Atlas Mini", "Atlas Pro"), "Atlas Mini")]))
    frame("smart-pending", "Smart Dictation · Correcting",
          "Show the raw text immediately. Stop correction keeps it and ignores late suggestions.",
          composer(raw, '<p role="status">Correcting draft…</p>',
                   [action("Stop correction", "voice-smart-original"), discard]))
    frame("smart-review", "Smart Dictation · Editable draft",
          "Only replace the dictated span. Preserve existing text and attachments. Send stays a separate action.",
          composer(edited, "", [action("Compare", "voice-smart-compare"), undo, discard]))
    frame("smart-compare", "Smart Dictation · Compare",
          "Keep the original visible beside the editable correction. Undo restores only the dictated span.",
          composer(edited, original, [action("Hide original", "voice-smart-review"), undo, discard]), True)
    frame("smart-original", "Smart Dictation · Original restored",
          "Keep the original editable. A new recording starts a separate correction.",
          composer(raw, '<p role="status">Original restored.</p>', [discard]))
    frame("smart-conflict", "Smart Dictation · Draft changed",
          "Never overwrite newer edits. Offer the suggestion separately in the original chat only.",
          composer("Check login on staging. Don’t push.",
                   f'<div class="va-note"><small>Draft changed · Suggestion</small><p>{edited}</p></div>',
                   ['<button class="pc-button">Copy suggestion</button>', '<button>Dismiss</button>']), True)
    frame("smart-unavailable", "Smart Dictation · Original retained",
          "Ignore late results after three seconds. Keep the text available to edit or discard.",
          composer(raw, '<p role="status">Correction timed out. Your original text is here.</p>',
                   [action("Try again", "voice-smart-review"), discard]))
    model = row('<small>Using Atlas Mini from this chat</small>', link("Change model in chat", "voice-origin-chat"))
    end = action("End call", "voice-origin-chat")
    draft = action("Use dictation", "voice-origin-chat")

    def call(status, detail, controls, bound=True):
        return ('<div class="va-call"><small>Atlas · Login investigation</small>'
                + face("chief", "working" if bound else "", 68, halo=bound)
                + f'<h3 role="status">{status}</h3></div>' + (model if bound else "")
                + '<div class="va-note">' + detail + '</div>' + row(*controls))

    frame("chief-call", "Voice Agent · Chief chat",
          "Use the current chat’s provider and model. A change takes effect on the next turn. No voice model picker.",
          call("Listening", '<small>You</small><p>Check the login failure. Don’t push.</p>',
               ['<button class="pc-button">Mute</button>', link("Switch voice", "overhaul-voice-duplex"), end]))
    frame("chief-handoff", "Voice Agent · Running",
          "Display the accepted request and run destination. Interrupt stops speech only. Ending the call leaves accepted work running.",
          call("Speaking", '<small>Chief of Staff · Running</small><p>Check the login failure. Don’t push.</p>'
               + link("View run", "crew-activity"), ['<button>Mute</button>', action("Interrupt", "voice-chief-call"), end]), True)
    frame("chief-paused", "Voice Agent · Chat changed",
          "Pause capture on navigation. Start fresh in the selected chat after confirmation. Drop the previous conversation context.",
          call("Call paused", '<p>You switched chats. Resume to start a new conversation here.</p>',
               [end, link("Resume in this chat", "voice-chief-call", "primary")], False), True)
    frame("chief-unavailable", "Voice Agent · Model unavailable",
          "Never switch providers automatically. Use the chat picker to choose a compatible model.",
          call("Call unavailable", '<p>The model selected in chat can’t take this call.</p>'
               + link("Change model in chat", "voice-origin-chat"), [draft, action("Retry", "voice-chief-call")], False))
    frame("chief-missing", "Voice Agent · No Chief chat",
          "Keep the microphone off. Offer an explicit destination without sending the existing draft.",
          call("Choose a Chief of Staff chat", '<p>This chat is in Solo mode. You can still dictate a draft here.</p>',
               [action("Use dictation", "voice-origin-solo"), link("Choose chat", "voice-chief-select", "primary")], False), True)
    frame("origin-solo", "Login investigation · Solo composer",
          "Keep the Solo draft in the originating chat. Dictation never requires a Chief.",
          composer("", "", [], solo=True), True)
    frame("chief-select", "Voice Agent · Choose chat",
          "Only show eligible Chief chats. Confirm the selected destination before capture resumes.",
          '<h3>Choose a Chief of Staff chat</h3>'
          + row(link("Atlas · Login investigation (Team)", "voice-chief-paused"), action("Cancel", "voice-origin-solo")))
