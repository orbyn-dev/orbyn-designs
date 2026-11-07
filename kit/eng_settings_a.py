from eng_settings_lib import *

NEW = []      # (id, title, desc, html)  new sections
REPL = {}     # id -> html            corrected in place
MAP = []      # (request line, frame ids)

def add(id, title, desc, html):
    html = re.sub(r'<h2>[^<]*</h2><p>[^<]*</p>', lambda m: '<h2>' + title + '</h2><p>' + desc + '</p>', html, count=1)
    assert 'id="' + id + '"' in html[:60], id
    NEW.append((id, title, desc, html))

GATE = " Build note: a row the app has no setting for yet is hidden until it does, then appears in its drawn place."

# ---------------------------------------------------------------- General
REPL["s-general"] = frame("s-general", "Settings · General",
 "Startup, notifications and quitting. Thread notifications is one four-way choice, and Quit confirmation says how ⌘Q quits. Open at launch and Send anonymous crash reports have no app setting yet." + GATE,
 "General", "General",
 scope() +
 row("Open at launch", "", sel("The last thread")) +
 row("New threads start in", "", sel("A new worktree")) +
 row("Thread notifications", "When a thread finishes, fails or needs you", seg(["Off", "Notifications", "Sound", "Both"], 3)) +
 row("In-app notifications", "A toast when another thread finishes, fails or needs input", tg(True)) +
 row("Quit confirmation", "How ⌘Q quits the desktop app on macOS. The Quit menu item always quits.", seg(["Quit at once", "Hold ⌘Q", "Press ⌘Q twice"], 0)) +
 row("Send anonymous crash reports", "", tg(False)))

add("s-x-general-lists", "Settings · General: sidebar and lists",
 "How the sidebar groups and orders what you have open, and what a thread’s details card shows. Project grouping has three choices; the two orders have two.",
 frame("s-x-general-lists", "x", "x", "General", "General",
 scope() +
 row("Project grouping", "How projects in the same repository are shown", seg(["Repository", "Repository path", "Separate"], 0)) +
 row("Project order", "", seg(["Last user message", "Created"], 0)) +
 row("Thread order", "", seg(["Last user message", "Created"], 0)) +
 row("Working section", "Fold working threads into a shelf at the top of the sidebar", tg(True)) +
 row("Rows", "Choose what the details card shows. You can also right-click the card.", ghost("8 of 9 on", "down", sm=True)) +
 row("Activity profile", "How often the app refreshes in the background", seg(["Balanced", "Saver", "Performance"], 0))))

add("s-x-general-rows", "Settings · General: thread details rows",
 "The Rows button reads “N of M on” and opens a menu of checkable rows. Checking a row shows it on the thread details card; the same menu opens from a right-click on the card. Each item toggles at once and the menu stays open. The nine rows and their order come from the app. Usage is off by default, so the button reads 8 of 9 on.",
 frame("s-x-general-rows", "x", "x", "General", "General",
 scope() +
 row("Working section", "Fold working threads into a shelf at the top of the sidebar", tg(True)) +
 '<div class="srow" style="position:relative;z-index:3"><div class="lab2"><b>Rows</b><small>Choose what the details card shows. You can also right-click the card.</small></div><span style="position:relative;display:inline-block">' + ghost("8 of 9 on", "down", sm=True) +
 '' + rows_menu(style="position:absolute;right:0;top:34px;") + '</span></div>' +
 row("Activity profile", "How often the app refreshes in the background", seg(["Balanced", "Saver", "Performance"], 0))))

add("s-x-general-background", "Settings · General: background work and confirmations",
 "Intervals say their unit. The three confirmations are separate switches, so a dialog you find noisy can go without removing the others.",
 frame("s-x-general-background", "x", "x", "General", "General",
 scope() +
 row("Git fetch interval", "Background git fetch period", num("5", "minutes")) +
 row("Provider health interval", "How often providers are checked", num("10", "minutes")) +
 row("Check providers for updates", "", tg(True)) +
 row("Keep the computer awake during runs", "Desktop only. The display can still sleep.", tg(True)) +
 row("Base directory", "Where new projects are created", tin("~/Documents/Github", 220, True) + ghost("Choose…", sm=True)) +
 grp("Ask before") +
 row("Unpin confirmation", "", tg(False)) +
 row("Archive confirmation", "", tg(True)) +
 row("Delete confirmation", "", tg(True))))

