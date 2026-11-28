# Pass 212: no iOS device frame draws an orientation

Built by `kit/fix_engineer_pass_212.py` (standalone like pass 211: edits `artifacts/engineer-designs.html` in place, idempotent, second run prints "already applied", counts asserted, bytes outside the changed sections identical, section ids and order stable, `html.parser` balance of each changed section 0 bad / 0 open). The big HTML is never hand-edited. The app was read only with `git fetch` and `git show` on origin/main `a2e0b21df` (29 Nov 2026).

## Evidence that iOS has no orientation

- `crates/orbyn-core/src/devices/parse.rs`: the simctl list builds each iOS `Device` with `orientation: None`; Android's orientation is read from `adb shell dumpsys input` (`SurfaceOrientation`, `surface_orientation`).
- `crates/orbyn-core/src/devices/tests.rs` `the_list_reports_both_platforms_with_states_versions_and_orientation` asserts `ios.orientation == None` (and an Android value).
- `docs/devices.md`: `rotate` is Android only, iOS answers `action_unsupported`; `orientation` is absent when the tool cannot read it.
- `web/src/features/devices/DeviceView.tsx`: the bar draws `<span aria-label="Orientation">` only when an orientation exists (`{orientation ? ... : null}`).

## Frames changed (18, all in `engineer-designs.html`)

The `<span aria-label="Orientation">Portrait</span>` beside "Running" is removed (an iPhone in each):

| Family | Frames |
| --- | --- |
| Panel | `device-running` (also caption), `device-tabs`, `device-menu`, `device-narrow-panel` |
| Tools (9) | `device-tools-appearance`, `-text`, `-accessibility`, `-accessibility-no-screen`, `-location`, `-permissions`, `-push`, `-platforms`, `-unavailable` |
| Agent (5) | `device-agent-permission`, `-permission-lead`, `-permission-granted`, `-permission-revoked`, `-off` |

Captions: only `device-running` mentioned the orientation ("the orientation the device reported, Portrait"); it now says the real service sends none for an iOS simulator, names the test that asserts it, and that the picture drew "Portrait" and does not now. It carries the pin "Pass 212 (app origin/main a2e0b21df)". The other 17 captions never mention orientation (scripted search for orientation, rotate, portrait, landscape in each caption); unchanged.

## Kept (Android, the service sends an orientation)

Every remaining "Portrait" or "Landscape" in the page is on a Pixel 8: `device-reading-actions`, `-reading-actions-failed`, `device-panel-screenshot`, `device-action-failed`, `-action-not-booted`, `-action-timeout`, `-action-too-large`, `device-input-android`, `device-rotate-landscape` (Landscape left), `device-fold-none`, `device-tools-push-android`. Remaining text mentions are in pass 211's captions for `device-picker`, `device-tab-rename`, `device-float-docked-hint` and `device-narrow-window` (they say none is drawn) and `device-input-android`'s Android caption. Scripted scan: no section draws an Orientation span after an iPhone name; the two-device frames (`device-tabs`, `device-menu`) drew one beside iPhone 17 Pro, now removed.

## Checks

- By eye: the 18 changed pictures plus `device-picker` as a control, in Light, Dark and Dim (57 renders, `tools/frame-pixels.mjs`, scratch copy with `<meta charset="utf-8">`), viewed as panel crops on one contact sheet per theme (3 sheets, all 19 pictures each). The bar reads "iPhone N  Running" with nothing after it in all of them; nothing else moved.
- Contrast: no colour, background or text was added or changed; one span was removed, so every remaining pair is as it was (not re-measured).
- Overflow: scan at a 3400 px tall viewport, all 18 frames in the 3 themes: no stage wider than its box, no clipped leaf element.
- Diff: 5 lines changed in the page (the 18 spans are on 5 lines of the file), nothing else.

## Not verified

- No app run; the web and Rust tests were not run. The service claim is from reading `parse.rs`, `tests.rs`, `docs/devices.md` and `DeviceView.tsx`, not from running a real simulator.
