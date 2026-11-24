# Pass 165: label sweep (Beta only where the web draws it and a named web test covers it)

Page: `artifacts/crew-designs.html`. Script: `kit/fix_crew_pass_165.py`, exec'd last by `kit/crew.py` (after pass 164). 60 sections change; ids, order, groups and count (635) are stable and no frame is removed; every other section is asserted equal. App read only through `git show 83b5c345eb3a:<path>` and `git grep ... 83b5c345eb3a` on `repo/orbyn-engineering` (pin `83b5c345e`; HEAD never moved; origin/main moved from `98a453b5c` to `83b5c345e` while this ran, so everything was re-read at the second).

## What changed
- **kc10-notify-* (18):** the web has no caller of `POST /api/crew/needs-you/notify` (0 hits under `web/` and `desktop/`; the route and `crew_notify_tests.rs` exist in the service). All 18 titles gain " (Planned)"; `kc10-notify-what-notifies` gains the Planned chip (the only picture change); each caption says what is and is not built. Still Planned.
- **background-* (17 Beta, 2 narrow, 2 kept Planned):** see the table. Four things differ from the audit: (a) `background-create-daily-invalid` and four non-narrow range frames (`-range-per-run`, `-range-empty`, `-range-hours`, `-range-name-label`) were not unlabeled but carried a stale “Beta. The wording is proposed: the app turns Create off and says nothing”; the app now draws those sentences and tests assert them, so they say so; (b) `background-empty` is covered by `pages.test.tsx` (first view) and `background.test.tsx` “lists nothing without a git project…” (second), so it is Beta, not Planned; (c) `-range-narrow` carried the same stale sentence and is Planned for the layout; (d) `background-list` draws the header “Last run” while the app’s is “Last run or check”: said in the caption, picture not changed.
- **Narrow layouts (3):** `background-create-daily-narrow`, `background-create-daily-range-narrow`, `watch-setup-narrow`: Planned for the 520 px layout (no test names a window width; jsdom has no layout), Beta for the fields and words, said in a sentence, no pill. This reverses pass 159’s “not a Planned label” for `watch-setup-narrow`.
- **watch-asks:** stays Planned; caption names the built part (the Needs you row, disabled Open).
- **Pill frames (6):** each caption now opens by naming what its Planned pill(s) mark. `watch-failing-template` was also stale: at the pin `WatchPanel.tsx` draws no “Open the run” (watch.test.tsx “draws no Open the run button for a watch that started a template run, until the run route exists”); the picture still draws it under its Planned pill.
- **Re-pin:** the 20 watch frames and 14 background frames that cited `a74e23b7e` cite `83b5c345e`. Files changed between the two pins and read again: `Background.tsx`, `WatchPanel.tsx`, `watch.test.tsx`, `NeedsYouInbox.tsx`, `assemble.ts`, `assemble.test.ts`, `couldNotStop.test.tsx`; only the Open the run change touched a claim. Every curly-quoted test title and every snake_case Rust test name in the 60 captions was searched with `git grep -F` at the pin: all found (the misses are picture quotes, not test names). `lessons-card-hidden-by-cap` also cites `a74e23b7e`; it is not a KC6 frame and is left alone.