add("s-x-general-desktop", "Settings · General: desktop app",
 "Three things only the desktop app can do. The command line tool installs from here; Accessibility and Screen Recording are macOS permissions, so the row shows whether macOS has granted them and opens System Settings to change it.",
 frame("s-x-general-desktop", "x", "x", "General", "General",
 scope("Desktop app · applies to this computer") +
 row("Command line tool", "Not installed. Installs orbyn into /usr/local/bin.", btn("Install")) +
 row("Accessibility", "Granted by macOS", pill(I("check") + "Granted") ) +
 row("Screen Recording", "Not granted. Needed to capture the screen for a thread.", pill("Not granted", "amber") + ghost("Open System Settings", sm=True)) +
 banner("macOS asks the first time a thread needs one. Changes in System Settings can need the app to restart.", "info")))

MAP += [("General → Command line tool, Accessibility, Screen Recording", ["s-x-general-desktop"]),
 ("General → Thread notifications", ["s-general"]), ("General → In-app notifications", ["s-general"]),
 ("General → Rows", ["s-x-general-lists", "s-x-general-rows"]), ("General → Working section", ["s-x-general-lists"]),
 ("General → Project grouping", ["s-x-general-lists"]), ("General → Project order", ["s-x-general-lists"]),
 ("General → Thread order", ["s-x-general-lists"]), ("General → Activity profile", ["s-x-general-lists"]),
 ("General → Git fetch interval", ["s-x-general-background"]), ("General → Provider health interval", ["s-x-general-background"]),
 ("General → Keep the computer awake during runs", ["s-x-general-background"]), ("General → Quit confirmation", ["s-general"]),
 ("General → Check providers for updates", ["s-x-general-background"]), ("General → Base directory", ["s-x-general-background"]),
 ("General → Unpin, Archive, Delete confirmation", ["s-x-general-background"])]

# ---------------------------------------------------------------- Appearance
add("s-x-appearance-display", "Settings · Appearance: themes, rendering and motion",
 "Light and dark each pick a preset; the theme editor makes a custom one. Contrast and Font smoothing are rendering options. Effort display changes what the composer shows. Panel animations is a length in milliseconds, and 0 turns the slide off.",
 frame("s-x-appearance-display", "x", "x", "Appearance", "Appearance",
 scope() +
 row("Light theme", "", sel("Orbyn Light", 190) + ghost("Edit theme", sm=True)) +
 row("Dark theme", "", sel("Orbyn Dark", 190) + ghost("Edit theme", sm=True)) +
 row("Contrast", "", seg(["Standard", "Higher"], 0)) +
 row("Font smoothing", "Smooth text on macOS", tg(True)) +
 row("Effort display", "How effort shows in the composer", seg(["Name", "Bars"], 0)) +
 row("Panel animations", "How long the side panel takes to open. 0 turns it off.", num("0", "ms"))))

add("s-x-appearance-sizes", "Settings · Appearance: sizes",
 "Four text sizes, one per surface, each in pixels with its range, its default and a reset. Interface size is applied as page zoom, so 16 is 100%. Changes apply as they are made, and the preview line under each row shows the size.",
 frame("s-x-appearance-sizes", "x", "x", "Appearance", "Appearance",
 scope() +
 row("Interface size", "Sidebar, settings and menus. Applied as page zoom: 16 = 100%.", '<span class="t3" style="font-size:12px">12–22 · default 16</span>' + num("16", "px") + ghost("Reset", sm=True)) +
 row("Chat size", "Messages and tool calls", '<span class="t3" style="font-size:12px">11–22 · default 14</span>' + num("14", "px") + ghost("Reset", sm=True)) +
 row("Code size", "Diffs, code blocks and files", '<span class="t3" style="font-size:12px">10–22 · default 13</span>' + num("13", "px") + ghost("Reset", sm=True)) +
 row("Terminal size", "The terminal drawer", '<span class="t3" style="font-size:12px">8–24 · default 12</span>' + num("12", "px") + ghost("Reset", sm=True)) +
 '<div class="card" style="margin-top:14px;gap:6px"><small class="t3">Preview</small><span style="font-size:14px">The redirect ignores the next parameter.</span><span class="mono t2" style="font-size:12.5px">const next = params.get("next");</span></div>'))

