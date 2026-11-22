# Pass 88: ACP start issue, as the app now draws it (app #1194, #1198)

Built on origin/main f78fd75a by `kit/fix_engineer_acp_start_issue_wired.py` (one new script, no new frames). Idempotent: a second run prints "already applied". 21 frames changed (8 pictures, 13 caption-only), 3 TOC lines; bytes outside those are identical; section list and screen count unchanged, asserted by the script. App code read only (orbyn-engineering origin/main 9bf683476).

## What the code does
- #1194: providerLabels.ts has Signed out / Start failed. ProviderTable draws every label of the service's list as a plain chip after the Status cell, in the service's order (Unmanaged, Signed out or Start failed, Not verified). The Status cell is separate and does not read start_issue: a signed-out ACP row says Signed out twice (status and label), a failed one reads Ready beside Start failed. Drawn as the code does.
- #1198: the detail banner shows start_issue.message alone (cut at 300), no "Couldn't run <path>." before it; the old path + problem form stays only without a start_issue. Login row: Not signed in with Copy sign-in command.
- Not built: Version row note; any start state in the picker (ModelPicker) or on the Welcome row; an ACP detail page (providerDetailFamily: claude, codex, opencode). Those frames stay Planned.
- Mode refusal: the service refuses only an engine whose modes are exactly No approvals (never_asks, Cursor). An ACP engine with managed:false offers every mode, so it is not refused: unmanaged-modes frames untouched, still Planned.

## Frames
- Beta now (title label, caption, TOC): engine-acp-list-failed, engine-acp-list-failed-narrow, acp-status-list-mixed. engine-acp-list-signed-out stays Beta, now with the Signed out chip.
- Pictures: the chip rows of the five ACP list frames follow the code; the Start failed chip is plain (it was red) in engine-new-list, -list-narrow, -error; acp-status-list-signed-out-narrow is 40 px taller (the extra chip line clipped the last row by 4 px). Chip rows are capped at 300 px (200 px narrow) so they wrap instead of squeezing the note.
- Stay Planned, picture unchanged, caption brought up to date: engine-new-list(-narrow), -signin, -error, -kiro-signed-out, -droid-error, engine-acp-{kiro,droid,omp,vibe,glm,kimi}-states, acp-status-list-signed-out-narrow (arrangement unchecked at 560 px), the four picker frames. The "Planned until start_issue merges / web draws no word for it / doubles the sentence" text is gone from all 21.

## Questions for the app
- Signed out is said twice on an ACP row (Status pill from auth logged_out, plus the label) and a failed ACP row reads Ready beside Start failed. Intended?
- Chip row width: in a real 1200 px window the auto-width states column may squeeze the note; the design wraps the chips at 300 px.
- The service writes straight apostrophes ("isn't signed in"); the design keeps typographic ones.
- A failed ACP engine stays in More engines (group follows Not verified), not under Found, can't start; engine-new-error still draws the old grouping (Planned).

## Checks (CI off, temporary)
- Script: counts asserted, second run no-op, bytes outside changed sections and TOC lines identical, stage HTML identical for the 13 caption-only frames, html.parser balance of the 21 sections.
- By eye (headless Chrome, fresh per theme, one image at a time, final file): 8 pictures x Light, Dark, Dim = 24 images.
- Scripted (patched tools/frame-contrast-overlap.mjs for color(srgb)): min contrast 5.05 Light, 6.03 Dark, 6.5 Dim; no overlap, clip or overflow; injected overlap flagged in every run.
