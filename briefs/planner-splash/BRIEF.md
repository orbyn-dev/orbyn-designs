# Brief: Planner splash while the app opens

Requested by the Planner app pull request (linked in this pull request). The designer draws the
frames; the engineer builds them afterwards.

## Why

The desktop window is created visible before the page has anything to draw
(`desktop/src-tauri/src/main.rs:192`), and the account gate renders nothing while it loads
(`web/src/features/account/AuthGate.tsx:94`). Today a cold launch is a blank `--bg` rectangle, then
the whole shell at once. The mark never appears in the app today.

Planner Designs has loading states for pages (`p-today-loading`) and a blank state with the mark
(`logo-blank-state`), but no frame for the window before the first screen.

## Frames to draw

New section in `planner-designs.html`, beside `logo-blank-state` (section 245), headed
"Brand · Splash while the app opens".

| Frame id | Size | Notes |
| --- | --- | --- |
| `p-splash-light` | 1280 × 820 | the default window (`WIDTH`, `HEIGHT` in `desktop/src-tauri/src/main.rs`) |
| `p-splash-dark` | 1280 × 820 | |
| `p-splash-dim` | 1280 × 820 | |
| `p-splash-narrow` | 900 × 600 | the minimum window; the mark stays 64 px and centred, nothing else changes |

Contents: the Planner mark, 64 px, centred on both axes, on `--bg`. No tile, no wordmark, no
spinner, no progress bar, no copy. The traffic lights are the OS's (16, 24) and are not drawn.

## Values

- Mark: `assets/planner-logo/symbol-mono.svg` at 64 px, `currentColor`, the dot knocked out of the
  ring so it holds at that size.
- One colour only: `--t2`. Planner's dot is ink by the family rule (`logo-mark`: "The dot sits at 12
  o'clock on the ring and is ink"), so there is no accent dot, unlike Engineer's splash
  (`logo-blank-state` in `engineer-designs.html`, which uses a blue dot). Not `--t1`, which is too
  loud for a wait, and never `--c1`–`--c4`.
- Background `--bg`, the colour the window already shows, so nothing shifts when the shell paints.
- Clear space: the dot's diameter, 12% of the mark (about 7.7 px at 64 px); centring satisfies it.
- No mark in the title bar: it is centred in the window, and the 44 px title row is covered by the
  splash like the rest of the window.

## Timing

Motion Designs, "wait 400 ms":

- 0–400 ms: nothing but `--bg`. A fast open never sees a splash, the same rule as `p-today-loading`.
- 400 ms: the mark fades in, opacity 0 to 1, over `--m-fast` with `--m-out`. No scale, no rotation,
  no loop. Motion Designs has no looping mark; the spinner is the only loop and it means work, not
  opening.
- Ready: the mark fades out over `--m-fast` while the first screen is already painted underneath, so
  it is a cross-fade and never a gap.
- Reduced motion: the mark appears at 400 ms with no fade and disappears at once; nothing moves.
- Slow ×4 (`html.slow`): durations already carry `--k`, so the wait becomes 1600 ms with no extra
  work.

## Open question for the designer

A plain fade, or the existing `m-pop` entrance (`opacity 0` to 1, `scale .98` to 1)? Both stay
inside today's vocabulary. Anything beyond that (the ring drawing itself, the dot travelling round
the ring) is new motion and needs its own Motion Designs entry, not a one-off in a screen.

## What the app does with the frame

- Static HTML and inline SVG in `web/index.html`, with a small `boot.css` linked there, so it paints
  in the first frame: before the JS bundle, the fonts and the WASM chunk, and with no extra request.
- Removed when the first real screen has painted, not when the module finishes loading.
- `role="status"` with the accessible name "Opening Orbyn Planner", nothing focusable, `aria-busy`
  on the root until it is removed.
- Covers the whole window, so macOS and the browser look the same.

## Acceptance

- Cold launch: no blank rectangle past 400 ms.
- Warm launch under 400 ms: no splash at all, no flash.
- Light, Dark and Dim: `--bg` and `--t2` only.
- Reduced motion: no movement.
- No new network request before the first paint.
