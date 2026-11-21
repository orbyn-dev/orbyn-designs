# Pass 33: engine host frames (Engineer, group 2, Planned)

Script: `kit/fix_engineer_engine_host.py` (idempotent and all-or-none, counts asserted, second run leaves the file byte-identical). 26 new frames, 926 to 952 screens, one TOC link each, inserted after `provider-picker-narrow`.
Bytes outside the inserted block, the 26 TOC links and the screen count are identical to origin/main (checked by removing exactly those and comparing).

## Sources (read only)
- `docs/engine-host-protocol.md` (Eng 3, status Planned, skeleton H1; only the `fake` family exists), `docs/engine-run-contract.md`, plan sections 1.3 and 2, sprint brief.
- Existing frames reused, not redrawn: `provider-list`, `provider-list-narrow`, `provider-cursor`, `provider-states`, `provider-cursor-signout` (dialog), `s-x-provider-states` (small windows), `thread-run-session-lost` and narrow (notice, Resend, red line), `approval`, `s-x-maint-diagnostics`.
- T3 Code read for what each state does, never for its look.

## Everything is Planned
The host is a skeleton and the credentials rule is the owner's decision (plan 1.3). Every frame says Planned in its title and carries Planned pills on the parts the code does not do. Built and reused as is: Run failed notice, Resend (#732), the red line above the composer, provider chips, rows, dialogs.

## Frames (26)
- Host status: enginehost-states, enginehost-list, enginehost-list-narrow, enginehost-detail-running, enginehost-detail-restarting, enginehost-detail-mismatch, enginehost-card-states (9 states: Not started, Starting, Running, Stopped idle, Crashed, Restarting, Can't start, Version mismatch, Not used).
- Thread: enginehost-thread-crash, enginehost-thread-crash-narrow, enginehost-thread-crash-approval, enginehost-thread-restarted, enginehost-thread-unavailable.
- Errors with cause chains: enginehost-error-details, enginehost-error-details-narrow, enginehost-error-deep (8 causes and the circular marker), enginehost-error-kinds, enginehost-maint-problems (stack only here).
- Keychain opt-in: enginehost-keychain-list, enginehost-keychain-list-narrow, enginehost-keychain-ask, enginehost-keychain-revoke, enginehost-keychain-card-states (Not asked, Allowed, Declined, Removing, locked, denied).
- Sign-in: enginehost-signin-states (Cursor, Codex, Antigravity x Signed out, Signing in, Signed in, Expired, Error), enginehost-signin-cursor, enginehost-signin-codex, enginehost-signin-antigravity (waiting for the browser, Cancel).

## Wording
Given by the protocol or app: "The engine host stopped. Your work in the project is kept; send your message again.", "The engine host does not match this app version" (with both numbers), "Sign in again", "Limit reached", "The engine lost this conversation.", Can't start. Everything else is plain wording proposed here and marked "proposed" in the kinds frame.
No data field is invented. Values shown (versions, times, counts) are examples of fields the protocol or app already has: host version, protocol, SDK name and version, capabilities, since, restart count and next try (backoff), last error with `kind`, `code`, `cause`, retry hint, `resetsAt`.

## Views (by eye)
All 26 frames in Light, Dark and Dim = 78 images, one at a time, from a fresh headless Chrome profile per theme (`tools/frame-pixels.mjs`), after the last edit to the kit script. The last edit only changed `enginehost-error-deep` (the "Kind" line); 14 Light images were opened in the render before it and their section bytes did not change in that edit (the diff of the script touches only that frame), so they count as seen. 0 frames were changed and not re-viewed.
Defects found and fixed on the way: the transcript ran under the red line in 6 thread frames (taller window), the first cause repeated the top message (chain now lists causes only), the closed approval read amber (now neutral), two buttons overlapped in the sign-in matrix (now wraps; matrix and kinds table moved to a full-width window), a duplicate Cancel row, cut-off sidebars from short windows.

## Contrast (rendered pixels)
Background = modal pixel of each text rect in the screenshot, foreground = computed colour over it. Threshold 4.5.
- Dark and Dim: 0 texts below 4.5 in all 26 frames. Lowest 4.83 (Dark, keychain-revoke), 5.08 (Dim).
- Light: lowest in the 24 frames without a dialog 4.73 (red notice text, error-details and error-deep). The 2 dialog frames show backdrop text under the scrim below 4.5 (sidebar count 4.02, "failed" 3.79, chip "Keychain on" 3.48): the same backdrop text measures 4.02 and 3.79 in the existing `provider-cursor-signout`, so it is the app's scrim, not new; dialog text itself passes.

## Overflow, clip, overlap scan
Every text rect in every stage is checked three ways: outside the stage, cut off by an overflow ancestor, and covered by another element (elementFromPoint at left, middle and right), plus text over text.
- 0 flags in all 26 x 3 runs after the last edit (excluding the dialog scrim covering the backdrop by design and the side-scrolling settings list in the narrow frames, which is the existing pattern).
- Proof the scan sees: a 60 px box injected over the longest real text in each frame was flagged in 26 of 26 frames in Light, Dark and Dim. An earlier run of the same scan flagged the transcript running under the red line (fixed).
- One Dim run flagged a diff "−" glyph overlapping its code in 8 thread frames (the existing Changes panel, same markup as `thread-run-session-lost`); the base frame scanned clean in Dim, and the full Dim run repeated after it flagged nothing, so it was a headless text-encoding race, not counted.

## Structure
html.parser depth tracking with a tag stack: 26 of 26 new sections balanced (no unclosed or stray tag). Section ids unique (952). Frames cloned from the shells of existing frames inherit their window markup; `</main>` closes where `<main>` opens, as after pass 31.

## Open questions (for the PR, owners named there)
See the pull request body.

## Rebase onto 30ada8af (#360)
Kit rerun on the new main (926 to 952 screens). All 26 frames x 3 themes re-rendered: pixel hashes identical to the viewed renders (0 differing of 78), so nothing needed re-viewing.
