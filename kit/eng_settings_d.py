from eng_settings_c import *

# ---------------------------------------------------------------- Maintenance
add("s-x-maint-otel", "Settings · Maintenance: OpenTelemetry export",
 "Send traces, metrics or logs to your own collector. Each signal has its own switch and endpoint; a signal that is off keeps its endpoint but sends nothing. Nothing leaves the computer until one is on.",
 frame("s-x-maint-otel", "x", "x", "Maintenance", "Maintenance",
 scope() + grp("OpenTelemetry export") +
 row("Traces", "", tg(True)) + '<div class="srow" style="min-height:44px;border-top:0">' + '<div class="lab2"><small>Endpoint</small></div>' + tin("http://localhost:4318/v1/traces", 300, True) + '</div>' +
 row("Metrics", "", tg(True)) + '<div class="srow" style="min-height:44px;border-top:0"><div class="lab2"><small>Endpoint</small></div>' + tin("http://localhost:4318/v1/metrics", 300, True, err=True) + '</div>' +
 '<div style="text-align:right;color:var(--red);font-size:11.5px;margin-top:-4px">Couldn’t reach this address.</div>' +
 row("Logs", "", tg(False)) + '<div class="srow" style="min-height:44px;border-top:0;opacity:.55"><div class="lab2"><small>Endpoint</small></div>' + tin("http://localhost:4318/v1/logs", 300, True) + '</div>'))

add("s-x-maint-retention", "Settings · Maintenance: retention",
 "How long old browser artifacts and rotated logs are kept. Delete now applies the rule right away, says what it would delete first, and is red because it can’t be undone. Build note: sizes (for example “Would free 640 MB”) are data-gated: until the service reports them, the line gives counts only.",
 frame("s-x-maint-retention", "x", "x", "Maintenance", "Maintenance",
 scope() + grp("Retention") +
 row("Delete old browser artifacts", "Screenshots and downloads the Browser panel saved", num("14", "days")) +
 row("Delete old rotated logs", "Log files that are no longer written to", num("7", "days")) +
 row("Delete now", "Would delete 3 browser artifacts and 1 log", redlink("Delete now…"))))

add("s-x-maint-delete", "Settings · Maintenance: delete now",
 "Names what goes. Cancel has focus. A Settled worktrees row appears only when the dry run finds some (shown here); otherwise the dialog lists the two rows above it. Counts come first; sizes are data-gated and are added when the service reports them.",
 sframe_scrim("s-x-maint-retention", "s-x-maint-delete", dlg(460, "Delete old files now?",
  '<div class="card" style="gap:4px"><div class="kv"><span>Browser artifacts older than 14 days</span><b>3</b></div><div class="kv"><span>Rotated logs older than 7 days</span><b>1</b></div><div class="kv"><span>Settled worktrees</span><b>2</b></div></div>',
  ghost("Cancel", style="outline:2px solid var(--t1);outline-offset:2px") + danger("Delete now"), "They are removed from disk. This can’t be undone.")))

add("s-x-maint-diagnostics", "Settings · Maintenance: diagnostics",
 "A look at the background service: whether it is running, what it is doing, the database and memory it uses, recent problems and the last thing it did. Copy report is at the right of the card header and shows the toast “Report copied”. Repair database and Stop process are buttons in the card footer; each asks again in a dialog, and Stop process is red.",
 frame("s-x-maint-diagnostics", "x", "x", "Maintenance", "Maintenance",
 scope() + grp("Diagnostics") +
 '<div class="card" style="gap:4px;margin-bottom:10px"><div style="display:flex;align-items:center;margin-bottom:4px"><b style="font-weight:500;flex:1">Orbyn service</b>' + ghost("Copy report", "copy", sm=True) + '</div><div class="kv"><span>Service</span><b>Running · 0.42.1 · port 7313</b></div><div class="kv"><span>Active</span><b>2 threads running · 1 waiting</b></div><div class="kv"><span>Database</span><b>41 MB · 3 migrations applied</b></div><div class="kv"><span>Memory</span><b>182 MB</b></div><div class="kv"><span>Last action</span><b>Restarted by you · 09:12</b></div><div style="display:flex;gap:8px;justify-content:flex-end;padding-top:8px;border-top:1px solid var(--line);margin-top:6px">' + ghost("Repair database", sm=True) + '<span class="ghost sm" style="color:var(--red)">Stop process</span></div></div>' +
 row("Recent problems", "2 in the last 24 hours", ghost("Show", sm=True)) +
 '<div class="tbl" style="margin-top:6px">' + tr("90px minmax(0,1fr)", ["09:41", "Provider health check for Codex timed out after 10 s."]) + tr("90px minmax(0,1fr)", ["Yesterday 22:03", "Git fetch for orbyn-planner failed: network unreachable."]) + '</div>'))

