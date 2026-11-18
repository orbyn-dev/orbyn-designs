# Pass 22: Actions menu on every Changes file header (sweep)

Source: app code, read only (orbyn-engineering origin/main), `web/src/features/panels/diff/FileView.tsx`. It is the only place a Changes file header (`fh2`) is drawn (used once, from `DiffPanel.tsx`). The header is: change letter, path, Rendered/Source toggle (Markdown only), `+N -N` (or "conflict"; nothing for binary), an Open in editor icon button (named "Open" for a binary file), then a `MenuButton` whose `IconButton` is `aria-label="Actions for <file.path>"`, class `fmore`, a `MoreHorizontal` 14px icon, with the menu items Open in editor and Copy path. Nothing hides or disables it: no condition on binary, deleted, conflicted, renamed, added, Markdown, or scope. So every header gets it, none is left for a rule reason.

Drawn as #332 did for changes-default: `<span class="icb" role="button" aria-haspopup="menu" aria-label="Actions for <path>" title="Actions for <path>">` with the `#i-more` icon, last in the header. The path is the name the header shows (the new path for a rename). No new CSS.

Script: `kit/fix_engineer_file_header_actions.py` (asserted counts, second run a no-op). `artifacts/engineer-designs.html` is byte-identical to origin/main (5485cc2a) outside the 107 changed sections, checked per section.

## Counts
- Engineer frames with a Changes file header: 109, one header each = 109 headers. Other "Open in editor" controls (the Details popover rows) are not file headers and are untouched.
- Actions button added: 103 headers in 103 frames.
- Renamed "File actions" -> "Actions for <path>" (button and title; the open menu's name too in changes-file-menu): 4 (changes-file-menu, changes-more-files, changes-turn-picker, changes-commit-picker). They already drew the button.
- Left unchanged, already right: 2 (changes-default, changes-narrow, from #332).
- Left on purpose: the two Explorer file-list menus named "File actions" (a different menu, on a list row).
- Frames changed: 107 (103 + 4). Headers left because the app hides it: 0.
- Ids in `audit/fix-pr-ids-22.json`.

## Checks
Headless Chrome (Playwright, chrome-headless-shell 159), Light, Dark, Dim, after the last edit.
- By-eye: 16 frames x 3 themes = 48 views: changes-wide, changes-markdown-rendered (toggle + wide), changes-split, changes-binary, changes-rename, changes-conflict, changes-huge, changes-file-menu (menu open, renamed label), changes-turn-picker, changes-view-menu (popover), hunk-narrow, hunk-revert-confirm (dialog), comment-thread, explorer-conflict-states, details-popover, panel-tab-menu; plus full-frame views of changes-file-menu (Dark) and changes-wide (Dim). Nothing collided, clipped or moved; no fix was needed so no re-view.
- Scripted, ALL 109 headers x 3 themes (327 measurements, before and after): overlap between header children, header scroll overflow, children outside the header, clip by an overflow ancestor, last button inside the header, file-name ellipsis, page horizontal overflow. Result: 0 overlaps, 0 clips, 0 overflow, 0 newly truncated names (narrowest name box 164px; header widths 319, 379, 724). The scan was proven to detect: with a long name injected into changes-narrow it reported 4 children outside and 197px overflow.
- Contrast, ALL 109 x 3: computed colours: header text >= 5.19:1, icons >= 5.61:1 (text >= 4.5, icons >= 3). From rendered pixels of the button (peak mark vs background): the three dots are antialiased, 3.32:1 in Light at most, 2.0 to 3.9 in Dark and Dim. Under 3 in Dark and Dim: changes-view-menu (a popover sits over the end of the header, so the button is covered), hunk-revert-confirm, block-ask-crew, block-start-crew (a dialog scrim dims the whole frame, the pencil beside it equally). Light has changes-view-menu at 2.14 for the same reason. The icon is the shared `#i-more` at the usual muted colour, as in #332.
- By-eye 16 frames vs scripted 109: the 93 changed frames not re-viewed by eye are covered by the scripted scans and contrast only.

## Limits
- Menu items are not redrawn: only changes-file-menu draws the open menu (Open in editor, Copy path, as the app).
- The dots' pixel contrast is low because of the shared icon, not this change.
