from eng_settings_a import *

# ---------------------------------------------------------------- Keybindings
KROWS = [("New thread", "Anywhere", kc("⌘", "N")), ("Command palette", "Anywhere", kc("⌘", "K")),
 ("Toggle side panel", "Anywhere", kc("⌘", "⇧", "B")), ("Toggle terminal", "Anywhere", kc("⌃", "`")),
 ("Allow the waiting command", "A command is waiting", kc("⌘", "↵")), ("Next thread that needs you", "Anywhere", kc("⌥", "↓")),
 ("Find in thread", "A thread is open", kc("⌘", "F"))]
KC = "minmax(0,1fr) 190px 150px 40px"

def ktable(extra=""):
    h = tr(KC, ["Action", "When", "Shortcut", ""], h=True)
    rows = "".join(tr(KC, [a, '<span class="t3">' + w + '</span>', k, '<span class="t3">' + I("edit") + '</span>']) for a, w, k in KROWS)
    return '<div class="tbl">' + h + rows + extra + '</div>'

add("s-x-keys-when", "Settings · Keybindings: when, clashes and the config file",
 "The When column says where a shortcut works, so the same keys can do different things in different places. A clash is flagged on both rows before it saves. The config path opens the file Keybindings is stored in. Reserved keys belong to macOS and can’t be reassigned.",
 frame("s-x-keys-when", "x", "x", "Keybindings", "Keybindings",
 '<div class="search" style="margin:4px 0 8px">' + I("search") + 'Find a shortcut</div>' +
 banner("Archive thread and Delete thread both use ⌘⌫ when a thread is open. Change one before saving.", "alert", "warn", ghost("Show both", sm=True)) +
 ktable(tr(KC, ["Archive thread", '<span class="t3">A thread is open</span>', '<span class="kc" style="box-shadow:inset 0 0 0 1px var(--amber-line);color:var(--amber-text)">⌘ ⌫</span>', '<span class="t3">' + I("edit") + '</span>']) +
        tr(KC, ["Delete thread", '<span class="t3">A thread is open</span>', '<span class="kc" style="box-shadow:inset 0 0 0 1px var(--amber-line);color:var(--amber-text)">⌘ ⌫</span>', '<span class="t3">' + I("edit") + '</span>'])) +
 '<div style="display:flex;gap:10px;align-items:center;padding-top:12px"><span class="t3" style="font-size:12px;display:inline-flex;gap:6px;align-items:center">' + I("lock") + '⌘Q, ⌘H and ⌘Tab are reserved by macOS and can’t be assigned.</span></div>' +
 '<div style="display:flex;gap:10px;align-items:center;padding-top:8px"><span class="t3" style="font-size:12px">Stored in</span>' + tin("~/Library/Application Support/Orbyn/keybindings.json", 410, True) + ghost("Open file", sm=True) + '</div>', gap=0))

add("s-x-keys-issues", "Settings · Keybindings: problems in the config file",
 "When keybindings.json has problems the page lists each one by line, keeps every shortcut that is valid and says what it skipped. Fixing the file clears the banner by itself.",
 frame("s-x-keys-issues", "x", "x", "Keybindings", "Keybindings",
 banner("2 problems in keybindings.json. The other shortcuts still work.", "alert", "err", ghost("Open file", sm=True)) +
 '<div class="card" style="gap:6px;margin-bottom:10px"><div class="kv"><span>Line 14</span><b>Unknown action “thread.nuke”. Skipped.</b></div><div class="kv"><span>Line 31</span><b>“⌘Q” is reserved by macOS. Skipped.</b></div></div>' +
 ktable() +
 '<div style="display:flex;gap:10px;align-items:center;padding-top:12px"><span class="t3" style="font-size:12px">Stored in</span>' + tin("~/Library/Application Support/Orbyn/keybindings.json", 410, True) + '</div>'))

MAP += [("Keybindings → When column, issues and conflict banners, config path, reserved-key note", ["s-x-keys-when", "s-x-keys-issues"])]

