# Pass 204: the 14 Review coverage frames re-read, and the remaining "not built" / Planned captions judged frame by frame

Page `artifacts/crew-designs.html`. Script `kit/fix_crew_pass_204.py`, exec'd last by `kit/crew.py` (after pass 200). 652 screens, ids stable, nothing added or removed. 81 frames edited (48 pictures, 33 caption-only). Every other section is byte-identical (checked against the page before: 652 sections in the same order, 81 differ, the head and tail equal). A second exec in the same namespace prints "already applied"; a second build is byte-identical. The page is regenerated, never hand-edited.

App read at `origin/main 9938b23bb` by `git show` only (the app checkout never moved). Tests read, not run.

Label rule used (the lead's): Beta only where the web draws it and a named web test covers it; service only is "Service built and tested (<tests>); the web does not draw it yet, so it is Planned"; a narrow layout with no width test stays Planned for the layout.

## What was wrong (found, fixed)

| Claim on the page | What the app has | Frames | Fix |
| --- | --- | --- | --- |
| "The drawn tree is Planned: the beta Map is the nested list of crew-map-list, at every width", plus a Planned bar on the picture | `MapView.tsx` draws the tree from 640 px up with up to eight workers and the nested list below 640 px or past eight workers (`bb462bad8`, `b814d0ce8`, 20 and 21 Nov; `map.test.tsx` describe "the wide Map tree from the map route" (5 tests), "is the drawn tree in a wide panel with a few workers", "is a list past eight workers even in a wide panel (crew-map-many)", "draws the lead, then each worker under it, ... when the panel is narrow"). Branch, per-worker tokens and subagent rows are Planned chips in the app ("keeps per-worker tokens and the branch Planned, naming the reads the map does not carry", "draws one subagent report beside each worker: reported without inventing the rows, ..."). Pass 185 judged `crew-map` Beta but the sentence stayed in 35 frames | the 35 frames below | caption sentence replaced (Beta, the tests, what stays Planned); the picture's whole-tree bar removed, or narrowed to "The branch and the subagent rows are Planned" / "The branch is Planned" where the picture draws them |
| "The swim lanes with arrows are Planned: the beta Lanes tab is the lanes listed ... at every width" | `LanesView.tsx` draws swim lanes wide (`swimLayout`) and the list only when narrow; `map.test.tsx` describe "the conversation lanes' swim lanes" (4 tests), "draws the swim lanes and not the list when the panel is wide", "draws the lanes as the list of members, with no swim lanes, when the panel is narrow"; lane level is a Planned chip | lanes-main, lanes-message, lanes-acp, lanes-many, lanes-empty, lanes-messages, lanes-narrow-panel | sentences replaced; the picture's bar kept only as "A lane's level is Planned" where L1/L2 are drawn (3), removed where not (2) |
| "Not built: the tab strip, which Engineering builds" | `LogHead.tsx` `LogTabs` + `PossibleCount`; `head.test.tsx` "shows the count the log reads, ...", "keeps the tab with 0 when none waits, and draws the count in full with its separator when many do", "reads out an ellipsis as a status while the log is read, ...", "says can't read, with a dash and never a zero, ...", "draws the same strip in a 640 px window and in the 320 px panel" (all five states of the frame, both widths; escape-log and escape-empty already said Built) | entry-crew-escape-tab-states, entry-crew-escape-tab-states-narrow-panel | flipped to Beta with the tests (the 320 px strip by a stubbed width, not measured) |
| "native discovery of a local skill is not built" (21 captions) | `4c7b03977` (24 Nov): a Claude Code run on the Default profile gets a private read-only copy of the approved local skills, `--add-dir` (`conversation/runs/turn.rs local_view`; `claude/tests.rs a_local_skill_view_is_added_after_the_existing_add_dir_entries`; `crew/tests/proposals.rs an_approved_skill_reaches_a_native_run_through_its_read_only_copy`; `tools/skills.rs a_non_native_or_limited_route_gets_no_local_view`); no web part. The picture's sentence (the app's own words, tools only) stays true but not the whole path | kc9-skill-proposal-card, -card-narrow, -review, -review-narrow, -review-refused, -confirm, -confirm-refused, -approving, -approved, -approve-failed, -approve-moved-on, -dismiss-confirm, -dismissed, -stale, -review-stale, -none, -skills-item, -skill-added, kc9-skills-added-group, -group-narrow, -group-empty | clause replaced with the real path and tests; pictures unchanged |
| "Agent-written" as the live page's count label (picture) and "the app draws no agent or person count by authorship ... both drawn as Planned in How to read this" | `LiveCoverage.tsx` labels the count "Agent or unconfirmed" in the as-of line, both table headers and How to read this (`a92d3cc94`, 19 Nov); no "Person" row; no test asserts the label | capacity-coverage, capacity-coverage-picker, entry-crew-coverage-back-capacity, entry-crew-coverage-back-log | as-of line, two headers and the first legend row redrawn; the Planned "Agent or unconfirmed" row removed; "Person" stays Planned; caption says built, asserted by no test |
| `bdb5fd4c6` (29 Nov, after the last read): the final-Undo toast, the failed digest save, a proposal no longer open, the projects error | `UndoToast.tsx` pushes "That delete is final now." on a 404 (`undo.test.tsx "says the delete is final when the service no longer takes it back"` asserts it and that "lesson not found" is not shown); `DigestTime.tsx` says "Could not save the daily digest time." for any failed save; `SkillProposalPage.tsx` goes back to Lessons for a read that no longer holds the proposal open (`review.test.tsx` two new tests); `LessonAddPage.tsx`/`LessonCardPage.tsx` draw Back to Lessons above "Can't read the projects" (`states.test.tsx`) | lessons-delete-final (picture + caption), settings-crew-digest-save-failed (caption), kc9-skill-proposal-approve-unknown ("the page draws nothing" gone), kc9-skill-proposal-approve-moved-on (second path noted), lessons-projects-error (picture + caption) | each corrected to the app's words |
| the Map's "Sign-in to codex isn't confirmed." and "codex can't start." | `map/model.ts engineProblem`: "codex: Sign-in unconfirmed", "codex: Broken"; `model.test.ts "words the engine registry's five states, with no offline value"`, `map.test.tsx "draws each engine's registry word in the list, on its row and, for the four that cannot take work, in a banner"` | crew-map-engine-states | two lines redrawn, caption says Beta with the tests |
| "the service finds a conflict when a merge is tried and has no forecast" | the service also forecasts queued merges by a dry-run `git merge-tree` (`e3b15a39e`; `crew/tests/autopilot_forecast.rs queued_candidates_that_would_conflict_are_forecast`, `clean_queued_candidates_are_not_forecast_as_conflicting`, `a_repository_with_a_merge_driver_is_not_dry_run`); the web does not draw it (merge queue page is a preview on sample data) | mergequeue-forecast | caption: service built and tested, the web does not draw it, so Planned; the graph forecast and the router order stay Planned |
| a quoted test title that is not one | the test is `it.each(...)("says only No project to show when the service lists none (%s), with no header, map or zero")` | capacity-coverage-no-project | quote corrected |

