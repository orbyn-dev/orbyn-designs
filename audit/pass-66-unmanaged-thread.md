# Pass 66: Unmanaged thread, open and first action (Engineer)

Built on origin/main 1cc6edc4 by `kit/fix_engineer_unmanaged_thread.py` (one new script, idempotent: second run is a no-op; counts asserted; bytes outside the 10 new sections, their TOC links and the screen count identical). 1404 to 1414 screens. All 10 frames Planned.

## Code read (app 7d9e33752, read only)
- Built: `ComposerContext.tsx`, `ComposerBar.tsx`, `Composer.tsx` (engine `managed: false`: the word Unmanaged with a shield-off icon in warning tone replaces the access control; the profile picker is hidden); `ThreadRow.tsx` (the word Unmanaged on the sidebar row, not drawn here).
- Built only for a terminal engine: `projection.ts` turns an `unmanaged` activity into a neutral notice row.
- Built for Cursor only: the mode pick "No approvals (<engine>)" (`access.ts` oneModeLabel, oneModeReason), `NoticeCard.tsx`, `ModeRefusedCard.tsx`, `docs/cursor-thread-contract.md` (the core's refusal and notice read the engine's `permission_modes`, so any engine that offers `no_approvals` gets them; only Cursor has a notice).
- So the pattern is the Cursor one, applied to Kiro, Droid, GLM, Vibe, OMP, DeepSeek and fx (frames show Kiro); everything shown beyond the word Unmanaged is Planned.

## Frames (10)
unmanaged-thread-open, -first-run, -first-action, -mode-refused, -mode-refused-auto-edits, each with a -narrow twin (640 px window).
Not drawn, already there: read-only history is `engine-picker-thread-history` (plain note); Choose another engine opens the picker as in `cursor-thread-refused-engine`.

## Views (by eye)
All 10 frames x Light, Dark, Dim = 30 images, one at a time, fresh headless Chrome profile per theme, after the final kit run. No defect found, no edit after viewing. Not viewed in a browser: description paragraphs, TOC links.

## Scripted (not a substitute)
Contrast from rendered pixels (tools/frame-contrast-overlap.mjs run from a scratch copy patched for color(srgb), not committed): 275 text rects per theme, min 5.34 Light, 5.31 Dark, 5.51 Dim; 10 dimmed-on-purpose rects per theme skipped (disabled mode pick). Overlap, clip, outside: 0 flags; injected overlap flagged in each theme (2 rects). html.parser balance: 10 of 10 sections, 0 unbalanced. Section ids unique; 10 TOC links added.

## Changed, not re-viewed
None.

## Open
In the pull request body.
