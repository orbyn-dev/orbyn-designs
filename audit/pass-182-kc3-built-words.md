# Pass 182: the KC3 frames in the service's built words (needs-one-source-*)

Page `artifacts/crew-designs.html`. Script `kit/fix_crew_pass_182.py`, exec'd last by `kit/crew.py` (after pass 181). 640 screens, ids, order, groups, titles unchanged, nothing removed; the page is regenerated, never hand-edited. Only 9 sections differ (6 pictures, 3 captions); everything outside them is byte-identical (asserted).

App read at origin/main `8c3d5048f` (KC3 service commit `fbc73ad5c`, "one needs-you field and one working function"; `git fetch` then `git show` only, HEAD of repo/orbyn-engineering never moved; tests read, not run).

Rule: Beta only where the web draws it and a named web test covers it. Web at `8c3d5048f`: nothing in `web/src` outside `web/src/generated` reads `FlowCard.needs_you`, `FlowCard.working`, `FlowNode.working`, `CrewDashboard.live` or `waiting_elsewhere`. `BoardView.tsx` draws a `needs_person` card's `reason` as the one amber line (no kind sentence, no "Asked you a question · " prefix, no Working line); `MapView.tsx` draws quiet, not working; no dashboard "Right now" row; the Inbox reads the shared list only for watch, could-not-stop and stopped-twice items. So every KC3 frame stays Planned. Service half says "service sends the field; the web board reads it in Eng 1's PR": that PR is not merged at `8c3d5048f`, and no such PR was in `gh pr list --state open` when checked (only dependabot and #1137), so the captions say "the web board half is Eng 1's and is not merged" and do not name an open PR.

