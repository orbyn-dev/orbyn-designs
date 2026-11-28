# Pass 187: the escape detail page in a 640 px window (app issue #1667)

Page `artifacts/crew-designs.html`. Script `kit/fix_crew_pass_187.py`, exec'd last by `kit/crew.py` (after pass 185; the number 185 in the request was already taken by the KC3/KC6 pass and 186 by the Engineer pass). 640 -> 642 screens; every existing section is byte-identical (checked against origin/main: only the table of contents and the screen count in the page note change); ids stable, nothing removed. The page is regenerated, never hand-edited. Idempotent: a second exec prints "already applied".

Why: orbyn-dev/orbyn-engineering#1667. At 640 px the app's `.cx-t14two` grid does not stack and the page clips (timeline text one character per line, "The check" and "Counted against" cut off). The designs drew the escape log narrow (`escape-narrow-panel`, `escape-narrow-window`) but not the detail page, so stacking it would have been inventing a layout.

## New frames (Planned for the layout)

| Id | After | Draws |
| --- | --- | --- |
| `escape-detail-narrow` | `escape-detail` | 640 px window: header, state chips and "Set the gap…", The check (merged), Counted against, Where the count is used, Timeline |
| `escape-detail-tooling-narrow` | `escape-detail-tooling` | same window: Why a test can't help, The check (Planned), Counted against, Where the count is used, Timeline |

Titles end "(Planned)"; captions open "Planned for the layout. Layout design for #1667 (the app clips at 640 px today); nothing else changes." Words are the wide frames' own (asserted: the visible text of the page body is the same multiset). Chrome (window, title bar, Crew header, tab strip) is `escape-narrow-window`'s.

## Decisions and deviations (for the lead)

- No `esc-cookie` frame: `esc-cookie` is a mock id for a POSSIBLE escape (web/mock/escapes.ts). The designs have no wide detail frame for a possible escape, so there is nothing to mirror. The tooling variant is drawn instead because its boxes differ (Why a test can't help). The caption says the same rule stacks the possible state.
- No "What happened" box: neither the wide frames nor `LiveEscapeDetail.tsx` have one; the Timeline is the account of what happened. No words were added.
- "Set the gap…" stays in the header (it wraps to its own line, right-aligned); the page has no separate actions group, and moving it to the end would change the DOM, not only the layout. "Open Autopilot by area" stays inside "Where the count is used".
- Order is the lead's (boxes, then Timeline), which is not the app's source order (Timeline first). The rule below reorders with CSS `order`.

## Stacking rule given to Engineering 1 (in each caption)

On `.cx-t14pg` (already a container), a container query below 640 px of the page's own width, as `backtest-live.css` does for `.cx-bt-report`:
`.cx-t14two` one column (`minmax(0, 1fr)`); `.cx-t14col` first (`order: -1`); each `.cx-t14tl` row two columns (16 px icon, text) with the time on its own line above (`grid-column: 1 / -1`); the header's title, chips and action wrap. Keying on the page's width, not the window's, also covers the 322 px column the settings window gives the page at 640 px.

## Checks run

- By eye, whole frame, Light, Dark and Dim, both frames (headless Chrome, fresh profile per theme via `tools/frame-pixels.mjs`).
- Contrast from rendered pixels (`tools/frame-contrast-overlap.mjs`, 1900 px viewport so nothing is below the fold): minimum 5.47 Light, 6.68 Dark, 7.46 Dim; 147 text rects, 0 skipped.
- Overflow, clip, outside-the-frame and overlap scan: 0 findings on both frames in all three themes (the tool's injected-overlap proof is flagged, so the scan sees). The first run found the detail frame 215 px too short (vertical clip); heights set to 1380 and 1150 px.
- Extra: the same two frames with the window at 360 px: the body stacks with no clip or overlap (only the existing Crew tab strip, shared with `escape-narrow-window`, is clipped, as it is there).
- `html.parser` balance: the new frames equal their wide frames; the whole page is (13 bad, 21 open) before and after.
- Existing sections byte-identical (640 of 640 equal to origin/main).

## Not verified

- No app run: the app's CSS and DOM were read at origin/main e64426a59 by `git show` only; no web test measures this layout, so the frames stay Planned until #1667 lands with a width test.
- The 322 px settings column was approximated with a 360 px window, not drawn.
- DeepSeek (`dsh-ask.sh`) was not used: the worker harness forbids starting inference CLIs; the kit was written directly.