# ---------------------------------------------------------------- Providers
def prow(init, name, sub, ver, state, use):
    return tr("28px minmax(0,1fr) 90px 130px 60px 56px", ['<span class="pl" style="background:var(--sel);color:var(--t1)">' + init + '</span>',
        '<b style="font-weight:500">' + name + '</b><br><span class="t3" style="font-size:12px">' + sub + '</span>',
        '<span class="t3">' + ver + '</span>', state, ghost("Edit", sm=True), tg(use)])

PHEAD = tr("28px minmax(0,1fr) 90px 130px 60px 56px", ["", "Provider", "Version", "Status", "", "In use"], h=True)

REPL["s-providers"] = frame("s-providers", "Settings · Providers",
 "Every agent installation, signed in or not. A row opens its detail; Edit opens the instance editor. In use is the per-project switch for an instance and the only one: instances have no enabled or disabled setting of their own. Check again re-reads every version and sign-in. Agent history import, Native sessions and the ACP registry are their own groups below.",
 "Providers", "Providers",
 '<div class="tbl">' + PHEAD +
 prow("C", "Claude Code", "Personal · sam@example.com", "2.1.318", pill(I("check") + "Ready"), True) +
 prow("C", "Claude Code", "Work · sam@acme.com", "2.1.318", pill("Limit 86%", "amber"), True) +
 prow("X", "Codex", "Not signed in", "0.98", '<span class="mono t2" style="font-size:11.5px">codex login</span>', False) +
 prow("G", "Gemini CLI", "via ACP", "0.31", pill("Update 0.33"), False) + '</div>' +
 '<div style="display:flex;gap:6px;padding-top:12px">' + ghost("Add provider", "plus") + ghost("Check again", "refresh") + '</div>' +
 row("Agent history import", "Bring in sessions you ran in Claude Code or Codex outside Orbyn", ghost("Import…", sm=True), "margin-top:8px") +
 row("Native sessions", "Provider sessions this computer keeps", ghost("Review 18", sm=True)) +
 row("ACP registry", "Add other agents that speak ACP", ghost("Browse", sm=True)),
 acts="")

DSEC = lambda lab, ctl: '<div class="srow"><div class="lab2"><b>' + lab[0] + '</b>' + ('<small>' + lab[1] + '</small>' if lab[1] else '') + '</div>' + ctl + '</div>'
def pdetail(models_html, ver_ctl, login_row, extra=""):
    return (banner("", "info") if False else "") + extra + \
      row("Version", "2.1.318", ver_ctl) + login_row + \
      row("Location", "", tin("/opt/homebrew/bin/claude", 250, True) + ghost("Show", sm=True)) + \
      grp("Models") + models_html + \
      '<div style="display:flex;gap:6px;padding:10px 0 0">' + ghost("Add custom model", "plus", sm=True) + '</div>' + \
      row("Send feedback", "About this provider in Orbyn", ghost("Open", sm=True), "margin-top:12px") + \
      row("Remove", "Removes this instance from Orbyn. Its sign-in and sessions stay with the CLI.", redlink("Remove…"))

def _model_row(m, c, on, pos=None):
    if not c:
        return '<div class="srow" style="min-height:40px;padding:4px 0"><div class="lab2"><b>' + m + '</b></div>' + tg(on) + '</div>'
    first, last = pos == "first", pos == "last"
    arrows = ghost("", "up", sm=True, style="padding:0 6px" + (";opacity:.4" if first else "")) + ghost("", "down", sm=True, style="padding:0 6px" + (";opacity:.4" if last else ""))
    return ('<div class="srow" style="min-height:40px;padding:4px 0"><div class="lab2"><b>' + m + '</b></div>' + pill("Custom") +
            '<span style="display:inline-flex;gap:2px;margin-left:8px">' + arrows + '</span>' +
            '<span style="margin-left:10px">' + redlink("Remove") + '</span><span style="margin-left:14px;display:inline-flex">' + tg(on) + '</span></div>')