The 35 frames of the tree sentence: crew-sidebar-row, crew-map, crew-map-one, crew-map-deep, crew-map-problems, crew-map-offline, crew-map-signedout, crew-map-acp, crew-map-selected, crew-budget-start, crew-budget-none, crew-header-redaction-off, levels-map, levels-l0-selfreported, join-create, join-command, join-waiting, join-joined, join-revoke, join-expired, join-revoked, lease-granted, lease-expired, lease-blocked, join-remote, join-used, join-command-other, contract-node-alert, crew-start-prefilled, crew-start-profile-invalid, crew-budget-from-settings, crew-budget-none-dialog, crew-start-independent, crew-start-redaction-off, crew-budget-set-table; plus crew-node-states (own wording; picture header line redrawn). Also corrected by hand: crew-map (the subagent sentence: card and word are drawn, the rows are Planned), crew-map-list ("at every width", "the drawn tree is Planned"), crew-map-many (the switch past eight workers is built; grouping, search, filters, toggle are not), crew-decisions ("Map or list"), crew-map-narrow-panel ("the drawn tree is Planned").

The join-* and lease-* frames stay Planned for what they draw (join, leases): only the tree sentence was wrong. Pass 200's "join kept" covered the join code, not this boilerplate.

## Part 1: the 14 capacity-coverage frames, frame by frame

