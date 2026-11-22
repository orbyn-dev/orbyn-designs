# Pass 83: the Device frames carry Eng 4's final copy and the built look

Built on origin/main e6c817f6 by `kit/fix_engineer_devices_copy.py` (one new script). Idempotent: a second run prints "already applied", bytes identical. 8 ids added, 45 changed in place (53 sections), `device-launcher*` and `device-float` drawings untouched. App code and `docs/devices.md` read only (app f8ca450e4).

## Copy (Eng 4, final)
- Placeholder sentences replaced and the "placeholder" captions removed: `device-action-failed` (device_busy "Another action is running on this device."), `device-fold-error` (tool_failed "The device tool could not do that. Try again."), `device-platform-unavailable` (tool_missing Android "Android tools were not found. Install Android platform-tools and the emulator."), `device-reading-failed`.
- `device-reading-failed` is now a platform whose list failed or timed out (available false, code tool_failed, "Couldn’t read the devices. Try again."). Its old drawing, the failed read of one device's actions, is the new `device-reading-actions-failed` (the app's own sentence, not the service's).
- Code map in the `device-action-failed` caption: invalid_action, device_not_booted, device_busy, not_foldable, action_unsupported, tool_failed, tool_timeout, tool_output_too_large; device_not_found is `device-gone`.
- New frames: device-platform-unavailable-ios (tool_missing iOS "Xcode was not found. Install Xcode, then try again."), device-platform-unavailable-both, device-reading-actions-failed, device-action-not-booted, device-action-timeout, device-action-too-large, device-setup-tools-ios-missing (wizard step with the iOS sentence; the android step shows its sentence too), device-rotate-landscape.
- Planned and said so: booting, frozen, crashed, tool versions, setup wizard, agent, tools drawer, float, live screen, typing. `device-panel-list` and `device-shutdown` captions: state is only booted or shutdown, Starting is Planned, any other word is Unknown.

## Rotate and orientation
`device-input-android` bar shows the orientation the device answered (Portrait); Rotate sends the next of portrait, landscape left, upside down, landscape right after it, no assumed start. `device-rotate-landscape` shows Landscape left with the sketch turned. The built panel does not read the orientation yet (Planned).

## The 38 label-only frames
Redrawn on the built list and view: device-picker (the list is the picker; no menu, no Create, no Setup row), device-booting, device-narrow-window. Setup (8) and tool-versions (4) and device-tools-platforms: built title bar and refresh. Frozen, crashed, input-text, agent (8), tabs and tab menu (3), tools drawer (7): built title bar, name and state bar and the built toolbar in place of the picker chip, Record and the menu; their subject stays Planned. Tabs keep the tab menu (Planned per-device tabs). `device-float` keeps its drawing (a floating window with no bar or toolbar). The Device tools and Type text buttons are drawn on only where a drawer or field opens from them.

## Checks (CI off, temporary: these are the local checks)
- Script asserts counts, ids stable, every section outside the 53 byte-identical, no "placeholder" left in a device section; outside the sections only 8 table-of-contents links, one retitled link and the screen count (1536 to 1544) differ (plus the newline between added sections). Second run a no-op.
- html.parser: 53 of 53 balanced (0 mismatched, 0 unclosed, div counts equal).
- By eye: 50 picture-changing frames x Light, Dark, Dim = 150 images, one at a time, fresh headless Chrome per theme, after the final edit (cropped to the side panel, narrow-window to its panel; 14 frames were first viewed before a last pixel-identical rebuild, checked by hash; two changed after that and were re-viewed). Caption-only frames (device-panel-list, device-gone, device-shutdown; stage HTML identical) proofread as text.
- Scripted (not a substitute): contrast from pixels, 3069 text rects per theme, min 5.05 Light, 5.2 Dark, 5.51 Dim (nothing below 4.5; 32 disabled, 319 covered skipped). Overlap flags only in frozen, crashed, input-text and float-docked-hint (an overlay, keyboard or menu over the device, as before); one ellipsis clip in device-setup-tools-android (as before); no overflow outside a frame. Injected overlap flagged in each theme (2 hits, 0 without).

## Open (code vs frames)
- The app shows "That device is gone. The list is up to date." for device_not_found, not the service's "That device is no longer there."; the frame follows the code.
- The app shows its own "Could not read what this device can do." for every failed read of a device's actions and does not drop the device on a 404 there; the doc says it should.
- The app maps booting to "Starting" and shows the "Start this device in its own tools" note for it; the service never sends booting.
- The app does not read or show the orientation; Rotate still starts from an assumed portrait in code.

## Not verified
Nothing ran against a real device, adb, simctl or the service (not built). Hinge preset values and "Needs Xcode first" row text are examples.
