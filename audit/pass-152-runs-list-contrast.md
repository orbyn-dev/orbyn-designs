# Pass 152: runs list reads error_kind, and the parked contrast eye-checks

Scripts: `kit/fix_engineer_pass_152.py` (Engineer page) and `kit/fix_crew_motion_pass_152.py` (Crew Motion page). Both idempotent (second run prints "already applied", bytes identical). Engineer script asserts: section ids, order and count (1613) unchanged, TOC links and the "N screens" line unchanged, every untouched section byte-identical, bytes outside the two changed sections identical, html.parser balance 0 and div counts equal, heading and pill of both frames unchanged, the stage of `codemode-cancel-run-cancelled` identical, the stage of `codemode-runs-list` differs only by the two added rows and the height. Crew Motion script asserts the old CSS rule occurs once and nothing else differs.

App read only with `git show origin/main:<path>` on the read-only clone (origin/main d84ebfa74; HEAD never moved). Nothing run. Tests read, not executed.

## 1. Runs list and error_kind
Code facts. `CodeRunSummary.error_kind` is `Option<String>` (`crates/orbyn-contracts/src/code_mode.rs`), `syntax|runtime|limit|denied|lost|cancelled`, null when the run did not fail (`docs/code-mode.md`; `crates/orbynd/tests/code_mode.rs` row `error_kind == "cancelled"`, `code_mode_switch.rs` null for a run that did not fail). **The web reads it** (app commit 3fcb0a831 "a cancelled run reads Cancelled in the runs list"): `web/src/features/codemode/RunsList.tsx` `wordOf()` gives `error` + `cancelled` the word Cancelled (tone done, drawn like Completed), `error` + `lost` the word Lost (tone wait, amber), and every other error, with or without a kind, stays Error. `RunsList.test.tsx` "draws an errored run of kind %s as %s" pins all seven cases. So the first branch applies: no new Planned frame (`codemode-runs-list-kinds` is not drawn); the list is redrawn.

| id | before | after |
|---|---|---|
| codemode-runs-list (Beta) | 4 rows (Paused, Completed, Error, Completed); caption said the error kind belongs to the run and not the list, and that the web has no Cancel run button | 6 rows: new `run_9a05d1` Cancelled (neutral like Completed, stop icon) and `run_5f2c80` Lost (amber, clock icon); the existing four rows byte-identical; stage height 700 to 860 so the six rows fit; caption says the list reads error_kind with the app's words (Cancelled, Lost; syntax, runtime, limit, denied and a missing kind stay Error), cites the tests, and that the Cancel run button is on the run block, not on a row; says the picture's status icons are not in the app |
| codemode-cancel-run-cancelled (Beta) | caption: "In the list of runs the same run reads Error"; "Planned: the Cancel run button"; "no cancel call exists there" | caption only: the list reads Cancelled; the button is built in the app (RunBlock.tsx canCancel, api.ts cancelCodeRun); stage identical |

Not changed, flagged: the five `codemode-cancel-run*` frames still carry the Planned pill although the app builds the Cancel run button (`RunBlock.tsx`, `RunBlockCancel.test.tsx`, shown for a running or paused run where the page can send the person key). They need a pill pass; both captions above say so. The runs-list picture still draws a panel tab; the app puts the list at the foot of the Tools tab (said in the caption).

## 2. Contrast eye-checks
Method: each frame rendered as a whole frame (heading, caption and stage in one image) in Light, Dark and Dim, fresh headless Chrome per theme, from a copy with `<meta charset="utf-8">`, viewport 1400x2400, theme set by the page's own switch. Contrast from real pixels (text made transparent for the background shot, median of each text rect, text colour composited; canvas colour conversion so `color(srgb)` works; `tools/frame-contrast-overlap.mjs` itself not used). Injected-overlap proof passes (a probe text over real content is reported, 2 overlaps).