add("s-x-maint-diag-copied", "Settings · Maintenance: diagnostics, report copied",
 "Copy report copies the diagnostics as text and confirms with a toast, “Report copied”. The toast goes away by itself and holds no action.",
 frame("s-x-maint-diag-copied", "x", "x", "Maintenance", "Maintenance",
 scope() + grp("Diagnostics") +
 '<div class="card" style="gap:4px;margin-bottom:10px"><div style="display:flex;align-items:center;margin-bottom:4px"><b style="font-weight:500;flex:1">Orbyn service</b>' + ghost("Copy report", "copy", sm=True) + '</div><div class="kv"><span>Service</span><b>Running · 0.42.1 · port 7313</b></div><div class="kv"><span>Active</span><b>2 threads running · 1 waiting</b></div></div>' +
 '<div class="toast static" role="status" style="margin-top:14px">' + I("copy") + 'Report copied</div>'))

_DIAG_BASE = "s-x-maint-diagnostics"
add("s-x-maint-repair-confirm", "Settings · Maintenance: repair the database",
 "Repair database asks first. Cancel has focus; the primary button repairs. Threads aren’t deleted.",
 sframe_scrim(_DIAG_BASE, "s-x-maint-repair-confirm", dlg(440, "Repair the database?", "",
  ghost("Cancel", style="outline:2px solid var(--t1);outline-offset:2px") + btn("Repair database"),
  "Orbyn will check and repair its local database. Threads aren’t deleted.")))

add("s-x-maint-stop-confirm", "Settings · Maintenance: stop the process",
 "Stop process asks first and uses the red button. Cancel has focus.",
 sframe_scrim(_DIAG_BASE, "s-x-maint-stop-confirm", dlg(440, "Stop the Orbyn service?", "",
  ghost("Cancel", style="outline:2px solid var(--t1);outline-offset:2px") + danger("Stop process"),
  "Running agents will be stopped. It restarts when you reopen Orbyn.")))

add("s-x-maint-diag-states", "Settings · Maintenance: diagnostics, loading, error and none",
 "Loading shows placeholders after a short wait. If the service can’t be asked at all, the page says so and offers Restart; with no problems it says that instead of an empty list.",
 states_section("s-x-maint-diag-states", "x", "x", [
 ("Diagnostics · loading", skel(40, 62, 50, 70)),
 ("Diagnostics · service not answering", banner("Can’t reach the Orbyn service, so there is nothing to show. It restarted once and stopped again.", "alert", "err", ghost("Show log", sm=True) + btn("Restart service"))),
 ("Recent problems · none", '<div class="empty" style="align-items:flex-start"><h4>No problems</h4><p>Nothing went wrong in the last 24 hours.</p></div>'),
 ("Diagnostics · offline", banner("You’re offline. These figures are from this computer and are still current.", "cloudoff"))], h=240))

UPD_ROWS = {
 "idle": row("Version", "0.42.1 · checked 09:12", ghost("Check for updates", sm=True)),
 "checking": row("Version", "0.42.1", '<span style="display:inline-flex;gap:8px;align-items:center" class="t2"><i class="spin"></i>Checking…</span>'),
 "dl": row("Version", "0.42.1", '<span style="display:inline-flex;align-items:center;gap:10px" class="t2">Downloading 0.43.0…<span class="prog" style="width:140px"><i style="width:42%"></i></span><span class="t3" style="font-variant-numeric:tabular-nums;min-width:32px;text-align:right">42%</span></span>'),
 "avail": row("Version", "0.42.1 · 0.43.0 is downloaded", btn("Restart to update")),
 "err": banner("Couldn’t check for updates. The update server didn’t answer.", "alert", "err", ghost("Retry", "refresh", sm=True)),
 "off": banner("You’re offline. Updates are checked when you’re back.", "cloudoff"),
}
add("s-x-maint-updates", "Settings · Maintenance: app updates",
 "Version, Check for updates and Background checks. An update downloads in the background and asks only to restart. This is the same setting as About’s “Check for updates automatically”; it is shown here and About links to it.",
 frame("s-x-maint-updates", "x", "x", "Maintenance", "Maintenance",
 scope() + grp("App updates") + UPD_ROWS["idle"] + row("Background checks", "Look for updates while the app runs", tg(True))))

