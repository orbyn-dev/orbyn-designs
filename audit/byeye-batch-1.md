# By-eye pass, batch 1 of the Engineer frames nobody looked at

Page: `artifacts/engineer-designs.html` on origin/main f67f4fb6 (pass 101). Script: `kit/fix_engineer_byeye_batch1.py` (7 edits in 5 sections, idempotent; second run prints "already applied: nothing to do"). App read only through `git show` / `git grep` on `repo/orbyn-engineering` (HEAD f8ca450e before and after, detached, never moved).

## How the list was built

- Changed sections (every `<section id>` whose bytes differ before and after the commit): claims sweep 2 #419 = 127 Engineer sections; after-the-beta vocabulary #432 = 180 (32 in both).
- Viewed already, taken from the audit notes: #419 longer-text frames (the sweep's replacement text is longer than the old one, 42 here; the note says 44) and its 10-frame sample; #432 its 26 listed frames (19 growth frames, 7 sample, plus the heading crop of review-forge-narrow). Reconstructed #419 shorter-only unviewed = 75 (the note says 73; the 2 extra are kept in the list to be safe), #432 unviewed = 154 (as the note says).
- A frame seen in a later pass counts as viewed. "Later" was read two ways: any section whose `.stage` bytes changed in a commit after #432 (pass 84 to 101, #433 to #451; they were viewed in that pass), and any id named on a "by eye" / "viewed" line of the later audit notes. Only attention-settings is both unviewed in #432 and re-drawn later (pass 86), so it is out.
- The 10 frames of #419's shorter-only sample (acct-reauth-checking, ...) were viewed before #432 re-edited them; #432 did not look at them, so they stay in the unviewed list.
- Union = 207 frames in page order. Skipped: `device-setup-access` (deferred: Devices frames are being edited elsewhere) and `phone` (no `.stage`: text only). Every frame of the first 40 has a picture, so nothing was skipped inside the batch.

## The 40 frames (Light, Dark, Dim; fresh headless Chrome per theme, `tools/frame-pixels.mjs`, from a copy with `<meta charset="utf-8">`, every image opened alone, 1200 px wide at full size; the three tall frames of 1542 to 1650 px were scaled a little by the viewer)

| id | Light | Dark | Dim |
|---|---|---|---|
| editor-default | ok | ok | ok |
| workflow-repo | ok | ok | ok |
| summary-crew-stale | ok | ok | ok |
| runpage-publish-menu | fixed: caption "The result is always included." now "included and locked" (picture says "Included." with a lock). Picture unchanged | same | same |
| runpage-copied | fixed: caption said the same Run page saved sentence twice (first copy removed); "nothing can be posted to the wrong place" now "Orbyn sends nothing and posts nothing to the wrong place". Picture unchanged | same | same |
| s-general | ok | ok | ok |
| snapshot-settings | ok | ok | ok |
| snapshot-settings-excluded | ok | ok | ok |
| snapshot-settings-windows | ok | ok | ok |
| snapshot-settings-narrow | ok | ok | ok |
| snapshot-settings-excluded-narrow | ok | ok | ok |
| acp-status-crew-writer-picker | ok | ok | ok |
| acp-status-crew-writer-picker-narrow | ok | ok | ok |
| acp-status-crew-reviewer-picker | ok | ok | ok |
| acp-status-crew-reviewer-picker-narrow | ok | ok | ok |
| enginehost-keychain-list | ok | ok | ok |
| enginehost-keychain-list-narrow | ok | ok | ok |
| enginehost-keychain-revoke | ok | ok | ok |
| enginehost-signin-cursor | ok | ok | ok |
| enginehost-signin-codex | ok | ok | ok |
| enginehost-signin-antigravity | ok | ok | ok |
| enginehost-keychain-enter | ok | ok | ok |
| enginehost-keychain-saved | fixed: caption "the key reaches no other service" removed (the sweep had taken "only" out of the picture text). Picture unchanged | same | same |
| enginehost-keychain-replace | ok | ok | ok |
| enginehost-keychain-rejected | ok | ok | ok |
| enginehost-keychain-nokey | ok | ok | ok |
| enginehost-keychain-nokey-narrow | ok | ok | ok |
| updateall-confirm | ok | ok | ok |
| updateall-running | ok | ok | ok |
| updateall-partial | ok | ok | ok |
| updateall-offline | ok | ok | ok |
| updateall-none | ok | ok | ok |
| updateall-narrow | fixed: caption said 640 px, the window is drawn at 560 px; now "In a 560 px window the dialog is 360 px wide" (measured 360 in the picture). Picture unchanged | same | same |
| scopes-local | ok | ok | ok |
| s-x-maint-updates | ok | ok | ok |
| s-x-maint-updates-states | ok | ok | ok |
| s-x-maint-updates-notify-edge | ok | ok | ok |
| update-tracks | ok | ok | ok |
| update-tracks-narrow | fixed: caption said 640 px, frame is 560 px; picture said "Tested releases." where the app and the wide frame say "Tested releases. Recommended." (Maintenance.tsx:478); picture and caption changed | same | same |
| t-memory | ok | ok | ok |

