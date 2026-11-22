# Pass 97: the Device frames follow app #1203 and #1207

Built on origin/main f67f4fb6 (1588 screens, after #451) by `kit/fix_engineer_devices_1203_1207.py` (one new script). Idempotent: a second run prints "already applied", bytes identical. 73 frames changed in place, 3 added (76 device sections, screen count 1588 to 1591). Replaces #452, which went DIRTY when main moved; the script counts relative to the file, so only the base changed. App read only through `git show origin/main:<path>` (app f8ca450e4); the clone HEAD was not moved. Nothing ran against a real service, adb or simctl: Eng 1's mock only.

## What the code draws now (drift fixed in the frames)
- Launcher: Devices after Review and comments with a Beta pill; disabled with "Devices are not available on this service." (404) or the platform sentence; any other failure leaves it out. Both launcher frames are now Beta and no longer show agent tool steps.
- Panel: head is Devices + Beta + Refresh devices + Devices menu (Setup and tools..., Tool versions..., Agent access... Planned, All devices); "Back to devices" on other pages. No open tab: the list, with "Nothing is selected until a row is chosen." Open device: a tab (label, menu on the active tab, close, "+" menu "Open another device"), then name, state, orientation, posture, stage ("No screenshot yet. The live screen is Planned."), toolbar, the four Planned pills. The code never draws list and view together; frames that did now draw tab row + view.
- iOS toolbar: Rotate and Home disabled and Planned, Screenshot, Power off. Android: Back, Home, Recents, Rotate, Screenshot, Power off; Fold, Unfold, Hinge on foldables.
- Tab menu: Float over chat, Rename, Device tools (Planned), Setup and tools..., Agent access... (Planned), Shut down (red, booted only). Rename is inline (Return saves, Escape cancels, blur saves).
- Float window: label, state, Dock, close, resize corner.
- device_not_found: "That device is no longer there." and the device is dropped. Failed detail read: "Could not read what this device can do."
- States: Running, Shut down, Not responding, Stopped, Unknown. No Starting label; booting stays a Planned target.
- Rotate sends the next orientation after the one read.
- Setup hub and tool versions: chips Ready, Missing, Update available, Failed, Checking..., Not checked; versions page with "Check again", "Checked 14:02", the older-version sentence.

## Beta (30; caption "built, mock only")
Changed in place (29): device-launcher, -launcher-disabled, -none, -panel-list, -panel-list-narrow, -platform-unavailable, -platform-unavailable-ios, -platform-unavailable-both, -reading-actions, -reading-failed, -reading-actions-failed, -panel-screenshot, -action-failed, -action-not-booted, -action-timeout, -action-too-large, -gone, -picker, -running, -shutdown, -input-android, -rotate-landscape, -narrow-panel, -narrow-window, -fold-picker, -tabs, -tab-rename, -float, -float-docked-hint.
Added (1): device-menu (the Devices menu).

## Planned (46; captions say what is not built)
Redrawn on the built head or panel (16): device-booting, -frozen, -crashed, -setup-hub, -setup-platform-windows, -setup-tools-ios, -setup-tools-ios-missing, -setup-tools-android, -setup-installing, -setup-failed, -setup-access, -setup-done, -tool-versions, -tool-versions-checking, -tool-versions-offline, -tool-versions-steps. Setup and versions stay Planned because the app head labels them Planned and they exist only against the dev mock.
Head only (28): device-input-touch, -input-text, -fold-unfolded, -fold-working, -fold-folded, -fold-unfolded-again, -fold-none, -fold-unreported, -fold-error, -fold-narrow, -fold-hinge, -fold-hinge-narrow, -agent-driving, -agent-tools, -agent-paused, -agent-permission, -agent-permission-lead, -agent-permission-granted, -agent-permission-revoked, -agent-off, -tools-appearance, -tools-text, -tools-accessibility, -tools-location, -tools-permissions, -tools-push, -tools-push-android, -tools-platforms. Their subject is not built (agent, tools drawer, hinge sketch, typing).
New Planned (2): device-setup-unavailable, device-tool-versions-unavailable.
Caption-only frames: none (every caption change came with a picture change).

## Checks (CI off, temporary: these are the local checks)
- Script asserts: counts, ids order stable, sections outside the changed set byte-identical, outside-section bytes identical except TOC links, one retitled link and the screen count; head-only frames differ only in the head; Beta/Planned labels per set; div balance; second run a no-op.
- html.parser: 76 of 76 device sections balanced.
- By eye: every changed picture in Light, Dark, Dim, one image at a time, fresh headless Chrome per theme, after the final edit, from a copy with a utf-8 meta. Panel crops for the built and setup/versions frames, stage crops for launcher, launcher-disabled and float, head crops for the 28 head-only frames. device-panel-screenshot was re-rendered and re-viewed after its last edit (phone sketch resized so "Forgot your password?" clears the home indicator).
- Rebuild on f67f4fb6: all 76 device sections are byte-identical to the build viewed on the first base (checked by section), and the style blocks are identical, so no frame was re-viewed; the by-eye above stands.
- Overflow/clip scan (`overflow.mjs`, scratch), 76 device sections x Light, Dark, Dim: 0 clipped or scrolling containers (the tab row scrolls sideways by design) and nothing outside its frame. Injected clipped child flagged in each theme (1 hit, 0 without).
- Scripted (not a substitute): contrast from pixels, 4790 text rects per theme over 76 frames, min 5.05 Light, 5.31 Dark, 5.51 Dim (208 disabled and 58 covered skipped; semi-transparent surfaces confirmed on rendered pixels). Overlap flags only where a menu or keyboard sits over content on purpose (launcher menus, picker, device-menu, float-docked-hint, input-text keyboard). No clip or outside-frame findings. Injected overlap flagged in each theme (13 with, 11 without).

## Open
- Setup and tool versions stay Planned: the app head says so and only the mock backs them.
- The mock shows the iOS runtime Ready next to "Needs Xcode first"; the frame draws Missing.
- The mock never sets a Failed chip; the frame follows the mock.
- Float placement in the frame is a design choice.
- device-panel-screenshot uses the sign-in sketch as a stand-in for the real PNG: does Engineering want that?
- Device tools and Agent access remain Planned pills.
- The launcher frames had no label before; they now read Beta.

## Not verified
- App #1212 (Devices phase 3) is not drawn here: a separate pass.
- Anything against a real service, adb or simctl; production behaviour beyond the code paths read.
- The app preview ran on a local dev server against the mock only.
