# Pass 210: the 16 device-* frames judged in pass 208, the terminal-input component and the GitLab detail State row

Built by `kit/fix_engineer_pass_210.py` (standalone like pass 208: edits `artifacts/engineer-designs.html` and `artifacts/components.html` in place, idempotent, second run prints "already applied", counts asserted, bytes outside the changed sections identical, section ids and order stable, `html.parser` balance of each changed section 0 bad / 0 open). The app was read only with `git fetch` and `git show` on origin/main `b253ab1e7` (29 Nov 2026).

## Method

- Each frame: read the claim, then the service half (`crates/orbyn-core/src/devices/{mod,tests}.rs`, `crates/orbynd/{src/routes,tests}/devices.rs`, `docs/devices.md`) and the web half (`web/src/features/devices/*`, `web/src/features/panels/*`) with the named web test.
- Rules used: Planned becomes Beta only where the web draws it and a named web test covers it; service-only is said as such; a narrow layout with no width test (jsdom measures none) is Planned for layout; a drawn control no web test opens stays Planned (pass 208 precedent: `issues-gitlab-list`). Beta stays Beta where both hold.
- Service half, all 16 frames: built and tested against fake `adb`, `emulator` and `xcrun` programs (`devices/tests.rs`, `orbynd/tests/devices.rs`); never run against a real device (docs "Not verified"). The web half runs in jsdom against the web's mock service. Both are said in every changed caption.
- Every web test title and Rust test name quoted in a changed caption was checked to exist at `b253ab1e7` (scripted search of the archived tree: 0 missing apart from three UI strings, not test titles: the hints line, "Pasted N lines, M characters" and "Working on …").

## Device frames (16): 15 fixed, 1 kept

| Frame | Verdict | Label | Evidence and change |
| --- | --- | --- | --- |
| `device-launcher-disabled` | fixed | Beta | 404 row, platform sentence, other failure leaves the row out, phone hides it, Crew views Planned: `PanelHost.devices.test.tsx` (4 titles) and `PanelHost.tabs.test.tsx` "shows Crew views in the launcher as Planned, before Open file…, and opens nothing". Stale "service not built" replaced. "A service without the route" now says older than the route (the service always answers it). "No device tools were found on this computer." (`api.ts`) has no test, said |
| `device-none` | fixed | Beta | "shows the no-device state, without a Create a device button"; "shows the platform message when no device is listed and a platform is unavailable". Wrong claim: a missing platform's sentence does not replace "No devices are listed."; the panel draws both (`DevicesPanel.tsx`, `DevicesPanel.test.tsx` expects both) |
| `device-running` | fixed | Beta | iOS toolbar and Planned pills match `DeviceView.tsx`; tests "draws a running device with the toolbar the service lists", the iOS one in `DevicesPanel.test.tsx`, `DeviceLive.test.tsx` "keeps the live screen Planned in production while the built toolbar keeps working". Added the service side: it refuses Rotate on iOS and does press Home there (`button_sends_home_on_ios`; detail lists screenshot, button, power_off), the web keeps Home Planned |
| `device-tabs` | fixed | Beta | tab tests in `DevicesPanel.states.test.tsx` (open two, close, rename, float). No test chooses Setup and tools… or Shut down from the tab menu, said. Claims about the menu items, per-person prefs and "no per-thread tabs" hold (`DeviceTabs.tsx`, `DevicesPanel.tsx`) |
| `device-menu` | fixed | Beta to **Planned** | items match `DevicesPanel.tsx` (Setup and tools…, Tool versions…, Agent access… Planned disabled, All devices). No web test opens the Devices menu or chooses any item, so Planned |
| `device-narrow-panel` | fixed | Beta to **Planned** for layout | CSS supports the claims (`devices.css`: tab row overflow-x auto, toolbar flex-wrap). "keeps the controls inside a phone-width panel" sets 320 px but only asserts the toolbar is visible, jsdom measures nothing |
| `device-panel-list-narrow` | fixed | Beta to **Planned** for layout | grid row with a wrapping name column (`devices.css`); no width test. The list itself is tested |
| `device-platform-unavailable-ios` | fixed | Beta | "shows the iOS sentence while Android devices stay listed"; "shows the platform's own sentence when an action on its missing tools fails" (runs the Android case); service `a_missing_xcrun_leaves_android_working`, `an_action_on_a_missing_tool_is_tool_missing` (Android case; iOS uses the same `tool_missing_message`) |
| `device-platform-unavailable-both` | fixed | Beta | "keeps the list and both platform sentences when no platform is available and setup is Planned"; service `a_missing_android_tool_leaves_ios_working`, `a_missing_xcrun_leaves_android_working`. Wrong claim "the service answered, so the Devices tab is there": with no setup client (production) the launcher row is disabled (`PanelHost.tsx` `devicesShown = ready && enabled`, `api.ts`), so this list is reached only by an open panel or Back to devices after the setup hub |
| `device-action-not-booted` | fixed | Beta | service `a_shutdown_device_is_not_booted` (409); web `it.each` "shows the service's own sentence for a failed action (%s)" (device_not_booted) and "shows the service's message on a failure, and Try again repeats the same write once". The tests fail a Fold write, the picture a screenshot; the sentence is built the same way (`DeviceView.tsx`), said |
| `device-action-timeout` | fixed | Beta | `a_timed_out_action_is_tool_timeout` (504, 12 s action / 15 s screenshot constants in `mod.rs`); same web tests (tool_timeout) |
| `device-action-too-large` | fixed | Beta | `an_output_over_one_mib_is_tool_output_too_large` (413), `a_screenshot_over_sixteen_mib_is_tool_output_too_large`; same web tests (tool_output_too_large) |
| `device-tool-versions-checking` | **kept** | Planned | every claim holds: only title, disabled "Checking…" button, "Checking…" line, Back to devices at the end (`ToolVersions.tsx`); production has no version check (`planned.ts`, docs "Planned service pieces"); `SetupHub.test.tsx` "keeps the version labels while a check runs" and "says tool versions are Planned without drawing rows in production" |
| `device-fold-working` | fixed | Planned to **Beta** | service `fold_runs_the_emulator_command_and_reads_the_posture_back` etc.; web "disables every control while a write runs", "sends one write per click, and a second click while one runs sends nothing", "guards against two clicks in the same tick: one write, even before the panel redraws". The "Working on …" line is in `DeviceView.tsx` but no test reads it, said. Picture redrawn (below) |
| `device-fold-unfolded-again` | fixed | Planned to **Beta** | "folds and unfolds with one write each and shows the posture the service returned" (Open · 180° after Unfold). Wrong claim: "keyboard focus stays on the button": Fold and Unfold are different buttons (`key={label}`), the Unfold button leaves the row; nothing manages or tests focus; the picture's focus ring removed. Picture redrawn |
| `device-fold-narrow` | fixed | Planned for layout | same fold tests; `.dev-rail` flex-wrap; no width test. Picture redrawn |