## What the service does (facts used)
- Board: Needs you column = the one needs-you field. A card carries `needs_you` (kind), `reason` (one redacted line, at most 160 characters), `working`. A passed task whose merge waits is a Needs you card (kind `merge_waiting`, service line "A merge needs your decision."), a trip-wire stop too. A dismissed could-not-start stays in the column with no kind and no sentence.
- Kinds (`NeedsYouKind`): task_needs_person, could_not_start, manual_check ("A check only a person can make is waiting."), merge_waiting, background_review, watch_failing, watch_could_not_run, tripwire_stop, worker_stopped_twice, could_not_stop. No held-command approval, no "review waits" (that is the Review queue's own, never in `waiting_elsewhere`).
- `FlowWorking` = running | verifying | retry | fix. Reason only: no round, no check count, no subagent. Map node and dashboard use the same function.
- `CrewDashboard.live`: `needs_you` by kind (this repository), `working` by why, `truncated`. Idle is not served (the store keeps no member that holds no task).

## Per frame
| Frame | Change | Service tests cited (in the caption) | Label |
| --- | --- | --- | --- |
| needs-one-source-board | amber line "Asked you a question · Ignore a next outside the app, or refuse it?" (question inside the amber line); Planned pill on the command and review cards; frame 990 -> 1060 px so the last card is not clipped; caption rewritten (kinds, manual_check named, not drawn) | `crew/tests/flow_board.rs`: `the_needs_you_column_is_the_one_field_and_a_live_card_is_working`, `a_dismissed_could_not_start_card_keeps_its_place_without_a_sentence`, `a_cancelled_task_whose_worker_could_not_be_stopped_is_a_needs_you_card_until_a_stop_holds`, `the_board_names_every_wait_of_its_crew_past_the_inboxs_two_hundred` | Planned (web) |
| needs-one-source-board-narrow-panel | same words and pills; 920 -> 960 px | same | Planned (web) |
| needs-one-source-working-board | "Working · checks running", "Working · retrying after a failed check" (no "2 of 3", no "round 2") | `working.rs` `a_worker_is_working_only_while_it_owns_live_work`; `flow_board.rs` first test above (working = running, in Running) | Planned (web) |
| needs-one-source-working-not-idle | no "2 of 3", "round 2", "1 of 1"; subagent line dropped (row reads plain Working); header "4 workers · 4 working · 0 need you" | `working.rs` truth table; `flow/map.rs` unit test `quiet_is_not_working` (no Map-route test asserts a node's `working` value; `flow_map.rs` only lists the key) | Planned (web) |
| needs-one-source-idle | header "3 workers · 0 working · 0 need you"; the joined member's Idle word carries a Planned pill | none (the service has no Idle for a worker) | Planned |
| needs-one-source-dashboard | "A retry, round 2" -> "Retrying after a failed check"; Planned pill on the Idle tile and on the two rows with no kind (command, review); "none is idle" dropped; Needs you and Working tiles kept as drawn | `crew/tests/dashboard.rs`: `the_live_row_reads_the_one_needs_you_field_and_the_one_working_function`, `the_live_row_counts_only_this_projects_workers_and_waits`, `a_fix_in_flight_reads_working_in_the_live_row`; `routes/crew_dashboard_tests.rs` (live over HTTP) | Planned (web); Idle tile Planned in the service too |
| needs-one-source-inbox | caption only: service carries question and merge items already, no kind for a command or a review; web Inbox draws neither | none new | Planned |
| needs-one-source-review-queue | caption only: `waiting_elsewhere` is built, the web does not read it | `background_review.rs` `what_waits_elsewhere_is_the_one_needs_you_field` | Planned |
| needs-one-source-cleared | caption only: corrects the stale "Today" sentence (the Board column is the field now) | `flow_board.rs` first test above; `dashboard.rs` first test above | Planned |

Subagent line: dropped, not marked Planned. `FlowWorking` has no subagent value, so a Planned label would promise a field nothing plans to send; the subagent rows are drawn in `crew-map-deep` (Planned there).

Not drawn: a `manual_check` card on the board (it would be a fifth card, so the sidebar's 4 and four other frames would change). It is named in the caption with the core's words.

Not touched: the Flow frames (`flow-check-failed`, `flow-long-loop`, ...) keep "Round N", which is the Flow view's own reviewer-round concept, not a Working line. `tag-*` frames' "Working · 42s" is a chat thread's elapsed time.

## Tell Eng 1
1. Amber line for a `task_needs_person` card: "Asked you a question · " + `card.reason`. Today `BoardView.tsx` draws `card.reason` alone. For `merge_waiting` the page's sentence is "The merge waits for you"; the service's own `reason` is "A merge needs your decision." (asserted), so the web owns the sentence per kind. `manual_check` reads the core's "A check only a person can make is waiting.".
2. Working line from `card.working`, no number: running -> "Working", verifying -> "Working · checks running", retry -> "Working · retrying after a failed check", fix -> "Working · fixing a review finding". Same words on a Map row (`node.working`) and in the dashboard tile.
3. Dashboard "Right now": Needs you tile from `live.needs_you` (kinds with an item only), Working tile from `live.working`; when `live.truncated` is true do not present the Working count as complete. No Idle tile until the service serves one.
4. Review queue "N more wait for you in the Inbox" from `waiting_elsewhere`; a held command is not a kind, so it cannot be in that line until a kind exists.
5. Web test per drawn sentence and per Working reason (one table test over the four reasons) before any of this is called Beta. A command-approval card and a review-waits card are Planned until the field has a kind for them.

## Who did what
DeepSeek calls: 0. Every picture change is an exact-string swap or a pill insertion in the kit with asserted counts; nothing needed more than word swaps, so `dsh-ask.sh` was not used (this worker's harness also forbids CLI inference processes).

## Checks (local; CI off)
- `python3 kit/crew.py` twice: identical bytes (sha 242e7c15...); a second exec of pass 182 in the same namespace says "already applied" and changes nothing. 640 screens; ids, order, groups, titles stable; 9 sections differ.
- Kit asserts: every replacement count; the three caption-only stages identical; html.parser balance of the six changed stages equals before; no digit left after "Working ·", no "round 2", "2 of 3" or "1 of 1" in any of the nine frames; no raw angle bracket or em dash in a caption.
- By eye, whole frame, headless Chrome, fresh profile per theme, copy with `<meta charset="utf-8">`: 6 pictures x Light, Dark, Dim = 18 images rendered; 8 of the final images looked at (board Dark, narrow Light, dashboard Light, Map Dim, idle Light and Dark, working-board Light and Dim). Earlier renders (board Light, narrow Dim, dashboard Dark) showed a clipped last card, wrapped pills and a clipped dashboard; fixed (heights, inline pills) and re-rendered.
- Contrast from rendered pixels (`tools/frame-contrast-overlap.mjs`, 6000 px viewport): 9 frames x 3 themes, 748 text rects per theme, none below 4.5; minimum 5.34 Light, 5.69 Dark, 6.18 Dim. Overlap, clip and outside-the-frame scans: the only entries are ones the unchanged frames already had (title line-clamp, card title overlap boxes), compared against the baseline copy; the injected-overlap proof fires (4 -> 7).
- Pixel hash, all 640 stages, Light: the 6 redrawn differ in DOM; inbox, review-queue and cleared differ by 70 antialiased pixels (max channel sum 25) with identical DOM, text and boxes; one unrelated frame (`capacity-projects-error`) differed in one run and not in two repeat runs (render noise).

## Not verified
- The web was not built or run; no app test was run (names verified by reading origin/main).
- 10 of the 18 final images were not looked at by eye (automated scans only).
- That `FlowCard.reason` holds the question text for a `task_needs_person` card is read from the contract comment and `needs_you.rs`; no named service test asserts a question on a card.
- The sidebar count and the "4" in the board, narrow and cleared frames are sample data: the field has no review-waits kind, so a real count would not include the review the picture counts.