add("s-x-appearance-env", "Settings · Appearance: environment",
 "The Environment group is what other viewers of this computer see: the default theme and the machine icon are published to everyone who connects. Environment identification is how this build marks itself in the sidebar when it is a Dev or Nightly build.",
 frame("s-x-appearance-env", "x", "x", "Appearance", "Appearance",
 scope("Published to every viewer of this computer") +
 row("Default theme", "The theme a viewer starts with", sel("Orbyn Dark", 190)) +
 row("Environment icon", "Shown next to this computer’s name", '<span class="swc" style="width:28px;height:28px;display:grid;place-items:center;background:var(--raise)">' + I("laptop") + '</span>' + ghost("Change", sm=True)) +
 banner("Anyone who opens this computer’s threads from another device sees this theme and icon.", "info") +
 row("Environment identification", "How the sidebar marks a Dev or Nightly build of this environment.", seg(["Artwork", "Version pill", "None"], 0), "")))

TOKS = [("Window", "#f6f6f6"), ("Surface", "#ffffff"), ("Raised", "rgba(0,0,0,.035)"), ("Selected", "rgba(0,0,0,.065)"), ("Line", "rgba(0,0,0,.07)"), ("Line, strong", "rgba(0,0,0,.12)"),
        ("Text 1", "rgba(0,0,0,.92)"), ("Text 2", "rgba(0,0,0,.74)"), ("Text 3", "rgba(0,0,0,.56)"), ("Text 4", "rgba(0,0,0,.44)"), ("Button", "#111111"), ("Button text", "#ffffff"),
        ("Amber", "#c2710a"), ("Amber text", "#9a5705"), ("Green", "#047857"), ("Blue", "#1d4ed8"), ("Red", "#d42a2a")]
def tokens(bad=None):
    cells = ""
    for n, v in TOKS:
        e = bad == n
        cells += '<div class="tkn"><b>' + n + '</b>' + sw(v) + '<span class="tin mono" style="width:132px;' + ('border-color:var(--red);' if e else '') + '">' + ('#9a57' if e else v) + '</span></div>'
    return '<div class="tokg">' + cells + '</div>'

add("s-x-theme-editor", "Settings · Appearance: theme editor",
 "Edit a theme as a file or token by token. Import reads a theme file, Export writes one, and Reset returns to the preset. One row per colour token, with a swatch and its value; changes show live in the app behind this page.",
 frame("s-x-theme-editor", "x", "x", "Appearance", "Theme editor",
 '<div style="display:flex;gap:8px;align-items:center;padding:4px 0 6px">' + sel("Light theme · Orbyn Light", 200) +
 '<span style="margin-left:auto;display:flex;gap:6px">' + ghost("Import…", sm=True) + ghost("Export…", sm=True) + ghost("Reset", sm=True) + '</span></div>' +
 row("Theme file", "", tin("~/Library/Application Support/Orbyn/themes/light.json", 400, True), "margin-bottom:6px") + tokens(),
 back="Appearance"))

add("s-x-theme-editor-error", "Settings · Appearance: theme editor, a bad value or file",
 "A token value that is not a colour is outlined red with the reason under the row, and the previous value stays in use. An import that can’t be read says why and changes nothing.",
 frame("s-x-theme-editor-error", "x", "x", "Appearance", "Theme editor",
 banner("Couldn’t import light.json. Line 14: “Amber text” is not a colour. Nothing changed.", "alert", "err", ghost("Choose another file", sm=True)) +
 tokens("Amber text") +
 '<span style="color:var(--red);font-size:11.5px;padding-top:8px">Amber text: “#9a57” is not a colour. Use #rgb, #rrggbb or rgba().</span>',
 back="Appearance"))