Redrawn pictures (`device-fold-working`, `-unfolded-again`, `-narrow`): they drew an older design (Planned pill, no tab row, posture right-aligned, a rail beside the device). They now draw what `DevicesPanel.tsx` and `DeviceView.tsx` draw: Beta pill, tab row ("Pixel Fold", ⋯, ×, +), bar "Pixel Fold  Running  Open · 180°", the last screenshot in the bordered stage (a sketch; the live screen is Planned), the toolbar as a row under it (Back, Home, Recents, Rotate, Screenshot, Power off, separator, Fold, Hinge angle; all disabled while a write runs), the "Working on Pixel Fold…" line only while busy, the four Planned pills. The Refresh button is no longer drawn disabled (only the panel's own shutdown write disables it).

## `components.html` `terminal-input`: fixed, Planned to Beta

`TerminalInput.tsx` is mounted by `TerminalPanel.tsx` under a connected, not-observed terminal; 12 test files in `web/src/features/panels/terminal/input/`. Claims judged:

| Claim | Verdict |
| --- | --- |
| editor with cursor and selection | holds as a textarea with a painted layer; both are the browser's own |
| colours command, flags, strings, variables | partly: the command is bold, not coloured; flags `--color-info`, strings `--color-success`, variables `--color-warn` (`terminalInput.css`); `highlight.test.ts` "colours the command, its flags, strings and variables" |
| "Shell / Ask engine" switch, ↵ sends | wrong: three modes Suggest (default), Shell, Engine, a route chip (Shell, Prompt to X, Not sent) and a History button; ⌘/ cycles three modes. Picture redrawn |
| prompt `~/dir (branch) $`, "zsh · fix/login" at the right with a Planned pill | wrong: the prompt is `$`; the app draws no shell name or branch. Removed |
| key-chip footer (↵ Run, ⇧↵, → , ⇥, ⌃R) and "⌘/ Switch to Shell" | wrong: one note line plus "Enter runs · Shift+Enter new line · Tab complete · Ctrl+R history · Ctrl+/ mode" |
| lists open above the line, change it only when a row is chosen | holds (`.term-input-pop` bottom 100%; Tab or Enter on a row) |
| list with "Options for git commit", docs line, key row, 470 px | wrong: a plain list of word and description, up to 8 rows, the field's width; redrawn with `git st` (status, stash) as `completions.test.ts` "completes subcommands and flags" |
| locked switch (lock icon) when the engine is signed out or offline | wrong: modes stay selectable; the chip says Not sent with Try again, Sign in and Run in the shell instead |
| "a sentence in Shell mode is not run without asking when Ask engine is unavailable" | wrong as worded: Shell mode runs it as typed; Suggest and Engine do not run it in the shell when the engine is unavailable (`route.ts`) |
| grows to 8 lines | not verified; `rows` is 1 to 6, a paste over 4 lines or 2000 characters is held aside (`TerminalInput.test.tsx` "holds a long paste aside and runs it only on a second Enter") |
| contrast of the colours | not measured in the app; the picture uses this page's tokens (min 5.49 Light, 6.37 Dark, 6.92 Dim) |

The 20 `input-*` and `english-*` frames in Engineer Designs share this look; they were not judged here.

## `issues-gitlab-detail`: fixed (stays Planned)

Docs ("Issue writes and list controls", "As built, GitLab (R15 PR4)"): `update`, `state` and `candidates` are built for GitLab, `states` is Open and Closed on every GitLab detail. The app then draws (`IssueDetail.tsx`, `IssueStateMenu.tsx`) a "State: Open" button with a "Change the state" menu (Open marked, Closed), an Edit pencil on the description and + pickers for Assignees and Labels. The picture drew the Planned pill and none of those. Redrawn with the GitHub frame's pieces; caption says what the menu lists, that choosing Closed is one `state_event close` write and that GitLab has no "not planned" reason. Service tests named: `a_detail_offers_both_states_and_a_closed_issue_names_the_one_it_is_in`, `a_state_write_closes_and_reopens_and_answers_the_issue_read_back`, `an_edit_writes_only_the_fields_present_and_answers_the_issue_read_back`, `candidates_are_the_projects_labels_and_members_with_the_ids_a_write_takes`. The frame stays Planned: the web state and edit tests (`IssueEdit.test.tsx`) draw a GitHub issue against the mock; no web test draws a GitLab page.

## Not judged (same stale sentence, outside the 16)

25 other `device-*` frames still say "the service (Engineering 4) is not built" or "mock only": `device-launcher`, `-panel-list`, `-platform-unavailable`, `-reading-actions`, `-reading-failed`, `-reading-actions-failed`, `-panel-screenshot`, `-action-failed`, `-gone`, `-picker`, `-shutdown`, `-input-android`, `-rotate-landscape`, `-fold-picker`, `-fold-unfolded`, `-fold-folded`, `-fold-none`, `-fold-unreported`, `-fold-error`, `-fold-hinge`, `-fold-hinge-narrow`, `-tab-rename`, `-float`, `-float-docked-hint`, `-narrow-window`. The fold family (`-fold-unfolded`, `-folded`, `-hinge`, ...) still draws the older rail-beside-device picture. They need their own pass.

## Not verified

- No app run. Web tests use the web's mock service in jsdom; the service tests use fake `adb`, `emulator`, `xcrun`. Nothing ran against a real device, simulator or terminal, so "Beta" means drawn and tested that way.
- Pictures other than the five listed were not changed; the 12 caption-only device frames keep their pictures, which were scanned but not compared with the app pixel by pixel (the toolbar and bar of `device-running`, `-action-*`, `-narrow-panel` were read against `DeviceView.tsx` and agree).
- The app's terminal colour contrast, and whether the terminal field grows past 6 rows, were not checked.

## Checks

- By eye: all 5 changed pictures in Light, Dark and Dim (15 renders, `tools/frame-pixels.mjs`, scratch copy with `<meta charset="utf-8">`); 9 viewed whole, the panel crops of the Dark and Dim fold frames and `issues-gitlab-detail` Dark (half scale) on a contact sheet. The 12 caption-only frames have no changed picture and were scanned only.
- Scan (`tools/frame-contrast-overlap.mjs`, 17 frames, 3 themes, before and after, at the frames' own height and at 2600 px): min contrast 5.14 Light, 5.34 Dark, 5.94 Dim on the engineer page (the minimum is `device-launcher-disabled`, unchanged), 0 below 4.5; overlap, clip, outside and below findings identical before and after in every run; the injected-overlap proof is flagged. For `terminal-input` (patched scratch copy of the scan that reads `color(srgb …)`, which `color-mix` computes to): 5.49, 6.37, 6.92, 0 below 4.5, 0 overlap, clip and outside at both heights; the old picture's minimum was the same.
- `html.parser` balance of the whole engineer page 0 bad / 0 open before and after; components.html equal before and after (not clean for the parser, not worse); each changed section balanced.
- Idempotence: second run "already applied"; the in-place result equals the scratch build byte for byte; 16 engineer sections and 1 components section differ, nothing else.
