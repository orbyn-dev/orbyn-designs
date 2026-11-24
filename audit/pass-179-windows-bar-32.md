# Pass 179: the Windows integrated bar is 32 px

Page `artifacts/engineer-designs.html`, built by `kit/fix_engineer_pass_179.py` (idempotent: a second run prints "already applied"). Requested by Eng 3 (shell owner): the Windows title bar and controls are 32 px (the Windows caption height), the controls 46 x 32. Design only, Planned; nothing is built. No ids, screens or TOC links change.

## What changed (8 pictures, 1 caption)
- Redrawn to a 32 px bar: `windows-integrated-toolbar`, `windows-integrated-toolbar-compact`, `windows-integrated-toolbar-menu`, `-menu-edit`, `-menu-view`, `-menu-window`, `windows-drag-regions` (drag strip `::before` 44 to 32), `windows-high-contrast-dpi` (`.hc-bar` 44 to 32). Each caption now says: bar 32 px, controls 46 x 32, per Eng 3, design only, Planned, nothing built; the built web bar is 44 px on macOS (`--titlebar-h`).
- `windows-controls-states`: caption only (it already drew 32 px); it no longer says the other frames differ. Its picture is pixel-identical.
- Mechanism: new style block `win-bar32-css` overrides the shared `.app.uni` rules only under `.wn-int` / `.wn-cmp`. Offsets that followed the 44 px bar moved by the same 12 px: end block `.tbr.wnr` top 8 to 2 (still 28 px, centred), `.ph.bar` 44 to 32, sidebar and thread-list padding-top 56 to 44, `.wn-int .panel` padding-top 54 to 42, `.wn-pop` / `.wn-sub` top 40 to 34 (4 px under the Menu button, as before). Horizontal offsets (`--bar-end-w` reserve, `right:146px`, acts margin) do not depend on height and stay.
- Not changed: `windows-native-frame` (draws the system caption, 32 px and 46 x 32 controls already, over the 44 px web bar the app has today; `.wn-cbs/.wn-cap` rules are correct), `win-chrome-css`, all macOS frames.

## Verified against the app (read only, `git show origin/main` 64cb01d36; HEAD of repo/orbyn-engineering never moved)
- `web/src/styles/tokens.css:163`: `--titlebar-h: 44px` (and `--topbar-h: 44px`); `shellGrid.test.ts` pins `--titlebar-h: 44px`.
- `shell.css`: `.titlebar` and `.titlebar-end` height `var(--titlebar-h)`; `.shell` grid row `var(--titlebar-h)`; `pages.css` sidebar `padding-top: calc(var(--titlebar-h) + 12px)`; `browser.css` `top: var(--titlebar-h)`; `panelStrip.css` and `shell.css` read `--bar-end-w`.
- `desktop/src-tauri/src/chrome.rs`: `BAR_HEIGHT = 44.0` (macOS traffic-light position, test asserts it equals the token).

## Tell Eng 3
1. One token, `--titlebar-h`, drives the bar everywhere; reusing it for 32 px on Windows is possible (set it under a Windows root attribute), but the page header uses its own `--topbar-h: 44px` and `chrome.rs` / `shellGrid.test.ts` pin 44: the design moves the header to 32 too (sidebar 44 = bar + 12, panel 42 = bar + 10, popups 34 = 30 + 4), so `--topbar-h` and the `calc(var(--titlebar-h) + 12px)` paddings must follow, and the two pinned tests need a Windows case.
2. Toolbar buttons stay 28 px (`.tbi`), now 2 px from the bar's top and bottom. Their focus ring (2px, offset 2px) reaches 2 px beyond the 32 px bar at the top edge, where the window clips it; shrink the buttons or draw the ring inset. Visible in the high-contrast frame (ring touches the bar's border). Not decided here.
3. Two older frames still draw the 44 px Windows bar and say so in their captions: `acct-settings-signed-in-windows` and `devices-list-windows` (they share the `.winc` markup but not `.wn-int`; outside the named list, left alone). Decide whether to redraw them next.
4. `windows-integrated-toolbar` text "(--bar-end-w)" and the header acts margin are horizontal; unchanged.

## Checks (local; CI off)
- Kit asserts: each replacement count, `html.parser` balance and div counts per changed section, Planned pill, "per Eng 3" in all 9 captions, and bytes outside the 9 sections and the 2 style blocks identical to origin/main. Whole-page parser balance has 122 / 146 pre-existing unbalanced entries before and after (equal).
- Pixels, fresh headless Chrome per theme (Light, Dark, Dim), whole stage: 8 changed pictures differ in all 3 themes, `windows-controls-states`, `windows-native-frame`, `acct-settings-signed-in-windows`, `devices-list-windows` are byte-identical PNGs old vs new.
- By eye: whole frame of every changed picture in Light, Dark and Dim (24 of 24; the menu, Edit/View/Window and compact frames as full-width top strips plus full frames for toolbar, menu-view, drag, high contrast, compact, menu-edit).
- Geometry from the DOM (`getBoundingClientRect`): in all 5 frames measured, bar, end block, Menu button, three controls (46 x 32), header and its actions share centre y 16 below the 1 px frame border; sidebar search at 44, panel content at 42, popups at 34.
- Text contrast from rendered pixels (`tools/frame-contrast-overlap.mjs`, 9 frames, 573 text rects per theme): none below 4.5; min 5.03 Light, 5.69 Dark, 6.18 Dim. Clip and outside: none. Overlap: only an open menu over page text in the four menu frames (1 to 3 per frame, as before: 1 to 4); injected-overlap proof flagged 2.

## Not verified
- Nothing on a Windows machine; 32 px comes from Eng 3 and the Windows caption height, not measured.
- No app code was run or changed; "nothing built" holds.
- DeepSeek: 0 calls (this worker's rules forbid starting CLI inference processes); markup and CSS written in the kit by hand.
