# Pass 45: parity batch 2, browser, devices and settings (rebuilt on main 9f03ba2b)

Script: `kit/fix_engineer_parity_browser.py` (frame sources `kit/pb_lib.py`, `pb_frames_a.py`, `pb_frames_b.py`). Idempotent: refuses a partial state, a second run is a no-op. It inserts one group header and 58 `pb-*` sections before the page's closing note, adds their TOC links and updates the screen count (1158 to 1216). Bytes outside that region are identical (the diff is 60 added lines plus the TOC line and the count line). Every frame is cloned from existing frames (settings windows, the Browser panel of `x-browser-device`, thread banners, the Welcome page); inline styles use the page's own tokens, so no new CSS and no new symbol (one inline SVG hand, there being no `i-hand` symbol).

Sources (read only): the app at origin/main (`orbyn-engineering`), `docs/parity.md`, `output/harness-crew/eng1-parity-triage-2026-11-21.md`. The code decided Beta or Planned: Beta only where the code has it, Planned where it lacks it.

## Frames (58: 25 Beta, 33 Planned)
- H2 search-engine template (6, Planned): `pb-h2-menu`, `-valid`, `-invalid-token`, `-invalid-scheme`, `-empty`, `-address-bar`. The app has a six-engine select and falls back to DuckDuckGo; the custom template (`%s`) field and its URL preview are not there.
- H10 browser profiles page (10, Beta except rename): `pb-h10-list`, `-create`, `-create-invalid`, `-rename` (Planned: the profiles API has list, create, clear and delete only), `-clear-confirm`, `-cleared`, `-in-use`, `-delete-confirm`, `-empty`, `-error`. Name 1 to 64 characters and "Close the tab using this profile first." are the code's wording.
- H16 take control and hand back (7, Planned except two): `pb-h16-agent-active`, `-agent-paused`, `-handed-back`, `-agent-active-narrow`, `-agent-paused-narrow` (Planned); `-human-hold`, `-error` (Beta).
- H36 device toolbar size fields (6, Planned): `pb-h36-fields`, `-editing`, `-out-of-range`, `-locked`, `-toolbar-hidden`, `-narrow` (limits 100 to 4096 from `PAGE_MIN` and `PAGE_MAX`).
- J26 usage-limit banner (9, Beta): `pb-j26-waiting`, `-scheduled`, `-snoozed`, `-over`, `-no-reset`, `-resumed`, `-cancelled`, `-error`, `-narrow`. Wording and buttons from `LimitBanner`.
- K26 pause rules and cadence (5): `pb-k26-profile` (Beta, the page as built); `-cadence`, `-pause-rules`, `-paused`, `-unavailable` (Planned).
- K55 Settings breadcrumb (5, Planned): `pb-k55-page`, `-sub-page`, `-deep-link`, `-unknown`, `-narrow`. Same crumb as the Crew escape pages; narrow keeps "Back to X".
- K15 theme element inspector (6, Planned): `pb-k15-start`, `-picking`, `-selected`, `-shared`, `-unmapped`, `-cancelled`. Labels are the editor's `THEME_TOKENS` labels.
- K59 single-page Welcome (4, Beta): `pb-k59-reopened`, `-engine-chosen`, `-engine-failed`, `-narrow`; only what the merged `t3gap-welcome-page*` frames lack (reopening from the palette with projects, the choice toast and its failure, narrow).
- H34 (Windows capture setup step) is covered by the existing `snapshot-setup-windows`; not redrawn. H24 and H25 (device fold controls) were excluded as asked.

## Views (by eye) and scans
All 58 frames rendered in Light, Dark and Dim (174 images) and viewed one at a time, each after its last edit: a fresh headless Chrome profile per theme. After the rebuild on 9f03ba2b the pixel hashes of the 49 frames not edited in the last round were identical to the viewed render, and the 9 that changed (`pb-h10-rename`, four `pb-h16-*`, `pb-h36-editing`, `-locked`, `pb-k26-profile`, `pb-k15-unmapped`) were viewed again in all three themes.
Defects found and fixed through the kit: left-bar spinner staying on "Done" frames, a menu and a tooltip anchored wrong, placeholder caret order, monospace words breaking, H10 columns overflowing, long profile names overlapping, URL ellipsis clips, the K55 narrow token layout, the agent pointer covering a button label, the pointer invisible on the white button in Dark and Dim (now a blue ring), the K15 hover ring overlapping the project name, the rename frame showing the wrong page pill.
Scripted, 58 frames x 3 themes (3370 text rects each): contrast from rendered pixels, 0 below 4.5 (min 5.03 Light, 4.83 Dark, 5.08 Dim; disabled controls and text under a scrim or popover are skipped and counted); 0 overflow, 0 clipped, 0 outside the frame, 0 overlaps; the overlap scan is proven by an injected overlap, which it flagged (`pb-h2-menu`). `html.parser` balance of the new region: 0 open, 0 stray.

## Open questions
- Where the Browser profiles page sits in the Settings nav (drawn as "Browser" after Worktrees in the Code group).
- The agent pointer and the footer wording for H16 (drawn on the pattern of `device-agent-paused`).
- The Welcome section heading: "Agents" (design) or "Engine for new threads" (code).
- Whether the K15 inspector closes Settings while picking (drawn so).
- Whether the breadcrumb replaces the back link on wide windows (drawn: crumb on wide, "Back to X" on narrow).
- The Welcome page opens from the palette even with projects, while the merged design removes it once a project exists.
- K26 per-profile cadence defaults (5/10, 15/30 and 1/2 minutes) are samples.
