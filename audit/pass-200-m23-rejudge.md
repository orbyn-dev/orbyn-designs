# Pass 200: M23 re-judged after #1902, #1904 and #1908, and a frame-by-frame stale-caption sweep

Page `artifacts/crew-designs.html`. Script `kit/fix_crew_pass_200.py`, exec'd last by `kit/crew.py` (after pass 198). 652 screens, ids stable, nothing removed or added. 39 frames edited (6 pictures, 33 caption-only). Every other section is byte-identical (checked against the page before: head and tail equal, 652 sections in the same order, 39 differ). A second exec prints "already applied"; a second build is byte-identical. The page is regenerated, never hand-edited.

App read at `origin/main bb756aa89` by `git show` only (the app checkout never moved). Tests read, not run.

Label rule used: Beta only where the web draws it and a named web test covers it; service only is "Service built and tested (<tests>); the web does not draw it yet, so it is Planned".

## Part A: M23

| Frame | Label before | Label now | What changed |
| --- | --- | --- | --- |
| `needs-one-source-inbox` | Planned | Planned (mixed; row 4 and the Merges chip are Beta) | Row 4, a merge held at the gate, is built: `mergeGateItems` (`needsyou/assemble.ts`), read by `api.ts sharedWaiting`, drawn by `NeedsYouInbox.tsx`; `mergeGate.test.tsx` has three tests (the row with the task, the service's sentence and `Open the merge` alone and not dismissible; the Merges chip and the total; `Open the merge` goes to `#/crew/flow/task/<id>` and sends nothing). Picture: row 4 redrawn to what the app draws (no risk or path, no Open thread, no waiting time, sentence with its full stop, Planned pill removed). The question row, the merge-that-waits row (`merge_waiting` has no handler in `assemble.ts`) and the sidebar count stay Planned. Caption "the Inbox draws no row for it" and "Merges is a new filter chip, Planned" corrected; "shared read serves watch, could-not-stop, stopped-twice only" now includes the gate kind |
| `needs-one-source-merge-gate-waiting` | Planned | Planned | Table: Inbox cell Built and tested; Review queue cell "Service built and tested (`needs_you.rs` the_review_queue_counts_a_held_command_and_a_merge_gate_wait_as_elsewhere); the web does not read that line"; Flow cell names its service test (`flow.rs` a_merge_waiting_for_the_person_needs_you_and_rises_to_the_top) and says no web test draws the Merge cell at Needs you (`flow.test.tsx` "Build: Needs you" draws a Build cell). Taskboard card and Merge queue tab stay Planned (no web test names the card's sentence; no live Merge queue tab: `MergeQueue.tsx` is a preview on sample data). Frame made taller (860 to 940) so the longer table fits |
| `needs-one-source-review-queue` | Planned | Planned | Service counts a held command and a merge-gate wait since #1908 (`review_queue.rs`; test in `needs_you.rs`, whose two "never counted" assertions are weak: neither kind is raised there). Picture: the second Planned pill ("counted only once the Inbox has rows") removed; one pill stays because the web reads nothing of `waiting_elsewhere` (only `web/src/generated` mentions it). Captions "have no Inbox row yet" and "the core counts them only once ..." corrected; the "Tell Eng 1" note now says the Inbox count includes `merge_waiting`, which `waiting_elsewhere` leaves out |
| `needs-one-source-cleared` | Planned | Planned | Review queue row now reads 3 before (question, held command, watch) and 2 after, the count the service gives; Inbox cell says the shared read also serves the gate kind. Nothing flipped: no test follows one answer across the surfaces, the Inbox draws no question or merge-that-waits row, the web does not read the count, the sidebar count is not drawn |
| `needs-one-source-board` | Beta | Beta (kept) | Re-judged: every card drawn is drawn by the web and covered by `kc3.test.tsx`; a merge held at the gate still has no card (no web test names its sentence). Note only |
| `needs-one-source-working-board` | Beta | Beta | Picture and caption draw the Board's empty line as the app says it: "Nothing waits for you. The Inbox and the Review queue say the same." (`BoardView.tsx`, `kc3.test.tsx`). "And the sidebar" returns with the sidebar count (Eng 1) and is Planned; the pass 197 note that restored it is marked superseded |
| `needs-one-source-idle` | Planned | Planned | The strip draws the same empty line. Status corrected: core is built (`aa4cb13a2`: `idle` on the Map read and on the dashboard live row; tests `flow_map.rs` a_crew_is_idle_only_when_it_ran_work_and_nothing_waits_and_nothing_works and `dashboard.rs` the_live_row_is_idle_only_after_work_that_has_finished_with_nothing_waiting); no web module reads it, so the header word and the crew chip stay Planned for Eng 1 |
| `needs-one-source-dashboard` | Beta | Beta | One false sentence ("Idle is not served") corrected: the crew-level flag is served and not drawn; `rightNow.test.tsx` still asserts no Idle tile |

False claims found and removed: "held command has no Inbox row yet" (the Approvals row is the held command's row; it was already so, and the service now counts it), "merge_gate_waiting has no Inbox row" and "the core counts them only after the Inbox has rows".

Tell Eng 1 (app comments gone stale, not design changes): `notify/text.ts` says the Inbox draws no row for the gate kind; `map/model.ts` says "the service sends none" for idle. The Board empty line returns with the sidebar count.

## Part B: stale-caption sweep, frame by frame

Method: read each frame's own claims, then `git grep` and `git show` at `bb756aa89`; checked that every quoted web test title (459, one miss out of scope: `capacity-coverage-no-project`, an ambiguous file name) and every long snake_case test name (81) in all captions still exists; compared files against the SHAs the earlier passes read (`83b5c345e`, `2d54657a7`) and read every commit since that touches them.

Fixed (each listed):

| Claim | What the app has now | Frames |
| --- | --- | --- |
| "no source reports which rule added a lane, or that it is locked" | review controls read lists `source` ("Repository rule") and `locked`; a locked lane's removal is refused (`controls.rs`); the lane read carries `FlowLaneRule` (`flow.rs` a_lane_read_serves_its_rule_and_the_change_it_read_alone); the zoom's Required lanes list draws "Required · Repository rule" and "Locked · Repository rule" (`RemoveLane.tsx`, `RemoveLane.test.tsx`). The hover with the rule's file path and the lane row's own note stay Planned | lane-rules, lane-locked |
| "Open the run opens the crew's newest run: a change row carries no run id" | a started template's change row keeps its run id (`e2d229691`, migration 94); `run.test.tsx` "opens the run the change row names, not the crew's newest run" | watch-failing-template, background-run-detail |
| "The app reads only the estimate and the report" | the Reviewer backtest page also reads the start view (lanes, kinds, per-engine budgets), read only | 13: backtest-settings-unset, -settings, -over-budget, -running, -vendors, -escapes, -unmatched, -lane-failed, -empty, -low-history, -lane-picker, -narrow-panel, -narrow-window |
| "no test of the limit" (64 lanes) | the service has no test of 64; the web's cap note is tested (`flow.test.tsx` "says the list was cut at the service's cap when it is truncated") | flow-lanes-many |
| Line references that moved (the files changed) | replaced by test or function names, claim unchanged: `review_controls.rs:33-106`, `:134-166`, `:143 and :169-229`, `:232-244`; `flow/mod.rs:283-285 and :386-392`; `tests/review.rs:33-50` and `:19-56`; `FlowZoom.tsx:57-90` | flow-offline, lane-same-engine, lane-same-engine-full, tag-same-engine-security, flow-task, flow-task-loop, flow-artifacts, flow-narrow-panel, flow-narrow-window, needsyou-inbox, needsyou-batch, report-add-check, watch-asks |

Checked, kept (verdict per frame):

| Family | Frames | Verdict and evidence |
| --- | --- | --- |
| join | join-create, join-command, join-waiting, join-joined, join-revoke, join-tokens, join-expired, join-revoked, join-remote, join-used, join-command-other | kept. No join token, add-member button or revoke route in `crates` or `web/src` (`git grep` empty); `docs/crew.md` lists L0 join under "4c remainder" and `SPEC.md` marks `crew.join` reserved; `LanesView.tsx` and `MapView.tsx` say no route reports a level |
| contract | contract-publish, -consumers, -changed, -breaks, -breaks-ask, -node-alert, -empty, -narrow-panel | kept. A contract is a board fact with class, key, author and revision (`FlowFact`); no consumer, version or diff code anywhere in `crew` |
| disagreement | disagree-card, -tiebreak, -resolved, -you, -history, -narrow-panel | kept. `Disagreement` exists only as a contract object (`orbyn-contracts/src/crew/review.rs`); nothing in core or web raises or draws it (the web's `keys_disagree` is the two-key approval, a different thing) |
| fork | fork-menu, -compare, -few, -rate, -running, -picked, -inconclusive, -offline, -narrow-panel | kept. No fork code (`crew/README.md`: later slice); the cost-never-mixed reference `result.rs:62` still points at the right line |
| lanes (reviewer) | lane-add, lane-after-pass, lane-finding-states, lane-same-engine-full (refs only), lane-remove-reason | kept (add reviewer is inert in `CardMenu.tsx`; no person route adds a lane; finding wire values and `review/README.md:45` hold) |
| lanes (conversation) | lanes-main, -messages, -board-facts, -message, -acp, -many, -empty, -narrow-panel | kept. `FlowMessage` carries labels only ("The text is never in it"); `FlowFact` has no value or evidence |
| watch | watch-needsyou, -setup, -setup-template, -setup-error, -setup-refused, -setup-narrow, -setup-saved, -list, -passing, -failing, -failing-baseline, -could-not-start-reasons, -still-failing, -recovered, -paused, -paused-passing, -paused-failing, -paused-could-not-run, -command-error, -history | kept. `Background.tsx`, `WatchPanel.tsx`, `watchModel.ts` and the tests changed since pass 165 only by the refused-start sentences and the run page (read in pass 185) and the run id above. Re-grepped each Planned item: "N of 10 watches", "A watch makes no model call" (the page box), "The first check is a baseline" (the list box), "Checks that found the same result ... not listed" and "One row, raised after the third check" still have no test of the element drawn |
| watch (main) | watch-asks, watch-broke, -bisecting, -reverted, -flaky, -flow | kept. No web screen for a break on main (`git grep bisect` finds none under `web/src`); the Inbox's main row has only a disabled Open (`frames.test.ts`, `inbox.test.tsx`) |
| background-create | background-create-daily-max, -min, -invalid, -range-per-run, -range-empty, -range-hours, -range-name-label, -range-narrow, -refused-runs, -refused-turns, -narrow | kept. `BackgroundCreate.tsx` and `background.test.tsx` unchanged since the pass 165 read; the 520 px layout stays Planned (no layout test) |
| backtest | the 19 not listed above, including backtest-estimate, -report, -stopped, -lanes-data-map, the 7 `backtest-lanes-*` and the 9 `entry-crew-backtest-page*` | kept. The service refuses a start until a live lane runner exists (`backtest/api.rs`), no route sets a budget or lanes; `LiveEstimate.tsx` still says the per-lane estimate is Planned |
| Coverage | entry-crew-coverage-link-capacity, -link-capacity-narrow, -link-log, -link-log-narrow-window, -link-log-narrow-panel, -back-capacity, -back-capacity-narrow-window, -back-capacity-narrow-panel, -back-log, -back-log-narrow-window, -back-log-narrow-panel | kept. `CoverageLink.tsx`, `LogHead.tsx`, `LiveCoverage.tsx` and the named tests exist; `head.test.tsx` asserts the Coverage link only in the panel (verified), the beta has no Review tab (`CREW_TABS`) |

## Not verified / remains

- Watch, background-create and backtest sentences that cite a test were checked by test existence and by file history since the earlier reads, not by re-reading every assertion.
- The `capacity-coverage-*` map frames themselves (14) were out of the "Coverage captions" scope and not re-read.
- Line references elsewhere on the page that have drifted and were not touched: `flow/map.rs:22-32` and `:39`, `store/crew_flow.rs:151-157` (crew-node-stuck, crew-decisions), `crew/dashboard.rs:209`, and the bus references (crew-card-answer, crew-map-acp, needsyou-batch). Not looked at one by one.
- About 25 other captions on the page say "not built" outside these families (background-list, background-templates, background-new*, kc9, kc10, mergequeue-forecast, escape-detail, autonomy-promoted and others); they were not judged here.
- `kc10-notify-*` captions say no frame draws the gate card; still true (no kc10 gate frame), unchanged.
- No app run. `mergeGate.test.tsx` and the other tests were read, not run; they use the mock service in jsdom, so row layouts are not pixel-asserted.

## Checks

- Whole frame by eye (Read on the PNG), all six changed pictures in Light, Dark and Dim (18 renders). The gate frame was first cut off at the bottom and a long test name clipped at the right edge; the frame was made taller and the picture says the test in words (the caption keeps the exact name), then all three themes were viewed again.
- Contrast from rendered pixels (`tools/frame-contrast-overlap.mjs`, scratch copy with `<meta charset="utf-8">`): min 5.47 Light, 6.67 Dark, 7.18 Dim; 0 below 4.5; no overlap, clip or outside finding on the five scanned pictures. The injected-overlap proof is flagged (the scan sees). `needs-one-source-inbox` reads as covered in the scan (0 rects measured), so its changed row was measured from the PNG: row text 5.49 Light, 6.61 Dark, 7.61 Dim, the sentence 10.05, 10.77 and 11.15, buttons above 17. `needs-one-source-working-board` shows an overlap and a vclip on its card titles in the scan; they are identical in the page before this pass (unchanged cards).
- `html.parser` balance of the whole page: 13 bad, 21 open before and after; each changed picture equals its own before (asserted in the script).
- Idempotence and byte identity: second exec "already applied"; second build byte-identical; 652 sections, ids and order equal, 39 differ.
- Captions: no angle bracket and no em dash in the added text (asserted).
