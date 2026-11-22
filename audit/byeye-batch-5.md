# By-eye pass, batch 5 (the last) of the Engineer frames nobody looked at

Page: `artifacts/engineer-designs.html`, viewed and edited on origin/main 0493b446 (#463). Script: `kit/fix_engineer_byeye_batch5.py` (11 edits in 10 sections: 5 picture edits in 5 sections, 6 caption or label edits in 5 sections; idempotent, second run prints "already applied: nothing to do"; bytes outside the changed sections, section ids, TOC and section count asserted; the `.stage` of each of the 5 caption-only sections asserted byte-identical). App read only through `git show` on `repo/orbyn-engineering` (origin/main ed39fede9; HEAD never moved, nothing checked out, no pull). Method as in `audit/byeye-batch-4.md`: each frame rendered in fresh headless Chrome per theme (`tools/frame-pixels.mjs`, from a copy with `<meta charset="utf-8">`, 1200 px wide), every one of the 105 images opened alone and read next to its caption.

## The 35 frames

The 45 frames left unviewed after batch 4 (sync-paused-reason-protection to pb-k26-unavailable), minus the 10 devices-* frames that stay deferred. None of the 35 starts with device-, enginehost-, claude-path-, host-claude- or snapshot-. No frame in the batch starts with notes-, planner- or studio-.

| id | Light | Dark | Dim |
|---|---|---|---|
| sync-paused-reason-protection | ok | ok | ok |
| sync-paused-reason-keybindings | ok | ok | ok |
| sync-paused-reason-unknown | ok | ok | ok |
| sync-conflict | softened (Planned, no UI in web/src): "A conflict is shown only when" is now "is meant to be shown only when" | same | same |
| sync-conflict-resolved | softened (Planned, no UI): "Undo puts the other value back" is now "is meant to put" | same | same |
| sync-first-sync | ok | ok | ok |
| sync-line-narrow | ok | ok | ok |
| signout-confirm | ok | ok | ok |
| signout-everywhere | fixed (picture): the primary button was drawn dark; the app draws it `tone="danger"` (SignOutDialogs.tsx), red like signout-confirm. Now red | same | same |
| acct-reauth-before-signout-everywhere | ok | ok | ok |
| signout-everywhere-blocked | fixed (picture and caption): the row's button was drawn dimmed (off) while the caption says pressing it shows the dialog; the app only disables it when the account read is stale (SignedInPage.tsx `disabled={stale}`), so it is pressable. Button no longer dimmed; caption "The row is off and says why" now "The row says why, stays pressable as in the app" | same | same |
| signout-everywhere-done | ok | ok | ok |
| acct-reauth-before-delete-account | ok | ok | ok |
| signout-offline | fixed (picture): Sign out drawn dark, the app draws it danger (red) | same | same |
| signout-with-unsynced | fixed (picture): same, Sign out red | same | same |
| signout-syncing | ok (wording differs from the app, see below) | ok | ok |
| signout-sync-failed | fixed (picture): "Sign out, keep changes" drawn dark, the app draws it danger (red) | same | same |
| signout-failed | ok (title differs from the app, see below) | ok | ok |
| signout-done | ok | ok | ok |
| signout-other-device-removed | ok (wording differs from the app, see below) | ok | ok |
| connect-planner | ok | ok | ok |
| pair-phone | softened (Planned, preview-only sample in web/src, controls disabled): "both screens show the same six digits before anything is trusted" is now "are meant to show" | same | same |
| logo-cards | fixed (label): the frame carried Planned, but the app builds exactly this (AboutSection.tsx `LogoTile size={40}`, Updates.tsx `LogoTile size={28}` and `Logo size={16}`) and its sibling logo-settings-about has no Planned label. Now Beta. Picture unchanged | same | same |
| codemode-approval | ok | ok | ok |
| codemode-approval-script | ok | ok | ok |
| codemode-approval-several | ok | ok | ok |
| codemode-approval-script-narrow | ok | ok | ok |
| codemode-paused | ok | ok | ok |
| codemode-paused-narrow | fixed (caption): said the waiting line wraps under the call number; at this width the picture shows it on the call's line. Now "still fits beside the call number at this width". Picture unchanged | same | same |
| codemode-open-run-landed | ok | ok | ok |
| codemode-open-run-missing | ok | ok | ok |
| codemode-open-run-missing-narrow | ok | ok | ok |
| pb-k26-pause-rules | ok (see "needs lead ruling") | ok | ok |
| pb-k26-paused | ok (see "needs lead ruling") | ok | ok |
| pb-k26-unavailable | ok | ok | ok |

## Deferred (other agents edit them)

devices-list, devices-list-windows, devices-waiting-approval, devices-empty, devices-loading, devices-error, devices-narrow, devices-remove-confirm, devices-removed, devices-remove-too-new (10 frames, as in batch 4). The page range also holds devices-rename and devices-this-device-detail; they were not in batch 4's unviewed list, so they are not counted here.

## Held, report only

None: no notes-*, planner-* or studio-* frame was in the 45.

## After the last edit

All 10 changed sections were rendered again in Light, Dark and Dim. The 5 changed pictures (signout-everywhere, signout-offline, signout-with-unsynced, signout-sync-failed, signout-everywhere-blocked) were opened again, 15 images, each alone: the red buttons fit their labels, nothing moved, the blocked row's button reads as a normal ghost button. On the whole page (1595 frames, before and after, three themes) only 7 stages differ in any theme: the 5 pictures above (dom, text-neutral, pixels) and sync-conflict-resolved and codemode-paused-narrow (pixels only: dom and text identical; the longer or shorter caption moves the stage by a sub-pixel). No other frame changed, including the other three edited sections (sync-conflict, pair-phone, logo-cards).

## Scans (edited page, the 35 frames, Light / Dark / Dim)

- Contrast, from rendered pixels (`tools/frame-contrast-overlap.mjs` copied to scratch with `color(srgb ...)` parsing added, viewport height 2400): 1743 text rects per theme, 49 skipped as dimmed on purpose, 1127 skipped as covered by a dialog scrim or popover. Lowest ratio: Light 5.04, Dark 4.83, Dim 5.08, all signout-confirm "Sign out" (white on the red button; the ratio is measured against the median of the pixels behind each rect). Nothing below 4.5 (3 for large text), so no semi-transparent surface needed a further pixel check.
- Overlap, clip and outside-the-window: the same result in all three themes. Overlap flagged 14 frames, all a dialog or popover over the page behind it, each viewed by eye (sync-paused-reason-keybindings and -unknown: the popover over the last sidebar row; sync-conflict, sync-line-narrow, the signout-* and two reauth frames: dialog or popover over the page). Clip: 7 frames (the codemode ones with a script excerpt), each the 3 px bottom of `.cm-sb.cm-cap`, the excerpt box that is cut at 104 px with a fade on purpose (codemode.css); the faded fifth line is what the pictures show. Outside the window: none.
- Proof the scan sees: a text span injected over real content of sync-paused-reason-protection went from 0 findings to 2 in Light, Dark and Dim ("Fix login redirect | INJECTED OVERLAP TEXT", "fix/login | INJECTED OVERLAP TEXT"). The clip test found 7 real clipped boxes per theme (above), so it sees clipping; no injected clip or outside-the-window proof was run in this batch.

## Where the code and a frame differed (fixed above)

- signout-everywhere, signout-offline, signout-with-unsynced, signout-sync-failed: the dialog's destructive button is `tone="danger"` in the app (SignOutDialogs.tsx); the pictures drew it dark.
- signout-everywhere-blocked: the app leaves the row's button enabled while deletion is scheduled (only a stale account read disables it) and the dialog explains.
- logo-cards: built and visible in the app (About update card, update pill, dialog row), so not Planned.

## Checked against the app and left as they are (they match)

Sign-out dialogs (SignOutDialogs.tsx: "Sign out of this computer?", Stays on this computer / Stops lists, "Sign out while offline?", "Sign out with N changes not synced?", keep or discard choice with Keep as the default, "Sync now, then sign out" only when online with changes waiting, "Syncing your changes before signing out…", 15 s wait (SYNC_WAIT_MS), "Couldn't finish syncing. Your changes are kept on this computer and sync the next time you sign in.", "Sign out, keep changes", "Couldn't finish signing out. Check this computer's account page.", "Sign out everywhere?", "Settings sync on all 5 devices", "Deletion is scheduled."); the messages after sign-out and sign-out everywhere (SignedInSection.tsx); "You were signed out" with Not now and Sign in again (AccountSection.tsx); sync pause reasons (pauseCopy.ts: protection, keybindings file, unknown with Try again; SignedInPage and SyncLine: Open keybindings); Code Mode approval card (Approval.tsx: From row "A Code Mode script · call N", Open the run, "That run is not in this thread's transcript.", "Calls so far", "Always allow covers X, not this script."; ScriptBox.tsx: five-line excerpt, "Show all N lines", "Hide script", sha256 header, 64 KiB; codemode.css: excerpt 104 px, open box 260 px, horizontal scroll inside the box); 8 calls in flight and the 40 s slice (orbyn-code-sandbox `in_flight: 8`, docs/code-mode.md); logo sizes 40, 28 and 16; pb-k26 "Needs the desktop app" and "Keep the computer awake during runs" (settingsSearch.ts has Activity profile, both intervals, keep awake and Check providers for updates).

## Looked at and left as it is (reason)

- All sync and sign-out frames carry the Planned pill and "Target design: the account is off in this beta build", while the app builds the sign-out dialogs, the sync line and its pause popovers behind the gate. The vocabulary rule calls that built, hidden (Planned plus "built, hidden"). Not changed here, as in batches 3 and 4: it touches every acct-*, sync-* and signout-* frame and is the lead's call. The sync-conflict frames are different: no conflict state exists in the app (batch 4, sync-line), so Planned is right there.
- signout-syncing: the app's dialog keeps the title "Sign out with N changes not synced?" and shows only the spinner line; the picture titles it "Signing out" and adds "Your settings changes are going to your other devices. This takes a moment." Wording and title only; behaviour (wait, Cancel, no progress) matches.
- signout-failed: the picture titles the dialog "Sign out"; the app keeps the dialog's title ("Sign out of this computer?" or the changes-not-synced one). Wording only.
- signout-other-device-removed: the app's note also says Orbyn cleared this device's keys and sync copy; the picture's note leaves that out. Wording only.
- signout-everywhere-blocked: the picture draws the second paragraph in an info box; the app draws it as a plain paragraph. Visual detail.
- connect-planner: the app also says "Disconnecting removes Engineering from those lists; the tasks it added stay." and shows a Sample data notice; it says "sees only the lists you pick". The picture leaves these out. Wording only; it is a preview-only screen (flag `__ORBYN_PREVIEWS__`, every control disabled).
- pair-phone: the picture highlights Labs in the nav under the title "Remote access"; the app's preview frame has a Remote access row of its own. The real Settings list has no Remote access row, so the picture's choice stays.
- sync-line-narrow: the popover says "Your settings sync to your other signed-in computers." (the app: "Your settings are the same on every signed-in computer"), as noted in batch 4 for sync-popover. Wording only.
- codemode-approval-script-narrow: the caption says lines that do not fit scroll sideways; every line of the sample script fits at 640 px, so the picture does not show it. The CSS does it (overflow-x: auto).
- pb-k26-pause-rules, pb-k26-paused, pb-k26-unavailable: the pause rules, "Paused now" row mark and top banner are not in the app (no hit for pause rules, battery, low-power or screen lock in web/src or crates). The caption says so itself ("The pause rules are not in the app", Engineering 1 builds it this sprint) and the pill says Beta, meaning in the beta scope; left as drawn.

## Needs lead ruling (absolute words not checked against code; frame has UI in web/src, or the claim is Engine behaviour, or the frame is Beta)

- signout-confirm: "The default button is Cancel." The sign-out dialogs do not ask for it (SignOutDialogs.tsx never passes `cancelFocus`; Dialog.tsx focuses a `data-dialog-focus` element only when one is set). With no choice shown Cancel is the first button, so it takes focus by the browser's rule; in the unsynced dialogs the first radio does. signout-everywhere says the same.
- signout-everywhere, acct-reauth-before-signout-everywhere, signout-everywhere-blocked: "that confirmation covers this one action and is used up by its first use", "A device that is still waiting for approval can't use it", "the server refuses Sign out everywhere", "No date is shown: the account view carries none" (the view type has `deletion_scheduled` only, which does match). The first three are Engine behaviour.
- signout-other-device-removed: "answers ... with the same 401" is Engine behaviour.
- signout-confirm, signout-offline, signout-with-unsynced, signout-sync-failed: "Nothing is dropped unless the person chooses Discard", "Nothing is discarded": the app only sends discard when the radio shows Discard and waiting changes exist (`finish(waiting > 0 && discard)`), but no test was run here.
- pair-phone: "before anything is trusted" (softened above) is Engine behaviour in a preview-only screen.
- codemode-* (Beta, built): "never for an approval with no via", "nothing is written", "the card's buttons, decision and rules never read via", "no error, no toast, nothing moves" (Open the run); read from Approval.tsx where they hold in the code read here, no test run.
- pb-k26-pause-rules, pb-k26-paused (Beta, code absent): "any one that applies pauses the work", "Running threads keep running", "Nothing is stopped for good". The caption states these are not built.

## Not verified

- Nothing was run in the app; text checks are `git show` / `git grep` hits only.
- Engine behaviour (confirmation use, 401 answers, deletion refusal, sync merge) is not in this repository.
- Focus behaviour of the sign-out dialogs was read, not run.

## Unviewed after this batch

- The 10 deferred devices-* frames above.
- The 18 panel-crop device frames from pass 103 (the list "End-of-sprint low-priority by-eye list" in `audit/queue-2026-11-22.md`): not looked at. That file is not on origin/main or in any local clone or worktree, so the 18 ids could not be taken from it; pass 103 (`audit/pass-103-devices-1212-1215.md`) names 26 changed or added device-* frames from which they come, viewed there as three themes side by side. Budget went to the 35 frames above and the scans.

Unviewed picture frames after batch 5: 10 (devices-*) plus the 18 panel crops = 28; every other frame in the batch 4 list has now been viewed.