MODELS = ''.join(_model_row(m, c, on, pos) for m, c, on, pos in [("Opus 5.5", False, True, None), ("Sonnet 5.5", False, True, None), ("Haiku 5.5", False, False, None), ("sonnet-5-5-1m", True, True, "first"), ("haiku-5-5-fast", True, False, "last")])

add("s-x-provider-detail", "Settings · Providers: one provider",
 "A drill-in page inside Settings, opened by clicking a provider row; the back link returns to the list. It shows the version with Update, the login, where the binary is, the models (built-in and custom, each on or off; a custom model has move-up and move-down arrows, disabled at the ends, and a red Remove that is always visible), Send feedback, and Remove at the end in red.",
 frame("s-x-provider-detail", "x", "x", "Providers", "Claude Code · Personal",
 pdetail(MODELS, ghost("Check for update", sm=True), row("Login", "Signed in as sam@example.com", ghost("Sign out", sm=True))),
 back="Providers", acts=ghost("Edit", "edit", sm=True)))

add("s-x-provider-detail-update", "Settings · Providers: one provider, update available and not signed in",
 "With an update the version row says so and offers Update; not signed in shows the command to run and Check again. Models are listed only after sign-in.",
 frame("s-x-provider-detail-update", "x", "x", "Providers", "Gemini CLI · via ACP",
 row("Version", "0.31 · 0.33 is available", btn("Update to 0.33")) +
 row("Login", "Not signed in", '<span class="mono t2" style="font-size:11.5px">gemini auth login</span>' + ghost("Copy", "copy", sm=True) + ghost("Check again", sm=True)) +
 row("Location", "", tin("/opt/homebrew/bin/gemini", 250, True) + ghost("Show", sm=True)) +
 grp("Models") +
 '<div class="card" style="gap:4px"><span class="t3" style="font-size:12.5px">Sign in to see the models this account can use.</span></div>' +
 row("Send feedback", "About this provider in Orbyn", ghost("Open", sm=True), "margin-top:12px") +
 row("Remove", "Removes this instance from Orbyn. Its sign-in and sessions stay with the CLI.", redlink("Remove…")),
 back="Providers"))

add("s-x-provider-states", "Settings · Providers: loading, empty, error and offline",
 "The list and a provider’s detail each have all four. Offline is this device having no network; a binary that won’t run is named, and Check again is always there.",
 states_section("s-x-provider-states", "x", "x", [
 ("Providers · loading", '<div class="tbl">' + ''.join(tr("28px minmax(0,1fr)", ['<span class="skel" style="width:24px;height:24px;display:block"></span>', '<span class="skel" style="width:' + w + '%;display:block"></span>']) for w in ("55", "70", "45")) + '</div>'),
 ("Providers · empty", '<div class="empty" style="align-items:flex-start"><h4>No providers yet</h4><p>Add an agent installation to start threads.</p><span style="display:flex;gap:6px">' + btn("Add provider", "plus") + ghost("ACP registry") + '</span></div>'),
 ("Provider · can’t run", banner("Couldn’t run /opt/homebrew/bin/claude. The file is missing or not executable.", "alert", "err", ghost("Check again", sm=True))),
 ("Providers · offline", banner("You’re offline. Versions and sign-ins are from the last check at 09:12.", "cloudoff", "", ghost("Check again", sm=True)) +
   tr("28px minmax(0,1fr) 90px", ['<span class="pl" style="background:var(--sel);color:var(--t1)">C</span>', 'Claude Code · Personal', '<span class="t3">2.1.318</span>']))]))

def fld(label, value, ph=False, mono=False, hint="", w=None, err=False):
    cls = "fld error" if err else "fld"
    st = ' style="width:' + str(w) + 'px"' if w else ''
    h = '<small class="' + ('err' if err else 'hint') + '">' + hint + '</small>' if hint else ''
    return '<div class="' + cls + '"' + st + '><label>' + label + '</label><div class="inp"><span class="' + ('ph' if ph else 'v') + (' mono' if mono else '') + '">' + value + '</span></div>' + h + '</div>'

