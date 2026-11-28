# Pass 198: Crew gaps (sidebar colour, narrow chips, unknown-kind card, stale-caption sweep)

Page `artifacts/crew-designs.html`. Script `kit/fix_crew_pass_198.py`, exec'd last by `kit/crew.py` (after pass 197). 651 -> 652 screens, 67 existing frames edited (11 pictures, 56 caption-only), 1 added. Ids stable, nothing removed, every other section byte-identical (checked against origin/main: only the new section, its TOC link and the screen count differ outside the 67). Idempotent: a second exec prints "already applied". The page is regenerated, never hand-edited.

App read at origin/main `d912c99c5` by `git show` only (the app checkout never moved). Tests read, not run.

## 1. Sidebar Crew count is neutral

- Captions fixed: `crew-sidebar-row` ("(amber)" -> neutral, with the ruling), `needsyou-inbox` ("amber is on the sidebar and tab counts" -> the Crew count is neutral), `needsyou-empty` ("the sidebar's amber count is gone" -> hidden at zero, neutral when shown).
- Pictures: already neutral. Counted every Crew row in the page: 148, none with the amber class. The project row's own count (`n amber` on the repository) is a different element (threads) and stays.
- One picture fixed on the way: `needsyou-narrow-panel` drew sidebar 4 beside three cards; the count reads the same field as the Inbox, so 3.

## 2. kc4-low-disk-floor-narrow

Already Planned for the layout: pass 185 re-judged it (title "(Planned)", caption "Planned for the layout", no Beta text in the picture). Nothing to change. Other narrow kc4 frame: `kc4-low-disk-task-row-narrow` is Planned too. No other narrow kc4 frames exist (13 kc4 frames, 2 narrow).

## 3. Gaps pass 191 skipped

