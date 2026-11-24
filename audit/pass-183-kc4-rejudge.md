# Pass 183: the kc4-low-disk-* frames re-judged against the merged disk guard

Page `artifacts/crew-designs.html`. Script `kit/fix_crew_pass_183.py`, exec'd last by `kit/crew.py` (after pass 182). 640 screens, ids, order, groups unchanged, nothing removed; the page is regenerated, never hand-edited. Only the 13 kc4-low-disk-* sections differ (3 titles gain " (Planned)"); everything else is byte-identical (asserted). Captions no longer open with "Planned, not built: the disk guard".

App read at origin/main `7bf761bcb` (`git fetch` then `git show` only, HEAD of repo/orbyn-engineering never moved; tests read, not run).

Rule: Beta only where the web draws it and a named web test covers it; else Planned with a pill on the unbuilt part.

## What is built (facts used)
- Service: `crew/start.rs` `refuse_low_disk` runs in `crew_start` before anything is stored; `low_disk_reason` gives "Not started: {free} free, Crew needs {floor} GB. Free space and try again."; `free_text` writes GB to one decimal (rounded down, from 1 GB up) and whole MB below 1 GB. Floor = preference `crew_min_free_gb`, whole GB 1 to 500, default 5, one error text "Enter a number from 1 to 500.", each change audited (`crew.disk_floor.set`). `CrewError` carries `code` disk_low, `free_bytes`, `floor_gb`. A background start the guard refuses keeps one stopped run (`reason_code` disk_low, `review_reason` = the sentence, nothing spent, audit `crew.background.run.refused`); a watch's firing keeps the same run beside its change row, whose own row stores only the code and reads the generic sentence (`crew/watch.rs`).
- Web: `CrewDiskFloor.tsx` (+ test, css) is the Settings floor row, drawn by `CrewSettings.tsx` before Worker provider. `backgroundModel.ts` + `Background.tsx` draw the "Not started · Disk" run row. `tool.ts` + `ToolTrail.tsx` + `CrewToolBlock.tsx` draw the lead's refused `crew_start` ("Start task: ...", chip "Not started", sentence from the numbers). `needsyou/assemble.ts` + `NeedsYou.tsx` draw a could-not-start row from optional card fields `code`, `free_bytes`, `floor_gb`.
- Not built: no service type sends those three fields on a card. `FlowCard` and `NeedsYouItem` have none; only `CrewError` does. The guard refuses before a task is stored, so a refused start leaves no task and no could-not-start card. Only `web/mock/board.ts` (scenario `crew-could-not-start-disk`) puts the fields on a card.

## Per frame
| Frame | Label | Picture change | Service tests cited | Web tests cited |
| --- | --- | --- | --- | --- |
| kc4-low-disk-task-row | Planned (title gains " (Planned)") | Planned pill moves from the Crew page header to each row's "Could not start" | `crew/tests/starts.rs` `a_start_under_the_disk_floor_is_refused_with_the_free_space` (nothing started, so no card); `crew/tests/flow_board.rs` `a_could_not_start_card_carries_its_own_refusal` (the card that does exist, never the disk sentence) | `needsyou/couldNotStart.test.tsx` "a task refused for low disk" (4 tests) and "writes the disk sentence for a disk_low row in the inbox, with the muted line and Dismiss only", all read from the mock card |
| kc4-low-disk-task-row-mb | Planned (same) | same | `crew/tests/disk.rs` `free_space_is_written_as_whole_mebibytes_or_tenths_of_a_gibibyte` | `couldNotStart.test.tsx` "writes free space in whole MB below 1 GB and the floor in whole GB"; `tool.test.ts` "writes GiB to one decimal, rounded down, and whole MiB below a GiB" |
| kc4-low-disk-task-row-narrow | Planned (same) | the two card pills now say what is unbuilt | as task-row | `couldNotStart.test.tsx` "draws Dismiss only on the narrow card, and no engine line", "reads kind, the task's name as the title, then the reason, and never the engine in the name's place" |
| kc4-low-disk-lead-thread | Beta | Planned pill on the tool row removed | `starts.rs` `a_start_under_the_disk_floor_is_refused_with_the_free_space` (code, both numbers, sentence, 640 MB case, nothing started); `disk.rs` `a_volume_below_the_floor_is_refused_with_its_free_space` | `ToolTrail.test.tsx` "draws a refused crew start as Start task, with Not started and the disk sentence from the numbers, never the answer's sentence", "still writes the disk sentence when a refused crew start's own message is empty"; `tool.test.ts` "reads the code and the numbers, never the sentence" |
| kc4-low-disk-background-run | Beta | Planned pill on the Recent runs header removed ("Preview" chip stays); stale "audit row only, no run row" sentence gone | `background_start.rs` `a_background_start_refused_for_low_disk_keeps_one_stopped_history_row`; `background_watch.rs` `a_refused_start_for_low_disk_records_the_code_and_sentence`; `routes/crew_background_tests.rs` `a_not_started_run_reads_its_reason_code_over_http` | `background.test.tsx` "A background start the disk guard refused (KC4, ...)": row, last-run cell, fallback sentence, unknown code stays Stopped, nothing until a run carries the code |
| kc4-low-disk-floor-setting | Beta | title pill removed; field drawn as `crewDiskFloor.css` (64 px, sunken, no border, right-aligned) | `preferences.rs` `a_crew_disk_floor_defaults_to_five_gigabytes`, `a_crew_disk_floor_is_whole_gigabytes_from_one_to_five_hundred` | `CrewDiskFloor.test.tsx` "shows the stored default 5, the help line and a text field with GB and Save, with Planned gone", "is a row of Settings > Crew, before Worker provider" |
| kc4-low-disk-floor-error-empty / -text / -zero / -large | Beta | same; no red border on the field (the app draws none); no `aria-invalid` | `preferences.rs` same range test (the service refuses the same values with the same sentence) | `CrewDiskFloor.test.tsx` "refuses %s (%s): the one sentence under the row and no write" (empty, five, 0, -2, 600, 5.5, "5 GB") |
| kc4-low-disk-floor-saved | Beta | same; "Saved" without the check icon (the app draws plain text) | `preferences.rs` `a_crew_disk_floor_cannot_be_cleared_and_a_change_is_audited`, `a_refused_batch_leaves_no_floor_change_in_the_audit_log` | "writes a valid whole number, keeps the typed value and says Saved with Save off" |
| kc4-low-disk-floor-save-failed | Beta | same | n/a | "keeps the typed value and Save on when the save fails, shows the service's own words, and leaves the floor unchanged" |
| kc4-low-disk-floor-narrow | Beta (layout not asserted) | same | n/a | words and behaviour as above; the 640 px arrangement is `crewDiskFloor.css` `@media (max-width: 640px)`, and no test measures it |

