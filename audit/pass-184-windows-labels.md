# Pass 184: Windows frames, captions against what PR #1481 merged

Page `artifacts/engineer-designs.html`, built by `kit/fix_engineer_pass_184.py` (idempotent: a second run prints "already applied"). No ids, chips, TOC entries or stages are redrawn.

## The finding
- PR #1481 is merged (`db106fabf`), but its head is `d48cac9a2`. Eng 3's 32 px commit, `d8d742f71` ("32 px Windows bar and inset focus ring (frames v287)": `chrome.rs`, `TitleBar.tsx`, `shellGrid.test.ts`, `windowFrame.css`), is on `origin/feat/windows-toolbar` only. It was pushed after the merge; `gh pr list --head feat/windows-toolbar` shows only #1481 (merged). It is not an ancestor of `origin/main`.
- So on main: `--titlebar-h` and `--topbar-h` stay 44 px, `shellGrid.test.ts` pins 44 px (`--titlebar-h: 44px`), the focus ring on `.window-control` and `.window-menu-trigger` is outside (`outline-offset: 2px`), and there is no shellGrid case for a Windows bar. The 32 px, the inset ring and the shellGrid test are not built.
- Every picture here draws the 32 px bar, so none matches main. All integrated frames stay Planned; none is promoted to Beta. Only captions and a few stale notes inside three pictures change.

## Built on main at `db106fabf`, none of it run on Windows
- `chrome.rs`: `frame_for("windows") == Frame::Drawn`; test `windows_draws_the_web_controls_and_other_systems_keep_their_native_frame`. Linux and others keep `Frame::Native`.
- `WindowControls.tsx` (controls 46 x 32, hover, pressed, inactive, Restore): `WindowControls.test.tsx` (shows only for the Windows frame; sends each command; Restore while maximized; Maximize rect in device pixels; inactive on blur).
- `WindowMenu.tsx` (one popup, four groups): `WindowMenu.test.tsx` (opens with four groups, Escape and focus return; outside press; every shell id; Edit items).
- `barDrag.ts` attached when the frame is drawn, `capabilities/main-windows.json`: `barDrag.test.ts` (double-click rule). Not tested: that the layer drags on Windows.
- `window_frame.rs`: Menu allowlist and Maximize hit-test rectangle are unit-tested (`the_menu_allowlist_is_exact`, `the_maximize_button_takes_the_left_and_top_edges_but_not_the_right_and_bottom`, `the_maximize_button_scales_with_the_monitor`); the `WM_NCHITTEST` / `HTMAXBUTTON` subclass is best effort, the code says the snap flyout is not observed.
- `windowFrame.css` forced-colors rules for the controls and the Menu button: no test, not observed.

## Per frame
| frame | chip | verdict | caption change |
|---|---|---|---|
| windows-native-frame | Beta, kept | Beta holds for the beta build as shipped; main no longer draws it on Windows | now says "Windows builds before PR #1481", main's Frame::Drawn, native frame is what Linux and others keep |
| windows-integrated-toolbar | Planned | frame built on main at 44 px; picture is the unmerged 32 px | built parts and tests named; 32 px = d8d742f71, no PR; "Menu and the window controls are design-only" fixed |
| windows-integrated-toolbar-compact | Planned | same | same |
| windows-integrated-toolbar-menu, -edit, -view, -window | Planned | Menu and popup built (WindowMenu.test.tsx); picture is 32 px and one group per frame, the app shows all four in one list | built, test named, one-list difference; View also says the built popup says Full Screen and does not dim it |
| windows-controls-states | Planned | controls built (WindowControls.test.tsx); 32 px not merged; snap flyout not observed | caption fixed; in-picture note retitled "Snap flyout: built, not observed" with a Planned pill |
| windows-drag-regions | Planned | drag layer and double-click maximize built on Windows (barDrag.test.ts); system menu and resize edge not built | caption fixed; in-picture notes: "Built on main (macOS and Windows)", "Windows at 32 px (design)", "System menu and resize edge: not built" with a Planned pill, window-permission sentence now names main-windows.json |
| windows-high-contrast-dpi | Planned | forced-colors rule exists for controls and Menu, untested, unobserved; rest of bar none; DPI not built | caption fixed; in-picture note "As the code reads today" rewritten with a Planned pill |
| acct-settings-signed-in-windows | Planned | note and account are Planned; bar built at 44 px on main | "native frame today" replaced; 32 px / d8d742f71 note |
| devices-list-windows | Planned | same, plus trust-age state still Planned | same |

Each changed caption carries the pin `Code read (app origin/main db106fabf)`. TOC entries and `Planned` chips are unchanged and still agree. Beta frames that would say "built, unobserved on Windows": none yet; the sentence is in every caption for the built parts.

## Checks (local; CI off)
- Kit asserts: replacement counts, `html.parser` balance and div counts per changed section, chip (Beta for native, Planned for the rest), pin present, no "nothing is built" or "Today Windows keeps" left, bytes outside the 12 sections identical to the base. Whole-page parser balance: 122 / 146 pre-existing entries before and after.
- Fresh headless Chrome per theme (Light, Dark, Dim), whole stage: the 3 redrawn pictures differ in DOM, text and pixels in all themes. The 9 caption-only frames have identical stage DOM, text and size in all themes; their pixels differ by at most 19 of 255 levels, sub-pixel anti-aliasing from the caption now wrapping differently.
- By eye: whole frame of the 3 changed pictures, Light, Dark and Dim (windows-controls-states, windows-drag-regions in Light and Dim after the last swap, Dark before it; windows-high-contrast-dpi, all themes).
- Text contrast from rendered pixels (`tools/frame-contrast-overlap.mjs`, 3 frames, 133 text rects per theme): none below 4.5; min 5.03 Light, 5.69 Dark, 6.18 Dim. Clip, outside and overlap: none; the injected-overlap proof flagged 2.

## Tell Eng 3
- d8d742f71 (32 px bar, inset ring, shellGrid case) is not on main and has no PR. Open it as a PR, or the frames stay Planned at 32 px against a 44 px build. After it merges, the integrated frames can be judged for Beta.
- The Menu popup is one list with all four groups; the design draws one group per frame. Which wins? The View group is "Full Screen" and not dimmed in the app, "Toggle Full Screen, dimmed" in the design; the app has shortcuts on Reload, Force Reload, Actual Size, Zoom In and Zoom Out.
- The forced-colors rules (controls, Menu button) have no test.
- No test says the drag layer moves a Windows window; barDrag.test.ts covers the double-click rule only.

## Not verified
- Nothing ran on Windows; every "built" claim is from reading `origin/main` at `db106fabf` and its test names, not from running the tests.
- `windows-drag-regions` Dark was looked at before its last two word swaps; Light and Dim after, and the contrast scan covers all three.
- DeepSeek: 0 calls (this worker's rules forbid starting CLI inference processes); no picture needed redrawing beyond word swaps and pills, done in the kit.
