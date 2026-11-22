# By-eye pass, batch 6 (the last) of the Engineer Devices frames

Page: `artifacts/engineer-designs.html`, viewed and edited on origin/main 67015947 (#464), rebased onto c30295ee (#466) with no change to any of the 35 frames upstream (script re-run on the new HTML: same 21 edits). Script: `kit/fix_engineer_byeye_batch6.py` (21 edits in 14 sections: 4 picture sections, 10 caption-only sections; idempotent, a second run prints "already applied: nothing to do" and leaves the file byte-identical; asserts counts, bytes outside the changed sections, section ids, TOC and section count; the `.stage` of every caption-only section asserted byte-identical). App read only through `git show origin/main:<path>` on `repo/orbyn-engineering` (HEAD never moved, nothing checked out, no pull). Method as in `audit/byeye-batch-5.md`: every frame rendered in fresh headless Chrome per theme (`tools/frame-pixels.mjs`, from a copy with `<meta charset="utf-8">` as its first line, 1200 px wide), the whole frame (stage: sidebar, thread, panel or page) opened as one image per theme, never side by side, 105 images before the edits and 12 after.

## The 35 frames

(A) devices-list to devices-remove-too-new (10), devices-rename, devices-this-device-detail (2). (B) the 18 pass-103 frames: device-tools-appearance, -text, -accessibility, -accessibility-no-screen, -location, -permissions, -push, -push-android, -platforms, -unavailable, device-input-touch, -input-text, device-agent-driving, device-agent-tools (the id of the task's "device-tools"), device-frozen, -crashed, -frozen-numbers, -crashed-numbers. Plus the five device-agent-permission* frames (caption line only, all five also viewed). Verdict is the same in Light, Dark and Dim for every frame (no theme-only defect found); the Dark and Dim columns repeat it.

| id | Light | Dark | Dim |
|---|---|---|---|
| devices-list | ok | same | same |
| devices-list-windows | fixed (caption): said the controls are drawn in the system bar later, while the picture draws the Planned web-bar controls; caption now says that is what the picture shows | same | same |
| devices-waiting-approval | ok | same | same |
| devices-empty | ok | same | same |
| devices-loading | fixed (picture): drew three rows with an icon square; DevicesPage.tsx draws two placeholder rows, each a 60% bar over a 35% bar (account.css) | same | same |
| devices-error | fixed (picture and caption): the failure was a red-bordered card; the app draws a plain row (red Failure line, "Orbyn didn't answer.", Try again); the rows kept their Device menus (the app passes no onRemove while failed); this device line said "Couldn't sync" (deviceLine adds nothing unless the last sync finished). Caption "its buttons inactive" now "the Device menus gone" | same | same |
| devices-narrow | fixed (caption): said the platform and trust age wrap under the name and the tags sit on their own line; the picture (and account.css, no narrow rule) keeps the tags at the right of the row and wraps the trust line inside its column | same | same |
| devices-remove-confirm | ok | same | same |
| devices-removed | fixed (picture): the message drew a check icon; the app's .ac-done is plain text | same | same |
| devices-remove-too-new | ok (Planned, no UI in web/src) | same | same |
| devices-rename | ok (Planned) | same | same |
| devices-this-device-detail | ok (Planned) | same | same |
| device-tools-appearance | ok | same | same |
| device-tools-text | softened (Planned): "re-lays out at once" is now "is meant to re-lay out at once" | same | same |
| device-tools-accessibility | ok | same | same |
| device-tools-accessibility-no-screen | ok (Planned, not built) | same | same |
| device-tools-location | softened (Planned): "real location is never used" is now "is not meant to be used" | same | same |
| device-tools-permissions | fixed (picture): the thread said Waiting for you (count 2, amber dots) with no request in it; now the running thread of every sibling drawer frame | same | same |
| device-tools-push | ok | same | same |
| device-tools-push-android | ok | same | same |
| device-tools-platforms | ok | same | same |
| device-tools-unavailable | softened (Planned): "Orbyn's own appearance is never touched" (only a code comment backs it) is now "the drawer is not meant to touch" | same | same |
| device-input-touch | ok | same | same |
| device-input-text | ok | same | same |
| device-agent-driving | ok | same | same |
| device-agent-tools | ok | same | same |
| device-frozen | ok | same | same |
| device-crashed | ok | same | same |
| device-frozen-numbers | ok | same | same |
| device-crashed-numbers | ok | same | same |
| device-agent-permission | caption line added (lead ruling) | same | same |
| device-agent-permission-lead | caption line added; "the same chip and revoke" now says Revoke is not in the app yet (the chip only opens the Devices tab) | same | same |
| device-agent-permission-granted | caption line added | same | same |
| device-agent-permission-revoked | caption line added; "choosing Revoke on the chip, takes effect at once" now notes the app's chip has no Revoke yet and "is meant to take effect" | same | same |
| device-agent-off | caption line added | same | same |

## Fixes

- devices-loading, devices-error, devices-removed, device-tools-permissions: pictures, see the table.
- devices-list-windows, devices-error, devices-narrow: captions, see the table.
- Planned frames, absolute words softened to "is meant to" (lead ruling): device-tools-text, device-tools-location, device-tools-unavailable, device-agent-permission-revoked.
- Lead ruling: the line "Production today: three buttons disabled with a Planned pill." added to the end of the caption of device-agent-permission, -lead, -granted, -revoked and -off (AgentPermissionCard `planned` draws a Planned pill and disables Deny, Allow once and Allow for this thread).

## Checked against the app and left as they are (they match)

DevicesPage.tsx and DeviceRows.tsx (title, sub line, "This device" and app tags, one Device menu with Remove on other devices, "Remove {name}?" dialog and its Cancel / Remove device buttons, "{name} was removed. It was signed out and stopped syncing.", "This is the only device signed in...", the all-data note, the Windows note, 400 ms skeleton delay, waiting-approval row with Review and Don't allow, `Trusted since {date} · {age}` and "Synced now" only on this device); the tools drawer (ToolsContent.tsx, DeviceTools.tsx, DeviceToolsPlatforms.tsx: six tabs, Not verified line, row labels and small lines, Default = step 3 of 12, "asked once", Android push row, platform table, the Planned note text); DeviceView.tsx (tap slop 2%, Power off without a confirmation, Type text field and Send, Return sends); frozen and crashed overlay words and the restart labels; AgentDevice.tsx card, chip tooltip and the Planned state.

## Needs lead ruling

- All devices-* frames (A) carry the Planned pill and "Target design: the account is off in this beta build", while DevicesPage, DeviceRows and the dialogs are built behind the account gate. By the vocabulary rule that is Planned with the caption "built, hidden". Not changed here, as in batches 3 to 5: it touches every acct-*, sync-*, signout-* and devices-* frame. The rows that are not built at all stay Planned: "Too new for some actions", rename, this-device page.
- The five device-agent-permission* captions say production answers nothing, so "no request, chip or driving agent can appear", and now also say production draws three disabled buttons with a Planned pill. Those two sentences pull in different directions (a card exists only if a request exists). Left as ruled; the lead may want the first sentence trimmed.
- The Android push caption says the push test goes through the iOS Simulator's own tool; no code in web/src states that, only the "Not available on Android" row. Planned frame, left.
- device-agent-permission-revoked, -off and the agent thread text say "Turn access on in the Device tab": the app has an Agent access switch component (AgentAccessSetting) but the panel menu item "Agent access…" is disabled and Planned. Thread text is the design's own stand-in; left.
- device-input-touch says Orbyn adds none of the Simulator's own shortcuts; true by absence of code, no test. Planned frame, left.

## After the last edit

Page re-rendered (the 35 frames; and the whole page, 1595 frames, before and after, three themes): only 10 stages differ in each theme. 4 in dom, text and pixels: devices-loading, devices-error, devices-removed, device-tools-permissions; the 4 pictures were opened again in all three themes (12 images, each alone): two skeleton rows, the plain failure row with no menus, the plain removed message, the running thread. 6 pixel-only (dom identical): device-tools-location and the five agent-permission frames; the longer or shorter caption moves the stage by a sub-pixel, largest pixel difference 5 of 255 and no pixel differing by more than 40, measured on the PNGs. No other frame in the page changed.

## Scans (edited page, the 35 frames, Light / Dark / Dim)

- Contrast, from rendered pixels (`tools/frame-contrast-overlap.mjs` copied to scratch with `color(srgb ...)` parsing added, viewport height 2400): 2346 text rects per theme, 65 skipped as dimmed on purpose, 82 skipped as covered by a dialog scrim or popover. Lowest ratio: Light 5.04, Dark 4.83, Dim 5.08, all devices-remove-confirm "Remove device" (white on the red button; ratio against the median of the pixels behind each rect). Nothing below 4.5 (3 for large text), so no borderline number needed a further pixel check.
- Overlap: one frame in all three themes, devices-remove-confirm: the dialog over the page rows behind it (viewed, intended). Clip: 0. Outside the window: 0.
- Proof the scan sees: a text span injected over real content of devices-list went from 0 to 1 overlap in each theme ("Devices | INJECTED OVERLAP TEXT"); an injected 20 px overflow-hidden box with long text went from 0 to 1 clip hit, and an injected element below the frame from 0 to 1 outside hit, in each theme.

## Remaining unviewed

None. All 35 frames were viewed in Light, Dark and Dim (105 images), and the 4 changed pictures again after the final edit.

## Not verified

Anything against a real service, adb or simctl; the web app was not run (strings and looks come from `git show` of web/src, mock and CSS). The agent-permission, drawer and live-screen frames are drawn from the dev-only mock's shape, as in pass 103.
