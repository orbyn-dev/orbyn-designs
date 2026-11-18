# Pass 24: Crew capacity frames say what #707 built

Source of truth: orbyn-engineering origin/main `1a38c75b` (merge of #707), read only: `web/src/features/crew/capacity/live/{LiveCapacity,LiveSettings,LiveCoverage}.tsx`, `Planned.tsx` (WHY), `live/live.test.tsx`, `screens.ts`. Live findings from `audit/live-capacity-diff.md` (kept in its own worktree, not on main, so no frame cites it). Only status text changed, by `kit/fix_crew_capacity_built.py` (exec'd from `kit/crew.py` after `fix_crew_pinned_ref_recovery.py`; every exec line kept). No layout or markup change; the only markup touched is the `title` text of 12 Planned pills (a tooltip).

## Built now (said so in the frames)
Settings capacity states (unset, saved, saved-off, paused banner, loading, error, no plan), coverage (normal, gaps banner, empty, error with one dash tile, loading, not begun, low), the project picker and its menu (shown for two or more visible projects, checked project, Escape and click-outside close, reads that project only), projects loading, projects error, no project.

## Still Planned
Limit editor (Set a limit and Change the limit are drawn disabled beside a Planned pill, they open nothing; editor, editor-narrow, editor-error frames), the two Not measured lists and Try the 2 again, Open the Review queue (drawn disabled), the link from an area to its files, capacity-over and the other Review queue, Taskboard, digest, area and narrow card frames (sample data only), page head, tabs and breadcrumb.

## Changes (30 sections, 31 changed lines with the TOC; 418 of 448 sections untouched)
1. Built sentence on 17 frames: "#689" became "#707 (merge 1a38c75b, after #689)".
2. capacity-settings, -unset, -saved-off, -paused-banner, -no-plan: say the app draws the limit button disabled beside the Planned pill and it opens nothing. -unset: the old claim "the app's banner has no button" was stale (the app draws a disabled Set a limit); it now also says the live preview route draws the sheet alone (no window bar, no sidebar, no page head, no "Sample data" tag). capacity-settings: adds a Built line for the saved-limit state (from code and tests, not seen live).
3. capacity-coverage: the picker leaves its Planned list and gets a Built line (a plain label with one project, a menu with two or more).
4. capacity-coverage-empty: "the app draws no button here" was stale; the app draws Open the Review queue disabled beside a Planned pill, only when recording has begun. Pill tooltip changed to match.
5. capacity-coverage-picker and -picker-narrow: titles lose " (Planned)", descriptions say Built (not seen live: the checked service lists one visible project).
6. 10 sample-data frames (resumed, paused-board, paused-card, sampling, digest, coverage-area, narrow-panel, narrow-window, coverage-narrow-panel, coverage-narrow-window) and capacity-over: the stale "review capacity is not built in v1 ... no review limit, queue count, pause, sampling or coverage backend" is replaced (the routes exist and the settings and coverage pages read them; these screens do not). Pill tooltips changed to match. capacity-over says the Review queue is not in the beta and the same banner is built on the settings sheet.
7. Untouched on purpose: capacity-settings-editor, -editor-narrow, -editor-error (still correct), capacity-coverage-gaps-narrow (no stale text).

## Counts
Descriptions changed on 30 frames; Planned pill tooltips changed on 12; titles changed on 2; Built sentence on 17; picker frames built 2; frames still Planned by title 14 (editor x3, over, resumed, paused-board, paused-card, sampling, digest, coverage-area, and the four narrow card frames).
Second run and a standalone run of the script: byte-identical. Outside the 30 sections, their TOC link and the group-header line of capacity-settings, `artifacts/crew-designs.html` is byte-identical to origin/main (diff has 30 section lines, 1 TOC line, 1 group line).

## By-eye pass (fresh headless Chrome profile per theme, one image at a time)
30 changed frames x Light, Dark, Dim = 90 views seen: all capacity-settings*, capacity-over, -resumed, -paused-board, -paused-card, -sampling, -digest, capacity-coverage, -area, -gaps, -empty, -not-begun, -low, -error, -picker, -picker-narrow, -loading, capacity-projects-loading, -projects-error, capacity-coverage-no-project, capacity-narrow-panel, -narrow-window, capacity-coverage-narrow-panel, -narrow-window. Descriptions read in full and match the frames; no clipped or overlapping text from my edits.

## Overlap / clip / contrast scan
Per view: text boxes that intersect (overlap), text outside a clipping ancestor or in a scrolling box (clip), and text contrast from rendered pixels (screenshot canvas: background = most common colour, ink = furthest colour; 4.5, 3 for large). Proof it can fail: with an injected overlapping text, a clipped box and a near-invisible text on capacity-coverage-picker (Light) it reported overlap 6, clip 4, low contrast 2.
Result on the 90 views: identical to the same scan of origin/main (0 of 90 views differ), so nothing came from this change. Standing findings, all old: 18 overlaps in 6 views (picker and picker-narrow: the open menu over the tiles, intended; paused-board and paused-card: modal and card text over the board, intended); 0 clips; low-contrast reads are the project chip text and a few muted labels in the sample chat, partly sampling noise (text over an icon or a gradient), not touched here.
Pre-existing, not changed: 3 of 32 group headers overlap the first section's title by about 12 px (including "27. Review capacity and coverage" over capacity-settings), also on origin/main; out of scope for a text pass.