add("s-x-maint-updates-states", "Settings · Maintenance: app updates, every state",
 "Idle, checking, downloading, an update ready, a failed check and offline. While an update downloads the row reads “Downloading 0.43.0…” with a progress bar and the percentage, and has no button; when the download is done it becomes “Restart to update”.",
 states_section("s-x-maint-updates-states", "x", "x", [
 ("Checking", UPD_ROWS["checking"]), ("Downloading", UPD_ROWS["dl"]), ("Update ready", UPD_ROWS["avail"]), ("Couldn’t check", UPD_ROWS["err"]), ("Offline", UPD_ROWS["off"])], h=200))

MAP += [("Maintenance → OpenTelemetry export (Traces, Metrics, Logs)", ["s-x-maint-otel"]),
 ("Maintenance → Delete old browser artifacts, Delete old rotated logs, Delete now", ["s-x-maint-retention", "s-x-maint-delete"]),
 ("Maintenance → Diagnostics", ["s-x-maint-diagnostics", "s-x-maint-diag-copied", "s-x-maint-repair-confirm", "s-x-maint-stop-confirm", "s-x-maint-diag-states"]),
 ("Maintenance → App updates, Check for updates, Background checks", ["s-x-maint-updates", "s-x-maint-updates-states"])]

# ---------------------------------------------------------------- Labs
REPL["s-labs"] = frame("s-labs", "Settings · Labs",
 "Features that are still changing, off by default, each with one line on what it does. Multiline rows, Plan mode and Context window indicator are sidebar and legacy options.",
 "Labs", "Labs",
 row("Agent cursor in the browser", "Shows where the agent is clicking", tg(False)) +
 row("Voice input", "Dictate into the composer", tg(False)) +
 row("MCP apps in threads", "Show MCP app pages inside a thread", tg(False)) +
 grp("Sidebar") +
 row("Multiline rows", "Let thread titles in folders wrap.", tg(False)) +
 grp("Legacy") +
 row("Plan mode", "Keeps the Plan button, /plan, /default and Shift+Tab. Off uses Build.", tg(False)) +
 row("Context window indicator", "Shows how full the context is, as a circle in the composer.", tg(False)))
MAP += [("Labs → Multiline rows, Plan mode, Context window indicator", ["s-labs"])]

# ---------------------------------------------------------------- About
LIC = [("react", "19.1.0", "MIT"), ("zustand", "5.0.3", "MIT"), ("@tanstack/react-query", "5.62.0", "MIT"), ("lucide-react", "0.468.0", "ISC")]
add("s-x-about", "Settings · About: platform, triage and licences",
 "Platform names the operating system and chip. Triage a problem starts a thread with a support playbook for this version; nothing is sent until you send it. Open-source licences opens a list for the app and one for the service.",
 frame("s-x-about", "x", "x", "About", "About",
 '<div class="card" style="gap:4px;margin-bottom:10px"><div class="kv"><span>Version</span><b>0.42.1</b></div><div class="kv"><span>Platform</span><b>macOS 15.2 · Apple silicon</b></div></div>' +
 row("Check for updates automatically", "Same setting as Background checks in Maintenance", tg(True)) +
 row("Triage a problem", "Starts a thread with a support playbook for this version. Nothing is sent until you send it.", ghost("Start triage", sm=True)) +
 row("Agent CLIs", "Versions Orbyn found", ghost("Show", sm=True)) +
 row("Open-source licences", "The app and the service", ghost("View lists", sm=True))))

