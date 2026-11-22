# By-eye pass, batch 2 of the Engineer frames nobody looked at

Page: `artifacts/engineer-designs.html` viewed on origin/main a9430022 (batch 1, #453), rebased onto 8ed34d51 (#454, Devices frames only; none of the 40) with the script run again. Script: `kit/fix_engineer_byeye_batch2.py` (7 edits in 7 sections: 6 caption-only, 1 picture; idempotent, second run prints "already applied: nothing to do"). App read only through `git show` / `git grep` on `repo/orbyn-engineering` (HEAD f8ca450e before and after, detached, never moved). Method as in `audit/byeye-batch-1.md`.

## The 40 frames

The next 40 of batch 1's list, in page order (t-memory-detail to conn-remote). None starts with device-, enginehost-, claude-path-, host-claude-, engine-acp-, acp-status-, unmanaged- or cursor-thread-, so nothing was deferred. Each frame was rendered in fresh headless Chrome per theme (`tools/frame-pixels.mjs`, from a copy with `<meta charset="utf-8">`, 1200 px wide) and every one of the 120 images was opened alone and read next to its caption.

| id | Light | Dark | Dim |
|---|---|---|---|
| t-memory-detail | ok | ok | ok |
| t-memory-forget | ok | ok | ok |
| t-memory-states | ok | ok | ok |
| t-gate | ok | ok | ok |
| t-gate-log | ok | ok | ok |
| t-gate-settings | ok | ok | ok |
| t-diagrams | ok | ok | ok |
| t-diagrams-new | ok | ok | ok |
| t-audit-start | ok | ok | ok |
| t-audit | ok | ok | ok |
| t-audit-finding | ok | ok | ok |
| t-inspect | ok | ok | ok |
| t-inspect-empty | ok | ok | ok |
| t-phone | ok | ok | ok |
| snapshot-composer-button | ok | ok | ok |
| snapshot-draft | ok | ok | ok |
| snapshot-capturing | fixed: caption read "so for the moment it takes the draft shows a chip" (a comma lost, the sentence did not read); now "so for the time it takes, the draft shows a chip". Picture unchanged | same | same |
| snapshot-excluded | ok | ok | ok |
| x-gate-running | ok | ok | ok |
| x-gate-passed | ok | ok | ok |
| x-gate-selected | ok | ok | ok |
| x-gate-error | ok | ok | ok |
| x-panel-tabs-more | ok | ok | ok |
| input-single | fixed: caption named a "Shell / Engine switch"; the picture (and the app, `MODES` in TerminalInput.tsx) has three choices, now "Shell / Engine / Suggest". Picture unchanged | same | same |
| input-multiline | ok | ok | ok |
| input-history | ok | ok | ok |
| input-history-empty | ok | ok | ok |
| input-completions-flag | ok | ok | ok |
| input-completions-loading | ok | ok | ok |
| input-completions-none | ok | ok | ok |
| input-paste | ok | ok | ok |
| english-shell | ok | ok | ok |
| english-engine | fixed: the head said "Claude Code · Sonnet 5.5 · this thread" while the composer of the same thread says Opus 5.5; the head now says Opus 5.5. Picture and caption agree. Viewed again after the edit | same | same |
| english-proposed | ok | ok | ok |
| english-undo | ok | ok | ok |
| english-signedout | fixed: caption said Engine "shows a lock and cannot be chosen"; the picture draws no lock (switch unchanged, head says "Claude Code is signed out", note says "Engine is off") and the app does not lock the switch (route.ts: the line is "not sent"). Caption now says the head and the note. Picture unchanged | same | same |
| english-offline | fixed: caption said Engine "is locked for now"; same as above (head "Claude Code is offline", note "It will not be asked now", Try again). Caption now says that. Picture unchanged | same | same |
| redact-block | ok | ok | ok |
| redact-revealed | ok | ok | ok |
| conn-remote | ok | ok | ok |

Also fixed, not in the 40 and not viewed (batch 1 named them, caption text only, `.stage` asserted byte-identical): `host-picker-narrow` and `scopes-narrow`, caption said 640 px, the frame is drawn in a 560 px window (`width:560px` in the stage); now "In a 560 px window".

## After the last edit

- english-engine, the one picture that changed, was rendered again and viewed in Light, Dark and Dim (3 images): "Claude Code · Opus 5.5 · this thread" fits on one line, nothing else moved.
- The other four fixed frames are caption-only. Their `.stage` DOM hash is identical before and after in all three themes. Pixels are identical in Light and Dim; in Dark they differ by antialiasing noise only, and the original page rendered a second time gives exactly the pixels of the edited one (same sha), so the noise is the renderer, not the edit.

## Scans (edited page, the 40 frames, Light / Dark / Dim)

- Contrast, from rendered pixels (`tools/frame-contrast-overlap.mjs` copied to scratch, `color(srgb ...)` parsing added, viewport height 2400): 2758 text rects per theme, 83 skipped as dimmed on purpose, 61 skipped as covered by a popover or scrim. Lowest ratio: Light 4.66 (t-memory-states "Running"), Dark 4.77, Dim 4.99. Nothing below 4.5 (3 for large text). No semi-transparent surface needed a pixel re-check because no rect came out below the line.
- Overlap, clip and outside-the-window: same result in all three themes. Overlap flagged 3 frames, all intended overlays viewed by eye: t-memory-forget (the Forget dialog over the memory row), x-panel-tabs-more (the Hidden tabs menu over the Gate text), input-completions-flag (the flag list over the test output). Clip flagged 1: input-paste, the pasted preview ends in an ellipsis on purpose ("… 35 more lines" is drawn). Nothing outside its window.
- Proof the overlap scan sees: a text span injected over real content of t-memory-detail went from 0 findings to 1 ("Run the cleanup report b | INJECTED OVERLAP TEXT") in every theme.

## Looked at and left as it is (reason)

- Absolute words in Planned frames, not changed, not checked against code (nothing to check: no Review gate, Security audit, Inspect or memory UI in `web/src`): t-gate-settings and x-gate-running "can't commit until the gate passes or you say so", x-gate-error caption "never passes silently", t-memory-forget "Agents won't find it again", t-memory-states "Nothing is saved without you", t-audit-start "Nothing in your files is changed", snapshot-excluded "keeps nothing". They describe the design of a Planned feature and each frame carries the Planned label. If the owner wants those softened too, say so and it is one more script.
- Snap Shot frames (four): captions say Planned. The web side exists (`web/src/features/snapshot`, the draft chip, the sent-file line) but every control is absent without a shell that answers `snapshot_state` as supported, and batch 1's caption says the app has no capture code yet. Planned stands. Not verified in the shell.
- The terminal input frames (input-*, english-*) carry no Planned label and the app builds the editor (`TerminalInput.tsx`). Wording differs from the app in places: the app orders the switch Suggest, Shell, Engine (the frames: Shell, Engine, Suggest); the app says "is not sent ... It is not run in the shell either" where the frames say the line would run in the shell and ask first. Left: whether the design or the app moves is the owner's call.
- Every frame that shows the sidebar has a Preview label next to Crew next to Crew in the sidebar: a status word beside Beta and Planned. Seen in batch 1 (summary-crew-*); family-wide, not changed here.
- t-gate-log counts: Reviews 64 = Passed 51 + Blocked 9 + Overridden 4, and the "Couldn't run" row is a fifth outcome not in the 64. Reads as intended; not changed.

## Not verified

- Nothing was run in the app; text checks are `git show` / `git grep` hits only.
- The overlap scan's numbers on semi-transparent surfaces can be wrong; none of the readings below the line, so none needed the pixel check.

## Unviewed after this batch (125 picture frames, page order; batch 3 starts at the first)

update, update-current, update-notes, update-notes-library, account, acct-settings-signed-out, settings-account-gate-off, acct-settings-signed-in, acct-settings-not-connected, acct-settings-paused, acct-settings-signed-in-windows, acct-settings-loading, acct-settings-error, acct-settings-offline, acct-settings-narrow, acct-connect-workspace, acct-connect-progress, acct-connect-done, acct-signin, acct-signin-checking, acct-signin-wrong-password, acct-signin-invite-required, acct-signin-network, acct-signin-throttled, acct-signin-narrow, acct-signup-invite, acct-signup-details, acct-signup-password, acct-signup-password-weak, acct-signup-password-mismatch, acct-signup-password-network, acct-signup-check, acct-signup-check-failed, acct-signup-too-many, acct-signup-email-code, acct-signup-code-resent, acct-signup-code-network, acct-signup-code-wrong, acct-signup-code-expired, acct-signup-done, acct-2fa-code, acct-2fa-wrong, acct-2fa-closed, acct-2fa-recovery, acct-2fa-recovery-wrong, acct-device-waiting, acct-device-enter-digits, acct-device-check-failed, acct-device-approved, acct-device-denied, acct-device-codes-mismatch, acct-device-digits-locked, acct-device-timeout, acct-device-approve-prompt, acct-device-approve-digits, acct-password-form, acct-password-checking, acct-password-wrong, acct-password-weak, acct-password-mismatch, acct-password-error, acct-password-done, acct-password-too-new, acct-password-other-device, acct-reauth, acct-reauth-checking, acct-reauth-wrong-password, acct-reauth-throttled, acct-reauth-network, acct-reauth-narrow, acct-reauth-before-remove, sync-line, sync-popover, sync-popover-offline, sync-popover-failed, sync-popover-not-connected, sync-popover-sample-later, sync-paused, sync-paused-reason, sync-paused-reason-deletion, sync-paused-reason-protection, sync-paused-reason-keybindings, sync-paused-reason-unknown, sync-conflict, sync-conflict-resolved, sync-first-sync, sync-line-narrow, devices-list, devices-list-windows, devices-waiting-approval, devices-empty, devices-loading, devices-error, devices-narrow, devices-remove-confirm, devices-removed, devices-remove-too-new, signout-confirm, signout-everywhere, acct-reauth-before-signout-everywhere, signout-everywhere-blocked, signout-everywhere-done, acct-reauth-before-delete-account, signout-offline, signout-with-unsynced, signout-syncing, signout-sync-failed, signout-failed, signout-done, signout-other-device-removed, connect-planner, pair-phone, logo-cards, codemode-approval, codemode-approval-script, codemode-approval-several, codemode-approval-script-narrow, codemode-paused, codemode-paused-narrow, codemode-open-run-landed, codemode-open-run-missing, codemode-open-run-missing-narrow, pb-k26-pause-rules, pb-k26-paused, pb-k26-unavailable

Deferred and still on the list: the Devices frames (`devices-*`, edited elsewhere). The literal prefix `device-` does not match them; batch 3 should decide whether they count as deferred.
