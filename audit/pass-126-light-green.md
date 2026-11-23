# Pass 126: Light green #047857 -> #046c4e (app PR #1247)

Script: `kit/fix_light_green_046c4e.py` (idempotent, asserts counts and bytes). Pages: `engineer-designs`, `crew-designs`, `components`, `crew-motion`.

## What the app changed (origin/main `web/src/styles/tokens.css`, commit 23dbe60f4 "Light green text meets 4.5:1")

One line: Light `--color-green` `#047857` -> `#046c4e`. Unchanged and mirrored as such: Dark `#34d399`, Dim `#6ee7b7`, `--color-greenSoft` `rgb(16 185 129 / 9%)` (the page's `--green-bg`), `--color-greenSolid` `#10b981`. No Light tint was computed from the old hex (searched `rgba(4,120,87`, `4 120 87`, `oklch` forms: none), so the soft backgrounds stay.

## Substitutions (7 files written)

| File | Needle | Count |
|---|---|---|
| artifacts/engineer-designs.html | `.app{--green:` (Light token in the shared head) | 1 |
| artifacts/engineer-designs.html | Light "Green" swatch + value text, theme-editor frames | 7 swatches + 7 texts |
| artifacts/crew-designs.html, components.html, crew-motion.html | `.app{--green:` | 1 each |
| kit/crew_head_pinned.html (Crew head that `kit/crew.py` reads), kit/extra.css (shared head), kit/eng_settings_a.py (`TOKS`) | same value | 1 each |

Occurrences of `#047857` before / after: engineer 15 / 0, crew 1 / 0, components 1 / 0, crew-motion 1 / 0. Script asserts: undoing the substitution returns the original bytes exactly (nothing else moved); same length; Dark/Dim `.app[data-th=...]` rules identical; section ids, `<section` count and TOC links identical; second run prints "already done" for all 7 files.

No caption names the green hex in prose (Components "Text colour" caption names t3 and amber only).

## Held pages (not edited), occurrences of `#047857`

account-designs 1, notes-designs 1, planner-designs 1, studio-designs 1, orbyn-dev-designs 1, motion-designs 1, engineering-phase-0 1, planner-desktop-shell 1 (platform-plan 0). Each is the same Light `--green` line in its head.

## Contrast from rendered pixels (Light)

Tool: `tools/frame-contrast-overlap.mjs`, scratch copy patched for `color(srgb)`, no-`.stage` sections, viewport 1400x2400, copies with `<meta charset="utf-8">`. Median of the pixels behind the text (text made transparent) against the computed text colour. Every frame of each page: engineer 1595, crew 507, components 25, crew-motion 24.

| Frame / text | Before | After |
|---|---|---|
| Crew flow-all, "3/3" chip | 4.37 | 5.13 |
| Crew flow-truncated, "3/3" chip | 4.37 | 5.13 |
| Crew risk-popover "Done" | 4.18 | 4.91 |
| Crew risk-popover "Passed" | 4.18 | 4.91 |
| Crew risk-popover "No findings" (x2) | 5.05 | 5.93 |
| Crew flow-long-loop "1 open", "1 regressed" | 4.62 | 5.43 |
| Engineer, lowest green text (before: acp-label "Ready", runpage "Confirmed · fixed") | 4.66 | 4.81 (input-multiline) |
| Components, lowest green (status "Available") | 5.05 | 5.93 |
| Crew-motion, lowest green (board-move "Passed") | 4.66 | 5.47 |

Green text or pill below 4.5 (computed colour with green hue, all frames): Crew 4 before (flow-all, flow-truncated, risk-popover x2), **0 after**. Engineer 0 before and after (the Engineer page has no risk-popover frame; its "Done/Passed/No findings" read 4.66 or above before). Components 0, crew-motion 0. Green rects measured: engineer 274, crew 463, components 4, crew-motion 10 (same count before and after).

Not green, below 4.5 before and after, unchanged, outside this pass: Engineer pr-row-variants and pr-row-tooltips (16 rects, near-black text on a transparent pill read as 1.0, 3.09; the same on origin/main), crew-motion panel-from-empty "Open a tab" (1.1) and rules table header (3.42).

Overlap, clip, outside-frame and skipped counts per frame: identical before and after on all four pages (0 frames differ). Total text rects 95567 / 33103 / 701 / 522, same before and after.

## Dark and Dim

CSS: Dark and Dim `--green` rules byte-identical (asserted). Rendered (pixel hash, every frame, fresh Chrome): Crew 507 frames Dark 0 differing, Dim 0; crew-motion 0 / 0; components 0 / 0 (one Dark `status` hash differed in the full run and was identical in four isolated runs: render noise); Engineer Dark 36 differing in the full run, 29 of them narrow frames that differ from themselves between two unchanged runs (noise), 7 real. The 7 real ones (Dark and Dim) are the Light token tables: s-x-theme-editor, s-x-theme-editor-error, pb-k55-sub-page, pb-k15-start, pb-k15-selected, pb-k15-shared, pb-k15-cancelled. Those draw the Light theme file as hard-coded literals (swatch and value), so they show the new Light value in every theme by design; their DOM differs only by those two strings.

## By eye (Light, whole frames, one image each)

Crew: flow-all, flow-truncated, risk-popover, approval-allowed, guard-held-second-key, approval-keys-disagree, approval-one-vendor (the four with the largest green area on the page after flow-all/truncated). Engineer: s-x-theme-editor, s-x-theme-editor-error (token swatches, Green row `#046c4e`), s-x-maint-updates-states, s-x-maint-updates-notify, engine-new-found, enginehost-list, x-gate-passed (largest green areas, plus a gate "No findings"). Components: status. 14 images, no clipped or uneven green; the chips read slightly deeper and still distinct from the 9% soft fill. risk-popover keeps its existing layered layout (popover over the Flow tiles), as on main.

## Checks

html.parser tag balance before / after: engineer 0 mismatches, components 0, crew-motion 0, crew-designs 4 (the same 4 on origin/main). Not verified: Windows/Linux renders, Safari/Firefox, the Engineer page's 99 green-changed frames by eye (measured only), the held pages.
