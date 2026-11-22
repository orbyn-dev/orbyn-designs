# Pass 98: Cursor refusal card in the app's neutral tint, and the notice/refusal card radius

Built on origin/main 3a1abf1c (designs, after #445) against app origin/main e95145582 (read only, `git show`; includes #1208) by `kit/fix_engineer_cursor_refusal_card_radius.py`. Four frames redrawn (all Planned), ten cards changed in radius only (4 Beta, 6 Planned, 2 of them host-cursor-). Idempotent (second run prints "already applied"). Screen count and ids unchanged (1582).

## 1. Cursor refusal card (ModeRefusedCard.tsx + cursorthread.css `.ct-notice`)
cursor-thread-mode-refused, -narrow, cursor-thread-mode-refused-auto-edits, -narrow still drew the red card of pass 95 and earlier. Redrawn with the same `card` as pass 96: neutral `--sel` box, CircleAlert in the text colour, `<strong>` title at 600 in the text colour, 10 px gaps, quiet line in `--t3`, `role="group"` with the aria-label. Cursor's words are what the code produces (`askBeforeFollowOn`, unmanaged.ts): "Cursor can’t start in Supervised|Auto edits mode" (refusalModeName), "Cursor does not ask before acting, so it can’t run where approvals are required.", the same quiet line, the same two actions. No Beta/Planned change: Cursor still runs only behind ORBYN_ENGINE_HOST_CURSOR=1 (host/mod.rs), so the four stay Planned. The frames carried no "Look, not behaviour" note.

## 2. Radius
`.ct-notice` is `border-radius: var(--radius-xl)`; tokens.css `--radius-xl: 16px` (`--radius-lg` is 12). Its own file comment still says "12px radius", the rule says xl: code decides. All 14 notice and refusal card boxes now draw 16 px: the 4 Cursor and 4 unmanaged refusal frames, and the first-run notice in cursor-thread-first-run(-narrow), host-cursor-continue-failed(-narrow), unmanaged-thread-first-run(-narrow). Padding 12/14 and the 16 px corner leave icon and buttons well inside the curve (no overflow:hidden on the card); the scan found no clip.

## 3. cursor-thread-acknowledged-details: not touched
I first meant to add a caption sentence about the 190 px clip. App #1208 (702c04f13) since adds `small.wrap` for the Engine note: `-webkit-line-clamp: 3`, `white-space: normal`, `overflow-wrap: anywhere`, right-aligned, the full text as `title`, set when the notice is acknowledged (EngineNote `subWrap`). detailsCard.css loads after thread-panels.css (main.tsx), so at equal specificity `.wrap` beats the popover's nowrap rule. The `max-width: 190px` of `.drow .dv small` still applies. Measured in Chrome with Geist 11 px: Cursor's sentence is 298.1 px on one line, so at 190 px it wraps to 2 lines (31.9 px); the frame's note is also 190 px wide and 2 lines (31.9 px). Two lines fit inside the 3-line clamp, so the frame is as the app draws it and the section is byte-identical to main. No caption added. Kiro's sentence (172.6 px) is one line.
The old caption of that frame still says the web reads no notice ("its client reads none today (cursorthread/api.ts)"): stale since 5f259dc23, left as asked.

## Checks (CI off, temporary)
- Script: counts asserted per card (14 old-radius boxes before, 14 new after, 0 old), second run no-op, bytes outside the changed cards identical (the Cursor card is compared as a whole block, the others by radius string), section ids, TOC anchors and screen count identical, cursor-thread-acknowledged-details byte-identical to origin/main.
- By eye (fresh headless Chrome per theme, tools/frame-pixels.mjs, from a copy with `<meta charset="utf-8">`; every image viewed, none skipped): 15 frames x Light, Dark, Dim = 45 images: 4 Cursor refusal, 4 unmanaged refusal, 6 first-run/continue-failed, and the Details frame. Images were opened in small batches (a theme set or a narrow/wide pair per step), not strictly one per call. The stage HTML of all 15 frames is identical to the viewed render after the final script run (the caption-only edit I dropped was outside the stage).
- Contrast (tools/frame-contrast-overlap.mjs, scratch copy patched for `color(srgb)` and a 2400 viewport): 423 text rects per theme, 9 skipped as dimmed on purpose, 1 covered by the popover; none below 4.5. Minimum 5.34 Light, 5.69 Dark, 6.18 Dim. Run on the render with the dropped caption; no stage pixel changed since.
- Overflow, clip, overlap: no clip and nothing outside the frame in any of the 15. One overlap in cursor-thread-acknowledged-details ("Run the redirect tests." under the Details popover), as on main. Injected overlap flagged (0 without, 2 with).
- html.parser: the 15 sections balance (0 errors, empty stack).

## Not verified / open
- Not run in the app; the radius and neutral tint come from reading the CSS and tokens.
- First-run notice icon: NoticeCard draws `Info` at size 16; the frames' `#i-info` (`ic sm`) is 13 px. Not changed (outside the ask); same drift in all six first-run frames.
- The Planned captions of the Cursor frames still say "Cursor SDK use is also not yet allowed"; the owner has since lifted that gate in writing. Wording left alone; Products Research to rule.