## Per-frame table
| Frame | Before | After | Evidence |
| --- | --- | --- | --- |
| `watch-needsyou` | Beta, pin a74e23b7e | Beta, pin 83b5c345e | pin only: cited test names re-found at the pin |
| `watch-asks` | caption said only Re-run is Planned; built part not named | Planned; names the built Needs you row | assemble.ts mainItems; frames.test.ts “a main row has only a disabled Open…”; inbox.test.tsx “lists held commands, the break on main…” |
| `background-list` | no label | Beta, test named | pages.test.tsx “lists each crew with its trigger…”; background.test.tsx “lists the repo's crews by name…” (header “Last run or check” vs picture “Last run”) |
| `background-templates` | no label | Beta, test named | pages.test.tsx “offers the four templates and the four triggers…” |
| `background-new` | no label | Beta, test named | background.test.tsx “creates a crew from a template, named for it and off, and lists it”, “sends the form's default daily budget…”, “shows the route's refusal under the name field…”, “offers Watch with its command…” |
| `background-new-label` | no label | Beta, test named | background.test.tsx “creates an issue-label crew…”, “replaces Name and Label hints…”, fieldOf test |
| `background-new-schedule` | no label | Beta, test named | background.test.tsx “opens the Flaky test template on its schedule…”, “replaces Every N hours' own hint…”, fieldOf test |
| `background-create-daily-max` | no label | Beta, test named | background.test.tsx runs/turns-a-day/per-run range tests, one field at a time |
| `background-create-daily-min` | no label | Beta, test named | background.test.tsx runs/turns-a-day/per-run range tests, one field at a time |
| `background-create-daily-invalid` | stale “Beta. The wording is proposed…” (app now draws it) | Beta, test named | background.test.tsx “shows the range under Runs a day…” and “…Turns a day…” |
| `background-create-daily-range-per-run` | stale “Beta. The wording is proposed…” (app now draws it) | Beta, test named | background.test.tsx “shows the run budget ranges under Turns and Minutes” |
| `background-create-daily-range-empty` | stale “Beta. The wording is proposed…” (app now draws it) | Beta, test named | background.test.tsx Runs a day and Turns a day range tests (empty, 1.5) |
| `background-create-daily-range-hours` | stale “Beta. The wording is proposed…” (app now draws it) | Beta, test named | background.test.tsx “replaces Every N hours' own hint with its range…” |
| `background-create-daily-range-name-label` | stale “Beta. The wording is proposed…” (app now draws it) | Beta, test named | background.test.tsx “replaces Name and Label hints with their ranges…” |
| `background-create-daily-range-narrow` | stale “Beta. The wording is proposed…” (app now draws it) | Planned (layout), Beta (fields), no pill | no test names 520 px; sentences covered as per-run, empty, invalid |
| `background-create-daily-refused-runs` | no label | Beta, test named | background.test.tsx “shows the service's refusal under %s…” (Runs a day), fieldOf test |
| `background-create-daily-refused-turns` | no label | Beta, test named | background.test.tsx “shows the service's refusal under %s…” (Turns a day), fieldOf test |
| `background-create-daily-narrow` | no label | Planned (layout), Beta (fields), no pill | no test names 520 px; fields covered as refused-turns |
| `background-triggers` | no label | Beta, test named | pages.test.tsx same test; background.test.tsx “says each trigger the way the designs do”, “lists what each trigger is set to…”, “says a dependency update trigger is configured…” |
| `background-runs` | no label | Beta, test named | pages.test.tsx “lists recent runs, a budget stop as Stopped and not Failed”; background.test.tsx “lists the repo's crews…” |
| `background-empty` | no label | Beta, test named | pages.test.tsx “says what a background crew is, and offers the templates, when there are none”; background.test.tsx “lists nothing without a git project…” |
| `background-narrow-panel` | Planned (title, caption, pill) | Planned, now says why | BackgroundCards exported and tested (pages.test.tsx “is a small card per crew in the 320 px panel”) but mounted by no screen (git grep) |
| `background-budget-stopped` | Planned (title, caption, pill) | Planned, now says why | StoppedBudgetItem exported and tested (pages.test.tsx) but mounted by no screen (git grep) |
| `watch-setup` | Beta, pin a74e23b7e | Beta, pin 83b5c345e | pin only: cited test names re-found at the pin |
| `watch-setup-template` | Beta, pin a74e23b7e | Beta, pin 83b5c345e | pin only: cited test names re-found at the pin |
| `watch-setup-error` | Beta, pin a74e23b7e | Beta, pin 83b5c345e | pin only: cited test names re-found at the pin |
| `watch-setup-refused` | Beta, pin a74e23b7e | Beta, pin 83b5c345e | pin only: cited test names re-found at the pin |
| `watch-setup-narrow` | Beta, layout called “a limit of the evidence” | Planned (layout), Beta (fields), no pill | no test names 520 px; fields covered as watch-setup |
| `watch-setup-saved` | Beta with Planned pill(s) the caption did not name up front; pin a74e23b7e | Beta except named pill(s); pin 83b5c345e | 3 pills: count line, “A watch makes no model call”, “The first check is a baseline” (none asserted) |
| `watch-list` | Beta with Planned pill(s) the caption did not name up front; pin a74e23b7e | Beta except named pill(s); pin 83b5c345e | 2 pills: count line, “A watch makes no model call” (neither asserted) |
| `watch-passing` | Beta, pin a74e23b7e | Beta, pin 83b5c345e | pin only: cited test names re-found at the pin |
| `watch-failing` | Beta, pin a74e23b7e | Beta, pin 83b5c345e | pin only: cited test names re-found at the pin |
| `watch-failing-baseline` | Beta, pin a74e23b7e | Beta, pin 83b5c345e | pin only: cited test names re-found at the pin |
| `watch-failing-template` | Beta with Planned pill(s) the caption did not name up front; pin a74e23b7e | Beta except named pill(s); pin 83b5c345e | 1 pill: “Open the run”; WatchPanel.tsx no longer draws it; watch.test.tsx “draws no Open the run button…” |
| `watch-still-failing` | Beta with Planned pill(s) the caption did not name up front; pin a74e23b7e | Beta except named pill(s); pin 83b5c345e | 1 pill: “Checks that found the same result… are not listed.” (not asserted) |
| `watch-recovered` | Beta, pin a74e23b7e | Beta, pin 83b5c345e | pin only: cited test names re-found at the pin |
| `watch-paused` | Beta, pin a74e23b7e | Beta, pin 83b5c345e | pin only: cited test names re-found at the pin |
| `watch-paused-passing` | Beta, pin a74e23b7e | Beta, pin 83b5c345e | pin only: cited test names re-found at the pin |
| `watch-paused-failing` | Beta, pin a74e23b7e | Beta, pin 83b5c345e | pin only: cited test names re-found at the pin |
| `watch-paused-could-not-run` | Beta with Planned pill(s) the caption did not name up front; pin a74e23b7e | Beta except named pill(s); pin 83b5c345e | 1 pill: fact “One row, raised after the third check in a row” (not asserted) |
| `watch-command-error` | Beta with Planned pill(s) the caption did not name up front; pin a74e23b7e | Beta except named pill(s); pin 83b5c345e | 1 pill: fact “One row, raised after the third check in a row” (not asserted) |
| `watch-history` | Beta, pin a74e23b7e | Beta, pin 83b5c345e | pin only: cited test names re-found at the pin |
| `kc10-notify-question` | Planned caption; title has no suffix; chip yes | Planned; title “(Planned)”; chip yes | no web caller of POST /api/crew/needs-you/notify |
| `kc10-notify-question-long` | Planned caption; title has no suffix; chip yes | Planned; title “(Planned)”; chip yes | no web caller of POST /api/crew/needs-you/notify |
| `kc10-notify-question-hidden` | Planned caption; title has no suffix; chip yes | Planned; title “(Planned)”; chip yes | no web caller of POST /api/crew/needs-you/notify |
| `kc10-notify-approval` | Planned caption; title has no suffix; chip yes | Planned; title “(Planned)”; chip yes | no web caller of POST /api/crew/needs-you/notify |
| `kc10-notify-merge` | Planned caption; title has no suffix; chip yes | Planned; title “(Planned)”; chip yes | no web caller of POST /api/crew/needs-you/notify |
| `kc10-notify-review` | Planned caption; title has no suffix; chip yes | Planned; title “(Planned)”; chip yes | no web caller of POST /api/crew/needs-you/notify |
| `kc10-notify-watch-failing` | Planned caption; title has no suffix; chip yes | Planned; title “(Planned)”; chip yes | no web caller of POST /api/crew/needs-you/notify |
| `kc10-notify-start-refused` | Planned caption; title has no suffix; chip yes | Planned; title “(Planned)”; chip yes | no web caller of POST /api/crew/needs-you/notify |
| `kc10-notify-task-stopped` | Planned caption; title has no suffix; chip yes | Planned; title “(Planned)”; chip yes | no web caller of POST /api/crew/needs-you/notify |
| `kc10-notify-task-lost` | Planned caption; title has no suffix; chip yes | Planned; title “(Planned)”; chip yes | no web caller of POST /api/crew/needs-you/notify |
| `kc10-notify-digest` | Planned caption; title has no suffix; chip yes | Planned; title “(Planned)”; chip yes | no web caller of POST /api/crew/needs-you/notify |
| `kc10-notify-grouped` | Planned caption; title has no suffix; chip yes | Planned; title “(Planned)”; chip yes | no web caller of POST /api/crew/needs-you/notify |
| `kc10-notify-what-notifies` | Planned caption; title has no suffix; chip NO | Planned; title “(Planned)”; chip yes (added) | no web caller of POST /api/crew/needs-you/notify |
| `kc10-notify-settings` | Planned caption; title has no suffix; chip yes | Planned; title “(Planned)”; chip yes | no web caller of POST /api/crew/needs-you/notify |
| `kc10-notify-settings-off` | Planned caption; title has no suffix; chip yes | Planned; title “(Planned)”; chip yes | no web caller of POST /api/crew/needs-you/notify |
| `kc10-notify-settings-denied` | Planned caption; title has no suffix; chip yes | Planned; title “(Planned)”; chip yes | no web caller of POST /api/crew/needs-you/notify |
| `kc10-notify-settings-system-off` | Planned caption; title has no suffix; chip yes | Planned; title “(Planned)”; chip yes | no web caller of POST /api/crew/needs-you/notify |
| `kc10-notify-settings-denied-narrow` | Planned caption; title has no suffix; chip yes | Planned; title “(Planned)”; chip yes | no web caller of POST /api/crew/needs-you/notify |

