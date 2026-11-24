# Pass 164: kc2 captions brought to the built app

Page: `artifacts/crew-designs.html`. Script: `kit/fix_crew_pass_164.py`, exec'd last by `kit/crew.py` (after pass 163). 10 sections change; ids, order and count (635) are stable and no frame is removed; every other section is asserted equal. App read only through `git show origin/main:<path>` on repo/orbyn-engineering at 47c99b19e (HEAD never moved).

## 1. kc2-close-lead-could-not-stop-board
Caption said the stuck task is "a cancelled, final card". `crates/orbyn-core/src/crew/tests/close_lead.rs` `a_task_that_cannot_be_stopped_is_named_and_the_others_and_the_thread_still_close` asserts a failed stop keeps the state (`running`), and that a later Stop again ends it. Caption now says the card keeps the state it had (pass 163's wording). Its "where this frame differs" sentence was stale since pass 163 (the two pictures are byte-equal); both could-not-stop frames now say they show the same card and row, the second keyed to the Board view. Pictures unchanged (stage DOM equal, asserted in the script).

## 2. Settle cancel is built
Eight kc2 frames (confirm, confirm-many, confirm-none, progress, result, result-failed, confirm-narrow, archive-lead-confirm) still opened "Planned, not built" and said Settle/Archive only change the thread. Built: `lead/closeLead.ts`, `CloseLeadDialog.tsx`, `workspace/sidebar/threadActions.ts`, `close_lead.rs`. Captions rewritten as built, each claim tied to a named test (`closeLead.test.tsx`, `tests/close_lead.rs`) or marked "not asserted".

Removed (no named test): "never restarts" as our claim (kept only as the quoted dialog line, which the dialog draws and no test asserts), "no task transfer today", "Today Settle and Archive only change the thread", "cancelled but worker not stopped counts as failed" (the service test says it keeps its state), "shows even with Archive confirmation off" (not asserted for Archive), "(off by default)", "each worker confirmed stopped".

Picture change (the only one): the seven pictures that drew a Planned pill (dialog title row, toast) lose it. Asserted: each new picture equals the old one with that one span removed. `kc2-close-lead-confirm-none` draws no pill and is caption-only.

result-failed: the app's toast is one run of text (`threadActions.ts` toastClosed); the picture breaks it over two lines and underlines the task name. Kept as a design layout; the caption says so.

## 3. watch-passing and watch-failing
Neither draws "Open the run" or any run link, so nothing to fix there. The only watch frame with it is `watch-failing-template`; its caption already says the button is Planned (run route #1354) and that the app returns to the list. At origin/main `WatchPanel.tsx` labels that button "Open the run" and `Background.tsx` `onOpenRun` only does `setOpenWatch(null)`; the string "Back to the list" does not exist in `web/src/features/crew`. No change made. If the app's label is meant to be "Back to the list", that is an app change not yet on origin/main.

## Other frames
All 635 captions were searched for settle/archive/lead-thread cancel claims; only the kc2 frames carried them.

## Evidence
- Rebuild twice: same bytes; a second exec in one namespace prints "already applied".
- html.parser: 0 mismatched, 0 unclosed in all 10 sections; no raw angle bracket in a caption.
- By eye: each of the 7 changed pictures viewed whole in Light, Dark and Dim (fresh headless Chrome per theme, copy with `<meta charset="utf-8">`): pill gone, nothing clipped or moved.
- Caption-only frames (confirm-none, both could-not-stop): `.stage` DOM hash equal old/new in all three themes.
- `tools/frame-contrast-overlap.mjs` on the 7 changed pictures: minimum contrast 5.47 (Light), 6.85 (Dark), 7.76 (Dim); below 4.5: 0; clip, outside: 0; injected-overlap proof flagged. Overlap hits (0 to 6 per frame) are the dialog over the thread text behind its scrim, present before the change (not re-run on the old file).
- `node --test tools/pr-preview/sections.test.mjs`: 4 pass.
- Not verified: the app was not run and no test was run; words come from reading source and tests at 47c99b19e. Dialog.tsx, Toasts.tsx and cancel.rs were not re-read (carried from pass 144, said so in the captions).