| Item | Result |
| --- | --- |
| A7 unknown single-kind notification | App has it: `text.ts` `noticeOf` default branch ("Crew needs you", the item's reason, target the inbox); `text.test.ts` "draws a task whose worker could not be stopped and a manual check" asserts it for a made-up kind; groups count unknown kinds under "items" (`text.test.ts` "adds the kinds that share a noun and puts unknown kinds under items"). New frame `kc10-notify-unknown-kind` after `kc10-notify-task-lost`, Beta for the words. Limits in the caption: no test raises a card for an unknown kind; the service sends only the twelve known kinds, so it is a safety net. |
| Narrow Needs you frames missing the chips | `NeedsYouInbox.tsx` draws `NeedsBar` at any width. Added the strip to `needsyou-narrow-panel` (Needs you 3, Approvals 1, Questions 1, Conflicts 1), `needsyou-could-not-start-narrow` (2, Could not start 2), `needsyou-daily-budget-stop-narrow` (2, Background 2), `kc4-low-disk-task-row-narrow` (2, Could not start 2). No test asserts the strip at 320 px (`panel.test.tsx` asserts cards of another scenario), so the caption says the strip is Planned for the layout. The wide chips are tested (`inbox.test.tsx`). |
| Finding 1: 13 kc9 frames drift | Already fixed by passes 190 and 192 ("Default profile", ids first, no pill). One residue: "and 1 more" was underlined with the id; the app draws it as plain text after the link (`SkillProposalPage.tsx` `BasedOn`). Fixed in 7 pictures (13 spans), caption note on each. |
| Finding 2: `kc8-resumed-inbox` "Planned, not built" | Already Beta since pass 190. Nothing to do. |
| Finding 4: thread behind the 320 px panels shows "Waiting for you" | Not changed. The thread status is the thread's own and is not a Crew item; the captions already say the thread is not part of the claim. |
| Finding 5: native time field in the digest row | Already said in the caption (pass 191). |
| Tell Eng 1 notes | Not design changes; unchanged. |

## 4. Stale-caption sweep

Method: counted the claims (120 captions with "not built", 39 "not drawn", 138 "does not draw"/"has no", 84 titles with Planned), grouped the shared sentences, and checked each group against origin/main by `git grep`/`git show` (routes in `crates/orbynd/src/routes/crew*.rs`, web files, tests).

Wrong, fixed (each listed):

| Claim | What the app has | Frames |
| --- | --- | --- |
| "A check's name and result are Planned (the artifacts route is not built)" | `GET /api/crew/flow/tasks/{id}/artifacts` (`crew_tasks.rs`, `crew_tasks_tests.rs`); web `TaskArtifacts.tsx` + `TaskArtifacts.test.tsx`, opened from the task zoom; `TaskGates.tsx` too | flow-check-failed, flow-artifacts, flow-gates, flow-artifact-pruned, lane-anatomy, lane-security, lane-finding |
| "the app has no artifact view to run it from" | the Artifacts view exists but is read only (no re-run) | flow-artifacts, flow-artifact-pruned |
| "Crew has no link to a pull request in v1" | `GET /api/crew/flow/run-link` (`crew_run_link`, `tests/run_link.rs`); PR page draws a Run tab (`PullDetail.tsx`, "the Run tab" tests). PR card, PR lanes, CI on the PR still not drawn | flow-task, flow-artifact-diff, flow-artifacts, flow-lanes-many, flow-skipped, flow-offline, flow-pr-review, flow-you-ready, flow-you-rule, flow-you-waiting-on, flow-you-off, flow-artifact-pruned |
| "no crew-to-PR link (no table, no route)" under the Proof card | the link exists; the Proof from Crew card is still not drawn (no such text in web/src). Premise corrected, Planned kept | proof-pr, proof-verify, proof-same-engine, proof-stale, proof-failed-verify, proof-none, proof-narrow-window |
| "Not built: this link" / "the app has no back control" (Coverage) | `CoverageLink.tsx` (Review capacity row and escape log head), `LiveCoverage.tsx` back links; `entry.test.tsx` and `head.test.tsx` name them. Narrow arrangement not measured by a test | entry-crew-coverage-link-capacity (+narrow), entry-crew-coverage-link-log (+narrow-window, +narrow-panel), entry-crew-coverage-back-capacity and -back-log (each wide, narrow-window, narrow-panel) |
| "per-area counts route is not built" | `GET /api/crew/escapes/counts` built and tested in the service (`crew_escapes_tests.rs counts_answer_one_areas_engines_and_bad_input_is_refused`); no web code reads it. Worded "Service built and tested (...); the web does not draw it", Planned kept | escape-route-counts, escape-route-shifted |
| "Not built ... the web page reads the estimate only today" (backtest page) | `start-view.test.tsx` and `entry.test.tsx` cover the page reading start-view; each frame names the test for its state | 16: entry-crew-backtest-page (+not-measured, no-history, running, last-finished, last-stopped, loading, error, narrow-window), backtest-lanes-reading, -error, -kind-not-recorded, -budget-not-set, -last-failed, -narrow-window, -data-map |

Checked, still true (left alone): Pause crew / Stop crew and the usage line (`FlowHead.tsx` says so itself), Review tab absent (tabs: approvals, trust, background, inbox, flow, board, map, lanes), "The Review queue is not in this app yet" button reason, replay, join / contract / fork / disagreement frames (no web code, no route; `openDisagreement` is an unwired hook), merge-queue forecast (`MergeQueue.tsx` Planned title), `BackgroundCards` and `StoppedBudgetItem` unmounted, escape report route (absent), backtest Stop / Run again / Continue (no wiring), lessons "not drawn" sentences (pass 150-190), kc2 could-not-stop frames, autonomy promotion.

## Not verified / remains

- The rest of the 120 "not built" captions (about 30 more in lanes, contract, disagree, fork, join, background-create, watch-*) were judged by the family check above, not frame by frame. A frame whose own sentence differs from its family's was not looked for.
- The 16 backtest captions and 11 coverage captions carry other claims (for example "Built, read against ...") that were not re-judged; only the stale sentence was fixed. Labels (Beta/Planned) were not changed anywhere in this pass except what the captions already said.
- Chips in the four narrow frames are read from code, not asserted at 320 px.
- No app run.

## Checks

- Whole frame by eye (Read on the PNG): `needsyou-narrow-panel` Light, `kc4-low-disk-task-row-narrow` Dark, `needsyou-could-not-start-narrow` Light, `needsyou-daily-budget-stop-narrow` Dim, `kc10-notify-unknown-kind` Dim, `kc9-skill-proposal-review` Dark. The other theme renders of these and the rest (kc9 six, sidebar row) were scanned, not each viewed.
- Contrast from rendered pixels (`tools/frame-contrast-overlap.mjs`, scratch copy with the viewport raised to 1900 px; 13 frames, 3 themes): min 5.34 Light, 5.69 Dark, 6.18 Dim; 0 below 4.5; overflow, clip, outside and overlap findings 0 on the 5 changed narrow/notification frames; the kc9 frames are mostly under a scrim (counted as covered, as in pass 192); `crew-sidebar-row` shows its three old ellipsis clips and `cwmap` vclip, which are pre-existing (the picture is unchanged). The injected-overlap proof is flagged (the scan sees).
- `html.parser` balance: page 13 bad / 21 open before and after; every changed picture equals its own before.
- Idempotence and byte identity: second exec "already applied"; 651 old sections, 67 changed, 0 removed, 1 added.
- Captions: no angle bracket and no em dash in the added text (asserted).
