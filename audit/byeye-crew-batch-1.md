# By-eye pass, Crew batch 1 of 40 frames

Page: `artifacts/crew-designs.html`, viewed and edited on origin/main 1e48e039 (#467). Script: `kit/fix_crew_byeye_batch1.py` (2 edits in 2 sections, exec'd by `kit/crew.py` after `fix_crew_after_beta_vocab.py`; `crew.py` rebuilds the page from its sources, so a second run gives the same file, sha256 unchanged; asserts counts, the section ids in order, every title, description and group, and every stage outside the 2 edited sections; checked against origin/main: 2 sections differ, the head and the other 505 sections are byte-identical, 507 sections, TOC unchanged). App read only through `git show origin/main:<path>` on `repo/orbyn-engineering` (origin/main ac091e9ca; HEAD never moved, nothing checked out, no pull). Method as in `audit/byeye-batch-6.md`: each frame rendered in fresh headless Chrome per theme (`tools/frame-pixels.mjs`, from a copy with `<meta charset="utf-8">` as its first line, 1200 px wide), the whole stage opened as one image per theme, never side by side: 40 frames x 3 themes = 120 images before the edit (plus crew-decisions in Light, text only), 6 after the edit.

## How the list was built

- Crew frames changed by #419 (claims sweep 2, 121 frames), #424 (Cursor Reviewer only, 2 frames) and #432 (one vocabulary, 108 frames): 200 distinct frames. Earlier Crew kits (#324 to #402: capacity, escapes, entry points, back links, backtest, background, rule notes, composer) each have a by-eye note in `audit/` that records the views after their final edit, so a frame changed only by them is not in the list.
- Subtracted, because an audit note records them as viewed after their last change: the #432 sample in `audit/after-beta-vocab.md` (crew-card, lane-add, crew-board-drag, flow-you-rule, crew-write-remote, report-add-check, flow-check-failed, flow-replay, flow-skipped, flow-artifact-pruned, flow-task-404, lane-finding, lane-locked, crew-node-states, join-expired, needsyou-source-error, disagree-you, fork-few, risk-high-full, watch-flow: 20; lane-add and crew-board-drag only as heading crops, counted as viewed because only the heading changed); for the frames #432 did not touch, the 46 frames of `audit/claims-sweep-2.md` where a replacement is longer than the old text (recomputed from the diff of #419: exactly 46), its sample of 10 Crew frames (contract-empty, crew-budget-none, crew-budget-start, entry-crew-coverage-link-log, flow-gates, lanes-main, lanes-message, lease-expired, report-main, report-unverified) and crew-decisions (three crops); and the 2 frames of `audit/pass-76-crew-cursor-tooltip.md` (#424, not touched by #432).
- A frame that #432 changed after a view in #419 or #424 counts as unviewed (the view came before the last change): flow-gates (sampled in #419) and crew-decisions (three crops in #419) are in that case. The two Cursor frames of #424 were not touched by #432, so pass 76 stands.
- Result: **133 unviewed Crew frames** before this batch (the 88 of #432 that were not sampled, plus 45 changed only by #419 and not in its viewed sets). Page order, ids as on the page. This batch viewed the first 40 picture frames; crew-decisions was skipped as text only.

## Skipped (text only)

- `crew-decisions`: the stage is a 2237 px sheet of paragraphs and bullets (decisions of record, honesty rules, @ tags) with no picture; it was opened once (Light) and read. Its text still holds absolute words in Beta statements ("never an empty tree", "never move it between states by hand", "never silently", "never raise them", "always show their sample"); not touched, see "Needs lead ruling".

## The 40 frames (page order)

Verdict is the same in Light, Dark and Dim for every frame (no theme-only defect found); the Dark and Dim columns repeat it.

| # | id | changed by | Light | Dark | Dim |
|---|---|---|---|---|---|
| 1 | crew-sidebar-row | #419 | ok | same | same |
| 2 | flow-all | #432 | ok | same | same |
| 3 | flow-task | #432 | ok; "never part of the author's thread" see ruling 2 | same | same |
| 4 | flow-task-loop | #432 | ok; "never starts a loop" see ruling 2 | same | same |
| 5 | flow-artifact-diff | #432 | ok | same | same |
| 6 | flow-artifacts | #432 | ok | same | same |
| 7 | flow-gates | #419+#432 | ok (caption now agrees with the picture on "does not pass or fail a gate") | same | same |
| 8 | flow-running | #432 | ok | same | same |
| 9 | flow-lanes-many | #432 | ok | same | same |
| 10 | flow-long-loop | #432 | fixed (picture): the header round picker said Round 1 while the graph, breadcrumb pill and round chips are round 7 | same | same |
| 11 | flow-offline | #419+#432 | ok; "never falls back", "never silently" see ruling 4 | same | same |
| 12 | flow-pr-review | #419+#432 | ok | same | same |
| 13 | flow-you-ready | #432 | ok; the You panel carries no Planned mark although the caption says the Review queue is not in the app (see ruling 8) | same | same |
| 14 | flow-you-blocked | #432 | ok | same | same |
| 15 | flow-you-waiting-on | #432 | ok | same | same |
| 16 | flow-you-off | #432 | ok | same | same |
| 17 | flow-empty-tasks | #432 | ok | same | same |
| 18 | flow-empty-filter | #432 | ok | same | same |
| 19 | flow-truncated | #432 | ok | same | same |
| 20 | lane-anatomy | #432 | ok | same | same |
| 21 | lane-security | #419+#432 | ok | same | same |
| 22 | lane-finding-states | #419+#432 | ok; caption says "never a pass or fail", the sweep wording in the picture says "does not decide a gate" (see ruling 3) | same | same |
| 23 | lane-after-pass | #432 | ok | same | same |
| 24 | lane-rules | #419+#432 | ok; caption and picture note keep "never remove one" and "never a locked lane" (see ruling 5) | same | same |
| 25 | lane-same-engine | #419+#432 | fixed (picture): the Planned pill after the first drawer button wrapped onto the second row and read as a label on "Open the run"; it now sits under the button it labels | same | same |
| 26 | lane-same-engine-full | #419+#432 | ok; caption says "never chosen by default", the picture says "is not the default choice" (see ruling 4) | same | same |
| 27 | crew-map | #419 | ok | same | same |
| 28 | crew-map-list | #432 | ok | same | same |
| 29 | crew-map-one | #419 | ok | same | same |
| 30 | crew-map-deep | #419 | ok | same | same |
| 31 | crew-map-problems | #419+#432 | ok | same | same |
| 32 | crew-map-offline | #419+#432 | ok | same | same |
| 33 | crew-map-signedout | #419+#432 | ok | same | same |
| 34 | crew-map-acp | #419 | ok; "live never appears" see ruling 6 | same | same |
| 35 | crew-map-selected | #432 | ok | same | same |
| 36 | crew-node-stuck | #432 | ok; "never quiet" see ruling 7 | same | same |
| 37 | crew-header-redaction-off | #419 | ok | same | same |
| 38 | crew-board | #432 | ok | same | same |
| 39 | crew-card-reassign | #432 | ok | same | same |
| 40 | crew-card-addcheck | #432 | ok | same | same |

## Fixes

- `flow-long-loop` (picture): the round picker in the header read "Round 1"; the graph, the breadcrumb pill ("Round 7"), the chips (1 to 5, 6, 7 running) and the fix brief are round 7 (flow-task-loop reads "Round 2" in the same place). Now "Round 7". Caption unchanged.
- `lane-same-engine` (picture): in the run drawer the button "Run a second Security lane on another engine" is followed by its Planned pill; in the 340 px drawer the pill wrapped onto the second row, in front of "Open the run" (built), so it read as a label on the wrong button. The button and its pill are now one column block, the pill under the button, and "Open the run" on its own row. Caption unchanged (its Planned sentence is about Add reviewer and the wide graph).

## Checked against the app and left as they are (they match)

- flow-truncated: note and counts as `FlowView.tsx:148`, `BoardView.tsx:129` and `flow/frames.test.tsx` ("This crew has more tasks than one read covers; the newest are shown.", "6 of 500 shown", "+494 more").
- flow-running: "It blocks if the Finding check reproduces it. Until then it is shown, never counted." is the app string (`web/src/features/crew/flow/running.tsx:197`; the backend side is in `crates/orbyn-core/src/crew/review/README.md` and `tests/review_gates.rs`).
- lane-rules "never a locked lane": `RemoveLane.test.tsx:56` ("never offers one for a locked lane") and `crew/tests/review_controls.rs:283` prove it; crew-map-list "never the text": `map/map.test.tsx:72` proves it; crew-board "two counts and nothing else": `board/model.ts:50` and `model.test.ts:33`; lane-finding-states "never a pass or fail": `crew/review/README.md:45` and `tests/review_gates.rs` (fake engines report findings, never a pass or fail).
- Quiet at 5 minutes and May be stuck at 15: `crates/orbyn-core/src/crew/flow/map.rs` (`QUIET_SECS`, `STUCK_SECS`, `quiet_of`: running or changed approach only).
- Planned labels: the pictures of flow-all, flow-task..flow-you-off, lane-anatomy, lane-security, crew-map and the map frames carry the Planned pills the captions name (Pause crew, Stop crew, usage line, wide graph, Add reviewer, per-worker tokens, drawn tree, Reassign, Add a check). No "After the beta" is left in the 40 pictures or captions.

## Needs lead ruling

Absolute words that no code and no test proves, in frames whose feature has UI in `web/src` (so not softened here, per the rule); the Planned frames with no UI in `web/src` (lane-anatomy, lane-security, crew-card-addcheck, crew-card-reassign, crew-header-redaction-off) carry none.
1. flow-lanes-many: "There is no cap on lanes." (the app caps a map at `NODES_MAX` 64 nodes, `flow/map.rs`; that is the Map, not the Flow zoom, no lane cap found either way).
2. flow-task "never part of the author's thread" (Security lane own run); flow-task-loop "An unconfirmed finding never starts a loop"; flow-long-loop "the loop guard limits how often a worker retries after a failed check, never how many reviews run": design statements, no test found.
3. lane-finding-states caption "never a pass or fail" is proven by code (see above), but the sweep softened the same claim to "does not decide a gate" in the picture of this frame and in flow-gates; the two wordings sit in one frame.
4. flow-offline and lane-same-engine: "never falls back to the author's engine by itself", "Settings can allow ... by default, never silently"; lane-same-engine-full: "never chosen by default", "Crew always asks first", "the badge never changes the task's risk" (the picture says "is not the default choice"). The sweep changed the picture and left the caption in lane-same-engine-full; same engine as author is an app string (`crew/settings/crew.tsx:31`), no test of the defaults.
5. lane-rules: the caption keeps "can only add a lane or tighten one, never remove one" and the picture note keeps "never a locked lane"; the picture's own header line was softened to "a rule can add or tighten a lane". "never remove one" has no test (the removal tests cover locked lanes only).
6. crew-map-acp: "The word "live" never appears for it." `bus/post.rs:306` records "live" for an answer returned to a waiting `crew_ask`, whatever the engine, so an ACP worker waiting in crew_ask could carry "live"; `deliver.rs:158` (steer) is the path the sentence describes.
7. crew-node-stuck: "a running check or shell job counts as an event, so a long test run is never quiet": `quiet_of` looks at a running task only; no test of the event sources found.
8. flow-you-ready: the You panel (Looks good, Comment, Revert, "Not verified") is drawn without a Planned mark while the caption says the Review queue is not in the app ("The Review queue is not in this app yet") and the app draws only an inert Review button. The panel is the Planned part; it may want the pill the Review frames of the Autopilot section carry. Same for the You panels of flow-you-blocked, -waiting-on and -off (their Review button is drawn disabled, as the caption says).
9. Light contrast, the selected row of the Flow table (flow-all, flow-truncated, "3/3"): 11 px green text on the tinted chip, 4.37 by the scan and 4.08 in rendered pixels (darkest ink pixel against the chip), under 4.5. The unselected rows ("4/4", "2/2") are 4.8 and 4.9. The same 4.37 was on main before (`audit/after-beta-vocab.md`); the tint is the app's selected-row colour, so the fix is a token change in the app and here, not an edit of these frames.
10. crew-decisions (skipped, text only): see above.

## After the edit

Page rebuilt twice (same sha256). The 40 frames rendered again in all three themes: only flow-long-loop and lane-same-engine differ (pixels, dom and text); the other 38 are identical in pixels, dom and text in Light, Dark and Dim. The two changed pictures were opened again after the final edit in all three themes (6 images, each alone): "Round 7" in the picker; the Planned pill under the button, "Open the run" on its own row.

## Scans (edited page, the 40 frames, Light / Dark / Dim)

- Contrast, from rendered pixels (`tools/frame-contrast-overlap.mjs` copied to scratch with `color(srgb ...)` parsing added, viewport height 2400): 3573 text rects per theme, 2 skipped as dimmed on purpose, 168 skipped as covered by a drawer, dialog or popover. Lowest ratio: Light 4.37, Dark 4.80, Dim 4.76. Only below 4.5: Light flow-all and flow-truncated "3/3" (ruling 9, confirmed 4.08 in rendered pixels). Dark and Dim: none below 4.5.
- Overlap, flagged in all three themes and each viewed (intended): the run and route drawers over the header buttons and the graph (flow-offline, flow-running, lane-same-engine, lane-same-engine-full), the diff popover over the graph (flow-artifact-diff), the open menus and dialogs over the cards (crew-board, crew-card-reassign, crew-card-addcheck: the card title line clamp also reports a hit). Clip: ellipsis on card and row titles by design, 2 to 4 px line-box clips on node text (viewed, nothing cut), the lead node of crew-map-selected. Outside the frame: flow-all 1 element 1 to 3 px (the legend line, viewed, nothing cut) and connector svgs 16 to 26 px in crew-map-problems, -offline, -signedout (lines, not text).
- Proof the scan sees: a text span injected over real content of crew-sidebar-row went from 0 to 3 overlap hits ("Crew | INJECTED OVERLAP TEXT") in each theme; an injected 20 px overflow-hidden box with long text added 2 clip hits (4 to 6), and an injected element below the frame went from 0 to 1 outside hit, in each theme.

## Remaining unviewed

92 Crew frames remain (the 92 below, page order, picture frames; crew-decisions is skipped as text only). Batch 2 continues with the first 40 of them; "changed by" names the commits that changed the frame.

| # | id | changed by |
|---|---|---|
| 41 | crew-card-answer | #432 |
| 42 | crew-board-moved | #432 |
| 43 | crew-board-narrow-panel | #432 |
| 44 | levels-map | #419 |
| 45 | join-create | #419 |
| 46 | join-command | #419+#432 |
| 47 | join-waiting | #419+#432 |
| 48 | join-joined | #419 |
| 49 | join-revoke | #419+#432 |
| 50 | join-revoked | #419+#432 |
| 51 | lease-granted | #419 |
| 52 | lanes-message | #419+#432 |
| 53 | lanes-acp | #419 |
| 54 | needsyou-inbox | #432 |
| 55 | needsyou-inbox-off | #432 |
| 56 | needsyou-batch | #432 |
| 57 | needsyou-approval | #432 |
| 58 | needsyou-conflict | #432 |
| 59 | needsyou-background | #432 |
| 60 | needsyou-narrow-panel | #432 |
| 61 | join-remote | #419 |
| 62 | join-used | #419+#432 |
| 63 | join-command-other | #419+#432 |
| 64 | report-proof | #419 |
| 65 | report-stale | #419 |
| 66 | report-failed | #419 |
| 67 | report-rerun | #419 |
| 68 | report-after-pass | #419 |
| 69 | report-manual | #419 |
| 70 | report-preview-evidence | #419 |
| 71 | report-advisory | #419 |
| 72 | report-many | #419 |
| 73 | contract-publish | #419 |
| 74 | contract-changed | #419 |
| 75 | contract-node-alert | #419 |
| 76 | disagree-card | #432 |
| 77 | disagree-tiebreak | #432 |
| 78 | disagree-resolved | #432 |
| 79 | disagree-history | #432 |
| 80 | fork-menu | #432 |
| 81 | fork-compare | #432 |
| 82 | fork-rate | #432 |
| 83 | fork-running | #432 |
| 84 | fork-picked | #419+#432 |
| 85 | fork-inconclusive | #432 |
| 86 | fork-offline | #432 |
| 87 | autopilot-hard-denied | #419 |
| 88 | risk-reasons | #419+#432 |
| 89 | risk-popover | #432 |
| 90 | risk-high-on | #432 |
| 91 | risk-raised | #432 |
| 92 | review-reverted | #432 |
| 93 | trust-scores | #419 |
| 94 | background-list | #432 |
| 95 | background-templates | #432 |
| 96 | background-new | #419+#432 |
| 97 | background-new-label | #432 |
| 98 | background-new-schedule | #432 |
| 99 | background-triggers | #432 |
| 100 | background-runs | #432 |
| 101 | background-empty | #432 |
| 102 | background-narrow-panel | #432 |
| 103 | background-budget-stopped | #432 |
| 104 | tag-suggest-role | #419 |
| 105 | tag-flow | #432 |
| 106 | tag-board | #432 |
| 107 | tag-same-engine | #432 |
| 108 | tag-same-engine-security | #432 |
| 109 | crew-ledger-masked | #419 |
| 110 | crew-start-prefilled | #419 |
| 111 | crew-start-profile-invalid | #419 |
| 112 | crew-budget-from-settings | #419 |
| 113 | crew-budget-none-dialog | #419 |
| 114 | crew-start-independent | #419 |
| 115 | crew-start-redaction-off | #419 |
| 116 | crew-budget-set-table | #419 |
| 117 | guard-held | #419 |
| 118 | guard-held-second-key | #419 |
| 119 | guard-denied-no-second | #419 |
| 120 | guard-in-flow | #432 |
| 121 | guard-needsyou | #432 |
| 122 | guard-settings | #419 |
| 123 | autonomy-promoted | #432 |
| 124 | review-promoted | #432 |
| 125 | needsyou-demoted | #432 |
| 126 | dash-area-history | #419 |
| 127 | escape-log | #419 |
| 128 | oracle-settings | #419 |
| 129 | oracle-report | #419 |
| 130 | backtest-settings-unset | #419 |
| 131 | backtest-running | #419 |
| 132 | backtest-lane-picker | #432 |

## Not verified

The web app was not run (strings and looks come from `git show` of web/src, crates and docs). Absolute words in the "Needs lead ruling" list were checked by search of the app and tests only; a test that exists under another sentence would not have been found. Images are 1200 px wide renders of the stage; text was read at that size (one suspected typo, "the newest is shown", was a misread and was checked on a 3x crop). Frames changed only by #324 to #402 were not reopened: their own notes record the views, and some of those notes say text-only changes were "not re-viewed" (pixels unchanged); #419 and #432 touched some of them again, which is why they are in this list.
