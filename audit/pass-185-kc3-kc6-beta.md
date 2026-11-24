# Pass 185: KC3 and KC6 frames flipped to Beta against the merged web (app main 2d54657a7)

Page `artifacts/crew-designs.html`. Script `kit/fix_crew_pass_185.py`, exec'd last by `kit/crew.py` (after pass 183). 640 screens, ids, order and groups unchanged, nothing removed; the page is regenerated, never hand-edited. Only 11 sections differ: 5 pictures redrawn, 6 title-or-caption-only (their stage DOM is asserted and hashed identical). Everything outside those 11 is byte-identical (asserted by the kit and checked by the stage hashes below).

App read at origin/main `2d54657a7` (merge of #1500; the KC3 web work is #1485, #1492, #1493 and the KC6 web work is #1499). `git fetch` then `git show` only; HEAD of repo/orbyn-engineering never moved; tests read, not run. Rule: Beta only where the web draws it and a named web test covers it; else Planned with a pill on the unbuilt part. `web/tools/pr-preview/catalog.mjs` maps exactly the seven frame ids flipped here to built screens.

Version: Crew Designs v149 (v148 is live at 21f05ae5; publish the same file path after merge).

## What merged (facts used)

- #1485 `feat/web-kc3-board`: `board/model.ts` gains `workingLine` ("Working", "Working · checks running", "Working · retrying after a failed check", "Working · fixing a review finding") and `waitingLine` ("Asked you a question · " + the card's reason, "The merge waits for you", the card's reason for `manual_check`); `BoardView.tsx` draws both and the empty Needs you column sentence. `board/kc3.test.tsx` (7 tests), `board/model.test.ts`.
- #1492 `feat/web-kc3-dashboard`: `Dashboard.tsx` `RightNow` draws the two live tiles with their kinds, why rows and lines ("This repository only. The Inbox may list more.", "None of them waits for you", the zero lines, and ". Showing the newest workers only." when the read is truncated); no Idle tile; rows only from the live counts. `dashboard/rightNow.test.tsx` (6 tests), `dashboard/model.test.ts`.
- #1493 `feat/web-kc3-map`: `map/model.ts` gains `workerState` (Working replaces Running and Verifying), `whyLine` and `crewSummary` ("4 workers · 3 working · 1 needs you", no idle count); `MapView.tsx` draws them on the tree card and the list row. `map/kc3.test.tsx` (4 tests). #1500 fixes the mock scenario so that test's numbers hold.
- #1499 `feat/web-kc6-open-run`: `RunPanel.tsx` + `backgroundModel.ts` `runDetailView` draw the run's eight rows from the one read; `WatchPanel.tsx` brings back "Open the run"; `watchModel.ts` `watchChangeRow` writes "Could not start <template>: <sentence>" from `change.reason`. `run.test.tsx` (5 tests) and `watch.test.tsx` ("offers Open the run for a watch that started a template run, once the read holds that run").
- Service tests cited in the captions are the ones read in pass 181/183 (background_watch.rs, flow_board.rs, dashboard.rs, working.rs, flow/map.rs) plus the run read's `crew_background_tests.rs` at 68db9759a.

## Per frame

| Frame | New state | Picture | Named web test |
| --- | --- | --- | --- |
| needs-one-source-board | Beta | unchanged (asserted): two cards keep their Planned pills because the field has no held-command or review-waits kind; docs/match-kit.md #1485 says the frame draws more than the build | board/kc3.test.tsx "draws the sentence each needs-you kind gives, with the question in its line", "falls back to the card's reason for a kind it does not know and for no kind" |
| needs-one-source-working-board | Beta | unchanged (asserted): "Working · retrying after a failed check", "Working · checks running", the empty-column sentence | board/kc3.test.tsx "draws the retry and verifying lines the working frame carries", "draws every Working line on its card, and none on a card whose worker owns nothing", "says nothing waits for you in an open Needs you column with no card" |
| needs-one-source-dashboard | Beta | redrawn to the built row: Needs you 2 (Asked a question 1, A merge that waits 1) and Working 2 (Checks running 1, Retrying after a failed check 1) with "This repository only. The Inbox may list more." and "None of them waits for you"; the Idle tile and the two rows the field has no kind for are removed; grid 3 -> 2 columns | dashboard/rightNow.test.tsx "draws the two live tiles with their words, rows and samples", "draws zeroes with no rows and its own lines when nothing waits and no worker works", "says the working list is cut when the live read is truncated, and not for waits", "draws no row and no error when an older service sends no live block" |
| needs-one-source-working-not-idle | Beta | redrawn to the crew-map-working scenario: Crew picker keeps the name only, summary "4 workers · 3 working · 1 needs you" above the engines (claude/codex/opencode · Ready), retry and checks rows read Working with their why line, a plain live turn reads Working with no why line, the waiting worker reads Needs you with no why line | map/kc3.test.tsx "says Working with its why under the task, and counts workers, those working and those that need you", "keeps Running and Verifying when the service sends no working field", "uses the singular for one worker", "draws no summary for a crew with no worker" |
| background-run-detail | Beta | Planned pill removed; eight-row picture unchanged (asserted) | run.test.tsx "draws the eight rows of its one read, with no log, tail, cost or action", "opens the run a change started and Recent runs goes back to the list", "draws nothing of a run the read does not have, and the list stays"; watch.test.tsx "offers Open the run ..." |
| watch-could-not-start-reasons | Beta | header Planned pill removed; the "How to read this" box removed (the page draws the header and the table only: watchScreens.tsx `WATCH_SCREENS`); height 760 -> 660; the seven rows unchanged | run.test.tsx "draws each of the seven codes as core's own sentence, in the service's order", "keeps Raised in Needs you. for a change that kept no refusal" |
| watch-failing-template | Beta (was Beta except two Planned parts) | the Planned pill on "Open the run" and the muted "The Needs you row stays raised until a check passes." line under the Fri 6 Nov change row removed; banner, facts and the other rows unchanged | watch.test.tsx "offers Open the run ..."; run.test.tsx the two tests above |
| kc4-low-disk-floor-narrow | Planned (was Beta in pass 183) | unchanged (asserted); title gains " (Planned)" | no test measures the 640 px arrangement (standing decision: a narrow layout with no width test is Planned) |
| needs-one-source-idle | Planned (unchanged) | unchanged | caption-only Pass 185 note: the wide Map now draws the summary and worker words (map/kc3.test.tsx "keeps Running and Verifying when the service sends no working field" asserts "3 workers · 0 working · 0 need you"); the Idle word stays Planned |
| needs-one-source-board-narrow-panel | Planned (unchanged) | unchanged | caption-only Pass 185 note: the wide Board is built; no test measures the 320 px panel arrangement, so it stays Planned for the layout |
| needs-one-source-cleared | Planned (unchanged) | unchanged | caption-only Pass 185 note: the Board now draws from the field; the Inbox still keeps its own routes and browser-stored dismissals, so the cross-view clearing is not built |

## Lead rulings applied (message of 2026-11-24)

1. Run page first row "Crew", last "Crew id" (pass 181 relabel): the web draws the frame's words; the older "Watch" wording is stale. Confirmed in RunPanel/runDetailView.
2. The muted line "The Needs you row stays raised until a check passes." is NOT drawn: removed from watch-failing-template; the behaviour stays in the caption as a service fact (assert_refused_start).
3. A running run draws the app's own dash for Ended (RunPanel: `ended_at ? whenLong : "—"`); the frame draws the stopped case and the caption says so. A running-run frame is a later frame, not this pass.
4. A not-started run's Spent row reads the read's own "0 of N turns · 0 of M min"; the page stays honest to the read; noted in the caption.
5. needsyou-could-not-start is already built (out of this slice); no frame change.
Plus: "Open the run" opens the crew's newest run (a change row carries no run id), disclosed in docs/parity.md M26; noted in the two KC6 captions.

## KC9 "Applies to ..." row: still overclaims (not redesigned, as instructed)

The merged web (#1451 `feat/web-kc9-generated`, reinforced by #1462 `fix/web-skill-group-note`) draws the proposal card's row as "All your projects · Default profile" (`ProposalsSection.tsx` uses `DEFAULT_SELECTION_NOTE = "Default profile"`; `proposals/section.test.tsx` expects "· Default profile" and asserts no `/Default selection/`). The design's `kc9-skill-proposal-*` frames still draw "All your projects · joins the Default selection" (23 occurrences across the proposal frames) and their captions still explain that clause. That row is still stronger than the code; it is noted here and left for a later pass, not redesigned.

## Checks (local; CI off)

- `python3 kit/crew.py` twice: identical bytes, sha256 `7c04a0cf7d209a2ecdc3e7dca4edea7c70b1d746a07b1a3ca0e4fdac22bb0682`. A second exec of pass 185 in the same namespace says "already applied", changes nothing, and leaves the artifact hash and section count identical.
- Kit asserts: every replacement count; the six title/caption-only frames' stages byte-identical; 11 "Pass 185 note." marks and no raw angle bracket or em dash in a caption; ids/order/count stable; only the 11 sections differ; every Beta caption opens with "Beta" and no Beta title says "(Planned)"; html.parser balance of the five changed stages equals before; the dashboard has no Idle, no command/review row and no Planned mark in the Right now row; the Map carries the tested summary and rows and no old title; the run page carries the eight labels and no Planned; the seven sentences stay in core's order with no annotation box; the failing template has no Planned and no muted line.
- Stage hashes (headless Chrome, `tools/frame-pixels.mjs`, every section, Light): 637 sections compared; exactly 5 differ in px+dom+txt (the redrawn pictures) and `watch-could-not-start-reasons` also in box (762 -> 662); the six title/caption-only frames have identical stage dom and text (one run showed px-only noise on five of them and on one unrelated frame, `capacity-coverage-low`; a repeat run of the same page showed no px differences at all, so that was render noise).
- By eye, whole frame (heading, caption, stage), fresh headless Chrome, copy with `<meta charset="utf-8">`, theme set by the page's own switch: 5 redrawn frames x Light, Dark, Dim plus kc4-low-disk-floor-narrow Light = 16 of 18 rendered images looked at (not looked at: kc4-low-disk-floor-narrow Dark and Dim, a title-only change). No clip, overlap or overflow seen.
- Contrast from rendered pixels (`tools/frame-contrast-overlap.mjs` with a 6000 px viewport so nothing reads as covered): 5 frames x 3 themes, 343 text rects per theme, none below 4.5; minimum 5.45 Light, 5.31 Dark, 5.51 Dim. 0 disabled, 0 covered. Overlap, clip and outside-the-frame scans: 0 entries in all three themes; the injected-overlap proof fires (0 -> 3).

## Not verified

- The web and the service were not built or run; no app test was run (names verified by reading origin/main 2d54657a7).
- The Map frame draws the nested list (the page's form below 640 px or past eight workers); the tests run without layout and so draw the wide tree. The words and summary are the tested ones, but no test measures the list arrangement.
- 2 of the 18 rendered images were not looked at by eye.
- "Open the run" opening the crew's newest run is read from docs/parity.md M26; no real-service run was exercised (M26's own remaining note).

## Tell Eng 1

1. `docs/match-kit.md` #1492 entry is now stale: it says the Idle tile and the "A command to approve"/"A review that waits" rows stay Planned. The frame now draws the built row without them (the field has no such kind and the service serves no Idle); the entry should say the frame is the built row.
2. `docs/match-kit.md` #1485 entry still correctly says the needs-one-source-board frame draws more than the build (two cards with no kind). That is unchanged and is marked Planned in the frame.
3. KC9: the design's "Applies to" row still reads "joins the Default selection" while #1451/#1462 draw "Default profile"; the frames need a word pass in a later design pass (not this one).

## Who did what

DeepSeek Harness (deepseek-v4.1-flash, default effort) read the app with `git show`, wrote the kit and this note and ran the local checks above. No CLI inference calls; every picture change is an exact-string swap in the kit with asserted counts.