def swatches(on=1):
    cols = ["#ef4444", "#f59e0b", "#16a34a", "#3b82f6", "#a855f7", "#64748b"]
    return '<div style="display:flex;gap:8px">' + ''.join('<span class="swc" style="width:24px;height:24px;border-radius:50%;background:' + c + ('; box-shadow:0 0 0 2px var(--main),0 0 0 4px var(--t1)' if i == on else '') + '"></span>' for i, c in enumerate(cols)) + '</div>'

BASE_PROV = (lambda: REPL["s-providers"].split('</section>')[0])

def prov_scrim_frame(id, scrim):
    f = REPL["s-providers"]
    f = re.sub(r'<section id="s-providers"><h2>[^<]*</h2><p>[^<]*</p>', '<section id="' + id + '"><h2>x</h2><p>x</p>', f, count=1)
    return f.replace(TAIL_END, '<div class="scrim">' + scrim + '</div>' + TAIL_END)

add("s-x-instance-editor", "Settings · Providers: edit an instance",
 "Edit on a provider row opens this dialog over the list. Display name and colour tell instances of the same provider apart; Binary path points at the executable and is checked as you type; Auto-compact window is the instance’s own. Colour is the swatch row only, with no custom picker. Auto-compact window is a token count from 100,000 to 1,000,000 (Claude only; it is hidden for other engines); empty uses Claude’s default, it does not turn compaction off. Claude is a native provider, so it has no Arguments field; Arguments is shown only for providers that run as a command (see the Gemini CLI frame). Save is disabled until something changes.",
 prov_scrim_frame("s-x-instance-editor", dlg(480, "Edit Claude Code · Personal",
  '<div style="display:flex;flex-direction:column;gap:12px">' + fld("Display name", "Personal") +
  '<div class="fld"><label>Colour</label>' + swatches(3) + '</div>' +
  fld("Binary path", "/opt/homebrew/bin/claude", mono=True, hint="Found. Version 2.1.318.") +
  fld("Auto-compact window", "Default", ph=True, hint="100,000 to 1,000,000 tokens. Empty uses Claude’s default.") + '</div>',
  ghost("Cancel") + btn("Save", dis=True))))

add("s-x-instance-editor-args", "Settings · Providers: edit an instance that runs as a command",
 "Providers that run as a command (Gemini CLI here) have an Arguments field, added after the command every time. They have no Auto-compact window: that field is Claude only. Claude and the other native providers have no Arguments field.",
 prov_scrim_frame("s-x-instance-editor-args", dlg(480, "Edit Gemini CLI · Work",
  '<div style="display:flex;flex-direction:column;gap:12px">' + fld("Display name", "Work") +
  '<div class="fld"><label>Colour</label>' + swatches(1) + '</div>' +
  fld("Binary path", "/opt/homebrew/bin/gemini", mono=True, hint="Found. Version 0.31.") +
  fld("Arguments", "--sandbox", mono=True, hint="Added after the command every time.") + '</div>',
  ghost("Cancel") + btn("Save", dis=True))))

add("s-x-instance-editor-error", "Settings · Providers: edit an instance, path not found",
 "A path that doesn’t run is outlined red with the reason under it, and Save stays disabled. Cancel has focus when the dialog opens.",
 prov_scrim_frame("s-x-instance-editor-error", dlg(480, "Edit Claude Code · Personal",
  '<div style="display:flex;flex-direction:column;gap:12px">' + fld("Display name", "Personal") +
  fld("Binary path", "/opt/homebrew/bin/claud", mono=True, hint="No file at this path.", err=True) + '</div>',
  ghost("Cancel", style="outline:2px solid var(--t1);outline-offset:2px") + btn("Save", dis=True))))