Checked: `LiveCoverage.tsx`, `live/live.test.tsx` (every coverage test read), `live/screens.tsx`, `Planned.tsx` (WHY), `coverage-*.tsx`, `frames.test.ts`, `screens.ts` (the sample frames are still reached through the Preview route), `entry.test.tsx` (crew/ root) and `head.test.tsx`; `git diff --stat 8eff3a58b origin/main -- web/src/features/crew/capacity` is empty. Every quoted test title exists (one title was quoted wrongly, below); UI strings ("Crew is not connected to this app yet", "No agent-written lines are recorded yet", "Can't reach the Orbyn service.") are in the app.

| Frame | Verdict | Evidence |
| --- | --- | --- |
| capacity-coverage | fixed | label "Agent or unconfirmed" (picture and caption, see above); "Planned: page head, tabs and breadcrumb" true (`Frame live`, no head); "Planned: link from an area to its files" true (`live.test.tsx "marks the link from an area to its files as Planned, drawn as text, not as a control"`); picker Built true |
| capacity-coverage-area | kept (Planned) | the live page has no area view; the sample screen is reached only through Preview (`DrawnScreens.tsx`, `frames.test.ts`); authorship wording ("Agent-written" file column) is the Planned design |
| capacity-coverage-gaps | kept | banner alone built, `live.test.tsx "heads a map with gaps by the banner alone: no button, no list, no Planned pill, no split by reason"` and "names the merges that are not in the map, ..."; the two lists and Try the 2 again Planned (the test asserts none drawn) |
| capacity-coverage-gaps-narrow | kept (Planned layout) | same split; no width test |
| capacity-coverage-empty | kept | `live.test.tsx "is empty when recording began but no merge has lines"`, "with recording begun and no lines, says so once and draws the Open the Review queue button as Planned and disabled" |
| capacity-coverage-not-begun | kept | "says Not measured when provenance never began, and draws no zero", "before recording began says every merge is Not measured with their count, and has no Review queue button" |
| capacity-coverage-low | kept | "a map of a few merges gets the same banner and exact counts as any map: no thin label and no cutoff" |
| capacity-coverage-error | kept | "a failed read draws the banner, the raw error as the service gave it and one dash tile, never one per area", "shows the read error, and Try again reads once more" |
| capacity-coverage-picker | fixed (picture) | as-of line label; picker tests ("with one project the chip is plain text: no menu to open", "with several projects the chip opens a menu ...", "closes the menu on Escape ...", "closes the menu on a click outside ...", "a late answer for the project that was left does not replace the chosen project's map") exist; the menu's narrow layout is not asserted (stays as the caption says) |
| capacity-coverage-picker-narrow | kept | same tests; layout stays unasserted, said in the caption |
| capacity-coverage-loading | kept | "says it is loading while the read is out", "draws the header with the project's name at once while the coverage is read" |
| capacity-coverage-no-project | fixed (quote) | the title in the caption was not a real title (see above); the test is the `it.each` for settings and coverage |
| capacity-coverage-narrow-panel | kept (Planned) | sample screen only (`coverage-narrow-panel.tsx`, `frames.test.ts`); live page has no card layout |
| capacity-coverage-narrow-window | kept (Planned) | same |