## Evidence
- Rebuild twice: same bytes; a second exec in one namespace prints "already applied" and leaves the sections equal.
- Asserts in the script: counts, ids, order, groups; titles equal except the 18 kc10 suffixes; stages byte-identical except `kc10-notify-what-notifies` (old stage plus the one chip); no changed caption keeps `a74e23b7e` or “Beta. The wording is proposed”; no raw angle bracket in a caption.
- html.parser: 0 mismatched, 0 unclosed in all 60 changed stages.
- By eye: `kc10-notify-what-notifies` whole frame in Light, Dark and Dim (fresh headless Chrome per theme): the chip ends the first line, nothing clipped or moved.
- `tools/frame-contrast-overlap.mjs` on that frame (and kc10-notify-question): minimum contrast 5.47 (Light), 6.85 (Dark), 7.76 (Dim); below 4.5: 0; overlap, clip, outside: 0; injected-overlap proof flagged.
- `node --test tools/pr-preview/sections.test.mjs`: 4 pass.
- Not verified: the app was not run and no web or Rust test was run; "a test covers it" means the named test's source asserts it, read at the pin, not that it passes. The 520 px layouts and the Crew chrome around the background pages were not checked against the app. Pictures other than the one chip were not touched, so the `background-list` header mismatch and any other picture-versus-app difference stay.
