# By-eye pass, batch 3 of the Engineer frames nobody looked at

Page: `artifacts/engineer-designs.html` viewed on origin/main dc30f9e8 (batch 2, #455); origin/main later moved to cdbf39ed (#456, other frames) and the branch was rebased before the push (the script run again). Script: `kit/fix_engineer_byeye_batch3.py` (6 edits in 6 sections, all caption-only; idempotent, second run prints "already applied: nothing to do"). App read only through `git show` / `git grep` on `repo/orbyn-engineering` (HEAD f8ca450e before and after, detached, never moved). Method as in `audit/byeye-batch-2.md`.

## The 40 frames

The next 40 of batch 2's list, in page order (update to acct-signup-done). None starts with device-, devices-, enginehost-, claude-path-, host-claude-, engine-acp-, acp-status-, unmanaged- or cursor-thread-, so nothing in the 40 was deferred. Each frame was rendered in fresh headless Chrome per theme (`tools/frame-pixels.mjs`, from a copy with `<meta charset="utf-8">`, 1200 px wide) and every one of the 120 images was opened alone and read next to its caption.

| id | Light | Dark | Dim |
|---|---|---|---|
| update | ok | ok | ok |
| update-current | ok | ok | ok |
| update-notes | ok | ok | ok |
| update-notes-library | ok | ok | ok |
| account | ok | ok | ok |
| acct-settings-signed-out | ok | ok | ok |
| settings-account-gate-off | ok | ok | ok |
| acct-settings-signed-in | ok | ok | ok |
| acct-settings-not-connected | ok | ok | ok |
| acct-settings-paused | ok | ok | ok |
| acct-settings-signed-in-windows | ok | ok | ok |
| acct-settings-loading | ok | ok | ok |
| acct-settings-error | ok | ok | ok |
| acct-settings-offline | ok | ok | ok |
| acct-settings-narrow | ok | ok | ok |
| acct-connect-workspace | ok | ok | ok |
| acct-connect-progress | ok | ok | ok |
| acct-connect-done | ok | ok | ok |
| acct-signin | ok | ok | ok |
| acct-signin-checking | ok | ok | ok |
| acct-signin-wrong-password | ok | ok | ok |
| acct-signin-invite-required | fixed: caption said the invite note sits "beside Create an account"; the picture and the app (SignInCard.tsx) put it in a note above Sign in, and the link reads "Create an account with an invite". Caption now says that. Picture unchanged | same | same |
| acct-signin-network | fixed: caption quoted "Couldn’t reach Orbyn. Nothing was changed."; picture and app (NETWORK_TEXT) say "Couldn’t reach Orbyn. Check your connection and try again. Nothing was changed." Caption now quotes it in full. Picture unchanged | same | same |
| acct-signin-throttled | ok | ok | ok |
| acct-signin-narrow | ok | ok | ok |
| acct-signup-invite | ok | ok | ok |
| acct-signup-details | ok | ok | ok |
| acct-signup-password | ok | ok | ok |
| acct-signup-password-weak | ok | ok | ok |
| acct-signup-password-mismatch | ok | ok | ok |
| acct-signup-password-network | fixed: caption said the wording is the sign-in one; picture and app (NOT_SENT_TEXT) end "Nothing was sent." Caption now says so. Picture unchanged | same | same |
| acct-signup-check | fixed: caption said the state waits for engine v0.2.0 and that the client must handle proof of work; the app pins engine-v0.2.4 whose device client solves it itself (docs/account.md), unselected while sign-in is off. Caption now says that. Picture unchanged | same | same |
| acct-signup-check-failed | fixed: same stale engine v0.2.0 sentence, now the pinned client (engine-v0.2.4). Picture unchanged | same | same |
| acct-signup-too-many | fixed: same stale engine v0.2.0 sentence (and it named proof of work for a rate limit); now the retry time comes from the pinned client (engine-v0.2.4). Picture unchanged | same | same |
| acct-signup-email-code | ok | ok | ok |
| acct-signup-code-resent | ok | ok | ok |
| acct-signup-code-network | ok | ok | ok |
| acct-signup-code-wrong | ok | ok | ok |
| acct-signup-code-expired | ok | ok | ok |
| acct-signup-done | ok | ok | ok |

## After the last edit

All six edits are caption-only. The `.stage` of each changed section is asserted byte-identical by the script, and the six frames were rendered again in all three themes: stage DOM hash and stage text hash identical to before in every one (18 renders). Pixels are identical for five of the six; acct-signin-invite-required differs by at most 8 of 255 on one channel (the longer caption moves the stage by a sub-pixel; the original page rendered again gives exactly the first pixels, so it is the caption wrap, not the picture). No picture changed, so no picture needed a second look.

## Scans (edited page, the 40 frames, Light / Dark / Dim)

- Contrast, from rendered pixels (`tools/frame-contrast-overlap.mjs` copied to scratch with `color(srgb ...)` parsing added, viewport height 2400): 2404 text rects per theme, 34 skipped as dimmed on purpose, 690 skipped as covered by a dialog scrim (the settings page behind Update everything, Sync your settings, Connecting, Settings connected). Lowest ratio: Light 5.47 (account, "Search or ask"), Dark 5.69, Dim 6.18 (both acct-settings-signed-in, "Delete account…"). Nothing below 4.5 (3 for large text), so no semi-transparent surface needed a pixel re-check.
- Overlap, clip and outside-the-window: same result in all three themes. Overlap flagged 7 frames, all dialogs over the page, viewed by eye: update, update-current, update-notes, update-notes-library (Update everything over the thread), acct-connect-workspace, acct-connect-progress, acct-connect-done (the connect dialogs over Settings › Account). Clip: none. Outside the window: none.
- Proof the overlap scan sees: a text span injected over real content of acct-signin went from 0 findings to 1 ("Sign in | INJECTED OVERLAP TEXT") in Light, Dark and Dim. (On `update` the first run went 16 to 18, same cause.) The scan has no injected proof for clip; its result is a count from the same pass.

## Where the code and a frame differed (fixed above)

- acct-signup-check, -check-failed, -too-many: engine v0.2.0 and "the client must handle it" are stale. `docs/account.md` pins engine-v0.2.4 and says the client solves proof of work and answers `RateLimited { retry_after }`; the real client is "unselected while sign-in is off".
- acct-signin-invite-required, acct-signin-network, acct-signup-password-network: wording against `SignInCard.tsx`, `problem.ts`, `SignUpCard.tsx`.

Checked against the app and left as they are (they match): update frames (Updates.tsx: row kinds, "What’s new", short ids of 7 characters, "Up to date"; "Updates aren’t set up for this build." and "This build has no update channel."), signed-out page (SignedOutPage.tsx), signed-in page and devices note (SignedInPage.tsx, DeviceRows.tsx), connect dialogs (ConnectDialogs.tsx: Combine them default, "Combining settings…", "N settings synced."), sign-in and sign-up cards (messages, 12 characters, 8-character code, 30 minutes, 60 s resend, five wrong codes in `flow.rs`), invite alphabet and lookalikes (`codes.rs`), 400 ms skeleton (`useAfter`), `Frame::Native` for Windows (`chrome.rs`), General settings rows (no Open at launch, no crash reports).

## Looked at and left as it is (reason)

- Account frames carry the Planned pill and "Target design: the account is off in this beta build." The app builds most of these screens behind a gate (docs/account.md: the real client "unselected while sign-in is off"), which the vocabulary rule calls built, hidden (Planned plus "built, hidden"). Not changed here: it touches every acct-* frame and the Devices and sign-out frames, and is the lead's call. Parts that are not built say so with their own Planned pills (Security, passkey, Forgot your password, Delete account, Review changes).
- update frames: the app draws a 28 px Orbyn tile on the app row ("The design draws the tile on the app row only", `Updates.tsx`); the frames draw no tile. Visual detail, not changed.
- acct-settings-loading: the app’s skeleton is a Sync heading with three rows; the frame draws Sync and Security with six rows. Caption "Labels stay and values load" is loose (only group labels stay). Not changed.
- acct-settings-narrow: the picture has no Passkeys row and no Delete account row; the caption does not say they fold away. Not changed.
- acct-settings-error: caption "Red is only for this failure"; the picture also has the red Delete account link (dimmed) and the sidebar "failed" status. Design wording, not changed.
- acct-connect-workspace: the Combine choice says "you can review it" while acct-connect-done says Review changes is Planned. The app text says the same; an app inconsistency.
- acct-signup-password: the app adds "Your password never leaves this device. Orbyn checks it without ever seeing it." under Confirm password; the frame does not draw it. The frame makes no absolute promise; the app string is an absolute one (see below).
- acct-settings-signed-in-windows: the page close button sits 150 px left of its usual place on purpose (`.app.uni.win .split>.r>.ph .acts{margin-right:150px}`) so it clears the window controls.

## Needs lead ruling (absolute words not checked against code)

- acct-signup-code-resent: "the old code no longer works" and "so no one can send codes in a stream". The 60 s wait is a client timer; the old code and any server limit are Engine behaviour not in this repository.
- acct-signup-invite says the invite "is used when the account is created"; acct-signup-email-code says it "is spent only when the code is verified". The two captions disagree and the app repository does not say which is true (Engine). Not changed.
- acct-connect-progress (picture, same text in `ConnectDialogs.tsx`): "Nothing on this computer is deleted." Absolute, app text; no test found that proves it.
- acct-signup-password (app only): "Your password never leaves this device. Orbyn checks it without ever seeing it."
- acct-signin, acct-signin-network: "Engineering works fully without an account" / "stays fully usable"; app text (`AccountCard.tsx`), not tested here.
- acct-signin-throttled, acct-signup-too-many: "in an hour" for the rate window; Engine setting, `docs/account.md` says sixty sign-up starts an hour.

## Not verified

- Nothing was run in the app; text checks are `git show` / `git grep` hits only.
- Engine behaviour (server side: invite spending, old code after resend, sign-in rate window) is not in this repository.

## Unviewed after this batch (85 picture frames, page order; batch 4 starts at the first)

acct-2fa-code, acct-2fa-wrong, acct-2fa-closed, acct-2fa-recovery, acct-2fa-recovery-wrong, acct-device-waiting, acct-device-enter-digits, acct-device-check-failed, acct-device-approved, acct-device-denied, acct-device-codes-mismatch, acct-device-digits-locked, acct-device-timeout, acct-device-approve-prompt, acct-device-approve-digits, acct-password-form, acct-password-checking, acct-password-wrong, acct-password-weak, acct-password-mismatch, acct-password-error, acct-password-done, acct-password-too-new, acct-password-other-device, acct-reauth, acct-reauth-checking, acct-reauth-wrong-password, acct-reauth-throttled, acct-reauth-network, acct-reauth-narrow, acct-reauth-before-remove, sync-line, sync-popover, sync-popover-offline, sync-popover-failed, sync-popover-not-connected, sync-popover-sample-later, sync-paused, sync-paused-reason, sync-paused-reason-deletion, sync-paused-reason-protection, sync-paused-reason-keybindings, sync-paused-reason-unknown, sync-conflict, sync-conflict-resolved, sync-first-sync, sync-line-narrow, devices-list, devices-list-windows, devices-waiting-approval, devices-empty, devices-loading, devices-error, devices-narrow, devices-remove-confirm, devices-removed, devices-remove-too-new, signout-confirm, signout-everywhere, acct-reauth-before-signout-everywhere, signout-everywhere-blocked, signout-everywhere-done, acct-reauth-before-delete-account, signout-offline, signout-with-unsynced, signout-syncing, signout-sync-failed, signout-failed, signout-done, signout-other-device-removed, connect-planner, pair-phone, logo-cards, codemode-approval, codemode-approval-script, codemode-approval-several, codemode-approval-script-narrow, codemode-paused, codemode-paused-narrow, codemode-open-run-landed, codemode-open-run-missing, codemode-open-run-missing-narrow, pb-k26-pause-rules, pb-k26-paused, pb-k26-unavailable

Deferred (other agents edit them) and still on the list: devices-list, devices-list-windows, devices-waiting-approval, devices-empty, devices-loading, devices-error, devices-narrow, devices-remove-confirm, devices-removed, devices-remove-too-new. These are 10 of the 85, so 75 remain for a batch that skips them.