## Part 2: the remaining "not built" / "does not draw" / Planned captions

Method: every Crew caption saying not built, not drawn or does not draw that was not named by passes 198 and 200 and outside their families (63 frames), plus the 9 frames no audit note names at all, plus the ones the mixed claims led to. Each claim read, then `git show origin/main:<path>` and the named tests. "kept" = the claim holds at `9938b23bb`.

| Frame | Verdict | Evidence |
| --- | --- | --- |
| crew-panel-map | kept | 320 px panel is the list, no `.mp-subcard` (`map.test.tsx "draws the lead, then each worker under it, ... when the panel is narrow"`) |
| flow-all | kept | no Pause/Stop crew or usage line route (FlowHead says so, pass 198); no wide graph in `FlowZoom.tsx`/`FlowView.tsx` (grep empty); crew list under the row not drawn |
| flow-empty-crews | kept | `FlowView.tsx` "No crews running"; `pick.test.tsx "says No crews running when the service lists none"` |
| kc8-resumed-detail | kept | Beta with its limit; titles in `model.test.ts` exist |
| kc8-resumed-inbox-narrow | kept (Planned layout) | `workerStoppedTwice.test.tsx` wide only; `panel.test.tsx` has no item of this kind |
| needsyou-could-not-start | kept | `couldNotStart.test.tsx`; the two dialogs are described, not drawn, as said |
| needsyou-many | kept | no grouping or count line in `NeedsYouInbox.tsx`/`model.ts`; "Approve opens the Approvals tab" `inbox.test.tsx "Approve opens the Approvals tab where the approve-once flow runs: no dialog, no request, no inline flow"` |
| settings-crew, settings-crew-worker-provider-error | kept | `CrewEntries.tsx OracleEntry` ("Planned: no code reads or writes the independent oracle yet") |
| guard-settings | kept | `settings.frames.test.tsx` asserts no Mark a target button |
| review-promoted, autonomy-promoted | kept | no promotion code (`git grep promot` under autopilot and the web, hits only the sample queue) |
| background-new-label, background-new-schedule, background-triggers, background-runs, background-empty | kept | the files changed since the pass 165 read only by the run page and `runChipOf`/`runDetailView` (diff read); named tests exist |
| background-narrow-panel, background-budget-stopped | kept | `BackgroundCards` and `StoppedBudgetItem` still exported and unmounted (`git grep`) |
| escape-log, escape-empty | kept | report route absent (`escape/dashboard.tsx`, `live/model.ts` say so); tab strip and Settings link Built, now with the tests |
| escape-dashboard | kept | `GET /api/crew/escapes/report` absent from `crates` |
| escape-detail | kept | model not recorded (`live/model.ts`); per-area counts service-only (pass 198) |
| entry-crew-review-escapes, -clear, -empty, -loading, -error, -narrow-window, -narrow-panel | kept | `CREW_TABS` has no review tab (`product/state/route.ts`); the three pages it opens exist |
| entry-crew-escape-tab-states, -narrow-panel | fixed | see above |
| capacity-over | kept | no Review queue tab |
| oracle-empty, oracle-not-measured | kept | no built or not-built claim to check |
| lessons-list, -use-off, -hidden, -empty, -error, -from-escape, -card-hidden-by-cap, -deleted-undo, -deleted, -list-narrow | kept | their "not drawn" sentences are about earlier pictures; `lessons/` changed since pass 191 only by `bdb5fd4c6` |
| lessons-projects-error, lessons-delete-final | fixed | see above |
| kc9 (15 frames of the list above) | fixed (caption) | native discovery clause; the other claims kept |
| kc2-close-lead-could-not-stop, -board | kept | `board.test.tsx` and `couldNotStop.test.tsx` titles exist |
| kc10-notify-task-stopped, -digest, -what-notifies | kept | `text.ts`/`needs_you.rs` unchanged since pass 190 (`git log ea5eee279..origin/main` empty for notify) |
| crew-map-many, crew-map-engine-states, crew-map-problems, crew-sidebar-row | fixed | see above |
| crew-scope-all-projects | kept | `CrewPick.tsx`; `pick.test.tsx "lists each crew with its tasks and finished count, picks the first, ..."` |
| backtest-lanes-last-failed | kept | pass 198 corrected its sentence; the rest holds |
| entry-crew-coverage-back-capacity-narrow-window, -panel | kept | sample narrow frames, Planned; the wide frames' picture is fixed above |
| mergequeue-forecast | fixed (caption) | see above |
| settings-crew-digest-save-failed | fixed (caption) | see above |

