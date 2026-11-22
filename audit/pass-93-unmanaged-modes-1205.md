# Pass 93: unmanaged thread frames read against #1205 "unmanaged-modes"

Built on origin/main 411542a6 (designs) against app origin/main a67f53615 (read only, `git show`) by `kit/fix_engineer_unmanaged_modes_1205.py`. No new frames, no id renamed. 12 frames changed: 6 Planned -> Beta, 4 stay Planned with a corrected caption, 2 caption-only. Idempotent (second run prints "already applied").

## What #1205 does (core only)
- Every silent ACP engine (Kiro, Factory Droid, Oh My Pi, Mistral Vibe, GLM, DeepSeek, fx; known.rs asks:false) reports permission_modes=[no_approvals] and managed:false. Kimi Code asks and stays managed.
- The one-time notice exists for any engine whose driver never asks (notice.rs has_notice), not only Cursor.
- A saved Supervised or Auto edits mode is refused at run start: 409 engine_mode_refused, allowed ["no_approvals"], after the notice (engine_notice_required). Thread create still saves the mode and it is never changed silently.
- The web needed no change: useEngineGate, NoticeCard, ModeRefusedCard and EngineNote already draw for any engine that answers those codes.

## What web draws for such an engine
- Composer: NO mode pick (Composer.tsx `accessViewOf(!unmanaged && neverAsks)`, ComposerBar.tsx, ComposerContext.tsx, controlsMenu.ts), no profile picker. The context row draws the word Unmanaged (shield-off, warning tone) with the note "Orbyn cannot ask before Kiro acts."; the model pick carries an Unmanaged label (ModelPicker.tsx). Send is dimmed and the message stays while a card is open.
- Notice card: Info icon, one sentence, Continue and Choose another engine. Refusal card: title "<Engine> can't start in <Supervised|Auto edits> mode", "Orbyn cannot ask before Kiro acts." and "It can't run where approvals are required.", the quiet line, Run this thread without approvals (send-without-approvals, one turn, needs the notice) and Choose another engine.
- Details: EngineNote shows the notice sentence under the engine name once acknowledged.

## Frames
Beta (picture and caption now match the app): unmanaged-thread-first-run, -first-run-narrow, -mode-refused, -mode-refused-narrow, -mode-refused-auto-edits, -mode-refused-auto-edits-narrow. h2 and TOC read (Beta). Picture: the dimmed mode pick is gone (the app draws none for an unmanaged engine), the model pick gains the Unmanaged label.
Stay Planned: unmanaged-thread-open, -open-narrow (the dimmed pick "No approvals (Kiro)" and its hover reason are not built), unmanaged-thread-first-action, -first-action-narrow (the note row and the pick are not built). Caption says which parts are built. All four: model pick gains the Unmanaged label. open-narrow: hover reason moves 86 px right with the pick, and its caption no longer says the note is Planned (built in #1171).
Caption only (stage HTML asserted identical): acp-status-crew-start-refused, acp-status-crew-start-refused-narrow (the clause "Planned; the code refuses only a no_approvals engine, Cursor" is now untrue).
Not touched, still true: engine-picker-closed, engine-picker-thread-header, engine-picker-new-thread (they draw the Planned pick and say so), all picker, engine-acp-* and acp-status-list-* frames, W10 frames, cursor-thread-* frames.

## Drift found, not changed (look is the frames')
- The refusal card is tinted red with a red title in the frame (also cursor-thread-mode-refused); the app draws .ct-notice in the neutral selected tint with a plain title. Captions say so.
- No frame draws the Details Engine row for an unmanaged engine (cursor-thread-acknowledged-details exists for Cursor only).
- The model pick in the app has no chevron when engines are listed; frames keep theirs.

## Crew
crew-designs.html: no frame mentions engine_mode_refused or the mode refusal. crew-cursor-reviewer-only (+narrow) mentions "cannot ask before" for Cursor's Reviewer only chip only: unchanged and not affected. The Crew router refusal (not_managed) is acp-status-crew-start-refused, a different refusal.

## Checks (CI off, temporary)
- Script: counts asserted per frame, second run no-op, bytes outside the 12 sections identical (six TOC link texts aside), ids, TOC anchors and section count identical, stage identical for the two Crew captions.
- By eye (fresh headless Chrome per theme, one image at a time, final file via a copy with `<meta charset="utf-8">`): 10 pictures x Light, Dark, Dim = 30 images. open and first-action pictures were re-viewed after the last picture edit (open-narrow tooltip); the final text-only edit (a full stop in the open captions) leaves their stage bytes identical.
- Scripted (tools/frame-contrast-overlap.mjs on a scratch copy patched for color(srgb) and a 2400 px viewport, 285 text rects per theme): min contrast 5.34 Light, 5.31 Dark, 5.51 Dim, none below 4.5; 4 dimmed-on-purpose texts skipped (the Planned mode pick, opacity .62); no overlap, clip or overflow flag; injected overlap flagged (0 without, 2 with).
- html.parser: the 12 sections balance (0 errors, empty stack).
- Caption-only frames proofread as text; stage HTML identical: acp-status-crew-start-refused, acp-status-crew-start-refused-narrow.

## Questions
- Keep the Planned dimmed pick only in unmanaged-thread-open*, or should Engineering draw it for managed:false engines too (then first-run and refused frames get it back)?
- Should the app's refusal card take the frame's red tint, or the frame the app's neutral one?
