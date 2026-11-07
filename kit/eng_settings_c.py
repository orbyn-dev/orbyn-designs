from eng_settings_b import *

def sframe_scrim(base_id, new_id, scrim):
    f = [x for x in NEW if x[0] == base_id][0][3]
    f = f.replace('<section id="' + base_id + '">', '<section id="' + new_id + '">', 1)
    return f.replace(TAIL_END, '<div class="scrim">' + scrim + '</div>' + TAIL_END)

# ---------------------------------------------------------------- Scheduled tasks
TC = "minmax(0,1fr) 190px 150px 50px 130px"
def trow(name, proj, when, last, on, kind=""):
    lastc = {"": '<span class="t3">' + last + '</span>', "amber": pill("Needs you", "amber"), "red": pill("Failed · limit", "red")}[kind]
    return tr(TC, ['<b style="font-weight:500">' + name + '</b><br><span class="t3" style="font-size:12px">' + proj + '</span>', '<span class="t3">' + when + '</span>', lastc, tg(on), '<span style="display:flex;gap:6px">' + ghost("History", sm=True) + ghost("Edit", sm=True) + '</span>'])
THEAD = tr(TC, ["Task", "When", "Last run", "On", ""], h=True)

add("s-x-tasks-list", "Settings · Scheduled tasks: the task list",
 "Every task with when it runs, its last result and an on switch. History opens the run history; Edit opens the task. New task and the defaults above it share this page. The Scheduled tasks page in the sidebar shows the same list.",
 frame("s-x-tasks-list", "x", "x", "Scheduled tasks", "Scheduled tasks",
 row("Run tasks while the app is closed", "orbynd keeps running in the background", tg(True)) +
 row("Skip a run when a limit is near", "", tg(True)) +
 row("Notify me", "", sel("Only when a task needs me")) +
 '<div style="display:flex;align-items:center;padding:16px 0 8px"><span class="grp" style="padding:0;flex:1">Tasks</span>' + btn("New task", "plus") + '</div>' +
 '<div class="tbl">' + THEAD +
 trow("Triage new issues", "orbyn-engineering", "Weekdays at 09:00", "Today 09:00 · done", True) +
 trow("Update dependencies", "orbyn-planner", "Mondays at 07:00", "", True, "amber") +
 trow("Weekly security audit", "orbyn-engine", "Fridays at 16:00", "", True, "red") +
 trow("Changelog draft", "orbyn-engine", "1st of the month", "1 Nov 08:00 · done", False) + '</div>'))

add("s-x-task-edit", "Settings · Scheduled tasks: edit a task",
 "Edit uses the same dialog as New scheduled task, filled in. Save changes is the primary action; Delete task is the one red action and asks again.",
 sframe_scrim("s-x-tasks-list", "s-x-task-edit", dlg(500, "Edit scheduled task",
  '<div style="display:flex;flex-direction:column;gap:12px"><div class="fld"><label>Name</label><div class="inp"><span class="v">Update dependencies</span></div></div><div class="fld"><label>What should the agent do?</label><div class="inp" style="height:64px;align-items:flex-start;padding-top:10px"><span class="v" style="white-space:normal">Check for outdated dependencies, update the safe ones and open one pull request.</span></div></div>' +
  '<div class="sgrid2"><div class="fld"><label>Project</label><div class="inp"><span class="v">orbyn-planner</span></div></div><div class="fld"><label>When</label><div class="inp"><span class="v">Every Monday 07:00</span></div></div></div></div>',
  '<span style="margin-right:auto;color:var(--red);align-self:center">Delete task…</span>' + ghost("Cancel") + btn("Save changes"))))

