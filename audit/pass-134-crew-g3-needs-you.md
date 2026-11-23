# Pass 134: Crew KC3, one "needs you" from one field (9 new frames, all Planned)

Page: `artifacts/crew-designs.html`, new group "31. One needs you". Script: `kit/fix_crew_g3_needs_you_one_source.py`, exec'd last by `kit/crew.py` (after `fix_crew_sweep_6.py`). `crew.py` rebuilds the page, so a second run gives the same file (sha256 3de7aad0 on two runs, rebuilt on origin/main 9bbce53b after #496, incl. the script alone). Plan row KC3 (docs/crew.md "Kiro Crew features", parity row M23; the gap was called G3 in the first plan). App read only through `git show origin/main:<path>` on `repo/orbyn-engineering` (origin/main 88ef30b57; HEAD never moved). Sources: Kiro Crew docs, reviewed for ideas, nothing copied.

Design rule: one service field says whether a task, run or merge waits for the person; every surface reads only it. Shared words on every surface: "Asked you a question", "A command needs your approval", "The merge waits for you", "The review waits for you". Counts: Inbox 3 (question, approval, merge) + Review queue 1 = sidebar 4. Medium risk sample path `web/nav/redirect.ts` (Medium by `risk.rs` `score`, lines 334-338); the High chip sits on `keys/rotate.ts` (High by the code). Every frame is cut from the markup of an existing frame, so classes and words are theirs. Nothing is Beta: no whole frame is built.

## New frames (id, kind, state)

| id | draws | states | Beta/Planned |
|---|---|---|---|
| needs-one-source-board | Taskboard, 1160 px | (a) Needs you holds 4 cards: question, approval, merge waits, review waits, each ending in the shared sentence; (b) Running and Verifying cards not amber | Planned |
| needs-one-source-board-narrow-panel | Board in the 320 px panel | (a) Needs you group open with the same 4 cards | Planned |
| needs-one-source-inbox | Needs you inbox | (a) 3 rows with the same sentences, new "Merges" filter chip, line "Review waits are in the Review queue (1)" | Planned |
| needs-one-source-review-queue | Review queue | (a) the review row reads "The review waits for you"; line "3 more wait for you in the Inbox"; Medium chip on `web/nav/redirect.ts` | Planned |
| needs-one-source-dashboard | Dashboard "Right now" row of three tiles above the four history tiles | (a) Needs you 4 split by kind, (b) Working 2, (c) Idle 1 | Planned |
| needs-one-source-working-not-idle | Crew map list | (b) four workers Working: checks running, a retry round 2, a subagent running, a fix on a task that already passed; 0 idle, 0 need you | Planned |
| needs-one-source-idle | Crew map list | (c) two Passed workers, one joined member with no task reads Idle; 0 working, 0 need you | Planned |
| needs-one-source-working-board | Taskboard | (b) a retry in Running, checks in Verifying, Needs you 0 with a sentence, no sidebar count | Planned |
| needs-one-source-cleared | Inbox after an answer | (d) a table of before and after for sidebar, Inbox, Taskboard, dashboard and Review queue; one row for what today does differently (Dismiss) | Planned |

The Review queue and dashboard have no narrow variants here (the plan asked for one for the board only).

## Evidence in the app (read at 88ef30b57)