add("s-x-about-triage-error", "Settings · About: triage couldn’t start",
 "If the service can’t start triage, a toast says why. The reason after the colon comes from the service. No thread draft opens and nothing is sent.",
 frame("s-x-about-triage-error", "x", "x", "About", "About",
 '<div class="card" style="gap:4px;margin-bottom:10px"><div class="kv"><span>Version</span><b>0.42.1</b></div><div class="kv"><span>Platform</span><b>macOS 15.2 · Apple silicon</b></div></div>' +
 row("Triage a problem", "Starts a thread with a support playbook for this version. Nothing is sent until you send it.", ghost("Start triage", sm=True)) +
 '<div class="toast static" role="status" style="margin-top:14px">' + I("alert") + 'Couldn’t start triage: the service didn’t answer.</div>'))

add("s-x-licences", "Settings · About: open-source licences",
 "Two lists, one for the app and one for the service, each searchable, with every package’s version and licence.",
 frame("s-x-licences", "x", "x", "About", "Open-source licences",
 '<div style="display:flex;gap:8px;align-items:center;padding:4px 0 10px">' + seg(["App · 214", "Service · 96"], 0) + '<div class="search" style="margin:0;flex:1">' + I("search") + 'Find a package</div></div>' +
 '<div class="tbl">' + tr("minmax(0,1fr) 110px 110px", ["Package", "Version", "Licence"], h=True) + ''.join(tr("minmax(0,1fr) 110px 110px", [n, '<span class="t3">' + v + '</span>', '<span class="t3">' + l + '</span>']) for n, v, l in LIC) + '</div>',
 back="About"))

MAP += [("About → Platform, Triage a problem, open-source licence lists", ["s-x-about", "s-x-about-triage-error", "s-x-licences"])]

# ---------------------------------------------------------------- Archive
AC = "minmax(0,1fr) 110px 190px"
def ar(t, d):
    return tr(AC, [t, '<span class="t3">' + d + '</span>', '<span style="display:flex;gap:6px">' + ghost("Unarchive", sm=True) + ghost("Delete", style="color:var(--red)", sm=True) + '</span>'])
REPL["s-archive"] = frame("s-archive", "Settings · Archive",
 "Archived threads, listed by project in the same order as the sidebar, with Unarchive and Delete. Delete is the one red action and asks again. Threads of a project that was removed stay here, grouped under the project’s name with a Removed tag. Build note: the search box is drawn but the app has no search here yet, so it stays hidden until it does.",
 "Archive", "Archive",
 '<div class="search" style="margin:4px 0 8px">' + I("search") + 'Find an archived thread</div>' +
 '<div class="grp" style="padding:10px 0 4px;display:flex;align-items:center;gap:8px"><span class="sw" style="background:#3b82f6"></span>orbyn-engineering</div>' +
 '<div class="tbl">' + ar("Usage cost filters", "6 Nov") + ar("Settings scoped rows", "2 Nov") + '</div>' +
 '<div class="grp" style="padding:16px 0 4px;display:flex;align-items:center;gap:8px"><span class="sw" style="background:#a855f7"></span>orbyn-engine</div>' +
 '<div class="tbl">' + ar("Old onboarding copy", "28 Oct") + '</div>' +
 '<div class="grp" style="padding:16px 0 4px;display:flex;align-items:center;gap:8px"><span class="sw" style="background:#64748b"></span>orbyn-references ' + pill("Removed") + '</div>' +
 '<div class="tbl">' + ar("Compare the license lists", "20 Oct") + ar("Pin the upstream revisions", "19 Oct") + '</div>')

add("s-x-archive-delete", "Settings · Archive: delete a thread",
 "Delete asks again. The red button names what is deleted; Cancel has focus.",
 sframe_scrim("s-x-archive-seed", "s-x-archive-delete", "") if False else
 REPL["s-archive"].replace('<section id="s-archive">', '<section id="s-x-archive-delete">', 1).replace(TAIL_END, '<div class="scrim">' + dlg(440, "Delete “Usage cost filters”?", "", ghost("Cancel", style="outline:2px solid var(--t1);outline-offset:2px") + danger("Delete thread"), "The thread and its messages are removed from this computer. This can’t be undone.") + '</div>' + TAIL_END))

MAP += [("Archive → archived thread list per project ordering with Unarchive/Delete", ["s-archive", "s-x-archive-delete"])]