add("s-x-provider-add", "Settings · Providers: add a provider",
 "Add provider lists what Orbyn found on this computer and the ACP registry underneath. Choosing one opens the instance editor with its path filled in.",
 prov_scrim_frame("s-x-provider-add", dlg(480, "Add a provider",
  '<div style="display:flex;flex-direction:column;gap:8px">' +
  '<div class="choice on"><span class="radio on" style="margin-top:3px"></span><div><b>Claude Code</b><small>Found at /opt/homebrew/bin/claude · 2.1.318</small></div></div>' +
  '<div class="choice"><span class="radio" style="margin-top:3px"></span><div><b>Codex</b><small>Found at /opt/homebrew/bin/codex · 0.98</small></div></div>' +
  '<div class="choice"><span class="radio" style="margin-top:3px"></span><div><b>Another agent from the ACP registry</b><small>Opens the registry</small></div></div></div>',
  ghost("Cancel") + btn("Continue"))))

add("s-x-history-import", "Settings · Providers: agent history import",
 "Finds sessions Claude Code and Codex kept on this computer from before Orbyn and imports the ones you choose as threads. Nothing is changed in the provider’s own history.",
 frame("s-x-history-import", "x", "x", "Providers", "Agent history import",
 '<div style="display:flex;align-items:center;gap:8px;padding:4px 0 10px"><span class="t3" style="font-size:12.5px">Found 42 sessions in 6 projects</span><span style="margin-left:auto;display:flex;gap:6px">' + ghost("Select all", sm=True) + ghost("Scan again", sm=True) + '</span></div>' +
 '<div class="tbl">' + tr("24px minmax(0,1fr) 150px 110px", ["", "Session", "Project", "Last used"], h=True) +
 ''.join(tr("24px minmax(0,1fr) 150px 110px", ['<span class="chk' + (' on' if on else '') + '"></span>' if False else (I("check") if on else '<span style="display:inline-block;width:14px;height:14px;border-radius:4px;box-shadow:inset 0 0 0 1.5px var(--line2)"></span>'), t, '<span class="t3">' + pj + '</span>', '<span class="t3">' + d + '</span>']) for on, t, pj, d in [
  (True, "Fix login redirect", "orbyn-engineering", "6 Nov"), (True, "Sync conflict on rename", "orbyn-engine", "5 Nov"), (False, "Try the calendar feed token", "orbyn-planner", "2 Nov"), (True, "Why is CI slow?", "orbyn-engineering", "28 Oct")]) + '</div>' +
 '<div style="display:flex;gap:6px;justify-content:flex-end;padding-top:12px">' + btn("Import 3 sessions") + '</div>',
 back="Providers"))

ACP = [("Gemini CLI", "Google", "Installed"), ("Goose", "Block", ""), ("OpenCode", "SST", ""), ("Qwen Code", "Alibaba", "")]
def acp_rows():
    return '<div class="tbl">' + ''.join(tr("28px minmax(0,1fr) 110px", ['<span class="pl" style="background:var(--sel);color:var(--t1)">' + n[0] + '</span>', '<b style="font-weight:500">' + n + '</b><br><span class="t3" style="font-size:12px">' + by + '</span>', (pill(I("check") + "Installed") if st else btn("Add"))]) for n, by, st in ACP) + '</div>'

add("s-x-acp-registry", "Settings · Providers: ACP registry",
 "A list of agents that speak the Agent Client Protocol. Add puts one in Providers as an instance you can edit and sign in to.",
 frame("s-x-acp-registry", "x", "x", "Providers", "ACP registry",
 '<div class="search" style="margin:4px 0 8px">' + I("search") + 'Find an agent</div>' + acp_rows(), back="Providers", acts=ghost("Refresh", "refresh", sm=True)))