Figures (pass 181 rule): they appear in the lead's answer and in a not-started run's `review_reason`. They do not appear in the watch change row (generic sentence), and they do not appear on a task row either: the pass 181 note listed "the Could-not-start task row" among the places the service keeps them, which the current service does not do. The captions of the three task-row frames say so ("This corrects the pass 181 note").

Not touched: `watch-could-not-start-reasons` and `background-run-detail` (pass 181), the other Settings rows in the floor frames (the Independent oracle Planned pill belongs to that row).

## Tell Eng 1 (web)
1. The could-not-start disk branch (`assemble.ts` `couldNotStartItems`, `diskLowOf(card)`) reads `code`, `free_bytes`, `floor_gb` that no service type sends. Either the service sends them (see Tell Eng 2) or the branch is dead code; until then the three task-row frames stay Planned.
2. Narrow card: the muted "No worker ran. Nothing was removed to make room." line is drawn in the kind line's own type (class `ny-k`); the frame keeps the quieter muted line. Words are identical.
3. Floor field: the app draws no invalid border and no icon on "Saved"; the frames now match the app. If a red border or a check was wanted, that is a design change to raise with the Designer, not a frame fix.
4. The save-failed sentence in the frame is the test's mocked message; the page shows whatever message the failure carries.

## Tell Eng 2 (service)
1. A disk refusal stores no task, so the person's Needs you inbox never lists it; the lead's tool answer is the only place a person-facing worker start shows it (and the not-started run for a background crew). If a Needs you row is wanted, the service must raise an item with `code`, `free_bytes`, `floor_gb` (or the sentence). Otherwise the row design can be retired.

## Tell Eng 3 (tests)
1. No web test measures the 640 px floor layout.
2. No test passes a real service answer through the thread timeline; the web tests build the `crew_start` answer by hand in the shape `starts.rs` asserts.
3. The listener test (`background_watch.rs`) starts a watch crew; no test fires a `ci_failure` trigger into a disk refusal, though the frame's trigger wording is the web's `STARTED_BY` map.

## Who did what
DeepSeek calls: 0. Every picture change is an exact-string swap or a pill removal in the kit with asserted counts; this worker's harness forbids CLI inference processes, so `dsh-ask.sh` was not used.

## Checks (local; CI off)
- `python3 kit/crew.py` twice: identical bytes; a second exec of pass 183 in the same namespace says "already applied". 640 screens; ids, order, groups stable; 13 sections differ, 3 titles gain " (Planned)".
- Kit asserts: every replacement count; html.parser balance of each changed stage equals before; no old "Planned, not built" caption left; every Beta caption opens with "Beta" and no Beta title says Planned; no raw angle bracket or em dash in a caption.
- Rendered in headless Chrome, fresh profile per theme, copy with `<meta charset="utf-8">`: 13 frames x Light, Dark, Dim = 39 images. Looked at by eye, whole frame or the changed region: task-row Light, task-row-mb Dark, task-row-narrow Dark, lead-thread Dim, background-run Light, floor-setting Light (whole), floor-error-empty Dark (whole), floor-narrow Dim (whole), floor-error-text Light, floor-error-zero Dim, floor-error-large Dark, floor-saved Dim and floor-save-failed Light (crops of the row). The other 26 images were not looked at (automated scans only).
- Contrast from rendered pixels (`tools/frame-contrast-overlap.mjs`, 6000 px viewport): 13 frames x 3 themes, about 1100 text rects per theme, none below 4.5; minimum 5.34 Light, 5.69 Dark, 6.18 Dim. 18 disabled-Save rects per theme are skipped as dimmed on purpose. Overlap, clip and outside-the-frame scans: zero entries in new and old (the injected-overlap proof fires, 0 to 3).
- Caption-only frames: none (all 13 pictures changed).

## Not verified
- The web and the service were not built or run; no app test was run (names verified by reading origin/main).
- 26 of the 39 final images were not looked at by eye.
- The real thread timeline for a refused `crew_start` (see Tell Eng 3).
- That a `ci_failure` firing, not only Run now and a watch, keeps the not-started run: the shared start function says so (`background_start.rs`), no test names it.
