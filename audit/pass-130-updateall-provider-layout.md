# Pass 130: the Update all frames draw the Providers list in the current table

One new script, `kit/fix_engineer_updateall_provider_layout.py`, on designs origin/main bd04f46e. Idempotent (second run prints "already applied", sha1 equal). 4 sections changed (picture and caption); no frame added or removed; ids, TOC and the screen count unchanged; every byte outside the 4 sections identical (asserted); h2 and labels unchanged; the dialog markup in the two dialog frames byte-identical (asserted). App read only (`git show origin/main:<path>`, clone HEAD never moved), origin/main f7bb43533: `ProviderTable.tsx`, `ClaudePathRows.tsx`, `Providers.tsx`, `UpdateAll.tsx`.

## What the code does (it decides)
- `Providers.tsx` draws, in order: a `section-bar` with the Update all button (only when two or more engines want an update; disabled offline), the confirm dialog, the offline banner, the info banner, the table. The table is `ProviderTable`: header row, In use group, the one Claude engine as two rows (Claude (SDK) with the host chip, Claude (CLI) with Not selected and the "Choose in Claude path" link), then the other groups.
- Update status per row: the Status cell shows "Update {latest}" for any engine whose latest differs from its version. Both Claude rows read the one engine, so both show the same Update pill (2.1.319). There is no per-row "updating" state in the table; updating is shown on another page.
- The dialog (`UpdateAllFacts`) lists engines by `engine.name` (Claude Code, once) and the title counts engines (`updatable.length`): 2, although three rows show an Update pill.
- Confirm opens `UpdateAllView`, a separate page titled "Updating engines" with its own list (`.set-tbl`, `set-update-row`): one row per engine, name, line or version, and a pill (Updating…, Updated, Failed) with Try again. It is not the Providers table.

## Ids found (every id starting `updateall-`)
updateall-confirm, updateall-running, updateall-partial, updateall-offline, updateall-none, updateall-narrow (6).

## Before and after
| id | before | after | frame height |
|---|---|---|---|
| updateall-confirm | old table (Claude Code row, Open buttons, no header), Update all under the In use heading | Update all bar, info banner, header, In use: Claude (SDK) Update 2.1.319 + Running, switch on; Claude (CLI) Update 2.1.319, Not selected, link; Codex Update 0.167.0; OpenCode, Goose Ready; Found: Cursor, fx (Update 0.9.2, Unmanaged, Not verified); dialog unchanged | 784 to 820 |
| updateall-offline | old table, disabled Update all below the banner, "was available at 09:12" notes | disabled Update all bar above the offline banner (the app's order), header, same two Claude rows and Codex with their Update pills; notes are the app's (SDK note, CLI note, Signed in) | 784 |
| updateall-none | old table, Claude Code 2.1.319, Codex 0.167.0 Ready | banner as before (Planned), header, Claude (SDK) Ready + Running, Claude (CLI) Ready, Not selected, link, Codex Ready | 784 |
| updateall-narrow | old table in a 560 px window | provider-list-narrow's own pad (16 px, table 527 px) with the confirm rows; dialog unchanged | 840 to 990 |
| updateall-running | Updating engines page, one row per engine | unchanged, left alone | 784 |
| updateall-partial | same page, one failed | unchanged, left alone | 784 |

## Decisions
- updateall-running and updateall-partial are not the Providers list: they draw `UpdateAllView`, which has one row per engine ("Claude Code" is right there). Left byte-identical (asserted). The request expected an old Open-button table in them; they have none.
- Counts: no caption count changes; the dialog keeps "2 engines" (one engine, one count). Confirm's caption now says so, since three rows show an Update pill.
- Version is hidden in the three wide frames (table 619 px, measured, under the 800 px of the Version column) and in the narrow one (527 px): the versions live in the Update pills and the dialog. The offline and none captions say so.
- Update all moved above the banners in the offline frame to the app's order; in the others it sits above the info banner as in provider-list.
- The "Every engine is up to date. Checked a minute ago." banner of updateall-none is not in the app (grep of web/src): kept as the frame's Planned proposal; the caption says so.
- Running on the SDK row is the sample's host state (no Engine host group in these frames), as in pass 129.
- Captions: the old-layout sentence about "the rows behind" is replaced; no other sentence changed.

## Checks (CI off, temporary)
- Script asserts: pad found once per frame; template rows read from provider-list-narrow (names, three Update pills, Running, Not selected, link, Signed in); frame heights replaced once; captions' replaced sentence found once; h2 identical; one Claude (SDK), one Claude (CLI), one Not selected per stage; no Open button left; dialog byte-identical; div/span balance equal before and after; ids/TOC/screen count stable; bytes outside the 4 sections identical; the two untouched sections identical; second run a no-op.
- html.parser per section: div, span, b, small, svg, p balanced (0) before and after.
- By eye, after the final edit, fresh headless Chrome per theme from a copy with `<meta charset="utf-8">`, whole frames, one image each: the 4 redrawn frames in Light, Dark and Dim (12 images). Two Claude rows, Running only on the SDK row, switches on the SDK and Codex rows, Not selected and the link on the CLI row, the dialog intact.
- Contrast from real rendered pixels (patched scratch copy of tools/frame-contrast-overlap.mjs, colours through a canvas, viewport height 2400), 4 frames x 3 themes (176 to 177 text rects per theme): minimum 5.47 Light, 6.03 Dark, 6.50 Dim; none below 4.5. No clip, outside or below-frame flag. Overlap flags only in the two dialog frames (5 and 8 per theme; the old frames had 8 and 6): the modal over the rows behind it, nothing else; offline and none: 0. The injected overlap is flagged in each theme (5 to 6 hits).

## Not verified
The app was not run; the rows are the design's own markup copied from provider-list-narrow, matched to the app by reading. In the two dialog frames the dialog covers the names of some rows behind it (the CLI row's name, Codex, OpenCode), as the old frames' dialog covered theirs; those rows read in updateall-offline and updateall-none. Whether the host shows Running while offline is the sample's choice.
