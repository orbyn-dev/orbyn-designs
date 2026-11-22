# Pass 100: the Cursor notice frames tell what the real web client does

Built on origin/main ebbe3a64 (designs, after #449) against app origin/main c1d3d9431 (read only, `git show`; app clone HEAD unchanged at f8ca450e4, fetch only) by `kit/fix_engineer_cursor_notice_real_client.py`. Only `artifacts/engineer-designs.html` changed: 12 sections (4 with a changed picture, 8 caption-only). Idempotent (second run prints "already applied"). Screen count, ids and TOC unchanged. Nothing about licences or SDK approvals is written.

## What the code does (app c1d3d9431)
- cursorthread/api.ts is the real client since 5f259dc23: GET /api/projects/{project}/engines/{engine}/notice (404 reads as null), POST .../notice/acknowledge and POST /api/threads/{id}/send-without-approvals (person key, body = prompt + attachment ids, no mode). The server routes exist (orbynd routes/engines.rs, runs.rs).
- Continue (useEngineGate.tsx `acknowledge`): success closes the card and sends the message. Failure: composer error `Couldn't save that. <reason> Your message is kept.` (reason = the service's sentence tidied to one line, or the client's own). The card stays, Send stays dimmed, Continue is pressable again; there is no Retry button.
- Network failure reason: api/client.ts `Can't reach the Orbyn service.` (NETWORK_ERROR).
- Run this thread without approvals (Composer.tsx `send(.., true, true)`): failure shows `Couldn't start the run. <message> Your message is kept.`, the refusal card stays; a 409 engine_notice_required opens the notice card first (the refusal card is hidden while the notice is open).
- Placement: Composer.tsx draws the error line first inside `.composer-inner`, above the gate cards. host-cursor-continue-failed drew it below the notice card.
- The three web sentences are written with straight apostrophes in the code (checked byte by byte), so they are drawn straight (as pass 90 did for the service's sentences).
- The notice is read: EngineNote.tsx shows the notice text once `acknowledged`, else the model.

## Changed
Pictures (all Planned):
- host-cursor-continue-failed, -narrow: the failure is now the real network one, `Couldn't save that. Can't reach the Orbyn service. Your message is kept.`, and the line sits above the notice card. Id and TOC unchanged. The frame is not retired: the failure can still occur (service unreachable or any service error), the old "does not offer that yet" cause cannot. Caption rewritten (stub gone, no-Retry behaviour, Run without approvals failure, success path).
- host-cursor-built-hidden, -narrow: card "Built in the web, with a stub client" is "with the real notice client"; the Stub badge row is a plain row about the two writes and the two real error lines; new row "The notice is read"; "The run it is meant to start" is "The run it starts" (Planned). The frame grew by 105 px (wide, 1090 to 1195) and 122 px (narrow, 1220 to 1342) so nothing clips.
Caption-only (stage HTML asserted identical): cursor-thread-first-run, -narrow; cursor-thread-mode-refused, -narrow; cursor-thread-mode-refused-auto-edits, -narrow; host-cursor-override-running, -narrow (these two were not on the ask list; they said "the web's client is a stub today", the same stale claim, one sentence reworded and "is meant to start" to "starts").

## Beta / Planned split
All 12 stay Planned, no Beta: Cursor on the host runs only behind ORBYN_ENGINE_HOST_CURSOR=1 with ORBYN_ENGINE_HOST set (host/mod.rs), nothing turns that on by default. The "On by default [Planned]" row of host-cursor-built-hidden says so. Beta count unchanged (0 of these).

## Checks (CI off, temporary)
- Script: counts asserted per sentence and per picture, second run no-op, undoing the change on each changed section gives the old bytes back (nothing else moved), changed-section set equals the 12, stage HTML of the 8 caption-only frames identical, section ids, TOC anchors and screen count identical, div/span/svg/small balance of the 4 picture frames.
- By eye (fresh headless Chrome per theme, tools/frame-pixels.mjs, from a copy with `<meta charset="utf-8">`; each image opened in its own call): 4 pictures x Light, Dark, Dim = 12 images. The built-hidden pair was viewed after the final script run (after the height fix). The six continue-failed images were viewed before the height-only edit to the built-hidden frames; the script's later change touched no continue-failed byte, and the final contrast/overlap scan ran on the final file.
- Contrast (tools/frame-contrast-overlap.mjs, scratch copy patched for `color(srgb)` and a 2400 viewport) on the 4 pictures: 174 text rects per theme, 2 skipped as dimmed on purpose (the disabled mode pick), 0 covered; none below 4.5. Minimum 5.34 Light, 5.69 Dark, 6.18 Dim.
- Overflow, clip, overlap: no clip, nothing outside the frame, no overlap in the 4 frames x 3 themes. Injected overlap flagged (0 without, 2 with). (Before the height fix the built-hidden frames did clip their last card; that is why it was added.)
- html.parser: the 12 changed sections balance (0 errors, empty stack).
- Caption-only frames proofread as text (the 8 listed, plus the 4 picture captions).

## Not verified / open
- Not run in the app. The error text, order and button behaviour come from reading the code; no real network failure was produced.
- Not drawn: a frame for Run this thread without approvals failing (it is in the captions only), and a frame for a service that answers with its own error sentence. Say if either should be a new id.
- Other frames that mention Continue or the notice were not re-read for this: cursor-thread-acknowledged-details (fixed in pass 99), unmanaged-thread-* (no stub text found by grep).
