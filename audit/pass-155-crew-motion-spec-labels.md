# Pass 155: Crew Motion spec labels read 4.5:1 in all three themes

Script: `kit/fix_crew_motion_pass_155.py`. Idempotent (second run prints "already applied"). Asserts: each old rule occurs once, output has the same length and line count, and putting the two old colours back gives the source byte for byte. Found in pass 152 (`audit/pass-152-runs-list-contrast.md`, "Found while measuring"); Designer ruling: fix it. It is page chrome (the page's own spec table and column labels), not an app surface: no app token changes.

## Change
Two colour values, `var(--ink3)` to `var(--ink2)`, the colour the spec table's own cells already use (`.cmspec dd`, `.mspec`, `.mtok td`):
- `.cmspec dt` (Trigger, What moves, Duration, Easing, Reduced motion, Notes), 137 rects over the 23 demo sections;
- `.mlabel` (the Full motion and Reduced motion labels above each pair), 46 rects.
The `rules` section has neither.

## Measured from rendered pixels
Method: every label rect in each of the 23 sections, fresh headless Chrome per theme, page's own theme switch, page settled 1.5 s after scrolling to the section (the `.mdemo *` colour transition otherwise leaves rects mid-fade), a second screenshot with all text transparent so the pixels behind the text are exact (median of the rect), text colour composited over it, canvas colour conversion. The reference row is the spec table's own `dd` and `.mtok td` text.

| theme | before (dt and mlabel, all 183 rects) | after | reference cells (203 rects) |
|---|---|---|---|
| Light | 3.10 | 6.28 | 6.28 |
| Dark | 4.19 | 7.78 | 7.78 |
| Dim | 4.19 | 7.78 | 7.78 |

Every rect is the same value because the page chrome is one colour on one background per theme. Before: 183 of 183 below 4.5 in each theme. After: 0 of 183. (The page's chrome in Dim is the Dark chrome; only the demo windows change in Dim.)

## By eye
Whole sections viewed (heading, caption, both demos, spec table), single images, Light, Dark and Dim (9 images), fresh headless Chrome per theme from a copy with `<meta charset="utf-8">`, after the final script run: `board-move`, `lanes-messages`, `panel-from-empty`. Labels read as the same grey as the table text in all three; nothing moved. The other 20 sections are covered by the numbers above, not viewed.

## Not run
Geometry: the change is two colour values (asserted), so layout cannot change. A before and after hash of every element's rect was attempted but is not stable on this page (the demos autoplay), so it proves nothing and is not claimed. No overlap scan or injected-overlap proof for this PR for the same reason (colour only; `tools/frame-contrast-overlap.mjs` reads inside `.app`, where nothing changed). html.parser balance not applicable (CSS-only diff).