add("s-x-task-edit-error", "Settings · Scheduled tasks: edit a task, no name",
 "Every task needs a name; the name does not come from the prompt. An empty Name is outlined red with “Give the task a name.” under it, and Save changes stays disabled.",
 sframe_scrim("s-x-tasks-list", "s-x-task-edit-error", dlg(500, "Edit scheduled task",
  '<div style="display:flex;flex-direction:column;gap:12px"><div class="fld"><label>Name</label><div class="inp" style="border-color:var(--red)"><span class="ph">Name this task</span></div><small class="err">Give the task a name.</small></div><div class="fld"><label>What should the agent do?</label><div class="inp" style="height:64px;align-items:flex-start;padding-top:10px"><span class="v" style="white-space:normal">Check for outdated dependencies, update the safe ones and open one pull request.</span></div></div>' +
  '<div class="sgrid2"><div class="fld"><label>Project</label><div class="inp"><span class="v">orbyn-planner</span></div></div><div class="fld"><label>When</label><div class="inp"><span class="v">Every Monday 07:00</span></div></div></div></div>',
  '<span style="margin-right:auto;color:var(--red);align-self:center">Delete task…</span>' + ghost("Cancel") + btn("Save changes", dis=True))))

RC = "minmax(0,1fr) 110px 100px 130px"
add("s-x-task-history", "Settings · Scheduled tasks: run history",
 "History opens with two tabs, Runs and Webhook deliveries. Runs lists every run of one task, newest first, with how long it took and how it ended. A run opens the thread it made. Run now starts one outside the schedule. Build note: until the service has run history, Runs is hidden (data-gated) and History shows the webhook deliveries as it does today.",
 frame("s-x-task-history", "x", "x", "Scheduled tasks", "Update dependencies",
 '<div style="padding:2px 0 12px">' + seg(["Runs", "Webhook deliveries"], 0) + '</div>' +
 '<div class="tbl">' + tr(RC, ["Started", "Took", "Result", ""], h=True) +
 tr(RC, ["Mon 2 Nov 07:00", '<span class="t3">6 min</span>', pill(I("check") + "Done"), ghost("Open thread", sm=True)]) +
 tr(RC, ["Mon 26 Oct 07:00", '<span class="t3">9 min</span>', pill("Needs you", "amber"), ghost("Open thread", sm=True)]) +
 tr(RC, ["Mon 19 Oct 07:00", '<span class="t3">—</span>', pill("Skipped · limit"), '']) +
 tr(RC, ["Mon 12 Oct 07:00", '<span class="t3">4 min</span>', pill("Failed", "red"), ghost("Open thread", sm=True)]) + '</div>',
 back="Scheduled tasks", acts=btn("Run now", "play")))

DC = "minmax(0,1fr) 120px 110px 100px"
add("s-x-task-history-deliveries", "Settings · Scheduled tasks: history, webhook deliveries",
 "The second tab of History. Deliveries lists what arrived at the task’s webhook address, with the answer sent back. This is what History shows today; Runs is added when the service has run history.",
 frame("s-x-task-history-deliveries", "x", "x", "Scheduled tasks", "Update dependencies",
 '<div style="padding:2px 0 12px">' + seg(["Runs", "Webhook deliveries"], 1) + '</div>' +
 '<div class="tbl">' + tr(DC, ["Received", "From", "Answer", ""], h=True) +
 tr(DC, ["Today 10:12", '<span class="t3">github.com</span>', pill(I("check") + "202 Accepted"), ghost("Open thread", sm=True)]) +
 tr(DC, ["Yesterday 16:40", '<span class="t3">github.com</span>', pill("429 Skipped", "amber"), '']) +
 tr(DC, ["3 Nov 09:02", '<span class="t3">unknown</span>', pill("401 Refused", "red"), '']) + '</div>',
 back="Scheduled tasks", acts=btn("Run now", "play")))

add("s-x-task-webhook", "Settings · Scheduled tasks: webhook",
 "A webhook address starts a task from another service. The address is secret: Copy copies it, Regenerate makes a new one and the old one stops working. What arrived is listed under History › Webhook deliveries.",
 frame("s-x-task-webhook", "x", "x", "Scheduled tasks", "Update dependencies",
 row("Webhook address", "Anyone with this address can start the task. Keep it private.", tin("https://orbyn.local/hooks/ab12…f9", 250, True) + ghost("Copy", "copy", sm=True) + ghost("Regenerate", sm=True)) +
 row("Deliveries", "Calls that reached this address", ghost("Open History", sm=True)),
 back="Scheduled tasks"))