MAP += [("Appearance → Default theme, Environment icon (Environment group)", ["s-x-appearance-env"]),
 ("Appearance → Environment identification", ["s-x-appearance-env"]),
 ("Appearance → Dark theme, Light theme", ["s-x-appearance-display"]),
 ("Appearance → Theme file and every colour token (Theme editor)", ["s-x-theme-editor", "s-x-theme-editor-error"]),
 ("Appearance → Contrast, Font smoothing", ["s-x-appearance-display"]),
 ("Appearance → Interface size, Chat size, Code size, Terminal size", ["s-x-appearance-sizes"]),
 ("Appearance → Effort display", ["s-x-appearance-display"]), ("Appearance → Panel animations", ["s-x-appearance-display"])]

# ---------------------------------------------------------------- Chat
REPL["s-chat"] = frame("s-chat", "Settings · Chat",
 "How the thread reads and how the composer behaves. Chat width is Comfortable, Wide or Full. Send shortcut has three choices. While a turn runs, Enter either queues the message or steers the running turn. Show answers and Default access mode are device settings, not per-project ones. Build note: until diagrams exist the app shows the row as Render maths; the diagrams half is data-gated and appears in this drawn row later (Diagrams is a later phase).",
 "Chat", "Chat",
 scope() +
 row("Chat width", "", seg(["Comfortable", "Wide", "Full"], 0)) +
 row("Send shortcut", "What sends a message", sel("Enter", 250)) +
 row("While a turn runs, Enter", "Steer sends it into the turn that is running.", sel("Queues the message", 190)) +
 row("Render diagrams and maths", "Mermaid and TeX in answers", tg(True)) +
 row("Show answers", "", seg(["By paragraph", "When the turn ends"], 0)) +
 row("Default access mode", "", sel("Supervised")))

add("s-x-chat-steer", "Settings · Chat: while a turn runs, Enter",
 "While a turn runs, Enter either queues the message to send when the turn ends, or steers the running turn by sending the message into it. It is a select with two options; the open menu is shown.",
 frame("s-x-chat-steer", "x", "x", "Chat", "Chat",
 scope() +
 row("Chat width", "", seg(["Comfortable", "Wide", "Full"], 0)) +
 '<div class="srow" style="position:relative;z-index:3"><div class="lab2"><b>While a turn runs, Enter</b><small>Steer sends it into the turn that is running.</small></div><span style="position:relative;display:inline-block">' + sel("Queues the message", 190) +
 '<div class="menu" style="position:absolute;right:0;top:34px;width:230px;box-shadow:0 0 0 1px var(--line2),0 12px 32px rgba(0,0,0,.14);background:var(--main);border-radius:12px;padding:6px;z-index:5">'
 '<div class="nav on" style="height:34px;justify-content:space-between">Queues the message' + I("check") + '</div><div class="nav" style="height:34px">Steers the running turn</div></div></span></div>' +
 row("Render diagrams and maths", "Mermaid and TeX in answers", tg(True))))

add("s-x-chat-shortcut", "Settings · Chat: send shortcut",
 "Send shortcut is a menu of three: Enter; Mod+Enter when the message has several lines (Enter makes a new line then); Mod+Enter always. Mod is ⌘ on a Mac.",
 frame("s-x-chat-shortcut", "x", "x", "Chat", "Chat",
 scope() +
 row("Chat width", "", seg(["Comfortable", "Wide", "Full"], 0)) +
 '<div class="srow" style="position:relative;z-index:3"><div class="lab2"><b>Send shortcut</b><small>What sends a message</small></div><span style="position:relative;display:inline-block">' + sel("Enter", 250) +
 '<div class="menu" style="position:absolute;right:0;top:34px;width:290px;box-shadow:0 0 0 1px var(--line2),0 12px 32px rgba(0,0,0,.14);background:var(--main);border-radius:12px;padding:6px;z-index:5">'
 '<div class="nav on" style="height:34px;justify-content:space-between">Enter' + I("check") + '</div><div class="nav" style="height:34px">⌘ Enter when the message has several lines</div><div class="nav" style="height:34px">⌘ Enter</div></div></span></div>' +
 row("While a turn runs, Enter", "Steer sends it into the turn that is running.", sel("Queues the message", 190)) +
 row("Render diagrams and maths", "Mermaid and TeX in answers", tg(True))))

