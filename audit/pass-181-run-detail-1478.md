# Pass 181: the run read and the refused-start sentences against merged app PR 1478 (KC6)

Page `artifacts/crew-designs.html`. Script `kit/fix_crew_pass_181.py`, exec'd last by `kit/crew.py` (after pass 177). 640 screens, ids, order, groups, titles unchanged, nothing removed; the page is regenerated, never hand-edited. Only 8 sections differ; everything outside them is byte-identical (asserted).

App read at origin/main `68db9759a` (merge of PR 1478, feature commit `caa6a953a`; git fetch then git show only; HEAD of repo/orbyn-engineering never moved; tests read, not run). Rule: Beta only where the web draws it and a named web test covers it. The web draws none of this (git grep in `web/src`: nothing calls `/api/crew/background/runs/{run_id}`, nothing but the generated type mentions `BackgroundRunDetail`, `watchModel.ts` `watchChangeRow` writes "Raised in Needs you." for every `needs_you` change and reads neither `reason` nor `reason_code`; `WatchPanel.tsx` draws no Open the run). Every frame stays Planned for the web part.

## What the service does (facts used)
- Change row: `reason` (fixed sentence) and `reason_code`, both absent unless a template start was refused. Seven codes and sentences from `refusal_sentence` (`crates/orbyn-core/src/crew/watch.rs`). Migration 87; old rows keep NULL.
- `disk_low` sentence is generic: "Not started: not enough free space. Free space and try again." A change row stores only the code. The not-started run keeps `reason_code` `disk_low` and its `review_reason` keeps the figures sentence (test `a_background_start_refused_for_low_disk_keeps_one_stopped_history_row`).
- Code mapping (`background_listeners.rs` `refusal_reason`): disk guard, untrusted folder, engine unavailable, run already running, any other policy denial -> `not_allowed`, NotFound -> `crew_gone`, else `refused`.
- `GET /api/crew/background/runs/{run_id}` -> `{ run, crew_id, name, template }`; `run` is the runs-list entry (id, crew_id, state, stop_reason, reason_code, turns_spent, minutes_spent, budget, review_waiting, review_reason, started_at, updated_at, ended_at). Unknown run: `not_found`; flag off: route not there.

## Per frame
| Frame | Change | Service tests cited (all in the caption) | Label |
| --- | --- | --- | --- |
| watch-could-not-start-reasons | picture: disk_low row now generic (no figures); pill title; "How to read this" last sentence (only the catch-all sends the person to the run list). Caption rewritten. Removed an unbacked claim that `refused` covers the daily budget and a full review queue (no test; policy denials map to `not_allowed`) | `crew::tests::background_watch`: `every_refusal_code_has_a_fixed_sentence_that_names_no_path_crew_or_command`, `a_refused_start_for_low_disk_records_the_code_and_sentence`, `..._with_no_engine_...`, `..._in_an_untrusted_folder_...`, `a_refused_start_when_the_project_is_gone_records_crew_gone`, `a_refused_start_that_settings_do_not_allow_records_not_allowed`, `a_refused_start_for_any_other_reason_records_the_catch_all_code`; run_in_progress by `a_template_watch_starts_one_run_and_nothing_while_nothing_changes` (asserts the code and sentence, line 515); `store::crew_formats_tests::migration_87_adds_a_refusal_code_to_watch_changes` | Planned (web) |
| background-run-detail | picture: first row "Watch" -> "Crew" (the read carries the crew's name, not that it is a watch), last "Crew" -> "Crew id"; pill title. Fields as in the read. Caption rewritten | `routes::crew_background_tests`: `a_run_read_returns_its_own_run_and_crew_over_http`, `the_run_read_is_hidden_with_the_crew_flag_off`, `a_not_started_run_reads_its_reason_code_over_http` | Planned (web) |
| watch-failing-template | two pill titles only (no pixel change, asserted); caption: stale "run route not built" and "no reason" sentences corrected, pass-173 note replaced | no_engine test, sentence test, migration test, run read test | Planned: the Could-not-start row and Open the run; rest stays Beta as before |
| kc4-low-disk-task-row, -mb, -narrow, lead-thread, background-run | caption only, stage identical (asserted): figures appear only in the lead's tool answer, the task row and the not-started run; the watch change row is generic. background-run: "page and its read are not built" -> read built, page not drawn | `background_start.rs` `a_background_start_refused_for_low_disk_keeps_one_stopped_history_row`; `disk.rs` `a_volume_below_the_floor_is_refused_with_its_free_space` | unchanged |

Not re-judged: the KC4 captions still open with "Planned, not built: the disk guard", which predates the merged guard (service tests above, web draws "Not started · Disk" in Recent runs). A separate KC4 pass should re-judge them; the pass-181 note in each says so.

## Tell Eng 1
1. `watchChangeRow` must use `change.reason` when `reason_code` is set: "Could not start <template>: <reason>" (template name from the crew). Today every `needs_you` row reads "Raised in Needs you." The Needs you row stays raised. Draw `reason` as sent; do not rebuild the sentences, and do not add free-space figures to `disk_low` (the row has none).
2. Add a web test per drawn sentence (or one table test over all seven) before any of this is called Beta.
3. Add the run read to `client.ts` and a run page that draws only `{ run, crew_id, name, template }`: State (+ stop reason, or "Not started · Disk" from `reason_code`), Ran at (`started_at`), Ended, Spent against `budget`, Review waiting, Crew (name), Template, Crew id. No log, tail or actions. The read does not say the crew is a watch.
4. Then bring back "Open the run" in the watch banner (WatchPanel.tsx) and update `watch.test.tsx` "draws no Open the run button ... until the run route exists".
5. Handle `not_found` (unknown run, or crew not stored) on the page.

## Who did what
DeepSeek calls: 0. This worker's harness forbids CLI inference processes, so `dsh-ask.sh` was not used; every picture change is an exact-string swap in the kit with asserted counts.

## Checks (local; CI off)
- `python3 kit/crew.py` twice: identical bytes (sha 4cc7cc62...); second exec of pass 181 says "already applied" and changes nothing. 640 screens; ids, order, groups, titles stable; 8 sections differ, outside sections byte-identical.
- Kit asserts: seven sentences equal the service's, in order; fact rows once each, no log/tail/button on the run page; W stage differs only in two title attributes; five KC4 stages identical; html.parser balance of the three changed stages equals before.
- By eye, whole frame, headless Chrome, fresh profile per theme, copy with `<meta charset="utf-8">`: 3 changed frames x Light, Dark, Dim rendered (9 images); looked at 3 (reasons Light, run detail Dark, failing-template Dim).
- Contrast from rendered pixels (`tools/frame-contrast-overlap.mjs`, 6000 px viewport so nothing reads as covered): 5 frames x 3 themes, 297 text rects per theme, none below 4.5; minimum 5.34 Light, 5.31 Dark, 5.51 Dim. Overlap, clip and outside-the-frame scans: none; the injected-overlap proof fires.

## Not verified
- The web was not built or run; no app test was run (names verified by reading origin/main).
- 6 of the 9 rendered images were not looked at by eye (automated scans only).
- That a daily-budget or review-queue refusal maps to `not_allowed` was not checked; the caption only drops the old claim.
- The mapping of "crew is turned off" to `not_allowed` is read from `refuse_background_start`, not from a named test.
