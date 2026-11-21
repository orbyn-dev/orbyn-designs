# Pass 29: Luan Nguyen's #349, #350 and #352 ported into the kit

Source: designs PRs #349 (update download and restart), #350 (panel file picker), #352 (refused Grok under Not found), each a hand edit of `artifacts/engineer-designs.html`. The kit scripts patch that file, so each PR is replayed as an idempotent script (as #330 became `kit/fix_engineer_update_sources.py` in #339), and each frame is reviewed against the app code on orbyn-engineering origin/main (read only, `git show origin/main:<path>`). The code decides; what it lacks keeps a Planned pill. All three PRs carry this same file.

| PR | Issue | Kit script | Data |
| --- | --- | --- | --- |
| #349 | #514 | `kit/fix_engineer_notify_update_514.py` | `kit/engineer_notify_update_514.html` (his two new sections, exactly as drawn) |
| #350 | #465 | `kit/fix_engineer_panel_file_picker_465.py` | none (two exact replacements, replayed) |
| #352 | #511 | `kit/fix_engineer_provider_refused_grok_511.py` | none (two exact replacements, replayed) |

Each script asserts the count of every replacement, says "nothing to do" on a second run, and leaves every byte outside the changed and new sections alone (only the TOC and the screen count move for #349).

## #349 update download and restart (issue #514): frames s-x-maint-updates-states (changed), s-x-maint-updates-notify and s-x-maint-updates-notify-edge (new, 904 to 906 screens)

Code read: `web/src/features/settings/maintenance/Maintenance.tsx` (MaintenanceSection), `web/src/features/settings/rows/SettingsBanner.tsx`, `crates/orbyn-core/src/operations/updates.rs`, `web/src/features/workspace/app-chrome/Updates.tsx`, `web/src/features/settings/sections/AboutSection.tsx`, `crates/orbyn-core/src/settings/preferences.rs` (`app_update_mode`, default notify).

Matches the code (his): every Version-row string (`0.42.1 · 0.43.0 is available`, `was available at 09:12` offline, `is downloaded`, `Installing 0.43.0…`), Downloading with bar and percent, the spinner-only Downloading when the size is unknown, Preparing, the banner texts and their order above the Version row, Retry download after a failed download, a kept release after a failed install (phase Ready), the changed-release sentence, Restart to update disabled while installing or with active runs, offline not blocking Restart. The old "Update found" card (Check for updates still enabled) was wrong: the app hides Check for updates while an update is available.

Fixed (each asserted by count):
- Download update and Retry download are `<Button small>` (secondary); only Restart to update is primary. He drew Download update primary (4 places incl. the disabled ones).
- A plain banner has the cloud-off icon (`SettingsBanner` default), not info (3 banners).
- "The available update changed…" is the service's `update_error` with no failed phase and the app draws it in an error banner (red, alert icon), not a plain one.
- Installing: the spinner sits beside the disabled Restart to update; the description is plain `0.42.1 · Installing 0.43.0…`.
- Copy: "Draft · #514" became "After the beta" (the label every update frame carries); "static proposal, not a running updater" became "Built in #514"; his states paragraph had dropped the Not set up card, the Update track and the progress explanation, restored and reworded; the pill sentence says found or downloaded.
- Unchanged and consistent: the sidebar Updates pill draws the Orbyn mark (`<Logo size={16}/>`, #341) with `App 1 · Engines n · Library 1`, and the Update everything dialog's app row says "Restarts the app"; its one action downloads and restarts (`Update everything and automatic mode explicitly select both phases`).

Not drawn (outside the PR): the About card for a downloaded update (`Update 0.43.0 downloaded`, Later and Restart to update, `AboutSection.tsx`) and the Background checks row under Update track (the cards are excerpts).

## #350 panel file picker (issue #465): frames panel-launcher-menu (his) plus panel-launcher-crew, workflow-launcher, device-launcher, device-launcher-disabled, explorer-non-git (menu) and panel-tabs-narrow (text)

Code read: `web/src/features/panels/PanelHost.tsx` (`launcher`), `web/src/features/panels/strip/tabs.ts` (RIGHT_TABS), `web/src/product/shell/shortcuts.ts` (`mod+p` is `filePicker.toggle`; `formatShortcut`), `web/src/ui/Menu.tsx` (a shortcut shows only when set), `crates/orbyn-core/src/settings/keybindings.rs` (`preview.toggle`, `mod+shift+j`).

His frame matches the code: Changes, Browser, Activity, Side chat, Tools, a separator, Open file… with ⌘P (Ctrl+P on Windows; an empty rule gives no key). Review and comments and Crew views are not in the app, so they keep their Planned pills; Reset tab order shows only once the order changed (not drawn, as before).

Fixed: five other frames drew the same launcher with Open file… still Planned (panel-launcher-crew, workflow-launcher, device-launcher, device-launcher-disabled, explorer-non-git) and two descriptions said so (explorer-non-git, panel-tabs-narrow): all six menus now show ⌘P and both descriptions list Open file… as built. `components.html` and `crew-motion.html` list Open file… with no Planned pill and need nothing.

## #352 refused Grok under Not found (issue #511): frames provider-list-more (his) and provider-extras

Code read: `crates/orbyn-core/src/agents/provider_list.rs` (`list`, the sort, `PLANNED`), `web/src/features/settings/providers/providerLabels.ts` (GROUPS), `ProviderTable.tsx` (`plainRow`: name, note and labels only, no Open, no switch).

His frame matches the code: the refused program is an unregistered entry in group NotFound with the Not found label and the exact sentence (`Found a program named grok at <path>, but it is not xAI's Grok CLI. Orbyn does not use it. Get xAI's own Grok Build from xAI's official page.`); order More engines, Found can't start (Antigravity), Not found, Not built yet.

Fixed:
- ZCode is in the code's Not built yet group (with Pi and Muse Code); provider-extras drew it under More engines and provider-list-more omitted it. provider-extras now has a Not built yet group, provider-list-more lists it after Muse Code, and the provider-extras description says so.
- Both sections had one `</div>` too many before `</main>` and one too few before `</section>`; moved, the DOM renders the same, and both are balanced for html.parser.

## Finding for the owner (not changed here)
239 sections of `engineer-designs.html` on main are unbalanced for html.parser by the same one-div slip (the whole Settings, Providers and Account families). Browsers repair it with the same DOM, so nothing renders wrong; a separate source fix would clear it. Only the sections these PRs change were made balanced.

## Method and results
Fresh headless Chrome profile per image and per theme, one image at a time. Each changed or new frame was viewed whole in Light, Dark and Dim after the last edit:
- #349: s-x-maint-updates-states, s-x-maint-updates-notify, s-x-maint-updates-notify-edge (9 images)
- #350: panel-launcher-menu, panel-launcher-crew, workflow-launcher, device-launcher, device-launcher-disabled, explorer-non-git, panel-tabs-narrow (21 images)
- #352: provider-list-more, provider-extras (6 images)

Seen: the Open file… row with its ⌘P right-aligned like ⌘D and ⌘J; Grok under its own Not found heading between Found, can't start and Not built yet; ZCode last in both lists; the Download update button secondary and Restart to update primary in every theme; the red release-changed banner; the spinner beside the disabled button while installing; no clipping, no row crowding.

Contrast, from rendered pixels (text colour against the dominant background in its box, headless Chrome, three themes). Changed or new text: ⌘P 5.10 Light, 6.20 Dark, 7.09 Dim; Open file… 10.05 / 10.77 / 11.15; Not found pill 5.74 / 6.86 / 7.79; Grok note 5.74 / 6.86 / 7.79; ZCode 18.42 / 17.37 / 15.32; Download update 9.59 / 10.16 / 10.37; Retry download 9.59 / 10.16 / 10.37; Restart to update (enabled) 18.88 / 21.00 / 17.00; error banners 16.95 / 16.27 / 13.84; version lines 5.74 / 6.86 / 7.79. The lowest text in any frame is unchanged from main (compared text by text, none got worse): dimmed items by design (Nightly Planned 2.32 Light, a disabled Download update or Restart to update 2.27 to 3.88, the Changes entry greyed out for a folder with no Git 2.27, the composer's High 2.46).

Overflow, clip and overlap scan, per frame and theme (text ranges per line, menu text compared with menu text, text under an open menu excluded): none clipped outside its window, none overflowing without an ellipsis, none overlapping. Proof it can fail: a span of text injected over the real first heading or caption of each frame was flagged in all 36 frame and theme runs.

Sections balanced (html.parser depth tracking): every changed and new section balanced. Bytes outside the changed and new sections identical to main except the #349 TOC links and screen count.
