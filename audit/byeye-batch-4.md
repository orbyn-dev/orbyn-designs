# By-eye pass, batch 4 of the Engineer frames nobody looked at

Page: `artifacts/engineer-designs.html`, viewed and edited on origin/main 290f6038 (batch 3, #457); origin/main then moved to be980720 (#461: devices, provider and Account wording, none of the 40 frames touched) and the branch was rebased with the page taken from main and the script run again (clean, 21 edits). Script: `kit/fix_engineer_byeye_batch4.py` (21 edits in 13 sections: 3 picture edits, in acct-device-waiting, -enter-digits and -codes-mismatch, and 18 caption edits, 3 of them in the first two sections and 15 in the 10 sections that are caption-only; idempotent, second run prints "already applied: nothing to do"; bytes outside the changed sections, section ids, TOC and section count asserted; the `.stage` of each of the 10 caption-only sections asserted byte-identical). App read only through `git show` / `git grep` on `repo/orbyn-engineering` (HEAD ff6578f3 before and after, never moved). Method as in `audit/byeye-batch-3.md`: each frame rendered in fresh headless Chrome per theme (`tools/frame-pixels.mjs`, from a copy with `<meta charset="utf-8">`, 1200 px wide), every one of the 120 images opened alone and read next to its caption.

## The 40 frames

The next 40 of batch 3's list, in page order (acct-2fa-code to sync-paused-reason-deletion), skipping the ids other agents edit. None of the 40 starts with device-, devices-, enginehost-, claude-path-, host-claude-, engine-acp-, acp-status-, unmanaged-, cursor-thread- or snapshot-, so none had to be skipped inside the range; the ten devices-* frames that sit later in the list stay deferred (below). No frame in the batch starts with notes-, planner- or studio-.

| id | Light | Dark | Dim |
|---|---|---|---|
| acct-2fa-code | ok | ok | ok |
| acct-2fa-wrong | ok | ok | ok |
| acct-2fa-closed | ok | ok | ok |
| acct-2fa-recovery | ok | ok | ok |
| acct-2fa-recovery-wrong | ok | ok | ok |
| acct-device-waiting | fixed: the picture counted down ("expires in 9:32") and the caption said the screen says how long is left; the app (ApprovalCard.tsx: "never a time left: the Engine does not expose one") says "this request expires after ten minutes". Picture and caption now say that. The caption also offered a two-factor recovery code as a way round the wait; in the app a two-factor code is asked before the approval, not instead of it (flow.rs second_factor: "a new device is still sent to a trusted one"). Caption now says that | same | same |
| acct-device-enter-digits | fixed: picture "This request expires in 8:15" and caption "The remaining time shows" now say "This request expires after ten minutes." (ApprovalCard.tsx) | same | same |
| acct-device-check-failed | ok | ok | ok |
| acct-device-approved | ok | ok | ok |
| acct-device-denied | ok | ok | ok |
| acct-device-codes-mismatch | fixed: picture "This request expires in 7:40" now "This request expires after ten minutes." (ApprovalCard.tsx). Caption unchanged | same | same |
| acct-device-digits-locked | ok | ok | ok |
| acct-device-timeout | ok | ok | ok |
| acct-device-approve-prompt | fixed (caption): Allow first asks for the password (ApprovalRequests.tsx, Confirm it’s you with action approve_device), and the caption did not say so; the one-hour trust rule is stated as behaviour but the Engine has no such rule yet (docs/account.md), so it now says Planned. Picture unchanged | same | same |
| acct-device-approve-digits | fixed (caption): the trusted-device dialog shows a time left only when the Engine gives one, otherwise "This request expires after ten minutes." (DigitsDialog). Picture unchanged | same | same |
| acct-password-form | softened (Planned, no UI in web/src): "stays signed in ... are asked to sign in again" is now "is meant to stay ... meant to be asked" | same | same |
| acct-password-checking | ok | ok | ok |
| acct-password-wrong | ok | ok | ok |
| acct-password-weak | ok | ok | ok |
| acct-password-mismatch | ok | ok | ok |
| acct-password-error | ok | ok | ok |
| acct-password-done | softened (Planned, no UI): "The owner is also emailed" is now "is meant to be emailed too" | same | same |
| acct-password-too-new | softened (Planned, no UI): "can’t change the password" and "is exempt" are now "is meant not to be able to" and "is meant to be exempt" | same | same |
| acct-password-other-device | softened (Planned, no UI): "are signed out" and "No sign-in is attempted" now say "meant to" | same | same |
| acct-reauth | fixed (caption): "exactly these actions" omitted two the app asks before (AccountConfirmAction: approve_device and connect_settings) and one device is also named for allowing a device. Caption now lists removing a device, signing out everywhere, allowing a new device, connecting settings, and the Planned ones. Picture unchanged | same | same |
| acct-reauth-checking | ok | ok | ok |
| acct-reauth-wrong-password | ok | ok | ok |
| acct-reauth-throttled | ok | ok | ok |
| acct-reauth-network | ok | ok | ok |
| acct-reauth-narrow | ok | ok | ok |
| acct-reauth-before-remove | ok | ok | ok |
| sync-line | fixed (caption): the legend row "Review changes" is not in the app (no conflict state; ConnectDialogs.tsx leaves Review changes out), so the caption now says Planned. Picture unchanged | same | same |
| sync-popover | ok | ok | ok |
| sync-popover-offline | ok | ok | ok |
| sync-popover-failed | ok | ok | ok |
| sync-popover-not-connected | ok | ok | ok |
| sync-popover-sample-later | softened (Planned, no UI): "never appear as rows in a real state" is now "are not meant to appear", and "never sync" for trust data and execution profiles is now "do not sync by default" (the app’s docs/crew.md D5 says the Crew ledger never syncs by default). Picture unchanged | same | same |
| sync-paused | fixed (caption): "Pausing survives a restart" is not what the code does: the pause is a flag in memory (account::flow `paused`, set false when a sign-in is established), nothing stores it. Caption now says so and keeps the survive-a-restart as design intent. Picture unchanged | same | same |
| sync-paused-reason | ok | ok | ok |
| sync-paused-reason-deletion | ok | ok | ok |

## Deferred (other agents edit them)

In the unviewed list but not in these 40: devices-list, devices-list-windows, devices-waiting-approval, devices-empty, devices-loading, devices-error, devices-narrow, devices-remove-confirm, devices-removed, devices-remove-too-new (10 frames, all devices-*).

## Held, report only

None: no notes-*, planner-* or studio-* frame is in the unviewed list.

## After the last edit

All 13 sections were rendered again in all three themes. The three changed pictures (acct-device-waiting, acct-device-enter-digits, acct-device-codes-mismatch) were opened again in Light, Dark and Dim (9 images): the new wait line fits, nothing moved, red failure text and the six boxes unchanged. On the whole page (1595 frames) only 7 stages differ from before in any theme: the 3 above (dom, text and pixels) and acct-device-approve-prompt, acct-device-approve-digits, acct-password-done and acct-reauth (pixels only: dom and text hashes identical; the longer caption moves the stage by a sub-pixel, largest channel difference 2 to 14 of 255 in Light, in the dialog shadow and scrim). No other frame changed.

## Scans (edited page, the 40 frames, Light / Dark / Dim)

- Contrast, from rendered pixels (`tools/frame-contrast-overlap.mjs` copied to scratch with `color(srgb ...)` parsing added, viewport height 2400): 1882 text rects per theme, 40 skipped as dimmed on purpose, 708 skipped as covered by a dialog scrim or popover. Lowest ratio: Light 5.47 (acct-2fa-code, "Search or ask"), Dark 5.69 and Dim 6.18 (acct-2fa-wrong, the red "That code isn’t right" line). Nothing below 4.5 (3 for large text), so no semi-transparent surface needed a pixel re-check.
- Overlap, clip and outside-the-window: the same result in all three themes. Overlap flagged 11 frames, all a dialog or popover over the page behind it, each viewed by eye: acct-reauth-wrong-password, -throttled, -network, -narrow, -before-remove (Confirm it’s you over Settings or Devices); sync-popover, -offline, -failed, sync-popover-sample-later, sync-paused, sync-paused-reason-deletion (the popover over the sidebar thread list). Clip: none. Outside the window: none.
- Proof the scan sees: a text span injected over real content of acct-2fa-code went from 0 findings to 1 ("Sign in · two-factor | INJECTED OVERLAP TEXT") in Light, Dark and Dim. For clip, a box with hidden overflow and a wider child was added inside the first frame and the same overflow test found it (true in all three themes); that proof reruns the scan’s own condition, not the whole scan.

## Where the code and a frame differed (fixed above)

- acct-device-waiting, acct-device-enter-digits, acct-device-codes-mismatch: the new device never shows a time left (ApprovalCard.tsx says the Engine does not expose one); it reads "This request expires after ten minutes."
- acct-device-waiting: a two-factor recovery code is not a way round the approval: the app asks the code first and still sends a new device to a trusted one (`flow.rs` `second_factor`).
- acct-device-approve-prompt: Allow asks for the password first (`ApprovalRequests.tsx`, action `approve_device`); the trust-age rule is Planned (docs/account.md).
- acct-device-approve-digits: time left only when the Engine gives one (`DigitsDialog`).
- acct-reauth: the app also asks before allowing a new device and before connecting settings (`AccountConfirmAction`).
- sync-line: Review changes is not built. sync-paused: the pause is kept in memory only.

Absolute words softened to design intent (Planned frames with no UI in web/src to check, lead ruling): acct-password-form, acct-password-done, acct-password-too-new, acct-password-other-device, sync-popover-sample-later (the last also corrected to "by default" against docs/crew.md D5).

## Checked against the app and left as they are (they match)

Sign-in two-factor card (TwoFactorCard.tsx: "Enter your two-factor code", 6-digit, "Codes change every 30 seconds. N tries left.", "Sign-in closed", Start again, recovery field and wording, digits only, ignores case, hyphen and spaces); five wrong codes (`flow.rs`, `SECOND_FACTOR_TRIES`, test `five_wrong_second_factor_codes_close_the_sign_in`); new-device cards (waiting, "Type the digits from your other device", "Those digits don’t match." with tries left, "Couldn’t check this request.", "Approved / Signing you in…", "Denied or cancelled.", "Too many tries. This request is closed.", "This request expired", all in ApprovalCard.tsx; six boxes behaviour in DigitBoxes.tsx); trusted-device dialog "New sign-in" with Device, Where, When (ApprovalRequests.tsx); Confirm it’s you texts, "Checking…", wrong-password, throttled, network and "This confirms removing this device." (ConfirmItsYou.tsx, DevicesPage.tsx); sync status words and popovers (SyncLine.tsx, syncCopy.ts, pauseCopy.ts: Synced, Syncing…, Offline · N waiting, Paused, Couldn’t sync, Not connected, Resume sync off while deletion is scheduled, no Resume for protection or keybindings, Try again for an unknown reason); the 599 px narrow rule for the Settings list (settingsDesign.css).

## Looked at and left as it is (reason)

- All 2FA, password, reauth and sync-paused frames carry the Planned pill and "Target design: the account is off in this beta build", while the app builds the sign-in two-factor card, the device approval cards, Confirm it’s you and the sync line behind the gate (docs/account.md: "unselected while sign-in is off"). The vocabulary rule calls that built, hidden (Planned plus "built, hidden"). Not changed here: as in batch 3 it touches every acct-* frame and is the lead’s call.
- sync-popover: the picture says "Your settings sync to your other signed-in computers." The app says "Your settings are the same on every signed-in computer." Wording only; no behaviour differs. sync-popover-failed: the app adds "Nothing was lost;" before "it is kept here". Wording only.
- acct-reauth-throttled: the picture keeps the password typed; the app clears it after a throttled answer (ConfirmItsYou.tsx). Detail of one field, caption silent.
- acct-reauth-network: the page behind the dialog shows "Offline · 3 changes waiting" with Sign out still on. In the app that is the sync status, not the stale read that turns the buttons off (AccountSection.tsx), so it can happen; the caption’s "a device with no network does not get this far" means the account read failing.
- acct-2fa-recovery-wrong: the app’s text ends "or use a code you haven’t used", which hints at used codes; the caption says it does not say whether this one was used before, which stays true.
- acct-device-waiting, acct-device-enter-digits: the Continue button and Cancel match the app; the waiting card in the app also has no recovery-code link (caption now says so).
- sync-paused-reason: the app’s "Open keybindings" is a button; the picture draws a link. Visual detail.
- acct-password-done and acct-reauth backdrops show device dates (Sep 2026 "6 weeks ago"): fixed sample data of the frame set, not today’s date.

## Needs lead ruling (absolute words not checked against code; frame has UI in web/src, or the claim is Engine behaviour)

- acct-2fa-recovery: "Ten are made when two-factor is set up, each works once and is shown once" (Engine and orbyn.dev; the app only says "Each code works once"), and "After signing in with one, Orbyn says how many are left" (no UI or string for it in web/src).
- acct-2fa-recovery, acct-2fa-recovery-wrong: the alphabet "A–Z and 2–7" (base32) is the Engine’s; the app strips and uppercases any letters (codes.ts).
- acct-device-waiting, acct-device-approve-prompt: "approval needs someone at both devices, there is no skip" is enforced by the Engine (only the right digits sign in); the app’s part (an allowed request never finishes by itself) is in ApprovalCard.tsx but has no test run here.
- acct-device-digits-locked, acct-device-codes-mismatch: "The number of tries left is the Engine’s" and "the trusted device is not told which digits were typed" (Engine).
- sync-paused-reason, sync-paused-reason-deletion: "the Engine refuses to resume until the deletion period ends" (Engine; the app only turns Resume sync off).
- acct-reauth-throttled: "in an hour" (Engine rate window; carried from batch 3).

## Not verified

- Nothing was run in the app; text checks are `git show` / `git grep` hits only.
- Engine behaviour (digits tries, approval expiry, recovery codes, deletion refusal) is not in this repository.

## Unviewed after this batch (45 picture frames, page order; batch 5 starts at the first not deferred)

sync-paused-reason-protection, sync-paused-reason-keybindings, sync-paused-reason-unknown, sync-conflict, sync-conflict-resolved, sync-first-sync, sync-line-narrow, devices-list, devices-list-windows, devices-waiting-approval, devices-empty, devices-loading, devices-error, devices-narrow, devices-remove-confirm, devices-removed, devices-remove-too-new, signout-confirm, signout-everywhere, acct-reauth-before-signout-everywhere, signout-everywhere-blocked, signout-everywhere-done, acct-reauth-before-delete-account, signout-offline, signout-with-unsynced, signout-syncing, signout-sync-failed, signout-failed, signout-done, signout-other-device-removed, connect-planner, pair-phone, logo-cards, codemode-approval, codemode-approval-script, codemode-approval-several, codemode-approval-script-narrow, codemode-paused, codemode-paused-narrow, codemode-open-run-landed, codemode-open-run-missing, codemode-open-run-missing-narrow, pb-k26-pause-rules, pb-k26-paused, pb-k26-unavailable

Deferred (other agents edit them) and still on the list: devices-list, devices-list-windows, devices-waiting-approval, devices-empty, devices-loading, devices-error, devices-narrow, devices-remove-confirm, devices-removed, devices-remove-too-new. These are 10 of the 45, so 35 remain for a batch that skips them.