add("s-x-chat-display", "Settings · Chat: reading and the composer",
 "Timestamps, wrapping, what stays visible above the composer and what opens by itself.",
 frame("s-x-chat-display", "x", "x", "Chat", "Chat",
 row("Timestamp format", "", seg(["System default", "12-hour", "24-hour"], 0)) +
 row("Word wrap", "Wrap long lines in code", tg(True)) +
 row("Keep checkout and branch visible", "In the composer’s context line", tg(True)) +
 row("Show skills in the slash menu", "", tg(True)) +
 row("Float pages agents open", "Float a page over the chat instead of replacing the panel", tg(False)) +
 row("Open Changes after large turns", "Opens the Changes panel by itself", tg(True))))

add("s-x-chat-links", "Settings · Chat: links, idle threads and usage limits",
 "Where links open, and what happens to idle threads and to threads that hit a usage limit. Search engine is the one the Browser panel’s address bar uses for words that are not addresses: DuckDuckGo (default), Google, Bing, Brave, Kagi or Startpage. Idle compaction is a choice of when: on return, before the cache expires, or never.",
 frame("s-x-chat-links", "x", "x", "Chat", "Chat",
 row("Search engine", "For the Browser panel’s address bar", sel("DuckDuckGo", 170)) +
 row("Open links in", "", seg(["System browser", "Browser panel"], 1)) +
 row("Open links from other apps here", "macOS links open in the Browser panel", tg(False)) +
 grp("Idle threads and limits") +
 row("Compact idle threads", "", tg(True)) +
 row("Idle compaction", "When an idle thread is compacted", seg(["On return", "Before cache expiry", "Never"], 0)) +
 row("Snooze until limits reset", "", tg(True)) +
 row("Resume after usage limits", "", tg(True))))

MAP += [("Chat → Timestamp format", ["s-x-chat-display"]), ("Chat → Word wrap", ["s-x-chat-display"]),
 ("Chat → Open Changes after large turns", ["s-x-chat-display"]), ("Chat → Search engine", ["s-x-chat-links"]),
 ("Chat → Open links in", ["s-x-chat-links"]), ("Chat → Float pages agents open", ["s-x-chat-display"]),
 ("Chat → Keep checkout and branch visible", ["s-x-chat-display"]), ("Chat → Show skills in the slash menu", ["s-x-chat-display"]),
 ("Chat → Send shortcut", ["s-chat", "s-x-chat-shortcut"]), ("Chat → Open links from other apps here", ["s-x-chat-links"]),
 ("Chat → Compact idle threads, Idle compaction", ["s-x-chat-links"]), ("Chat → Snooze until limits reset, Resume after usage limits", ["s-x-chat-links"]),
 ("Chat → Render diagrams and maths", ["s-chat"]), ("Chat → While a turn runs, Enter (Queue or Steer)", ["s-chat", "s-x-chat-steer"])]

# ---------------------------------------------------------------- Diffs
add("s-x-diffs-more", "Settings · Diffs & pull requests: links, credits and review guides",
 "Where pull request links open, whether the agent credit line is removed when a pull request merges, and review guides: an agent-written walkthrough of a pull request. The guide’s instructions and model show only while review guides are on.",
 frame("s-x-diffs-more", "x", "x", "Diffs & pull requests", "Diffs & pull requests",
 row("Open pull request links here", "In the Pull requests page, or on the host", seg(["In the app", "On the host"], 0)) +
 row("Remove agent credits on merge", "Strips agent credit lines from the merged commit message", tg(False)) +
 row("Review guides", "An agent writes a walkthrough for each pull request", tg(True)) +
 '<div class="srow" style="align-items:flex-start"><div class="lab2"><b>Guide instructions</b><small>What the guide should cover</small></div>' + tx("Start with what changed and why. Then list the files to read first, and any risk.", 380, 74) + '</div>' +
 row("Guide model", "", sel("Sonnet 5.5 · Medium", 200))))

MAP += [("Diffs → Open pull request links here", ["s-x-diffs-more"]), ("Diffs → Remove agent credits on merge", ["s-x-diffs-more"]),
 ("Diffs → Review guides, Guide instructions, Guide model", ["s-x-diffs-more"])]