Fixed frames were rendered again after the final script run: update-tracks-narrow, the one picture that changed, was viewed again in Light, Dark and Dim (3 images, "Tested releases. Recommended." fits on one line). The other four fixes are caption-only: their `.stage` DOM hash is identical before and after in all three themes (pixel hash identical too, except tiny render noise: runpage-copied differs by at most 3 of 255 levels; updateall-narrow Dark differs only in how far the section tab strip happens to be scrolled).

## Looked at and left as it is (reason)

- `summary-crew-stale` (and its 6 sibling summary-crew-* frames): the card head shows Preview and a second Planned pill, and the caption does not say what Planned marks. The app has no in-thread "Crew summary" card (checked: no such string in `web/`), so the pill reads as "the card is Planned". Family-wide design; not changed here.
- enginehost-keychain-* and enginehost-signin-*: the pill "Behind a setting" is a third status word next to Beta and Planned. The app draws it (`KeyStorage.tsx:74`, tested in `KeyStorage.test.tsx:48`), so it is the app's own word, not a drift. The line "Today Orbyn stores no key." sits beside a Saved row; it reads as "by default, with the setting off". The app does not show that sentence. Left.
- "Never written to a file or a log." (enginehost-keychain-enter, -replace): kept as the app string with a test (`KeyStorage.tsx:105`, `KeyStorage.test.tsx:93`), as claims sweep 2 ruled.
- updateall-running and -partial draw Codex finished before Claude Code while the confirm frame lists Claude Code first ("in list order"). The frame does not say the run follows the list. Left, raise with the owner if the run order matters.
- s-x-maint-updates says an update "downloads in the background and asks to restart" while s-x-maint-updates-states says Notify mode needs Download update. Both are Planned frames and the notify frames were Eng 3's; not changed.
- Absolute words still in captions of this batch (nothing in the pictures): "never"/"nothing"/"only" in the acp-status-crew-* captions (the router refusal is code, `crew/filters.rs`, `tests/unmanaged.rs`, as the caption cites), scopes-local ("Other computers and websites are refused", Beta frame, code decides), s-general ("never sits under the traffic lights", a layout rule), runpage-publish-menu ("Orbyn uploads nothing", "sends nothing to an outside service in the beta"). None was proven or disproven against code here.
- Outside this batch, same wrong "640 px" caption on a 560 px frame: host-picker-narrow, scopes-narrow (batch 2).

## Not verified

- Nothing was run in the app; text checks against the app are `git grep` hits only (`GeneralSection.tsx:135` for the Quit sentence, `Maintenance.tsx:478` for Recommended, `KeyStorage.tsx`).
- The viewed / unviewed split is rebuilt from section diffs and the audit prose; the two notes list some ids only by group, so a frame viewed in a later pass without a stage change may be counted unviewed (the batch then looks at it once more).
- The contrast and overflow scans were not rerun.

