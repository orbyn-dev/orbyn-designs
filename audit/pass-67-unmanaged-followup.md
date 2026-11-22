# Pass 67: Unmanaged thread follow-up (Engineer)

Built on origin/main e5f806e4 by `kit/fix_engineer_unmanaged_followup.py` (one new script, idempotent: second run is a no-op; counts asserted; bytes outside the 13 changed sections identical). No frame added or renamed; screen count unchanged (1414).

## Rulings applied (lead rulings on #412)
1. Notice wording is "Orbyn cannot ask before Kiro acts." in all 10 unmanaged-thread-* frames (notice, context-row note, first-action note, hover reason "Orbyn cannot ask before Kiro acts, so this thread has one mode.", refusal card). "does not ask before acting" and "Not seen asking before it acts." no longer appear in any unmanaged-thread-* frame; "Its own sandbox applies." stays dropped.
2. The refusal frames now say the refusal covers every engine marked managed:false: a saved Supervised or Auto edits mode is refused, only "No approvals (Kiro)" is offered (as cursor-thread-mode-picker). Planned; the code does not refuse for these engines today (Composer.tsx passes `!unmanaged && neverAsks(engine)`). Card layout and both actions unchanged (Cursor pattern).
3. The word Unmanaged stays beside the mode pick (untouched).
4. Mode pick "No approvals (Kiro)" (dimmed, as unmanaged-thread-open) added to engine-picker-thread-header and engine-picker-closed. engine-picker-new-thread drew the word as a pick and no mode pick: now the mode pick in the composer and the word in the row under it (DraftView does that). engine-picker-thread-history has no composer: unchanged.

## Frames changed (13)
unmanaged-thread-open, -first-run, -first-action, -mode-refused, -mode-refused-auto-edits and the five -narrow twins; engine-picker-thread-header, engine-picker-closed, engine-picker-new-thread.

## Views (by eye)
All 13 frames x Light, Dark, Dim = 39 images, one at a time, fresh headless Chrome profile per theme, after the final kit run. No defect, no edit after viewing. Not viewed in a browser: description paragraphs.

## Scripted (not a substitute)
Contrast from rendered pixels (tools/frame-contrast-overlap.mjs from a scratch copy patched for color(srgb), not committed): 401 text rects per theme, min 5.34 Light, 5.31 Dark, 5.51 Dim; 13 dimmed-on-purpose rects per theme skipped (the disabled mode pick). Overlap, clip, outside: 0 flags; injected overlap flagged in each theme (2 rects). html.parser balance: 13 of 13 sections, 0 unbalanced. Section ids unchanged and unique.

## Other frames still using the old wording (not changed, for the Designer)
- "does not ask before" : engine-picker-closed ("Kiro does not ask before it acts, so Orbyn cannot hold its actions..."), engine-picker-project-default, cursor-thread-mode-picker, -mode-refused, -first-run, -acknowledged-details, -mode-refused-auto-edits and their narrow twins (Cursor; "Its own sandbox applies." is Cursor's).
- "Not seen asking" : engine-new-kiro, -kiro-signed-out, -droid, -omp, -vibe, -glm; engine-acp-list-ready, -list-only-ready, -list-ready-narrow, engine-acp-{kiro,droid,omp,vibe,glm}-states; engine-picker-open-unmanaged, -open-states, -open-narrow, -welcome-agents, -host-rows.
- Close wording: engine-picker-thread-history ("It did not ask before it acted."), engine-picker-thread-header ("Its actions are not held for your approval.").
- The app's own strings (access.ts oneModeReason, refusalSentence, NoticeCard) still say "does not ask before acting": the frames now differ from the code on purpose.

## Changed, not re-viewed
None.

## Open
The context-row note repeats the notice sentence on the same screen in first-run, first-action and the four refusal frames. Kept as ruled; the Designer may drop the row note where the card or notice already says it.
