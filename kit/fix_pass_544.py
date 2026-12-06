#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 544: reconcile workflow-env-apply, workflow-readonly, update-tracks*,
workflow-env, and workflow-detail in artifacts/engineer-designs.html and
artifacts/engineer-designs-2.html with shipped app PR #2979 (merge d8af7e9af).
Idempotent; --dry-run."""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P1 = os.path.join(ROOT, "artifacts", "engineer-designs.html")
P2 = os.path.join(ROOT, "artifacts", "engineer-designs-2.html")
DRY = "--dry-run" in sys.argv

PIN = "Pass 544 (app #2979, merge d8af7e9af)."

PLANNED_CHIP = '<span class="sbb-label">Planned</span>'
NOT_BUILT_CHIP = '<span class="sbb-label" style="color:var(--t2);border-color:var(--line2)">not built</span>'
BETA_CHIP = '<span class="sbb-label">Beta</span>'

# (old_h2_chip_or_None, new_h2_chip_or_None, old_p, new_p)
P1_EDITS = {
    "workflow-env-apply": (
        PLANNED_CHIP,
        BETA_CHIP,
        "<p>Not for the beta: the service has no apply route in /api/library "
        "(Lead ruling, pass 298; app origin/main audit by Eng 1). The frame is "
        "the target design. Planned, not built: the app lists applying a set "
        "to a shell as planned (LibraryPanel.tsx), so today the page has Edit "
        "names and Delete and no Apply button. The idea is that Apply asks for "
        "the terminal and says what will happen: the variables are set for the "
        "commands Orbyn runs in that terminal until it closes, no file is "
        "written, and values are meant to be masked in blocks when they match "
        "exactly. A variable that has no value on this computer is listed and "
        "left out, so a command does not run with a variable that is silently "
        "empty. An env set is already applied when a workflow that lists it "
        "runs (its Environment line); this dialog would apply one to a shell "
        "you type in. The list and the page share one scroll, as in the app: "
        "side by side from a 700 px panel (the panel’s own width, not the "
        "window’s: a narrow panel in a wide window stays one column, and a test "
        "holds this; the list on the left, the page on the right; drawn here "
        "with the panel maximised), one below the other in a narrower panel. "
        "There is no back arrow: the list stays and the chosen row is marked. "
        "The picture’s sentence about the output is worded to match: the app’s "
        "own text (Pages.tsx) still says the values are “hidden in its output”. "
        "Designer spec: applying an environment set asks once, listing key "
        "names without echoing secret values, and writes project-scoped "
        "overrides without modifying the tracked template file. Pass 504.</p>",
        "<p>Beta (app #2979, merge d8af7e9af): "
        "web/src/features/library/ApplyEnvSetDialog.tsx, Pages.tsx "
        "(EnvSetPage), UseDialog.tsx, and ItemForm.tsx implement applying an "
        "environment set to a terminal and workflow env set selection/previews. "
        "POST /api/library/env-sets/{id}/apply "
        "(applying_an_env_set_requires_values_and_trusted_folder_and_never_leaks_secrets, "
        "applying_an_env_set_over_http_opens_a_terminal_and_never_echoes_values, "
        "a_run_can_override_env_sets_without_modifying_the_saved_workflow) opens "
        "a terminal session for the active thread without writing values to "
        "disk or echoing secret values. Verified in jsdom "
        "(web/src/features/library/WorkflowEnvAndReadOnly.test.tsx, "
        "describe(\"workflow-env-apply\")): applying a stored env set opens a "
        "terminal listing present/missing key names without leaking secret "
        "values, disables Apply to a terminal when no variable has a saved "
        "value, keeps the dialog open with an alert on failure, previews "
        "attached env set key names in WorkflowPage and ItemForm without "
        "secrets, and allows per-run env set selection in UseDialog without "
        "modifying the saved workflow. The list and the page share one scroll, "
        "side by side from a 700 px panel or stacked in a narrower panel, with "
        f"no back arrow. {PIN}</p>",
    ),
    "workflow-readonly": (
        None,
        None,
        "<p>Not for the beta: the service cannot list another worktree’s items "
        "(Lead ruling, pass 298; app origin/main audit by Eng 1). The frame is "
        "the target design. Planned, not built: the app lists another "
        "worktree’s items as not drawn (LibraryPanel.tsx). The idea is to show "
        "another worktree’s <code>.orbyn/</code> items, for example to copy one "
        "to Personal. Like the repo’s own items they are read-only, and the "
        "page is a repo item’s page: Copy to Personal is its one action. The "
        "banner says whose they are and offers “Start a thread here”, which is "
        "the way to run them in that worktree. The list and the page share one "
        "scroll, as in the app: side by side from a 700 px panel (the panel’s "
        "own width, not the window’s: a narrow panel in a wide window stays one "
        "column, and a test holds this; the list on the left, the page on the "
        "right; drawn here with the panel maximised), one below the other in a "
        "narrower panel. There is no back arrow: the list stays and the chosen "
        "row is marked. Designer spec: repository-tracked workflows render "
        "read-only with a muted \"Read-only\" badge and a single \"Duplicate to "
        "edit\" action that creates a user-editable copy. Pass 504.</p>",
        "<p>Built &amp; tested (app #2979, merge d8af7e9af) for built-in and "
        "managed read-only workflows in web/src/features/library/Pages.tsx "
        "(WorkflowPage: Read-only pill, .lib-readonly-note with "
        "read_only_reason, disabled Edit and Delete buttons with reason "
        "tooltip, and “Duplicate to edit”, plus read-only guard in "
        "ItemForm.tsx; verified in WorkflowEnvAndReadOnly.test.tsx, "
        "describe(\"workflow-readonly\")) alongside active-repository "
        "<code>.orbyn/</code> read-only items (Copy to Personal). Planned, not "
        "built for listing another worktree’s <code>.orbyn/</code> items: "
        "LibraryPanel.tsx lists the active checkout’s items only, and the "
        "service cannot list another worktree’s items or offer “Start a thread "
        "here” from this frame yet. The list and the page share one scroll, "
        "side by side from a 700 px panel or stacked in a narrower panel, with "
        f"no back arrow. {PIN}</p>",
    ),
    "update-tracks": (
        None,
        None,
        "<p>Beta (jsdom-tested; MaintenanceStates.test.tsx: ‘shows Stable as "
        "the only live update track, with Nightly dimmed and Planned’; "
        "narrowFrames.test.tsx at 320, 520 and 640 px). Nothing was run in a "
        "browser; the tests are jsdom only. Built as drawn here: Nightly is "
        "always shown dimmed and Planned today; it does not wait for the feed "
        "to have a nightly track. Nightly appears only when the release feed "
        "has a nightly track; until then Stable is the only live track: it is "
        "selected and Nightly is shown dimmed and marked Planned, because no "
        "Nightly build is published yet, so there is nothing to switch to. The "
        "control exists so the setting has a place; choosing Nightly does "
        "nothing today. The command line installers already take "
        "ORBYN_CHANNEL=nightly, which is a separate path. "
        '<span class="sbb-note">The unsigned beta has no update feed: the app '
        "says “Updates aren’t set up for this build.” in Maintenance and “This "
        "build has no update channel.” where it cannot restart. This frame is "
        "the build that has a feed; the unsigned beta has none.</span> Pass "
        "300 (app origin/main d237f2b0a).</p>",
        "<p>Beta (jsdom-tested; MaintenanceStates.test.tsx: ‘shows Stable as "
        "the only live update track, with Nightly dimmed and Planned’; "
        "UpdateTrack.test.tsx; narrowFrames.test.tsx at 320, 520 and 640 px). "
        "Nothing was run in a browser; the tests are jsdom only. Nightly stays "
        "dimmed and Planned when available_tracks exposes only stable (or "
        "none); when beta or nightly is available in available_tracks, "
        "web/src/features/settings/maintenance/UpdateTrack.tsx enables "
        "confirmation switching and one-click Back to Stable (UpdateTrack.tsx, "
        "UpdateTrack.test.tsx). The command line installers already take "
        "ORBYN_CHANNEL=nightly, which is a separate path. "
        '<span class="sbb-note">The unsigned beta has no update feed: the app '
        "says “Updates aren’t set up for this build.” in Maintenance and “This "
        "build has no update channel.” where it cannot restart. When an "
        "unsigned beta build exposes only Stable in available_tracks, "
        "Beta/Nightly stay dimmed until the feed advertises them.</span> Pass "
        f"300 (app origin/main d237f2b0a). {PIN}</p>",
    ),
    "update-tracks-switch": (
        PLANNED_CHIP + NOT_BUILT_CHIP,
        BETA_CHIP,
        "<p>Not for the beta: "
        '<span class="st planned" style="vertical-align:middle">'
        '<i class="sd"></i>Planned</span> Once a Nightly build exists, choosing '
        "it asks once: what changes, that data stays, and that switching back "
        "is possible. The dialog is drawn now so the words are settled; it is "
        'not built. <span class="sbb-note">The unsigned beta has no update '
        "feed: the app says “Updates aren’t set up for this build.” in "
        "Maintenance and “This build has no update channel.” where it cannot "
        "restart. This frame is the build that has a feed (Planned).</span> "
        "Pass 351 (app origin/main e306c7492). Pass 353 (app origin/main "
        "e306c7492). Designer spec: switching from Stable to Beta or Nightly "
        "asks once, shows the active track pill, and keeps a one-click \"Back "
        'to Stable" action (update-tracks-back) on the Updates screen. Pass '
        "504.</p>",
        "<p>Beta (app #2979, merge d8af7e9af): "
        "web/src/features/settings/maintenance/UpdateTrack.tsx, verified in "
        "UpdateTrack.test.tsx (describe(\"update-tracks-switch\")) and "
        "crates/orbyn-core/src/operations/updates/ (updates.rs, "
        "updates/tests.rs: "
        "update_track_in_settings_reflects_in_app_status_after_invalidation). "
        "Choosing Beta or Nightly (when available_tracks exposes them) asks "
        "once in ConfirmDialog (“Switch to Nightly?” / “Switch to Beta?”), "
        "persists update_track, shows the Current pill, supports keyboard "
        "navigation, keeps the dialog open on save failure, and disables "
        "switching while offline or in flight. "
        '<span class="sbb-note">When an unsigned beta build exposes only '
        "Stable in available_tracks, Beta/Nightly stay dimmed until the feed "
        "advertises them.</span> Pass 351 (app origin/main e306c7492). Pass "
        f"353 (app origin/main e306c7492). {PIN}</p>",
    ),
    "update-tracks-nightly": (
        PLANNED_CHIP + NOT_BUILT_CHIP,
        BETA_CHIP,
        "<p>Not for the beta: "
        '<span class="st planned" style="vertical-align:middle">'
        '<i class="sd"></i>Planned</span> On Nightly the page says so near the '
        "version, with the build’s date, and the update check uses Nightly’s "
        "own endpoint. A banner explains the track in one sentence; red is not "
        "used. Not built: no setting chooses an update channel today. Today the "
        "Update track row lists Stable, with Nightly dimmed and Planned "
        '(update-tracks). <span class="sbb-note">The unsigned beta has no '
        "update feed: the app says “Updates aren’t set up for this build.” in "
        "Maintenance and “This build has no update channel.” where it cannot "
        "restart. This frame is the build that has a feed (Planned).</span> "
        "Pass 351 (app origin/main e306c7492). Pass 353 (app origin/main "
        "e306c7492).</p>",
        "<p>Beta (app #2979, merge d8af7e9af): "
        "web/src/features/settings/maintenance/UpdateTrack.tsx and "
        "Maintenance.tsx, verified in UpdateTrack.test.tsx "
        "(describe(\"update-tracks-switch\")) and "
        "crates/orbyn-core/src/operations/updates/ (updates.rs, "
        "updates/tests.rs). Shows active track status (“0.42.1 Nightly · up to "
        "date”, “You are on Nightly. Orbyn checks for the next build every "
        "day.” / Beta equivalent “You are on Beta. Orbyn checks for Beta "
        "builds automatically.”) with the Current pill and one-click Back to "
        'Stable. <span class="sbb-note">When an unsigned beta build exposes '
        "only Stable in available_tracks, Beta/Nightly stay dimmed until the "
        "feed advertises them.</span> Pass 351 (app origin/main e306c7492). "
        f"Pass 353 (app origin/main e306c7492). {PIN}</p>",
    ),
    "update-tracks-back": (
        PLANNED_CHIP + NOT_BUILT_CHIP,
        BETA_CHIP,
        "<p>Not for the beta: "
        '<span class="st planned" style="vertical-align:middle">'
        '<i class="sd"></i>Planned</span> Choosing Stable from Nightly installs '
        "the newest Stable on the next check. Until it is installed the page "
        "says it is waiting, and Nightly keeps working. If Stable is older than "
        "the running build, the page says that the app will go back a version "
        "and asks first. Not built: no setting chooses an update channel "
        "today. Today the Update track row lists Stable, with Nightly dimmed "
        'and Planned (update-tracks). <span class="sbb-note">The unsigned beta '
        "has no update feed: the app says “Updates aren’t set up for this "
        "build.” in Maintenance and “This build has no update channel.” where "
        "it cannot restart. This frame is the build that has a feed "
        "(Planned).</span> Pass 351 (app origin/main e306c7492). Pass 353 (app "
        "origin/main e306c7492).</p>",
        "<p>Beta (app #2979, merge d8af7e9af): "
        "web/src/features/settings/maintenance/UpdateTrack.tsx, verified in "
        "UpdateTrack.test.tsx (describe(\"update-tracks-switch\")) and "
        "crates/orbyn-core/src/operations/updates/ (updates.rs, "
        "updates/tests.rs). Clicking Back to Stable saves stable, keeps the "
        "Running pill on Nightly (“Running on Nightly”) + “Check now” while "
        "running Nightly, shows “Stable will be installed on the next check. "
        "Nightly keeps working until then.”, and surfaces an error banner if "
        'saving fails. <span class="sbb-note">When an unsigned beta build '
        "exposes only Stable in available_tracks, Beta/Nightly stay dimmed "
        "until the feed advertises them.</span> Pass 351 (app origin/main "
        f"e306c7492). Pass 353 (app origin/main e306c7492). {PIN}</p>",
    ),
    "update-tracks-narrow": (
        None,
        None,
        "<p>Beta (measured in the app on main 44ae6a2bb at 640, 520 and 320 "
        "px: no sideways overflow; tested in jsdom by "
        "web/src/features/settings/narrowFrames.test.tsx, which reads the CSS "
        "rules because jsdom has no layout): In a 560 px window the left bar is "
        "folded and the page uses the full width. The layout is the same as "
        "the wide frame: rows stay on one line, longer text wraps inside its "
        "column, and nothing is cut off or scrolls sideways. "
        '<span class="sbb-note">The unsigned beta has no update feed: the app '
        "says “Updates aren’t set up for this build.” in Maintenance and “This "
        "build has no update channel.” where it cannot restart. This frame is "
        "the build that has a feed (Planned).</span> Below 600 px the app puts "
        "the search field and the section list above the section: the list is "
        "one row that scrolls sideways, with no group labels. Measured: the "
        "settings side navigation is one horizontal scrolling row above the "
        "page at 520 and 320 px; the track cards wrap their text inside their "
        "column. Pass 259 (app origin/main f1cf0e1f1).</p>",
        "<p>Beta (measured in the app on main 44ae6a2bb at 640, 520 and 320 "
        "px: no sideways overflow; tested in jsdom by "
        "web/src/features/settings/narrowFrames.test.tsx, which reads the CSS "
        "rules because jsdom has no layout): In a 560 px window the left bar is "
        "folded and the page uses the full width. The layout is the same as "
        "the wide frame: rows stay on one line, longer text wraps inside its "
        "column, and nothing is cut off or scrolls sideways. "
        '<span class="sbb-note">When an unsigned beta build exposes only '
        "Stable in available_tracks, Beta/Nightly stay dimmed until the feed "
        "advertises them.</span> Below 600 px the app puts the search field "
        "and the section list above the section: the list is one row that "
        "scrolls sideways, with no group labels. Measured: the settings side "
        "navigation is one horizontal scrolling row above the page at 520 and "
        "320 px; the track cards wrap their text inside their column. "
        "UpdateTrack.tsx and UpdateTrack.test.tsx: Nightly stays dimmed and "
        "Planned when available_tracks exposes only stable; when beta or "
        "nightly is available, UpdateTrack enables confirmation switching and "
        "one-click Back to Stable. Pass 259 (app origin/main f1cf0e1f1). "
        f"{PIN}</p>",
    ),
}

P2_EDITS = {
    "workflow-env": (
        None,
        None,
        "<p>An env set’s page lists its variables by name. For a set in "
        "Personal each variable says whether a value is kept on this computer: "
        "a set value is shown as one fixed grey mask of eight dots, the same "
        "for every value, because the service says only that a value is set and "
        "not how long it is (a terminal block’s mask is different: it has one "
        "dot per hidden character, so it does show the length), and a variable "
        "with no value says so and offers Add value; Replace value and Remove "
        "value act on one variable. Add value opens a one-field form that "
        "keeps the value in this computer’s keychain and does not show it "
        "again. Edit names changes the names; Delete removes the set and every "
        "value kept for it. Values are kept only where the computer has a "
        "keychain (macOS in the beta); with none, the set shows Planned and "
        "keeps names only, and saving a value is answered 503 "
        "keychain_unavailable. A set from the repo is read-only: its page "
        "lists each name with “Name only” and has one action, Copy to Personal, "
        "because the file holds names and no values. A workflow that lists a "
        "set gets its values when it runs (its Environment line), and they are "
        "masked in the output when they match exactly (a transformed value is "
        "not caught). The page has no plain or secret kinds and no Apply to a "
        "terminal: those are planned, not built. Reveal here is rejected, not "
        "Planned: the app tells the person “Orbyn never shows it again” (the "
        "value form’s hint) and draws one fixed mask by design, with no read "
        "route. A Reveal would contradict that promise and add a route that "
        "reads a secret back out of the keychain. A secret kept in the keychain "
        "is write-only to the screen, for the same reason as the rejected "
        "Reveal on a block’s output (redact-revealed). The app draws none, and "
        "nothing replaces it: to change a saved value, use Replace value. The "
        "list and the page share one scroll, as in the app: side by side from "
        "a 700 px panel (the panel’s own width, not the window’s: a narrow "
        "panel in a wide window stays one column, and a test holds this; the "
        "list on the left, the page on the right; drawn here with the panel "
        "maximised), one below the other in a narrower panel. There is no back "
        "arrow: the list stays and the chosen row is marked. The picture’s "
        "sentence about the output is worded to match: the app’s own text "
        "(Pages.tsx) still says the values are “hidden in its output”. Pass "
        "205 (app origin/main 9938b23bb). Pass 206 (app origin/main "
        "9938b23bb).</p>",
        "<p>An env set’s page lists its variables by name. For a set in "
        "Personal each variable says whether a value is kept on this computer: "
        "a set value is shown as one fixed grey mask of eight dots, the same "
        "for every value, because the service says only that a value is set and "
        "not how long it is (a terminal block’s mask is different: it has one "
        "dot per hidden character, so it does show the length), and a variable "
        "with no value says so and offers Add value; Replace value and Remove "
        "value act on one variable. Add value opens a one-field form that "
        "keeps the value in this computer’s keychain and does not show it "
        "again. Edit names changes the names; Delete removes the set and every "
        "value kept for it. Values are kept only where the computer has a "
        "keychain (macOS in the beta); with none, the set shows Planned and "
        "keeps names only, and saving a value is answered 503 "
        "keychain_unavailable. A set from the repo is read-only: its page "
        "lists each name with “Name only” and has one action, Copy to Personal, "
        "because the file holds names and no values. A workflow that lists a "
        "set gets its values when it runs (its Environment line), and they are "
        "masked in the output when they match exactly (a transformed value is "
        "not caught). The page has no plain or secret kinds (planned, not "
        "built). Reveal here is rejected, not Planned: the app tells the "
        "person “Orbyn never shows it again” (the value form’s hint) and draws "
        "one fixed mask by design, with no read route. A Reveal would "
        "contradict that promise and add a route that reads a secret back out "
        "of the keychain. A secret kept in the keychain is write-only to the "
        "screen, for the same reason as the rejected Reveal on a block’s output "
        "(redact-revealed). The app draws none, and nothing replaces it: to "
        "change a saved value, use Replace value. The list and the page share "
        "one scroll, as in the app: side by side from a 700 px panel (the "
        "panel’s own width, not the window’s: a narrow panel in a wide window "
        "stays one column, and a test holds this; the list on the left, the "
        "page on the right; drawn here with the panel maximised), one below the "
        "other in a narrower panel. There is no back arrow: the list stays and "
        "the chosen row is marked. The picture’s sentence about the output is "
        "worded to match: the app’s own text (Pages.tsx) still says the "
        "values are “hidden in its output”. EnvPage "
        "(web/src/features/library/Pages.tsx) now offers Apply to a terminal "
        "(ApplyEnvSetDialog.tsx, disabled when no variable has a saved value) "
        "without leaking secret values (WorkflowEnvAndReadOnly.test.tsx). Pass "
        "205 (app origin/main 9938b23bb). Pass 206 (app origin/main "
        f"9938b23bb). {PIN}</p>",
    ),
    "workflow-detail": (
        None,
        None,
        "<p>A workflow’s page shows its name and description, the command with "
        "its parameters marked as <code>{{name}}</code>, a table of the "
        "parameters (name, type, default, whether required) and where it comes "
        "from. This one comes from the repo, so it is read-only: the line says "
        "it is read from this repository’s <code>.orbyn/</code> and that Orbyn "
        "does not write it. Its one action is Copy to Personal, which makes a "
        "copy on this computer that can be edited and run; a line under it says "
        "Run needs a copy in Personal first. The page has no “where it runs” "
        "line and no last run (the last run of a workflow is planned, not "
        "built), and a repo item has no Insert. A workflow in Personal says "
        "“Only on this computer. Not in the repository.” and has Run…, Insert "
        "into the terminal line, Insert into the composer, Copy the command, "
        "Edit and Delete (workflow-run). The list and the page share one "
        "scroll, as in the app: side by side from a 700 px panel (the panel’s "
        "own width, not the window’s: a narrow panel in a wide window stays one "
        "column, and a test holds this; the list on the left, the page on the "
        "right; drawn here with the panel maximised), one below the other in a "
        "narrower panel. There is no back arrow: the list stays and the chosen "
        "row is marked.</p>",
        "<p>A workflow’s page shows its name and description, the command with "
        "its parameters marked as <code>{{name}}</code>, a table of the "
        "parameters (name, type, default, whether required) and where it comes "
        "from. This one comes from the repo, so it is read-only: the line says "
        "it is read from this repository’s <code>.orbyn/</code> and that Orbyn "
        "does not write it. Its one action is Copy to Personal, which makes a "
        "copy on this computer that can be edited and run; a line under it says "
        "Run needs a copy in Personal first. The page has no “where it runs” "
        "line and no last run (the last run of a workflow is planned, not "
        "built), and a repo item has no Insert. A workflow in Personal says "
        "“Only on this computer. Not in the repository.” and has Run…, Insert "
        "into the terminal line, Insert into the composer, Copy the command, "
        "Edit and Delete (workflow-run). The list and the page share one "
        "scroll, as in the app: side by side from a 700 px panel (the panel’s "
        "own width, not the window’s: a narrow panel in a wide window stays one "
        "column, and a test holds this; the list on the left, the page on the "
        "right; drawn here with the panel maximised), one below the other in a "
        "narrower panel. There is no back arrow: the list stays and the chosen "
        "row is marked. WorkflowPage (web/src/features/library/Pages.tsx) "
        "displays attached environment set key names without secrets, supports "
        "per-run env set selection in UseDialog without modifying the saved "
        "workflow, and supports read-only read_only / read_only_reason "
        "(.lib-readonly-note, Read-only pill, disabled Edit/Delete) + "
        "“Duplicate to edit” (WorkflowEnvAndReadOnly.test.tsx). "
        f"{PIN}</p>",
    ),
}

ALLOWED_PROSE_TAGS = re.compile(
    r"</?(?:code|i|span)(?:\s+(?:class|style)=\"[^\"]*\")?\s*>"
)


class Bal(HTMLParser):
    V = {
        "area",
        "base",
        "br",
        "col",
        "embed",
        "hr",
        "img",
        "input",
        "link",
        "meta",
        "param",
        "source",
        "track",
        "wbr",
    }

    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.st = []
        self.bad = 0

    def handle_starttag(self, tg, a):
        if tg not in self.V:
            self.st.append(tg)

    def handle_startendtag(self, tg, a):
        pass

    def handle_endtag(self, tg):
        if tg in self.V:
            return
        if self.st and self.st[-1] == tg:
            self.st.pop()
        else:
            self.bad += 1


def bal(x):
    b = Bal()
    b.feed(x)
    return b.bad + len(b.st)


def rep(s, a, b):
    assert s.count(a) == 1, ("mismatch", a[:90], s.count(a))
    return s.replace(a, b)


def sec(t, i):
    open_re = re.compile(r'<section\b[^>]*\bid="%s"[^>]*>' % re.escape(i))
    matches = list(open_re.finditer(t))
    assert len(matches) == 1, (i, len(matches))
    start = matches[0].start()
    depth = 0
    end = -1
    for tag in re.finditer(r"<(/?)section\b[^>]*>", t[start:]):
        depth += -1 if tag.group(1) else 1
        if depth == 0:
            end = start + tag.end()
            break
    assert end > start, (i, "unclosed section")
    return t[start:end]


def edit_doc(t, i, old_chip, new_chip, old_p, new_p):
    assert new_p.startswith("<p>") and new_p.endswith("</p>"), i
    inner = new_p[3:-4]
    stripped = ALLOWED_PROSE_TAGS.sub("", inner)
    assert "<" not in stripped and ">" not in stripped, (i, "raw angle bracket in prose", stripped)

    o = sec(t, i)
    h2_before = re.search(r"<h2>.*?</h2>", o, re.S).group(0)
    stage_before = o.split('<div class="stage">', 1)[1]

    s = o
    if old_chip is not None:
        assert old_chip in h2_before, (i, "missing expected h2 chip")
        s = rep(s, h2_before, rep(h2_before, old_chip, new_chip))
    s = rep(s, old_p, new_p)

    h2_after = re.search(r"<h2>.*?</h2>", s, re.S).group(0)
    if old_chip is not None:
        assert h2_after == h2_before.replace(old_chip, new_chip), (i, "unexpected h2 change")
        assert new_chip in h2_after and old_chip not in h2_after, (i, "chip change failed")
    else:
        assert h2_after == h2_before, (i, "h2 unexpectedly changed")
    stage_after = s.split('<div class="stage">', 1)[1]
    assert stage_before == stage_after, (i, "stage changed")
    assert PIN in s, (i, "missing PIN")
    assert bal(s) == 0, (i, bal(s))
    return rep(t, o, s)


def verify_doc(t, label):
    assert "&amp;lt;" not in t and "&amp;gt;" not in t and "&amp;amp;" not in t, (
        label,
        "double-escaped entity",
    )
    ids = re.findall(r'<section id="([^"]+)"', t)
    assert len(ids) == len(set(ids)), (label, "duplicate ids")
    all_ids = re.findall(r'<section\b[^>]*\bid="([^"]+)"', t)
    assert len(all_ids) == len(set(all_ids)), (label, "duplicate section ids")
    assert bal(t) == 0, (label, "document tag imbalance", bal(t))
    size_bytes = len(t.encode("utf-8"))
    assert size_bytes < 16_600_000, (label, "size guard", size_bytes)
    return size_bytes, len(ids)


def main():
    t1 = open(P1, encoding="utf-8", newline="").read()
    t2 = open(P2, encoding="utf-8", newline="").read()

    if t1.count(PIN) == len(P1_EDITS) and t2.count(PIN) == len(P2_EDITS):
        print("Pass 544: already applied (0 changes)")
        sys.exit(0)

    for sec_id, (old_chip, new_chip, old_p, new_p) in P1_EDITS.items():
        t1 = edit_doc(t1, sec_id, old_chip, new_chip, old_p, new_p)

    for sec_id, (old_chip, new_chip, old_p, new_p) in P2_EDITS.items():
        t2 = edit_doc(t2, sec_id, old_chip, new_chip, old_p, new_p)

    assert t1.count(PIN) == len(P1_EDITS), (PIN, t1.count(PIN))
    assert t2.count(PIN) == len(P2_EDITS), (PIN, t2.count(PIN))

    s1, n1 = verify_doc(t1, "P1")
    s2, n2 = verify_doc(t2, "P2")

    if DRY:
        print(f"dry run ok: P1={s1} bytes ({n1} sections), P2={s2} bytes ({n2} sections)")
        sys.exit(0)

    open(P1, "w", encoding="utf-8", newline="").write(t1)
    open(P2, "w", encoding="utf-8", newline="").write(t2)
    print(f"Pass 544 applied: P1={s1} bytes ({n1} sections), P2={s2} bytes ({n2} sections)")


if __name__ == "__main__":
    main()
