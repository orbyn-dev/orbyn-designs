# Pass 101: Run this thread without approvals fails on a refusal card

Built on origin/main 4689bee5 (designs, after #450) against app origin/main c1d3d9431 (read only, `git show`; app clone HEAD unchanged at f8ca450e4, fetch only) by `kit/fix_engineer_run_without_approvals_failed.py`. Only `artifacts/engineer-designs.html` changed: 6 sections added, 6 TOC links added, screen count 1582 -> 1588. Idempotent (second run prints "already applied").

## What the code does (app c1d3d9431)
- Composer.tsx `send(.., true, true)` calls `cursorThreadApi().sendWithoutApprovals` (POST /api/threads/{id}/send-without-approvals, person key, prompt + attachment ids, no mode). In the catch, `gate.onSendFailure` takes only a 409 `engine_mode_refused` / `engine_notice_required`; anything else becomes `setError("Couldn't start the run. <message> Your message is kept.")`.
- The line is `<p class="field-error composer-error" role="alert">` at the top of `.composer-inner`, above the gate cards. The refusal card stays (`setRefused(false)` runs only on success), Send stays dimmed, the message stays, the button is pressable again (no Retry button).
- `<message>` is `ApiFailure.message`: the client's "Can't reach the Orbyn service." (api/client.ts NETWORK_ERROR) or the service's own sentence. Straight apostrophes in the code, so straight here.
- Service sentence drawn: "kiro is turned off." (CoreError::Invalid, engines/mod.rs `check_enabled`, reached through `admit_asked` -> `check_goal_action`, before the mode check; ids are lowercase in the code, confirmed by the `claude is turned off.` test). Real case: the engine was turned off in Settings after the card was drawn.
- Same path for Cursor (same Composer and gate).

## Added (each right after the matching refused frame; the page and TOC order asserted)
Beta (Kiro, unmanaged; every drawn piece is built: card #1205, override client 5f259dc23, composer error line, Unmanaged chips, no flag):
- unmanaged-thread-run-without-approvals-failed, -narrow (after unmanaged-thread-mode-refused, -narrow): "Couldn't start the run. Can't reach the Orbyn service. Your message is kept."
- unmanaged-thread-run-without-approvals-service-error, -narrow (after the failed frame, or its narrow one): "Couldn't start the run. kiro is turned off. Your message is kept."
Planned (Cursor, behind ORBYN_ENGINE_HOST_CURSOR=1 and ORBYN_ENGINE_HOST):
- cursor-thread-run-without-approvals-failed, -narrow (after cursor-thread-mode-refused, -narrow): the network line. No Cursor service-error frame was asked for.
Pictures are the refused frame's stage with one line added above the card (margin 0 28px 6px, max-width 660, var(--red), as host-cursor-continue-failed); nothing else in the stage changed. Beta 4, Planned 2.

## Checks (CI off, temporary)
- Script: counts asserted, second run no-op, undoing the six sections, links and count gives the source bytes back, old ids and TOC anchors stable and in order, each new id directly after its refused frame in page and TOC, div/span/svg/p balance, alert line before the card before the composer.
- By eye (fresh headless Chrome per theme, tools/frame-pixels.mjs, from a copy with `<meta charset="utf-8">`, after the final script run, each image opened alone): 6 pictures x Light, Dark, Dim = 18 images.
- Contrast (tools/frame-contrast-overlap.mjs, scratch copy patched for `color(srgb)` and a 1400 x 2400 viewport; scratch copy not committed): 175 text rects per theme, 2 skipped as dimmed on purpose (Cursor's disabled Supervised pick), 0 covered, none below 4.5; minimum 5.34 Light, 5.69 Dark, 6.18 Dim. Error line is the minimum in Dark and Dim.
- Overflow, clip, overlap: none in 6 frames x 3 themes. Injected overlap flagged (0 without, 2 with).
- html.parser: the six sections balance (0 errors, empty stack).

## Not verified / open
- Not run in the app; text, order and behaviour come from reading the code. No real failure was produced.
- "kiro is turned off." is the engine id as the service writes it, lowercase; it reads oddly but it is what the app shows. If the web should say "Kiro is turned off.", that is an app change. Other real service sentences on this route: "That attachment is not ready." (needs an attachment chip drawn).
- A 409 engine_notice_required after this click draws the notice card first (cursor-thread-first-run); not redrawn.