add("s-x-acp-states", "Settings · Providers: ACP registry, loading, empty, error and offline",
 "The registry is fetched, so it has all four states. Offline keeps the last list it loaded and says when.",
 states_section("s-x-acp-states", "x", "x", [
 ("ACP registry · loading", skel(55, 70, 45, 62)),
 ("ACP registry · no match", '<div class="search" style="margin:4px 0 8px">' + I("search") + 'goos</div><div class="empty" style="align-items:flex-start"><h4>No agent matches “goos”</h4><p>Check the spelling or clear the search.</p></div>'),
 ("ACP registry · couldn’t load", banner("Couldn’t load the registry. The server answered with an error.", "alert", "err", ghost("Retry", "refresh", sm=True))),
 ("ACP registry · offline", banner("You’re offline. Showing the list from 09:12.", "cloudoff") + acp_rows())]))

MAP += [("Providers → Check again", ["s-providers"]), ("Providers → Providers in use toggles", ["s-providers"]), ("Providers → Add provider dialog", ["s-x-provider-add"]),
 ("Providers → per-provider detail (version, login, location, models, update, feedback, remove, custom models)", ["s-x-provider-detail", "s-x-provider-detail-update", "s-x-provider-states"]),
 ("Providers → instance editor (display name, colour, binary path, auto-compact window, arguments)", ["s-x-instance-editor", "s-x-instance-editor-args", "s-x-instance-editor-error"]),
 ("Providers → Agent history import", ["s-providers", "s-x-history-import"]), ("Providers → Native sessions", ["s-providers"]), ("Providers → ACP registry panel", ["s-x-acp-registry", "s-x-acp-states"])]

# ---------------------------------------------------------------- Threads
add("s-x-threads-settle", "Settings · Threads: settling, the browser and updates",
 "Settling files a quiet thread away automatically. Each rule is its own switch; a thread with an open pull request can be kept out of it. Let agents use the browser decides whether an agent may drive the Browser panel. Continue threads after an update resumes work an update interrupted.",
 frame("s-x-threads-settle", "x", "x", "Threads", "Threads",
 scopebar() +
 row("Settle idle threads", "Move a thread out of the way after it has been idle", tg(True)) +
 row("Settle on merge", "When its pull request merges", tg(True)) +
 row("Keep threads with open pull requests", "Never settle a thread whose pull request is still open", tg(True)) +
 row("Let agents use the browser", "Agents can open pages and click in the Browser panel", tg(False)) +
 row("Continue threads after an update", "Resume threads the update interrupted", tg(True))))

add("s-x-threads-titles", "Settings · Threads: titles and snooze presets",
 "Title instructions and Title model control how a new thread is named. Snooze presets are the choices in the Snooze menu: each can be removed, and Add takes a name and a number of minutes.",
 frame("s-x-threads-titles", "x", "x", "Threads", "Threads",
 scopebar() +
 '<div class="srow" style="align-items:flex-start"><div class="lab2"><b>Title instructions</b><small>How a thread’s name is written</small></div>' + tx("A short noun phrase, no trailing full stop, under six words.", 380, 60) + '</div>' +
 row("Title model", "", sel("Haiku 5.5", 170)) +
 grp("Snooze presets") +
 ''.join('<div class="srow" style="min-height:42px;padding:4px 0"><div class="lab2"><b>' + n + '</b></div><span class="t3">' + d + '</span>' + ghost("Remove", sm=True) + '</div>' for n, d in [("An hour", "1 hour"), ("Later today", "4 hours"), ("Tomorrow morning", "Tomorrow at 09:00")]) +
 '<div style="display:flex;gap:8px;align-items:center;padding-top:10px">' + tin("Name", 150, ph=True) + tin("Minutes", 150, ph=True) + btn("Add", dis=True) + '</div>'))

MAP += [("Threads → Settle idle threads, Settle on merge, Keep threads with open pull requests", ["s-x-threads-settle"]),
 ("Threads → Let agents use the browser", ["s-x-threads-settle"]), ("Threads → Continue threads after an update", ["s-x-threads-settle"]),
 ("Threads → Title instructions, Title model", ["s-x-threads-titles"]), ("Threads → Snooze presets (list, add, remove)", ["s-x-threads-titles"])]
