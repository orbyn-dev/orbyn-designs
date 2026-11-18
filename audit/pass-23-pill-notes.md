# Pass 23: the sidebar update pill draws the Orbyn mark

Source of truth (app `origin/main`, read only): `web/src/features/workspace/app-chrome/Updates.tsx` `UpdatePill`: idle pill is `<Logo size={16} />` then "Updates available" plus " · N" when N > 0; Updating n/m uses a spinner and Update failed an alert icon. `web/src/product/ui/Logo.tsx`: the 16 mark is the pixel-grid drawing (ring, prompt, underscore in currentColor, dot in --logo-accent). `shell.css .update-pill`: 28px high, one line, gap 6px, text colour textSoft. Counts: `availableCount` = engines with an update + library when behind + app when it can be applied here.

Fix: `kit/fix_engineer_update_pill.py` (idempotent; second run changes 0; diff is 4 lines). The pill reuses the artifact's existing 16 mark symbol `#m-eng-16` (same coordinates as the code's grid 16), at 16x16, taking the pill's text colour. Text and counts already matched the code and the dialog rows (4 = app + 2 CLIs + library; 3 when the library is current), so only the icon changed.

## Counts
- Download-arrow "Updates available" pills found: 4 (engineer-designs.html), changed: 4, in 4 frames: update, update-current, update-notes, update-notes-library.
- Not touched: update-sources (6 pills; Planned, names sources which the code does not do yet; its arrow stays), the Brand frame's "Update pill and dialog row" card (already draws the mark and the exact text). No other artifact draws the pill. Updating n/m and Update failed are not drawn in any frame.

## Scripted (all 4 changed frames x Light, Dark, Dim = 12 checks, fresh Chrome profile per run)
Height 28 and one line, no text clip, pill inside its host, mark 16x16 inside the pill, no download arrow left, no overlap with other elements, no clipped elements in the frame. Contrast (text and mark, composited): 9.21 Light, 10.7 Dark, 10.94 Dim. All pass.

## By eye (11 images, after the last edit, one at a time)
Changed frames, 7: update Light, Dark; update-current Light, Dim; update-notes Dark; update-notes-library Light, Dim. The mark reads as ring, prompt and blue dot, centred beside the text, pill centred above Settings, dialog unchanged.
Siblings, 4 (no pill by design or unchanged): update-sources Light (arrows kept, 180px narrow sample), updateall-narrow Light, layout-breakpoints Dark, update-tracks-narrow Dark (narrow, folded sidebar: no pill drawn).

## Changed, not re-viewed by eye (scripted only), 5 of 12
update-notes Light and Dim, update-current Dark, update-notes-library Dark, update Dim.

## Limits
- Dot colour is `--logo-accent` (the page's accent); not compared pixel by pixel with the app. No collapsed-sidebar frame draws the pill, so none could be checked.
- The page keeps the design's own pill chrome (raised background, 11.5px) as before; only the icon was in scope.

## Rebase onto main 12d48ab9 (after #340)
Rebuilt from main: `git checkout origin/main -- artifacts/engineer-designs.html audit/fix-pr-ids-23.json`, then `kit/fix_engineer_update_pill.py` (4 pills changed; second run 0). Diff against main is exactly 4 lines in 4 sections, byte-identical elsewhere. `audit/fix-pr-ids-23.json` now holds `maint-states` (#340) and `update-pill`. Re-viewed after rebuild: update-notes and update-current in Light, Dark, Dim (6 images, mark and text correct); scripted checks re-run on all 12 combinations, all pass.