- Board: `crates/orbyn-core/src/crew/flow/board.rs` `column_of` sends only `needs_person` to Needs you, and `board_card` sets `state: task.state`. A task whose merge waits (`flow/cells.rs` `merge`, entry `waiting`) or whose review waits (`you`, `review_waiting`) is in Passed. The same file only uses the merge entry's risk to order the column.
- Flow list: `flow/cells.rs` `in_filter` (NeedsYou includes ReviewWaiting) and `flow/mod.rs` counts; test `crates/orbyn-core/src/crew/tests/flow.rs::a_merge_waiting_for_the_person_needs_you_and_rises_to_the_top`. So Flow already derives one needs-you from cells; the board does not use it.
- Inbox: `web/src/features/crew/needsyou/useNeedsYou.ts`, `assemble.ts`, `api.ts` build rows in the browser from held commands, stops, the Review queue route, background runs, areas and the board's could-not-start cards; `LIVE_KINDS` in `model.ts` has no question, review or merge kind; dismissed stops are kept in localStorage (device only).
- Review queue: own route (`api.ts` `reviewQueue`, `autopilot/review/ReviewQueue.tsx`).
- Dashboard: `crates/orbyn-contracts/src/crew_dashboard.rs` `CrewDashboard` has history figures only; `web/src/features/crew/dashboard/Tiles.tsx` draws no waiting or working count.
- Working and Idle: the Map node's `state` is `task.state` (`flow/map.rs`), Quiet and May be stuck come from `quiet_of` for a running task only; `flow/cells.rs` `build_state` follows the latest fix, so a passed task being fixed reads Passed on the Map and Running in Flow. The app has no Working or Idle word for a worker. Idle exists for a background crew, derived once (`crates/orbyn-core/src/crew/background.rs` `background_wire`; `web/.../backgroundModel.ts` `crewStatus`).
- Built pieces reused: Running and Verifying columns and spinners (`web/src/features/crew/board/model.ts`), the Needs you card with its reason (`board_card`).

## Open questions

Eng 3 (the field)
1. Shape: one value per task/run/merge such as `waits_for: {kind: question|approval|merge|review, since, reason}`, or a per-kind count plus the list? The frames need both the count by kind (sidebar 4 = Inbox 3 + Review 1) and the reason sentence.
2. Does a merged change whose review waits (`review_waiting`) count in the same field and the sidebar count, as Flow's filter does today? The frames say yes and list it in the Review queue, not the Inbox.
3. Worker activity: should the service also say Working vs Idle per worker (checks running, a retry, a subagent, a fix on a passed task)? Today the Map node reads `task.state`.
4. Where does Dismiss on a stop live (today browser-only)? The cleared frame assumes it clears the item for every surface.

Eng 1 (web)
5. The board, Inbox, Review queue and dashboard tile would read only this field; the inbox's per-source assembly goes away. Is a "Right now" row the right home on the dashboard, given its window range (it ignores 30/60/90 days)?
6. Working vs the existing Running and Verifying words: the frames add Working on a Map row with a reason line and keep Running and Verifying on the Board column. Lead to rule whether the row keeps the task word and adds only the line.
7. "Merges" is a new Inbox filter chip; Answer has no screen yet.

## Checks (9 frames x Light, Dark, Dim)

- Diff against origin/main: the 523 existing sections are byte-identical and in the same order; added 9 sections plus the group header; the TOC gains exactly 9 links; the note changes 523 to 532 screens; nothing else differs. Script asserts: ids new and prefixed, div and span balance of every frame, each cut found once, existing sections equal, count +9.
- By eye: all 9 frames, whole frame, one image at a time, in Light, Dark and Dim, fresh headless Chrome per theme from a copy with `<meta charset="utf-8">`. Defects found and fixed: board and narrow panel clipped their last card or group (heights raised to 990 and 920), the idle frame squashed the sidebar (680), the dashboard strip title read as a link (now a Planned pill), the Map header said 3 workers under 4 rows. Final renders viewed after the last edit for every frame in Dark and Dim; in Light every frame was viewed after the last content edit, and only the narrow panel, dashboard and idle frames after the last height edits (view of the others is identical code).
- Contrast from rendered pixels (`tools/frame-contrast-overlap.mjs`, scratch copy that parses `color(srgb ...)`, viewport height 2400): 737 text rects per theme; below 4.5: 0 in Light, Dark and Dim (lowest 5.34, 5.69, 6.18).
- Overflow, clip and overlap: 0 everywhere except the two board frames, whose card titles are clamped at three lines with an ellipsis exactly as in `crew-board` on origin/main (5 hits there, 4 and 2 here). Proof the scan sees: 4 hits without and 7 with an injected overlapping span.
- html.parser: unclosed 0 and mismatched end tags 0 in each new frame.

## Not verified

- The app was not run; strings and lines come from `git show` of 88ef30b57. The claim that the Map has no Working or Idle word and that the board never lists a waiting merge rests on reading `column_of`, `board_card` and `map.rs`, not on a run.
- Whether a running shell command counts as an event for Quiet (the decisions text says so) was not traced in the event reader.
- CI is off; no merge.
