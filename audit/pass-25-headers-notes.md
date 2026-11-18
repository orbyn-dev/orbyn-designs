# Pass 25: Crew group headers no longer overlap section titles

Found in #342 (3 of 32 headers over the first title by about 12 px, "27. Review capacity and coverage" over `capacity-settings`). Fixed in the page chrome by `kit/fix_crew_group_headers.py` (exec'd from `kit/crew.py` after `fix_crew_capacity_built.py`; every exec line kept). No frame section is touched.

## Which headers overlapped (before)
Measured in headless Chrome (header box bottom minus the first `<h2>` top, per header), Light, Dark and Dim, at 1280 and at 400 px: the same 3 of 32 in all 6 runs, 29 headers clean.
| # | Header | First title (section) | Title top vs header |
|---|---|---|---|
| 27 | 27. Review capacity and coverage | capacity-settings | title starts 12 px above the header, header box inside the title box |
| 28 | 28. Independent oracle | oracle-settings | same |
| 29 | 29. Reviewer backtest | backtest-settings-unset | same |
(Header numbers are the part numbers; they are headers 30 to 32 in page order.) Healthy headers sit 22 px above their title.

## Cause
A header is `margin:0 0 -30px` in a flex column with `gap:52px` (`.wrap`), so it ends 22 px above its title. Seventeen escape frames carry one `</div>` more than they open: escape-log, escape-possible, escape-confirmed, escape-dismissed, escape-gap, escape-detail, escape-detail-tooling, escape-check-proposed, escape-check-writing, escape-check-approve, escape-check-proven, escape-check-retry, escape-check-withdraw, escape-check-withdrawn, escape-check-invalid, escape-low-sample, escape-limit (from #335, `fix_crew_escapes_20.py`). The first one closes `<div class="wrap">`. From escape-possible on, 95 sections, the last 3 group headers and the note are children of `<body>`: no gap and no 1200 px column. With no gap the -30 px margin pulls the title 30 px up into the header. Not a fixed height, absolute position or wrapping title.

## Fix
Chrome only, four lines in the page style: `body` carries the column and the gap, `.wrap` is `display:contents`, and the blocks (header, sections, group headers) get the 1200 px column in either parent. The page lays out the same whether or not a stray `</div>` closed `.wrap`. The stray `</div>` in the 17 frames is not touched (frames must stay byte-identical here); removing them is a follow-up in `fix_crew_escapes_20.py`.
Side effect (intended): the 95 sections that had fallen out of the column are now in the 1200 px column like the other 353; the note keeps its own width.

## Counts and proof
- 32 group headers (asserted in the fix file); 17 frames with an extra `</div>` (printed); 448 sections.
- Frame sections: SHA-256 of all 448 `<section>` elements, origin/main vs this branch: 448 of 448 identical. Group header lines identical. Everything from `<div class="wrap">` to the end of the file is byte-identical; the diff is the 4 style lines.
- Second run of `python3 kit/crew.py`: no change (diff unchanged, same size).
- Overlap scan, 32 headers x Light, Dark, Dim x 1280 and 400 px (6 runs, fresh Chrome profile each): 0 overlaps; every header is exactly 22 px above its title (min 22, max 22). Proof the scan can fail: header 5 given `margin-bottom:-80px` reports overlap 28 in all 3 themes; the same scan on origin/main reports the 3 headers above.
- By eye (fresh headless Chrome profile per theme, one image at a time, 15 views): the three that overlapped (27, 28, 29) in Light, Dark and Dim (9 views), plus 0. Decisions (Light, Dark), 9. Needs you (Dark), 19. Risk and merge queue (Dim), 26. Escape flywheel (Light, Dim). Header text, then a clear gap, then the title; same left edge as the title; nothing clipped. The other themes of the four control headers were covered by the scan, not by eye.

## Other pages (report only)
Same scan on every artifact: Engineer (`engineer-designs.html`): 19 of 21 headers overlap their title by 30 px (767 of 903 sections fell out of `.wrap`). Planner (`planner-designs.html`): 1 of 18 ("Phone states" over `p-phone-task`; 13 sections out of `.wrap`). Account, Components, Crew Motion, Motion, Notes, orbyn.dev and Studio: 0. Same mechanism (an unbalanced `</div>` closes `.wrap`), but those pages carry their own style from `build_eng.py` / `build_planner.py`, not from the Crew kit file, so this PR leaves them. Both need their own fix; the Engineer one is worse than the Crew one was.

## Note for rebuilds
`kit/crew_keep_head.py` puts the previous file's head back in front of the rebuilt body. The four style lines live in the head, so after this merge a rebuild that keeps main's head keeps them too; do not keep an older head.