add("s-x-tasks-states", "Settings · Scheduled tasks: empty, loading, error and offline",
 "The task list, a task’s run history and the webhook deliveries each load from the service, so each has these states. Offline keeps the last list and disables Run now and New task.",
 states_section("s-x-tasks-states", "x", "x", [
 ("Task list · empty", '<div class="empty" style="align-items:flex-start"><h4>No scheduled tasks</h4><p>Run a prompt on a schedule: dependency updates, issue triage, a weekly audit.</p>' + btn("New task", "plus") + '</div>'),
 ("Run history · loading", skel(60, 80, 50, 70)),
 ("Deliveries · empty", '<div class="empty" style="align-items:flex-start"><h4>No deliveries yet</h4><p>When a service calls the address, each call shows here.</p></div>'),
 ("Task list · couldn’t load", banner("Couldn’t load your tasks. orbynd stopped answering. Your tasks are saved.", "alert", "err", ghost("Retry", "refresh", sm=True))),
 ("Run history · offline", banner("You’re offline. Showing runs from 09:12. Run now is unavailable.", "cloudoff") + tr("minmax(0,1fr) 70px 90px", ["Mon 2 Nov 07:00", '<span class="t3">6 min</span>', pill(I("check") + "Done")])),
 ("Deliveries · couldn’t load", banner("Couldn’t load deliveries.", "alert", "err", ghost("Retry", "refresh", sm=True)))], cols=2, h=230))

MAP += [("Scheduled tasks → task list", ["s-x-tasks-list", "s-x-tasks-states"]), ("Scheduled tasks → new/edit task", ["s-x-task-edit", "s-x-task-edit-error"]),
 ("Scheduled tasks → run history", ["s-x-task-history", "s-x-tasks-states"]), ("Scheduled tasks → webhook address and deliveries", ["s-x-task-webhook", "s-x-task-history-deliveries", "s-x-tasks-states"])]

# ---------------------------------------------------------------- Projects
add("s-x-projects-general", "Settings · Projects: name, checkouts and defaults",
 "One project’s own settings. Full page order: Project icon, Name, Checkouts, Actions, Default model (provider, model, effort, options), Fallback model, Skill library, then the Danger group with Remove project. This frame continues from the first Projects frame (Project icon, Name, Checkouts, Actions) and shows Default model onward. Default model and Fallback model override the general settings for this project and say so. There is no Workspace row: where new threads start is a device setting.",
 frame("s-x-projects-general", "x", "x", "Projects", "Projects",
 scopebar() +
 grp("Default model") +
 row("Provider", "Overrides General", sel("Claude Code · Personal")) +
 row("Model", "", sel("Opus 5.5")) +
 row("Effort", "", sel("High")) +
 row("Options", "", sel("Default")) +
 row("Fallback model", "Used when the default model is unavailable", sel("Sonnet 5.5")) +
 row("Skill library", "Skills this project can use", sel("Orbyn skills · 39")) +
 grp("Danger") + row("Remove project", "Stops tracking it in Orbyn. Files on disk stay.", redlink("Remove…"))))

def _menu(items, on, w=210, top=34):
    its = "".join('<div class="nav' + (' on' if i == on else '') + '" role="menuitem" style="height:30px;justify-content:space-between">' + t + (I("check") if i == on else '') + '</div>' for i, t in enumerate(items))
    return '<div class="menu" role="menu" style="position:absolute;right:0;top:' + str(top) + 'px;width:' + str(w) + 'px;box-shadow:0 0 0 1px var(--line2),0 12px 32px rgba(0,0,0,.14);background:var(--main);border-radius:12px;padding:6px;z-index:6">' + its + '</div>'

_FB = ["Sonnet 5.5", "Opus 5.5", "Haiku 5.5", "Other…"]
add("s-x-projects-fallback", "Settings · Projects: fallback model",
 "Fallback model is a select of the provider’s known models plus Other…. The model id is free text on the service, so Other… reveals a text field for it (next frame).",
 frame("s-x-projects-fallback", "x", "x", "Projects", "Projects",
 scopebar() +
 '<div style="position:relative">' + row("Fallback model", "Used when the default model is unavailable", sel("Sonnet 5.5")) + _menu(_FB, 0, 200, 38) + '</div>' +
 '<div style="height:150px"></div>'))

