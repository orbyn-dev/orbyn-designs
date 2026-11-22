# Pass 70: the Device frames after Eng 4's answers

Built on origin/main b134fa36 by `kit/fix_engineer_devices_followup.py` (one new script). Idempotent: a second run prints "already applied", bytes identical. Ids stable, nothing added or removed. Answers to the open questions in pass 64 (#408); code and `docs/devices.md` were read only (app 7d9e33752).

## What changed (17 frames)
1. Power off, no confirmation (lead ruling). No device frame drew a confirmation dialog or step (checked every device-* section's text: none). `device-shutdown` now says Power off shuts the device down at once, nothing asked, and that the service reads the state back so the list row and bar say Shut down and the toolbar goes (that is the drawn state). `device-input-touch` and `device-input-android` already said "no confirmation" (the second one only reworded, below).
2. Rotate: `device-input-android` says portrait, landscape left, upside down, landscape right, in that order, from portrait; the contract reports no orientation yet, so the first press assumes portrait, and the service's answer will later carry it. No other frame gives the order or the start (checked).
3. Hinge and posture: presets Closed 0, Half open 130, Open 180 are marked Not verified (wording; the page has the house "Not verified" label only in the tools drawer, drawn there as a pill beside a control, so on these frames it is in the caption). The slider is 1 to 179 only; 0 and 180 are reached only through a preset, Fold or Unfold (both hinge frames). A posture name shows only when the service reports it, never worked out from the angle:
   - `device-fold-hinge`, `-hinge-narrow`: the bar shows "130°" alone (was "Half open · 130°"); title and table-of-contents link lose "half open"; the sketch's label says "hinge at 130 degrees".
   - `device-fold-picker`, `-unfolded`, `-working`, `-folded`, `-unfolded-again`, `-error`, `-narrow`: keep "Open · 180°" and "Closed · 0°" (the posture field the service answered) and say so, with Not verified for the 0 and 180 readings.
   - `device-fold-unreported`: one sentence, the same rule when only the angle is known.
4. Placeholders: `device-action-failed`, `device-reading-failed`, `device-platform-unavailable` (and the red line of `device-fold-error`) say the wording is a placeholder and Eng 4 sends the final text with the service PR. The drawn words are unchanged.
5. `device-panel-screenshot`: the answer is `{ok, device, image}`; the image is the PNG screenshot of the device the answer names (Pixel 8, same as the bar and the alt text) and nothing else comes with it. The drawing already matched.
6. `enginehost-picker-narrow`: the Planned pill leaves the search field (search is built; same as `enginehost-picker-missing`, #415). The caption's "Planned" stays (the states are Planned).

## Checks (CI off, temporary: these are the local checks)
- Rebuilt on b134fa36 (main had not moved); script asserts every section outside the 17 is byte-identical and the section id list is unchanged; only other change is the hinge TOC link text. Second run is a no-op.
- html.parser: 17 of 17 changed sections balanced (0 unclosed, 0 mismatched, div counts equal).
- By eye: 17 frames x Light, Dark, Dim = 51 images, one at a time from a fresh headless Chrome profile per theme, after the final edit (device-fold-error re-shot and viewed after its last edit), each image the whole section (heading, caption and frame). Rendered from a copy with `<meta charset="utf-8">`. None left "changed, not re-viewed".
- Scripted (not a substitute): contrast from rendered pixels, 990 text rects per theme, min 5.47 Light, 6.37 Dark, 6.92 Dim (nothing below 4.5; 3 disabled and 84 covered rects skipped). No overlap flag, no overflow outside a frame. One clip flag, the provider chips row of `enginehost-picker-narrow` (scrolls sideways, as before this pass, unchanged). An injected overlap was flagged in each theme (2 hits, 0 without it). `tools/frame-contrast-overlap.mjs` ran unchanged.

## Not verified / open
- Nothing ran against a real emulator, adb or simctl; every device frame stays Planned. Preset values 0, 130, 180 and whether Android reports half_opened at 130 are not verified.
- The app's readout today is `postureLabel(null) · angle`, so a null posture with an angle would show "Not reported · 130°"; the hinge frames follow the ruling (angle alone), which the app does not do yet. Code decides: Engineering to align or the lead to confirm.
- The app keys the shown screenshot to the device it asked, not to the one the answer names; the frame follows the ruling (the image comes from the device the answer names).
- The Not verified note on the 0° and 180° readings is caption text only; no on-canvas label was added (the popover is the app's own UI).