| item | verdict | evidence |
|---|---|---|
| Engineer `pr-row-variants` (9 Light, 7 Dark, 7 Dim rects below 4.5; 1.0 to 3.09) and `pr-row-tooltips` (7, 5, 5) | **scan artifact, no change** | Viewed whole in all three themes: the rects are cell text (+1, dashes, 3d, Checks, Passing, Your review, a failing chip) that the open tooltips drawn on purpose sit on top of. The tool measures the covered text against the tooltip's dark surface (bg 20 or 240, text 8 or 249). Re-measured with every rect clipped to its part not covered by a `.tip`, and the tooltips' own text included: 120 and 62 rects, none below 4.5; smallest 5.0 (Light), 5.69 (Dark), 6.18 (Dim). The red "Failing" text peeking beside its tooltip is 5.69/6.18 in Dark/Dim and above 4.5 in Light. Overlap findings are the tooltips over neighbouring cells, as a popover does. |
| Crew Motion `panel-from-empty` (1.1 Light, 1.07 Dark, 1.03 Dim) | **scan artifact, no change** | The text is the "Open a tab" button of the empty panel, measured at rest, where the panel sits off the right edge (`.cmslide` translateX(105%), clipped by the window) so the pixels behind are the page. Played with Replay and measured at 1000, 1500 and 2800 ms in all three themes (empty panel, launcher open, Changes tab): 36 and 18 visible rects, none below 4.5, smallest 5.74 (Light), 6.88 (Dark), 7.87 (Dim). Whole frames viewed at 1000 ms (Light), 1500 ms (Light, Dark) and 2800 ms (Dim): "Open a tab" is white on near-black. |
| Crew Motion `rules` table headers (3.42 Light, 3.85 Dark and Dim) | **real defect, fixed** | 11 px uppercase `var(--ink3)` on `var(--chip)` in the two tables. `.mtok th` now takes `var(--ink2)`, the colour the cells of the same table use (the page's own spec table, not an app surface; no app token changed). After: all four header cells at or above 4.5 in the three themes; the whole frame viewed in Light, Dark and Dim. |

Found while measuring, not fixed (outside the two items, same cause): on every Crew Motion section the spec-table labels (Trigger, What moves, Duration, Easing, Reduced motion, Notes) and the "Full motion" and "Reduced motion" labels are `--ink3` too: 3.10 (Light), 4.19 (Dark, Dim). The old scan never reached them because it only reads inside `.app`. One CSS rule would fix them; left for the lead because it changes 23 sections' look.

## 3. Stale version stamps
`grep` for `@ v` followed by digits over all `artifacts/*.html`: no match, and none on the Engineer page captions. Nothing to remove (the stamps the lead meant are on the Crew page's kc9 frames, which another agent edits).

## By eye and checks
- Changed picture: `codemode-runs-list` viewed as a whole frame in Light, Dark and Dim (3 images) after the final script run (the later rerun only changed the other frame's caption). Rows read Paused, Completed, Cancelled, Error, Lost, Completed; the four old rows unchanged; nothing clipped except the 3-line script heads (intended line clamp, as before).
- Caption-only: `codemode-cancel-run-cancelled` stage asserted byte-identical; whole frame viewed in Light (before the last caption sentence changed) and Dark (after); rendered and measured in all three themes after.
- Contrast, whole frames, Light/Dark/Dim, real pixels: both changed frames 80 and 83 text rects, none below 4.5; smallest 5.47 (Light), 5.20 (Dark), 5.63 (Dim). Excluded as in earlier passes: the composer pickers (opacity .6 on purpose, unchanged).
- Overflow, clip and overlap scan: no overlap, nothing outside the window; clips are the l3 line clamp and the script box fade (both existing). Injected-overlap proof passes.
- html.parser balance 0 (asserted in the script).

## Could not verify
App not run, tests not executed; the read of `error_kind` is from `RunsList.tsx` and its test. The Cancelled and Lost status icons in the picture are my choice (the app draws the word only). The "Lost" run's end time is invented sample data.
