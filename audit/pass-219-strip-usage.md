# Pass 219: no Crew tab strip shows its usage text cut to an ellipsis

Cause: pass 217 (#584) added a Review tab to the Crew tab strip. In 80 frames the usage text at the right of the strip stopped fitting and the strip's own `text-overflow: ellipsis` cut it ("...2h 14...").

## What the app does

Read at origin/main (git show only, tests not run):

- `web/src/features/crew/autopilot/review/review.css` `.crew-end`: `overflow: hidden; text-overflow: ellipsis; white-space: nowrap`, the same as the kit's `.cwtabs .end` (kit/crew.py). The kit CSS is the app's rule and stays.
- The same file hides it below a 640 px container: `@container (max-width: 640px) { .crew-end { display: none; } }`. The tab row also drops to 14 px side padding there.
- `CrewFrame.tsx` draws the text "Claude Code 412k of 1M tokens · Codex 62% of its weekly limit · 2h 14m" as sample data. The live strip (`flow/live/CrewTabs.tsx`) draws no usage; it moves tabs it cannot fit into a ⋯ menu.

So the app may cut the text, but only as a last resort; a design frame must not show a cut the app would not make. Fix order from the brief: shorten the text, then scroll, then the narrow layout.

## Change (kit/fix_crew_pass_219.py, wired last in kit/crew.py)

Measured in headless Chrome, Geist loaded, at 1400 and 3400 px viewports (the stage is a fixed 1200 px, so both give the same numbers):

| Frames | Before | After |
| --- | --- | --- |
| 77 with the sidebar open (strip 935 px, room 352 px) | "claude 412k of 1M tokens · codex 62% of its weekly limit · 2h 14m", 354 px, cut | drops " tokens": 314 px, whole (38 px spare) |
| crew-budget-exhausted | "codex 800k of 800k · opencode 500k of 500k · claude 412k of 1M", 365 px, cut | "/" for "of": 330 px, whole |
| report-proof, report-preview-evidence | nine tabs and the Planned pill leave 65 and 25 px, cut to "…" | no wording fits, so the usage span is `display:none`, as the app does in its narrow layout |

Nothing else changes: captions, titles and ids stay, frames that were not cut keep their text, and the script asserts for each frame that its HTML differs from the old only by that span.

Frames changed (80): crew-sidebar-row, crew-map, crew-map-many, crew-map-problems, crew-map-selected, crew-map-open-board-missing, crew-budget-start, kc8-resumed-card, kc8-resumed-stopped-again, kc8-stopped-reasons, kc8-stopped-could-not-start-dismissed, crew-header-redaction-off, crew-board, crew-card-reassign, crew-card-cancel, crew-card-addcheck, crew-card-answer, crew-board-many, crew-board-drag, crew-board-moved, crew-header-redaction-off-board, join-create, join-command, join-waiting, join-joined, join-revoke, join-expired, join-revoked, lease-list, lease-request, lease-granted, lease-transfer, lease-conflict, lease-expired, lease-blocked, lanes-many, needsyou-inbox, needsyou-inbox-off, needsyou-batch, needsyou-approval, needsyou-conflict, needsyou-empty, needsyou-reading, needsyou-many, needsyou-stop, kc8-resumed-inbox, needsyou-background, watch-needsyou, needsyou-daily-budget-stop, needsyou-daily-budget-stop-no-reset, needsyou-could-not-start, kc4-low-disk-task-row, kc4-low-disk-task-row-mb, needsyou-source-error, join-remote, join-used, join-command-other, contract-node-alert, tag-board, crew-start-prefilled, crew-start-profile-invalid, crew-budget-from-settings, crew-budget-none-dialog, crew-start-independent, crew-start-redaction-off, crew-budget-set-table, needsyou-demoted, capacity-paused-board, capacity-paused-card, backtest-lane-picker, needs-one-source-board, needs-one-source-inbox, needs-one-source-merge-gate-waiting, needs-one-source-working-board, needs-one-source-cleared, kc2-close-lead-could-not-stop, kc2-close-lead-could-not-stop-board, crew-budget-exhausted, report-proof, report-preview-evidence.

## Checks

- Idempotent: a second exec prints "already applied"; rebuilding on main reproduces the artifact byte for byte first.
- Bytes outside the usage span identical (diff of the 80 changed lines: only "tokens " removed 58, " tokens" removed 19, " of " to "/" 3, `style="display:none"` added 2).
- Scan of all 405 strips with a usage span at 1400 and 3400 px: 0 truncated, 2 hidden, 0 page overflow. Text scan: no `.end` text ends in an ellipsis.
- html.parser balance per changed frame equals the old frame's.
- By eye, Light, Dark and Dim: crew-map, crew-board, kc8-resumed-card, crew-budget-exhausted, report-proof, report-preview-evidence (changed), crew-map-narrow-window and crew-board-narrow-window (640 px) and mergequeue-narrow-panel (narrow panel; unchanged, they draw no usage span). Usage text contrast 5.7 (Light), 6.9 (Dark), 7.8 (Dim); the colour did not change.

## Unverified or known

- Narrower than 640 px: no changed frame is that narrow; the narrow frames draw no usage span, as the app hides it there. Not re-measured at 320 px.
- Another sample text in the page header ("... 3 wor…" in report-proof, "... claude …" in report-preview-evidence) is cut by the header, not the strip; it predates pass 217 and is left alone.
- The app's own strip at 935 px with its real Review tab width was not measured (the app was read, not run).