add("s-x-projects-fallback-other", "Settings · Projects: fallback model, Other",
 "Other… keeps the select and shows a text field under it for a model id. The field is checked when you leave it; a model id the provider doesn’t know is reported under the field.",
 frame("s-x-projects-fallback-other", "x", "x", "Projects", "Projects",
 scopebar() +
 row("Fallback model", "Used when the default model is unavailable", sel("Other…")) +
 '<div class="srow" style="min-height:48px;border-top:0"><div class="lab2"><small>Model id</small></div>' + tin("claude-fable-5-1", 240, True) + '</div>'))

add("s-x-projects-remove", "Settings · Projects: remove a project",
 "Danger is the last group on the page. Remove project asks again in a dialog with Cancel focused, uses the red button, and says what stays on disk. Its threads are not deleted: they stay in Archive, grouped under the project’s name with a Removed tag.",
 sframe_scrim("s-x-projects-general", "s-x-projects-remove", dlg(460, "Remove orbyn-engineering?",
  '<div class="card" style="gap:4px"><div class="kv"><span>Folder</span><b class="mono">~/Documents/Github/orbyn-engineering</b></div><div class="kv"><span>Threads</span><b>12 · stay in Archive</b></div></div>',
  ghost("Cancel", style="outline:2px solid var(--t1);outline-offset:2px") + danger("Remove project"),
  "Orbyn stops tracking this project. Files on disk are not touched.")))

MAP += [("Projects → Name, Checkouts", ["s-projects"]), ("Projects → Danger (remove)", ["s-x-projects-remove"]),
 ("Projects → Workspace, Fallback model, Effort and options, Skill library (Workspace is device-only: New threads start in)", ["s-x-projects-general", "s-x-projects-fallback", "s-x-projects-fallback-other"])]

# ---------------------------------------------------------------- Source control
HC = "28px minmax(0,1fr) 150px 80px"
def host(n, sub, st, act):
    return tr(HC, ['<span class="pl" style="background:var(--sel);color:var(--t1)">' + n[0] + '</span>', '<b style="font-weight:500">' + n + '</b><br><span class="t3" style="font-size:12px">' + sub + '</span>', st, act])

add("s-x-source-more", "Settings · Source control: writing style, pulling and hosts",
 "Writing style shapes generated commit messages. Automatically pull keeps branches current. Hosts lists the Git hosts Orbyn found from your remotes, whether you are signed in, and Rescan looks again.",
 frame("s-x-source-more", "x", "x", "Source control", "Source control",
 scopebar() +
 row("Writing style", "How generated commit messages read", wi("project", sel("Conventional", 160))) +
 row("Automatically pull", "Keep tracked branches up to date in the background", wi("device", tg(True))) +
 '<div style="display:flex;align-items:center;padding:16px 0 8px"><span class="grp" style="padding:0;flex:1">Hosts</span>' + ghost("Rescan", "refresh", sm=True) + '</div>' +
 '<div class="tbl">' + host("GitHub", "github.com · sam-arden", pill(I("check") + "Signed in"), ghost("Sign out", sm=True)) +
 host("GitLab", "gitlab.com", pill("Not signed in", "amber"), btn("Sign in")) +
 host("Bitbucket", "bitbucket.org", pill("Not signed in", "amber"), btn("Sign in")) + '</div>'))

add("s-x-source-states", "Settings · Source control: hosts, scanning, error and offline",
 "Rescan reads your remotes and checks each host. While it runs the list stays; a host that can’t be reached says so by name; offline disables Rescan and sign-in.",
 states_section("s-x-source-states", "x", "x", [
 ("Hosts · scanning", '<div style="display:flex;align-items:center;gap:8px;padding:6px 0"><i class="spin"></i><span class="t2">Rescanning your remotes…</span></div>' + host("GitHub", "github.com · sam-arden", pill(I("check") + "Signed in"), '')),
 ("Hosts · none found", '<div class="empty" style="align-items:flex-start"><h4>No Git hosts found</h4><p>Add a project with a remote and they appear here.</p>' + ghost("Rescan", "refresh") + '</div>'),
 ("Hosts · one can’t be reached", host("GitLab", "gitlab.com", pill("Can’t reach GitLab", "red"), ghost("Retry", sm=True))),
 ("Hosts · offline", banner("You’re offline. Showing the last scan from 09:12. Rescan and sign-in are unavailable.", "cloudoff"))], h=240))

