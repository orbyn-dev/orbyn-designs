# Pass 64: the Device frames follow the doc and the built panel

Built on origin/main f3ed9ebb by `kit/fix_engineer_devices.py` (one new script). Idempotent: a second run prints "already applied", bytes identical. 9 new ids, 54 changed in place; the two `device-launcher*` frames are not touched (another change owns the + menu). Read against app origin/main 308c7afcc (read only): `docs/devices.md`, `docs/parity.md` H20 to H32, `web/src/features/devices/{DevicesPanel.tsx,contract.ts,model.ts,devices.css}`, `web/src/features/panels/strip/tabs.ts`.

## What the code and the doc say (code decides)
- One "Devices" tab, hidden until `GET /api/devices` answers. The panel is a list (name, platform and version, Foldable tag, state Running, Starting, Shut down or Unknown), Refresh devices, a note for each unavailable platform, and for the chosen device a bar (name, state, the posture the service answered), a stage (last screenshot or "No screenshot yet. The live screen is Planned."), a toolbar, the hinge popover, a "Working on ..." line, a failure line with Try again, and four Planned pills (Live screen, Record, Type text, Device tools).
- Toolbar: Android booted is Back, Home, Recents, Rotate, Screenshot, Power off; iOS booted is Screenshot and Power off with Rotate and Home disabled and marked Planned; a booted foldable Android adds Fold or Unfold (both when the posture is not reported) and Hinge angle. iOS is never foldable. Each control shows only when `GET /api/devices/{id}` lists the action.
- Hinge popover: slider 1 to 179, Set angle, presets Closed, Half open, Open (`hinge_preset`, never a number), a note. Error text is the service's fixed copy, never raw tool output.
- No Start (the contract has no boot action, only `power_off`), no Create, no Record, no per-device tabs, rename or float, no setup hub, no tool versions, no tools drawer, no agent access (H21, H22, H26, H27, H31 have no service; agent access always resolves off, H42). The service (Eng 4) is not built and nothing ran against adb or simctl, so every device frame is Planned and none is Beta.

## Frames
- New (9): device-panel-list, device-panel-list-narrow, device-platform-unavailable, device-reading-actions, device-reading-failed, device-panel-screenshot, device-action-failed, device-gone, device-fold-unreported.
- Rebuilt on the built panel (16): device-fold-picker (now the list with Foldable tags), device-shutdown (no Start; "Start this device in its own tools to use the controls."), device-none ("No devices are listed.", no Create), device-running (iOS toolbar), device-input-android (Android toolbar), device-narrow-panel, device-input-touch (toolbar, Planned live view), and the nine fold frames device-fold-unfolded, -working, -folded, -unfolded-again, -none, -error, -narrow, -hinge, -hinge-narrow (bar with the answered posture, the built toolbar, Planned pills, no Record, error text in the service's words, popover with 1 to 179, Set angle and the note; the popover moves below the toolbar and pills).
- Text and label only (38): the setup, tool-versions, agent, tabs and float, tools drawer, picker, booting, frozen, crashed, input-text and narrow-window frames keep their drawing and get the Planned label, a banner sentence that says what is and is not built, and the sentences that disagreed (device-picker "starts it", device-booting "the app measured it", device-setup-tools-android "examples Engineering confirms").
- Tab and panel title: rebuilt frames say "Devices" (tabs.ts); text-only frames still say "Device" or a device name (the planned per-device tabs).

## Checks (CI off, temporary: these are the local checks)
- Rebuilt on f3ed9ebb (main had not moved); bytes outside the 63 sections identical to origin/main except the 9 table-of-contents links and the screen count 1374 to 1383. Second run is a no-op. device-launcher and device-launcher-disabled byte-identical.
- html.parser: 63 of 63 sections balanced (0 unclosed, 0 mismatched; div counts equal).
- By eye: 63 frames x Light, Dark, Dim = 189 images, one at a time from a fresh headless Chrome profile per theme, after the final edit. The 25 rebuilt or new frames were viewed as the whole side panel (hinge frames with the popover); the 38 text-only frames were viewed cropped to the panel header (their drawing is byte-identical to before except the pill).
- Scripted (not a substitute): contrast from rendered pixels over 3911 text rects per theme, min 5.05 Light, 5.2 Dark, 5.51 Dim (nothing below 4.5; 95 disabled and 221 covered rects skipped). Overlap flags only in five unchanged frames where a menu or overlay sits over the device (device-picker, -frozen, -crashed, -input-text, -float-docked-hint, an existing pattern); none in a rebuilt or new frame. Clip flags in two unchanged frames (an ellipsis in device-setup-tools-android, the device chip in device-narrow-window). An injected overlap was flagged in each theme. The scan tool fails on `color(srgb ...)`, so a patched scratch copy was used; the tool in the repo is unchanged.

## Changed, not re-viewed
- The prose paragraph under each heading and the Planned label on each heading are outside the screenshots; they were proofread in the script only.

## Open questions (code and doc unclear; the code was followed)
- Rotate cycles four orientations from an assumed portrait start (no orientation in the contract); the hinge preset values 0, 130 and 180 and the 1 to 179 bound are unconfirmed; whether Android reports half_opened at 130 is unknown. Frames show "Half open · 130°" and "Closed · 0°" as the service's answer, an example.
- The failure and platform messages ("The device could not do that right now.", "The Android tools were not found on this computer.", "Another action is already running on this device.") are examples: the service's fixed copy is not written yet.
- The doc says the screenshot answers `{ok, image}`; the web also reads `device` (a guess, listed in the doc).
- `device-narrow-window`, the setup, agent, tabs, float and tools frames still draw the earlier design (a picker chip, Screenshot, Record, ⋯ menu) and are only labelled Planned; they will be redrawn when their rows get a service.
- Power off has no confirmation in the app; the earlier design asked first. Not changed beyond the text.

## Not verified
- Nothing ran against a real device, adb or simctl; the live app was not opened (the panel is hidden until a service answers, and the service is not built). The app code read is origin/main 308c7afcc; a later app change could differ.
