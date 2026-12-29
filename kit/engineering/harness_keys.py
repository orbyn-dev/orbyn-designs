"""Orbyn Harness provider credentials and explicit legacy migration (#6007)."""


def harness_frames(add, link, settings_sidebar):
    for narrow in (False, True):
        suffix = "-narrow" if narrow else ""

        def visit(label, target, style=""):
            return link(label, "harness-" + target + suffix, style)

        def screen(key, title, note, content):
            sidebar = "" if narrow else settings_sidebar(active="preferences-access")
            add("Providers", "harness-" + key + suffix, title + (" · 320 px" if narrow else ""), note,
                sidebar + '<div class="workarea"><div class="scroll"><div class="hk">'
                '<small>Settings / Orbyn Harness</small><h3>Connected API providers</h3>'
                + content + '</div></div></div>', narrow=narrow)

        def card(name, model, count, state, action="", tone="", extra="", target=""):
            def control(label, route="", style=""):
                accessible = f"{label} {name}" if label in ("Edit", "Delete provider") else f"{label} for {name}"
                if route:
                    return visit(label, route, style).replace("<a ", f'<a aria-label="{accessible}" ', 1)
                return f'<button class="{style}" aria-label="{accessible}">{label}</button>'

            targets = {"Connected": "manage", "Key saved": "manage", "Endpoint changed": "destination"}
            edit = control("Edit", targets.get(state, "editor") if name == "Atlas" else "")
            delete = control("Delete provider", "delete" if name == "Atlas" else "", "bad")
            primary = control(action, target, "primary" if target in ("editor", "destination") else "") if action else ""
            details = extra or ('<details><summary>Details</summary><small>OpenAI Chat Completions</small>'
                                f'<code>https://{name.lower()}.example/v1/chat/completions</code></details>')
            models = "model" if count == 1 else "models"
            return (
                f'<article><header><b>{name}</b><span class="grow"></span>{edit}'
                f'<details class="hk-menu"><summary aria-label="More actions for {name}">•••</summary>'
                f'{delete}</details></header>'
                f'<small>Default · {model} · {count} {models}</small>'
                f'<footer><span class="{tone}" role="status">{state}</span>{primary}</footer>'
                + details.replace("<summary>", f'<summary aria-label="Details for {name}">', 1) + '</article>'
            )

        destination = '<small>OpenAI Chat Completions · Bearer token</small><code>https://atlas.example/v1/chat/completions</code>'
        screen("keys", "API provider keys", "Show one next step. Enter key opens the editor without requesting Keychain access. Delete provider requires confirmation.",
               card("Atlas", "atlas-text", 2, "Key needed", "Enter key", target="editor")
               + card("Cedar", "cedar-mini", 1, "No saved key", "Add API key")
               + card("River", "river-pro", 3, "Key saved", "Test connection")
               + card("Local", "local-chat", 1, "No key required",
                      extra='<details><summary>Details</summary><small>Ollama</small><code>http://localhost:11434/api/chat</code></details>'))
        screen("recovery", "Recover a provider", "Retry only reads local storage. A changed destination requires a fresh key. Keep the last usable settings on failure.",
               card("Atlas", "atlas-text", 2, "Endpoint changed", "Review destination", "wait", target="destination")
               + card("Cedar", "cedar-mini", 1, "Key rejected", "Replace key", "bad")
               + card("River", "river-pro", 3, "Can’t read auth.json. Restore private access and retry.", "Retry", "bad")
               + card("Juniper", "juniper-text", 1, "Damaged auth.json. Restore a valid copy and retry.", "Retry", "bad"))
        notice = '<small>Saved as plain text in this profile’s auth.json. Anyone who can read the file can copy the key.</small>'
        screen("editor", "Enter an API key", "Legacy editor. Focus the empty key field. Omit import when the destination changes. Save validates local storage without sending a test request.",
               '<article><b>Edit Atlas</b><p>Default · atlas-text · 2 models</p>' + destination
               + '<label>API key<input type="password" readonly placeholder="Paste API key" autocomplete="off"></label>'
               + visit("Import from Keychain", "import") + notice
               + '<footer>' + visit("Cancel", "keys") + '<button disabled class="primary">Save key</button></footer></article>')
        screen("import", "Import a key", "Only confirmation may open Keychain. On denial keep the draft and offer Enter key. Verify the local copy before switching.",
               '<article><b>Import the Atlas key from Keychain?</b><p>Orbyn may ask for access. Importing won’t delete anything from Keychain.</p>'
               + destination + notice + '<footer>' + visit("Cancel", "editor") + visit("Import key", "saved", "primary")
               + '</footer></article>')
        screen("destination", "Review the new destination", "Compare both routes before entering a fresh key. Do not offer import or reuse a key from the previous endpoint.",
               '<article><b>Edit Atlas</b><p>Previous destination</p>' + destination
               + '<p>New destination</p>' + destination.replace("atlas.example", "new.atlas.example")
               + '<label>New API key<input type="password" readonly placeholder="Paste API key" autocomplete="off"></label>'
               '<p>Saving resets verification for both models.</p>' + notice
               + '<footer>' + visit("Cancel", "recovery") + '<button disabled class="primary">Save changes</button></footer></article>')
        screen("saved", "Imported key", "Verify the local write before showing success. Testing is optional. Removing the original is a separate decision.",
               card("Atlas", "atlas-text", 2, "Key saved", "Test connection", target="details",
                    extra='<details open><summary>Details</summary>' + destination
                    + '<p>A copy may remain in Keychain.</p>' + visit("Remove Keychain copy", "remove", "bad") + '</details>'))
        screen("details", "Provider details", "Example after a manual test. Model results belong to the selected route and key. Separate tool support from connection status.",
               card("Atlas", "atlas-text", 2, "Connected", tone="good",
                    extra='<details open><summary>Details</summary>' + destination
                    + '<p><b>atlas-text</b><br>Text passed · Tools unsupported</p>'
                    '<p><b>atlas-code</b><br>Text passed · Tools passed</p>'
                    '<label>Test model <select><option>atlas-code</option><option>atlas-text</option></select></label><footer><button>Test text</button><button>Test coding tools</button></footer>'
                    '<p>Local key saved. A copy may remain in Keychain.</p>' + visit("Remove Keychain copy", "remove", "bad")
                    + '</details>'))
        screen("manage", "Edit a saved key", "Never reveal the stored value. Replace key opens an empty field with the destination and storage notice. Removal requires confirmation.",
               '<article><b>Edit Atlas</b><p>Default · atlas-text · 2 models</p>' + destination
               + '<p>Key saved in this profile</p><footer><button>Replace key</button>'
               + visit("Remove key", "revoke", "bad") + '</footer>' + visit("Cancel", "details") + '</article>')
        screen("revoke", "Remove the local key", "Keep models and endpoint. Removing a key must never reactivate an earlier Keychain binding.",
               '<article><b>Remove the local Atlas key?</b><p>Runs using Atlas will need a new key. '
               'Your models and settings will stay saved.</p><footer>' + visit("Cancel", "manage")
               + '<button class="bad">Remove key</button></footer></article>')
        screen("failure", "Import failed", "Retain the model, settings and typed draft in memory. Cancel or Enter key never retries Keychain automatically.",
               '<article><b>Edit Atlas</b><p>Default · atlas-text · 2 models</p>' + destination
               + '<p role="alert" class="bad">Keychain access was denied. No changes were saved.</p>'
               '<footer>' + visit("Cancel", "keys") + visit("Enter key", "editor", "primary") + '</footer></article>')
        screen("delete", "Delete a provider", "Opened from More actions. Cancel returns focus to the trigger. A failed delete preserves settings and reports the reason.",
               '<article><b>Delete Atlas?</b><p>This removes the saved local key and both model settings. '
               'Runs that use Atlas will need another provider. A copy may remain in Keychain.</p>'
               '<footer>' + visit("Cancel", "details") + '<button class="bad">Delete provider</button></footer></article>')
        screen("remove", "Remove the old copy", "Confirm only the legacy copy. Cancel leaves both copies intact. On failure keep the local key active and offer another removal attempt.",
               '<article><b>Remove the Atlas key from Keychain?</b>'
               '<p>Orbyn will keep using the local key in this profile. Other apps using the Keychain copy may lose access.</p>'
               '<footer>' + visit("Cancel", "details") + '<button class="bad">Remove Keychain copy</button></footer></article>')