MAP += [("Source control → Writing style, Automatically pull, Hosts list with Rescan and sign-in pills", ["s-x-source-more", "s-x-source-states"])]

# ---------------------------------------------------------------- Worktrees
add("s-x-worktrees-new", "Settings · Worktrees: new worktrees",
 "What a new worktree starts from and how its branch is named. Branch prefix is added in front of every name Orbyn makes. Full page order: the scope line, Worktree folder, Setup script, Start from origin, Submodules, Branch naming, Branch prefix, Branch name instructions, then Automatic worktree cleanup, then the Delete settled worktrees action. This frame shows the new-worktree rows in that order.",
 frame("s-x-worktrees-new", "x", "x", "Worktrees", "Worktrees",
 scopebar() +
 row("Start from origin", "Base new worktrees on the remote branch, not the local one", tg(True)) +
 row("Submodules", "Initialise submodules in each new worktree", tg(False)) +
 row("Branch naming", "", seg(["From the thread title", "Random"], 0)) +
 row("Branch prefix", "Added in front of every branch Orbyn creates", tin("feat/", 140, True)) +
 row("Branch name instructions", "Extra guidance for the names Orbyn generates", tx("Optional. For example: keep names under 40 characters.", 280, 60))))

CC = "minmax(0,1fr) 130px 230px"
add("s-x-worktrees-cleanup", "Settings · Worktrees: cleanup rules",
 "Automatic worktree cleanup is set for each project: a select, Off or On. When it is On a Days field appears beside it (7 by default) and a worktree is cleaned up that many days after it settles. Off shows no Days field. Delete settled worktrees removes finished ones now and can’t be undone, so it is red and asks again; it comes last on the page.",
 frame("s-x-worktrees-cleanup", "x", "x", "Worktrees", "Worktrees",
 scopebar() +
 '<div class="tbl">' + tr(CC, ["Project", "Settled worktrees", "Automatic worktree cleanup"], h=True) +
 tr(CC, ["orbyn-engineering", '<span class="t3">3 · 1.4 GB</span>', wi("project", sel("On", 74) + num("7", "days"))]) + tr(CC, ["orbyn-planner", '<span class="t3">1 · 0.7 GB</span>', wi("project", sel("On", 74) + num("14", "days"))]) +
 tr(CC, ["orbyn-engine", '<span class="t3">0</span>', wi("default", sel("Off", 74))]) + '</div>' +
 row("Delete settled worktrees", "Removes 4 finished worktrees (2.1 GB) from disk. One has uncommitted changes and is kept.", redlink("Delete…"), "margin-top:14px")))

add("s-x-worktrees-delete", "Settings · Worktrees: delete settled worktrees",
 "Lists what will go. The red button names the count, Cancel has focus, and the worktree with uncommitted changes is shown as kept.",
 sframe_scrim("s-x-worktrees-cleanup", "s-x-worktrees-delete", dlg(480, "Delete 4 settled worktrees?",
  '<div class="card" style="gap:4px"><div class="kv"><span>orbyn-engineering</span><b>design-shell, fix-login, icon-picker</b></div><div class="kv"><span>orbyn-planner</span><b>calendar-feed</b></div><div class="kv"><span>Kept</span><b>1 with uncommitted changes</b></div></div>',
  ghost("Cancel", style="outline:2px solid var(--t1);outline-offset:2px") + danger("Delete 4 worktrees"),
  "They are removed from disk. This can’t be undone.")))

MAP += [("Worktrees → Start from origin, Submodules, Branch naming, Branch prefix", ["s-x-worktrees-new"]),
 ("Worktrees → Automatic worktree cleanup (per project), Delete settled worktrees", ["s-x-worktrees-cleanup", "s-x-worktrees-delete"])]
