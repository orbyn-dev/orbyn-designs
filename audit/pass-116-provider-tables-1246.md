# Pass 116: every Providers-table frame redrawn to the In use track of 88 px (app #1246)

One new script, `kit/fix_engineer_provider_tables_1246.py`, on designs origin/main 7c52e1a8. Idempotent (second run prints "already applied", sha1 equal). 16 sections changed (picture and caption), 117 row templates. No frame added or removed; ids, TOC and the screen count unchanged; every byte outside the 16 sections identical (asserted); h2 and Beta/Planned labels unchanged; frame sizes unchanged. App read only (`git show origin/main:<path>`, clone HEAD never moved), origin/main 17b32844d (#1246 merge, feature commit 2b6fbc859): `settingsDesign.css`, `providerTable.test.ts`, `ProviderTable.tsx`.

## What the code draws (it decides)
- `.set-tbl.prov` is `28px minmax(120px, 1fr) 90px minmax(130px, auto) 60px 88px` (In use was 72). Below 800 px of table width Version is hidden and the grid is `28px minmax(120px, 1fr) minmax(130px, auto) 60px 88px`. Gaps 12 px, row padding 4 px each side.
- Fixed tracks with Version 28 + 90 + 60 + 88 = 266, Status min 130, five gaps 60, padding 8 = 464: the name is 336 px at the 800 px threshold (was 352). The threshold itself is unchanged (800; the settings body caps the table at 864).
- Without Version: 28 + 60 + 88 = 176, four gaps 48, padding 8: at 528 px the name is 166 px beside a Status of 130 px (was 182).
- `Status`, `Labels` and `LABEL_TEXT` unchanged since pass 111: no Planned/Beta label changes.

## Measured in the frames (headless Chrome, before and after)
- Wide frames: table 843 px (window 1160, sidebar closed). Columns 28 / 379 / 90 / 130 / 60 / 88 (name was 395). 28 + 379 + 90 + 130 + 60 + 88 + 5 x 12 + 8 = 843.
- Narrow frames: table 527 px in the frame (528 px in the app: 560 minus 2 x 16). Columns 28 / 165 / 130 / 60 / 88 beside one pill (was 181); 128 beside Ready and Not verified, Status 167 (was 144 / 167); 120 beside three pills, Status 175 (was 191).
- The Not selected pill is 85.09 px wide in the frame (the design's `.st`), which is what Eng 1 measured in the app (85.1 px). In the 88 px cell it sits 2.9 px inside the cell (before: 9.1 px past the row edge). So no pill change is needed in the pictures; the only picture edit is the In use track, 72 to 88 px, in every row template (header row included).
- Heights: frame heights are unchanged. Rows wrap a little more at the narrower name column (provider-list-narrow Claude (CLI) 94.6 to 112.0 px; claude-path-providers-list-narrow SDK 101.4 to 118.8 and CLI 94.6 to 112.0; engine-acp-list-failed 50.2 to 67.6; the failed/signed-out narrow rows 7 to 30 px taller). Space below the last line (last leaf to frame bottom), narrow frames: provider-list-narrow 38.1 to 20.8, claude-path-providers-list-narrow 55.5 to 20.8, signed-out-narrow 77.3 to 40.7, failed-narrow 74.2 to 60.3, ready-narrow 70.4, not-installed-narrow 62.9; wide frames 75 to 151 (engine-acp-list-failed 158.7 to 141.3). Nothing is clipped (no scroll/hidden overflow in any frame).

## Changed (16 sections)
Wide (10): provider-list, provider-list-more, provider-extras, engine-acp-list-ready, -only-ready, -signed-out, -not-installed, -failed, acp-status-list-mixed, claude-path-providers-list.
Narrow (6): provider-list-narrow, engine-acp-list-ready-narrow, -failed-narrow, acp-status-list-signed-out-narrow, -not-installed-narrow, claude-path-providers-list-narrow.
- Pictures: In use track 72 to 88 px in every row template.
- Captions: the tracks sentence (In use 88, name 379 px here, 336 px at exactly 800 px; 9 wide frames), the narrow budget (In use 88 px; 166 px name in the app, frame numbers; 5 narrow frames), and the sentence "the pill runs about 9 px past the row's edge" (4 frames with the pill) is gone, replaced by the fit (85 px pill in the 88 px cell). Row heights in the narrow caption are now the frames' (44 to 67 px with a short line, 85 to 119 px with a sentence or the Claude path link), not the old app numbers.
- Not touched: the layouts that are not this table (s-providers with its 56 px In use, enginehost-*, engine-new-*, updateall-*, host-picker-*, the crew tier pickers); s-providers stays the open question from pass 95.

## Checks (CI off, temporary)
- Script asserts: 117 templates in the expected 16 sections, stage edit reversible (reverse equals old), the Not selected pill only in the four sections that had it, h2 and frame sizes identical, ids/TOC/screen count stable, bytes outside the 16 sections identical, no leftover "60px 72px", "past the row", "395 px", "182 px beside", "In use (72 px)"; second run a no-op.
- html.parser: unbalanced count of the 16 sections 0 before and 0 after.
- By eye, after the final edit, fresh headless Chrome per theme (`tools/frame-pixels.mjs`) from a copy with `<meta charset="utf-8">`, one image at a time, whole frames: all 16 pictures in Light, Dark and Dim (48 images): In use column at the right edge of the row, switch or pill inside it, nothing overlapping or clipped, Claude (CLI) row's Not selected pill inside the cell.
- Contrast from real rendered pixels (scratch copy of tools/frame-contrast-overlap.mjs: colours through a canvas because the original crashes on `color(srgb)`; viewport height 2400), 16 frames x 3 themes, 1073 text rects per theme: minimum 5.05 Light (Running chip), 5.31 Dark, 5.51 Dim; none below 4.5. No overflow, clip or overlap flag; the proof (an injected overlapping span, an injected overflow:hidden element and an element outside the frame) is flagged (overlap 1, clip 2, outside 1; 0/0/0 without) in Light.
- Caption-only text proofread in place (provider-list, provider-list-narrow, engine-acp-list-ready).

## Not verified
The app was not run. Frame numbers are the design's CSS at the app's tracks; the app's own name/Status widths (166 px at 528) are arithmetic from the stylesheet, and the design's frame measures 1 px less (527 px table) with Status pills 1 to 3 px different from the earlier app measurement (pill text widths). The 85.1 px pill width is Eng 1's live measurement, not mine. Heights of rows in the app (38 px one-line row in the old note) were not re-measured; the captions now state the frames' numbers.