## Not verified / remains

- The 63 captions were judged on their not-built sentences; their other claims (Built with named tests) were checked for test existence, not re-read assertion by assertion.
- The 5 tree tests and the 4 lane tests run in jsdom with a stubbed width: the 640 px and eight-worker switch is asserted, the layout is not measured, so "Beta" for the tree and the swim lanes means drawn and tested, not pixel-checked against the app.
- The crew-map frames' pictures still draw the branch value and the two subagent rows as the design shows them; the app draws chips ("branch Planned", "A read that names them is not built."). The picture says so only in its corner bar and in the caption.
- crew-map-engine-states: the wire values in mono beside each card are a design note, not drawn by the app.
- No test asserts the "Agent or unconfirmed" label.
- Not looked at one by one: the `kc9` captions' other Built claims, the lessons captions, line references elsewhere on the page that may have drifted (pass 200's list is unchanged).
- No app run.

## Checks

- By eye, whole frame: capacity-coverage (Light), crew-map (Dark), join-remote (Light), join-joined (Dim), lanes-main (Dim), crew-map-engine-states (Light), lessons-projects-error (Dim), lessons-delete-final (Dark), crew-node-states (Light), entry-crew-coverage-back-log (Dim). The 38 pictures that carry the changed corner bar were cropped around the bar and viewed in Light, Dark and Dim (three contact sheets, 114 crops); the two lanes pictures whose bar was removed and capacity-coverage-picker, entry-crew-coverage-back-capacity were checked by the text diff and the scan, not each viewed. Text diff of all 48 changed pictures against the page before: only the intended strings differ (the bar text, the engine lines, the toast, the Back link, the coverage label and legend).
- Scan (`tools/frame-contrast-overlap.mjs`, scratch copy with `<meta charset="utf-8">`, 48 frames, 3 themes, before and after): min contrast 4.97 Light, 4.80 Dark, 4.76 Dim, identical before and after (the minimum is the existing `crew-node-states: Failed` text); 0 below 4.5; overlap, clip, outside and below findings identical before and after in all 144 runs (the dialog and menu overlaps and three svg offsets of existing frames); 0 new. The injected-overlap proof is flagged (the scan sees). In `crew-start-prefilled`, `crew-start-redaction-off` and `join-create` the corner bar sits partly behind the dialog, exactly where the old bar sat.
- `html.parser` balance of the whole page: 13 bad, 21 open before and after; each changed picture equals its own before (asserted in the script).
- Idempotence and byte identity: second exec "already applied"; second build byte-identical; 652 sections, ids and order equal, 81 differ, nothing outside sections differs.
- Rebased onto `origin/main` after #569 and #570 (engineer passes 205 and 206), whose scripts patch one sentence of a crew-designs section outside `kit/crew.py`: a fresh `crew.py` build lacks that sentence, the committed page keeps it. Checked on the committed page against `origin/main`: 652 sections in the same order, exactly the same 81 sections differ as in my build, nothing outside sections differs.
- Captions: no angle bracket and no em dash in the added text (asserted); the stale sentences this pass corrects are asserted absent from every caption and picture.
