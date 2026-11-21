# Pass 43: palette pull request rows, Android fold and hinge controls, span fix, terminal pill, Review tab last

One kit, `kit/fix_engineer_palette_fold.py` (idempotent per item: a second run prints "nothing to do" and the file is byte-identical; counts asserted; bytes outside the listed sections identical except the TOC links and the screen count, 1103 to 1121). Page `artifacts/engineer-designs.html`, built only by the kit.

## 1 A37: pull requests in the command palette (built in web #897, `CommandPalette.tsx`)
Code facts: open pull requests appear under "Pull requests" after 2 typed characters (read once from `pullsApi.list("open")`, then filtered in the browser), after Threads and before Messages; the row is the thread row with a pull request icon, the title and `#number`; found by title, project name or head branch (every typed word must appear); not in "New thread in..." nor Go to file / Search in project; a pick is stored by id and time only. The code has no hint, loading line or error line.
- Built, by eye in 3 themes: palette-prs-title, -project, -branch, -one-char (group absent, no hint, as the code), -empty ("No results" only when no group has a row), -narrow (640 px window, long title cut, #number whole).
- Planned (the app draws nothing there): palette-prs-loading, palette-prs-unreadable.
- `palette` edited: placeholder now "Search threads, pull requests and commands"; description names the pull request rows.

## 2 H25 + H24 (2D only): fold and hinge controls, all Planned (the app has no device panel; parity H20-H27 open)
device-fold-picker (Foldable tag in the AVD list), -unfolded, -working, -folded, -unfolded-again, -none (non-foldable AVD: no control, no placeholder), -error (adb message quoted, Try again), -narrow, -hinge (slider 1-179, Closed / Half open / Open; two-half drawing), -hinge-narrow. The 3D model of H24 is not drawn. Fold buttons sit between Power and Type text; the fold frames use a 420 px panel so the header does not truncate.

## 3 pr-detail-checks unclosed span
The `<span style="margin-left:auto;display:flex...">` holding Copy log, Re-run, Fix in a thread and their Planned pills had no `</span>`; the header row's `</div>` ended it. `</span>` now goes before that `</div>`. Rendered pixels and the browser's own DOM serialisation are identical before and after in Light, Dark and Dim (frame hash of the stage). html.parser: this was the only unbalanced section of 1103; now 0 of 1121.

## 4 Terminal is in the beta: tab-strip pill removed (lead ruling)
The "After the beta" pill on the tab strip of 19 frames: block-default, -running, -failed, -actions, -menu, -filter, -find, -collapsed, -long, -fullscreen, -fullscreen-ended, -empty, -send-chip, -ask-crew, -start-crew, -narrow (16) and redact-block, -revealed, -chip (3). Title pills of block-fullscreen and redact-block and the line "After the beta: full-screen programs need an interactive terminal." are other features and stay.

## 5 Review and comments is the last panel tab (lead ruling; #920 `RIGHT_TABS`: Changes, Browser, Activity, Side chat, Tools, Linked threads, Review and comments)
The six + menus move the row after Tools (explorer-non-git, panel-launcher-menu, panel-launcher-crew, workflow-launcher, device-launcher, device-launcher-disabled); panel-tabs-narrow swaps Review and Tools in both strips and moves the tooltip; the three sentences that list the order follow. Strips that only hold Changes and Review (review-comments-*) already end with Review; the family frames end with Linked threads and draw no Review. Crew views / Flow stay after Review (Planned, not in `RIGHT_TABS`). review-comments-mixed and -pr stay beta (untouched).

## Checks
- Pixels, 3 themes, all 1121 sections against main: only the 18 new and these 27 changed differ: palette, panel-tabs-narrow, 6 + menus, 16 block-*, 3 redact-*; pr-detail-checks identical.
- Viewed by eye after the final edit in Light, Dark and Dim: 18 new frames (full size) and the 27 changed frames (the three themes side by side at 62 %).
- Contrast from rendered pixels: every text row in the new frames is at least 4.5:1 except the dimmed composer pick labels (Opus 5.5, High, Supervised) behind the scrim or on an idle thread, copied unchanged from the base frames.
- Overflow, clip and overlap scan (injected overlap flagged: 17 hits, so the scan sees real overlap): no flag in any device-fold frame except the open menu over the device in device-fold-picker; the palette and menu frames overlap the thread by design, with the same counts as on main for the changed frames.
- html.parser balance: 18 new sections balanced.
