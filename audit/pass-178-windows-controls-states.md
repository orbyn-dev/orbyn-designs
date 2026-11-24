# Pass 178: Windows integrated toolbar, controls states, drag regions, high contrast and scaling

Page `artifacts/engineer-designs.html`, built by `kit/fix_engineer_pass_178.py` (one new script, idempotent: a second run prints "already applied"). Requested by Eng 3 (app issue #976). 3 frames added after `windows-integrated-toolbar-menu-window`, all Planned (pill, TOC " (Planned)"); screens 1633 to 1636. Bytes outside the 3 sections, one style block (`win-controls-css`), 3 TOC links and the count are asserted identical.

## Frames
- `windows-controls-states`: matrix of Minimize / Maximize-Restore / Close, 46 x 32, in default, hover, pressed, inactive window, maximized (Restore); restored vs maximized window; Maximize hover with a dashed "System snap flyout, not ours" region; spec notes.
- `windows-drag-regions`: the existing integrated-bar frame with the 44 px strip shaded (hatch), no-drag controls outlined, a resize-edge line; notes split into built (macOS), as the code reads, meant to, and per Eng 3.
- `windows-high-contrast-dpi`: bar in High contrast black and white (ButtonText on ButtonFace, focus ring, Highlight hover), controls by state in both, 100 / 150 / 200 % cells at device size, notes.

## Verified against the app (origin/main a6608827f, git show only; HEAD of repo/orbyn-engineering never moved)
- `chrome.rs`: Windows is `Frame::Native` (test "windows_and_linux_keep_their_native_frame").
- `capabilities/main-macos.json`: start-dragging and internal-toggle-maximize granted to macOS only.
- `TitleBar.tsx`/`barDrag.ts`: 44 px drag layer that yields only to INTERACTIVE elements; double click toggles maximize; attached only where `lights` (macOS).
- `base.css`: focus ring `2px solid var(--color-focus)`, offset 2px.
- `git grep` for forced-colors, prefers-contrast, -ms-high-contrast, ButtonText in web and desktop: no match.

## Deviations from the brief (decide)
1. Pill and waiting count are drawn as drag (shaded), not no-drag: by the code they are plain spans, so the drag layer does not yield to them. Menu is no-drag (button, meant to).
2. The existing integrated frames draw the controls 44 px tall; the new frame draws 32 px as asked. Stated in the caption; one changes when built.
3. Close uses fixed #c42b1c (pressed #a82417), not `--red`: `--red` Dark/Dim does not hold a white glyph at 4.5. A token for it is proposed, not added.
4. Pressed token is `--line2` (a border token reused as a fill); no fill token exists.
5. HC colours are the Windows black/white themes as remembered, labelled examples; nothing was read from Windows.
6. Eng 3's claims (drawn buttons, no Tauri 2 Windows title-bar overlay, WM_NCHITTEST/HTMAXBUTTON snap flyout, system owns the mouse while the flyout is open so Maximize pressed is "not required", system menu on right click / Alt+Space, 1 to 2 px resize edge) are copied as "per Eng 3, not yet built or tested" / "meant to"; none is checked.

## Checks (local; CI off)
- html.parser balance of each new section (asserted in the kit); whole-section div counts equal.
- By eye, whole frame, fresh headless Chrome per theme, 9 of 9 images looked at except HC and controls in Dim (scans only): defects found and fixed (class clashes `.dn`, `.l`, `.dg`/`.nd` with existing page rules; outline overlap).
- Text contrast from rendered pixels (`tools/frame-contrast-overlap.mjs` at a 6000 px viewport): 200 text rects per theme, none below 4.5; min 5.03 Light, 5.69 Dark, 6.18 Dim. Overlap, clip, outside scans: none; injected-overlap proof flagged 2.
- Glyph contrast from rendered pixels (control glyphs are SVG, not text): Close hover 5.46 and pressed 6.91 at the brightest pixel of the thin glyph (solid white on #c42b1c is 5.66), identical in all three themes. Muted inactive Minimize reads 4.23 in Light at its thin antialiased stroke (token `--t3` itself is 5.7 on white); inactive glyphs are not text, left as is.

## Not verified
- Nothing on a Windows machine; HC and DPI frames are intent. Snap flyout position and size are a placeholder, not Windows's.
- Eng 3's claims above; the Restore button sharing the flyout behaviour.
- Existing frames not compared again beyond the byte-identity assert.
- DeepSeek: 0 calls (this worker's rules forbid starting CLI inference processes); all markup written in the kit by hand.