## Unviewed after this batch (165 picture frames, page order; batch 2 starts at the first)

t-memory-detail, t-memory-forget, t-memory-states, t-gate, t-gate-log, t-gate-settings, t-diagrams, t-diagrams-new, t-audit-start, t-audit, t-audit-finding, t-inspect, t-inspect-empty, t-phone, snapshot-composer-button, snapshot-draft, snapshot-capturing, snapshot-excluded, x-gate-running, x-gate-passed, x-gate-selected, x-gate-error, x-panel-tabs-more, input-single, input-multiline, input-history, input-history-empty, input-completions-flag, input-completions-loading, input-completions-none, input-paste, english-shell, english-engine, english-proposed, english-undo, english-signedout, english-offline, redact-block, redact-revealed, conn-remote, update, update-current, update-notes, update-notes-library, account, acct-settings-signed-out, settings-account-gate-off, acct-settings-signed-in, acct-settings-not-connected, acct-settings-paused, acct-settings-signed-in-windows, acct-settings-loading, acct-settings-error, acct-settings-offline, acct-settings-narrow, acct-connect-workspace, acct-connect-progress, acct-connect-done, acct-signin, acct-signin-checking, acct-signin-wrong-password, acct-signin-invite-required, acct-signin-network, acct-signin-throttled, acct-signin-narrow, acct-signup-invite, acct-signup-details, acct-signup-password, acct-signup-password-weak, acct-signup-password-mismatch, acct-signup-password-network, acct-signup-check, acct-signup-check-failed, acct-signup-too-many, acct-signup-email-code, acct-signup-code-resent, acct-signup-code-network, acct-signup-code-wrong, acct-signup-code-expired, acct-signup-done, acct-2fa-code, acct-2fa-wrong, acct-2fa-closed, acct-2fa-recovery, acct-2fa-recovery-wrong, acct-device-waiting, acct-device-enter-digits, acct-device-check-failed, acct-device-approved, acct-device-denied, acct-device-codes-mismatch, acct-device-digits-locked, acct-device-timeout, acct-device-approve-prompt, acct-device-approve-digits, acct-password-form, acct-password-checking, acct-password-wrong, acct-password-weak, acct-password-mismatch, acct-password-error, acct-password-done, acct-password-too-new, acct-password-other-device, acct-reauth, acct-reauth-checking, acct-reauth-wrong-password, acct-reauth-throttled, acct-reauth-network, acct-reauth-narrow, acct-reauth-before-remove, sync-line, sync-popover, sync-popover-offline, sync-popover-failed, sync-popover-not-connected, sync-popover-sample-later, sync-paused, sync-paused-reason, sync-paused-reason-deletion, sync-paused-reason-protection, sync-paused-reason-keybindings, sync-paused-reason-unknown, sync-conflict, sync-conflict-resolved, sync-first-sync, sync-line-narrow, devices-list, devices-list-windows, devices-waiting-approval, devices-empty, devices-loading, devices-error, devices-narrow, devices-remove-confirm, devices-removed, devices-remove-too-new, signout-confirm, signout-everywhere, acct-reauth-before-signout-everywhere, signout-everywhere-blocked, signout-everywhere-done, acct-reauth-before-delete-account, signout-offline, signout-with-unsynced, signout-syncing, signout-sync-failed, signout-failed, signout-done, signout-other-device-removed, connect-planner, pair-phone, logo-cards, codemode-approval, codemode-approval-script, codemode-approval-several, codemode-approval-script-narrow, codemode-paused, codemode-paused-narrow, codemode-open-run-landed, codemode-open-run-missing, codemode-open-run-missing-narrow, pb-k26-pause-rules, pb-k26-paused, pb-k26-unavailable

Deferred: device-setup-access (Devices frames are edited elsewhere). Text only, no picture: phone.
