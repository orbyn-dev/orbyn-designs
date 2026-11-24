# Pass 180: the last two Windows frames move to the 32 px bar; the focus ring is inset in the bar

Page `artifacts/engineer-designs.html`, built by `kit/fix_engineer_pass_180.py` (idempotent: a second run prints "already applied"). Follows pass 179 (#544): Eng 3's figure, a 32 px bar and 46 x 32 controls, design only, Planned; nothing is built. No ids, screens or TOC links change.

## What changed (3 pictures, 1 caption)
- `acct-settings-signed-in-windows` and `devices-list-windows` redrawn to the 32 px bar. The `.app` div gets the class `wn-set`; the new rules sit in the `win-bar32-css` block under `.wn-set`, so nothing else moves. Offsets moved by the same 12 px as in 179: bar `.tb` 44 to 32, `.winc` and `.wcb` 44 to 32 (46 x 32), sidebar padding-top 56 to 44, settings list `.split>.l` padding-top 56 to 44, page header `.split>.r>.ph` padding-top 22 to 10 (its content keeps its place under the bar; the page below moves up 12 with it). These two frames have no end block and no panel. Horizontal offsets (acts margin-right 150, column widths) do not depend on the bar height and stay. Captions say the bar is 32 px, controls 46 x 32, per Eng 3, design only, Planned; the Settings caption no longer says "44 px bar".
- Focus ring, Designer's ruling: inside the Windows bar the 28 px toolbar buttons (`.tbi`, and the Menu button `.wn-menu`) draw an inset ring, `outline-offset:-2px`, same 2 px and colour, so nothing leaves the bar (buttons sit 2 px from the bar's top and bottom). Rule added to `win-bar32-css` for `.wn-int`, `.wn-cmp`, `.wn-set` (selectors `:focus-visible`, `.foc`, `.focusring`). `windows-high-contrast-dpi`: the example ring (`.hc-bt.foc`) is redrawn inset, the Focus ring note says so, and the caption carries the sentence "Inside the bar the focus ring is inset so it never leaves the bar; design intent, not built." `windows-controls-states`: caption only, same sentence; its picture is pixel-identical.
- Not changed: the six integrated frames, `windows-drag-regions` (its ring was already inset, `outline-offset:-2px`), `windows-native-frame`, all macOS frames. None of the integrated frames draws a focus ring, so they stay pixel-identical; the rule is intent for when one is shown.

## Read against the app
Not read again: this pass reads no app code beyond what 179 recorded (`--titlebar-h: 44px`, `chrome.rs` `BAR_HEIGHT 44.0`, macOS). The 32 px figure is Eng 3's.

## Checks (local; CI off)
- Kit asserts: each replacement count, `html.parser` balance and div counts per changed section, Planned pill, `wn-set` and the 32 px / per Eng 3 / design-only wording in both Settings and Devices captions, the ring sentence in both ring captions, and bytes outside the 4 sections and the one style block identical to origin/main. Whole-page parser balance: 122 / 146 pre-existing unbalanced entries before and after (equal).
- Pixels, fresh headless Chrome per theme (Light, Dark, Dim), whole stage: the 3 changed pictures differ in all 3 themes. Compared old vs new, byte-identical PNGs: the six integrated frames, `windows-drag-regions`, `windows-native-frame`, `windows-controls-states`, and the macOS `acct-settings-signed-in` and `devices-list`, in all 3 themes.
- By eye: whole frame of each changed picture in Light, Dark and Dim (9 of 9).
- Geometry from the DOM (`getBoundingClientRect`, frame-relative, below the 1 px border): both frames, bar 32 high, controls 46 x 32, sidebar search and settings-list search at 45 (44 + border), header 44 high, page content at 45, close button 28 x 28 at 11 (was 23, 12 higher). Injected `foc` class on the Forward button and the Menu button in the integrated and compact frames and in the Settings frame: computed outline 2px, offset -2px; the ring spans 3 to 31, inside the bar's 1 to 33.
- Text contrast from rendered pixels (`tools/frame-contrast-overlap.mjs`, 4 frames, 229 text rects per theme): none below 4.5; min 5.47 Light, 6.03 Dark, 6.50 Dim. Clip, outside and overlap: none; injected-overlap proof flagged 1.

## Tell Eng 3
- The Settings and Devices headers sit 12 px higher with the bar; the close button is still left of the controls (margin 150) and now centres at 25 while the controls centre at 16, the same 15 px relation as before. If you want it on the bar's centre line, that is a separate redraw.
- Inset ring: where the app draws `2px solid var(--color-focus)` with `outline-offset: 2px` on `.tbi`, the Windows bar needs `outline-offset: -2px` (or smaller buttons) so the window does not clip the ring.

## Not verified
- Nothing on a Windows machine; 32 px comes from Eng 3 and the Windows caption height, not measured.
- No app code was run or changed; "nothing built" holds.
- DeepSeek: 0 calls (this worker's rules forbid starting CLI inference processes); markup and CSS written in the kit by hand.
